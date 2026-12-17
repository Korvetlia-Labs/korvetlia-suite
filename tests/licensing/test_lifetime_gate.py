"""Licenciamento obrigatorio vitalicio: portao no nucleo, ativacao e persistencia.

Somente chaves EFEMERAS de teste sao usadas. O modelo comercial testado:
pagamento unico, uso vitalicio, sem expiracao, funcionamento offline.
"""

import json
import uuid

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from app.bootstrap import open_application
from app.infrastructure import licensing as L
from app.infrastructure.database import Database
from app.infrastructure.license_gate import (
    GatedDatabase,
    LicenseGate,
    LicenseRequired,
)
from app.infrastructure.secure_storage import MemorySecureStorage


def _keypair():
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return priv, __import__("base64").b64encode(pub).decode()


def _issue(storage, *, device_public_key=None, key_id=None, license_type="perpetual",
           **kw):
    ident = L.get_or_create_installation_identity(storage)
    priv, pub = _keypair()
    kid = key_id or f"test-{uuid.uuid4().hex[:8]}"
    L.register_trusted_key({
        "key_id": kid, "purpose": "test", "environment": "test",
        "status": "active", "public_key_b64": pub,
        "not_before": "2026-01-01", "not_after": ""})
    if device_public_key is None:
        device_public_key = ident["public_key_b64"]
    return L.issue_license_v2(
        licensee_reference=kw.pop("licensee_reference", "Cliente Teste"),
        edition=kw.pop("edition", "pro"),
        features=kw.pop("features", ["crm"]),
        device_public_key=device_public_key,
        key_id=kid, license_type=license_type, private_key=priv, **kw)


@pytest.fixture()
def ambiente(tmp_path):
    storage = MemorySecureStorage()
    gate = LicenseGate(tmp_path, storage=storage)
    return {"dir": tmp_path, "storage": storage, "gate": gate}


def _abrir(ambiente, db_name="app.db"):
    db, service = open_application(ambiente["dir"] / db_name,
                                   gate=ambiente["gate"])
    return db, service


def test_sem_licenca_bloqueia_banco_mas_libera_diagnostico(ambiente):
    db, service = _abrir(ambiente)
    with pytest.raises(LicenseRequired):
        db.insert("CLIENTES", {"nome": "Sem licença", "tipo_pessoa": "FISICA"})
    with pytest.raises(LicenseRequired):
        service.dashboard()
    # Diagnostico e exportacao de suporte continuam livres.
    assert db.integrity_check()["integrity_check"] == "ok"
    assert str(db.path).endswith("app.db")
    db.close()


def test_ativacao_libera_e_persiste_apos_reiniciar(ambiente):
    lic = _issue(ambiente["storage"])
    ambiente["gate"].activate(lic)
    assert ambiente["gate"].is_active()
    db, _ = _abrir(ambiente)
    rec = db.insert("CLIENTES", {"nome": "Cliente Ativo", "tipo_pessoa": "FISICA"})
    assert rec["codigo"]
    db.close()

    # "Reiniciar": novo portao, mesmo diretorio e mesma identidade segura.
    novo = LicenseGate(ambiente["dir"], storage=ambiente["storage"])
    assert novo.is_active()
    assert novo.status()["status"] == "VALIDA"


def test_sem_licenca_nao_altera_dados_existentes(ambiente):
    # Cria dados com licenca valida...
    ambiente["gate"].activate(_issue(ambiente["storage"]))
    db, _ = _abrir(ambiente)
    db.insert("CLIENTES", {"nome": "Existente", "tipo_pessoa": "FISICA"})
    total = len(db.list("CLIENTES"))
    db.close()
    # ...e reabre sem licenca: dados intactos, mas bloqueados.
    (ambiente["dir"] / "license.lic").unlink()
    gate = LicenseGate(ambiente["dir"], storage=ambiente["storage"])
    db2, _ = open_application(ambiente["dir"] / "app.db", gate=gate)
    with pytest.raises(LicenseRequired):
        db2.list("CLIENTES")
    assert db2.integrity_check()["integrity_check"] == "ok"
    db2.close()
    # Reativa e os dados continuam la.
    gate.activate(_issue(ambiente["storage"]))
    db3, _ = open_application(ambiente["dir"] / "app.db", gate=gate)
    assert len(db3.list("CLIENTES")) == total
    db3.close()


def test_licenca_vitalicia_com_manutencao_vencida_continua_valendo(ambiente):
    lic = _issue(ambiente["storage"], maintenance_until="2020-01-01")
    res = ambiente["gate"].activate(lic)
    assert res["status"] == "MANUTENCAO_VENCIDA"
    assert ambiente["gate"].is_active()


def test_licenca_temporaria_expirada_bloqueia(ambiente):
    lic = _issue(ambiente["storage"], license_type="temporary",
                 expires_at="2020-01-01T00:00:00+00:00")
    with pytest.raises(Exception):
        ambiente["gate"].activate(lic)


def test_licenca_adulterada_rejeitada(ambiente):
    lic = _issue(ambiente["storage"])
    fraudada = dict(lic)
    fraudada["licensee_reference"] = "Outro Cliente"
    with pytest.raises(Exception):
        ambiente["gate"].activate(fraudada)
    assert not (ambiente["dir"] / "license.lic").exists()


def test_chave_nao_registrada_rejeitada(ambiente):
    lic = _issue(ambiente["storage"], key_id="nao-registrada")
    L.TRUSTED_KEYS[:] = [k for k in L.TRUSTED_KEYS if k["key_id"] != "nao-registrada"]
    with pytest.raises(Exception):
        ambiente["gate"].activate(lic)


def test_outra_instalacao_rejeitada(ambiente):
    outra = MemorySecureStorage()
    lic = _issue(outra)
    with pytest.raises(Exception):
        ambiente["gate"].activate(lic)


def test_reinstalacao_com_mesma_identidade_funciona(ambiente):
    lic = _issue(ambiente["storage"])
    ambiente["gate"].activate(lic)
    # Reinstalar mantendo o armazenamento seguro do sistema (keychain/keyring).
    mesmo = LicenseGate(ambiente["dir"], storage=ambiente["storage"])
    assert mesmo.is_active()
    # Em outra maquina/identidade, a licenca nao vale sem transferencia.
    nova = LicenseGate(ambiente["dir"], storage=MemorySecureStorage())
    assert not nova.is_active()


def test_arquivo_corrompido_nao_libera(ambiente):
    ambiente["gate"].data_dir.mkdir(parents=True, exist_ok=True)
    (ambiente["dir"] / "license.lic").write_text("{corrompido", encoding="utf-8")
    assert not ambiente["gate"].is_active()
    assert ambiente["gate"].status()["status"] == "INVALIDA"


def test_gated_database_repr_e_liberacao_dinamica(ambiente):
    db = Database(ambiente["dir"] / "g.db")
    gate = ambiente["gate"]
    gated = GatedDatabase(db, gate)
    assert "inativa" in repr(gated)
    with pytest.raises(LicenseRequired):
        gated.insert("CLIENTES", {"nome": "x", "tipo_pessoa": "FISICA"})
    gate.activate(_issue(ambiente["storage"]))
    assert "ativa" in repr(gated)
    assert gated.insert("CLIENTES", {"nome": "y", "tipo_pessoa": "FISICA"})["codigo"]
    db.close()


def test_support_info_nao_expoe_dados_do_negocio(ambiente):
    _abrir(ambiente)[0].close()
    info = ambiente["gate"].support_info()
    texto = json.dumps(info, ensure_ascii=False)
    assert "status" in info and "device_id" in info
    assert "Cliente" not in texto
