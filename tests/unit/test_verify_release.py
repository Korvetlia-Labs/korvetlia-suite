"""Verificação de integridade/completude dos artefatos de uma release."""

import hashlib

from scripts.release import verify_release as vr

V = "1.0.0"


def _todos_arquivos(v=V):
    return vr.required_files(v)


def _criar_release_valida(tmp_path, v=V):
    for nome in _todos_arquivos(v):
        (tmp_path / nome).write_bytes(b"conteudo-" + nome.encode())
    linhas = []
    for nome in sorted(_todos_arquivos(v)):
        h = hashlib.sha256((tmp_path / nome).read_bytes()).hexdigest()
        linhas.append(f"{h}  {nome}")
    (tmp_path / "SHA256SUMS.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def test_release_completa_e_integra(tmp_path):
    _criar_release_valida(tmp_path)
    problemas = vr.verify(tmp_path, V)
    assert problemas == []


def test_falta_arquivo_obrigatorio(tmp_path):
    _criar_release_valida(tmp_path)
    (tmp_path / vr.required_files(V)[0]).unlink()
    problemas = vr.verify(tmp_path, V)
    assert any("ausente" in p.lower() for p in problemas)


def test_hash_divergente(tmp_path):
    _criar_release_valida(tmp_path)
    nome = vr.required_files(V)[1]
    (tmp_path / nome).write_bytes(b"adulterado")
    problemas = vr.verify(tmp_path, V)
    assert any("hash" in p.lower() or "sha" in p.lower() for p in problemas)


def test_arquivo_vazio(tmp_path):
    _criar_release_valida(tmp_path)
    nome = vr.required_files(V)[2]
    (tmp_path / nome).write_bytes(b"")
    problemas = vr.verify(tmp_path, V)
    assert any("vazio" in p.lower() for p in problemas)


def test_arquivo_nao_listado_no_sha256(tmp_path):
    _criar_release_valida(tmp_path)
    (tmp_path / "extra-desconhecido.bin").write_bytes(b"x")
    problemas = vr.verify(tmp_path, V)
    assert any("não listado" in p.lower() or "nao listado" in p.lower()
               for p in problemas)
