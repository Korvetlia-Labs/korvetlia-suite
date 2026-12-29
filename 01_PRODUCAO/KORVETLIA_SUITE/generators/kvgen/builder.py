"""Construtor do workbook: escreve planilhas de tabela e aplica o design system."""
from __future__ import annotations

import os
import sys
from copy import copy
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Protection
from openpyxl.formatting.rule import FormulaRule
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import get_column_letter

from .model import SheetDef, Column
from .layout import Layout
from . import styles as S
from .sheets_config import CONFIG_PARAMS

TITLE_ROW = 1
SUBTITLE_ROW = 2
SPACER_ROW = 3
HEADER_ROW = 4
DATA_START = 5


def _fill(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def _cf_fill(color: str | None) -> PatternFill | None:
    return _fill(color) if color else None


def _strip_eq(f: str | None) -> str | None:
    if f is None:
        return None
    return f[1:] if f.startswith("=") else f


def add_internal_link(ws, cell, target_sheet: str, target_cell: str = "A1", text: str | None = None) -> None:
    c = ws[cell]
    if text is not None:
        c.value = text
    c.hyperlink = Hyperlink(ref=cell, location=f"'{target_sheet}'!{target_cell}", display=c.value if isinstance(c.value, str) else None)
    c.font = S.LINK_FONT
    c.alignment = Alignment(horizontal="center", vertical="center")


def style_title_rows(ws, sh: SheetDef, last_col: int, nav_target: str | None) -> None:
    last_letter = get_column_letter(last_col)
    # Linha 1 — faixa institucional
    ws.row_dimensions[TITLE_ROW].height = 32
    for c in range(1, last_col + 1):
        cell = ws.cell(TITLE_ROW, c)
        cell.fill = S.FILL["graphite900"]
    ws.merge_cells(f"A{TITLE_ROW}:{last_letter}{TITLE_ROW}")
    t = ws.cell(TITLE_ROW, 1)
    t.value = sh.title
    t.font = S.TITLE_FONT
    t.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    # Linha 2 — navegação + descrição
    ws.row_dimensions[SUBTITLE_ROW].height = 24
    for c in range(1, last_col + 1):
        ws.cell(SUBTITLE_ROW, c).fill = S.FILL["chrome"]
    a2 = ws.cell(SUBTITLE_ROW, 1)
    a2.fill = S.FILL["chrome"]
    if nav_target:
        add_internal_link(ws, f"A{SUBTITLE_ROW}", nav_target, "A1", "◀ Início")
    else:
        a2.value = "KORVETLIA SUITE"
        a2.font = S.BOLD_FONT
        a2.alignment = Alignment(horizontal="center", vertical="center")
    if last_col >= 3:
        ws.merge_cells(f"C{SUBTITLE_ROW}:{last_letter}{SUBTITLE_ROW}")
        d2 = ws.cell(SUBTITLE_ROW, 3)
        d2.value = sh.desc
        d2.font = S.SUB_FONT
        d2.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=False)
    # Linha 3 — respiro
    ws.row_dimensions[SPACER_ROW].height = 6
    for c in range(1, last_col + 1):
        ws.cell(SPACER_ROW, c).fill = S.FILL["chrome"]


def style_header_row(ws, sh: SheetDef) -> None:
    ws.row_dimensions[HEADER_ROW].height = 34
    for i, col in enumerate(sh.columns, start=1):
        cell = ws.cell(HEADER_ROW, i)
        cell.value = col.header
        cell.font = S.HEADER_FONT_FORMULA if col.kind == "formula" else S.HEADER_FONT
        cell.fill = S.FILL["graphite800"] if col.kind == "formula" else S.FILL["graphite700"]
        cell.border = S.THIN_HEADER
        cell.alignment = S.ALIGNMENTS["header"]
        cell.protection = S.LOCKED


