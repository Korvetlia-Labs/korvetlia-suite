"""Verificação de completude e integridade dos artefatos de uma release.

Uso:
    python scripts/release/verify_release.py DIRETORIO --version 1.0.0

Confere:
- todos os arquivos obrigatórios por plataforma/arquitetura existem e não
  estão vazios;
- SHA256SUMS.txt existe, cobre todos os arquivos e cada hash confere;
- não há arquivo não listado no SHA256SUMS.txt.

Código de saída 0 somente sem problemas.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path


def required_files(version: str) -> list[str]:
    v = version
    return [
        f"korvetlia-suite-{v}-linux-x86_64.deb",
        f"korvetlia-suite-{v}-linux-x86_64.rpm",
        f"korvetlia-suite-{v}-linux-x86_64.AppImage",
        f"korvetlia-suite-{v}-linux-aarch64.deb",
        f"korvetlia-suite-{v}-linux-aarch64.rpm",
        f"korvetlia-suite-{v}-linux-aarch64.AppImage",
        f"korvetlia-suite-{v}-windows-x64-portable.zip",
        f"korvetlia-suite-{v}-windows-x64-setup.exe",
        f"korvetlia-suite-{v}-windows-arm64-portable.zip",
        f"korvetlia-suite-{v}-windows-arm64-setup.exe",
        f"korvetlia-suite-{v}-macos-arm64.dmg",
        f"korvetlia-suite-{v}-macos-arm64-app.zip",
        f"korvetlia-suite-{v}-macos-x86_64.dmg",
        f"korvetlia-suite-{v}-macos-x86_64-app.zip",
        f"korvetlia-suite-{v}-macos-universal2.dmg",
        f"suite-{v}-arm64-v8a_x86_64-debug.apk",
        f"suite-{v}-arm64-v8a_x86_64-release.aab",
        f"korvetlia-suite-{v}-ios-simulator-app.zip",
        f"korvetlia-suite-{v}-ios-unsigned.ipa",
    ]


def _ler_sums(caminho: Path) -> dict[str, str]:
    sums: dict[str, str] = {}
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha:
            continue
        partes = linha.split(None, 1)
        if len(partes) != 2:
            continue
        sums[partes[1].lstrip("*").strip()] = partes[0].lower()
    return sums


def verify(diretorio: Path, version: str) -> list[str]:
    diretorio = Path(diretorio)
    problemas: list[str] = []
    obrigatorios = required_files(version)

    for nome in obrigatorios:
        p = diretorio / nome
        if not p.is_file():
            problemas.append(f"arquivo obrigatório ausente: {nome}")
        elif p.stat().st_size == 0:
            problemas.append(f"arquivo obrigatório vazio: {nome}")

    sums_path = diretorio / "SHA256SUMS.txt"
    if not sums_path.is_file():
        problemas.append("SHA256SUMS.txt ausente")
        return problemas
    sums = _ler_sums(sums_path)

    for nome in obrigatorios:
        p = diretorio / nome
        if not p.is_file():
            continue
        if nome not in sums:
            problemas.append(f"arquivo não listado no SHA256SUMS.txt: {nome}")
            continue
        real = hashlib.sha256(p.read_bytes()).hexdigest()
        if real != sums[nome]:
            problemas.append(f"hash SHA256 divergente: {nome}")

    presentes = {p.name for p in diretorio.iterdir()
                 if p.is_file() and p.name != "SHA256SUMS.txt"}
    for nome in sorted(presentes - set(sums)):
        problemas.append(f"arquivo não listado no SHA256SUMS.txt: {nome}")
    return problemas


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Verificar artefatos de release")
    ap.add_argument("diretorio")
    ap.add_argument("--version", required=True)
    args = ap.parse_args(argv)
    problemas = verify(Path(args.diretorio), args.version)
    if problemas:
        print("REPROVADO:")
        for p in problemas:
            print(f" - {p}")
        return 1
    total = len(required_files(args.version))
    print(f"APROVADO: {total} arquivos obrigatórios íntegros e com SHA256 conferido.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
