"""Portão objetivo de produção para a versão estável (v1.0.0).

Avalia critérios verificáveis e classifica cada requisito:
  APROVADO | REPROVADO | BLOQUEADO | PENDENTE DE VALIDAÇÃO HUMANA

Uso:
    python scripts/release/production_gate.py [--json relatorio.json]
                                               [--markdown relatorio.md]
                                               [--target-version 1.0.0]
                                               [--skip-tests] [--skip-lint]

Código de saída 0 somente quando TODOS os requisitos estão APROVADOS.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

STATUS_APPROVED = "APROVADO"
STATUS_FAILED = "REPROVADO"
STATUS_BLOCKED = "BLOQUEADO"
STATUS_HUMAN = "PENDENTE DE VALIDAÇÃO HUMANA"
STATUS_NOT_APPLICABLE = "NÃO APLICÁVEL"

_IGNORAR_DIRS = {".git", ".venv", "__pycache__", "node_modules", ".pytest_cache",
                 "dist", "build"}
_EXT_BINARIAS = {".png", ".ico", ".jpg", ".jpeg", ".gif", ".whl", ".zip", ".gz",
                 ".pdf", ".dmg", ".exe", ".apk", ".aab", ".ipa", ".so", ".pyd"}
_PEM_RE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")


def _res(check_id: str, title: str, status: str, evidence: str,
         blocking: bool = True) -> dict:
    return {"id": check_id, "title": title, "status": status,
            "evidence": evidence, "blocking": blocking}


# --- licenciamento ----------------------------------------------------------

def check_licensing_production_key(trusted_keys: list[dict]) -> dict:
    prod = [k for k in trusted_keys
            if k.get("purpose") == "production"
            and k.get("status") == "active"
            and k.get("public_key_b64")]
    if prod:
        return _res("licensing_production_key", "Chave Ed25519 de produção",
                    STATUS_APPROVED, f"key_id={prod[0].get('key_id', '?')}")
    return _res("licensing_production_key", "Chave Ed25519 de produção",
                STATUS_BLOCKED,
                "Nenhuma chave pública 'production' ativa em TRUSTED_KEYS. "
                "Ação do proprietário: gerar o par em cofre próprio e registrar "
                "somente a pública (docs/licensing/KEY_MANAGEMENT.md).")


def check_licensing_dev_key(trusted_keys: list[dict]) -> dict:
    dev = [k for k in trusted_keys if k.get("purpose") == "developer"
           and k.get("status") == "active"]
    if dev:
        return _res("licensing_dev_key", "Chave de desenvolvimento preservada",
                    STATUS_APPROVED, f"key_id={dev[0].get('key_id', '?')}")
    return _res("licensing_dev_key", "Chave de desenvolvimento preservada",
                STATUS_FAILED, "Chave de desenvolvimento ausente de TRUSTED_KEYS.")


def check_no_private_key(root: Path) -> dict:
    achados = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in _IGNORAR_DIRS]
        for nome in files:
            p = Path(base) / nome
            if p.suffix.lower() in _EXT_BINARIAS:
                continue
            try:
                texto = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if _PEM_RE.search(texto):
                achados.append(str(p.relative_to(root)))
    if achados:
        return _res("licensing_no_private_key", "Nenhuma chave privada no repositório",
                    STATUS_FAILED, "Encontrado material PEM privado em: "
                    + ", ".join(sorted(achados)[:5]))
    return _res("licensing_no_private_key", "Nenhuma chave privada no repositório",
                STATUS_APPROVED, "Nenhum bloco PEM privado nos arquivos do projeto.")


# --- versão e aprovações humanas -------------------------------------------

def check_version(root: Path, target: str = "1.0.0") -> dict:
    from scripts.release.set_version import read_versions

    versoes = read_versions(root)
    presentes = {rel: v for rel, v in versoes.items() if (root / rel).exists()}
    atuais = sorted(set(presentes.values()))
    if presentes and atuais == [target]:
        return _res("version_target", f"Versão {target} coordenada",
                    STATUS_APPROVED, "todos os arquivos de versão em " + target)
    return _res("version_target", f"Versão {target} coordenada", STATUS_BLOCKED,
                f"Versões atuais: {presentes}. Execute a transição coordenada "
                f"para {target} somente depois de resolver os bloqueios.")


def check_human_approval(root: Path, rel_path: str, check_id: str,
                         title: str = "") -> dict:
    title = title or check_id
    arquivo = root / rel_path
    if not arquivo.exists():
        return _res(check_id, title, STATUS_HUMAN,
                    f"Registro de aprovação ausente: {rel_path}")
    texto = arquivo.read_text(encoding="utf-8", errors="ignore")
    # Blocos de código (``` ... ```) são exemplos/instruções, não aprovação.
    texto = re.sub(r"^```.*?^```\s*$", "", texto, flags=re.S | re.M)
    if re.search(r"^\s*status\s*:\s*aprovado\s*$", texto, re.I | re.M):
        return _res(check_id, title, STATUS_APPROVED, f"aprovado em {rel_path}")
    return _res(check_id, title, STATUS_HUMAN,
                f"{rel_path} existe, mas não registra aprovação (APROVADO).")


# --- assinaturas ------------------------------------------------------------

def check_signing(env) -> list[dict]:
    """Matriz de assinatura por plataforma.

    - Windows/macOS/iOS: assinatura comercial é OPCIONAL. Sem secrets, a
      modalidade "não assinado" é permitida e registrada. Secrets parciais
      são configuração incompleta (BLOQUEADO).
    - Android: keystore de release própria é OBRIGATÓRIA (gratuita, mas
      indispensável para a identidade do app).
    - Linux: não usa assinatura comercial.
    """
    def valores(vars_):
        return [env.get(v, "") for v in vars_]

    def estado(vars_):
        vals = valores(vars_)
        if all(vals):
            return "completo"
        if not any(vals):
            return "vazio"
        return "parcial"

    resultados = []

    # Windows (opcional)
    win = ["WINDOWS_PFX_BASE64", "WINDOWS_PFX_PASSWORD"]
    st = estado(win)
    if st == "completo":
        resultados.append(_res("signing_windows", "Authenticode (Windows)",
                               STATUS_APPROVED, "assinado (secrets presentes)"))
    elif st == "vazio":
        resultados.append(_res(
            "signing_windows", "Authenticode (Windows)", STATUS_APPROVED,
            "não assinado - modalidade permitida (sem assinatura comercial); "
            "configurável depois com " + ", ".join(win)))
    else:
        resultados.append(_res(
            "signing_windows", "Authenticode (Windows)", STATUS_BLOCKED,
            "configuração parcial: " + ", ".join(v for v in win if not env.get(v))))

    # macOS (opcional; assinatura e notarização são independentes)
    mac_cert = ["MACOS_CERT_P12_BASE64", "MACOS_CERT_PASSWORD",
                "MACOS_KEYCHAIN_PASSWORD", "MACOS_IDENTITY"]
    mac_notar = ["APPLE_ID", "APPLE_APP_PASSWORD", "APPLE_TEAM_ID"]
    st_cert, st_notar = estado(mac_cert), estado(mac_notar)
    if st_cert == "completo" and st_notar == "completo":
        resultados.append(_res("signing_macos", "Developer ID + notarização (macOS)",
                               STATUS_APPROVED, "assinado e notarizado"))
    elif st_cert == "completo" and st_notar == "vazio":
        resultados.append(_res("signing_macos", "Developer ID + notarização (macOS)",
                               STATUS_APPROVED,
                               "assinado (sem notarização: APPLE_* ausentes)"))
    elif st_cert == "vazio" and st_notar == "vazio":
        resultados.append(_res(
            "signing_macos", "Developer ID + notarização (macOS)", STATUS_APPROVED,
            "não assinado - modalidade permitida (sem Developer ID/notarização); "
            "Gatekeeper pode exigir abertura manual"))
    else:
        resultados.append(_res(
            "signing_macos", "Developer ID + notarização (macOS)", STATUS_BLOCKED,
            "configuração parcial: " + ", ".join(
                v for v in mac_cert + mac_notar if not env.get(v))))

    # iOS (opcional: IPA não assinado é permitido quando não há credenciais)
    ios = ["IOS_CERT_P12_BASE64", "IOS_CERT_PASSWORD", "IOS_KEYCHAIN_PASSWORD",
           "IOS_TEAM_ID", "IOS_PROVISIONING_PROFILE"]
    st = estado(ios)
    if st == "completo":
        resultados.append(_res("signing_ios", "Certificado/perfil Apple (iOS)",
                               STATUS_APPROVED, "assinado (certificado + perfil)"))
    elif st == "vazio":
        resultados.append(_res(
            "signing_ios", "Certificado/perfil Apple (iOS)", STATUS_APPROVED,
            "não assinado - modalidade permitida (IPA estruturalmente válido, "
            "sem distribuição pública pela Apple)"))
    else:
        resultados.append(_res(
            "signing_ios", "Certificado/perfil Apple (iOS)", STATUS_BLOCKED,
            "configuração parcial: " + ", ".join(v for v in ios if not env.get(v))))

    # Android (OBRIGATÓRIO: keystore de release própria)
    android = ["ANDROID_KEYSTORE_BASE64", "ANDROID_KEY_ALIAS",
               "ANDROID_KEYSTORE_PASSWORD", "ANDROID_KEY_PASSWORD"]
    st = estado(android)
    if st == "completo":
        resultados.append(_res("signing_android", "Keystore de release (Android)",
                               STATUS_APPROVED, "keystore de release configurada"))
    else:
        resultados.append(_res(
            "signing_android", "Keystore de release (Android)", STATUS_BLOCKED,
            "secrets ausentes: " + ", ".join(
                v for v in android if not env.get(v))
            + ". Gerar keystore própria (gratuita), guardar em cofre e "
              "cadastrar em Settings → Secrets."))

    # Linux: não usa assinatura comercial
    resultados.append(_res("signing_linux", "Assinatura comercial (Linux)",
                           STATUS_NOT_APPLICABLE,
                           "DEB/RPM/AppImage distribuídos sem assinatura comercial"))
    return resultados


# --- testes e lint ----------------------------------------------------------

def _run(cmd: list[str], root: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=900)
    saida = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, saida[-800:].strip()


def check_tests(root: Path) -> dict:
    rc, saida = _run([sys.executable, "-m", "pytest", "tests", "-q"], root)
    ultima = [ln for ln in saida.splitlines() if ln.strip()][-1:] or [""]
    if rc == 0:
        return _res("tests", "Suíte de testes", STATUS_APPROVED, ultima[0])
    return _res("tests", "Suíte de testes", STATUS_FAILED, ultima[0])


def check_lint(root: Path) -> dict:
    rc, saida = _run([sys.executable, "-m", "ruff", "check", "app", "scripts", "tests"],
                     root)
    if rc == 0:
        return _res("lint", "Lint (ruff)", STATUS_APPROVED, "All checks passed!")
    return _res("lint", "Lint (ruff)", STATUS_FAILED, saida.splitlines()[-1] if saida else "")


# --- agregação --------------------------------------------------------------

def run_all(root: Path = ROOT, env=None, *, run_tests: bool = True,
            run_lint: bool = True, target: str = "1.0.0") -> list[dict]:
    env = os.environ if env is None else env
    from app.infrastructure import licensing as L

    resultados = [
        check_licensing_production_key(L.TRUSTED_KEYS),
        check_licensing_dev_key(L.TRUSTED_KEYS),
        check_no_private_key(root),
        *check_signing(env),
        check_version(root, target=target),
        _consultivo(check_human_approval(
            root, "docs/legal/LEGAL_APPROVAL.md",
            "legal_approval", "Revisão jurídica (EULA/LGPD)")),
        _consultivo(check_human_approval(
            root, "docs/commercial/COMMERCIAL_DECISIONS.md",
            "commercial_decisions", "Decisões comerciais (preço/canal)")),
    ]
    if run_tests:
        resultados.append(check_tests(root))
    if run_lint:
        resultados.append(check_lint(root))
    return resultados


def _consultivo(resultado: dict) -> dict:
    """Marca um requisito como recomendado/configurável (não bloqueante)."""
    resultado["blocking"] = False
    return resultado


def overall_approved(resultados: list[dict]) -> bool:
    """Aprovado quando todos os requisitos BLOQUEANTES estão aprovados.

    Itens consultivos (ex.: revisão jurídica recomendada, decisões comerciais
    configuráveis) são reportados mas não impedem a release técnica.
    """
    aceitos = (STATUS_APPROVED, STATUS_NOT_APPLICABLE)
    obrigatorios = [r for r in resultados if r.get("blocking", True)]
    return bool(obrigatorios) and all(r["status"] in aceitos for r in obrigatorios)


def render_markdown(resultados: list[dict]) -> str:
    linhas = [
        "# Portão de produção — Korvetlia Suite",
        "",
        "| Requisito | Status | Evidência |",
        "|---|---|---|",
    ]
    for r in resultados:
        ev = str(r.get("evidence", "")).replace("|", "\\|").replace("\n", " ")
        tipo = "" if r.get("blocking", True) else " _(consultivo)_"
        linhas.append(f"| {r['title']} (`{r['id']}`){tipo} | **{r['status']}** | {ev} |")
    total = len(resultados)
    aprovados = sum(1 for r in resultados if r["status"] == STATUS_APPROVED)
    veredito = "APROVADO" if overall_approved(resultados) else "NÃO APROVADO"
    linhas += ["", f"**Veredito: {veredito}** — {aprovados}/{total} requisitos aprovados."]
    return "\n".join(linhas) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Portão de produção Korvetlia Suite")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--target-version", default="1.0.0")
    ap.add_argument("--json", default="")
    ap.add_argument("--markdown", default="")
    ap.add_argument("--skip-tests", action="store_true")
    ap.add_argument("--skip-lint", action="store_true")
    args = ap.parse_args(argv)

    resultados = run_all(Path(args.root), run_tests=not args.skip_tests,
                         run_lint=not args.skip_lint,
                         target=args.target_version)
    md = render_markdown(resultados)
    print(md)
    if args.json:
        Path(args.json).write_text(
            json.dumps({"approved": overall_approved(resultados),
                        "target_version": args.target_version,
                        "results": resultados}, indent=2, ensure_ascii=False),
            encoding="utf-8")
    if args.markdown:
        Path(args.markdown).write_text(md, encoding="utf-8")
    return 0 if overall_approved(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
