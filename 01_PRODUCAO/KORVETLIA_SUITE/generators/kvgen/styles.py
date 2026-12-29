"""Tokens de estilo (identidade Korvetlia) e formatos numéricos pt-BR."""
from __future__ import annotations

from openpyxl.styles import Font, PatternFill, Border, Side, Alignment, Protection
from openpyxl.worksheet.protection import SheetProtection

# Paleta oficial (ver tokens.json / IDENTIDADE-VISUAL.md)
C = {
    "black": "050608",
    "graphite950": "0A0B0E",
    "graphite900": "111318",
    "graphite850": "171A20",
    "graphite800": "1E222A",
    "graphite700": "2A2F39",
    "steel600": "3C434F",
    "steel500": "56606E",
    "steel400": "7A8594",
    "steel300": "9AA4B2",
    "silver200": "C3CBD6",
    "silver100": "E2E7EE",
    "chrome": "F7F9FC",
    "white": "FFFFFF",
    "accent": "C8D0DA",
    "success": "4E9F6E",
    "successBg": "12291D",
    "warning": "C9A14A",
    "warningBg": "2B2414",
    "danger": "C95C5C",
    "dangerBg": "2C1618",
    "info": "6B93B8",
    "infoBg": "15222E",
    "successLight": "E7F3EC",
    "warningLight": "FBF3E0",
    "dangerLight": "FBE9E9",
    "infoLight": "EEF2F6",
    "inputBorder": "C3CBD6",
    "formulaBorder": "D5DCE5",
}
HEX = {k: v for k, v in C.items()}

FONT_NAME = "Calibri"
INK = C["graphite900"]
BASE_FONT = Font(name=FONT_NAME, size=10, color=INK)
BOLD_FONT = Font(name=FONT_NAME, size=10, color=INK, bold=True)
SMALL_FONT = Font(name=FONT_NAME, size=9, color=C["steel500"])
TITLE_FONT = Font(name=FONT_NAME, size=16, bold=True, color=C["chrome"])
SUB_FONT = Font(name=FONT_NAME, size=9.5, color=C["steel600"])
HEADER_FONT = Font(name=FONT_NAME, size=9.5, bold=True, color=C["white"])
HEADER_FONT_FORMULA = Font(name=FONT_NAME, size=9.5, bold=True, color=C["silver200"])
LINK_FONT = Font(name=FONT_NAME, size=10, color=C["graphite900"], underline="single", bold=True)
KPI_LABEL_FONT = Font(name=FONT_NAME, size=8.5, bold=True, color=C["steel300"])
KPI_VALUE_FONT = Font(name=FONT_NAME, size=19, bold=True, color=C["chrome"])
KPI_HINT_FONT = Font(name=FONT_NAME, size=8, color=C["silver200"])
SECTION_FONT = Font(name=FONT_NAME, size=11, bold=True, color=C["chrome"])
DARK_SMALL_FONT = Font(name=FONT_NAME, size=8.5, color=C["steel300"])
NOTE_FONT = Font(name=FONT_NAME, size=8.5, color=C["steel500"], italic=True)

FILL = {
    "white": PatternFill("solid", fgColor=C["white"]),
    "chrome": PatternFill("solid", fgColor=C["chrome"]),
    "silver100": PatternFill("solid", fgColor=C["silver100"]),
    "silver200": PatternFill("solid", fgColor=C["silver200"]),
    "steel300": PatternFill("solid", fgColor=C["steel300"]),
    "steel500": PatternFill("solid", fgColor=C["steel500"]),
    "steel600": PatternFill("solid", fgColor=C["steel600"]),
    "graphite700": PatternFill("solid", fgColor=C["graphite700"]),
    "graphite800": PatternFill("solid", fgColor=C["graphite800"]),
    "graphite850": PatternFill("solid", fgColor=C["graphite850"]),
    "graphite900": PatternFill("solid", fgColor=C["graphite900"]),
    "graphite950": PatternFill("solid", fgColor=C["graphite950"]),
    "black": PatternFill("solid", fgColor=C["black"]),
    "infoLight": PatternFill("solid", fgColor=C["infoLight"]),
    "config": PatternFill("solid", fgColor="EDEFF2"),
    "alert": PatternFill("solid", fgColor=C["warningLight"]),
    "success": PatternFill("solid", fgColor=C["successLight"]),
    "danger": PatternFill("solid", fgColor=C["dangerLight"]),
    "none": PatternFill(fill_type=None),
}

