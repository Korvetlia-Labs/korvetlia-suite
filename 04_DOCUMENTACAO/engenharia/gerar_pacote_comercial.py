#!/usr/bin/env python3
"""Gera o pacote comercial imutável em 05_VERSOES_COMERCIAIS/vX.Y.Z/ (nunca sobrescreve)."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]  # korvetlia-suite
SUITE = REPO / "01_PRODUCAO" / "KORVETLIA_SUITE"
VERSION = "1.0.0"
PKG = REPO / "05_VERSOES_COMERCIAIS" / f"v{VERSION}"
LM = REPO.parent / "korvetlia-suite-license-manager"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def copy(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    else:
        shutil.copy2(src, dst)


def main():
    if PKG.exists():
        raise SystemExit(f"Versão comercial já existe e é imutável: {PKG}. Crie uma nova versão.")
    PKG.mkdir(parents=True)
    # arquivos oficiais
    copy(REPO / "02_BUILD/excel/KORVETLIA-SUITE.xlsx", PKG / "KORVETLIA-SUITE.xlsx")
    copy(REPO / "02_BUILD/libreoffice/KORVETLIA-SUITE.ods", PKG / "KORVETLIA-SUITE.ods")
    copy(REPO / "04_DOCUMENTACAO/usuario/MANUAL-COMPLETO.pdf", PKG / "MANUAL.pdf")
    copy(REPO / "EULA.md", PKG / "EULA.md")
    copy(REPO / "LICENSE-PROPRIETARIA.md", PKG / "LICENSE-PROPRIETARIA.md")
    copy(REPO / "CHANGELOG.md", PKG / "CHANGELOG.md")
    copy(REPO / "ROADMAP.md", PKG / "ROADMAP.md")
    copy(REPO / "04_DOCUMENTACAO", PKG / "DOCUMENTACAO")
    copy(REPO / "00_REFERENCIAS/IDENTIDADE_VISUAL", PKG / "REFERENCIAS/IDENTIDADE_VISUAL")
    # exemplos sintéticos
    copy(REPO / "02_BUILD/excel/KORVETLIA-SUITE-DEMONSTRACAO-RECALC.xlsx", PKG / "EXEMPLOS/KORVETLIA-SUITE-DEMONSTRACAO.xlsx")
    copy(REPO / "02_BUILD/libreoffice/KORVETLIA-SUITE-DEMONSTRACAO.ods", PKG / "EXEMPLOS/KORVETLIA-SUITE-DEMONSTRACAO.ods")
    (PKG / "EXEMPLOS/LEIA-ME.txt").write_text(
        "ATENÇÃO: os arquivos desta pasta contêm DADOS SINTÉTICOS/FICTÍCIOS criados exclusivamente para "
        "demonstração, treinamento e testes. Não representam dados reais de clientes ou empresas e não devem "
        "ser usados como base de negócio. O produto oficial é KORVETLIA-SUITE.xlsx / KORVETLIA-SUITE.ods.\n",
        encoding="utf-8",
    )
    # ferramentas (CLI mínima funcional com vendor e schema)
    f = PKG / "FERRAMENTAS"
    copy(SUITE / "interfaces/intercambio.py", f / "interfaces/intercambio.py")
    copy(SUITE / "interfaces/modelos", f / "interfaces/modelos")
    copy(SUITE / "generators/_vendor", f / "generators/_vendor")
    for rel in ["kvgen/__init__.py", "kvgen/model.py", "kvgen/validators.py", "kvgen/sheets_config.py"]:
        copy(SUITE / "generators" / rel, f / "generators" / rel)
    copy(SUITE / "data_model/schema.json", f / "data_model/schema.json")
    (f / "LEIA-ME.txt").write_text(
        "CLI de intercâmbio (offline): python3 FERRAMENTAS/interfaces/intercambio.py --help\n"
        "Requer Python 3.10+; openpyxl vendorizado em generators/_vendor; modelos CSV em interfaces/modelos.\n",
        encoding="utf-8",
    )
    # licenciamento cliente
    lic = PKG / "LICENCIAMENTO"
    copy(REPO / "01_PRODUCAO/UOL_LICENSING/integrations", lic / "integrations")
    copy(REPO / "01_PRODUCAO/UOL_LICENSING/schemas", lic / "schemas")
    copy(REPO / "01_PRODUCAO/UOL_LICENSING/docs", lic / "docs")
    copy(REPO / "01_PRODUCAO/UOL_LICENSING/keys", lic / "keys")
    copy(REPO / "01_PRODUCAO/UOL_LICENSING/tests", lic / "tests")
    copy(REPO / "01_PRODUCAO/UOL_LICENSING/README.md", lic / "README.md")
    agent_src = LM / "target/release/uol-agent"
    if agent_src.exists():
        copy(agent_src, lic / "uol-agent/uol-agent-linux-x86_64")
        copy(LM / "THIRD_PARTY_NOTICES.md", lic / "uol-agent/THIRD_PARTY_NOTICES.md")
        copy(LM / "LICENSE-PROPRIETARIA.md", lic / "uol-agent/LICENSE-PROPRIETARIA.md")
        (lic / "uol-agent/LEIA-ME.txt").write_text(
            "UOL Agent — binário Linux x86_64 (cliente). Não contém chave privada. "
            "Uso: ./uol-agent-linux-x86_64 --help. Para ativar, informe o keyring público (--keyring) "
            "fornecido pelo suporte; o pacote não embute chave pública de produção. "
            "Em Windows/macOS, obtenha o binário correspondente junto ao suporte. "
            "Licença proprietária; avisos de terceiros neste diretório.\n",
            encoding="utf-8",
        )
    # README do pacote
    (PKG / "LEIA-ME.md").write_text(
        "# KORVETLIA SUITE v1.0.0 — Pacote Comercial\n\n"
        "**KORVETLIA SUITE — Gestão Empresarial Integrada**  \n"
        "Titularidade: Korvetlia · Contato oficial: jonathandebritolabs@gmail.com  \n"
        "Licença: **PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.**\n\n"
        "## Conteúdo\n\n"
        "- `KORVETLIA-SUITE.xlsx` — planilha oficial para Microsoft Excel (121 abas).\n"
        "- `KORVETLIA-SUITE.ods` — planilha oficial para LibreOffice Calc (mesmo modelo lógico, recalculada no LibreOffice).\n"
        "- `MANUAL.pdf` — Manual Completo (também disponível em Markdown em `DOCUMENTACAO/usuario/`).\n"
        "- `DOCUMENTACAO/` — manual, guia rápido, dicionário de dados, fórmulas e calculadoras, arquitetura, compatibilidade, segurança/privacidade, licenciamento, política comercial, termos, suporte, instalação, solução de problemas, testes e histórico.\n"
        "- `EULA.md`, `LICENSE-PROPRIETARIA.md`, `CHANGELOG.md`, `ROADMAP.md`.\n"
        "- `EXEMPLOS/` — arquivo de demonstração com **dados fictícios** (não é o produto oficial).\n"
        "- `FERRAMENTAS/` — CLI offline de importação/exportação/backup (`intercambio.py`), 14 modelos CSV UTF-8, openpyxl vendorizado (MIT) e schema.\n"
        "- `LICENCIAMENTO/` — adaptadores Excel/LibreOffice, esquemas JSON, documentação UOL e binário cliente `uol-agent` Linux x86_64 (sem chave privada).\n"
        "- `REFERENCIAS/IDENTIDADE_VISUAL/` — logotipos originais e tokens.\n"
        "- `MANIFESTO.json` e `SHA256SUMS.txt` — inventário, tamanhos e hashes SHA-256.\n\n"
        "## Primeiros passos\n\n"
        "1. Verifique a integridade: `sha256sum -c SHA256SUMS.txt` (ou `Get-FileHash`/`certutil` no Windows).\n"
        "2. Abra `KORVETLIA-SUITE.xlsx` (Excel) ou `KORVETLIA-SUITE.ods` (LibreOffice).\n"
        "3. Leia `DOCUMENTACAO/usuario/GUIA-RAPIDO.md` e a aba `00_AJUDA`.\n"
        "4. Ajuste `00_CONFIG`, cadastros `00_*`, produtos/serviços e comece a operar.\n"
        "5. Para treinar, use os arquivos de `EXEMPLOS/` (dados fictícios).\n"
        "6. Backup: `python3 FERRAMENTAS/interfaces/intercambio.py backup --planilha KORVETLIA-SUITE.xlsx --destino BACKUPS/`.\n"
        "7. Licenciamento: consulte `LICENCIAMENTO/README.md` e `DOCUMENTACAO/licenciamento/ATIVACAO-PASSO-A-PASSO.md`.\n\n"
        "## Avisos importantes\n\n"
        "- Software proprietário; uso conforme EULA. Não é software livre.\n"
        "- Offline First: sem telemetria, sem envio automático de dados, sem conta em nuvem.\n"
        "- O arquivo de planilha não é criptografado; proteção de planilha não é criptografia. Faça backups.\n"
        "- Testado com recálculo real no LibreOffice Calc 26.2 (Linux). Excel Desktop, OnlyOffice, WPS e aplicativos móveis não foram testados neste ambiente; consulte `DOCUMENTACAO/compatibilidade/COMPATIBILIDADE.md`.\n"
        "- O controle fiscal é gerencial (não emite documentos fiscais nem transmite declarações); pessoas não substitui folha oficial; DRE é gerencial.\n"
        "- O License Manager (administrativo) e chaves privadas NÃO fazem parte deste pacote.\n\n"
        "Contato oficial: **jonathandebritolabs@gmail.com**.\n",
        encoding="utf-8",
    )
    # manifesto + sha256
    files = sorted([p for p in PKG.rglob("*") if p.is_file()])
    entries = []
    lines = []
    for p in files:
        rel = p.relative_to(PKG).as_posix()
        entries.append({"path": rel, "size": p.stat().st_size, "sha256": sha256(p)})
        lines.append(f"{sha256(p)}  {rel}")
    manifest = {
        "product": "KORVETLIA SUITE", "version": VERSION, "release_date": "2026-12-29",
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "license": "PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.", "owner": "Korvetlia",
        "contact": "jonathandebritolabs@gmail.com", "files": entries,
        "notes": "Pacote comercial congelado e imutável. Verifique SHA256SUMS.txt antes do uso.",
    }
    (PKG / "MANIFESTO.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # incluir o próprio manifesto no SHA256SUMS
    mhash = sha256(PKG / "MANIFESTO.json")
    lines.append(f"{mhash}  MANIFESTO.json")
    (PKG / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Pacote comercial gerado:", PKG)
    print("Arquivos:", len(files) + 1)


if __name__ == "__main__":
    main()
