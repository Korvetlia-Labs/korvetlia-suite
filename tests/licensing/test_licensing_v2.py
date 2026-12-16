"""Licenciamento comercial v2: preservacao da chave dev, emissao, direitos,
manutencao independente, rotacao, ativacao por arquivos e armazenamento.

Somente chaves EFEMERAS de teste sao geradas aqui. A chave privada real
de desenvolvedor nunca eh usada como fixture (teste de correspondencia
roda apenas quando o arquivo existe localmente e eh pulado no CI).
"""

import base64
import json
import subprocess
import sys
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    PublicFormat,
)

from app.infrastructure import licensing as L
from app.infrastructure.secure_storage import (
    FileSecureStorage,
    MemorySecureStorage,
    SecureStorageUnavailable,
)

ROOT = Path(__file__).resolve().parents[2]


def _keypair():
    priv = Ed25519PrivateKey.generate()
    pub_b64 = base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode()
    return priv, pub_b64


def _issue(pub_b64="", **kw):
    import uuid as _uuid
    priv, sign_pub = _keypair()
    key_id = kw.pop("key_id", "") or f"test-{_uuid.uuid4().hex[:8]}"
    # registra a publica efemera para a verificacao por key_id funcionar
    L.register_trusted_key({
        "key_id": key_id, "purpose": "test", "environment": "test",
        "status": "active", "public_key_b64": sign_pub,
        "not_before": "2026-01-01", "not_after": ""})
    return priv, L.issue_license_v2(
        licensee_reference=kw.pop("licensee_reference", "Cliente Teste"),
        edition=kw.pop("edition", "pro"),
        features=kw.pop("features", ["crm"]), private_key=priv,
        device_public_key=pub_b64, key_id=key_id, **kw)


# --- preservacao da chave de desenvolvedor (Fase A) ---

def test_dev_public_key_preserved():
    assert L.fingerprint_of_public(L.DEV_PUBLIC_KEY_B64) == \
        "a2f6b1e31a4419057675cab774d5112f3b4f0291f1635ab29d784a90d03ad39a"
    assert L.DEV_FINGERPRINT_SHA256.startswith("a2f6b1e31a441905")
    entry = L.get_trusted_key(L.DEV_KEY_ID)
    assert entry is not None and entry["purpose"] == "developer"
    assert entry["public_key_b64"] == L.DEV_PUBLIC_KEY_B64


def test_dev_key_correspondence_when_present_locally():
    import os
    pem_path = Path(os.environ.get(
        "KORVETLIA_DEV_KEY_PATH",
        str(Path.home() / ".config" / "korvetlia" / "keys" / "dev_private.pem")))
    if not pem_path.exists():
        pytest.skip("chave dev externa ausente neste ambiente (esperado no CI)")
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    priv = load_pem_private_key(pem_path.read_bytes(), password=None)
    derived = base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode()
    assert derived == L.DEV_PUBLIC_KEY_B64


# --- emissao/verificacao v2 ---

def test_v2_perpetual_valid_and_maintenance_valid():
    _, pub = _keypair()
    _p, lic = _issue(pub, maintenance_until="2999-01-01T00:00:00+00:00")
    res = L.verify_license(lic, device_public_key=pub)
    assert res["status"] == "VALIDA"
    assert res["usage_valid"] is True and res["maintenance_valid"] is True
    assert res["edition"] == "pro"
    assert "templates" in res["features"]  # padrao da edicao pro


def test_maintenance_expired_usage_still_valid():
    _, pub = _keypair()
    _p, lic = _issue(pub, maintenance_until="2020-01-01T00:00:00+00:00")
    res = L.verify_license(lic, device_public_key=pub)
    assert res["status"] == "MANUTENCAO_VENCIDA"
    assert res["usage_valid"] is True


def test_temporary_expired():
    _p, lic = _issue(license_type="temporary",
                     expires_at="2020-01-01T00:00:00+00:00")
    res = L.verify_license(lic)
    assert res["status"] == "EXPIRADA" and res["usage_valid"] is False


def test_tampered_payload_rejected():
    _p, lic = _issue()
    lic = dict(lic)
    lic["features"] = ["crm", "erp", "tudo" ]
    assert L.verify_license(lic)["status"] == "INVALIDA"


def test_wrong_product_rejected():
    _p, lic = _issue()
    lic = dict(lic)
    res = L.verify_license(lic, expected_product_id="outro-produto")
    assert res["status"] == "PRODUTO_INCOMPATIVEL"