# Number formats (o Excel/LibreOffice localiza o separador decimal conforme o locale pt-BR)
MONEY = '"R$" #,##0.00;[Red]-"R$" #,##0.00'
MONEY_NEG = '"R$" #,##0.00'
MONEY0 = '"R$" #,##0'
PCT = '0.00%'
DATE = 'DD/MM/YYYY'
MONTH_YEAR = 'MM/YYYY'
INT = '#,##0'
QTY = '#,##0.00'
TEXT = '@'
HOURS = '#,##0.00 "h"'
DAYS = '0 "d"'
FMT = {
    "money": MONEY, "money_simple": MONEY_NEG, "money0": MONEY0, "pct": PCT,
    "date": DATE, "month_year": MONTH_YEAR, "int": INT, "qty": QTY, "text": TEXT,
    "hours": HOURS, "days": DAYS,
}


def _side(color: str, style: str = "thin") -> Side:
    return Side(style=style, color=color)


THIN_INPUT = Border(left=_side(C["inputBorder"]), right=_side(C["inputBorder"]),
                     top=_side(C["inputBorder"]), bottom=_side(C["inputBorder"]))
THIN_FORMULA = Border(left=_side(C["inputBorder"]), right=_side(C["inputBorder"]),
                      top=_side(C["inputBorder"]), bottom=_side(C["inputBorder"]))
THIN_HEADER = Border(left=_side(C["steel600"]), right=_side(C["steel600"]),
                     top=_side(C["steel600"]), bottom=_side(C["silver200"], "medium"))
NO_BORDER = Border()
BOTTOM_SILVER = Border(bottom=_side(C["silver200"], "thin"))
LEFT_ACCENT = Border(left=_side(C["silver200"], "thick"), right=_side(C["inputBorder"]),
                     top=_side(C["inputBorder"]), bottom=_side(C["inputBorder"]))

# Estilos por tipo de coluna (fonte, preenchimento, borda, alinhamento, proteção)
KIND_STYLE = {
    "input": dict(font=BASE_FONT, fill=FILL["white"], border=THIN_INPUT, locked=False),
    "config": dict(font=BASE_FONT, fill=FILL["config"], border=THIN_INPUT, locked=False),
    "formula": dict(font=BASE_FONT, fill=FILL["silver100"], border=THIN_FORMULA, locked=True),
    "result": dict(font=BOLD_FONT, fill=FILL["infoLight"], border=LEFT_ACCENT, locked=True),
    "info": dict(font=SMALL_FONT, fill=FILL["chrome"], border=THIN_FORMULA, locked=True),
}

ALIGNMENTS = {
    "left": Alignment(horizontal="left", vertical="center", wrap_text=False),
    "center": Alignment(horizontal="center", vertical="center", wrap_text=False),
    "right": Alignment(horizontal="right", vertical="center", wrap_text=False),
    "wrap": Alignment(horizontal="left", vertical="center", wrap_text=True),
    "header": Alignment(horizontal="center", vertical="center", wrap_text=True),
}
ALIGN_CENTER = ALIGNMENTS["center"]
ALIGN_LEFT = ALIGNMENTS["left"]
ALIGN_RIGHT = ALIGNMENTS["right"]
ALIGN_WRAP = ALIGNMENTS["wrap"]

UNLOCKED = Protection(locked=False)
LOCKED = Protection(locked=True)


def sheet_protection() -> SheetProtection:
    """Proteção contra edição acidental (NÃO é criptografia).

    Células de entrada ficam desbloqueadas; fórmulas ficam bloqueadas.
    Sem senha: qualquer usuário pode desproteger conscientemente.
    """
    return SheetProtection(
        sheet=True, objects=True, scenarios=True,
        formatCells=False, formatColumns=False, formatRows=False,
        insertColumns=False, insertRows=False, insertHyperlinks=False,
        deleteColumns=False, deleteRows=False,
        selectLockedCells=False, sort=False, autoFilter=False,
        pivotTables=False, selectUnlockedCells=False,
    )


TAB_COLORS = {
    "inicio": C["graphite900"],
    "config": C["steel400"],
    "crm": C["steel500"],
    "vendas": C["steel300"],
    "compras": C["steel600"],
    "estoque": C["graphite700"],
    "financeiro": C["graphite900"],
    "operacoes": C["steel500"],
    "producao": C["steel600"],
    "marketing": C["silver200"],
    "pessoas": C["steel400"],
    "documentos": C["steel300"],
    "fiscal": C["steel600"],
    "dashboards": C["graphite800"],
    "relatorios": C["steel500"],
    "calculadoras": C["silver200"],
    "misc": C["steel400"],
    "mobile": C["steel500"],
}
