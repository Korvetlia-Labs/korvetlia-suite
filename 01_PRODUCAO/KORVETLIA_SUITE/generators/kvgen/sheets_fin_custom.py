"""Demonstrativos financeiros customizados: DRE, fluxo mensal, fluxo diário/semanal."""
from __future__ import annotations

from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.fill import PatternFillProperties, ColorChoice
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from . import styles as S
from .custom_common import new_custom, merge_set, paint, section_bar, protect
from .layout import Layout

MONTH_NAMES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
CHART_COLORS = ["2A2F39", "56606E", "7A8594", "9AA4B2", "C3CBD6"]


def _header_cell(ws, row, col, text, fill="graphite800", font=None):
    c = ws.cell(row, col, text)
    c.font = font or S.HEADER_FONT
    c.fill = S.FILL[fill]
    c.border = S.THIN_HEADER
    c.alignment = S.ALIGNMENTS["header"]
    return c


def _line_cell(ws, row, col, value, fmt=None, kind="formula", bold=False, fill=None):
    c = ws.cell(row, col, value)
    st = S.KIND_STYLE.get(kind, S.KIND_STYLE["formula"])
    c.font = Font(name=S.FONT_NAME, size=9.5, bold=bold, color=S.INK)
    c.fill = fill or st["fill"]
    c.border = st["border"]
    c.protection = S.UNLOCKED if kind == "config" else S.LOCKED
    c.alignment = Alignment(horizontal="right", vertical="center")
    if fmt:
        c.number_format = S.FMT.get(fmt, fmt)
    return c


def _label_cell(ws, row, col, text, bold=False):
    c = ws.cell(row, col, text)
    c.font = Font(name=S.FONT_NAME, size=9.5, bold=bold, color=S.INK)
    c.fill = S.FILL["chrome"]
    c.border = S.THIN_FORMULA
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    return c


def _chart_bar(ws, title, cats_ref, series_refs, anchor, y_title=None):
    ch = BarChart()
    ch.type = "col"
    ch.grouping = "clustered"
    ch.title = title
    ch.style = 2
    ch.height = 8.2
    ch.width = 24
    for i, ref in enumerate(series_refs):
        ch.add_data(ref, titles_from_data=True)
    ch.set_categories(cats_ref)
    for i, s in enumerate(ch.series):
        s.graphicalProperties = GraphicalProperties(solidFill=CHART_COLORS[i % len(CHART_COLORS)])
        s.graphicalProperties.line.solidFill = CHART_COLORS[i % len(CHART_COLORS)]
    if y_title:
        ch.y_axis.title = y_title
    ch.y_axis.numFmt = '#,##0'
    ch.legend.position = "b"
    ws.add_chart(ch, anchor)
    return ch


def _chart_line(ws, title, cats_ref, series_refs, anchor, y_title=None):
    ch = LineChart()
    ch.title = title
    ch.style = 2
    ch.height = 8.2
    ch.width = 24
    for ref in series_refs:
        ch.add_data(ref, titles_from_data=True)
    ch.set_categories(cats_ref)
    for i, s in enumerate(ch.series):
        s.graphicalProperties = GraphicalProperties()
        s.graphicalProperties.line.solidFill = CHART_COLORS[(i + 1) % len(CHART_COLORS)]
        s.graphicalProperties.line.width = 22000
    if y_title:
        ch.y_axis.title = y_title
    ch.y_axis.numFmt = '#,##0'
    ch.legend.position = "b"
    ws.add_chart(ch, anchor)
    return ch


