"""Gerenciador de licenças de produção: recibo de ativação, ledger e revogação.

Somente chaves EFÊMERAS de teste. Nenhuma chave real é usada ou gerada.
"""

import json
import subprocess
import sys
import uuid
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from app.infrastructure import licensing as L
from app.infrastructure.license_gate import LicenseGate
from app.infrastructure.secure_storage import MemorySecureStorage

ROOT = Path(__file__).resolve().parents[2]
ISSUER = ROOT / "scripts" / "issuer.py"


def _ident(storage):
    return L.get_or_create_installation_identity(storage)


def _issue(storage, device_public_key=None, **kw):
    import base64

    ident = _ident(storage)
    if device_public_key is None:
        device_public_key = ident["public_key_b64"]
    priv = Ed25519PrivateKey.generate()
    pub = base64.b64encode(
        priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode()
    kid = f"test-{uuid.uuid4().hex[:8]}"
    L.register_trusted_key({
        "key_id": kid, "purpose": "test", "environment": "test",
        "status": "active", "public_key_b64": pub,
        "not_before": "2026-01-01", "not_after": ""})
    return L.issue_license_v2(
        licensee_reference="Cliente Teste", edition="pro", features=["crm"],
        device_public_key=device_public_key, key_id=kid,
        license_type="perpetual", private_key=priv, **kw)


def _issuer(*args):
    return subprocess.run([sys.executable, str(ISSUER), *args],
                          capture_output=True, text=True, timeout=60)


# RED: o recibo de ativação ainda não existe.
def test_ativacao_gera_recibo_assinado_e_verificavel(tmp_path):
    storage = MemorySecureStorage()
    gate = LicenseGate(tmp_path, storage=storage)
    lic = _issue(storage)
    gate.activate(lic)

    recibo = json.loads((tmp_path / "activation.json").read_text(encoding="utf-8"))
    assert recibo["format"] == L.ACTIVATION_RECEIPT_FORMAT
    assert recibo["license_id"] == lic["license_id"]
    assert recibo["device_id"] == gate.identity()["device_id"]
    assert L.verify_activation_receipt(recibo) is True

    adulterado = dict(recibo)
    adulterado["license_id"] = "KOR-ADULTERADA"
    assert L.verify_activation_receipt(adulterado) is False


def test_issuer_importa_ativacao_lista_e_revoga(tmp_path):
    storage = MemorySecureStorage()
    gate = LicenseGate(tmp_path / "instalacao", storage=storage)
    lic = _issue(storage)
    gate.activate(lic)
    recibo = tmp_path / "instalacao" / "activation.json"
    ledger = tmp_path / "ledger.jsonl"

    r = _issuer("import-activation", "--receipt", str(recibo),
                "--ledger", str(ledger))
    assert r.returncode == 0, r.stderr
    assert "ativacao registrada" in r.stdout.lower()

    r = _issuer("activations", "--ledger", str(ledger))
    assert r.returncode == 0, r.stderr
    assert lic["license_id"] in r.stdout
    assert gate.identity()["device_id"] in r.stdout
    assert "ativa" in r.stdout.lower()

    r = _issuer("revoke", "--license-id", lic["license_id"],
                "--reason", "teste de revogacao", "--ledger", str(ledger))
    assert r.returncode == 0, r.stderr

    r = _issuer("activations", "--ledger", str(ledger))
    assert "revogada" in r.stdout.lower()
    assert "teste de revogacao" in r.stdout

    # Recibo adulterado é rejeitado
    dados = json.loads(recibo.read_text(encoding="utf-8"))
    dados["license_id"] = "KOR-ADULTERADA"
    recibo.write_text(json.dumps(dados), encoding="utf-8")
    r = _issuer("import-activation", "--receipt", str(recibo),
                "--ledger", str(ledger))
    assert r.returncode != 0


def test_backup_e_restauracao_do_ledger(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text('{"event": "issued"}\n{"event": "activated"}\n', encoding="utf-8")
    backup = tmp_path / "backup" / "ledger-backup.jsonl"

    r = _issuer("backup-ledger", "--ledger", str(ledger), "--out", str(backup))
    assert r.returncode == 0, r.stderr
    assert backup.exists()
    assert (backup.parent / (backup.name + ".sha256")).exists()

    restaurado = tmp_path / "restaurado.jsonl"
    r = _issuer("restore-ledger", "--backup", str(backup), "--ledger", str(restaurado))
    assert r.returncode == 0, r.stderr
    assert restaurado.read_text(encoding="utf-8") == ledger.read_text(encoding="utf-8")

    # Backup adulterado é recusado
    backup.write_text('{"event": "forjado"}\n', encoding="utf-8")
    r = _issuer("restore-ledger", "--backup", str(backup),
                "--ledger", str(tmp_path / "x.jsonl"))
    assert r.returncode != 0


def test_lista_de_ativacoes_aponta_dois_dispositivos(tmp_path):
    # Licenca sem vinculo de dispositivo (situacao legada/manual): o ledger
    # precisa acusar que ela foi ativada em 2 instalacoes diferentes.
    ledger = tmp_path / "ledger.jsonl"
    lic = _issue(MemorySecureStorage(), device_public_key="")
    for i in range(2):
        g = LicenseGate(tmp_path / f"inst{i}", storage=MemorySecureStorage())
        g.activate(lic)
        r = _issuer("import-activation", "--receipt", str(tmp_path / f"inst{i}" / "activation.json"),
                    "--ledger", str(ledger))
        assert r.returncode == 0, r.stderr
    r = _issuer("activations", "--ledger", str(ledger))
    assert "2 dispositivo" in r.stdout
