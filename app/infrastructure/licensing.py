"""Licenciamento comercial offline-first (secao 17).

- Arquivo `.lic` (JSON) assinado com Ed25519.
- Chave privada do emissor: FORA do repositorio e dos binarios (scripts/issue_license.py
  le de variavel de ambiente ou arquivo protegido local, ambos fora do Git).
- Chave publica embutida no aplicativo (constante abaixo; substituir na publicacao
  pela chave real de producao).
- Identidade do dispositivo: hash estavel derivado de um UUID gerado localmente
  (arquivo em app-data) ou de /etc/machine-id quando disponivel. NUNCA MAC/CPU/disco.
  Objetivo: minimizar falsos bloqueios; transferencia/reemissao sempre previstas.
- Sem consulta online obrigatoria. Falha de licenca NUNCA bloqueia o acesso aos
  dados do cliente (sec. 17): o app avisa e permite leitura/exportacao/backup.
"""

import base64
import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.domain.errors import KorvetliaError

# Chave publica de DESENVOLVIMENTO (par de teste local). Antes de publicar,
# gerar o par de producao e embutir somente a publica aqui.
DEV_PUBLIC_KEY_B64 = "nTgTy8R10O166Df6apbblY6pqNdg9n4Up5B3daQjfC4="

LICENSE_FORMAT = "korvetlia-license/1"


def _canonical(payload: dict) -> bytes:
    body = {k: v for k, v in payload.items() if k != "signature"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def load_public_key(b64: str = DEV_PUBLIC_KEY_B64):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    pem = base64.b64decode(b64)
    # aceita PEM cru ou chave bruta de 32 bytes
    try:
        return Ed25519PublicKey.from_public_bytes(pem)
    except Exception:
        try:
            from cryptography.hazmat.primitives.serialization import load_pem_public_key
            return load_pem_public_key(pem)
        except Exception as e:
            raise KorvetliaError("LIC-002", "Chave publica invalida no aplicativo.") from e


def sign_license(payload: dict, private_key) -> dict:
    from cryptography.hazmat.primitives.serialization import Encoding, PrivateFormat, NoEncryption
    sig = private_key.sign(_canonical(payload))
    out = dict(payload)
    out["signature"] = base64.b64encode(sig).decode("ascii")
    return out


def verify_license(lic: dict, public_key=None) -> dict:
    """Retorna status: VALIDA | EXPIRADA | REVOGADA | INVALIDA. Nunca lanca por expiracao."""
    if not isinstance(lic, dict) or lic.get("format") != LICENSE_FORMAT:
        return {"status": "INVALIDA", "reason": "formato desconhecido"}
    if lic.get("revoked"):
        return {"status": "REVOGADA", "reason": "licenca revogada pelo emissor"}
    if public_key is None:
        public_key = load_public_key()
    try:
        sig = base64.b64decode(lic.get("signature", ""))
        public_key.verify(sig, _canonical(lic))
    except Exception:
        return {"status": "INVALIDA", "reason": "assinatura nao confere"}
    exp = lic.get("expires_at")
    if exp:
        try:
            when = datetime.fromisoformat(str(exp).replace("Z", "+00:00"))
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) > when:
                return {"status": "EXPIRADA", "reason": f"expirou em {exp}", "license": lic}
        except ValueError:
            return {"status": "INVALIDA", "reason": "data de expiracao invalida"}
    return {"status": "VALIDA", "reason": "ok", "license": lic}


def device_identity(data_dir: str | Path) -> str:
    """Identidade estavel e transferivel (sem fingerprint fragil de hardware)."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    mid = Path("/etc/machine-id")
    seed = ""
    try:
        if mid.exists():
            seed = mid.read_text(encoding="utf-8").strip()
    except OSError:
        seed = ""
    if seed:
        return "korvetlia-" + hashlib.sha256(f"korvetlia-device:{seed}".encode()).hexdigest()[:32]
    id_file = data_dir / "device.id"
    if id_file.exists():
        return id_file.read_text(encoding="utf-8").strip()
    new_id = "korvetlia-" + uuid.uuid4().hex
    id_file.write_text(new_id, encoding="utf-8")
    return new_id


def issue_license(*, licensee: str, device_id: str, features: list[str],
                  expires_at: str = "", license_id: str = "", private_key,
                  transfer_from: str = "") -> dict:
    payload = {
        "format": LICENSE_FORMAT,
        "license_id": license_id or f"KOR-{uuid.uuid4().hex[:12].upper()}",
        "licensee": licensee,
        "device_id": device_id,
        "features": features,
        "issued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "expires_at": expires_at or "",
        "revoked": False,
        "transfer_from": transfer_from,
    }
    return sign_license(payload, private_key)


def generate_dev_keypair():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PrivateFormat, PublicFormat, NoEncryption
    priv = Ed25519PrivateKey.generate()
    pub_b64 = base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode("ascii")
    priv_pem = priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())
    return priv, pub_b64, priv_pem