# ---------------------------------------------------------------------------
# FIN_FLUXO
# ---------------------------------------------------------------------------
def build_fin_fluxo(wb, layout: Layout) -> None:
    widths = [44] + [13] * 12 + [15]
    ws = new_custom(wb, "FIN_FLUXO", "FLUXO DE CAIXA — MENSAL, REALIZADO E PROJETADO",
                    "Entradas e saídas realizadas (recebimentos, pagamentos e movimentos de caixa) e valores em aberto por vencimento. Alterar o ano na célula B4.",
                    widths, S.C["graphite900"], nav_target="00_INICIO")
    last_col = 14
    ws.cell(4, 1, "Ano do fluxo (AAAA)").font = S.BOLD_FONT
    ws.cell(4, 1).fill = S.FILL["chrome"]
    ws.cell(4, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    y = ws.cell(4, 2, layout.fmt("FIN_FLUXO", "=CFG_ANO"))
    y.number_format = "0"
    y.fill = S.FILL["config"]
    y.border = S.THIN_INPUT
    y.font = Font(name=S.FONT_NAME, size=12, bold=True, color=S.INK)
    y.protection = S.UNLOCKED
    y.alignment = Alignment(horizontal="center", vertical="center")
    merge_set(ws, "C4:N4", "Realizado: FIN_RECEBIMENTOS, FIN_PAGAMENTOS e FIN_MOV_CAIXA. Projetado: saldo em aberto de FIN_RECEBER/FIN_PAGAR e avulsos, agrupado por vencimento.",
              S.NOTE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1))
    ws.row_dimensions[4].height = 24

    section_bar(ws, 6, last_col, "FLUXO DE CAIXA MENSAL — ANO SELECIONADO")
    _header_cell(ws, 7, 1, "Linha")
    for m in range(1, 13):
        _header_cell(ws, 7, m + 1, MONTH_NAMES[m - 1])
    _header_cell(ws, 7, 14, "Total")
    ws.row_dimensions[7].height = 24

    R = layout.range_a1

    def mstart(m):
        return f"DATE($B$4,{m},1)"

    def mend(m):
        return f"EOMONTH(DATE($B$4,{m},1),0)"

    rows = {}
    row_defs = [
        ("rec", "Recebimentos realizados", "money",
         lambda m: f'=SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},">="&{mstart(m)},{R("FIN_RECEBIMENTOS","DATA")},"<="&{mend(m)})'),
        ("mov_in", "Entradas manuais de caixa", "money",
         lambda m: f'=SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&{mstart(m)},{R("FIN_MOV_CAIXA","DATA")},"<="&{mend(m)},{R("FIN_MOV_CAIXA","EFEITO")},">0")'),
        ("ent", "TOTAL DE ENTRADAS REALIZADAS", "money", None),
        ("pag", "Pagamentos realizados", "money",
         lambda m: f'=SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},">="&{mstart(m)},{R("FIN_PAGAMENTOS","DATA")},"<="&{mend(m)})'),
        ("mov_out", "Saídas manuais de caixa", "money",
         lambda m: f'=-SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&{mstart(m)},{R("FIN_MOV_CAIXA","DATA")},"<="&{mend(m)},{R("FIN_MOV_CAIXA","EFEITO")},"<0")'),
        ("sai", "TOTAL DE SAÍDAS REALIZADAS", "money", None),
        ("res", "RESULTADO DE CAIXA REALIZADO", "money", None),
        ("prev_in", "Entradas previstas em aberto (por vencimento)", "money",
         lambda m: (f'=SUMIFS({R("FIN_RECEBER","SALDO")},{R("FIN_RECEBER","VENCIMENTO")},">="&{mstart(m)},{R("FIN_RECEBER","VENCIMENTO")},"<="&{mend(m)},{R("FIN_RECEBER","SITUACAO")},"<>Recebido",{R("FIN_RECEBER","SALDO")},">0")'
                    f'+SUMIFS({R("FIN_RECEBER_AVULSO","SALDO")},{R("FIN_RECEBER_AVULSO","VENCIMENTO")},">="&{mstart(m)},{R("FIN_RECEBER_AVULSO","VENCIMENTO")},"<="&{mend(m)},{R("FIN_RECEBER_AVULSO","SITUACAO")},"<>Recebido",{R("FIN_RECEBER_AVULSO","SITUACAO")},"<>Cancelado",{R("FIN_RECEBER_AVULSO","SALDO")},">0")')),
        ("prev_out", "Saídas previstas em aberto (por vencimento)", "money",
         lambda m: (f'=SUMIFS({R("FIN_PAGAR","SALDO")},{R("FIN_PAGAR","VENCIMENTO")},">="&{mstart(m)},{R("FIN_PAGAR","VENCIMENTO")},"<="&{mend(m)},{R("FIN_PAGAR","SITUACAO")},"<>Pago",{R("FIN_PAGAR","SALDO")},">0")'
                    f'+SUMIFS({R("FIN_PAGAR_AVULSO","SALDO")},{R("FIN_PAGAR_AVULSO","VENCIMENTO")},">="&{mstart(m)},{R("FIN_PAGAR_AVULSO","VENCIMENTO")},"<="&{mend(m)},{R("FIN_PAGAR_AVULSO","SITUACAO")},"<>Pago",{R("FIN_PAGAR_AVULSO","SITUACAO")},"<>Cancelado",{R("FIN_PAGAR_AVULSO","SALDO")},">0")')),
        ("proj", "FLUXO LÍQUIDO PROJETADO (realizado + em aberto)", "money", None),
        ("saldo_ini", "Saldo inicial do ano (caixa e bancos)", "money", None),
        ("saldo_real", "Saldo acumulado realizado (fim do mês)", "money", None),
        ("saldo_proj", "Saldo acumulado projetado (fim do mês)", "money", None),
        ("margem_caixa", "Margem de caixa realizada (%)", "pct", None),
    ]
    r = 8
    for key, label, fmt, fn in row_defs:
        rows[key] = r
        bold = key in ("ent", "sai", "res", "proj", "saldo_ini", "saldo_real", "saldo_proj")
        _label_cell(ws, r, 1, label, bold=bold)
        for m in range(1, 13):
            c = r
            col = m + 1
            if key in ("rec", "mov_in", "pag", "mov_out", "prev_in", "prev_out"):
                form = fn(m)
            elif key == "ent":
                form = f"={ws.cell(rows['rec'], col).coordinate}+{ws.cell(rows['mov_in'], col).coordinate}"
            elif key == "sai":
                form = f"={ws.cell(rows['pag'], col).coordinate}+{ws.cell(rows['mov_out'], col).coordinate}"
            elif key == "res":
                form = f"={ws.cell(rows['ent'], col).coordinate}-{ws.cell(rows['sai'], col).coordinate}"
            elif key == "proj":
                form = f"={ws.cell(rows['res'], col).coordinate}+{ws.cell(rows['prev_in'], col).coordinate}-{ws.cell(rows['prev_out'], col).coordinate}"
            elif key == "saldo_ini":
                if m == 1:
                    jan1 = "DATE($B$4,1,1)"
                    form = (f'=SUM({R("00_CONTAS","SALDO_INICIAL")})'
                            f'+SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},"<"&{jan1})'
                            f'+SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},"<"&{jan1})'
                            f'-SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},"<"&{jan1})')
                else:
                    form = "=" + ws.cell(rows["saldo_ini"], m).coordinate
            elif key == "saldo_real":
                prev = ws.cell(rows["saldo_ini"], col).coordinate if m == 1 else ws.cell(rows["saldo_real"], col - 1).coordinate
                form = f"={prev}+{ws.cell(rows['res'], col).coordinate}"
            elif key == "saldo_proj":
                prev = ws.cell(rows["saldo_ini"], col).coordinate if m == 1 else ws.cell(rows["saldo_proj"], col - 1).coordinate
                form = f"={prev}+{ws.cell(rows['proj'], col).coordinate}"
            elif key == "margem_caixa":
                form = f'=IF({ws.cell(rows["ent"], col).coordinate}<=0,"",{ws.cell(rows["res"], col).coordinate}/{ws.cell(rows["ent"], col).coordinate})'
            _line_cell(ws, c, col, form, fmt=fmt, bold=bold)
        # total column N (14)
        col = 14
        if key == "saldo_ini":
            form = "=" + ws.cell(rows["saldo_ini"], 2).coordinate
            _line_cell(ws, r, col, form, fmt=fmt, bold=bold)
        elif key == "saldo_real":
            _line_cell(ws, r, col, "=" + ws.cell(rows["saldo_real"], 13).coordinate, fmt=fmt, bold=bold)
        elif key == "saldo_proj":
            _line_cell(ws, r, col, "=" + ws.cell(rows["saldo_proj"], 13).coordinate, fmt=fmt, bold=bold)
        elif key == "margem_caixa":
            _line_cell(ws, r, col, f'=IF({ws.cell(rows["ent"], 14).coordinate}<=0,"",{ws.cell(rows["res"], 14).coordinate}/{ws.cell(rows["ent"], 14).coordinate})', fmt=fmt, bold=bold)
        else:
            _line_cell(ws, r, col, f"=SUM(B{r}:M{r})", fmt=fmt, bold=bold)
        ws.row_dimensions[r].height = 20
        r += 1

    # CF: resultado/proj/negativos em vermelho
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import PatternFill
    red = PatternFill("solid", fgColor="FBE9E9")
    for key in ("res", "proj"):
        rng = f"B{rows[key]}:N{rows[key]}"
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f"B{rows[key]}<0"], fill=red, font=Font(color="8A1F1F"), stopIfTrue=False))

    # Gráficos
    cats = Reference(ws, min_col=2, min_row=7, max_col=13, max_row=7)
    data1 = Reference(ws, min_col=1, min_row=rows["ent"], max_col=13, max_row=rows["sai"])
    _chart_bar(ws, "Entradas x saídas realizadas (R$)", cats, [data1], f"A{r + 1}")
    data2 = Reference(ws, min_col=1, min_row=rows["saldo_real"], max_col=13, max_row=rows["saldo_proj"])
    _chart_line(ws, "Saldo acumulado: realizado x projetado (R$)", cats, [data2], f"A{r + 18}")

    note_row = r + 34
    merge_set(ws, f"A{note_row}:N{note_row}",
              "Leitura: 'realizado' considera apenas valores já recebidos/pagos ou movimentos de caixa. 'Previsto' considera o saldo em aberto com vencimento em cada mês, inclusive vencidos. "
              "Não substitui fluxo de caixa contábil nem projeções contratuais.",
              S.NOTE_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[note_row].height = 30
    ws.freeze_panes = "B8"
    protect(ws)


# ---------------------------------------------------------------------------
# FIN_FLUXO_DIARIO (diário + resumo semanal)
# ---------------------------------------------------------------------------
def build_fin_fluxo_diario(wb, layout: Layout) -> None:
    widths = [38] + [11] * 31 + [14]
    ws = new_custom(wb, "FIN_FLUXO_DIARIO", "FLUXO DE CAIXA DIÁRIO E SEMANAL",
                    "Detalhamento diário do mês selecionado (realizado e previsto por vencimento) e resumo semanal.",
                    widths, S.C["graphite900"], nav_target="00_INICIO")
    R = layout.range_a1
    last_col = 33
    ws.cell(4, 1, "Mês (1-12)").font = S.BOLD_FONT
    m_cell = ws.cell(4, 2, layout.fmt("FIN_FLUXO_DIARIO", "=MONTH(DATA_REFERENCIA)"))
    m_cell.fill = S.FILL["config"]; m_cell.border = S.THIN_INPUT; m_cell.protection = S.UNLOCKED; m_cell.alignment = Alignment(horizontal="center", vertical="center"); m_cell.number_format = "0"; m_cell.font = S.BOLD_FONT
    c = ws.cell(4, 3, "Ano (AAAA)"); c.font = S.BOLD_FONT; c.alignment = Alignment(horizontal="right", vertical="center")
    a_cell = ws.cell(4, 4, layout.fmt("FIN_FLUXO_DIARIO", "=YEAR(DATA_REFERENCIA)"))
    a_cell.fill = S.FILL["config"]; a_cell.border = S.THIN_INPUT; a_cell.protection = S.UNLOCKED; a_cell.alignment = Alignment(horizontal="center", vertical="center"); a_cell.number_format = "0"; a_cell.font = S.BOLD_FONT
    merge_set(ws, f"E4:J4", "Dias sem movimento ficam zerados. Previsto = saldo em aberto com vencimento no dia.", S.NOTE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1))
    ws.row_dimensions[4].height = 24

    section_bar(ws, 6, last_col, "FLUXO DIÁRIO — MÊS SELECIONADO")
    _header_cell(ws, 7, 1, "Linha")
    for d in range(1, 32):
        _header_cell(ws, 7, d + 1, str(d))
    _header_cell(ws, 7, 33, "Total")
    ws.row_dimensions[7].height = 22

    def daydate(d):
        return f"DATE($D$4,$B$4,{d})"

    row_labels = [
        ("ent", "Entradas realizadas", "money"),
        ("sai", "Saídas realizadas", "money"),
        ("res", "Resultado do dia", "money"),
        ("saldo", "Saldo acumulado no mês (fim do dia)", "money"),
        ("prev_in", "Entradas previstas (vencimento no dia)", "money"),
        ("prev_out", "Saídas previstas (vencimento no dia)", "money"),
        ("proj", "Resultado projetado do dia (realizado + previsto)", "money"),
    ]
    rows = {}
    r = 8
    for key, label, fmt in row_labels:
        rows[key] = r
        _label_cell(ws, r, 1, label, bold=key in ("res", "saldo", "proj"))
        for d in range(1, 32):
            col = d + 1
            if key == "ent":
                form = (f'=SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},{daydate(d)})'
                        f'+SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},{daydate(d)},{R("FIN_MOV_CAIXA","EFEITO")},">0")')
            elif key == "sai":
                form = (f'=SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},{daydate(d)})'
                        f'-SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},{daydate(d)},{R("FIN_MOV_CAIXA","EFEITO")},"<0")')
            elif key == "res":
                form = f"={ws.cell(rows['ent'], col).coordinate}-{ws.cell(rows['sai'], col).coordinate}"
            elif key == "saldo":
                if d == 1:
                    opening = (f'SUM({R("00_CONTAS","SALDO_INICIAL")})'
                               f'+SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},"<"&{daydate(1)})'
                               f'+SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},"<"&{daydate(1)})'
                               f'-SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},"<"&{daydate(1)})')
                    form = f"={opening}+{ws.cell(rows['res'], col).coordinate}"
                else:
                    form = f"={ws.cell(rows['saldo'], col - 1).coordinate}+{ws.cell(rows['res'], col).coordinate}"
            elif key == "prev_in":
                form = (f'=SUMIFS({R("FIN_RECEBER","SALDO")},{R("FIN_RECEBER","VENCIMENTO")},{daydate(d)},{R("FIN_RECEBER","SITUACAO")},"<>Recebido",{R("FIN_RECEBER","SALDO")},">0")'
                        f'+SUMIFS({R("FIN_RECEBER_AVULSO","SALDO")},{R("FIN_RECEBER_AVULSO","VENCIMENTO")},{daydate(d)},{R("FIN_RECEBER_AVULSO","SITUACAO")},"<>Recebido",{R("FIN_RECEBER_AVULSO","SITUACAO")},"<>Cancelado",{R("FIN_RECEBER_AVULSO","SALDO")},">0")')
            elif key == "prev_out":
                form = (f'=SUMIFS({R("FIN_PAGAR","SALDO")},{R("FIN_PAGAR","VENCIMENTO")},{daydate(d)},{R("FIN_PAGAR","SITUACAO")},"<>Pago",{R("FIN_PAGAR","SALDO")},">0")'
                        f'+SUMIFS({R("FIN_PAGAR_AVULSO","SALDO")},{R("FIN_PAGAR_AVULSO","VENCIMENTO")},{daydate(d)},{R("FIN_PAGAR_AVULSO","SITUACAO")},"<>Pago",{R("FIN_PAGAR_AVULSO","SITUACAO")},"<>Cancelado",{R("FIN_PAGAR_AVULSO","SALDO")},">0")')
            elif key == "proj":
                form = (f"={ws.cell(rows['res'], col).coordinate}+{ws.cell(rows['prev_in'], col).coordinate}-{ws.cell(rows['prev_out'], col).coordinate}")
            _line_cell(ws, r, col, form, fmt=fmt, bold=key in ("res", "saldo", "proj"))
        # total
        if key == "saldo":
            _line_cell(ws, r, 33, "=" + ws.cell(rows["saldo"], 32).coordinate, fmt=fmt, bold=True)
        else:
            _line_cell(ws, r, 33, f"=SUM(B{r}:AF{r})", fmt=fmt, bold=key in ("res", "proj"))
        ws.row_dimensions[r].height = 19
        r += 1

    # Resumo semanal
    r += 1
    section_bar(ws, r, last_col, "RESUMO SEMANAL (SOMAS DOS DIAS)")
    r += 1
    week_headers = ["Semana", "Entradas realizadas", "Saídas realizadas", "Resultado realizado", "Entradas previstas", "Saídas previstas", "Resultado projetado"]
    for i, h in enumerate(week_headers, start=1):
        _header_cell(ws, r, i, h)
    ws.row_dimensions[r].height = 32
    hdr_row = r
    r += 1
    weeks = [(1, "Semana 1 (dias 1-7)", 2, 8), (2, "Semana 2 (dias 8-14)", 9, 15), (3, "Semana 3 (dias 15-21)", 16, 22),
             (4, "Semana 4 (dias 22-28)", 23, 29), (5, "Semana 5 (dias 29-31)", 30, 32)]
    for wk, label, c1, c2 in weeks:
        _label_cell(ws, r, 1, label, bold=False)
        L1, L2 = get_column_letter(c1), get_column_letter(c2)
        for j, key in enumerate(["ent", "sai", "res", "prev_in", "prev_out", "proj"], start=2):
            _line_cell(ws, r, j, f"=SUM({L1}{rows[key]}:{L2}{rows[key]})", fmt="money")
        ws.row_dimensions[r].height = 19
        r += 1
    # Total geral
    _label_cell(ws, r, 1, "TOTAL DO MÊS", bold=True)
    for j, key in enumerate(["ent", "sai", "res", "prev_in", "prev_out", "proj"], start=2):
        _line_cell(ws, r, j, f"=SUM(B{hdr_row + 1}:B{hdr_row + 5})" if j == 2 else f"=SUM({get_column_letter(j)}{hdr_row + 1}:{get_column_letter(j)}{hdr_row + 5})", fmt="money", bold=True)
    r += 2
    merge_set(ws, f"A{r}:J{r}", "Leitura: o fluxo diário usa a mesma lógica do fluxo mensal. O saldo acumulado parte do saldo inicial das contas + movimentações anteriores ao 1º dia do mês. "
              "Previsto = saldo em aberto com vencimento exato no dia; títulos vencidos aparecem no dia do vencimento e continuam no saldo em aberto até a baixa.",
              S.NOTE_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[r].height = 34
    ws.freeze_panes = "B8"
    protect(ws)


# ---------------------------------------------------------------------------
# FIN_DRE
# ---------------------------------------------------------------------------
def build_fin_dre(wb, layout: Layout) -> None:
    widths = [44] + [13] * 12 + [15]
    ws = new_custom(wb, "FIN_DRE", "DRE GERENCIAL — DEMONSTRATIVO DE RESULTADO",
                    "Receitas, custos, despesas e resultado por mês (regime de competência gerencial). Alterar o ano na célula B4. Não substitui a contabilidade oficial.",
                    widths, S.C["graphite900"], nav_target="00_INICIO")
    R = layout.range_a1
    last_col = 14
    ws.cell(4, 1, "Ano do DRE (AAAA)").font = S.BOLD_FONT
    ws.cell(4, 1).fill = S.FILL["chrome"]
    ws.cell(4, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    y = ws.cell(4, 2, layout.fmt("FIN_DRE", "=CFG_ANO"))
    y.number_format = "0"; y.fill = S.FILL["config"]; y.border = S.THIN_INPUT; y.protection = S.UNLOCKED
    y.font = Font(name=S.FONT_NAME, size=12, bold=True, color=S.INK); y.alignment = Alignment(horizontal="center", vertical="center")
    merge_set(ws, "C4:N4", "Receita e custos: pedidos Faturados/Entregues. Despesas: títulos de FIN_PAGAR_AVULSO com grupo Despesa (não cancelados). Tributos: estimativa configurável (CFG_ALIQ_SIMPLES).",
              S.NOTE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1))
    ws.row_dimensions[4].height = 24
    section_bar(ws, 6, last_col, "DRE GERENCIAL — VALORES MENSAIS")
    _header_cell(ws, 7, 1, "Linha contábil")
    for m in range(1, 13):
        _header_cell(ws, 7, m + 1, MONTH_NAMES[m - 1])
    _header_cell(ws, 7, 14, "Total / Ano")
    ws.row_dimensions[7].height = 24

    lines = [
        ("receita_bruta", "Receita bruta (vendas faturadas)", "money", True),
        ("deducoes", "(−) Deduções e descontos", "money", False),
        ("receita_liquida", "RECEITA LÍQUIDA", "money", True),
        ("custos", "(−) Custos dos produtos e serviços vendidos", "money", False),
        ("lucro_bruto", "LUCRO BRUTO", "money", True),
        ("despesas", "(−) Despesas operacionais", "money", False),
        ("tributos", "(−) Tributos estimados (estimativa configurável)", "money", False),
        ("resultado", "RESULTADO OPERACIONAL GERENCIAL", "money", True),
        ("margem_bruta", "Margem bruta (%)", "pct", False),
        ("margem_operacional", "Margem operacional (%)", "pct", False),
    ]
    rows = {k: 8 + i for i, (k, *_rest) in enumerate(lines)}
    for key, label, fmt, bold in lines:
        r = rows[key]
        _label_cell(ws, r, 1, label, bold=bold)
        for m in range(1, 13):
            col = m + 1
            if key == "receita_bruta":
                form = (f'=SUMIFS({R("VEN_PEDIDOS","VALOR_BRUTO")},{R("VEN_PEDIDOS","ANO")},$B$4,{R("VEN_PEDIDOS","MES")},{m},{R("VEN_PEDIDOS","FATURADO")},"Sim")')
            elif key == "deducoes":
                form = (f'=SUMIFS({R("VEN_PEDIDOS","VALOR_BRUTO")},{R("VEN_PEDIDOS","ANO")},$B$4,{R("VEN_PEDIDOS","MES")},{m},{R("VEN_PEDIDOS","FATURADO")},"Sim")'
                        f'-SUMIFS({R("VEN_PEDIDOS","RECEITA_LIQUIDA")},{R("VEN_PEDIDOS","ANO")},$B$4,{R("VEN_PEDIDOS","MES")},{m},{R("VEN_PEDIDOS","FATURADO")},"Sim")')
            elif key == "receita_liquida":
                form = f"={ws.cell(rows['receita_bruta'], col).coordinate}-{ws.cell(rows['deducoes'], col).coordinate}"
            elif key == "custos":
                form = f'=SUMIFS({R("VEN_PEDIDOS","CUSTO_TOTAL")},{R("VEN_PEDIDOS","ANO")},$B$4,{R("VEN_PEDIDOS","MES")},{m},{R("VEN_PEDIDOS","FATURADO")},"Sim")'
            elif key == "lucro_bruto":
                form = f"={ws.cell(rows['receita_liquida'], col).coordinate}-{ws.cell(rows['custos'], col).coordinate}"
            elif key == "despesas":
                form = (f'=SUMIFS({R("FIN_PAGAR_AVULSO","VALOR_ATUAL")},{R("FIN_PAGAR_AVULSO","ANO")},$B$4,{R("FIN_PAGAR_AVULSO","MES")},{m},'
                        f'{R("FIN_PAGAR_AVULSO","GRUPO_CATEGORIA")},"Despesa",{R("FIN_PAGAR_AVULSO","SITUACAO")},"<>Cancelado")')
            elif key == "tributos":
                form = f"=ROUND({ws.cell(rows['receita_liquida'], col).coordinate}*CFG_ALIQ_SIMPLES,2)"
            elif key == "resultado":
                form = (f"={ws.cell(rows['lucro_bruto'], col).coordinate}-{ws.cell(rows['despesas'], col).coordinate}"
                        f"-{ws.cell(rows['tributos'], col).coordinate}")
            elif key == "margem_bruta":
                form = f'=IF({ws.cell(rows["receita_liquida"], col).coordinate}<=0,"",{ws.cell(rows["lucro_bruto"], col).coordinate}/{ws.cell(rows["receita_liquida"], col).coordinate})'
            elif key == "margem_operacional":
                form = f'=IF({ws.cell(rows["receita_liquida"], col).coordinate}<=0,"",{ws.cell(rows["resultado"], col).coordinate}/{ws.cell(rows["receita_liquida"], col).coordinate})'
            _line_cell(ws, r, col, form, fmt=fmt, bold=bold)
        # total column
        if key == "margem_bruta":
            form = f'=IF({ws.cell(rows["receita_liquida"], 14).coordinate}<=0,"",{ws.cell(rows["lucro_bruto"], 14).coordinate}/{ws.cell(rows["receita_liquida"], 14).coordinate})'
        elif key == "margem_operacional":
            form = f'=IF({ws.cell(rows["receita_liquida"], 14).coordinate}<=0,"",{ws.cell(rows["resultado"], 14).coordinate}/{ws.cell(rows["receita_liquida"], 14).coordinate})'
        else:
            form = f"=SUM(B{r}:M{r})"
        _line_cell(ws, r, 14, form, fmt=fmt, bold=bold)
        ws.row_dimensions[r].height = 21

    # CF: resultado negativo
    from openpyxl.formatting.rule import FormulaRule
    red = PatternFill("solid", fgColor="FBE9E9")
    for key in ("resultado", "lucro_bruto"):
        r = rows[key]
        ws.conditional_formatting.add(f"B{r}:N{r}", FormulaRule(formula=[f"B{r}<0"], fill=red, font=Font(color="8A1F1F"), stopIfTrue=False))

    # Gráfico de barras: receita líquida, custos, despesas e resultado
    cats = Reference(ws, min_col=2, min_row=7, max_col=13, max_row=7)
    # série 1: receita líquida
    from openpyxl.chart import Series
    ch = BarChart()
    ch.type = "col"; ch.grouping = "clustered"; ch.title = "DRE gerencial mensal (R$)"; ch.style = 2
    ch.height = 8.5; ch.width = 24
    for key, color in (("receita_liquida", "2A2F39"), ("custos", "9AA4B2"), ("despesas", "7A8594"), ("resultado", "56606E")):
        r = rows[key]
        ref = Reference(ws, min_col=2, min_row=r, max_col=13, max_row=r)
        s = Series(ref, title=lines[[x[0] for x in lines].index(key)][1].replace("= ", ""))
        s.graphicalProperties = GraphicalProperties(solidFill=color)
        ch.series.append(s)
    ch.set_categories(cats)
    ch.y_axis.numFmt = '#,##0'
    ch.legend.position = "b"
    ws.add_chart(ch, f"A{rows['margem_operacional'] + 2}")

    note_row = rows["margem_operacional"] + 20
    merge_set(ws, f"A{note_row}:N{note_row}",
              "Premissas: (1) receita e custo pelo regime de competência dos pedidos faturados/entregues; (2) despesas operacionais pelos títulos avulsos com grupo Despesa e situação diferente de Cancelado; "
              "(3) tributos calculados pela alíquota estimada CFG_ALIQ_SIMPLES, configurável e não universal; (4) não inclui depreciação, provisões contábeis, resultado financeiro nem ajustes fiscais. "
              "Demonstrativo gerencial — não substitui a contabilidade oficial.",
              S.NOTE_FONT, S.FILL["infoLight"], Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    ws.row_dimensions[note_row].height = 44
    ws.freeze_panes = "B8"
    protect(ws)