def _align_for(col: Column) -> Alignment:
    if col.align == "center":
        return S.ALIGNMENTS["center"]
    if col.align == "left":
        return S.ALIGNMENTS["left"]
    if col.align == "right":
        return S.ALIGNMENTS["right"]
    if col.data_type in ("money", "number", "percent", "date"):
        return Alignment(horizontal="right", vertical="center")
    if col.key.startswith("ID_") or col.key in ("PARCELA", "UF", "TIPO", "STATUS", "SITUACAO", "CODIGO", "CODIGO_PRODUTO", "CODIGO_ITEM", "CODIGO_COMPONENTE", "CODIGO_SERVICO", "CHAVE"):
        return Alignment(horizontal="center", vertical="center")
    return Alignment(horizontal="left", vertical="center")


def _apply_kind_style(cell, kind: str, col: Column) -> None:
    st = S.KIND_STYLE.get(kind, S.KIND_STYLE["input"])
    cell.font = st["font"]
    cell.fill = st["fill"]
    cell.border = st["border"]
    cell.alignment = _align_for(col)
    cell.protection = S.UNLOCKED if (st["locked"] is False) else S.LOCKED
    cell.number_format = S.FMT.get(col.fmt, "General") if col.fmt else ("General" if col.data_type in (None,) else "General")


def add_validation(ws, rng: str, val, cell_ref: str | None = None) -> None:
    if val is None:
        return
    dv = DataValidation(
        type=val.type,
        formula1=_strip_eq(val.formula1),
        formula2=_strip_eq(val.formula2),
        operator=val.operator,
        allow_blank=val.allow_blank,
        showErrorMessage=True,
        showInputMessage=bool(val.prompt),
        promptTitle=val.prompt_title,
        prompt=val.prompt,
        errorTitle=val.error_title or "Valor inválido",
        error=val.error or "Verifique o valor informado.",
        errorStyle="stop",
    )
    # DataValidation formula1 para listas com referência entre aspas funciona sem '='
    ws.add_data_validation(dv)
    dv.add(rng)


def _add_cf(ws, rng: str, formula: str, fill_color: str | None, font_color: str | None, bold: bool = False, stop: bool = True) -> None:
    if fill_color is None and font_color is None:
        return
    kw = {}
    if fill_color:
        kw["fill"] = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
    if font_color or bold:
        kw["font"] = Font(color=font_color or S.INK, bold=bold)
    rule = FormulaRule(formula=[_strip_eq(formula)], stopIfTrue=stop, **kw)
    ws.conditional_formatting.add(rng, rule)


