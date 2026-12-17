"""Transição coordenada de versão (v0.2.0 → v1.0.0).

Altera os quatro arquivos de versionamento juntos. Execute a transição
somente depois de resolver os bloqueios do portão de produção.

Uso:
    python scripts/release/set_version.py --check
    python scripts/release/set_version.py --set 1.0.0
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# (caminho relativo, regex com grupo 1 = versão, template de escrita)
_ARQUIVOS = [
    ("app/__init__.py",
     re.compile(r'__version__\s*=\s*"([^"]+)"'),
     '__version__ = "{v}"'),
    ("pyproject.toml",
     re.compile(r'^version\s*=\s*"([^"]+)"', re.M),
     'version = "{v}"'),
    ("packaging/android/buildozer.spec",
     re.compile(r'^version\s*=\s*([0-9A-Za-z.\-]+)', re.M),
     'version = {v}'),
    ("docs/api/openapi.json",
     re.compile(r'"version"\s*:\s*"([^"]+)"'),
     '"version": "{v}"'),
]


def read_versions(root: Path = ROOT) -> dict[str, str]:
    versoes: dict[str, str] = {}
    for rel, regex, _tpl in _ARQUIVOS:
        caminho = Path(root) / rel
        if not caminho.exists():
            versoes[rel] = ""
            continue
        m = regex.search(caminho.read_text(encoding="utf-8"))
        versoes[rel] = m.group(1) if m else ""
    return versoes


def set_version(root: Path, version: str) -> list[Path]:
    alterados: list[Path] = []
    for rel, regex, tpl in _ARQUIVOS:
        caminho = Path(root) / rel
        if not caminho.exists():
            continue
        texto = caminho.read_text(encoding="utf-8")
        novo = regex.sub(tpl.format(v=version), texto, count=1)
        if novo != texto:
            caminho.write_text(novo, encoding="utf-8")
            alterados.append(caminho)
    return alterados


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Transição coordenada de versão")
    ap.add_argument("--set", dest="nova", default="")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args(argv)

    if args.nova:
        alterados = set_version(Path(args.root), args.nova)
        print(f"versão definida como {args.nova} em {len(alterados)} arquivo(s)")
        for p in alterados:
            print(f"  - {p}")
        return 0

    versoes = read_versions(Path(args.root))
    for rel, v in versoes.items():
        print(f"{v or '(ausente)':10} {rel}")
    distintas = set(versoes.values())
    if len(distintas) == 1 and "" not in distintas:
        print(f"OK: todas as versões em {distintas.pop()}")
        return 0
    print("ERRO: versões inconsistentes", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
