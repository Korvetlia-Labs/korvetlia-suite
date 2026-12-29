"""Relatórios gerenciais: vendas, clientes, estoque e financeiro."""
from __future__ import annotations

from openpyxl.chart import BarChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

from . import styles as S
from .custom_common import new_custom, merge_set, section_bar, protect
from .layout import Layout

MONTH_NAMES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def _resolve_tokens(ws, layout: Layout, sheet_name: str) -> None:
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith("=") and ("{c:" in cell.value or "{rng:" in cell.value or "{r}" in cell.value):
                cell.value = layout.fmt(sheet_name, cell.value, cell.row)


def _hdr(ws, row, headers, start_col=1, height=30):
    for j, h in enumerate(headers):
        c = ws.cell(row, start_col + j, h)
        c.font = S.HEADER_FONT
        c.fill = S.FILL["graphite800"]
        c.border = S.THIN_HEADER
        c.alignment = S.ALIGNMENTS["header"]
    ws.row_dimensions[row].height = height


def _cell(ws, row, col, value, fmt="text", kind="formula", bold=False, wrap=False, align=None):
    c = ws.cell(row, col, value)
    st = S.KIND_STYLE.get(kind, S.KIND_STYLE["formula"])
    c.font = Font(name=S.FONT_NAME, size=9.5, bold=bold, color=S.INK)
    c.fill = st["fill"]
    c.border = st["border"]
    c.protection = S.UNLOCKED if kind == "config" else S.LOCKED
    if align:
        c.alignment = align
    elif fmt == "text":
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=wrap, indent=1)
    else:
        c.alignment = Alignment(horizontal="right", vertical="center")
    if fmt == "text":
        c.number_format = "@"
    elif fmt == "int":
        c.number_format = S.INT
    elif fmt in S.FMT:
        c.number_format = S.FMT[fmt]
    return c


def _period_inputs(ws, layout, sheet_name, note):
    ws.cell(4, 1, "Início").font = S.BOLD_FONT
    ws.cell(4, 1).fill = S.FILL["chrome"]
    b = ws.cell(4, 2, layout.fmt(sheet_name, "=CFG_PERIODO_INICIO"))
    c = ws.cell(4, 3, "Fim"); c.font = S.BOLD_FONT; c.fill = S.FILL["chrome"]; c.alignment = Alignment(horizontal="center", vertical="center")
    d = ws.cell(4, 4, layout.fmt(sheet_name, "=CFG_PERIODO_FIM"))
    for cell in (b, d):
        cell.fill = S.FILL["config"]; cell.border = S.THIN_INPUT; cell.protection = S.UNLOCKED
        cell.font = S.BOLD_FONT; cell.number_format = S.FMT["date"]; cell.alignment = Alignment(horizontal="center", vertical="center")
    last = ws.max_column
    merge_set(ws, f"E4:{get_column_letter(last)}4", note, S.NOTE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1))
    ws.row_dimensions[4].height = 24


def _ranked_top(ws, layout, start_row: int, n: int, helper_start: int, helper_end: int, cols_letters: list[str], top_cols: list[str], helper_name: str, k_label="k"):
    """Escreve bloco Top N a partir de um helper cuja coluna de rank é a última."""
    L = layout
    # helper ranges are direct sheet refs on this report sheet, e.g. B{helper_start}:B{helper_end}
    def hr(letter):
        return f"{letter}{helper_start}:{letter}{helper_end}"

    rank_letter = cols_letters[-1]
    for k in range(1, n + 1):
        r = start_row + k - 1
        _cell(ws, r, 1, k, fmt="int", align=Alignment(horizontal="center", vertical="center"))
        for j, (hcol, tcol) in enumerate(zip(cols_letters[:-1], top_cols[1:])):
            # tcol is a description of how to render; decided by caller via fmt list
            pass
    return None


