"""Geração segura da chave de produção (ação do proprietário).

Somente chaves EFÊMERAS em tmp_path. O teste nunca toca em chaves reais.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ISSUER = ROOT / "scripts" / "issuer.py"


def _run(*args):
    return subprocess.run([sys.executable, str(ISSUER), *args],
                          capture_output=True, text=True, timeout=60)


def test_keygen_grava_privada_fora_do_repo_e_imprime_so_a_publica(tmp_path):
    out = tmp_path / "cofre" / "prod_private.pem"
    r = _run("keygen", "--out", str(out), "--key-id", "prod-teste")
    assert r.returncode == 0, r.stderr
    assert out.exists()
    # No Windows o chmod não altera st_mode (fica 0666); permissão 600 é POSIX.
    import os
    if os.name == "posix":
        assert oct(out.stat().st_mode & 0o777) == "0o600"
    conteudo = out.read_text(encoding="utf-8")
    assert "PRIVATE KEY" in conteudo
    assert "prod-teste" in r.stdout
    # A saída imprime a entrada pública pronta para TRUSTED_KEYS.
    ini = r.stdout.index("{")
    entrada = json.loads(r.stdout[ini:r.stdout.rindex("}") + 1])
    assert entrada["key_id"] == "prod-teste"
    assert entrada["purpose"] == "production"
    assert entrada["status"] == "active"
    assert "public_key_b64" in entrada and entrada["public_key_b64"]
    # A chave privada nunca aparece na saída.
    assert "PRIVATE KEY" not in r.stdout


def test_keygen_recusa_destino_dentro_do_repositorio():
    alvo = ROOT / "chave-proibida-teste.pem"
    r = _run("keygen", "--out", str(alvo), "--key-id", "prod-teste")
    assert r.returncode != 0
    assert not alvo.exists()


def test_keygen_recusa_sobrescrever_sem_force(tmp_path):
    out = tmp_path / "prod.pem"
    assert _run("keygen", "--out", str(out), "--key-id", "prod-teste").returncode == 0
    assert _run("keygen", "--out", str(out), "--key-id", "prod-teste").returncode != 0
    assert _run("keygen", "--out", str(out), "--key-id", "prod-teste",
                "--force").returncode == 0
