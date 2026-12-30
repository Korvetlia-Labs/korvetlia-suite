#!/usr/bin/env python3
"""Assina um manifesto de atualização do Korvetlia Suite (Ed25519).

Uso:
  python3 scripts/sign_update_manifest.py \
      --payload manifest-payload.json \
      --private-key /caminho/seguro/updater-private.pem \
      --out update-manifest.json

A chave privada do atualizador é INDEPENDENTE da chave UOL e nunca deve ser
versionada. O formato canônico segue exatamente `ManifestPayload` do crate
`korvetlia-suite-dashboard` (JSON compacto UTF-8, campos na ordem do schema).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
except Exception as exc:  # pragma: no cover
    print(f"erro: dependência 'cryptography' indisponível: {exc}", file=sys.stderr)
    raise SystemExit(2)

PAYLOAD_FIELDS = [
    "format",
    "manifest_version",
    "product_id",
    "version",
    "channel",
    "published_at",
    "notes",
    "artifacts",
]
ARTIFACT_FIELDS = ["platform", "arch", "url", "sha256", "size"]


def ordered_payload(raw: dict) -> dict:
    missing = [k for k in PAYLOAD_FIELDS if k not in raw]
    if missing:
        raise SystemExit(f"payload sem campos obrigatórios: {', '.join(missing)}")
    if not isinstance(raw.get("artifacts"), list):
        raise SystemExit("payload.artifacts deve ser uma lista")
    artifacts = []
    for i, a in enumerate(raw["artifacts"]):
        if not isinstance(a, dict):
            raise SystemExit(f"artifacts[{i}] deve ser um objeto")
        miss = [k for k in ARTIFACT_FIELDS if k not in a]
        if miss:
            raise SystemExit(f"artifacts[{i}] sem campos: {', '.join(miss)}")
        artifacts.append({k: a[k] for k in ARTIFACT_FIELDS})
    out = {k: raw[k] for k in PAYLOAD_FIELDS}
    out["artifacts"] = artifacts
    return out


def canonical_bytes(payload: dict) -> bytes:
    # Serde serializa o payload como JSON compacto UTF-8; ensure_ascii=False
    # mantém acentos literais como no Rust.
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--payload", required=True, type=Path)
    ap.add_argument("--private-key", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    raw = json.loads(args.payload.read_text(encoding="utf-8"))
    payload = ordered_payload(raw)
    canonical = canonical_bytes(payload)
    payload_sha256 = hashlib.sha256(canonical).hexdigest()

    pem = args.private_key.read_bytes()
    key = serialization.load_pem_private_key(pem, password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise SystemExit("a chave privada não é Ed25519")
    public_raw = key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    key_id = "key_" + hashlib.sha256(public_raw).hexdigest()[:16]
    signature = key.sign(canonical)

    signed = dict(payload)
    signed["payload_sha256"] = payload_sha256
    signed["signature"] = {
        "alg": "Ed25519",
        "key_id": key_id,
        "value": base64.b64encode(signature).decode("ascii"),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(signed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"manifesto assinado: {args.out} (key_id={key_id}, payload_sha256={payload_sha256})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
