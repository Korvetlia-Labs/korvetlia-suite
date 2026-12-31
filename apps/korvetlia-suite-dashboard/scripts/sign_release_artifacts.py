#!/usr/bin/env python3
"""Gera assinaturas destacadas Ed25519 (chave própria do atualizador) para cada
artefato de release.

A chave privada usada é a mesma do manifesto do atualizador (independente da UOL
e nunca versionada). O keyring público em `shared/updater-keyring.json` é
consultado para confirmar que o `key_id` derivado da chave privada está ACTIVE.

Cada artefato `<nome>` recebe `<nome>.sig` em JSON:
  {"alg":"Ed25519","key_id":"key_...","value":"<base64 64 bytes>"}

Uso:
  sign_release_artifacts.py --dir dist-release \
      --private-key /caminho/seguro/updater-private.pem \
      --keyring shared/updater-keyring.json
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path

try:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
except Exception as exc:  # pragma: no cover
    raise SystemExit(f"erro: dependência 'cryptography' indisponível: {exc}")

SKIP_SUFFIXES = (".sig",)
SKIP_NAMES = {"SHA256SUMS.txt", "RELEASE-NOTES.md"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--private-key", required=True, type=Path)
    ap.add_argument("--keyring", required=True, type=Path)
    args = ap.parse_args()

    key = serialization.load_pem_private_key(args.private_key.read_bytes(), password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise SystemExit("a chave privada não é Ed25519")
    pub = key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    key_id = "key_" + hashlib.sha256(pub).hexdigest()[:16]
    keyring = json.loads(args.keyring.read_text(encoding="utf-8"))
    entries = {k["key_id"]: k for k in keyring.get("keys", [])}
    entry = entries.get(key_id)
    if not entry:
        raise SystemExit(f"key_id {key_id} ausente no keyring público")
    if entry.get("status") != "ACTIVE":
        raise SystemExit(f"key_id {key_id} não está ACTIVE no keyring ({entry.get('status')})")
    if entry.get("alg") != "Ed25519":
        raise SystemExit(f"key_id {key_id} não é Ed25519 no keyring")
    if entry.get("public_key") != base64.b64encode(pub).decode("ascii"):
        raise SystemExit(f"chave pública do keyring diverge da privada para {key_id}")

    files = sorted(
        p for p in args.dir.iterdir()
        if p.is_file() and not p.name.endswith(SKIP_SUFFIXES) and p.name not in SKIP_NAMES
    )
    if not files:
        raise SystemExit(f"nenhum artefato para assinar em {args.dir}")
    signatures = []
    for path in files:
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        signature = key.sign(data)
        body = {
            "alg": "Ed25519",
            "key_id": key_id,
            "value": base64.b64encode(signature).decode("ascii"),
        }
        sig_path = path.with_name(path.name + ".sig")
        sig_path.write_text(json.dumps(body, ensure_ascii=False) + "\n", encoding="utf-8")
        signatures.append({"file": path.name, "signature": sig_path.name, "sha256": digest})
    print(f"assinados {len(files)} artefato(s) com {key_id}")
    for item in signatures:
        print(f"  {item['file']} -> {item['signature']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
