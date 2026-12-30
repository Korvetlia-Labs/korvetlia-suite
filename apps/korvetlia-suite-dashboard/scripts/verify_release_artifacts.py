#!/usr/bin/env python3
"""Valida um diretório de release comercial do Korvetlia Suite (fail-closed).

- Exige todos os artefatos por SO/arquitetura e os documentos (SHA256SUMS, SBOM, manifesto).
- Rejeita nomes que indiquem build de validação/não assinado (`unsigned`, `debug`).
- Confere todos os arquivos listados em SHA256SUMS.txt e procura órfãos.
- Verifica criptograficamente a assinatura Ed25519 do update-manifest.json contra
  o keyring público de produção (shared/updater-keyring.json).
- Uso: verify_release_artifacts.py --dir dist-release --version 0.4.0
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_KEYRING = ROOT / "shared" / "updater-keyring.json"

# padrões (regex) de arquivos obrigatórios; todos devem casar com ao menos um arquivo.
REQUIRED_PATTERNS = {
    "linux_x86_64_deb": r"linux[-_]x86_64.*\.deb$|amd64\.deb$",
    "linux_x86_64_rpm": r"linux[-_]x86_64.*\.rpm$|x86_64\.rpm$",
    "linux_x86_64_appimage": r"linux[-_]x86_64.*\.AppImage$",
    "linux_arm64_deb": r"linux[-_]aarch64.*\.deb$|arm64\.deb$",
    "linux_arm64_rpm": r"linux[-_]aarch64.*\.rpm$|aarch64\.rpm$",
    "linux_arm64_appimage": r"linux[-_]aarch64.*\.AppImage$",
    "windows_x86_64_nsis": r"windows[-_]x86_64.*setup\.exe$",
    "windows_x86_64_msi": r"windows[-_]x86_64.*\.msi$",
    "windows_arm64_nsis": r"windows[-_]aarch64.*setup\.exe$",
    "macos_x86_64_dmg": r"macos[-_]x86_64.*\.dmg$",
    "macos_arm64_dmg": r"macos[-_]aarch64.*\.dmg$",
    "android_universal_apk": r"android.*universal.*\.apk$|android.*\.apk$",
    "android_aab": r"android.*\.aab$",
    "ios_ipa": r"ios.*\.ipa$",
    "sha256sums": r"^SHA256SUMS\.txt$",
    "sbom": r"SBOM.*\.json$|SBOM.*\.cdx\.json$",
    "third_party_notices": r"THIRD_PARTY_NOTICES\.md$",
    "update_manifest": r"update-manifest\.json$",
    "release_notes": r"^RELEASE-NOTES\.md$",
}
FORBIDDEN_NAME = re.compile(r"(unsigned|nao[-_]assinad|debug|preview|validation|homologacao)", re.I)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_manifest_signature(manifest: dict, keyring_path: Path) -> list[str]:
    errors: list[str] = []
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except Exception as exc:  # pragma: no cover
        return [f"dependência 'cryptography' indisponível para verificar assinatura: {exc}"]
    try:
        keyring = json.loads(keyring_path.read_text(encoding="utf-8"))
        keys = {k["key_id"]: k for k in keyring.get("keys", [])}
        sig = manifest.get("signature", {})
        key_id = sig.get("key_id")
        if sig.get("alg") != "Ed25519":
            errors.append("update-manifest.json: algoritmo de assinatura diferente de Ed25519")
            return errors
        if key_id not in keys:
            errors.append(f"update-manifest.json: key_id desconhecido no keyring público ({key_id})")
            return errors
        key = keys[key_id]
        if key.get("status") != "ACTIVE":
            errors.append(f"update-manifest.json: chave {key_id} não está ACTIVE no keyring")
        pub = base64.b64decode(key["public_key"], validate=True)
        if len(pub) != 32:
            errors.append("keyring público: chave Ed25519 com tamanho inválido")
            return errors
        expected_kid = "key_" + hashlib.sha256(pub).hexdigest()[:16]
        if expected_kid != key_id:
            errors.append(f"keyring público: key_id {key_id} não confere com a chave ({expected_kid})")
        payload = {
            k: manifest[k]
            for k in (
                "format",
                "manifest_version",
                "product_id",
                "version",
                "channel",
                "published_at",
                "notes",
                "artifacts",
            )
        }
        canonical = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        signature = base64.b64decode(sig.get("value", ""), validate=True)
        if len(signature) != 64:
            errors.append("update-manifest.json: assinatura Ed25519 com tamanho inválido")
            return errors
        Ed25519PublicKey.from_public_bytes(pub).verify(signature, canonical)
    except Exception as exc:
        errors.append(f"update-manifest.json: assinatura Ed25519 inválida: {exc}")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--version", required=True)
    ap.add_argument("--keyring", type=Path, default=DEFAULT_KEYRING)
    args = ap.parse_args()
    root = args.dir
    if not root.is_dir():
        print(f"ERRO: diretório não encontrado: {root}", file=sys.stderr)
        return 2
    files = [p for p in root.iterdir() if p.is_file()]
    names = [p.name for p in files]
    errors: list[str] = []
    warnings: list[str] = []

    for name in names:
        if FORBIDDEN_NAME.search(name):
            errors.append(f"artefato de validação/não assinado proibido em release: {name}")

    for label, pattern in REQUIRED_PATTERNS.items():
        rx = re.compile(pattern, re.I)
        if not any(rx.search(n) for n in names):
            errors.append(f"artefato obrigatório ausente: {label} ({pattern})")

    sums_path = root / "SHA256SUMS.txt"
    if sums_path.is_file():
        listed: set[str] = set()
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                errors.append(f"linha inválida em SHA256SUMS.txt: {line!r}")
                continue
            expected, fname = parts[0], parts[1].lstrip("*")
            listed.add(Path(fname).name)
            fp = root / Path(fname).name
            if not fp.is_file():
                errors.append(f"arquivo do SHA256SUMS ausente: {fname}")
                continue
            actual = sha256(fp)
            if actual != expected:
                errors.append(f"SHA-256 divergente para {fname}: {actual} != {expected}")
        for name in names:
            if name in {"SHA256SUMS.txt", "RELEASE-NOTES.md"} or name.startswith("SBOM"):
                continue
            if name not in listed:
                errors.append(f"arquivo não coberto por SHA256SUMS.txt: {name}")

    manifest_path = next((root / n for n in names if n == "update-manifest.json"), None)
    if manifest_path and manifest_path.is_file():
        try:
            m = json.loads(manifest_path.read_text(encoding="utf-8"))
            payload = {k: m[k] for k in ("format", "manifest_version", "product_id", "version", "channel", "published_at", "notes", "artifacts")}
            canonical = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            digest = hashlib.sha256(canonical).hexdigest()
            if m.get("payload_sha256") != digest:
                errors.append("update-manifest.json: payload_sha256 não confere com o payload canônico")
            if m.get("version") != args.version:
                errors.append(f"update-manifest.json: versão {m.get('version')} != {args.version}")
            if not m.get("signature", {}).get("value"):
                errors.append("update-manifest.json: assinatura ausente")
            else:
                errors.extend(verify_manifest_signature(m, args.keyring))
        except Exception as exc:
            errors.append(f"update-manifest.json inválido: {exc}")

    # Presença de versão nos nomes dos instaladores (quando aplicável).
    for pat in (r"windows.*setup\.exe$", r"windows.*\.msi$", r"macos.*\.dmg$"):
        for n in names:
            if re.search(pat, n, re.I) and args.version not in n:
                errors.append(f"nome de artefato sem a versão {args.version}: {n}")

    if warnings:
        for w in warnings:
            print(f"AVISO: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERRO: {e}", file=sys.stderr)
        print(f"RESULTADO: REPROVADO ({len(errors)} erro(s))", file=sys.stderr)
        return 1
    print(f"RESULTADO: OK — {len(files)} arquivos, todos os artefatos obrigatórios presentes e hashes consistentes (versão {args.version}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
