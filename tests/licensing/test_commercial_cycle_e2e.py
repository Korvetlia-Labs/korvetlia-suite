"""Ciclo comercial completo (chave de TESTE efêmera, gerada em tmp).

Fluxo real ponta a ponta, com subprocessos do emissor e instalações
independentes: keygen -> TRUSTED_KEYS -> .req -> issue -> ativação ->
recibo -> ledger -> persistência -> reinstalação -> transferência ->
revogação -> backup/restauração do ledger.
"""

import base64
import json
import subprocess
import sys
from pathlib import Path

import pytest

from app.bootstrap import open_application
from app.infrastructure import licensing as L
from app.infrastructure.license_gate import LicenseGate
from app.infrastructure.secure_storage import MemorySecureStorage

ROOT = Path(__file__).resolve().parents[2]
ISSUER = ROOT / "scripts" / "issuer.py"


def _issuer(*args):
    return subprocess.run([sys.executable, str(ISSUER), *args],
                          capture_output=True, text=True, timeout=60)


def _req_assinado(tmp_path, storage, nome):
    from cryptography.hazmat.primitives.serialization import load_pem_private_key

    ident = L.get_or_create_installation_identity(storage)
    pem = storage.get_secret(ident["account"])
    priv = load_pem_private_key(pem.encode("utf-8"), password=None)
    req = L.build_activation_request(
        device_public_key_b64=ident["public_key_b64"],
        device_id=ident["device_id"], app_version="1.0.0")
    assinado = L.sign_activation_request(req, priv)
    caminho = tmp_path / nome
    caminho.write_text(json.dumps(assinado, indent=2), encoding="utf-8")
    return caminho, ident


def test_ciclo_comercial_completo_ponta_a_ponta(tmp_path):
    ledger = tmp_path / "ledger.jsonl"

    # 1. keygen (fora do repositório) e registro da pública em runtime
    chave = tmp_path / "cofre" / "prod_teste.pem"
    r = _issuer("keygen", "--out", str(chave), "--key-id", "prod-ciclo")
    assert r.returncode == 0, r.stderr
    entrada = json.loads(r.stdout[r.stdout.index("{"):r.stdout.rindex("}") + 1])
    assert entrada["purpose"] == "production"
    L.register_trusted_key(entrada)
    assert "PRIVATE KEY" not in r.stdout

    # 2. Instalação A: solicitação .req assinada pela instalação
    storage_a = MemorySecureStorage()
    gate_a = LicenseGate(tmp_path / "instA", storage=storage_a)
    req_a, ident_a = _req_assinado(tmp_path, storage_a, "A.req")
    r = _issuer("inspect-request", str(req_a))
    assert r.returncode == 0, r.stderr

    # 3. Emissão pelo proprietário (chave privada fora do repo)
    lic_a = tmp_path / "A.lic"
    r = _issuer("issue", "--from-req", str(req_a),
                "--licensee-ref", "Cliente Ciclo", "--edition", "pro",
                "--features", "crm,erp", "--key-file", str(chave),
                "--key-id", "prod-ciclo", "--ledger", str(ledger),
                "--out", str(lic_a))
    assert r.returncode == 0, r.stderr
    r = _issuer("inspect-license", str(lic_a))
    assert r.returncode == 0, r.stderr
    dados_a = json.loads(lic_a.read_text(encoding="utf-8"))
    assert dados_a["key_id"] == "prod-ciclo"
    assert dados_a["license_type"] == "perpetual"

    # 4. Ativação na instalação A + recibo assinado
    res = gate_a.activate(dados_a)
    assert res["status"] == "VALIDA"
    assert gate_a.is_active()
    recibo_a = tmp_path / "instA" / "activation.json"
    assert recibo_a.exists()
    assert L.verify_activation_receipt(
        json.loads(recibo_a.read_text(encoding="utf-8"))) is True

    # 5. Registro da ativação no ledger do proprietário
    r = _issuer("import-activation", "--receipt", str(recibo_a),
                "--ledger", str(ledger))
    assert r.returncode == 0, r.stderr
    r = _issuer("activations", "--ledger", str(ledger))
    assert dados_a["license_id"] in r.stdout
    assert ident_a["device_id"] in r.stdout

    # 6. Uso real: banco com licença ativa, dados persistem após "reiniciar"
    db, _svc = open_application(tmp_path / "instA" / "app.db", gate=gate_a)
    db.insert("CLIENTES", {"nome": "Cliente Persistente", "tipo_pessoa": "FISICA"})
    db.close()
    gate_a_reaberto = LicenseGate(tmp_path / "instA", storage=storage_a)
    assert gate_a_reaberto.is_active()  # persistência da licença
    db2, _ = open_application(tmp_path / "instA" / "app.db", gate=gate_a_reaberto)
    assert any(c["nome"] == "Cliente Persistente" for c in db2.list("CLIENTES"))
    db2.close()

    # 7. Transferência para a instalação B (troca de computador)
    storage_b = MemorySecureStorage()
    gate_b = LicenseGate(tmp_path / "instB", storage=storage_b)
    req_b, ident_b = _req_assinado(tmp_path, storage_b, "B.req")
    lic_b = tmp_path / "B.lic"
    r = _issuer("transfer", "--license", str(lic_a), "--to-req", str(req_b),
                "--key-file", str(chave), "--key-id", "prod-ciclo",
                "--reason", "troca de computador", "--ledger", str(ledger),
                "--out", str(lic_b))
    assert r.returncode == 0, r.stderr
    dados_b = json.loads(lic_b.read_text(encoding="utf-8"))
    assert dados_b["transfer_from"] == dados_a["license_id"]
    assert dados_b["device_id"] == ident_b["device_id"]

    assert gate_b.activate(dados_b)["status"] == "VALIDA"
    # A nova licença (vinculada a B) é rejeitada na instalação A.
    with pytest.raises(Exception):
        gate_a_reaberto.activate(dados_b)
    # Limitação offline documentada: a licença antiga já gravada em A continua
    # válida localmente até ser substituída/revogada (não há revogação remota).
    assert gate_a_reaberto.is_active()

    # 8. Ledger: ativação de B e revogação da licença antiga
    r = _issuer("import-activation", "--receipt",
                str(tmp_path / "instB" / "activation.json"),
                "--ledger", str(ledger))
    assert r.returncode == 0, r.stderr
    r = _issuer("revoke", "--license-id", dados_a["license_id"],
                "--reason", "transferida", "--ledger", str(ledger))
    assert r.returncode == 0, r.stderr
    r = _issuer("activations", "--ledger", str(ledger))
    assert "REVOGADA" in r.stdout

    # 9. Backup e restauração do ledger
    backup = tmp_path / "bk" / "ledger.jsonl"
    r = _issuer("backup-ledger", "--ledger", str(ledger), "--out", str(backup))
    assert r.returncode == 0, r.stderr
    restaurado = tmp_path / "restaurado.jsonl"
    r = _issuer("restore-ledger", "--backup", str(backup),
                "--ledger", str(restaurado))
    assert r.returncode == 0, r.stderr
    assert restaurado.read_text(encoding="utf-8") == ledger.read_text(encoding="utf-8")

    # 10. Chave pública de produção registrada; dev preservada
    assert any(k["key_id"] == "prod-ciclo" for k in L.TRUSTED_KEYS)
    assert any(k["key_id"] == L.DEV_KEY_ID for k in L.TRUSTED_KEYS)
    assert base64.b64decode(entrada["public_key_b64"])
