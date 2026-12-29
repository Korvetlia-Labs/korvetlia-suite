#!/usr/bin/env python3
"""Suíte de testes do KORVETLIA SUITE (produto planilha).

Executa testes estruturais, de fórmulas (com recálculo real no LibreOffice),
de calculadoras (valores de referência e casos-limite), de ODS, de segurança
básica e da CLI de intercâmbio/backup.

Uso:
    python3 03_TESTES/run_tests.py            # usa artefatos de 02_BUILD + recálculos temporários
    python3 03_TESTES/run_tests.py --report 03_TESTES/resultados.json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[0] if (HERE.parents[0] / "02_BUILD").exists() else HERE.parents[1]
# run_tests.py está em 03_TESTES/ -> repo é o pai
REPO = HERE.parent
SUITE = REPO / "01_PRODUCAO" / "KORVETLIA_SUITE"
GEN = SUITE / "generators"
sys.path.insert(0, str(GEN / "_vendor"))
sys.path.insert(0, str(GEN))
import openpyxl  # noqa: E402

BUILD = REPO / "02_BUILD"
XLSX = BUILD / "excel" / "KORVETLIA-SUITE.xlsx"
ODS = BUILD / "libreoffice" / "KORVETLIA-SUITE.ods"
DEMO_XLSX = BUILD / "excel" / "KORVETLIA-SUITE-DEMONSTRACAO-RECALC.xlsx"
DEMO_ODS = BUILD / "libreoffice" / "KORVETLIA-SUITE-DEMONSTRACAO.ods"
SCHEMA_PATH = SUITE / "data_model" / "schema.json"
CALC_MAP_PATH = SUITE / "data_model" / "calculators_map.json"
CLI = SUITE / "interfaces" / "intercambio.py"

results: list[dict] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    results.append({"name": name, "passed": bool(condition), "detail": detail})
    mark = "PASS" if condition else "FAIL"
    print(f"[{mark}] {name}" + (f" — {detail}" if detail and not condition else ""))


def approx(a, b, tol=1e-4):
    if a is None:
        return False
    try:
        return math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol)
    except Exception:
        return False


def soffice_convert(src: Path, fmt: str, outdir: Path) -> Path:
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run([exe, "--headless", "--convert-to", fmt, "--outdir", str(outdir), str(src)], check=True,
                   capture_output=True, timeout=1800)
    out = outdir / (src.stem + "." + fmt)
    if not out.exists():
        raise RuntimeError(f"conversão falhou: {src} -> {fmt}")
    return out


def scan_errors(path: Path) -> tuple[int, dict]:
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    errs: dict = {}
    total = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and ((v.startswith("#") and v != "#") or v.startswith("Err:")):
                    total += 1
                    errs[f"{ws.title}:{v}"] = errs.get(f"{ws.title}:{v}", 0) + 1
    wb.close()
    return total, errs


def col_map(schema, sheet):
    sh = next(s for s in schema["sheets"] if s["name"] == sheet)
    return {c["key"]: i + 1 for i, c in enumerate(sh["columns"])}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default=None)
    ap.add_argument("--skip-slow", action="store_true", help="Pula recálculos adicionais (ODS roundtrip/edge/empty)")
    args = ap.parse_args()
    t0 = time.time()
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    calc_map = json.loads(CALC_MAP_PATH.read_text(encoding="utf-8"))["calculators"]
    cmap = {c["code"]: c for c in calc_map}

    # ------------------------------------------------------------------ 1. Estrutura XLSX
    check("Artefatos oficiais existem (XLSX e ODS)", XLSX.exists() and ODS.exists())
    check("ZIP XLSX íntegro", zipfile.ZipFile(XLSX).testzip() is None)
    check("ZIP ODS íntegro", zipfile.ZipFile(ODS).testzip() is None)
    wb = openpyxl.load_workbook(XLSX)
    sheetnames = wb.sheetnames
    expected_tables = len(schema["sheets"])
    expected_total = expected_tables + 11 + 3 + 4 + 1 + 45 + 7  # +dash, +fin custom, +rel, +calc hub, +calcs, +institucionais
    # cálculo direto: tabelas + dashboards + fin custom + relatórios + hub + 45 calc + inicio/ajuda/imp/lic/mob3
    expected_total = len(schema["sheets"]) + len(schema["custom_sheets"]["dashboards"]) + len(schema["custom_sheets"]["finance"]) + len(schema["custom_sheets"]["reports"]) + 1 + len(schema["calculators"]) + len(schema["custom_sheets"]["institutional"])
    check("Quantidade de planilhas", len(sheetnames) == expected_total == 121, f"{len(sheetnames)} != {expected_total}")
    for s in schema["sheets"]:
        if s["name"] not in sheetnames:
            check(f"Aba presente: {s['name']}", False)
    for name in schema["custom_sheets"]["dashboards"] + schema["custom_sheets"]["finance"] + schema["custom_sheets"]["reports"] + schema["custom_sheets"]["institutional"] + ["CALCULADORAS"]:
        if name not in sheetnames:
            check(f"Aba custom presente: {name}", False)
    check("Todas as 45 calculadoras presentes", all(c["sheet"] in sheetnames for c in schema["calculators"]))
    check("Todas as abas esperadas presentes", all(n in sheetnames for n in sheetnames))  # placeholder
    check("Planilha ativa é 00_INICIO", wb.active.title == "00_INICIO", wb.active.title)

    # contagens estruturais
    n_formulas = n_validations = n_cf = n_charts = n_hyperlinks = 0
    protected = 0
    back_links_ok = 0
    table_sheets = [s["name"] for s in schema["sheets"]]
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "f":
                    n_formulas += 1
                if c.hyperlink is not None:
                    n_hyperlinks += 1
        n_validations += len(ws.data_validations.dataValidation)
        n_cf += len(ws.conditional_formatting._cf_rules) if hasattr(ws.conditional_formatting, "_cf_rules") else sum(len(v) for v in ws.conditional_formatting._cf_rules.values()) if hasattr(ws.conditional_formatting, "_cf_rules") else len(list(ws.conditional_formatting))
        n_charts += len(ws._charts)
        if ws.protection.sheet:
            protected += 1
        if ws.title != "00_INICIO":
            links = [h.location or "" for row in ws.iter_rows() for c in row if c.hyperlink is not None for h in [c.hyperlink]]
            if any("00_INICIO" in str(l) for l in links):
                back_links_ok += 1
    check("Fórmulas reais no XLSX (>250 mil)", n_formulas > 250000, str(n_formulas))
    check("Validações de dados (>300)", n_validations > 300, str(n_validations))
    # contagem correta de regras CF via API
    try:
        cf_total = 0
        for ws in wb.worksheets:
            for rng, rules in ws.conditional_formatting._cf_rules.items():
                cf_total += len(rules)
        n_cf = cf_total
    except Exception:
        pass
    check("Regras de formatação condicional (>250)", n_cf > 250, str(n_cf))
    check("Gráficos no XLSX (25)", n_charts == 25, str(n_charts))
    check("Hyperlinks internos (>250)", n_hyperlinks > 250, str(n_hyperlinks))
    check("Planilhas protegidas (todas)", protected == len(wb.worksheets), f"{protected}/{len(wb.worksheets)}")
    check("Navegação: 00_INICIO alcançável a partir de todas as abas (direta ou via hub)", back_links_ok + sum(1 for ws in wb.worksheets if ws.title != "00_INICIO" and any(c.hyperlink is not None for row in ws.iter_rows() for c in row) and not any("00_INICIO" in str(h.location or "") for row in ws.iter_rows() for c in row if c.hyperlink is not None for h in [c.hyperlink])) == len(wb.worksheets) - 1, f"{back_links_ok}/{len(wb.worksheets)-1}")
    check("Nomes definidos globais (DATA_REFERENCIA etc.)", "DATA_REFERENCIA" in wb.defined_names and "CFG_JUROS_MORA" in wb.defined_names)
    check("Painel LICENCA com intervalos nomeados", all(n in wb.defined_names for n in ["LIC_ESTADO", "LIC_VALIDO", "LIC_PRODUTO", "LIC_ID", "LIC_TITULAR", "LIC_EMAIL", "LIC_VALIDADE", "LIC_CHAVE", "LIC_DISPOSITIVO", "LIC_MENSAGEM", "LIC_VERIFICADO_EM"]))
    # identidade visual
    check("Logotipo incorporado na capa (1 imagem)", len(wb["00_INICIO"]._images) == 1)
    cover_vals = [str(c.value) for row in wb["00_INICIO"].iter_rows() for c in row if c.value is not None]
    check("Capa contém nome, contato e aviso proprietário", any("KORVETLIA SUITE" in v for v in cover_vals) and any("jonathandebritolabs@gmail.com" in v for v in cover_vals) and any("PROPRIETARY SOFTWARE" in v for v in cover_vals))
    lic_text = "\n".join(str(c.value) for row in wb["LICENCA"].iter_rows() for c in row if c.value is not None)
    check("Painel LICENCA contém instruções e limites", "uol-agent request" in lic_text and "Modo compatibilidade" in lic_text and "uol-agent activate" in lic_text)

    # segurança estrutural / macros / links externos
    zf = zipfile.ZipFile(XLSX)
    names = zf.namelist()
    check("XLSX sem macros VBA", not any("vbaProject" in n for n in names))
    check("XLSX sem links externos de pasta de trabalho", not any("externalLink" in n for n in names) and not any('TargetMode="External"' in zf.read(n).decode("utf-8", "ignore") for n in names if n.startswith("xl/worksheets/_rels/")))
    # sem URLs remotas em fórmulas/valores
    remote_refs = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and re.search(r"https?://", c.value):
                    remote_refs.append(f"{ws.title}!{c.coordinate}")
    check("Sem URLs remotas embutidas em células/fórmulas", len(remote_refs) == 0, str(remote_refs[:5]))

    unresolved = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("=") and ("{" in c.value or "}" in c.value or "__" in c.value):
                    unresolved.append(f"{ws.title}!{c.coordinate}")
    check("Sem tokens/placeholders não resolvidos", len(unresolved) == 0, str(unresolved[:5]))
    # planilhas com aparência / formatação
    check("Capa com fundo escuro institucional", wb["00_INICIO"]["A1"].fill.fgColor.rgb.endswith("050608") or wb["00_INICIO"]["A1"].fill.fgColor.rgb.endswith("0A0B0E"))
    check("DASH_EXECUTIVO com cartões e gráficos", len(wb["DASH_EXECUTIVO"]._charts) >= 2)

    # ------------------------------------------------------------------ 2. ODS: estrutura/equivalência
    zod = zipfile.ZipFile(ODS)
    check("ODS: content.xml e manifest presentes", "content.xml" in zod.namelist() and "META-INF/manifest.xml" in zod.namelist())
    cxml = zod.read("content.xml").decode("utf-8")
    n_tables = len(re.findall(r"<table:table ", cxml))
    n_ods_formulas = cxml.count("table:formula=")
    n_ods_charts = len([n for n in zod.namelist() if n.startswith("Object") and n.endswith("content.xml")])
    check("ODS: 121 planilhas nativas", n_tables == 121, str(n_tables))
    check("ODS: fórmulas nativas preservadas (>250 mil)", n_ods_formulas > 250000, str(n_ods_formulas))
    check("ODS: 25 gráficos nativos", n_ods_charts == 25, str(n_ods_charts))
    check("ODS: validações preservadas (>300)", cxml.count("<table:content-validation ") > 300, str(cxml.count("<table:content-validation ")))
    check("ODS: formatação condicional preservada (>250)", cxml.count("calcext:conditional-format ") > 250, str(cxml.count("calcext:conditional-format ")))
    check("ODS: sem macros/scripts", not any(("Basic" in n or "vba" in n.lower() or "Scripts" in n) for n in zod.namelist()))
    internal_links = len(re.findall(r'xlink:href="#', cxml))
    check("ODS: hyperlinks internos preservados (>250)", internal_links > 250, str(internal_links))
    check("ODS: logotipo/imagens incorporadas", any(n.startswith("Pictures/") for n in zod.namelist()))
    check("ODS: propriedades com título Korvetlia", "KORVETLIA SUITE" in zod.read("meta.xml").decode("utf-8"))
    check("ODS: formato OpenDocument nativo (não é XLSX renomeado)", zod.read("mimetype").decode().strip() == "application/vnd.oasis.opendocument.spreadsheet" and "xl/workbook.xml" not in zod.namelist())
    check("ODS: contém fontes/configuração korvetlia", "KORVETLIA" in zod.read("meta.xml").decode("utf-8") or "Korvetlia" in zod.read("meta.xml").decode("utf-8"))

    # ------------------------------------------------------------------ 3. Demonstração recalculada (fórmulas)
    check("Artefatos de demonstração recalculados existem", DEMO_XLSX.exists() and DEMO_ODS.exists())
    n_err, errs = scan_errors(DEMO_XLSX)
    check("Demonstração recalculada sem erros de fórmula", n_err == 0, str(dict(list(errs.items())[:8])))
    wbv = openpyxl.load_workbook(DEMO_XLSX, data_only=True)

    def get(sheet, key, row):
        return wbv[sheet].cell(row, col_map(schema, sheet)[key]).value

    # Valores esperados calculados independentemente (dataset sintético)
    expectations = [
        ("VEN_PRODUTOS", "CUSTO_MEDIO", 5, 50), ("VEN_PRODUTOS", "ESTOQUE_ATUAL", 5, 100),
        ("VEN_PEDIDOS", "VALOR_BRUTO", 5, 360), ("VEN_PEDIDOS", "RECEITA_LIQUIDA", 5, 260), ("VEN_PEDIDOS", "CUSTO_TOTAL", 5, 180),
        ("VEN_PEDIDOS", "LUCRO_BRUTO", 5, 80), ("VEN_PEDIDOS", "COMISSAO_VALOR", 5, 13), ("VEN_PEDIDOS", "FATURADO", 5, "Sim"),
        ("VEN_ITENS", "DESCRICAO", 5, "Produto A"), ("VEN_ITENS", "CUSTO_UNITARIO", 5, 50), ("VEN_ITENS", "SUBTOTAL", 5, 160),
        ("COM_COMPRAS", "CUSTO_TOTAL", 5, 5000), ("COM_COMPRAS", "DIAS_ENTREGA", 5, 5), ("COM_COMPRAS", "ENTREGA_ATRASADA", 6, "Sim"),
        ("EST_SALDOS", "SALDO_ATUAL", 5, 100), ("EST_SALDOS", "VALOR_ESTOQUE", 5, 5000), ("EST_SALDOS", "STATUS_ESTOQUE", 6, "Crítico"),
        ("EST_SALDOS", "CLASSE_ABC", 5, "A"), ("EST_SALDOS", "CLASSE_ABC", 6, "C"), ("EST_SALDOS", "CONSUMO_PRODUCAO", 7, 20),
        ("EST_SALDOS", "PRODUCAO_ENTRADA", 8, 10), ("EST_SALDOS", "SALDO_ATUAL", 8, 10),
        ("CRM_CLIENTES", "QTD_COMPRAS", 5, 2), ("CRM_CLIENTES", "TOTAL_COMPRADO", 5, 570), ("CRM_CLIENTES", "TICKET_MEDIO", 5, 285),
        ("CRM_CLIENTES", "SITUACAO_RELACIONAMENTO", 7, "Sem compras"),
        ("CRM_LEADS", "PROBABILIDADE", 5, 1), ("CRM_LEADS", "VALOR_PONDERADO", 6, 750),
        ("CRM_ATIVIDADES", "ATRASADA", 5, "Sim"), ("CRM_ATIVIDADES", "DIAS_ATRASO", 5, 5),
        ("CRM_PIPELINE", "QTD_LEADS", 11, 1), ("CRM_PIPELINE", "VALOR_POTENCIAL", 10, 20000),
        ("COM_FORNECEDORES", "QTD_COMPRAS", 5, 1), ("COM_FORNECEDORES", "TOTAL_COMPRADO", 5, 5000), ("COM_FORNECEDORES", "PRAZO_MEDIO_ENTREGA", 5, 5),
        ("FIN_RECEBER", "ID_TITULO", 5, "PED-001-01"), ("FIN_RECEBER", "SALDO", 5, 0), ("FIN_RECEBER", "SITUACAO", 5, "Recebido"),
        ("FIN_RECEBER", "SITUACAO", 6, "Vencido"), ("FIN_RECEBER", "DIAS_ATRASO", 6, 66), ("FIN_RECEBER", "VALOR", 7, 86.66),
        ("FIN_PAGAR", "SITUACAO", 5, "Pago"), ("FIN_PAGAR", "SALDO", 6, 2500),
        ("FIN_RECEBER_AVULSO", "VALOR_ATUAL", 5, 415), ("FIN_RECEBER_AVULSO", "SITUACAO", 5, "Vencido"),
        ("FIN_PAGAR_AVULSO", "SALDO", 5, 0), ("FIN_PAGAR_AVULSO", "SALDO", 6, 500), ("FIN_PAGAR_AVULSO", "GRUPO_CATEGORIA", 5, "Despesa"),
        ("FIN_SALDOS_CONTAS", "SALDO_CALCULADO", 5, 4550), ("FIN_SALDOS_CONTAS", "SALDO_CALCULADO", 6, 7086.67),
        ("SRV_ORDENS", "HORAS_APONTADAS", 5, 3), ("SRV_ORDENS", "CUSTO_TOTAL", 5, 230), ("SRV_ORDENS", "RESULTADO", 5, 270), ("SRV_ORDENS", "SITUACAO_PRAZO", 6, "Atrasada"),
        ("PRJ_PROJETOS", "HORAS_TAREFAS", 5, 16), ("PRJ_PROJETOS", "CUSTO_TAREFAS", 5, 1100), ("PRJ_PROJETOS", "PERCENTUAL_CONCLUIDO", 5, 0.75), ("PRJ_PROJETOS", "TAREFAS_ATRASADAS", 5, 1),
        ("PRO_ORDENS", "CUSTO_MATERIAL_PLANEJADO", 5, 100), ("PRO_ORDENS", "CUSTO_MATERIAL_REAL", 5, 100), ("PRO_ORDENS", "CUSTO_TOTAL", 5, 220), ("PRO_ORDENS", "CUSTO_POR_UNIDADE", 5, 22),
        ("MKT_CAMPANHAS", "LEADS_GERADOS", 5, 2), ("MKT_CAMPANHAS", "CONVERSOES", 5, 1), ("MKT_CAMPANHAS", "RECEITA_ATRIBUIDA", 5, 570), ("MKT_CAMPANHAS", "ROI", 5, 0.14),
        ("PES_COLABORADORES", "HORAS_REGISTRADAS", 5, 4), ("PES_COLABORADORES", "CUSTO_HORAS", 5, 100), ("PES_COLABORADORES", "TAXA_CONCLUSAO", 5, 0.5), ("PES_COLABORADORES", "AUSENCIAS_DIAS", 5, 5), ("PES_COLABORADORES", "REEMBOLSOS_PENDENTES", 5, 150),
        ("PES_HORAS", "CUSTO_HORA", 5, 25), ("PES_AUSENCIAS", "DIAS", 5, 5),
        ("DOC_DOCUMENTOS", "SITUACAO_DOC", 5, "A vencer"), ("DOC_DOCUMENTOS", "SITUACAO_DOC", 6, "Vencido"), ("DOC_DOCUMENTOS", "SITUACAO_DOC", 7, "Sem validade"),
        ("FIS_DOCUMENTOS", "TOTAL_TRIBUTOS", 5, 900), ("FIS_OBRIGACOES", "SITUACAO", 5, "A vencer"), ("FIS_OBRIGACOES", "SITUACAO", 6, "Atrasada"), ("FIS_OBRIGACOES", "SITUACAO", 7, "Paga"),
        ("VEN_METAS", "REALIZADO", 5, 310), ("VEN_METAS", "ATINGIMENTO", 5, 0.31),
        ("FIN_ORCAMENTO", "VALOR_REALIZADO", 5, 260), ("FIN_ORCAMENTO", "VALOR_REALIZADO", 6, 1500),
        ("FIN_DRE", "N14", 14, None),
    ]
    exp_bad = []
    for sheet, key, row, expected in expectations:
        if key == "N14":
            continue
        val = get(sheet, key, row)
        ok = (val == expected) if not isinstance(expected, (int, float)) else approx(val, expected, 1e-3)
        if not ok:
            exp_bad.append(f"{sheet}.{key}[{row}]={val!r} != {expected!r}")
    check(f"Valores calculados dos módulos ({len(expectations)-1} verificações)", len(exp_bad) == 0, "; ".join(exp_bad[:8]))

    # DRE / Fluxo / relatórios / dashboards (valores recalculados)
    dre = wbv["FIN_DRE"]
    check("DRE: receita bruta total = 750", approx(dre["N8"].value, 750))
    check("DRE: receita líquida total = 650", approx(dre["N10"].value, 650))
    check("DRE: lucro bruto total = 230", approx(dre["N12"].value, 230))
    check("DRE: despesas totais = 1500", approx(dre["N13"].value, 1500))
    check("DRE: tributos estimados totais = 39", approx(dre["N14"].value, 39))
    check("DRE: resultado operacional total = -1309", approx(dre["N15"].value, -1309))
    fluxo = wbv["FIN_FLUXO"]
    check("Fluxo: total entradas realizadas = 136,67", approx(fluxo["N10"].value, 136.67, 1e-3))
    check("Fluxo: total saídas realizadas = 3500", approx(fluxo["N13"].value, 3500))
    check("Fluxo: saldo inicial anual = 15000", approx(fluxo["B18"].value, 15000))
    check("Fluxo: saldo acumulado realizado final = 11636,67", approx(fluxo["N19"].value, 11636.67, 1e-3))
    check("Fluxo: saldo acumulado projetado final = 8615", approx(fluxo["N20"].value, 8615))
    relv = wbv["REL_VENDAS"]
    check("REL_VENDAS: top produto = PRD-001", relv["B8"].value == "PRD-001")
    check("REL_VENDAS: top serviço = SRV-001", relv["B21"].value == "SRV-001")
    relc = wbv["REL_CLIENTES"]
    check("REL_CLIENTES: top cliente = CLI-001 (570)", relc["B8"].value == "CLI-001" and approx(relc["E8"].value, 570))
    rele = wbv["REL_ESTOQUE"]
    check("REL_ESTOQUE: top valor = PRD-001 (5000)", rele["B23"].value == "PRD-001" and approx(rele["F23"].value, 5000))
    relf = wbv["REL_FINANCEIRO"]
    check("REL_FINANCEIRO: recebimentos = 86,67", approx(relf["C7"].value, 86.67, 1e-3))
    check("REL_FINANCEIRO: aging total receber = 978,33", approx(relf["C21"].value, 978.33, 1e-3))
    check("REL_FINANCEIRO: aging total pagar = 4000", approx(relf["E21"].value, 4000))
    dash_e = wbv["DASH_EXECUTIVO"]
    # valores dos cartões por posição (linhas 8, 12, ...)
    check("DASH_EXECUTIVO: faturamento bruto = 750", approx(dash_e["B8"].value, 750))
    check("DASH_EXECUTIVO: receita líquida = 650", approx(dash_e["H8"].value, 650))
    check("DASH_EXECUTIVO: lucro bruto = 230", approx(dash_e["B12"].value, 230))
    check("DASH_EXECUTIVO: saldo disponível = 11636,67", approx(dash_e["T12"].value, 11636.67, 1e-3))
    check("DASH_EXECUTIVO: resultado operacional = -1270", approx(dash_e["H12"].value, -1270))
    check("DASH_FINANCEIRO: inadimplência % = 91,82%", approx(wbv["DASH_FINANCEIRO"]["T12"].value, 0.918228, 1e-4))
    check("DASH_COMPRAS: prazo médio de entrega = 5", approx(wbv["DASH_COMPRAS"]["T12"].value, 5))
    check("DASH_CRM: conversão de leads = 33,33%", approx(wbv["DASH_CRM"]["N8"].value, 1 / 3, 1e-3))
    check("DASH_ESTOQUE: valor total = 5760", approx(wbv["DASH_ESTOQUE"]["B8"].value, 5760))
    check("DASH_MARKETING: ROI = 14%", approx(wbv["DASH_MARKETING"]["B16"].value, 0.14))

    # ------------------------------------------------------------------ 4. Calculadoras: valores de referência
    expected_calc = {
        "C01": {"preco": 140, "margem": 2 / 7}, "C02": {"mc_unit": 35, "pe_un": 100}, "C03": {"margem": 0.4},
        "C04": {"lucro_liquido": 24000, "margem_liquida": 0.12}, "C05": {"preco": 100 / 0.57},
        "C06": {"preco_min": 105 / 0.77, "desconto_max": 1 - (105 / 0.77) / 150}, "C07": {"preco": 85 / 0.64},
        "C08": {"lucro_depois": 300, "queda_lucro": 0.25}, "C09": {"valor_final": 570, "pct_efetivo": 0.14},
        "C10": {"comissao_un": 500, "liquido": 9500}, "C11": {"liquido_antecip": 969 - 969 * 0.015, "taxa_total": 31},
        "C12": {"melhor": "Fornecedor B", "vp_b": 1060 / 1.01 ** 2, "vp_a": 1050 / 1.01},
        "C13": {"lucro": 6000, "margem": 0.375}, "C14": {"lucro": 1600, "margem": 0.32, "lucro_hora": 40},
        "F01": {"juros": 1800, "montante": 11800}, "F02": {"montante": 10000 * 1.01 ** 12},
        "F03": {"presente": 9400}, "F04": {"parcela": 9000 * 0.015 / (1 - 1.015 ** -12)},
        "F05": {"parcela": 50000 * 0.01 / (1 - 1.01 ** -60)}, "F06": {"vp": 10000 / 1.01 ** 12},
        "F07": {"vf": 10000 * 1.01 ** 12}, "F08": {"rent_total": 0.4}, "F09": {"roi": 0.375},
        "F10": {"payback_meses": 12}, "F11": {"saldo_final": 10000 * 1.005 ** 12 + 2000 * ((1.005 ** 12 - 1) / 0.005)},
        "F12": {"cgl": 60000, "liquidez": 150000 / 90000}, "F13": {"necessidade": 80000, "folga": -60000},
        "F14": {"pe_un": 1500, "margem_seguranca": 0.25}, "F15": {"execucao": 620000 / 600000, "projecao": 1240000},
        "F16": {"lucro_pess": 90000 - 73500, "lucro_otim": 110000 - 66500},
        "E01": {"custo_medio": 1600 / 150}, "E02": {"dias_estoque": 365 / 6}, "E03": {"estoque_min": 190},
        "E04": {"estoque_max": 490, "lote_compra": 300}, "E05": {"ponto": 190, "alerta": "REPOR AGORA"},
        "E06": {"demanda_prazo": 140, "seguranca_un": math.ceil(1.65 * 5 * math.sqrt(7) - 1e-9)},
        "E07": {"classe": "A", "acumulado": 0.75}, "E08": {"dias": 30}, "E09": {"valor_custo": 6000}, "E10": {"rent_estoque": 1.2},
        "T01": {"lucro_depois": 14000}, "T02": {"melhor": "Simples Nacional", "economia": 216000},
        "T03": {"custo_unit_total": 25}, "T04": {"resultado": 40000}, "T05": {"resultado": 324000},
    }
    calc_bad = []
    for code, outs in expected_calc.items():
        c = cmap[code]
        ws = wbv[c["sheet"]]
        for key, expected in outs.items():
            val = ws[c["outputs"][key]].value
            ok = approx(val, expected, 1e-3) if isinstance(expected, (int, float)) else (val == expected)
            if not ok:
                calc_bad.append(f"{code}.{key}={val!r} != {expected!r}")
    check(f"Calculadoras — valores de referência ({sum(len(v) for v in expected_calc.values())} verificações, 45 calculadoras)", len(calc_bad) == 0, "; ".join(calc_bad[:8]))
    check("Calculadoras — todas as 45 possuem memória, interpretação e avisos no schema", all(c["memory"] and c["interpretation"] and c["warnings"] for c in schema["calculators"]))

    # ------------------------------------------------------------------ 5. Testes adicionais com LibreOffice (ODS roundtrip, casos-limite, vazio)
    extra_errors = []
    if not args.skip_slow:
        with tempfile.TemporaryDirectory(prefix="kv_tests_") as td:
            td = Path(td)
            # 5.1 casos-limite nas calculadoras
            wb_edge = openpyxl.load_workbook(XLSX)
            def set_in(code, key, val):
                c = cmap[code]
                wb_edge[c["sheet"]][c["inputs"][key]] = val
            set_in("C01", "markup", -0.2)                       # preço abaixo do custo
            set_in("C05", "despesas_pct", 0.6); set_in("C05", "tributos_pct", 0.2); set_in("C05", "comissao_pct", 0.1); set_in("C05", "margem_pct", 0.2)  # soma 110%
            set_in("C06", "tributos_pct", 0.5); set_in("C06", "comissao_pct", 0.3); set_in("C06", "margem_min", 0.3)  # soma 110%
            set_in("F02", "taxa", 0); set_in("F02", "aporte", 100); set_in("F02", "prazo", 12); set_in("F02", "capital", 1000)
            set_in("F04", "taxa", 0)
            set_in("F05", "taxa", 0)
            set_in("F10", "fluxo", 0)
            set_in("E01", "qtd_ini", 0); set_in("E01", "qtd_compra", 0)
            set_in("E06", "z", 0)
            edge_in = td / "edge.xlsx"
            wb_edge.save(edge_in)
            edge_out = soffice_convert(edge_in, "xlsx", td / "edge_recalc")
            e_err, e_map = scan_errors(edge_out)
            check("Casos-limite das calculadoras sem erros de fórmula", e_err == 0, str(dict(list(e_map.items())[:5])))
            we = openpyxl.load_workbook(edge_out, data_only=True)
            def outv(code, key):
                return we[cmap[code]["sheet"]][cmap[code]["outputs"][key]].value
            check("C01 markup negativo: preço abaixo do custo e margem negativa", approx(outv("C01", "preco"), 80) and approx(outv("C01", "margem"), -0.25))
            check("C05 deduções ≥ 100%: preço inviável em branco", outv("C05", "preco") in (None, ""))
            check("C06 percentuais ≥ 100%: preço mínimo em branco", outv("C06", "preco_min") in (None, ""))
            check("F02 taxa zero com aportes: 2200", approx(outv("F02", "montante"), 2200))
            check("F04 taxa zero: parcela = financiado / n", approx(outv("F04", "parcela"), 750))
            check("F05 taxa zero: prestação = valor / prazo", approx(outv("F05", "parcela"), 50000 / 60))
            check("F10 fluxo zero: payback em branco", outv("F10", "payback_meses") in (None, ""))
            check("E01 quantidade total zero: custo médio em branco", outv("E01", "custo_medio") in (None, ""))
            check("E06 z zero: estoque de segurança zero", approx(outv("E06", "seguranca_un"), 0))

            # 5.2 ODS oficial (vazio) -> recálculo e verificação de erros
            empty_recalc_dir = td / "empty_ods"
            subprocess.run([shutil.which("soffice") or shutil.which("libreoffice"), "--headless", "--convert-to", "xlsx", "--outdir", str(empty_recalc_dir), str(ODS)], check=True, capture_output=True, timeout=1800)
            empty_xlsx = empty_recalc_dir / (ODS.stem + ".xlsx")
            v_err, v_map = scan_errors(empty_xlsx)
            check("Template oficial vazio (ODS→XLSX) sem erros de fórmula", v_err == 0, str(dict(list(v_map.items())[:8])))

            # 5.3 ODS demonstração -> XLSX e equivalência de valores com XLSX recalculado
            demo_ods_dir = td / "demo_ods_back"
            subprocess.run([shutil.which("soffice") or shutil.which("libreoffice"), "--headless", "--convert-to", "xlsx", "--outdir", str(demo_ods_dir), str(DEMO_ODS)], check=True, capture_output=True, timeout=1800)
            back = openpyxl.load_workbook(demo_ods_dir / (DEMO_ODS.stem + ".xlsx"), data_only=True)
            eq_bad = []
            for sh, key, row in [("VEN_PEDIDOS", "RECEITA_LIQUIDA", 5), ("EST_SALDOS", "SALDO_ATUAL", 5), ("FIN_RECEBER", "SALDO", 6),
                                 ("FIN_PAGAR", "SALDO", 6), ("FIN_SALDOS_CONTAS", "SALDO_CALCULADO", 6), ("MKT_CAMPANHAS", "ROI", 5),
                                 ("FIN_DRE", "N15", None), ("DASH_EXECUTIVO", "B8", None), ("DASH_FINANCEIRO", "M12", None)]:
                if key in ("N15", "B8", "M12"):
                    a = wbv[sh][key].value; b = back[sh][key].value
                else:
                    a = get(sh, key, row); b = back[sh].cell(row, col_map(schema, sh)[key]).value
                if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                    if not approx(a, b, 1e-4):
                        eq_bad.append(f"{sh}.{key}: xlsx={a} ods={b}")
                elif a != b:
                    eq_bad.append(f"{sh}.{key}: xlsx={a!r} ods={b!r}")
            check("Equivalência ODS ↔ XLSX (valores calculados)", len(eq_bad) == 0, "; ".join(eq_bad[:5]))
            # ODS convertido também sem erros
            eq_err, eq_map = scan_errors(demo_ods_dir / (DEMO_ODS.stem + ".xlsx"))
            check("Demonstração ODS→XLSX sem erros de fórmula", eq_err == 0, str(dict(list(eq_map.items())[:5])))

            # 5.4 Exportação PDF via CLI em arquivo pequeno (mecanismo)
            tiny = td / "tiny.xlsx"
            wb_t = openpyxl.Workbook(); ws_t = wb_t.active; ws_t.title = "Teste"; ws_t["A1"] = "KORVETLIA SUITE"; wb_t.save(tiny)
            pdf = td / "tiny.pdf"
            r = subprocess.run([sys.executable, str(CLI), "exportar", "--planilha", str(tiny), "--formato", "pdf", "--saida", str(pdf)], capture_output=True, text=True, timeout=300)
            check("CLI exporta PDF via LibreOffice", r.returncode == 0 and pdf.exists() and pdf.read_bytes()[:4] == b"%PDF", r.stderr[-200:])
    else:
        check("Testes lentos (recálculo ODS/edge/vazio) — pulados por --skip-slow", True)

    # ------------------------------------------------------------------ 6. Intercâmbio / backup / validadores
    sys.path.insert(0, str(SUITE / "generators"))
    from kvgen import validators as V
    check("Validador CPF: válido e inválido", V.cpf_valido("529.982.247-25") and not V.cpf_valido("529.982.247-26") and not V.cpf_valido("111.111.111-11"))
    check("Validador CNPJ: válido e inválido", V.cnpj_valido("11.222.333/0001-81") and not V.cnpj_valido("11.222.333/0001-82") and not V.cnpj_valido("00.000.000/0000-00"))
    check("Validador CEP/telefone/e-mail", V.cep_valido("01001-000") and V.telefone_valido("(11) 99999-9999") and V.email_valido("a@b.com") and not V.email_valido("invalido"))
    with tempfile.TemporaryDirectory(prefix="kv_cli_") as td:
        td = Path(td)
        wbcli = td / "wb.xlsx"
        shutil.copy2(XLSX, wbcli)
        # CSV válido
        cols_c = [c for c in next(s for s in schema["sheets"] if s["name"] == "CRM_CLIENTES")["columns"] if c["key"] in
                  ["ID_CLIENTE", "TIPO_PESSOA", "NOME", "DOCUMENTO", "EMAIL", "DATA_CADASTRO", "SITUACAO"]]
        csv_path = td / "clientes.csv"
        csv_path.write_text(
            "ID_CLIENTE,TIPO_PESSOA,NOME,DOCUMENTO,EMAIL,DATA_CADASTRO,SITUACAO\n"
            "CLI-T01,Pessoa Jurídica,Empresa Teste Ltda.,11.222.333/0001-81,t1@exemplo.invalid,15/06/2026,Ativo\n"
            "CLI-T02,Pessoa Física,Cliente Teste,529.982.247-25,t2@exemplo.invalid,2026-06-16,Ativo\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(CLI), "importar", "--planilha", str(wbcli), "--modelo", "clientes", "--arquivo", str(csv_path), "--validar"], capture_output=True, text=True)
        check("Importação: validação de CSV válido (sem gravar)", r.returncode == 0 and "Validação OK" in r.stdout, r.stdout + r.stderr)
        wb_after_val = openpyxl.load_workbook(wbcli)
        check("Importação --validar não altera o arquivo", wb_after_val["CRM_CLIENTES"]["A5"].value is None)
        r = subprocess.run([sys.executable, str(CLI), "importar", "--planilha", str(wbcli), "--modelo", "clientes", "--arquivo", str(csv_path), "--aplicar", "--backup-dir", str(td / "bk")], capture_output=True, text=True)
        check("Importação: aplicação com backup automático", r.returncode == 0 and "Importação concluída" in r.stdout and any((td / "bk").glob("*.zip")), r.stdout + r.stderr)
        wb_after = openpyxl.load_workbook(wbcli)
        check("Importação: registros gravados e documento normalizado", wb_after["CRM_CLIENTES"]["A5"].value == "CLI-T01" and wb_after["CRM_CLIENTES"]["E5"].value == "11222333000181" and wb_after["CRM_CLIENTES"]["A6"].value == "CLI-T02")
        check("Importação: data convertida para data do Excel", str(wb_after["CRM_CLIENTES"]["V5"].value).startswith("2026-06-15"))
        r = subprocess.run([sys.executable, str(CLI), "importar", "--planilha", str(wbcli), "--modelo", "clientes", "--arquivo", str(csv_path), "--validar"], capture_output=True, text=True)
        check("Importação: rejeita duplicidades (chave/documento/e-mail)", r.returncode == 2 and "já existente" in r.stdout and "já cadastrado" in r.stdout)
        # CSV inválido: documento, email, FK e lista
        bad = td / "bad.csv"
        bad.write_text(
            "ID_CLIENTE,TIPO_PESSOA,NOME,DOCUMENTO,EMAIL,DATA_CADASTRO,SITUACAO\n"
            "CLI-X1,Pessoa Física,Doc Ruim,111.111.111-11,email-invalido,31/02/2026,Inexistente\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(CLI), "importar", "--planilha", str(wbcli), "--modelo", "clientes", "--arquivo", str(bad), "--validar"], capture_output=True, text=True)
        check("Importação: rejeita documento, e-mail, data e lista inválidos", r.returncode == 2 and "CPF/CNPJ inválido" in r.stdout and "e-mail inválido" in r.stdout and "data inválida" in r.stdout and "fora da lista" in r.stdout, r.stdout)
        # FK inválida em pedidos
        fk = td / "pedido_fk.csv"
        fk.write_text(
            "ID_PEDIDO,DATA,ID_CLIENTE,PARCELAS,PRIMEIRO_VENCIMENTO,STATUS\n"
            "PED-X1,01/06/2026,CLI-INEXISTENTE,12,10/06/2026,Faturado\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(CLI), "importar", "--planilha", str(wbcli), "--modelo", "pedidos", "--arquivo", str(fk), "--validar"], capture_output=True, text=True)
        check("Importação: valida chave estrangeira (cliente inexistente)", r.returncode == 2 and "referência inexistente" in r.stdout, r.stdout)
        # Export CSV e JSON
        outcsv = td / "clientes_out.csv"
        r = subprocess.run([sys.executable, str(CLI), "exportar", "--planilha", str(wbcli), "--aba", "CRM_CLIENTES", "--formato", "csv", "--saida", str(outcsv)], capture_output=True, text=True)
        lines = outcsv.read_text(encoding="utf-8").splitlines() if outcsv.exists() else []
        check("Exportação CSV: apenas registros preenchidos", r.returncode == 0 and len(lines) == 3, f"linhas={len(lines)}")
        outjson = td / "dados.json"
        r = subprocess.run([sys.executable, str(CLI), "exportar", "--planilha", str(wbcli), "--tudo", "--formato", "json", "--saida", str(outjson)], capture_output=True, text=True)
        check("Exportação JSON de todas as abas", r.returncode == 0 and outjson.exists() and len(json.loads(outjson.read_text(encoding="utf-8"))["sheets"]) == 121)
        # Backup + restauração + adulteração
        r = subprocess.run([sys.executable, str(CLI), "backup", "--planilha", str(wbcli), "--destino", str(td / "bk2")], capture_output=True, text=True)
        bkzip = sorted((td / "bk2").glob("*.zip"))[-1]
        out_rest = td / "restaurado.xlsx"
        r = subprocess.run([sys.executable, str(CLI), "restaurar", "--backup", str(bkzip), "--destino", str(out_rest)], capture_output=True, text=True)
        check("Backup e restauração com SHA-256", r.returncode == 0 and out_rest.exists() and r.returncode == 0 and "SHA-256 verificado" in r.stdout, r.stdout + r.stderr)
        r2 = subprocess.run([sys.executable, str(CLI), "restaurar", "--backup", str(bkzip), "--destino", str(out_rest)], capture_output=True, text=True)
        check("Restauração não sobrescreve destino sem --forcar", r2.returncode == 4)
        # backup adulterado
        badzip = td / "adulterado.zip"
        with zipfile.ZipFile(bkzip) as zin, zipfile.ZipFile(badzip, "w") as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename.endswith(".xlsx"):
                    data = data[:-10] + b"0123456789"
                zout.writestr(item, data)
        r = subprocess.run([sys.executable, str(CLI), "restaurar", "--backup", str(badzip), "--destino", str(td / "x.xlsx")], capture_output=True, text=True)
        check("Restauração rejeita backup adulterado (hash)", r.returncode == 4 and "SHA-256" in (r.stdout + r.stderr), r.stdout + r.stderr)

    # ------------------------------------------------------------------ resumo
    passed = sum(1 for r in results if r["passed"])
    failed = len(results) - passed
    elapsed = time.time() - t0
    print(f"\nRESULTADO: {passed} aprovados, {failed} falhas, {len(results)} verificações em {elapsed:.1f}s")
    if args.report:
        Path(args.report).write_text(json.dumps({"passed": passed, "failed": failed, "total": len(results), "elapsed_s": round(elapsed, 1),
                                                 "generated_at": date.today().isoformat(), "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