# ---------------------------------------------------------------------------
# REL_VENDAS
# ---------------------------------------------------------------------------
def build_rel_vendas(wb, layout: Layout) -> None:
    ws = new_custom(wb, "REL_VENDAS", "RELATÓRIO DE VENDAS",
                    "Top 10 produtos e serviços por receita de itens no período e evolução mensal das vendas faturadas.",
                    [6, 14, 36, 12, 15, 15, 15, 11], S.C["steel500"], nav_target="00_INICIO")
    _period_inputs(ws, layout, "REL_VENDAS", "Período aplicado aos rankings e aos meses do ano do início. Receita de itens = subtotal dos itens (sem rateio do desconto extra do pedido).")
    R = layout.range_a1
    # ---------------- Top 10 produtos
    section_bar(ws, 6, 8, "TOP 10 PRODUTOS POR RECEITA DE ITENS NO PERÍODO")
    _hdr(ws, 7, ["#", "Código", "Descrição", "Qtd vendida", "Receita itens (R$)", "Custo (R$)", "Lucro bruto (R$)", "Margem"])
    # helper de produtos
    prod_cap = 600
    hp_start = 52
    hp_end = hp_start + prod_cap - 1
    # helper rows: A=Código, B=Descrição, C=Qtd, D=Receita, E=Custo, F=Lucro, G=Margin, H=Rank
    for i in range(prod_cap):
        r = hp_start + i
        src = 5 + i
        code_ref = f"INDEX({R('VEN_PRODUTOS','CODIGO')},{i + 1})"
        desc_ref = f"INDEX({R('VEN_PRODUTOS','DESCRICAO')},{i + 1})"
        code_f = f'=IF({code_ref}="","",{code_ref})'
        qty_f = (f'=IF({{c:A}}{r}="","",SUMIFS({R("VEN_ITENS","QUANTIDADE")},{R("VEN_ITENS","CODIGO_ITEM")},{{c:A}}{r},{R("VEN_ITENS","TIPO_ITEM")},"Produto",{R("VEN_ITENS","FATURADO")},"Sim",{R("VEN_ITENS","DATA_PEDIDO")},">="&$B$4,{R("VEN_ITENS","DATA_PEDIDO")},"<="&$D$4))')
        rev_f = (f'=IF({{c:A}}{r}="","",SUMIFS({R("VEN_ITENS","SUBTOTAL")},{R("VEN_ITENS","CODIGO_ITEM")},{{c:A}}{r},{R("VEN_ITENS","TIPO_ITEM")},"Produto",{R("VEN_ITENS","FATURADO")},"Sim",{R("VEN_ITENS","DATA_PEDIDO")},">="&$B$4,{R("VEN_ITENS","DATA_PEDIDO")},"<="&$D$4))')
        cost_f = (f'=IF({{c:A}}{r}="","",SUMIFS({R("VEN_ITENS","CUSTO_TOTAL")},{R("VEN_ITENS","CODIGO_ITEM")},{{c:A}}{r},{R("VEN_ITENS","TIPO_ITEM")},"Produto",{R("VEN_ITENS","FATURADO")},"Sim",{R("VEN_ITENS","DATA_PEDIDO")},">="&$B$4,{R("VEN_ITENS","DATA_PEDIDO")},"<="&$D$4))')
        _cell(ws, r, 1, code_f, fmt="text")
        _cell(ws, r, 2, f'=IF({{c:A}}{r}="","",{desc_ref})', fmt="text")
        _cell(ws, r, 3, qty_f, fmt="qty")
        _cell(ws, r, 4, rev_f, fmt="money")
        _cell(ws, r, 5, cost_f, fmt="money")
        _cell(ws, r, 6, f'=IF({{c:A}}{r}="","",{{c:D}}{r}-{{c:E}}{r})', fmt="money")
        _cell(ws, r, 7, f'=IF(OR({{c:A}}{r}="",{{c:D}}{r}<=0),"",{{c:F}}{r}/{{c:D}}{r})', fmt="pct")
        _cell(ws, r, 8, f'=IF(OR({{c:A}}{r}="",{{c:D}}{r}<=0),"",COUNTIFS($D${hp_start}:$D${hp_end},">"&{{c:D}}{r})+COUNTIFS($D${hp_start}:$D${hp_end},{{c:D}}{r},$A${hp_start}:$A${hp_end},"<="&{{c:A}}{r}))', fmt="int")
    # top 10 produtos (linhas 8..17)
    for k in range(1, 11):
        r = 7 + k
        _cell(ws, r, 1, k, fmt="int", align=Alignment(horizontal="center", vertical="center"))
        match = f'MATCH(SMALL($H${hp_start}:$H${hp_end},{k}),$H${hp_start}:$H${hp_end},0)'
        _cell(ws, r, 2, f'=IFERROR(INDEX($A${hp_start}:$A${hp_end},{match}),"")', fmt="text")
        _cell(ws, r, 3, f'=IFERROR(INDEX($B${hp_start}:$B${hp_end},{match}),"")', fmt="text")
        _cell(ws, r, 4, f'=IFERROR(INDEX($C${hp_start}:$C${hp_end},{match}),"")', fmt="qty")
        _cell(ws, r, 5, f'=IFERROR(INDEX($D${hp_start}:$D${hp_end},{match}),"")', fmt="money")
        _cell(ws, r, 6, f'=IFERROR(INDEX($E${hp_start}:$E${hp_end},{match}),"")', fmt="money")
        _cell(ws, r, 7, f'=IFERROR(INDEX($F${hp_start}:$F${hp_end},{match}),"")', fmt="money")
        _cell(ws, r, 8, f'=IFERROR(INDEX($G${hp_start}:$G${hp_end},{match}),"")', fmt="pct")

    # ---------------- Top 10 serviços
    section_bar(ws, 19, 8, "TOP 10 SERVIÇOS POR RECEITA DE ITENS NO PERÍODO")
    _hdr(ws, 20, ["#", "Código", "Descrição", "Qtd vendida", "Receita itens (R$)", "Custo (R$)", "Lucro bruto (R$)", "Margem"])
    svc_cap = 300
    hs_start = hp_end + 3
    hs_end = hs_start + svc_cap - 1
    # A=Código, B=Descrição, C=Qtd, D=Receita, E=Custo, F=Lucro, G=Margin, H=Rank
    for i in range(svc_cap):
        r = hs_start + i
        code_ref = f"INDEX({R('VEN_SERVICOS','CODIGO_SERVICO')},{i + 1})"
        desc_ref = f"INDEX({R('VEN_SERVICOS','DESCRICAO')},{i + 1})"
        _cell(ws, r, 1, f'=IF({code_ref}="","",{code_ref})', fmt="text")
        _cell(ws, r, 2, f'=IF({{c:A}}{r}="","",{desc_ref})', fmt="text")
        _cell(ws, r, 3, f'=IF({{c:A}}{r}="","",SUMIFS({R("VEN_ITENS","QUANTIDADE")},{R("VEN_ITENS","CODIGO_ITEM")},{{c:A}}{r},{R("VEN_ITENS","TIPO_ITEM")},"Serviço",{R("VEN_ITENS","FATURADO")},"Sim",{R("VEN_ITENS","DATA_PEDIDO")},">="&$B$4,{R("VEN_ITENS","DATA_PEDIDO")},"<="&$D$4))', fmt="qty")
        _cell(ws, r, 4, f'=IF({{c:A}}{r}="","",SUMIFS({R("VEN_ITENS","SUBTOTAL")},{R("VEN_ITENS","CODIGO_ITEM")},{{c:A}}{r},{R("VEN_ITENS","TIPO_ITEM")},"Serviço",{R("VEN_ITENS","FATURADO")},"Sim",{R("VEN_ITENS","DATA_PEDIDO")},">="&$B$4,{R("VEN_ITENS","DATA_PEDIDO")},"<="&$D$4))', fmt="money")
        _cell(ws, r, 5, f'=IF({{c:A}}{r}="","",SUMIFS({R("VEN_ITENS","CUSTO_TOTAL")},{R("VEN_ITENS","CODIGO_ITEM")},{{c:A}}{r},{R("VEN_ITENS","TIPO_ITEM")},"Serviço",{R("VEN_ITENS","FATURADO")},"Sim",{R("VEN_ITENS","DATA_PEDIDO")},">="&$B$4,{R("VEN_ITENS","DATA_PEDIDO")},"<="&$D$4))', fmt="money")
        _cell(ws, r, 6, f'=IF({{c:A}}{r}="","",{{c:D}}{r}-{{c:E}}{r})', fmt="money")
        _cell(ws, r, 7, f'=IF(OR({{c:A}}{r}="",{{c:D}}{r}<=0),"",{{c:F}}{r}/{{c:D}}{r})', fmt="pct")
        _cell(ws, r, 8, f'=IF(OR({{c:A}}{r}="",{{c:D}}{r}<=0),"",COUNTIFS($D${hs_start}:$D${hs_end},">"&{{c:D}}{r})+COUNTIFS($D${hs_start}:$D${hs_end},{{c:D}}{r},$A${hs_start}:$A${hs_end},"<="&{{c:A}}{r}))', fmt="int")
    for k in range(1, 11):
        r = 20 + k
        match = f'MATCH(SMALL($H${hs_start}:$H${hs_end},{k}),$H${hs_start}:$H${hs_end},0)'
        _cell(ws, r, 1, k, fmt="int", align=Alignment(horizontal="center", vertical="center"))
        _cell(ws, r, 2, f'=IFERROR(INDEX($A${hs_start}:$A${hs_end},{match}),"")', fmt="text")
        _cell(ws, r, 3, f'=IFERROR(INDEX($B${hs_start}:$B${hs_end},{match}),"")', fmt="text")
        _cell(ws, r, 4, f'=IFERROR(INDEX($C${hs_start}:$C${hs_end},{match}),"")', fmt="qty")
        _cell(ws, r, 5, f'=IFERROR(INDEX($D${hs_start}:$D${hs_end},{match}),"")', fmt="money")
        _cell(ws, r, 6, f'=IFERROR(INDEX($E${hs_start}:$E${hs_end},{match}),"")', fmt="money")
        _cell(ws, r, 7, f'=IFERROR(INDEX($F${hs_start}:$F${hs_end},{match}),"")', fmt="money")
        _cell(ws, r, 8, f'=IFERROR(INDEX($G${hs_start}:$G${hs_end},{match}),"")', fmt="pct")

    # ---------------- Evolução mensal
    section_bar(ws, 32, 8, "EVOLUÇÃO MENSAL — ANO DO INÍCIO DO PERÍODO")
    _hdr(ws, 33, ["Mês", "Pedidos faturados", "Receita líquida (R$)", "Custo (R$)", "Lucro bruto (R$)", "Margem bruta", "Descontos (R$)", "Ticket médio (R$)"])
    year_ref = "YEAR($B$4)"
    for m in range(1, 13):
        r = 33 + m
        c = ws.cell(r, 1, MONTH_NAMES[m - 1]); c.alignment = Alignment(horizontal="center", vertical="center"); c.border = S.THIN_FORMULA; c.fill = S.FILL["chrome"]; c.font = S.BASE_FONT
        base = f'{R("VEN_PEDIDOS","ANO")},{year_ref},{R("VEN_PEDIDOS","MES")},{m},{R("VEN_PEDIDOS","FATURADO")},"Sim"'
        _cell(ws, r, 2, f'=COUNTIFS({base})', fmt="int")
        _cell(ws, r, 3, f'=SUMIFS({R("VEN_PEDIDOS","RECEITA_LIQUIDA")},{base})', fmt="money")
        _cell(ws, r, 4, f'=SUMIFS({R("VEN_PEDIDOS","CUSTO_TOTAL")},{base})', fmt="money")
        _cell(ws, r, 5, f'=IFERROR({{c:C}}{r}-{{c:D}}{r},0)', fmt="money")
        _cell(ws, r, 6, f'=IF({{c:C}}{r}<=0,"",{{c:E}}{r}/{{c:C}}{r})', fmt="pct")
        _cell(ws, r, 7, f'=SUMIFS({R("VEN_PEDIDOS","VALOR_BRUTO")},{base})-SUMIFS({R("VEN_PEDIDOS","RECEITA_LIQUIDA")},{base})', fmt="money")
        _cell(ws, r, 8, f'=IF({{c:B}}{r}<=0,"",{{c:C}}{r}/{{c:B}}{r})', fmt="money")
    r = 46
    c = ws.cell(r, 1, "TOTAL"); c.font = S.BOLD_FONT; c.fill = S.FILL["infoLight"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="center", vertical="center")
    for col in range(2, 9):
        L = get_column_letter(col)
        if col == 6:
            _cell(ws, r, col, f'=IF({ws.cell(r, 3).coordinate}<=0,"",{ws.cell(r, 5).coordinate}/{ws.cell(r, 3).coordinate})', fmt="pct", bold=True)
        elif col == 8:
            _cell(ws, r, col, f'=IF({ws.cell(r, 2).coordinate}<=0,"",{ws.cell(r, 3).coordinate}/{ws.cell(r, 2).coordinate})', fmt="money", bold=True)
        else:
            _cell(ws, r, col, f"=SUM({L}34:{L}45)", fmt="int" if col == 2 else "money", bold=True)

    # Helper labels
    section_bar(ws, hp_start - 2, 8, "BASE DE CÁLCULO — RANKING DE PRODUTOS (NÃO EDITAR)")
    _hdr(ws, hp_start - 1, ["Código", "Descrição", "Qtd", "Receita", "Custo", "Lucro", "Margem", "Rank"])
    section_bar(ws, hs_start - 2, 8, "BASE DE CÁLCULO — RANKING DE SERVIÇOS (NÃO EDITAR)")
    _hdr(ws, hs_start - 1, ["Código", "Descrição", "Qtd", "Receita", "Custo", "Lucro", "Margem", "Rank"])
    _resolve_tokens(ws, layout, "REL_VENDAS")
    ws.freeze_panes = "A8"
    protect(ws)


