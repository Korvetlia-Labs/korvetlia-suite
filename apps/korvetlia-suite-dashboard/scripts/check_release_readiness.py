#!/usr/bin/env python3
"""Verifica (somente nomes) se os segredos comerciais necessários existem no GitHub Actions.

Nunca lê nem imprime valores de segredos: consulta apenas `gh secret list` (nomes) e
compara com a lista obrigatória. Também registra os segredos ainda ausentes por área.
Uso: python3 check_release_readiness.py [--repo Korvetlia-Labs/korvetlia-suite] [--json]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

REQUIRED = {
    "android_build": [
        "ANDROID_KEYSTORE_BASE64",
        "ANDROID_KEYSTORE_PASSWORD",
        "ANDROID_KEY_ALIAS",
        "ANDROID_KEY_PASSWORD",
    ],
    "windows_build": ["WINDOWS_CERT_PFX_BASE64", "WINDOWS_CERT_PASSWORD"],
    "apple_build_ios": [
        "APPLE_CERTIFICATE_P12_BASE64",
        "APPLE_CERTIFICATE_PASSWORD",
        "APPLE_SIGNING_IDENTITY",
        "APPLE_TEAM_ID",
        "IOS_PROVISIONING_PROFILE_BASE64",
        "IOS_PROVISIONING_PROFILE_SPECIFIER",
    ],
    "macos_notarization": [
        "APPLE_ID",
        "APPLE_APP_SPECIFIC_PASSWORD",
        "APPLE_TEAM_ID",
    ],
    "updater_signing": ["UPDATER_PRIVATE_KEY_PEM"],
    "store_publishing": [
        "GOOGLE_PLAY_SERVICE_ACCOUNT_JSON",
        "APP_STORE_CONNECT_API_KEY_P8",
        "APP_STORE_CONNECT_KEY_ID",
        "APP_STORE_CONNECT_ISSUER_ID",
    ],
}


def list_secret_names(repo: str) -> set[str]:
    proc = subprocess.run(
        ["gh", "secret", "list", "-R", repo, "--json", "name"],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(proc.stdout)
    return {item["name"] for item in data}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default="Korvetlia-Labs/korvetlia-suite")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        present = list_secret_names(args.repo)
    except Exception as exc:
        print(f"erro ao consultar segredos via gh: {exc}", file=sys.stderr)
        return 2
    result = {}
    missing_any = False
    for area, names in REQUIRED.items():
        missing = [n for n in names if n not in present]
        result[area] = {
            "present": [n for n in names if n in present],
            "missing": missing,
            "ready": not missing,
        }
        if missing:
            missing_any = True
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Repositório: {args.repo}")
        for area, info in result.items():
            status = "PRONTO" if info["ready"] else "BLOQUEADO"
            print(f"- {area}: {status}")
            if info["present"]:
                print(f"    presentes: {', '.join(info['present'])}")
            if info["missing"]:
                print(f"    ausentes: {', '.join(info['missing'])}")
    return 0 if not missing_any else 1


if __name__ == "__main__":
    raise SystemExit(main())
