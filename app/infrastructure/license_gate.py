"""Portão de licenciamento obrigatório (licença única, uso vitalício).

Regras do modelo comercial:
- A licença adquirida é VITALÍCIA: não expira, não renova, não exige internet.
- `manutenção` (se existir) não bloqueia o uso; só atualizações/suporte.
- Sem licença válida, somente ativação, estado, diagnóstico, recuperação e
  exportação de suporte são permitidos. O restante é bloqueado no núcleo.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from app.domain.errors import KorvetliaError
from app.infrastructure import licensing as L

# Status que liberam o uso. MANUTENCAO_VENCIDA continua valendo: o direito
# de uso é vitalício e independe da manutenção.
USO_PERMITIDO = frozenset({"VALIDA", "MANUTENCAO_VENCIDA"})

# Operações permitidas sem licença ativa (diagnóstico/recuperação/suporte).
OPERACOES_LIVRES = frozenset({
    "path", "close", "integrity_check", "backup_zip", "export_support_info",
})


class LicenseRequired(KorvetliaError):
    """Funcionalidade protegida sem licença válida."""

    def __init__(self, message: str = "", context: dict | None = None):
        super().__init__("LIC-004", message, context)


def _identity(storage):
    if storage is None:
        return None
    try:
        return L.get_or_create_installation_identity(storage)
    except Exception:
        return None


class LicenseGate:
    """Lê/valida a licença persistida e decide se o uso está liberado.

    A licença fica em `<data_dir>/license.lic`; a identidade da instalação
    fica no armazenamento seguro do sistema. A chave privada do emissor
    nunca entra aqui: só a pública do registro `TRUSTED_KEYS`.
    """

    def __init__(self, data_dir: str | Path, storage=None):
        self.data_dir = Path(data_dir)
        self.license_path = self.data_dir / "license.lic"
        self.storage = storage
        self._ident = None
        self._cache_key = None
        self._cache = None

    # --- identidade -----------------------------------------------------
    def identity(self) -> dict | None:
        if self._ident is None:
            self._ident = _identity(self.storage)
        return self._ident

    def device_public_key(self) -> str:
        return str((self.identity() or {}).get("public_key_b64", ""))

    # --- estado ---------------------------------------------------------
    def _load_file(self) -> dict:
        try:
            return json.loads(self.license_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            return {"_corrupted": True}

    def status(self, *, refresh: bool = False) -> dict:
        try:
            st = self.license_path.stat()
            cache_key = (st.st_mtime_ns, st.st_size)
        except OSError:
            cache_key = None
        if not refresh and cache_key is not None and cache_key == self._cache_key:
            return self._cache

        lic = self._load_file()
        if lic.get("_corrupted"):
            res = {"status": "INVALIDA", "usage_valid": False,
                   "maintenance_valid": False, "features": [], "edition": "",
                   "reason": "arquivo de licenca corrompido"}
        else:
            res = L.verify_license(
                lic, device_public_key=self.device_public_key(),
                expected_product_id=L.PRODUCT_ID)
        ident = self.identity() or {}
        res = dict(res)
        res["device_id"] = ident.get("device_id", "")
        res["has_identity"] = bool(ident)
        res["license_present"] = self.license_path.exists()
        self._cache_key = cache_key
        self._cache = res
        return res

    def diagnostic_status(self) -> dict:
        """Estado para `--check`: assinatura/produto sem criar identidade."""
        lic = self._load_file()
        if lic.get("_corrupted"):
            return {"status": "INVALIDA", "reason": "arquivo de licenca corrompido"}
        return L.verify_license(lic, expected_product_id=L.PRODUCT_ID)

    def is_active(self) -> bool:
        return self.status().get("status") in USO_PERMITIDO

    def require(self, feature: str = "") -> dict:
        res = self.status()
        if res.get("status") not in USO_PERMITIDO:
            raise LicenseRequired(
                "Ative uma licença vitalícia para usar esta funcionalidade "
                f"(estado: {res.get('status')}).",
                {"status": res.get("status"), "feature": feature})
        return res

    # --- ativação -------------------------------------------------------
    def activate(self, license_data: dict | str) -> dict:
        """Valida e grava a licença de forma atômica. Levanta se inválida."""
        if isinstance(license_data, str):
            lic = json.loads(license_data)
        else:
            lic = dict(license_data)
        res = L.verify_license(
            lic, device_public_key=self.device_public_key(),
            expected_product_id=L.PRODUCT_ID)
        if res.get("status") not in USO_PERMITIDO:
            raise KorvetliaError(
                "LIC-003" if res.get("status") in ("EXPIRADA", "REVOGADA") else "LIC-002",
                f"Licença não aceita: {res.get('status')} ({res.get('reason', '')})")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.license_path.with_suffix(".lic.tmp")
        tmp.write_text(json.dumps(lic, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.license_path)
        self._write_activation_receipt(lic)
        self.status(refresh=True)
        return self.status()

    def _write_activation_receipt(self, lic: dict) -> None:
        """Grava recibo assinado pela instalacao (registro no ledger emissor).

        Best-effort: falha de armazenamento nao desfaz a ativacao ja gravada.
        """
        from datetime import UTC, datetime

        from cryptography.hazmat.primitives.serialization import load_pem_private_key

        ident = self.identity()
        if not ident or self.storage is None:
            return
        try:
            pem = self.storage.get_secret(ident["account"])
            priv = load_pem_private_key(str(pem).encode("utf-8"), password=None)
            recibo = {
                "format": L.ACTIVATION_RECEIPT_FORMAT,
                "product_id": L.PRODUCT_ID,
                "license_id": str(lic.get("license_id", "")),
                "licensee_reference": str(lic.get("licensee_reference", "")),
                "device_public_key": ident["public_key_b64"],
                "device_id": ident["device_id"],
                "activated_at": datetime.now(UTC).isoformat(timespec="seconds"),
            }
            assinado = L.sign_activation_receipt(recibo, priv)
            destino = self.data_dir / "activation.json"
            tmp = destino.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(assinado, indent=2, ensure_ascii=False),
                           encoding="utf-8")
            os.replace(tmp, destino)
        except Exception:
            return

    def support_info(self) -> dict:
        """Diagnóstico para suporte: sem dados do negócio."""
        res = self.status()
        return {
            "produto": L.PRODUCT_NAME,
            "status": res.get("status"),
            "motivo": res.get("reason", ""),
            "edicao": res.get("edition", ""),
            "device_id": res.get("device_id", ""),
            "armazenamento_seguro": res.get("has_identity", False),
            "licenca_presente": res.get("license_present", False),
            "arquivo": str(self.license_path),
        }


class GatedDatabase:
    """Proxy do banco que bloqueia tudo fora da lista de operações livres.

    O bloqueio é verificado a cada acesso: após a ativação, o mesmo objeto
    passa a liberar as operações sem reiniciar o aplicativo.
    """

    def __init__(self, db, gate: LicenseGate):
        object.__setattr__(self, "_db", db)
        object.__setattr__(self, "_gate", gate)

    def __getattr__(self, name):
        if not self._gate.is_active() and name not in OPERACOES_LIVRES:
            raise LicenseRequired(
                "Ative uma licença vitalícia para acessar o banco de dados.",
                {"operacao": name, "status": self._gate.status().get("status")})
        return getattr(self._db, name)

    def __setattr__(self, name, value):
        setattr(self._db, name, value)

    def __repr__(self):
        estado = "ativa" if self._gate.is_active() else "inativa"
        return f"<GatedDatabase licenca={estado} db={self._db!r}>"