# ---------------------------------------------------------------------------
# REL_CLIENTES
# ---------------------------------------------------------------------------
def build_rel_clientes(wb, layout: Layout) -> None:
    ws = new_custom(wb, "REL_CLIENTES", "RELATÓRIO DE CLIENTES — RANKING E RELACIONAMENTO",
                    "Top 15 clientes por receita líquida no período e base de cálculo por cliente.",
                    [6, 14, 34, 11, 15, 14, 13, 11], S.C["steel500"], nav_target="00_INICIO")
    _period_inputs(ws, layout, "REL_CLIENTES", "Período aplicado à receita e à quantidade de pedidos. Clientes sem compras no período não entram no ranking.")
    R = layout.range_a1
    section_bar(ws, 6, 8, "TOP 15 CLIENTES POR RECEITA LÍQUIDA NO PERÍODO")
    _hdr(ws, 7, ["#", "ID Cliente", "Nome / Razão social", "Pedidos", "Receita líquida (R$)", "Ticket médio (R$)", "Última compra", "% da receita"])
    cap = 800
    hstart = 28
    hend = hstart + cap - 1
    # helper: A=ID, B=Nome, C=Pedidos, D=Receita, E=Ticket, F=Ultima compra, G=Rank
    for i in range(cap):
        r = hstart + i
        row_in = 5 + i
        cod = f"INDEX({R('CRM_CLIENTES','ID_CLIENTE')},{i + 1})"
        nome = f"INDEX({R('CRM_CLIENTES','NOME')},{i + 1})"
        _cell(ws, r, 1, f'=IF({cod}="","",{cod})', fmt="text")
        _cell(ws, r, 2, f'=IF({{c:A}}{r}="","",{nome})', fmt="text")
        _cell(ws, r, 3, f'=IF({{c:A}}{r}="","",COUNTIFS({R("VEN_PEDIDOS","ID_CLIENTE")},{{c:A}}{r},{R("VEN_PEDIDOS","FATURADO")},"Sim",{R("VEN_PEDIDOS","DATA")},">="&$B$4,{R("VEN_PEDIDOS","DATA")},"<="&$D$4))', fmt="int")
        _cell(ws, r, 4, f'=IF({{c:A}}{r}="","",SUMIFS({R("VEN_PEDIDOS","RECEITA_LIQUIDA")},{R("VEN_PEDIDOS","ID_CLIENTE")},{{c:A}}{r},{R("VEN_PEDIDOS","FATURADO")},"Sim",{R("VEN_PEDIDOS","DATA")},">="&$B$4,{R("VEN_PEDIDOS","DATA")},"<="&$D$4))', fmt="money")
        _cell(ws, r, 5, f'=IF(OR({{c:A}}{r}="",{{c:C}}{r}<=0),"",{{c:D}}{r}/{{c:C}}{r})', fmt="money")
        _cell(ws, r, 6, f'=IF({{c:A}}{r}="","",IF(SUMPRODUCT(MAX(({R("VEN_PEDIDOS","ID_CLIENTE")}={{c:A}}{r})*({R("VEN_PEDIDOS","FATURADO")}="Sim")*({R("VEN_PEDIDOS","DATA")})))=0,"",SUMPRODUCT(MAX(({R("VEN_PEDIDOS","ID_CLIENTE")}={{c:A}}{r})*({R("VEN_PEDIDOS","FATURADO")}="Sim")*({R("VEN_PEDIDOS","DATA")})))))', fmt="date")
        _cell(ws, r, 7, f'=IF(OR({{c:A}}{r}="",{{c:D}}{r}<=0),"",COUNTIFS($D${hstart}:$D${hend},">"&{{c:D}}{r})+COUNTIFS($D${hstart}:$D${hend},{{c:D}}{r},$A${hstart}:$A${hend},"<="&{{c:A}}{r}))', fmt="int")
    total_rev = f'SUMIFS({R("VEN_PEDIDOS","RECEITA_LIQUIDA")},{R("VEN_PEDIDOS","FATURADO")},"Sim",{R("VEN_PEDIDOS","DATA")},">="&$B$4,{R("VEN_PEDIDOS","DATA")},"<="&$D$4)'
    for k in range(1, 16):
        r = 7 + k
        match = f'MATCH(SMALL($G${hstart}:$G${hend},{k}),$G${hstart}:$G${hend},0)'
        _cell(ws, r, 1, k, fmt="int", align=Alignment(horizontal="center", vertical="center"))
        _cell(ws, r, 2, f'=IFERROR(INDEX($A${hstart}:$A${hend},{match}),"")', fmt="text")
        _cell(ws, r, 3, f'=IFERROR(INDEX($B${hstart}:$B${hend},{match}),"")', fmt="text")
        _cell(ws, r, 4, f'=IFERROR(INDEX($C${hstart}:$C${hend},{match}),"")', fmt="int")
        _cell(ws, r, 5, f'=IFERROR(INDEX($D${hstart}:$D${hend},{match}),"")', fmt="money")
        _cell(ws, r, 6, f'=IFERROR(INDEX($E${hstart}:$E${hend},{match}),"")', fmt="money")
        _cell(ws, r, 7, f'=IFERROR(INDEX($F${hstart}:$F${hend},{match}),"")', fmt="date")
        _cell(ws, r, 8, f'=IFERROR(IF(({total_rev})<=0,"",INDEX($D${hstart}:$D${hend},{match})/({total_rev})),"")', fmt="pct")
    section_bar(ws, hstart - 2, 8, "BASE DE CÁLCULO — CLIENTES (NÃO EDITAR)")
    _hdr(ws, hstart - 1, ["ID Cliente", "Nome", "Pedidos", "Receita", "Ticket", "Última compra", "Rank"])
    _resolve_tokens(ws, layout, "REL_CLIENTES")
    ws.freeze_panes = "A8"
    protect(ws)