def test_wrong_installation_rejected():
    _, pub_a = _keypair()
    _, pub_b = _keypair()
    _p, lic = _issue(pub_a)
    res = L.verify_license(lic, device_public_key=pub_b)
    assert res["status"] == "INSTALACAO_INCOMPATIVEL"


def test_unknown_key_id_rejected():
    priv, _pub = _keypair()  # NAO registrada: key_id desconhecido de proposito
    lic = L.issue_license_v2(licensee_reference="Sem Registro", edition="base",
                             features=[], key_id="chave-que-nao-existe",
                             private_key=priv)
    res = L.verify_license(lic)
    assert res["status"] == "INVALIDA"
    assert "key_id desconhecido" in res["reason"]


def test_revoked_license():
    _p, lic = _issue(revoked=True)
    assert L.verify_license(lic)["status"] == "REVOGADA"


def test_malformed_license():
    assert L.verify_license({})["status"] == "LICENCA_AUSENTE"
    assert L.verify_license({"format": "x"})["status"] == "INVALIDA"
    assert L.verify_license(None)["status"] == "LICENCA_AUSENTE"


def test_feature_authorization_by_edition():
    _p, base = _issue(edition="base", features=[])
    assert L.has_feature(base, "crm") is True
    assert L.has_feature(base, "kits") is False
    _p2, pro = _issue(edition="pro", features=[])
    assert L.has_feature(pro, "kits") is True
    _p3, custom = _issue(edition="base", features=["kits"])
    assert L.has_feature(custom, "kits") is True


def test_rotation_retired_key_still_verifies():
    priv, pub = _keypair()
    entry = {"key_id": "test-rot-1", "purpose": "test", "environment": "test",
             "status": "active", "public_key_b64": pub,
             "not_before": "2026-01-01", "not_after": ""}
    L.register_trusted_key(entry)
    try:
        lic = L.issue_license_v2(licensee_reference="Rotacao", edition="base",
                                 features=[], key_id="test-rot-1",
                                 private_key=priv)
        assert L.verify_license(lic)["status"] == "VALIDA"
        L.get_trusted_key("test-rot-1")["status"] = "retired"
        assert L.verify_license(lic)["status"] == "VALIDA"
    finally:
        registered = L.get_trusted_key("test-rot-1")
        if registered in L.TRUSTED_KEYS:
            L.TRUSTED_KEYS.remove(registered)


def test_transfer_to_new_installation():
    _, pub_a = _keypair()
    _, pub_b = _keypair()
    _p, lic_a = _issue(pub_a)
    _p2, lic_b = _issue(pub_b, transfer_from=lic_a["license_id"],
                        licensee_reference="Cliente Teste")
    assert L.verify_license(lic_b, device_public_key=pub_b)["status"] == "VALIDA"
    assert L.verify_license(lic_b, device_public_key=pub_a)["status"] == \
        "INSTALACAO_INCOMPATIVEL"
    assert lic_b["transfer_from"] == lic_a["license_id"]


def test_v1_compatibility():
    priv, pub = _keypair()
    lic_v1 = L.issue_license(licensee="Legado", device_id="dev-1",
                             features=["crm"], private_key=priv)
    res = L.verify_license(lic_v1, public_key=L.load_public_key(pub))
    assert res["status"] == "VALIDA"
    lic_exp = L.issue_license(licensee="Legado", device_id="dev-1",
                              features=["crm"], expires_at="2020-01-01T00:00:00+00:00",
                              private_key=priv)
    assert L.verify_license(lic_exp, public_key=L.load_public_key(pub))["status"] == \
        "EXPIRADA"


# --- ativacao por arquivos + identidade da instalacao ---

def test_activation_request_roundtrip_and_tamper():
    storage = MemorySecureStorage()
    ident = L.get_or_create_installation_identity(storage)
    assert ident["device_id"].startswith("korvetlia-inst-")
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    priv = load_pem_private_key(storage.get_secret(ident["account"]).encode(),
                                 password=None)
    req = L.sign_activation_request(
        L.build_activation_request(
            device_public_key_b64=ident["public_key_b64"],
            device_id=ident["device_id"], app_version="0.1.0"), priv)
    assert L.verify_activation_request(req) is True
    adulterado = dict(req)
    adulterado["device_id"] = "outro-device"
    assert L.verify_activation_request(adulterado) is False


