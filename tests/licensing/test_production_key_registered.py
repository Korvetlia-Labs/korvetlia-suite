"""Chave pública Ed25519 de PRODUÇÃO registrada em TRUSTED_KEYS.

Nenhuma chave privada é usada aqui: os testes verificam o cadastro e que a
verificação de assinatura usa mesmo a chave pública cadastrada.
"""

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from app.infrastructure import licensing as L

PROD_PUBLIC = "Vu4Cc9XVkW4lDRn3EFOsTnwzEulI+VNYFi/czQ9lAEQ="
PROD_FP = "0293b1939c314088df9fac9b47c1d514506e574d68727d56035bb34daaaaaf04"


def test_producao_cadastrada_no_esquema_existente():
    assert L.PROD_PUBLIC_KEY_B64 == PROD_PUBLIC
    assert L.PROD_FINGERPRINT_SHA256 == PROD_FP
    assert L.PROD_KEY_ID == "prod-" + PROD_FP[:16]
    entry = L.get_trusted_key(L.PROD_KEY_ID)
    assert entry is not None
    assert entry["purpose"] == "production"
    assert entry["environment"] == "production"
    assert entry["status"] == "active"
    assert entry["public_key_b64"] == PROD_PUBLIC
    assert entry["not_before"]
    assert entry["not_after"] == ""
    # é uma chave Ed25519 válida de 32 bytes
    key = L.load_public_key(entry["public_key_b64"])
    assert key.public_bytes(Encoding.Raw, PublicFormat.Raw) == __import__("base64").b64decode(PROD_PUBLIC)


def test_chave_de_desenvolvimento_preservada():
    dev = L.get_trusted_key(L.DEV_KEY_ID)
    assert dev is not None
    assert dev["purpose"] == "developer"
    assert dev["public_key_b64"] == L.DEV_PUBLIC_KEY_B64
    assert L.fingerprint_of_public(dev["public_key_b64"]) == L.DEV_FINGERPRINT_SHA256
    assert L.DEV_KEY_ID != L.PROD_KEY_ID


def test_verificacao_usa_a_chave_publica_de_producao():
    # Licença assinada por uma chave QUALQUER mas declarando o key_id de
    # produção precisa ser rejeitada: a assinatura não confere com a pública
    # cadastrada em TRUSTED_KEYS.
    outra = Ed25519PrivateKey.generate()
    falsa = L.issue_license_v2(
        licensee_reference="Teste", edition="pro", features=["crm"],
        device_public_key="", key_id=L.PROD_KEY_ID,
        license_type="perpetual", private_key=outra)
    res = L.verify_license(falsa)
    assert res["status"] == "INVALIDA"
    assert res["reason"] == "assinatura nao confere"