# ---------------------------------------------------------------------------
# REL_ESTOQUE
# ---------------------------------------------------------------------------
def build_rel_estoque(wb, layout: Layout) -> None:
    ws = new_custom(wb, "REL_ESTOQUE", "RELATÓRIO DE ESTOQUE — POSIÇÃO E TOP 15 POR VALOR",
                    "Resumo do valor imobilizado, itens críticos e ranking dos produtos de maior valor em estoque, com base em EST_SALDOS.",
                    [6, 14, 36, 13, 15, 15, 14, 12], S.C["graphite700"], nav_target="00_INICIO")
    R = layout.range_a1
    section_bar(ws, 5, 8, "POSIÇÃO CONSOLIDADA DO ESTOQUE")
    kpis = [
        ("Valor total imobilizado (R$)", f'=SUM({R("EST_SALDOS","VALOR_ESTOQUE")})', "money"),
        ("Itens cadastrados", f'=SUMPRODUCT(--({R("EST_SALDOS","CODIGO")}<>""))', "int"),
        ("Itens em ruptura", f'=COUNTIF({R("EST_SALDOS","STATUS_ESTOQUE")},"Ruptura")', "int"),
        ("Itens em estoque crítico", f'=COUNTIF({R("EST_SALDOS","STATUS_ESTOQUE")},"Crítico")', "int"),
        ("Itens em atenção", f'=COUNTIF({R("EST_SALDOS","STATUS_ESTOQUE")},"Atenção")', "int"),
        ("Itens com alerta de reposição", f'=COUNTIF({R("EST_SALDOS","ALERTA_REPOSICAO")},"Repor")', "int"),
    ]
    r = 6
    for label, formula, fmt in kpis:
        c = ws.cell(r, 1, label); ws.merge_cells(f"A{r}:C{r}"); c.font = S.BOLD_FONT; c.fill = S.FILL["chrome"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        v = ws.cell(r, 4, formula); v.font = Font(name=S.FONT_NAME, size=11, bold=True, color=S.INK); v.fill = S.FILL["infoLight"]; v.border = S.THIN_FORMULA; v.alignment = Alignment(horizontal="right", vertical="center"); v.number_format = S.FMT[fmt]
        ws.row_dimensions[r].height = 21
        r += 1
    # ABC resumo
    section_bar(ws, 14, 8, "RESUMO DA CLASSIFICAÇÃO ABC")
    _hdr(ws, 15, ["Classe", "Itens", "Valor imobilizado (R$)", "% do valor", "Participação"])
    tot = f'SUM({R("EST_SALDOS","VALOR_ESTOQUE")})'
    for i, cl in enumerate(["A", "B", "C"], start=1):
        r = 15 + i
        _cell(ws, r, 1, cl, fmt="text", align=Alignment(horizontal="center", vertical="center"), bold=True)
        _cell(ws, r, 2, f'=COUNTIF({R("EST_SALDOS","CLASSE_ABC")},"{cl}")', fmt="int")
        _cell(ws, r, 3, f'=SUMIFS({R("EST_SALDOS","VALOR_ESTOQUE")},{R("EST_SALDOS","CLASSE_ABC")},"{cl}")', fmt="money")
        ws.merge_cells(f"D{r}:E{r}")
        _cell(ws, r, 4, f'=IF(({tot})<=0,"",{ws.cell(r, 3).coordinate}/({tot}))', fmt="pct")
    # Top 15
    section_bar(ws, 21, 8, "TOP 15 PRODUTOS POR VALOR IMOBILIZADO (R$)")
    _hdr(ws, 22, ["#", "Código", "Descrição", "Saldo atual", "Custo médio (R$)", "Valor imobilizado (R$)", "Status", "Classe ABC"])
    for k in range(1, 16):
        r = 22 + k
        match = f'IFERROR(MATCH({k},{R("EST_SALDOS","RANK_VALOR")},0),0)'
        def look(col, fmt, default='""'):
            return f'=IF({match}=0,"",INDEX({R("EST_SALDOS",col)},{match}))'
        _cell(ws, r, 1, k, fmt="int", align=Alignment(horizontal="center", vertical="center"))
        _cell(ws, r, 2, look("CODIGO", "text"), fmt="text")
        _cell(ws, r, 3, look("DESCRICAO", "text"), fmt="text")
        _cell(ws, r, 4, look("SALDO_ATUAL", "qty"), fmt="qty")
        _cell(ws, r, 5, look("CUSTO_MEDIO_EFETIVO", "money"), fmt="money")
        _cell(ws, r, 6, look("VALOR_ESTOQUE", "money"), fmt="money")
        _cell(ws, r, 7, look("STATUS_ESTOQUE", "text"), fmt="text")
        _cell(ws, r, 8, look("CLASSE_ABC", "text"), fmt="text")
    note_r = 40
    merge_set(ws, f"A{note_r}:H{note_r}", "O saldo é consolidado por produto (não por depósito). O ranking usa RANK_VALOR calculado em EST_SALDOS. Itens sem valor em estoque não aparecem no top 15. "
              "Para detalhamento por produto, use os filtros de EST_SALDOS.", S.NOTE_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[note_r].height = 34
    protect(ws)


# ---------------------------------------------------------------------------
# REL_FINANCEIRO
# ---------------------------------------------------------------------------
def build_rel_financeiro(wb, layout: Layout) -> None:
    ws = new_custom(wb, "REL_FINANCEIRO", "RELATÓRIO FINANCEIRO — CAIXA, AGING E MENSAL",
                    "Resumo de recebimentos e pagamentos do período, aging de contas a receber/pagar na data de referência e evolução mensal.",
                    [6, 40, 15, 15, 15, 15, 15, 15], S.C["graphite900"], nav_target="00_INICIO")
    _period_inputs(ws, layout, "REL_FINANCEIRO", "Período para o resumo de caixa e para a tabela mensal (ano do início). O aging usa a DATA_REFERENCIA configurada.")
    R = layout.range_a1
    section_bar(ws, 6, 8, "RESUMO DO PERÍODO — REGIME DE CAIXA")
    res = {}
    labels = [
        ("Recebimentos realizados", f'=SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},">="&$B$4,{R("FIN_RECEBIMENTOS","DATA")},"<="&$D$4)', "money"),
        ("Pagamentos realizados", f'=SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},">="&$B$4,{R("FIN_PAGAMENTOS","DATA")},"<="&$D$4)', "money"),
        ("Entradas manuais de caixa", f'=SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&$B$4,{R("FIN_MOV_CAIXA","DATA")},"<="&$D$4,{R("FIN_MOV_CAIXA","EFEITO")},">0")', "money"),
        ("Saídas manuais de caixa", f'=-SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&$B$4,{R("FIN_MOV_CAIXA","DATA")},"<="&$D$4,{R("FIN_MOV_CAIXA","EFEITO")},"<0")', "money"),
    ]
    r = 7
    for label, formula, fmt in labels:
        c = ws.cell(r, 1, label); ws.merge_cells(f"A{r}:B{r}"); c.font = S.BOLD_FONT; c.fill = S.FILL["chrome"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        v = _cell(ws, r, 3, formula, fmt=fmt); res[label] = ws.cell(r, 3).coordinate
        ws.row_dimensions[r].height = 20; r += 1
    c = ws.cell(r, 1, "Resultado de caixa do período"); ws.merge_cells(f"A{r}:B{r}"); c.font = S.BOLD_FONT; c.fill = S.FILL["infoLight"]; c.border = S.THIN_FORMULA
    _cell(ws, r, 3, f'={res["Recebimentos realizados"]}+{res["Entradas manuais de caixa"]}-{res["Pagamentos realizados"]}-{res["Saídas manuais de caixa"]}', fmt="money", bold=True)
    res_row = r

    # Aging
    section_bar(ws, 14, 8, "AGING EM ABERTO — POSIÇÃO NA DATA DE REFERÊNCIA (TÍTULOS COM SALDO > 0)")
    _hdr(ws, 15, ["Faixa", "Descrição", "A receber (R$)", "%", "A pagar (R$)", "%", "Líquido (R$)"])
    # columns: A Faixa (merged A:B?) We'll use A=Faixa (short), B=Descrição? Let's set A=Faixa, B=Descrição, C=Receber, D=%, E=Pagar, F=%, G=Líquido; H empty.
    ranges = [
        ("A vencer", "Vencimento ≥ data de referência"),
        ("Vencido 1-30", "Vencido há 1 a 30 dias"),
        ("Vencido 31-60", "Vencido há 31 a 60 dias"),
        ("Vencido 61-90", "Vencido há 61 a 90 dias"),
        ("Vencido > 90", "Vencido há mais de 90 dias"),
    ]
    def date_crit(extra):
        if extra == "future":
            return f'{R("FIN_RECEBER","VENCIMENTO")},">="&DATA_REFERENCIA'
        lo, hi = extra
        parts = [f'{R("FIN_RECEBER","VENCIMENTO")},"<="&(DATA_REFERENCIA-{lo})']
        if hi is not None:
            parts.append(f'{R("FIN_RECEBER","VENCIMENTO")},">"&(DATA_REFERENCIA-{hi})')
        return ",".join(parts)
    # Simpler: generate args per sheet explicitly
    def sum_aging(receber=True):
        out = []
        for idx, spec in enumerate(["future", (1, 30), (31, 60), (61, 90), (91, None)]):
            total_parts = []
            for sheet, col_extra in ([( "FIN_RECEBER", False), ("FIN_RECEBER_AVULSO", True)] if receber else [("FIN_PAGAR", False), ("FIN_PAGAR_AVULSO", True)]):
                saldo = R(sheet, "SALDO"); venc = R(sheet, "VENCIMENTO")
                args = [saldo]
                if spec == "future":
                    args += [venc, '">="&DATA_REFERENCIA']
                else:
                    lo, hi = spec
                    args += [venc, f'"<="&(DATA_REFERENCIA-{lo})']
                    if hi is not None:
                        args += [venc, f'">"&(DATA_REFERENCIA-{hi})']
                args += [saldo, '">0"']
                if col_extra:
                    args += [R(sheet, "SITUACAO"), '"<>Cancelado"']
                total_parts.append(f'SUMIFS({",".join(args)})')
            out.append("=" + "+".join(total_parts))
        return out
    rec = sum_aging(True); pag = sum_aging(False)
    for i, (faixa, desc) in enumerate(ranges):
        r = 16 + i
        _cell(ws, r, 1, faixa, fmt="text", bold=True)
        _cell(ws, r, 2, desc, fmt="text")
        _cell(ws, r, 3, rec[i], fmt="money")
        _cell(ws, r, 4, f'=IF(SUM($C$16:$C$20)<=0,"",{ws.cell(r,3).coordinate}/SUM($C$16:$C$20))', fmt="pct")
        _cell(ws, r, 5, pag[i], fmt="money")
        _cell(ws, r, 6, f'=IF(SUM($E$16:$E$20)<=0,"",{ws.cell(r,5).coordinate}/SUM($E$16:$E$20))', fmt="pct")
        _cell(ws, r, 7, f'={ws.cell(r,3).coordinate}-{ws.cell(r,5).coordinate}', fmt="money")
        _cell(ws, r, 8, "", fmt="text")
    r = 21
    c = ws.cell(r, 1, "TOTAL"); c.font = S.BOLD_FONT; c.fill = S.FILL["infoLight"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.merge_cells(f"A{r}:B{r}")
    for col, fmt in ((3, "money"), (4, "pct"), (5, "money"), (6, "pct"), (7, "money")):
        L = get_column_letter(col)
        if col in (4, 6):
            _cell(ws, r, col, f'=IF({ws.cell(r, 3 if col == 4 else 5).coordinate}<=0,"",1)', fmt=fmt, bold=True)
        else:
            _cell(ws, r, col, f"=SUM({L}16:{L}20)", fmt=fmt, bold=True)

    # Evolução mensal
    section_bar(ws, 23, 8, "EVOLUÇÃO MENSAL DO CAIXA — ANO DO INÍCIO DO PERÍODO")
    _hdr(ws, 24, ["Mês", "Entradas realizadas (R$)", "Saídas realizadas (R$)", "Resultado (R$)", "Saldo acumulado (R$)", "", "", ""])
    year = "YEAR($B$4)"
    for m in range(1, 13):
        r = 24 + m
        c = ws.cell(r, 1, MONTH_NAMES[m - 1]); c.font = S.BASE_FONT; c.fill = S.FILL["chrome"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="center", vertical="center")
        ent = (f'=SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},">="&DATE({year},{m},1),{R("FIN_RECEBIMENTOS","DATA")},"<="&EOMONTH(DATE({year},{m},1),0))'
               f'+SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&DATE({year},{m},1),{R("FIN_MOV_CAIXA","DATA")},"<="&EOMONTH(DATE({year},{m},1),0),{R("FIN_MOV_CAIXA","EFEITO")},">0")')
        sai = (f'=SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},">="&DATE({year},{m},1),{R("FIN_PAGAMENTOS","DATA")},"<="&EOMONTH(DATE({year},{m},1),0))'
               f'-SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&DATE({year},{m},1),{R("FIN_MOV_CAIXA","DATA")},"<="&EOMONTH(DATE({year},{m},1),0),{R("FIN_MOV_CAIXA","EFEITO")},"<0")')
        _cell(ws, r, 2, ent, fmt="money")
        _cell(ws, r, 3, sai, fmt="money")
        _cell(ws, r, 4, f'={ws.cell(r,2).coordinate}-{ws.cell(r,3).coordinate}', fmt="money")
        if m == 1:
            _cell(ws, r, 5, f'={ws.cell(r,4).coordinate}', fmt="money")
        else:
            _cell(ws, r, 5, f'={ws.cell(r-1,5).coordinate}+{ws.cell(r,4).coordinate}', fmt="money")
    r = 37
    c = ws.cell(r, 1, "TOTAL"); c.font = S.BOLD_FONT; c.fill = S.FILL["infoLight"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="center", vertical="center")
    for col in (2, 3, 4):
        L = get_column_letter(col)
        _cell(ws, r, col, f"=SUM({L}25:{L}36)", fmt="money", bold=True)
    c = ws.cell(r, 5, "=E36"); c.number_format = S.FMT["money"]; c.font = S.BOLD_FONT; c.fill = S.FILL["infoLight"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="right", vertical="center")

    # Gráfico mensal
    ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.title = "Entradas x saídas realizadas (R$)"; ch.style = 2
    ch.height = 8.2; ch.width = 22
    data = Reference(ws, min_col=2, max_col=3, min_row=24, max_row=36)
    cats = Reference(ws, min_col=1, min_row=25, max_row=36)
    ch.add_data(data, titles_from_data=True)
    ch.set_categories(cats)
    ch.series[0].graphicalProperties = GraphicalProperties(solidFill="2A2F39")
    ch.series[1].graphicalProperties = GraphicalProperties(solidFill="9AA4B2")
    ch.y_axis.numFmt = '#,##0'
    ch.legend.position = "b"
    ws.add_chart(ch, "A40")
    merge_set(ws, "A60:H60", "Leitura: o resumo do período e a evolução mensal usam o regime de caixa (recebimentos, pagamentos e movimentos manuais). O aging considera o saldo em aberto dos títulos vencidos e a vencer na DATA_REFERENCIA. "
              "Valores estimados de juros/multa não estão incluídos no aging; consulte FIN_RECEBER/FIN_PAGAR.", S.NOTE_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[60].height = 34
    protect(ws)


def report_sheets():
    return []  # custom builders são registrados em build.py
