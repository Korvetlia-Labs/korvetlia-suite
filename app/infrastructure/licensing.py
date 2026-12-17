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
from datetime import UTC, datetime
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
    sig = private_key.sign(_canonical(payload))
    out = dict(payload)
    out["signature"] = base64.b64encode(sig).decode("ascii")
    return out


def _parse_dt(value):
    when = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    return when


def _candidate_keys(lic: dict, public_key=None):
    """Chaves a tentar: explicita > key_id do registro > todas as confiaveis."""
    if public_key is not None:
        return [public_key], ""
    kid = lic.get("key_id")
    if kid:
        entry = get_trusted_key(str(kid))
        if entry is None:
            return [], f"key_id desconhecido: {kid}"
        return [load_public_key(entry["public_key_b64"])], ""
    return [load_public_key(k["public_key_b64"]) for k in TRUSTED_KEYS], ""


def verify_license(lic: dict, public_key=None, *, expected_product_id: str = "",
                   device_public_key: str = "", now=None) -> dict:
    """Verifica assinatura e direitos. Nunca lanca por expiracao/manuntencao.

    Status: VALIDA | MANUTENCAO_VENCIDA | EXPIRADA | REVOGADA | INVALIDA |
    PRODUTO_INCOMPATIVEL | INSTALACAO_INCOMPATIVEL | LICENCA_AUSENTE.
    Compativel com v1 (sem key_id/produto/manutencao): nesses casos as
    checagens correspondentes sao puladas e `expires_at` segue valendo
    como expiracao de uso (semantica legada).
    Retorna tambem: usage_valid, maintenance_valid, edition, features.
    """
    base = {"usage_valid": False, "maintenance_valid": False,
            "edition": "", "features": []}
    if not isinstance(lic, dict) or not lic:
        return {**base, "status": "LICENCA_AUSENTE", "reason": "sem licenca carregada"}
    if lic.get("format") not in (LICENSE_FORMAT, LICENSE_FORMAT_V2):
        return {**base, "status": "INVALIDA", "reason": "formato desconhecido"}
    if lic.get("revoked"):
        return {**base, "status": "REVOGADA", "reason": "licenca revogada pelo emissor",
                "license": lic}
    keys, key_err = _candidate_keys(lic, public_key)
    if key_err:
        return {**base, "status": "INVALIDA", "reason": key_err}
    try:
        sig = base64.b64decode(str(lic.get("signature", "")))
    except Exception:
        return {**base, "status": "INVALIDA", "reason": "assinatura ilegivel"}
    ok = False
    for key in keys:
        try:
            key.verify(sig, _canonical(lic))
            ok = True
            break
        except Exception:
            continue
    if not ok:
        return {**base, "status": "INVALIDA", "reason": "assinatura nao confere"}
    # Produto (v2; v1 nao declara product_id)
    exp_product = expected_product_id or PRODUCT_ID
    if lic.get("product_id") and str(lic["product_id"]) != exp_product:
        return {**base, "status": "PRODUTO_INCOMPATIVEL",
                "reason": f"produto {lic.get('product_id')} != {exp_product}",
                "license": lic}
    # Instalacao (somente quando o chamador informa a chave esperada)
    if device_public_key and lic.get("device_public_key") \
            and str(lic["device_public_key"]) != str(device_public_key):
        return {**base, "status": "INSTALACAO_INCOMPATIVEL",
                "reason": "licenca vinculada a outra instalacao", "license": lic}
    ref = now or datetime.now(UTC)
    edition = str(lic.get("edition") or "")
    features = effective_features(lic)
    base.update({"edition": edition, "features": features, "license": lic})
    # Manutencao (independente do uso; v1 sem campo = sem manutencao separada)
    maint = lic.get("maintenance_until")
    maint_valid = True
    if maint:
        try:
            maint_valid = ref <= _parse_dt(maint)
        except ValueError:
            return {**base, "status": "INVALIDA",
                    "reason": "maintenance_until invalido"}
    base["maintenance_valid"] = bool(maint_valid)
    # Uso: perpetua nunca expira; temporaria/v1 usa expires_at
    is_perpetual = str(lic.get("license_type") or "").lower() == "perpetual"
    exp = lic.get("expires_at")
    if exp and not is_perpetual:
        try:
            if ref > _parse_dt(exp):
                return {**base, "status": "EXPIRADA",
                        "reason": f"expirou em {exp}", "usage_valid": False}
        except ValueError:
            return {**base, "status": "INVALIDA", "reason": "data de expiracao invalida"}
    base["usage_valid"] = True
    if maint and not maint_valid:
        return {**base, "status": "MANUTENCAO_VENCIDA",
                "reason": "uso valido; manutencao/atualizacoes vencidas em " + str(maint)}
    return {**base, "status": "VALIDA", "reason": "ok"}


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
        "issued_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "expires_at": expires_at or "",
        "revoked": False,
        "transfer_from": transfer_from,
    }
    return sign_license(payload, private_key)


