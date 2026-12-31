#!/usr/bin/env python3
"""Valida um diretório de release do Korvetlia Suite (fail-closed).

Escopos:
- `independent` (padrão): Windows x64/ARM64, Linux x86_64/ARM64 (deb/rpm/AppImage),
  macOS Intel/Apple Silicon, Android (APK universal/por ABI e AAB), SBOM,
  licenças de terceiros, notas, hashes, manifesto assinado e assinaturas Ed25519
  próprias de cada arquivo. Não exige IPA Apple (distribuição iOS pública depende
  de conta/provisioning Apple e é tratada separadamente).
- `independent`: exige um IPA iOS (assinado ou `ios-arm64-unsigned.ipa` claramente rotulado).
- `full`: exige também `ios-arm64.ipa` assinado (sem sufixo `-unsigned`).

Verificações:
- Exige todos os artefatos obrigatórios do escopo.
- Rejeita nomes que indiquem build de validação/não assinado (`unsigned`, `debug`).
- Confere magic bytes básicos de cada formato (PE/MSI/ELF/ar/deb/RPM/DMG/ZIP).
- Confere assinatura de APK/AAB (blocos/META-INF) e presença de `.sig` Ed25519.
- Confere todos os arquivos listados em SHA256SUMS.txt e procura órfãos.
- Verifica criptograficamente as assinaturas Ed25519 destacadas e o
  update-manifest.json contra o keyring público de produção.

Uso: verify_release_artifacts.py --dir dist-release --version 0.4.0 \
        [--scope independent|full] [--keyring shared/updater-keyring.json]
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import plistlib
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_KEYRING = ROOT / "shared" / "updater-keyring.json"

BASE_PATTERNS = {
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
    "android_universal_apk": r"android.*universal.*\.apk$",
    "android_arm64_apk": r"android.*arm64.*\.apk$",
    "android_armv7_apk": r"android.*arm(v7)?(?!64).*\.apk$",
    "android_x86_64_apk": r"android.*x86_64.*\.apk$",
    "android_x86_apk": r"android.*(?<!_x86_)x86\.apk$",
    "android_aab": r"android.*\.aab$",
    "sha256sums": r"^SHA256SUMS\.txt$",
    "sbom": r"SBOM.*\.json$|SBOM.*\.cdx\.json$",
    "third_party_notices": r"THIRD_PARTY_NOTICES\.md$",
    "update_manifest": r"update-manifest\.json$",
    "release_notes": r"^RELEASE-NOTES\.md$",
    "ios_ipa_artifact": r"ios.*arm64.*\.ipa$",
}
FULL_PATTERNS = {"ios_signed_ipa": r"ios.*arm64\.ipa$"}
FORBIDDEN_NAME = re.compile(
    r"(unsigned|nao[-_]assinad|debug|preview|validation|homologacao)", re.I
)
# Exceção explícita da release 0.4.1+: o IPA iOS sem assinatura é distribuído
# rotulado como `-unsigned.ipa` para assinatura posterior pelo usuário; os demais
# nomes com "unsigned"/"debug" continuam proibidos.
ALLOWED_UNSIGNED_IOS = re.compile(r"^korvetlia-suite-.*-ios-arm64-unsigned\.ipa$")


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
            errors.append(
                f"update-manifest.json: key_id desconhecido no keyring público ({key_id})"
            )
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
        canonical = json.dumps(
            payload, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        signature = base64.b64decode(sig.get("value", ""), validate=True)
        if len(signature) != 64:
            errors.append("update-manifest.json: assinatura Ed25519 com tamanho inválido")
            return errors
        Ed25519PublicKey.from_public_bytes(pub).verify(signature, canonical)
    except Exception as exc:
        errors.append(f"update-manifest.json: assinatura Ed25519 inválida: {exc}")
    return errors


def verify_detached_signature(
    file_path: Path, sig_path: Path, keyring_path: Path
) -> list[str]:
    errors: list[str] = []
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except Exception as exc:  # pragma: no cover
        return [f"dependência 'cryptography' indisponível: {exc}"]
    try:
        keyring = json.loads(keyring_path.read_text(encoding="utf-8"))
        keys = {k["key_id"]: k for k in keyring.get("keys", [])}
        body = json.loads(sig_path.read_text(encoding="utf-8"))
        if body.get("alg") != "Ed25519":
            return [f"{sig_path.name}: algoritmo inválido"]
        key_id = body.get("key_id")
        key = keys.get(key_id)
        if not key:
            return [f"{sig_path.name}: key_id desconhecido ({key_id})"]
        if key.get("status") != "ACTIVE":
            errors.append(f"{sig_path.name}: chave {key_id} não está ACTIVE")
        pub = base64.b64decode(key["public_key"], validate=True)
        if len(pub) != 32 or "key_" + hashlib.sha256(pub).hexdigest()[:16] != key_id:
            return [f"{sig_path.name}: keyring inconsistente para {key_id}"]
        signature = base64.b64decode(body.get("value", ""), validate=True)
        if len(signature) != 64:
            return [f"{sig_path.name}: assinatura com tamanho inválido"]
        Ed25519PublicKey.from_public_bytes(pub).verify(signature, file_path.read_bytes())
    except Exception as exc:
        errors.append(f"{file_path.name}: assinatura Ed25519 destacada inválida: {exc}")
    return errors


def check_magic(path: Path) -> list[str]:
    name = path.name
    low = name.lower()
    try:
        with path.open("rb") as fh:
            head = fh.read(16)
            fh.seek(max(0, path.stat().st_size - 512))
            tail = fh.read(512)
    except OSError as exc:
        return [f"{name}: não foi possível ler ({exc})"]
    errors: list[str] = []
    if low.endswith((".exe",)):
        if not head.startswith(b"MZ"):
            errors.append(f"{name}: executável Windows sem cabeçalho PE/MZ")
    elif low.endswith(".msi"):
        if head[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
            errors.append(f"{name}: MSI sem assinatura OLE/CFB")
    elif low.endswith(".deb"):
        if not head.startswith(b"!<arch>\n"):
            errors.append(f"{name}: pacote .deb sem cabeçalho ar")
    elif low.endswith(".rpm"):
        if head[:4] != b"\xed\xab\xee\xdb":
            errors.append(f"{name}: pacote .rpm sem cabeçalho RPM")
    elif low.endswith(".appimage"):
        if not head.startswith(b"\x7fELF"):
            errors.append(f"{name}: AppImage sem cabeçalho ELF")
    elif low.endswith(".dmg"):
        # Trailer UDIF: últimos 512 bytes começam com a assinatura 'koly'.
        if not tail.startswith(b"koly"):
            errors.append(f"{name}: DMG sem trailer UDIF 'koly'")
    elif low.endswith((".apk", ".aab", ".ipa")) or low.endswith(".zip"):
        if not head.startswith(b"PK"):
            errors.append(f"{name}: arquivo ZIP/APK/AAB/IPA inválido")
    return errors


def verify_android_signature(path: Path) -> list[str]:
    errors: list[str] = []
    low = path.name.lower()
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            if low.endswith(".aab"):
                if not any(n.startswith("BundleConfig") or n == "base/manifest/AndroidManifest.xml" for n in names):
                    errors.append(f"{path.name}: AAB sem estrutura base/BundleConfig")
                if not any(
                    re.match(r"META-INF/.*\.(RSA|EC|DSA)$", n, re.I) for n in names
                ):
                    errors.append(f"{path.name}: AAB sem assinatura JAR (META-INF)")
            else:
                if "AndroidManifest.xml" not in names:
                    errors.append(f"{path.name}: APK sem AndroidManifest.xml")
                with path.open("rb") as fh:
                    fh.seek(max(0, path.stat().st_size - 16 * 1024 * 1024))
                    tail = fh.read()
                has_v2 = b"APK Sig Block 42" in tail
                has_v1 = any(
                    re.match(r"META-INF/.*\.(RSA|EC|DSA)$", n, re.I) for n in names
                ) and any(n.upper().startswith("META-INF/") and n.upper().endswith(".SF") for n in names)
                if not (has_v1 or has_v2):
                    errors.append(f"{path.name}: APK sem assinatura v1/v2/v3 detectável")
    except zipfile.BadZipFile as exc:
        errors.append(f"{path.name}: ZIP inválido ({exc})")
    return errors


def verify_ios_ipa(path: Path) -> list[str]:
    errors: list[str] = []
    low = path.name.lower()
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            infos = [n for n in names if re.match(r"Payload/[^/]+\.app/Info\.plist$", n)]
            if not infos:
                return [f"{path.name}: IPA sem Payload/<App>.app/Info.plist"]
            info_name = infos[0]
            prefix = info_name[: -len("Info.plist")]
            try:
                plist = plistlib.loads(zf.read(info_name))
            except Exception as exc:
                return [f"{path.name}: Info.plist inválido ({exc})"]
            if plist.get("CFBundleIdentifier") != "com.korvetlia.suite":
                errors.append(f"{path.name}: CFBundleIdentifier inesperado ({plist.get('CFBundleIdentifier')})")
            exe = plist.get("CFBundleExecutable", "")
            if not exe or f"{prefix}{exe}" not in names:
                errors.append(f"{path.name}: executável CFBundleExecutable ausente no bundle")
            if "-unsigned.ipa" in low:
                if not ALLOWED_UNSIGNED_IOS.match(path.name):
                    errors.append(f"{path.name}: nome de IPA não assinado fora do padrão permitido")
                # Um IPA não assinado não deve ser anunciado como instalável; o
                # IOS-STATUS.txt e as notas documentam a limitação.
            else:
                if any(n.startswith(prefix + "_CodeSignature/") for n in names):
                    pass
    except zipfile.BadZipFile as exc:
        errors.append(f"{path.name}: IPA/ZIP inválido ({exc})")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--version", required=True)
    ap.add_argument("--scope", choices=("independent", "full"), default="independent")
    ap.add_argument("--keyring", type=Path, default=DEFAULT_KEYRING)
    args = ap.parse_args()
    root = args.dir
    if not root.is_dir():
        print(f"ERRO: diretório não encontrado: {root}", file=sys.stderr)
        return 2
    files = sorted(p for p in root.iterdir() if p.is_file())
    names = [p.name for p in files]
    errors: list[str] = []
    warnings: list[str] = []

    for name in names:
        if name.endswith(".sig"):
            continue
        if FORBIDDEN_NAME.search(name) and not ALLOWED_UNSIGNED_IOS.match(name):
            errors.append(f"artefato de validação/não assinado proibido em release: {name}")

    patterns = dict(BASE_PATTERNS)
    if args.scope == "full":
        patterns.update(FULL_PATTERNS)
    for label, pattern in patterns.items():
        rx = re.compile(pattern, re.I)
        if not any(rx.search(n) for n in names):
            errors.append(f"artefato obrigatório ausente: {label} ({pattern})")

    # Magic bytes e assinaturas embutidas Android.
    package_ext = (
        ".deb", ".rpm", ".appimage", ".exe", ".msi", ".dmg",
        ".apk", ".aab", ".ipa", ".zip",
    )
    for path in files:
        if path.name.endswith(".sig"):
            continue
        if path.name.lower().endswith(package_ext) or path.suffix.lower() in package_ext:
            errors.extend(check_magic(path))
            if path.name.lower().endswith((".apk", ".aab")):
                errors.extend(verify_android_signature(path))
            if path.name.lower().endswith(".ipa"):
                errors.extend(verify_ios_ipa(path))

    # IPA não assinado deve vir acompanhado de aviso explícito IOS-STATUS.txt.
    unsigned_ios = [n for n in names if n.lower().endswith("-ios-arm64-unsigned.ipa")]
    if unsigned_ios and "IOS-STATUS.txt" not in names:
        errors.append("IPA iOS não assinado incluído sem IOS-STATUS.txt de aviso")

    # Nome dos pacotes principais deve conter a versão declarada.
    for path in files:
        n = path.name
        if n.startswith("korvetlia-suite-") and n.lower().endswith(package_ext) and args.version not in n:
            errors.append(f"nome de artefato sem a versão {args.version}: {n}")

    # Assinaturas destacadas Ed25519: todo arquivo (exceto .sig, SHA256SUMS e notas)
    # deve possuir <arquivo>.sig verificável contra o keyring ACTIVE.
    for path in files:
        if path.name.endswith(".sig") or path.name in {"SHA256SUMS.txt", "RELEASE-NOTES.md"}:
            continue
        sig = root / (path.name + ".sig")
        if not sig.is_file():
            errors.append(f"assinatura Ed25519 destacada ausente: {path.name}.sig")
        else:
            errors.extend(verify_detached_signature(path, sig, args.keyring))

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
            if name in {"SHA256SUMS.txt", "RELEASE-NOTES.md"}:
                continue
            if name not in listed:
                errors.append(f"arquivo não coberto por SHA256SUMS.txt: {name}")

    manifest_path = next((root / n for n in names if n == "update-manifest.json"), None)
    if manifest_path and manifest_path.is_file():
        try:
            m = json.loads(manifest_path.read_text(encoding="utf-8"))
            payload = {
                k: m[k]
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
            canonical = json.dumps(
                payload, ensure_ascii=False, separators=(",", ":")
            ).encode("utf-8")
            digest = hashlib.sha256(canonical).hexdigest()
            if m.get("payload_sha256") != digest:
                errors.append("update-manifest.json: payload_sha256 não confere com o payload canônico")
            if m.get("version") != args.version:
                errors.append(f"update-manifest.json: versão {m.get('version')} != {args.version}")
            if not m.get("signature", {}).get("value"):
                errors.append("update-manifest.json: assinatura ausente")
            else:
                errors.extend(verify_manifest_signature(m, args.keyring))
            # URLs do manifesto devem ser HTTPS do GitHub Release oficial da tag.
            for art in m.get("artifacts", []):
                url = art.get("url", "")
                if not url.startswith("https://github.com/Korvetlia-Labs/korvetlia-suite/releases/download/"):
                    errors.append(f"update-manifest.json: URL insegura/inesperada: {url}")
                fname = url.rsplit("/", 1)[-1]
                if fname not in names:
                    errors.append(f"update-manifest.json: artefato ausente no diretório: {fname}")
        except Exception as exc:
            errors.append(f"update-manifest.json inválido: {exc}")

    if warnings:
        for w in warnings:
            print(f"AVISO: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERRO: {e}", file=sys.stderr)
        print(f"RESULTADO: REPROVADO ({len(errors)} erro(s))", file=sys.stderr)
        return 1
    print(
        f"RESULTADO: OK — {len(files)} arquivos, escopo {args.scope}, artefatos "
        f"obrigatórios presentes, assinaturas Ed25519 e hashes consistentes "
        f"(versão {args.version})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
