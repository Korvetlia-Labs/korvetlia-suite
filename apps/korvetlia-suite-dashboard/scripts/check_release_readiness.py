#!/usr/bin/env python3
"""Verifica (somente nomes) a prontidão de release do Korvetlia Suite.

Nunca lê nem imprime valores de segredos: consulta apenas `gh secret list` (nomes).

Política de release (v0.4.0+):
- A **distribuição independente** (Windows/Linux/macOS/Android, com integridade
  SHA-256 + assinatura própria Ed25519 do manifesto/artefatos) depende apenas de:
  `android_build` (APK/AAB de produção assinados) e `updater_signing` (chave
  Ed25519 própria). Certificados comerciais pagos e contas de lojas NÃO são
  pré-requisitos para compilar, assinar com chave própria, testar ou distribuir.
- `windows_build` (Authenticode), `apple_build_ios` (assinatura/provisioning
  Apple), `macos_notarization` (notarização) e `store_publishing` (Google Play /
  App Store Connect) são **opcionais comerciais**: quando presentes habilitam
  assinatura reconhecida pelo SO e publicação em lojas; quando ausentes o build
  independente continua válido, com avisos documentados (SmartScreen/Gatekeeper).
- `--require-commercial` restaura o comportamento estrito para quem exige todos
  os segredos comerciais (ex.: pipeline de lojas).

Uso: python3 check_release_readiness.py [--repo Korvetlia-Labs/korvetlia-suite]
     [--json] [--require-commercial]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

REQUIRED_INDEPENDENT = {
    "android_build": [
        "ANDROID_KEYSTORE_BASE64",
        "ANDROID_KEYSTORE_PASSWORD",
        "ANDROID_KEY_ALIAS",
        "ANDROID_KEY_PASSWORD",
    ],
    "updater_signing": ["UPDATER_PRIVATE_KEY_PEM"],
}

OPTIONAL_COMMERCIAL = {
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
    ap.add_argument("--require-commercial", action="store_true")
    args = ap.parse_args()
    try:
        present = list_secret_names(args.repo)
    except Exception as exc:
        print(f"erro ao consultar segredos via gh: {exc}", file=sys.stderr)
        return 2

    def area_info(names: list[str]) -> dict:
        missing = [n for n in names if n not in present]
        return {
            "present": [n for n in names if n in present],
            "missing": missing,
            "ready": not missing,
        }

    result: dict = {}
    for area, names in REQUIRED_INDEPENDENT.items():
        result[area] = area_info(names)
        result[area]["requirement"] = "obrigatorio_distribuicao_independente"
    for area, names in OPTIONAL_COMMERCIAL.items():
        result[area] = area_info(names)
        result[area]["requirement"] = "opcional_comercial"

    independent_ready = all(result[a]["ready"] for a in REQUIRED_INDEPENDENT)
    commercial_ready = all(result[a]["ready"] for a in OPTIONAL_COMMERCIAL)
    result["scope_independent_ready"] = independent_ready
    result["scope_commercial_ready"] = commercial_ready
    result["scope_full_commercial_ready"] = independent_ready and commercial_ready

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Repositório: {args.repo}")
        print("== Distribuição independente (obrigatório) ==")
        for area in REQUIRED_INDEPENDENT:
            info = result[area]
            status = "PRONTO" if info["ready"] else "BLOQUEADO"
            print(f"- {area}: {status}")
            if info["present"]:
                print(f"    presentes: {', '.join(info['present'])}")
            if info["missing"]:
                print(f"    ausentes: {', '.join(info['missing'])}")
        print("== Assinatura comercial / lojas (opcional) ==")
        for area in OPTIONAL_COMMERCIAL:
            info = result[area]
            status = "DISPONÍVEL" if info["ready"] else "NÃO CONFIGURADO"
            print(f"- {area}: {status}")
            if info["present"]:
                print(f"    presentes: {', '.join(info['present'])}")
            if info["missing"]:
                print(f"    ausentes (não bloqueiam build independente): {', '.join(info['missing'])}")
        print(
            f"Distribuição independente: {'PRONTA' if independent_ready else 'BLOQUEADA'}; "
            f"comercial completa (SO/lojas): {'PRONTA' if commercial_ready else 'PARCIAL'}"
        )

    if not independent_ready:
        return 1
    if args.require_commercial and not commercial_ready:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
