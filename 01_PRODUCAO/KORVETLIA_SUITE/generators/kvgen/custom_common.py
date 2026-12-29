"""Helpers para planilhas customizadas (capa, ajuda, dashboards, calculadoras)."""
from __future__ import annotations

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter, range_boundaries
from openpyxl.worksheet.hyperlink import Hyperlink

from .model import SheetDef
from . import styles as S
from .builder import style_title_rows, add_internal_link


def paint(ws, rng: str, fill=None, border=None) -> None:
    min_col, min_row, max_col, max_row = range_boundaries(rng)
    for r in range(min_row, max_row + 1):
        for c in range(min_col, max_col + 1):
            cell = ws.cell(r, c)
            if fill is not None:
                cell.fill = fill
            if border is not None:
                cell.border = border


def merge_set(ws, rng: str, value=None, font=None, fill=None, align=None, border=None, unlocked=False):
    paint(ws, rng, fill=fill, border=border)
    ws.merge_cells(rng)
    top = ws[rng.split(":")[0]]
    if value is not None:
        top.value = value
    if font is not None:
        top.font = font
    if align is not None:
        top.alignment = align
    if fill is not None:
        top.fill = fill
    if border is not None:
        top.border = border
    if unlocked:
        top.protection = S.UNLOCKED
    return top


def link_cell(ws, cell: str, target_sheet: str, text: str, target_cell: str = "A1", font=None, fill=None, align=None):
    c = ws[cell]
    c.value = text
    c.hyperlink = Hyperlink(ref=cell, location=f"'{target_sheet}'!{target_cell}", display=text)
    c.font = font or S.LINK_FONT
    if fill is not None:
        c.fill = fill
    if align is not None:
        c.alignment = align
    return c


def new_custom(wb, name: str, title: str, desc: str, widths: list[float], tab_color: str,
               nav_target: str | None = "00_INICIO", zoom: int = 90):
    ws = wb.create_sheet(title=name)
    dummy = SheetDef(name=name, title=title, category="custom", desc=desc)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    style_title_rows(ws, dummy, len(widths), nav_target)
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = zoom
    ws.sheet_properties.tabColor = tab_color
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:3"
    ws.oddFooter.left.text = "KORVETLIA SUITE"
    ws.oddFooter.right.text = "Página &P de &N"
    ws.oddFooter.left.size = 8
    ws.oddFooter.right.size = 8
    return ws


def section_bar(ws, row: int, last_col: int, text: str, fill=None, font=None, height: float = 24) -> None:
    L = get_column_letter(last_col)
    rng = f"A{row}:{L}{row}"
    paint(ws, rng, fill=fill or S.FILL["graphite800"])
    ws.merge_cells(rng)
    c = ws.cell(row, 1, text)
    c.font = font or S.SECTION_FONT
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = height


def note_row(ws, row: int, last_col: int, text: str, fill=None, font=None, height: float = 18) -> None:
    L = get_column_letter(last_col)
    rng = f"A{row}:{L}{row}"
    merge_set(ws, rng, text, font=font or S.SMALL_FONT, fill=fill or S.FILL["chrome"],
              align=Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[row].height = height


def protect(ws) -> None:
    ws.protection = S.sheet_protection()
