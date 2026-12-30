#!/usr/bin/env python3
"""Monta o payload JSON do manifesto do atualizador a partir de artefatos desktop.

O payload é então assinado por `sign_update_manifest.py` com a chave privada do
atualizador (independente da UOL). Uso:
  build_update_manifest_payload.py --version 0.4.0 --tag v0.4.0 --dir dist-release \
      --notes-file release-notes.md --out update-payload.json \
      --published-at 2026-12-30T12:00:00Z
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

REPO = "Korvetlia-Labs/korvetlia-suite"

# Ordem de plataformas/arquiteturas conforme schema do updater.
ARTIFACT_RULES = [
    ("linux", "x86_64", ["linux-x86_64.AppImage", "linux_x86_64.AppImage"]),
    ("linux", "aarch64", ["linux-aarch64.AppImage", "linux_arm64.AppImage"]),
    ("windows", "x86_64", ["windows-x86_64-setup.exe", "windows_x86_64-setup.exe"]),
    ("windows", "aarch64", ["windows-aarch64-setup.exe", "windows_arm64-setup.exe"]),
    ("macos", "x86_64", ["macos-x86_64.dmg"]),
    ("macos", "aarch64", ["macos-aarch64.dmg"]),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--notes-file", type=Path)
    ap.add_argument("--notes", default="")
    ap.add_argument("--published-at", default=None)
    args = ap.parse_args()
    notes = args.notes_file.read_text(encoding="utf-8") if args.notes_file else args.notes
    published = args.published_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    files = {p.name: p for p in args.dir.iterdir() if p.is_file()}
    artifacts = []
    for platform, arch, candidates in ARTIFACT_RULES:
        found = None
        for cand in candidates:
            if cand in files:
                found = files[cand]
                break
        if found is None:
            # procura tolerante por tokens
            for name, path in files.items():
                low = name.lower()
                if low.startswith("korvetlia-suite-") and platform in low and (
                    (arch == "x86_64" and ("x86_64" in low or "amd64" in low))
                    or (arch == "aarch64" and ("aarch64" in low or "arm64" in low))
                ) and (
                    (platform == "linux" and low.endswith(".appimage"))
                    or (platform == "windows" and low.endswith(".exe"))
                    or (platform == "macos" and low.endswith(".dmg"))
                ):
                    found = path
                    break
        if found is None:
            raise SystemExit(f"artefato desktop ausente para {platform}/{arch} em {args.dir}")
        if "unsigned" in found.name.lower() or "debug" in found.name.lower():
            raise SystemExit(f"artefato não assinado/debug não pode entrar no manifesto: {found.name}")
        artifacts.append(
            {
                "platform": platform,
                "arch": arch,
                "url": f"https://github.com/{REPO}/releases/download/{args.tag}/{found.name}",
                "sha256": sha256(found),
                "size": found.stat().st_size,
            }
        )
    payload = {
        "format": "korvetlia-update-manifest",
        "manifest_version": 1,
        "product_id": "korvetlia-suite",
        "version": args.version,
        "channel": "stable",
        "published_at": published,
        "notes": notes.strip(),
        "artifacts": artifacts,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.chmod(args.out, 0o644)
    print(f"payload gerado: {args.out} ({len(artifacts)} artefatos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