def write_table_sheet(wb: Workbook, sh: SheetDef, layout: Layout, nav_target: str | None = "00_INICIO",
                      config_meta: dict | None = None) -> None:
    ws = wb.create_sheet(title=sh.name)
    ncols = len(sh.columns)
    last_col_letter = get_column_letter(ncols)
    last_row = sh.last_row
    fixed = sh.fixed_rows or []
    config_meta = config_meta or {}

    style_title_rows(ws, sh, ncols, nav_target)
    style_header_row(ws, sh)

    # Larguras
    for i, col in enumerate(sh.columns, start=1):
        L = get_column_letter(i)
        ws.column_dimensions[L].width = col.width

    # Dados
    for idx in range(sh.capacity):
        r = sh.first_data_row + idx
        fx = fixed[idx] if idx < len(fixed) else None
        for ci, col in enumerate(sh.columns, start=1):
            cell = ws.cell(r, ci)
            value = None
            if fx is not None and col.key in fx:
                value = fx[col.key]
                cell.value = value
            elif col.formula is not None:
                f = layout.fmt(sh.name, col.formula, r)
                if f:
                    cell.value = f
            _apply_kind_style(cell, col.kind, col)
            # Config: formatos e validações específicos por linha
            if config_meta and r in config_meta:
                meta = config_meta[r]
                if ci == 2:  # coluna VALOR
                    cell.number_format = S.FMT.get(meta.get("fmt", "text"), "General")
                    if meta.get("validation") is not None:
                        add_validation(ws, f"{get_column_letter(ci)}{r}", meta["validation"])
            if col.key.startswith("ID_") or col.key in ("CODIGO", "CODIGO_PRODUTO", "CODIGO_ITEM", "CODIGO_COMPONENTE", "CODIGO_SERVICO"):
                pass

    # Validações por coluna
    for i, col in enumerate(sh.columns, start=1):
        if sh.name == "00_CONFIG" and i == 2:
            continue
        if col.validation is not None and sh.capacity > 0:
            L = get_column_letter(i)
            add_validation(ws, f"{L}{sh.first_data_row}:{L}{last_row}", col.validation)

    # Formatação condicional
    if sh.capacity > 0:
        # primeiro campo: unicidade
        first = sh.columns[0]
        if first.key.startswith(("ID_", "CODIGO")) or first.key in ("CHAVE", "ESTAGIO", "ID_TITULO"):
            f = f'AND({layout.letter(sh.name, first.key)}5<>"",COUNTIF(${layout.letter(sh.name, first.key)}$5:${layout.letter(sh.name, first.key)}${last_row},{layout.letter(sh.name, first.key)}5)>1)'
            _add_cf(ws, f"{layout.letter(sh.name, first.key)}{sh.first_data_row}:{layout.letter(sh.name, first.key)}{last_row}",
                    f, "FBE9E9", "8A1F1F", stop=True)
        # obrigatórios (exceto o primeiro)
        id_key = sh.columns[0].key
        for i, col in enumerate(sh.columns, start=1):
            if i == 1:
                continue
            if col.required:
                L = get_column_letter(i)
                L0 = get_column_letter(1)
                f = f'AND({L0}5<>"",{L}5="")'
                _add_cf(ws, f"{L}{sh.first_data_row}:{L}{last_row}", f, "FBF3E0", "7A5A12", stop=False)
            for cf in col.cf:
                L = get_column_letter(i)
                f = layout.resolve_cf(sh.name, cf.formula)
                _add_cf(ws, f"{L}{sh.first_data_row}:{L}{last_row}", f, cf.fill, cf.font_color, cf.bold, cf.stop_if_true)

    # Layout / visualização
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = sh.zoom
    ws.sheet_properties.tabColor = sh.tab_color
    if sh.freeze:
        ws.freeze_panes = sh.freeze
    if sh.auto_filter and sh.capacity > 0:
        ws.auto_filter.ref = f"A{HEADER_ROW}:{last_col_letter}{last_row}"

    # Impressão
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{TITLE_ROW}:{HEADER_ROW}"
    ws.oddFooter.left.text = "KORVETLIA SUITE"
    ws.oddFooter.right.text = "Página &P de &N"
    ws.oddFooter.left.size = 8
    ws.oddFooter.right.size = 8
    if sh.protected:
        ws.protection = S.sheet_protection()


def apply_defined_names(wb: Workbook) -> None:
    for i, p in enumerate(CONFIG_PARAMS):
        name = p["name_ref"]
        dn = DefinedName(name, attr_text=f"'00_CONFIG'!$B${5 + i}")
        wb.defined_names.add(dn)


def configure_workbook(wb: Workbook) -> None:
    wb.properties.title = "KORVETLIA SUITE — Gestão Empresarial Integrada"
    wb.properties.subject = "Software empresarial de gestão integrada baseado em planilhas"
    wb.properties.creator = "Korvetlia"
    wb.properties.lastModifiedBy = "Korvetlia"
    wb.properties.keywords = "Korvetlia, ERP, CRM, BI, financeiro, gestão empresarial, offline"
    wb.properties.description = "KORVETLIA SUITE — PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Contato: jonathandebritolabs@gmail.com"
    wb.properties.category = "Software empresarial"
    try:
        wb.calculation.fullCalcOnLoad = True
        wb.calculation.forceFullCalc = True
        wb.calculation.calcMode = "auto"
    except Exception:
        pass