def generate_dev_keypair():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import (
        Encoding,
        NoEncryption,
        PrivateFormat,
        PublicFormat,
    )
    priv = Ed25519PrivateKey.generate()
    pub_b64 = base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode("ascii")
    priv_pem = priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())
    return priv, pub_b64, priv_pem


# ---------------------------------------------------------------------------
# Evolucao comercial (v2): registro de chaves, edicao/features, ativacao
# offline e identidade criptografica por instalacao. A v1 acima permanece
# intocada para compatibilidade (inclusive a chave de desenvolvedor).
# ---------------------------------------------------------------------------

PRODUCT_ID = "korvetlia-suite"
PRODUCT_NAME = "Korvetlia Suite"
LICENSE_FORMAT_V2 = "korvetlia-license/2"
ACTIVATION_FORMAT = "korvetlia-activation/1"
ACTIVATION_RECEIPT_FORMAT = "korvetlia-activation-receipt/1"
SCHEMA_VERSION_DEFAULT = "1.0.0"

DEV_FINGERPRINT_SHA256 = (
    "a2f6b1e31a4419057675cab774d5112f3b4f0291f1635ab29d784a90d03ad39a")
DEV_KEY_ID = "dev-a2f6b1e31a441905"

# Chave publica de PRODUCAO (par gerado pelo proprietario fora do repo via
# `scripts/issuer.py keygen`). Somente a publica entra no aplicativo; a
# privada permanece exclusivamente no computador/cofre do proprietario.
PROD_PUBLIC_KEY_B64 = "Vu4Cc9XVkW4lDRn3EFOsTnwzEulI+VNYFi/czQ9lAEQ="
PROD_FINGERPRINT_SHA256 = (
    "0293b1939c314088df9fac9b47c1d514506e574d68727d56035bb34daaaaaf04")
PROD_KEY_ID = "prod-0293b1939c314088"


def fingerprint_of_public(public_key_b64: str) -> str:
    """SHA-256 dos bytes crus da chave publica (identificador publico)."""
    raw = base64.b64decode(public_key_b64)
    try:
        key = load_public_key(public_key_b64)
        from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
        raw = key.public_bytes(Encoding.Raw, PublicFormat.Raw)
    except Exception:
        pass
    return hashlib.sha256(raw).hexdigest()


# Registro de chaves publicas confiaveis (somente publicas entram no app).
# A chave de PRODUCAO (purpose=production) fica ao lado da de desenvolvedor;
# licencas antigas continuam verificaveis apos rotacao (nao remover a dev).
TRUSTED_KEYS: list[dict] = [
    {
        "key_id": DEV_KEY_ID,
        "purpose": "developer",
        "environment": "development",
        "status": "active",
        "public_key_b64": DEV_PUBLIC_KEY_B64,
        "not_before": "2026-12-15",
        "not_after": "",
    },
    {
        "key_id": PROD_KEY_ID,
        "purpose": "production",
        "environment": "production",
        "status": "active",
        "public_key_b64": PROD_PUBLIC_KEY_B64,
        "not_before": "2026-12-17",
        "not_after": "",
    },
]


def get_trusted_key(key_id: str) -> dict | None:
    for entry in TRUSTED_KEYS:
        if entry["key_id"] == key_id:
            return entry
    return None


def register_trusted_key(entry: dict) -> dict:
    """Registra chave confiavel em runtime (testes/rotacao)."""
    TRUSTED_KEYS.append(dict(entry))
    return entry


# Edicoes -> funcionalidades padrao (configuravel; sem precos fixados).
EDITION_FEATURES: dict[str, list[str]] = {
    "base": ["crm", "erp", "calculators"],
    "pro": ["crm", "erp", "calculators", "templates", "kits", "reports"],
    "enterprise": ["crm", "erp", "calculators", "templates", "kits",
                   "reports", "api-local", "connectors"],
}


def effective_features(lic: dict) -> list[str]:
    """Funcionalidades efetivas: padrao da edicao + explicitas da licenca."""
    edition = str((lic or {}).get("edition") or "").lower()
    feats = set(EDITION_FEATURES.get(edition, []))
    feats.update(str(f) for f in ((lic or {}).get("features") or []))
    return sorted(feats)


def has_feature(lic_or_result: dict, feature: str) -> bool:
    lic = (lic_or_result or {}).get("license") or lic_or_result or {}
    return feature in effective_features(lic)


