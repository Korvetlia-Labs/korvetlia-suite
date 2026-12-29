"""Monta o workbook KORVETLIA SUITE completo e exporta o modelo lógico."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook

from .builder import write_table_sheet, apply_defined_names, configure_workbook
from .layout import Layout
from . import sheets_config as CFG
from . import sheets_crm as CRM
from . import sheets_sales as SALES
from . import sheets_stock as STOCK
from . import sheets_fin as FIN
from . import sheets_ops as OPS
from . import sheets_fin_custom as FINC
from . import sheets_misc as MISC
from . import reports as REP
from . import calculators as CALC
from . import dashboards as DASH
from .sheets_config import CONFIG_PARAMS, AUX_LISTS

ROOT = Path(__file__).resolve().parents[2]  # .../KORVETLIA_SUITE

DASH_ORDER = ["DASH_EXECUTIVO", "DASH_FINANCEIRO", "DASH_CRM", "DASH_COMERCIAL", "DASH_VENDAS",
              "DASH_COMPRAS", "DASH_ESTOQUE", "DASH_OPERACOES", "DASH_PRODUCAO", "DASH_MARKETING", "DASH_ADMINISTRATIVO"]

CRM_ORDER = ["CRM_PIPELINE", "CRM_LEADS", "CRM_CLIENTES", "CRM_ATIVIDADES"]
SALES_ORDER = ["VEN_PRODUTOS", "VEN_SERVICOS", "VEN_ORCAMENTOS", "VEN_PEDIDOS", "VEN_ITENS", "VEN_METAS",
               "COM_FORNECEDORES", "COM_COTACOES", "COM_COMPRAS"]
STOCK_ORDER = ["EST_DEPOSITOS", "EST_MOVIMENTOS", "EST_INVENTARIO", "EST_SALDOS"]
FIN_ORDER = ["FIN_RECEBER", "FIN_RECEBER_AVULSO", "FIN_RECEBIMENTOS", "FIN_PAGAR", "FIN_PAGAR_AVULSO",
             "FIN_PAGAMENTOS", "FIN_MOV_CAIXA", "FIN_TRANSFERENCIAS", "FIN_SALDOS_CONTAS"]
OPS_ORDER = ["SRV_ORDENS", "SRV_APONTAMENTOS", "PRJ_PROJETOS", "PRJ_TAREFAS", "PRO_FICHAS", "PRO_ORDENS",
             "PRO_CONSUMOS", "MKT_CAMPANHAS", "PES_COLABORADORES", "PES_HORAS", "PES_AUSENCIAS", "PES_REEMBOLSOS",
             "DOC_DOCUMENTOS", "FIS_DOCUMENTOS", "FIS_OBRIGACOES"]
CONFIG_ORDER = ["00_CONFIG", "00_EMPRESAS", "00_FILIAIS", "00_CENTROS_CUSTO", "00_CATEGORIAS", "00_CONTAS",
                "00_FORMAS_PAGTO", "00_TABELAS"]


def all_standard_sheets():
    sheets = [CFG.sheet_config(), CFG.sheet_empresas(), CFG.sheet_filiais(), CFG.sheet_centros_custo(),
              CFG.sheet_categorias(), CFG.sheet_contas(), CFG.sheet_formas_pagto(), CFG.sheet_tabelas()]
    sheets += CRM.crm_sheets() + SALES.sales_sheets() + STOCK.stock_sheets() + FIN.finance_sheets() + OPS.ops_sheets()
    return sheets


def build_workbook(out_path: str | Path, write_model: bool = True) -> dict:
    standard = {s.name: s for s in all_standard_sheets()}
    layout = Layout(list(standard.values()))
    wb = Workbook()
    wb.remove(wb.active)

    config_meta = {5 + i: {"fmt": p["fmt"], "validation": p.get("validation")} for i, p in enumerate(CONFIG_PARAMS)}
    calc_maps: list[dict] = []

    def table(name):
        sh = standard[name]
        write_table_sheet(wb, sh, layout, nav_target="00_INICIO",
                          config_meta=config_meta if name == "00_CONFIG" else None)

    # 00 — institucional
    MISC.build_inicio(wb, layout)
    MISC.build_ajuda(wb, layout)

    # dashboards
    for name in DASH_ORDER:
        DASH.DASH_BUILDERS[name](wb, layout)

    # configurações
    for name in CONFIG_ORDER:
        table(name)

    # CRM
    for name in CRM_ORDER:
        table(name)
    # vendas e compras
    for name in SALES_ORDER:
        table(name)
    # estoque
    for name in STOCK_ORDER:
        table(name)
    # financeiro
    for name in FIN_ORDER:
        table(name)
    FINC.build_fin_fluxo(wb, layout)
    FINC.build_fin_fluxo_diario(wb, layout)
    FINC.build_fin_dre(wb, layout)
    table("FIN_ORCAMENTO")
    # operações, produção, marketing, pessoas, documentos, fiscal
    for name in OPS_ORDER:
        table(name)
    # relatórios
    REP.build_rel_vendas(wb, layout)
    REP.build_rel_estoque(wb, layout)
    REP.build_rel_financeiro(wb, layout)
    REP.build_rel_clientes(wb, layout)
    # calculadoras
    CALC.build_calc_hub(wb, layout)
    for calc in CALC.CALCS:
        calc_maps.append(CALC.build_calculator(wb, calc, layout))
    # interface
    MISC.build_imp_export(wb, layout)
    MISC.build_licenca(wb, layout)
    MISC.build_mobile(wb, layout)

    # Nomes definidos globais (config) — devem ser adicionados antes de salvar
    apply_defined_names(wb)
    configure_workbook(wb)
    wb.active = 0  # 00_INICIO
    for ws in wb.worksheets:
        ws.sheet_view.tabSelected = (ws.title == "00_INICIO")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)

    if write_model:
        export_model(calc_maps)

    return {"sheets": len(wb.sheetnames), "calculators": len(calc_maps), "out": str(out_path)}


def _col_json(c) -> dict:
    return {
        "key": c.key, "header": c.header, "kind": c.kind, "width": c.width, "format": c.fmt,
        "formula": c.formula, "required": c.required, "description": c.desc, "example": c.example,
        "data_type": c.data_type, "relation": c.relation,
        "validation": ({"type": c.validation.type, "formula1": c.validation.formula1, "formula2": c.validation.formula2,
                        "operator": c.validation.operator} if c.validation else None),
        "conditional_formats": [{"formula": cf.formula, "fill": cf.fill, "font_color": cf.font_color} for cf in c.cf],
    }


def export_model(calc_maps: list[dict] | None = None) -> None:
    model_dir = ROOT / "data_model"
    model_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    standard = all_standard_sheets()
    schema = {
        "schema_version": "1.0.0",
        "product": "KORVETLIA SUITE",
        "generated_at": now,
        "language": "pt-BR",
        "currency": "BRL",
        "first_data_row": 5,
        "header_row": 4,
        "config_reference_row": 5,
        "defined_names": {p["name_ref"]: f"'00_CONFIG'!$B${5 + i}" for i, p in enumerate(CONFIG_PARAMS)},
        "config_parameters": [
            {"key": p["key"], "name": p["name"], "default": p["value"] if not isinstance(p["value"], str) or not p["value"].startswith("=") else p["value"],
             "unit": p["unit"], "format": p["fmt"], "description": p["desc"], "defined_name": p["name_ref"]}
            for p in CONFIG_PARAMS
        ],
        "aux_lists": [{"key": k, "title": t, "values": v, "description": d} for k, t, v, d in AUX_LISTS],
        "sheets": [
            {
                "name": s.name, "title": s.title, "category": s.category, "description": s.desc,
                "capacity": s.capacity, "first_data_row": s.first_data_row, "last_row": s.last_row,
                "notes": s.notes, "columns": [_col_json(c) for c in s.columns],
            }
            for s in standard
        ],
        "custom_sheets": {
            "institutional": ["00_INICIO", "00_AJUDA", "IMP_EXPORT", "LICENCA", "MOB_PAINEL", "MOB_FINANCEIRO", "MOB_COMERCIAL"],
            "finance": ["FIN_FLUXO", "FIN_FLUXO_DIARIO", "FIN_DRE"],
            "reports": ["REL_VENDAS", "REL_ESTOQUE", "REL_FINANCEIRO", "REL_CLIENTES"],
            "dashboards": DASH_ORDER,
            "calculators_hub": "CALCULADORAS",
        },
        "calculators": [
            {"code": c["code"], "sheet": c["sheet"], "title": c["title"], "category": c["category"],
             "objective": c["objective"], "inputs": c["inputs"], "outputs": c["outputs"],
             "memory": c["memory"], "interpretation": c["interpretation"], "example": c["example"], "warnings": c["warnings"]}
            for c in CALC.CALCS
        ],
        "dashboards": [{"sheet": k, "title": v[0], "description": v[1]} for k, v in DASH.DASH_META.items()],
    }
    (model_dir / "schema.json").write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")
    if calc_maps is not None:
        (model_dir / "calculators_map.json").write_text(json.dumps({"generated_at": now, "calculators": calc_maps}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Gera o workbook KORVETLIA SUITE (.xlsx)")
    ap.add_argument("--out", default=str(ROOT.parents[2] / "02_BUILD" / "excel" / "KORVETLIA-SUITE.xlsx"))
    ap.add_argument("--no-model", action="store_true")
    args = ap.parse_args()
    res = build_workbook(args.out, write_model=not args.no_model)
    print(json.dumps(res, ensure_ascii=False))