def test_installation_identity_stable_and_recoverable():
    s1 = MemorySecureStorage()
    i1 = L.get_or_create_installation_identity(s1)
    i2 = L.get_or_create_installation_identity(s1)
    assert i1 == i2  # estavel na mesma instalacao
    # recuperacao: restaurar o mesmo segredo em outro armazenamento
    s2 = MemorySecureStorage()
    s2.set_secret(i1["account"], s1.get_secret(i1["account"]))
    i3 = L.get_or_create_installation_identity(s2)
    assert i3["device_id"] == i1["device_id"]


def test_file_storage_refuses_without_optin(tmp_path, monkeypatch):
    monkeypatch.delenv("KORVETLIA_ALLOW_INSECURE_DEV_STORAGE", raising=False)
    with pytest.raises(SecureStorageUnavailable):
        FileSecureStorage(tmp_path)
    monkeypatch.setenv("KORVETLIA_ALLOW_INSECURE_DEV_STORAGE", "1")
    storage = FileSecureStorage(tmp_path)
    storage.set_secret("conta", "valor")
    assert storage.get_secret("conta") == "valor"
    import os
    # No Windows o chmod so altera o atributo read-only; st_mode continua 0666.
    # FileSecureStorage eh DEV-ONLY e a protecao real vem dos adaptadores de
    # armazenamento seguro do sistema (DPAPI/Credential Locker/Keychain).
    if os.name == "posix":
        assert os.stat(tmp_path / ".secret-conta").st_mode & 0o777 == 0o600


# --- emissor administrativo (subprocesso, chave efemera) ---

def test_issuer_cli_issue_inspect_transfer(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    req_path = tmp_path / "cliente.req"
    # 1) cliente gera .req com identidade em memoria via script inline
    gen = (
        "import json, sys\n"
        "sys.path.insert(0, '.')\n"
        "from app.infrastructure.secure_storage import MemorySecureStorage\n"
        "from app.infrastructure import licensing as L\n"
        "from cryptography.hazmat.primitives.serialization import load_pem_private_key\n"
        "s = MemorySecureStorage()\n"
        "ident = L.get_or_create_installation_identity(s)\n"
        "priv = load_pem_private_key(s.get_secret(ident['account']).encode(), password=None)\n"
        "req = L.sign_activation_request(L.build_activation_request("
        "device_public_key_b64=ident['public_key_b64'], device_id=ident['device_id']), priv)\n"
        f"open(r'{req_path}', 'w').write(json.dumps(req))\n"
    )
    proc = subprocess.run([sys.executable, "-c", gen], capture_output=True,
                          text=True, cwd=str(ROOT), timeout=60)
    assert proc.returncode == 0, proc.stderr

    lic_path = tmp_path / "cliente.lic"
    proc = subprocess.run(
        [sys.executable, "scripts/issuer.py", "issue",
         "--from-req", str(req_path), "--licensee-ref", "Cliente CLI",
         "--edition", "pro", "--features", "crm,erp",
         "--maintenance-until", "2999-01-01T00:00:00+00:00",
         "--test-key", "--ledger", str(ledger), "--out", str(lic_path)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=60)
    assert proc.returncode == 0, proc.stderr
    lic = json.loads(lic_path.read_text(encoding="utf-8"))
    assert lic["format"] == "korvetlia-license/2"
    assert lic["licensee_reference"] == "Cliente CLI"
    assert json.loads(ledger.read_text(encoding="utf-8").strip())["event"] == "issued"

    # inspecao nao deve verificar com o registro padrao (chave efemera nao
    # esta no registro) — comportamento esperado e documentado.
    proc = subprocess.run(
        [sys.executable, "scripts/issuer.py", "inspect-license", str(lic_path)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=60)
    assert proc.returncode == 0
    assert "key_id desconhecido" in proc.stdout

    # transferencia para uma nova solicitacao (mesma instalacao, novo arquivo)
    lic2_path = tmp_path / "cliente2.lic"
    proc = subprocess.run(
        [sys.executable, "scripts/issuer.py", "transfer",
         "--license", str(lic_path), "--to-req", str(req_path),
         "--reason", "teste", "--test-key", "--ledger", str(ledger),
         "--out", str(lic2_path)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=60)
    assert proc.returncode == 0, proc.stderr
    lic2 = json.loads(lic2_path.read_text(encoding="utf-8"))
    assert lic2["transfer_from"] == lic["license_id"]
    eventos = [json.loads(l)["event"] for l in
               ledger.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert eventos == ["issued", "transferred"]