def issue_license_v2(*, licensee_reference: str, edition: str, features: list[str],
                     device_public_key: str = "", device_id: str = "",
                     license_type: str = "perpetual", expires_at: str = "",
                     maintenance_until: str = "", valid_from: str = "",
                     licensee_id: str = "", key_id: str = "",
                     private_key, schema_version: str = SCHEMA_VERSION_DEFAULT,
                     license_id: str = "", transfer_from: str = "",
                     revoked: bool = False) -> dict:
    """Emite licenca v2 assinada. `license_type=perpetual` ignora expires_at."""
    issued = datetime.now(UTC).isoformat(timespec="seconds")
    payload = {
        "format": LICENSE_FORMAT_V2,
        "schema_version": schema_version,
        "product_id": PRODUCT_ID,
        "product_name": PRODUCT_NAME,
        "license_id": license_id or f"KOR-{uuid.uuid4().hex[:12].upper()}",
        "licensee_id": licensee_id or licensee_reference,
        "licensee_reference": licensee_reference,
        "edition": str(edition or "base").lower(),
        "features": list(features or []),
        "device_public_key": str(device_public_key or ""),
        "device_id": str(device_id or ""),
        "issued_at": issued,
        "valid_from": valid_from or issued,
        "expires_at": "" if str(license_type).lower() == "perpetual" else (expires_at or ""),
        "maintenance_until": maintenance_until or "",
        "license_type": str(license_type or "perpetual").lower(),
        "key_id": str(key_id or ""),
        "revoked": bool(revoked),
        "transfer_from": str(transfer_from or ""),
    }
    return sign_license(payload, private_key)


# --- ativacao offline por arquivos (.req assinada pela instalacao) ---

def build_activation_request(*, device_public_key_b64: str, device_id: str = "",
                             app_version: str = "",
                             product_id: str = PRODUCT_ID) -> dict:
    return {
        "format": ACTIVATION_FORMAT,
        "product_id": product_id,
        "device_public_key": device_public_key_b64,
        "device_id": device_id,
        "app_version": app_version,
        "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }


def sign_activation_request(req: dict, installation_private_key) -> dict:
    out = dict(req)
    sig = installation_private_key.sign(_canonical(req))
    out["signature"] = base64.b64encode(sig).decode("ascii")
    return out


def verify_activation_request(req: dict) -> bool:
    """Confere a assinatura da solicitacao com a propria chave publica dela."""
    if not isinstance(req, dict) or req.get("format") != ACTIVATION_FORMAT:
        return False
    try:
        key = load_public_key(str(req.get("device_public_key", "")))
        key.verify(base64.b64decode(str(req.get("signature", ""))), _canonical(req))
        return True
    except Exception:
        return False


# --- recibo de ativacao (registro no ledger do emissor) --------------------

def sign_activation_receipt(receipt: dict, installation_private_key) -> dict:
    """Assina o recibo de ativacao com a chave privada da INSTALACAO."""
    out = dict(receipt)
    sig = installation_private_key.sign(_canonical(receipt))
    out["signature"] = base64.b64encode(sig).decode("ascii")
    return out


def verify_activation_receipt(receipt: dict) -> bool:
    """Confere o recibo com a chave publica da instalacao contida nele."""
    if not isinstance(receipt, dict) \
            or receipt.get("format") != ACTIVATION_RECEIPT_FORMAT:
        return False
    try:
        key = load_public_key(str(receipt.get("device_public_key", "")))
        key.verify(base64.b64decode(str(receipt.get("signature", ""))),
                   _canonical(receipt))
        return True
    except Exception:
        return False


# --- identidade criptografica por instalacao ---

def installation_id_from_public(public_key_b64: str) -> str:
    return "korvetlia-inst-" + fingerprint_of_public(public_key_b64)[:32]


def get_or_create_installation_identity(storage, *, account: str = "korvetlia-installation") -> dict:
    """Retorna/cria par Ed25519 da instalacao via adaptador de armazenamento.

    A chave privada vive somente no armazenamento seguro (ver
    infrastructure/secure_storage.py); nunca em texto puro por padrao.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import (
        Encoding, NoEncryption, PrivateFormat, PublicFormat, load_pem_private_key,
    )
    existing = storage.get_secret(account)
    if existing:
        priv = load_pem_private_key(existing.encode("utf-8"), password=None)
    else:
        priv = Ed25519PrivateKey.generate()
        pem = priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())
        storage.set_secret(account, pem.decode("utf-8"))
    pub_b64 = base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode("ascii")
    return {
        "account": account,
        "public_key_b64": pub_b64,
        "fingerprint_sha256": fingerprint_of_public(pub_b64),
        "device_id": installation_id_from_public(pub_b64),
    }
