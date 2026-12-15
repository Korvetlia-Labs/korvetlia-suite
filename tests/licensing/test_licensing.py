import json

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app.infrastructure.licensing import issue_license, verify_license


def _key():
    return Ed25519PrivateKey.generate()


def test_valid_license():
    lic = issue_license(licensee="Cliente Teste", device_id="korvetlia-abc",
                        features=["crm", "erp"], private_key=_key())
    pub = None
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    # verifica com a publica correspondente via assinatura direta
    from app.infrastructure.licensing import load_public_key, _canonical
    import base64
    priv = _key()
    lic2 = issue_license(licensee="Cliente Teste", device_id="korvetlia-abc",
                         features=["crm"], private_key=priv)
    pub_b64 = base64.b64encode(priv.public_key().public_bytes(
        Encoding.Raw, PublicFormat.Raw)).decode()
    res = verify_license(lic2, public_key=load_public_key(pub_b64))
    assert res["status"] == "VALIDA"


def test_tampered_license_rejected():
    priv = _key()
    lic = issue_license(licensee="Cliente", device_id="d1", features=["crm"],
                        private_key=priv)
    lic["licensee"] = "Outro"
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    import base64
    pub_b64 = base64.b64encode(priv.public_key().public_bytes(
        Encoding.Raw, PublicFormat.Raw)).decode()
    from app.infrastructure.licensing import load_public_key
    assert verify_license(lic, public_key=load_public_key(pub_b64))["status"] == "INVALIDA"


def test_expired_license_status():
    priv = _key()
    lic = issue_license(licensee="Cliente", device_id="d1", features=["crm"],
                        expires_at="2020-01-01T00:00:00+00:00", private_key=priv)
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    import base64
    pub_b64 = base64.b64encode(priv.public_key().public_bytes(
        Encoding.Raw, PublicFormat.Raw)).decode()
    from app.infrastructure.licensing import load_public_key
    res = verify_license(lic, public_key=load_public_key(pub_b64))
    assert res["status"] == "EXPIRADA"


def test_license_json_roundtrip():
    priv = _key()
    lic = issue_license(licensee="Empresa X", device_id="d9", features=["crm", "kits"],
                        private_key=priv)
    blob = json.dumps(lic)
    assert json.loads(blob)["license_id"] == lic["license_id"]
