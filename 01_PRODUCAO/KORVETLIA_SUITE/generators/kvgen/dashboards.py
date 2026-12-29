"""Dashboards especializados — indicadores calculados a partir dos registros internos."""
from __future__ import annotations

from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from . import styles as S
from .custom_common import new_custom, merge_set, paint, section_bar, protect
from .layout import Layout
from .sheets_config import lref, LIST_LEN, AUX_LISTS

MONTHS = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
CARD_COLS = [("B", "F"), ("H", "L"), ("N", "R"), ("T", "X")]
CARD_FILL = PatternFill("solid", fgColor=S.C["graphite800"])
CARD_LABEL_FILL = PatternFill("solid", fgColor=S.C["graphite700"])
CARD_BORDER = Border(left=Side(style="thin", color=S.C["steel600"]), right=Side(style="thin", color=S.C["steel600"]),
                     top=Side(style="thin", color=S.C["steel600"]), bottom=Side(style="thin", color=S.C["steel600"]))
CHART_COLORS = ["2A2F39", "56606E", "7A8594", "9AA4B2", "C3CBD6"]


class Dash:
    def __init__(self, wb, layout: Layout, name: str, title: str, desc: str, filters: list[tuple], note: str = ""):
        self.wb = wb
        self.layout = layout
        self.name = name
        widths = [2] + [10.6] * 24
        self.ws = new_custom(wb, name, title, desc, widths, S.C["graphite800"], nav_target="00_INICIO", zoom=85)
        self.ws.freeze_panes = "A5"
        self.f: dict[str, str] = {}
        self.fmt_of: dict[str, str] = {}
        # linha 4 — filtros (até 8): rótulo em B,D,F... valor em C,E,G...
        for i, fdef in enumerate(filters):
            key, label, kind, default_fmt = fdef[0], fdef[1], fdef[2], fdef[3]
            default = fdef[4] if len(fdef) > 4 else ""
            lab_col = 2 + 2 * i
            val_col = lab_col + 1
            lab = self.ws.cell(4, lab_col, label)
            lab.font = Font(name=S.FONT_NAME, size=8, bold=True, color=S.C["steel500"])
            lab.fill = S.FILL["chrome"]
            lab.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
            val = self.ws.cell(4, val_col, default if default != "" else None)
            val.fill = S.FILL["white"]
            val.border = S.THIN_INPUT
            val.protection = S.UNLOCKED
            val.font = Font(name=S.FONT_NAME, size=9.5, bold=True, color=S.INK)
            val.alignment = Alignment(horizontal="center", vertical="center")
            if kind == "date":
                val.number_format = S.FMT["date"]
            self.f[key] = f"${get_column_letter(val_col)}$4"
            self.fmt_of[key] = kind
        self.ws.row_dimensions[4].height = 30
        # linha 5 — nota de filtros
        merge_set(self.ws, "B5:Y5", note or "Filtros em branco significam 'todos'. Datas no formato DD/MM/AAAA. O painel é calculado ao vivo a partir das tabelas internas.",
                  S.NOTE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1))
        self.ws.row_dimensions[5].height = 20
        self.ws.row_dimensions[6].height = 22
        section_bar(self.ws, 6, 25, "INDICADORES", height=22)
        self.row = 7

    # -- helpers de fórmula -------------------------------------------------
    def opt(self, key: str, rng: str) -> str:
        c = self.f[key]
        return f'(({c}="")+({c}={rng})>0)'

    def opt_conds(self, mapping: dict[str, str]) -> list[str]:
        return [self.opt(k, rng) for k, rng in mapping.items() if k in self.f]

    def sp_sum(self, value: str, conds: list[str]) -> str:
        if not conds:
            return f"=SUMPRODUCT({value})"
        return "=SUMPRODUCT(" + "*".join(f"({c})" for c in conds) + f",{value})"

    def sp_count(self, conds: list[str]) -> str:
        return "=SUMPRODUCT(" + "*".join(f"({c})" for c in conds) + ")"

    def R(self, sheet: str, key: str) -> str:
        return self.layout.range_a1(sheet, key)

    # -- cartões KPI ---------------------------------------------------------
    def _card(self, row: int, slot: int, kpi: dict):
        c1, c2 = CARD_COLS[slot]
        fmt = kpi.get("fmt", "text")
        label, value, hint = kpi["label"], kpi["formula"], kpi.get("hint", "")
        merge_set(self.ws, f"{c1}{row}:{c2}{row}", label, S.KPI_LABEL_FONT, CARD_LABEL_FILL,
                  Alignment(horizontal="left", vertical="center", indent=1), CARD_BORDER)
        is_text = fmt == "text"
        top = merge_set(self.ws, f"{c1}{row+1}:{c2}{row+1}", value,
                        Font(name=S.FONT_NAME, size=11 if is_text else 17, bold=True, color=S.C["chrome"]),
                        CARD_FILL, Alignment(horizontal="left", vertical="center", indent=1, wrap_text=False), CARD_BORDER)
        if fmt in S.FMT:
            top.number_format = S.FMT[fmt]
        merge_set(self.ws, f"{c1}{row+2}:{c2}{row+2}", hint, S.KPI_HINT_FONT, CARD_LABEL_FILL,
                  Alignment(horizontal="left", vertical="center", indent=1), CARD_BORDER)
        self.ws.row_dimensions[row].height = 17
        self.ws.row_dimensions[row + 1].height = 28
        self.ws.row_dimensions[row + 2].height = 17

    def add_kpis(self, kpis: list[dict]):
        i = 0
        while i < len(kpis):
            band = kpis[i:i + 4]
            for slot, kpi in enumerate(band):
                self._card(self.row, slot, kpi)
            self.ws.row_dimensions[self.row + 3].height = 6
            self.row += 4
            i += 4
        self.row += 1

    # -- tabelas -------------------------------------------------------------
    def table(self, headers: list[str], rows: list[list], fmts: list[str] | None = None, start_col: int = 2,
              header_height: float = 30, row_height: float = 20):
        hr = self.row
        for j, h in enumerate(headers):
            c = self.ws.cell(hr, start_col + j, h)
            c.font = S.HEADER_FONT
            c.fill = S.FILL["graphite800"]
            c.border = S.THIN_HEADER
            c.alignment = S.ALIGNMENTS["header"]
        self.ws.row_dimensions[hr].height = header_height
        end_row = hr + len(rows) - 1
        for i, vals in enumerate(rows):
            r = hr + 1 + i
            for j, v in enumerate(vals):
                if isinstance(v, str) and "__HR__" in v:
                    v = v.replace("__HR__", str(hr + 1)).replace("__END__", str(end_row))
                c = self.ws.cell(r, start_col + j, v)
                c.font = Font(name=S.FONT_NAME, size=9, color=S.INK, bold=(i == len(rows) - 1 and str(vals[0]).startswith("TOTAL")))
                c.fill = S.FILL["chrome"]
                c.border = S.THIN_FORMULA
                c.protection = S.LOCKED
                fmt = fmts[j] if fmts and j < len(fmts) else "text"
                if fmt == "text":
                    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
                    c.number_format = "@"
                elif fmt == "center":
                    c.alignment = Alignment(horizontal="center", vertical="center")
                    c.number_format = "@"
                else:
                    c.alignment = Alignment(horizontal="right", vertical="center")
                    c.number_format = S.FMT.get(fmt, "General")
            self.ws.row_dimensions[r].height = row_height
        self.row = hr + 1 + len(rows) + 1
        return hr

    # -- gráficos ------------------------------------------------------------
    def charts(self, headers: list[str], rows: list[list], charts: list[dict], title: str, fmts: list[str] | None = None,
               start_col: int = 2, advance: int = 19):
        section_bar(self.ws, self.row, 25, title, fill=S.FILL["graphite700"], height=22)
        self.row += 1
        hr = self.table(headers, rows, fmts=fmts, start_col=start_col, header_height=28, row_height=18)
        data_start = hr + 1
        nrows = len(rows)
        cat_col = start_col
        anchors = {"B": 2, "N": 14}
        for spec in charts:
            kind = spec.get("kind", "bar")
            if kind == "bar":
                ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"
            elif kind == "line":
                ch = LineChart()
            elif kind == "pie":
                ch = PieChart()
            else:
                ch = BarChart(); ch.type = "col"
            ch.title = spec.get("title", "")
            ch.style = 2
            ch.height = spec.get("height", 8.0)
            ch.width = spec.get("width", 13.0)
            for j in spec.get("series", [1]):
                col = start_col + j
                ref = Reference(self.ws, min_col=col, min_row=hr, max_row=hr + nrows)
                ch.add_data(ref, titles_from_data=True)
            cats = Reference(self.ws, min_col=cat_col, min_row=data_start, max_row=data_start + nrows - 1)
            ch.set_categories(cats)
            if kind in ("bar", "line"):
                for i, s in enumerate(ch.series):
                    color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
                    s.graphicalProperties = GraphicalProperties()
                    if kind == "bar":
                        s.graphicalProperties.solidFill = color
                        s.graphicalProperties.line.solidFill = color
                    else:
                        s.graphicalProperties.line.solidFill = color
                        s.graphicalProperties.line.width = 22000
                ch.y_axis.numFmt = "#,##0"
                if spec.get("y_title"):
                    ch.y_axis.title = spec["y_title"]
                ch.legend.position = "b"
            else:
                for i, s in enumerate(ch.series):
                    s.graphicalProperties = GraphicalProperties(solidFill=CHART_COLORS[i % len(CHART_COLORS)])
                ch.legend.position = "b"
            anchor = spec.get("anchor", "B")
            self.ws.add_chart(ch, f"{anchor}{self.row}")
        self.row += advance

    def finish(self):
        protect(self.ws)


# ===========================================================================
# DASH_EXECUTIVO
# ===========================================================================
def build_executivo(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_EXECUTIVO", "DASHBOARD EXECUTIVO",
             "Visão consolidada do negócio: vendas, resultado, caixa, carteira, estoque e alertas. Filtros por período, empresa, filial, centro de custo, responsável e situação.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("empresa", "ID Empresa", "text", "text", ""),
              ("filial", "ID Filial", "text", "text", ""),
              ("centro", "ID Centro de custo", "text", "text", ""),
              ("resp", "Vendedor / responsável", "text", "text", ""),
              ("situacao", "Situação do pedido", "text", "text", "")],
             "Período aplica-se aos indicadores de vendas, compras e caixa. Em branco = todos. 'Produto/Serviço mais vendido' segue o período de REL_VENDAS. Despesas consideram apenas o filtro de centro de custo.")
    R = d.R
    P, AP, O, CMP, EST, SVC = "VEN_PEDIDOS", "FIN_PAGAR_AVULSO", "VEN_ORCAMENTOS", "COM_COMPRAS", "EST_SALDOS", "SRV_APONTAMENTOS"
    dtP = f'({R(P,"DATA")}>={d.f["inicio"]})*({R(P,"DATA")}<={d.f["fim"]})'
    fat = f'({R(P,"FATURADO")}="Sim")'
    optsP = d.opt_conds({"empresa": R(P, "ID_EMPRESA"), "filial": R(P, "ID_FILIAL"), "centro": R(P, "ID_CENTRO_CUSTO"), "resp": R(P, "VENDEDOR"), "situacao": R(P, "STATUS")})
    baseP = [dtP, fat] + optsP
    dtAP = f'({R(AP,"DATA_EMISSAO")}>={d.f["inicio"]})*({R(AP,"DATA_EMISSAO")}<={d.f["fim"]})'
    baseAP = [dtAP, f'({R(AP,"GRUPO_CATEGORIA")}="Despesa")', f'({R(AP,"SITUACAO")}<>"Cancelado")'] + d.opt_conds({"centro": R(AP, "ID_CENTRO_CUSTO")})
    dtO = f'({R(O,"DATA")}>={d.f["inicio"]})*({R(O,"DATA")}<={d.f["fim"]})'
    baseO_all = [dtO]
    baseO_filt = [dtO] + d.opt_conds({"resp": R(O, "VENDEDOR"), "situacao": R(O, "STATUS")})
    _orc_aprov = d.sp_count([dtO, f'({R(O,"STATUS")}="Aprovado")'])[1:]
    _orc_total = d.sp_count(baseO_all)[1:]
    dtC = f'({R(CMP,"DATA_PEDIDO")}>={d.f["inicio"]})*({R(CMP,"DATA_PEDIDO")}<={d.f["fim"]})'
    baseC = [dtC, f'(({R(CMP,"STATUS")}="Aprovada")+({R(CMP,"STATUS")}="Enviada")+({R(CMP,"STATUS")}="Recebida")>0)'] + d.opt_conds({"centro": R(CMP, "ID_CENTRO_CUSTO"), "empresa": R(CMP, "ID_EMPRESA"), "filial": R(CMP, "ID_FILIAL"), "situacao": R(CMP, "STATUS")})
    baseCpend = [dtC, f'(({R(CMP,"STATUS")}="Solicitada")+({R(CMP,"STATUS")}="Em cotação")+({R(CMP,"STATUS")}="Aprovada")+({R(CMP,"STATUS")}="Enviada")>0)'] + d.opt_conds({"centro": R(CMP, "ID_CENTRO_CUSTO"), "empresa": R(CMP, "ID_EMPRESA"), "filial": R(CMP, "ID_FILIAL"), "situacao": R(CMP, "STATUS")})
    baseVendPend = [dtP] + optsP + [f'(({R(P,"STATUS")}="Orçamento")+({R(P,"STATUS")}="Aguardando aprovação")+({R(P,"STATUS")}="Em separação")>0)']

    flx_receb = f'SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},">="&{d.f["inicio"]},{R("FIN_RECEBIMENTOS","DATA")},"<="&{d.f["fim"]})'
    flx_pag = f'SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},">="&{d.f["inicio"]},{R("FIN_PAGAMENTOS","DATA")},"<="&{d.f["fim"]})'
    flx_mov = f'SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&{d.f["inicio"]},{R("FIN_MOV_CAIXA","DATA")},"<="&{d.f["fim"]})'
    despesas_formula = d.sp_sum(R(AP, "VALOR_ATUAL"), baseAP)
    kpis = [
        dict(label="FATURAMENTO BRUTO (PEDIDOS FATURADOS)", formula=d.sp_sum(R(P, "VALOR_BRUTO"), baseP), fmt="money", hint="Soma dos valores brutos dos itens dos pedidos faturados/entregues."),
        dict(label="RECEITA LÍQUIDA GERENCIAL", formula=d.sp_sum(R(P, "RECEITA_LIQUIDA"), baseP), fmt="money", hint="Faturamento bruto − descontos dos itens e do pedido."),
        dict(label="CUSTOS (CMV/CSV)", formula=d.sp_sum(R(P, "CUSTO_TOTAL"), baseP), fmt="money", hint="Custo dos itens vendidos (produto: custo médio; serviço: custo base)."),
        dict(label="DESPESAS (TÍTULOS AVULSOS)", formula=despesas_formula, fmt="money", hint="FIN_PAGAR_AVULSO, grupo Despesa, não cancelados; filtro de centro de custo."),
        dict(label="LUCRO BRUTO", formula=d.sp_sum(R(P, "LUCRO_BRUTO"), baseP), fmt="money", hint="Receita líquida − custos."),
        dict(label="RESULTADO OPERACIONAL GERENCIAL", formula=f"={d.sp_sum(R(P,'LUCRO_BRUTO'), baseP)[1:]}-{despesas_formula[1:]}", fmt="money", hint="Lucro bruto − despesas (antes de tributos sobre o lucro)."),
        dict(label="FLUXO DE CAIXA NO PERÍODO", formula=f"={flx_receb}+{flx_mov}-{flx_pag}", fmt="money", hint="Recebimentos + movimentos de caixa − pagamentos."),
        dict(label="SALDO DISPONÍVEL", formula=f"=SUM({R('FIN_SALDOS_CONTAS','SALDO_CALCULADO')})", fmt="money", hint="Soma dos saldos calculados das contas (posição atual)."),
        dict(label="CONTAS A RECEBER EM ABERTO", formula=f"=SUM({R('FIN_RECEBER','SALDO')})+SUM({R('FIN_RECEBER_AVULSO','SALDO')})", fmt="money", hint="Saldo em aberto de vendas e títulos avulsos (posição atual)."),
        dict(label="CONTAS A PAGAR EM ABERTO", formula=f"=SUM({R('FIN_PAGAR','SALDO')})+SUM({R('FIN_PAGAR_AVULSO','SALDO')})", fmt="money", hint="Saldo em aberto de compras e títulos avulsos (posição atual)."),
        dict(label="INADIMPLÊNCIA (SALDO VENCIDO)", formula=f'=SUMIFS({R("FIN_RECEBER","SALDO")},{R("FIN_RECEBER","SITUACAO")},"Vencido")+SUMIFS({R("FIN_RECEBER_AVULSO","SALDO")},{R("FIN_RECEBER_AVULSO","SITUACAO")},"Vencido")', fmt="money", hint="Saldo de títulos vencidos. Percentual sobre a carteira em DASH_FINANCEIRO."),
        dict(label="VENDAS REALIZADAS (PEDIDOS)", formula=d.sp_count(baseP), fmt="int", hint="Pedidos faturados/entregues no período e filtros."),
        dict(label="VENDAS PENDENTES (PEDIDOS)", formula=d.sp_count(baseVendPend), fmt="int", hint="Pedidos em orçamento, aguardando aprovação ou em separação no período."),
        dict(label="ORÇAMENTOS EMITIDOS", formula=d.sp_count(baseO_filt), fmt="int", hint="VEN_ORCAMENTOS no período; filtros de vendedor e situação."),
        dict(label="CONVERSÃO COMERCIAL", formula=f'=IFERROR({_orc_aprov}/{_orc_total},0)', fmt="pct", hint="Orçamentos aprovados ÷ orçamentos emitidos no período."),
        dict(label="CLIENTES ATIVOS", formula=f'=COUNTIF({R("CRM_CLIENTES","SITUACAO")},"Ativo")', fmt="int", hint="Clientes com situação Ativo na carteira."),
        dict(label="NOVOS CLIENTES", formula=f'=COUNTIFS({R("CRM_CLIENTES","DATA_CADASTRO")},">="&{d.f["inicio"]},{R("CRM_CLIENTES","DATA_CADASTRO")},"<="&{d.f["fim"]})', fmt="int", hint="Clientes cadastrados no período."),
        dict(label="LEADS", formula=f'=COUNTIFS({R("CRM_LEADS","DATA_ENTRADA")},">="&{d.f["inicio"]},{R("CRM_LEADS","DATA_ENTRADA")},"<="&{d.f["fim"]})', fmt="int", hint="Leads com entrada no período."),
        dict(label="PRODUTO MAIS VENDIDO (REL_VENDAS)", formula='=IF(\'REL_VENDAS\'!$B$8="","Sem vendas no período",\'REL_VENDAS\'!$B$8&" — "&\'REL_VENDAS\'!$C$8)', fmt="text", hint="Conforme ranking de REL_VENDAS (período configurado naquele relatório)."),
        dict(label="SERVIÇO MAIS VENDIDO (REL_VENDAS)", formula='=IF(\'REL_VENDAS\'!$B$21="","Sem vendas no período",\'REL_VENDAS\'!$B$21&" — "&\'REL_VENDAS\'!$C$21)', fmt="text", hint="Conforme ranking de REL_VENDAS (período configurado naquele relatório)."),
        dict(label="ESTOQUE TOTAL (VALOR IMOBILIZADO)", formula=f"=SUM({R(EST,'VALOR_ESTOQUE')})", fmt="money", hint="Saldo × custo médio efetivo, consolidado por produto."),
        dict(label="ESTOQUE CRÍTICO / RUPTURA (ITENS)", formula=f'=COUNTIF({R(EST,"STATUS_ESTOQUE")},"Crítico")+COUNTIF({R(EST,"STATUS_ESTOQUE")},"Ruptura")', fmt="int", hint="Itens com saldo ≤ mínimo ou ≤ 0."),
        dict(label="COMPRAS NO PERÍODO", formula=d.sp_sum(R(CMP, "CUSTO_TOTAL"), baseC), fmt="money", hint="Compras Aprovadas/Enviadas/Recebidas no período, com filtros aplicáveis."),
        dict(label="PEDIDOS DE COMPRA PENDENTES", formula=d.sp_count(baseCpend), fmt="int", hint="Compras Solicitadas/Em cotação/Aprovadas/Enviadas no período."),
        dict(label="PRODUTIVIDADE — HORAS APONTADAS", formula=f'=SUMIFS({R(SVC,"QUANTIDADE")},{R(SVC,"TIPO")},"Hora",{R(SVC,"DATA")},">="&{d.f["inicio"]},{R(SVC,"DATA")},"<="&{d.f["fim"]})', fmt="hours", hint="Horas de serviço apontadas no período (SRV_APONTAMENTOS)."),
    ]
    d.add_kpis(kpis)

    # Alertas
    section_bar(d.ws, d.row, 25, "ALERTAS OPERACIONAIS", fill=S.FILL["graphite800"])
    d.row += 1
    hr = d.row
    for h, c1, c2 in (("Alerta", "B", "H"), ("Qtd.", "J", "K"), ("Situação", "L", "M")):
        merge_set(d.ws, f"{c1}{hr}:{c2}{hr}", h, S.HEADER_FONT, S.FILL["graphite800"], S.ALIGNMENTS["header"], S.THIN_HEADER)
    d.ws.row_dimensions[hr].height = 24
    alerts = [
        ("Títulos a receber vencidos", f'=COUNTIF({R("FIN_RECEBER","SITUACAO")},"Vencido")+COUNTIF({R("FIN_RECEBER_AVULSO","SITUACAO")},"Vencido")', "Ver FIN_RECEBER / FIN_RECEBER_AVULSO"),
        ("Títulos a pagar vencidos", f'=COUNTIF({R("FIN_PAGAR","SITUACAO")},"Vencido")+COUNTIF({R("FIN_PAGAR_AVULSO","SITUACAO")},"Vencido")', "Ver FIN_PAGAR / FIN_PAGAR_AVULSO"),
        ("Produtos em estoque crítico ou ruptura", f'=COUNTIF({R(EST,"STATUS_ESTOQUE")},"Crítico")+COUNTIF({R(EST,"STATUS_ESTOQUE")},"Ruptura")', "Ver EST_SALDOS"),
        ("Atividades de CRM atrasadas", f'=COUNTIF({R("CRM_ATIVIDADES","ATRASADA")},"Sim")', "Ver CRM_ATIVIDADES"),
        ("Documentos vencidos", f'=COUNTIF({R("DOC_DOCUMENTOS","SITUACAO_DOC")},"Vencido")', "Ver DOC_DOCUMENTOS"),
        ("Obrigações fiscais atrasadas", f'=COUNTIF({R("FIS_OBRIGACOES","SITUACAO")},"Atrasada")', "Ver FIS_OBRIGACOES"),
    ]
    for i, (label, formula, hint) in enumerate(alerts):
        r = hr + 1 + i
        merge_set(d.ws, f"B{r}:H{r}", label, Font(name=S.FONT_NAME, size=9.5, color=S.INK), S.FILL["chrome"],
                  Alignment(horizontal="left", vertical="center", indent=1), S.THIN_FORMULA)
        merge_set(d.ws, f"J{r}:K{r}", formula, Font(name=S.FONT_NAME, size=10, bold=True, color=S.INK), S.FILL["chrome"],
                  Alignment(horizontal="center", vertical="center"), S.THIN_FORMULA)
        merge_set(d.ws, f"L{r}:N{r}", f'=IF(J{r}>0,"Ação necessária","OK")', Font(name=S.FONT_NAME, size=9, bold=True, color=S.INK), S.FILL["chrome"],
                  Alignment(horizontal="center", vertical="center"), S.THIN_FORMULA)
        merge_set(d.ws, f"P{r}:Y{r}", hint, S.SMALL_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1), S.THIN_FORMULA)
        d.ws.conditional_formatting.add(f"J{r}:K{r}", FormulaRule(formula=[f"$J{r}>0"], fill=PatternFill("solid", fgColor="FBE9E9"), font=Font(color="8A1F1F", bold=True), stopIfTrue=False))
        d.ws.conditional_formatting.add(f"L{r}:N{r}", FormulaRule(formula=[f"$J{r}>0"], fill=PatternFill("solid", fgColor="FBE9E9"), font=Font(color="8A1F1F", bold=True), stopIfTrue=False))
        d.ws.conditional_formatting.add(f"L{r}:N{r}", FormulaRule(formula=[f"$J{r}=0"], fill=PatternFill("solid", fgColor="E7F3EC"), font=Font(color="1F5B3A", bold=True), stopIfTrue=False))
        d.ws.row_dimensions[r].height = 20
    d.row = hr + len(alerts) + 2

    # Série mensal
    y = "YEAR($C$4)"
    M = lambda m: f"DATE({y},{m},1)"
    E = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        rng_date = f"({R(P,'DATA')}>=MAX({M(m)},$C$4))*({R(P,'DATA')}<=MIN({E(m)},$E$4))"
        rng_ap = f"({R(AP,'DATA_EMISSAO')}>=MAX({M(m)},$C$4))*({R(AP,'DATA_EMISSAO')}<=MIN({E(m)},$E$4))"
        rec = d.sp_sum(R(P, "RECEITA_LIQUIDA"), [rng_date, f'({R(P,"FATURADO")}="Sim")'])
        cus = d.sp_sum(R(P, "CUSTO_TOTAL"), [rng_date, f'({R(P,"FATURADO")}="Sim")'])
        des = d.sp_sum(R(AP, "VALOR_ATUAL"), [rng_ap, f'({R(AP,"GRUPO_CATEGORIA")}="Despesa")', f'({R(AP,"SITUACAO")}<>"Cancelado")'])
        rows.append([
            MONTHS[m - 1], rec, cus, des, f"={rec[1:]}-{cus[1:]}-{des[1:]}",
            f'=SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},">="&MAX({M(m)},$C$4),{R("FIN_RECEBIMENTOS","DATA")},"<="&MIN({E(m)},$E$4))+SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&MAX({M(m)},$C$4),{R("FIN_MOV_CAIXA","DATA")},"<="&MIN({E(m)},$E$4),{R("FIN_MOV_CAIXA","EFEITO")},">0")',
            f'=SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},">="&MAX({M(m)},$C$4),{R("FIN_PAGAMENTOS","DATA")},"<="&MIN({E(m)},$E$4))-SUMIFS({R("FIN_MOV_CAIXA","EFEITO")},{R("FIN_MOV_CAIXA","DATA")},">="&MAX({M(m)},$C$4),{R("FIN_MOV_CAIXA","DATA")},"<="&MIN({E(m)},$E$4),{R("FIN_MOV_CAIXA","EFEITO")},"<0")',
        ])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(6)])
    # corrige referências do total após saber o header row
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — ANO DO INÍCIO DO PERÍODO (SÉRIE SEM FILTROS OPCIONAIS)", fill=S.FILL["graphite700"], height=22)
    d.row += 1
    hr = d.table(["Mês", "Receita líquida", "Custos", "Despesas", "Resultado", "Entradas de caixa", "Saídas de caixa"], rows,
                 fmts=["center", "money", "money", "money", "money", "money", "money"], header_height=28, row_height=18)
    # total real
    tr = hr + len(rows)
    for j in range(2, 8):
        L = get_column_letter(j)
        d.ws.cell(tr, j).value = f"=SUM({L}{hr + 1}:{L}{hr + 12})"
    d.row = tr + 2
    # gráficos
    charts = [
        dict(kind="bar", title="Receita, custos, despesas e resultado (R$)", series=[1, 2, 3, 4], anchor="B", y_title="R$"),
        dict(kind="line", title="Entradas x saídas de caixa (R$)", series=[5, 6], anchor="N", color_offset=2, y_title="R$"),
    ]
    anchors = {"B": 2, "N": 14}
    for spec in charts:
        ch = BarChart() if spec["kind"] == "bar" else LineChart()
        if spec["kind"] == "bar":
            ch.type = "col"; ch.grouping = "clustered"
        ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr, max_row=hr + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties()
            if spec["kind"] == "bar":
                s.graphicalProperties.solidFill = color; s.graphicalProperties.line.solidFill = color
            else:
                s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{spec['anchor']}{d.row}")
    d.row += 19
    merge_set(d.ws, f"B{d.row}:Y{d.row}", "Leitura: os cartões respeitam os filtros quando aplicáveis; a série mensal usa o ano do início do período e não aplica filtros opcionais de empresa/filial/centro/responsável/situação. "
              "Valores em aberto e saldo disponível são posição atual, independentes do período.", S.NOTE_FONT, S.FILL["infoLight"],
              Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1))
    d.ws.row_dimensions[d.row].height = 32
    d.finish()


# ===========================================================================
# DASH_FINANCEIRO
# ===========================================================================
def build_financeiro(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_FINANCEIRO", "DASHBOARD FINANCEIRO",
             "Caixa, carteira a receber/pagar, inadimplência, despesas e resultado gerencial. Filtros por período e centro de custo.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("centro", "ID Centro de custo", "text", "text", "")],
             "O filtro de centro de custo aplica-se a despesas avulsas, compras e itens que possuam o campo. Saldos em aberto e saldo disponível são posição atual.")
    R = d.R
    P, AP, E = "VEN_PEDIDOS", "FIN_PAGAR_AVULSO", "EST_SALDOS"
    dt = lambda rng: f'({rng}>={d.f["inicio"]})*({rng}<={d.f["fim"]})'
    receb = d.sp_sum(R("FIN_RECEBIMENTOS", "VALOR"), [dt(R("FIN_RECEBIMENTOS", "DATA"))])
    pag = d.sp_sum(R("FIN_PAGAMENTOS", "VALOR"), [dt(R("FIN_PAGAMENTOS", "DATA"))])
    mov = d.sp_sum(R("FIN_MOV_CAIXA", "EFEITO"), [dt(R("FIN_MOV_CAIXA", "DATA"))])
    desp = d.sp_sum(R(AP, "VALOR_ATUAL"), [dt(R(AP, "DATA_EMISSAO")), f'({R(AP,"GRUPO_CATEGORIA")}="Despesa")', f'({R(AP,"SITUACAO")}<>"Cancelado")'] + d.opt_conds({"centro": R(AP, "ID_CENTRO_CUSTO")}))
    rec_liq = d.sp_sum(R(P, "RECEITA_LIQUIDA"), [dt(R(P, "DATA")), f'({R(P,"FATURADO")}="Sim")'])
    custo = d.sp_sum(R(P, "CUSTO_TOTAL"), [dt(R(P, "DATA")), f'({R(P,"FATURADO")}="Sim")'])
    a_receber = f'SUM({R("FIN_RECEBER","SALDO")})+SUM({R("FIN_RECEBER_AVULSO","SALDO")})'
    vencido_rec = f'SUMIFS({R("FIN_RECEBER","SALDO")},{R("FIN_RECEBER","SITUACAO")},"Vencido")+SUMIFS({R("FIN_RECEBER_AVULSO","SALDO")},{R("FIN_RECEBER_AVULSO","SITUACAO")},"Vencido")'
    venc30_rec = f'SUMIFS({R("FIN_RECEBER","SALDO")},{R("FIN_RECEBER","VENCIMENTO")},">="&DATA_REFERENCIA,{R("FIN_RECEBER","VENCIMENTO")},"<="&(DATA_REFERENCIA+30),{R("FIN_RECEBER","SALDO")},">0")+SUMIFS({R("FIN_RECEBER_AVULSO","SALDO")},{R("FIN_RECEBER_AVULSO","VENCIMENTO")},">="&DATA_REFERENCIA,{R("FIN_RECEBER_AVULSO","VENCIMENTO")},"<="&(DATA_REFERENCIA+30),{R("FIN_RECEBER_AVULSO","SITUACAO")},"<>Cancelado",{R("FIN_RECEBER_AVULSO","SALDO")},">0")'
    venc30_pag = f'SUMIFS({R("FIN_PAGAR","SALDO")},{R("FIN_PAGAR","VENCIMENTO")},">="&DATA_REFERENCIA,{R("FIN_PAGAR","VENCIMENTO")},"<="&(DATA_REFERENCIA+30),{R("FIN_PAGAR","SALDO")},">0")+SUMIFS({R("FIN_PAGAR_AVULSO","SALDO")},{R("FIN_PAGAR_AVULSO","VENCIMENTO")},">="&DATA_REFERENCIA,{R("FIN_PAGAR_AVULSO","VENCIMENTO")},"<="&(DATA_REFERENCIA+30),{R("FIN_PAGAR_AVULSO","SITUACAO")},"<>Cancelado",{R("FIN_PAGAR_AVULSO","SALDO")},">0")'
    kpis = [
        dict(label="RECEBIMENTOS REALIZADOS", formula=f"={receb[1:]}", fmt="money", hint="FIN_RECEBIMENTOS no período."),
        dict(label="PAGAMENTOS REALIZADOS", formula=f"={pag[1:]}", fmt="money", hint="FIN_PAGAMENTOS no período."),
        dict(label="RESULTADO DE CAIXA NO PERÍODO", formula=f"={receb[1:]}+{mov[1:]}-{pag[1:]}", fmt="money", hint="Recebimentos + movimentos de caixa − pagamentos."),
        dict(label="SALDO DISPONÍVEL", formula=f"=SUM({R('FIN_SALDOS_CONTAS','SALDO_CALCULADO')})", fmt="money", hint="Saldo calculado das contas (posição atual)."),
        dict(label="CONTAS A RECEBER EM ABERTO", formula=f"={a_receber}", fmt="money", hint="Saldo em aberto de vendas e títulos avulsos."),
        dict(label="CONTAS A PAGAR EM ABERTO", formula=f"=SUM({R('FIN_PAGAR','SALDO')})+SUM({R('FIN_PAGAR_AVULSO','SALDO')})", fmt="money", hint="Saldo em aberto de compras e títulos avulsos."),
        dict(label="INADIMPLÊNCIA (SALDO VENCIDO)", formula=f"={vencido_rec}", fmt="money", hint="Títulos vencidos com saldo."),
        dict(label="INADIMPLÊNCIA % DA CARTEIRA", formula=f'=IFERROR(({vencido_rec})/({a_receber}),0)', fmt="pct", hint="Saldo vencido ÷ saldo total em aberto a receber."),
        dict(label="A RECEBER VENCENDO EM 30 DIAS", formula=f"={venc30_rec}", fmt="money", hint="Saldo em aberto com vencimento entre a data de referência e +30 dias."),
        dict(label="A PAGAR VENCENDO EM 30 DIAS", formula=f"={venc30_pag}", fmt="money", hint="Saldo em aberto com vencimento entre a data de referência e +30 dias."),
        dict(label="DESPESAS DO PERÍODO (AVULSAS)", formula=f"={desp[1:]}", fmt="money", hint="FIN_PAGAR_AVULSO grupo Despesa; filtro de centro de custo."),
        dict(label="RESULTADO OPERACIONAL GERENCIAL", formula=f"={rec_liq[1:]}-{custo[1:]}-{desp[1:]}", fmt="money", hint="Receita líquida de vendas − custos − despesas avulsas."),
    ]
    d.add_kpis(kpis)
    d.ws.conditional_formatting.add("N15:R15", FormulaRule(formula=["$N$15<0"], fill=PatternFill("solid", fgColor="FBE9E9"), font=Font(color="8A1F1F", bold=True), stopIfTrue=False))
    # série mensal
    y = "YEAR($C$4)"; M = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        rec = f'=SUMIFS({R("FIN_RECEBIMENTOS","VALOR")},{R("FIN_RECEBIMENTOS","DATA")},">="&MAX({M(m)},$C$4),{R("FIN_RECEBIMENTOS","DATA")},"<="&MIN({Eo(m)},$E$4))'
        pagm = f'=SUMIFS({R("FIN_PAGAMENTOS","VALOR")},{R("FIN_PAGAMENTOS","DATA")},">="&MAX({M(m)},$C$4),{R("FIN_PAGAMENTOS","DATA")},"<="&MIN({Eo(m)},$E$4))'
        desp_m = d.sp_sum(R(AP, "VALOR_ATUAL"), [f'({R(AP,"DATA_EMISSAO")}>=MAX({M(m)},$C$4))*({R(AP,"DATA_EMISSAO")}<=MIN({Eo(m)},$E$4))', f'({R(AP,"GRUPO_CATEGORIA")}="Despesa")', f'({R(AP,"SITUACAO")}<>"Cancelado")'])
        rows.append([MONTHS[m - 1], rec, pagm, f"={rec[1:]}-{pagm[1:]}", desp_m])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    d.charts(["Mês", "Recebimentos", "Pagamentos", "Resultado de caixa", "Despesas avulsas"], rows,
             [dict(kind="bar", title="Recebimentos x pagamentos (R$)", series=[1, 2], anchor="B", y_title="R$"),
              dict(kind="line", title="Resultado de caixa x despesas (R$)", series=[3, 4], anchor="N", color_offset=2, y_title="R$")],
             "EVOLUÇÃO MENSAL — ANO DO INÍCIO DO PERÍODO", fmts=["center", "money", "money", "money", "money"])
    # corrige total
    # (o total foi posicionado; substitui placeholders)
    for r in range(1, d.ws.max_row + 1):
        pass
    d.finish()


# ===========================================================================
# DASH_CRM
# ===========================================================================
def build_crm(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_CRM", "DASHBOARD DE CRM",
             "Leads, conversão, pipeline, carteira de clientes, atividades e relacionamento. Filtros por período, responsável e situação do lead.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("resp", "Responsável", "text", "text", ""),
              ("situacao", "Situação do lead", "text", "text", "")],
             "Período aplica-se a leads, atividades e novos clientes. O responsável filtra leads, pipeline, atividades e clientes.")
    R = d.R
    L, CL, AT, PIP = "CRM_LEADS", "CRM_CLIENTES", "CRM_ATIVIDADES", "CRM_PIPELINE"
    dtL = f'({R(L,"DATA_ENTRADA")}>={d.f["inicio"]})*({R(L,"DATA_ENTRADA")}<={d.f["fim"]})'
    baseL = [dtL] + d.opt_conds({"resp": R(L, "RESPONSAVEL"), "situacao": R(L, "SITUACAO")})
    baseLconv = [dtL, f'({R(L,"SITUACAO")}="Convertido")'] + d.opt_conds({"resp": R(L, "RESPONSAVEL")})
    baseLopen = [dtL, f'(({R(L,"SITUACAO")}="Aberto")+({R(L,"SITUACAO")}="Em andamento")+({R(L,"SITUACAO")}="Qualificado")>0)'] + d.opt_conds({"resp": R(L, "RESPONSAVEL")})
    dtAT = f'({R(AT,"DATA")}>={d.f["inicio"]})*({R(AT,"DATA")}<={d.f["fim"]})'
    leads = d.sp_count(baseL)
    convertidos = d.sp_count(baseLconv)
    kpis = [
        dict(label="LEADS NO PERÍODO", formula=leads, fmt="int", hint="Leads com data de entrada no período; filtros de responsável e situação."),
        dict(label="LEADS CONVERTIDOS NO PERÍODO", formula=convertidos, fmt="int", hint="Leads do período com situação Convertido."),
        dict(label="TAXA DE CONVERSÃO DE LEADS", formula=f"=IFERROR({convertidos[1:]}/{leads[1:]},0)", fmt="pct", hint="Convertidos ÷ leads do período."),
        dict(label="VALOR POTENCIAL DO PIPELINE", formula=d.sp_sum(R(L, "VALOR_POTENCIAL"), baseL), fmt="money", hint="Soma do valor potencial dos leads do período."),
        dict(label="VALOR PONDERADO DO PIPELINE", formula=d.sp_sum(R(L, "VALOR_PONDERADO"), baseL), fmt="money", hint="Valor potencial × probabilidade do estágio (CRM_PIPELINE)."),
        dict(label="VALOR PONDERADO EM ABERTO", formula=d.sp_sum(R(L, "VALOR_PONDERADO"), baseLopen), fmt="money", hint="Apenas leads em aberto (Aberto, Em andamento, Qualificado)."),
        dict(label="ATIVIDADES NO PERÍODO", formula=d.sp_count([dtAT] + d.opt_conds({"resp": R(AT, "RESPONSAVEL")})), fmt="int", hint="Atividades com data no período."),
        dict(label="ATIVIDADES ATRASADAS", formula=f'=COUNTIF({R(AT,"ATRASADA")},"Sim")', fmt="int", hint="Atividades com prazo vencido e não concluídas/canceladas."),
        dict(label="CLIENTES ATIVOS", formula=f'=COUNTIF({R(CL,"SITUACAO")},"Ativo")', fmt="int", hint="Carteira atual."),
        dict(label="NOVOS CLIENTES NO PERÍODO", formula=f'=COUNTIFS({R(CL,"DATA_CADASTRO")},">="&{d.f["inicio"]},{R(CL,"DATA_CADASTRO")},"<="&{d.f["fim"]})', fmt="int", hint="Clientes cadastrados no período."),
        dict(label="CLIENTES INATIVOS (>180 DIAS)", formula=f'=COUNTIF({R(CL,"SITUACAO_RELACIONAMENTO")},"Inativo (>180 dias)")', fmt="int", hint="Clientes ativos sem compras há mais de 180 dias."),
        dict(label="TICKET MÉDIO DA CARTEIRA", formula=f'=IFERROR(SUM({R(CL,"TOTAL_COMPRADO")})/SUM({R(CL,"QTD_COMPRAS")}),0)', fmt="money", hint="Total comprado ÷ quantidade de compras de todos os clientes."),
    ]
    d.add_kpis(kpis)
    # funil por estágio (referencia CRM_PIPELINE)
    section_bar(d.ws, d.row, 25, "FUNIL POR ESTÁGIO (CRM_PIPELINE)", fill=S.FILL["graphite700"], height=22); d.row += 1
    hrow = d.row
    for label, c1, c2 in (("Estágio", "B", "F"), ("Leads", "G", "H"), ("Valor potencial (R$)", "I", "L"), ("Valor ponderado (R$)", "M", "P"), ("% do funil", "Q", "R")):
        merge_set(d.ws, f"{c1}{hrow}:{c2}{hrow}", label, S.HEADER_FONT, S.FILL["graphite800"], S.ALIGNMENTS["header"], S.THIN_HEADER)
    d.ws.row_dimensions[hrow].height = 24
    for i in range(8):
        pr = 5 + i
        r = hrow + 1 + i
        merge_set(d.ws, f"B{r}:F{r}", f"={R(PIP,'ESTAGIO') and 'INDEX(' + R(PIP,'ESTAGIO') + ',' + str(i+1) + ')'}", Font(name=S.FONT_NAME, size=9.5, color=S.INK), S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1), S.THIN_FORMULA)
        for (c1, c2, col_key, fmt) in (("G", "H", "QTD_LEADS", "int"), ("I", "L", "VALOR_POTENCIAL", "money"), ("M", "P", "VALOR_PONDERADO", "money"), ("Q", "R", "PERCENTUAL_FUNIL", "pct")):
            top = merge_set(d.ws, f"{c1}{r}:{c2}{r}", f"=IF(INDEX({R(PIP,'ESTAGIO')},{i+1})=\"\",\"\",INDEX({R(PIP,col_key)},{i+1}))", Font(name=S.FONT_NAME, size=9.5, color=S.INK), S.FILL["chrome"], Alignment(horizontal="right", vertical="center", indent=1), S.THIN_FORMULA)
            top.number_format = S.FMT[fmt]
        d.ws.row_dimensions[r].height = 20
    d.row = hrow + 10
    # gráficos: série mensal + pipeline? série mensal e um gráfico de barras do funil
    y = "YEAR($C$4)"; M = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        dl = f'({R(L,"DATA_ENTRADA")}>=MAX({M(m)},$C$4))*({R(L,"DATA_ENTRADA")}<=MIN({Eo(m)},$E$4))'
        da = f'({R(AT,"DATA")}>=MAX({M(m)},$C$4))*({R(AT,"DATA")}<=MIN({Eo(m)},$E$4))'
        dc = f'({R(CL,"DATA_CADASTRO")}>=MAX({M(m)},$C$4))*({R(CL,"DATA_CADASTRO")}<=MIN({Eo(m)},$E$4))'
        rows.append([MONTHS[m - 1],
                     d.sp_count([dl]),
                     d.sp_count([dl, f'({R(L,"SITUACAO")}="Convertido")']),
                     d.sp_count([da]),
                     d.sp_count([dc])])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    # fix total placeholders after writing
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — LEADS, CONVERSÕES, ATIVIDADES E NOVOS CLIENTES", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr = d.table(["Mês", "Leads", "Convertidos", "Atividades", "Novos clientes"], rows, fmts=["center", "int", "int", "int", "int"], header_height=28, row_height=18)
    tr = hr + len(rows)
    for j in range(2, 6):
        Lc = get_column_letter(j)
        d.ws.cell(tr, j).value = f"=SUM({Lc}{hr + 1}:{Lc}{hr + 12})"
    d.row = tr + 2
    for spec, anchor in ((dict(kind="bar", title="Leads x convertidos por mês", series=[1, 2], y_title="Leads"), "B"),
                         (dict(kind="line", title="Atividades x novos clientes por mês", series=[3, 4], color_offset=2, y_title="Qtd."), "N")):
        ch = BarChart() if spec["kind"] == "bar" else LineChart()
        if spec["kind"] == "bar":
            ch.type = "col"; ch.grouping = "clustered"
        ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr, max_row=hr + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties()
            if spec["kind"] == "bar":
                s.graphicalProperties.solidFill = color; s.graphicalProperties.line.solidFill = color
            else:
                s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{anchor}{d.row}")
    d.row += 19
    d.finish()


# ===========================================================================
# DASH_COMERCIAL
# ===========================================================================
def build_comercial(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_COMERCIAL", "DASHBOARD COMERCIAL",
             "Orçamentos, propostas, conversão, valor ponderado e metas comerciais. Filtros por período, vendedor e situação do orçamento.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("resp", "Vendedor", "text", "text", ""),
              ("situacao", "Situação do orçamento", "text", "text", "")],
             "Período aplica-se à data dos orçamentos. Em branco = todos. A meta anual vem de VEN_METAS (ano = CFG_ANO).")
    R = d.R
    O, M = "VEN_ORCAMENTOS", "VEN_METAS"
    dtO = f'({R(O,"DATA")}>={d.f["inicio"]})*({R(O,"DATA")}<={d.f["fim"]})'
    baseO = [dtO] + d.opt_conds({"resp": R(O, "VENDEDOR"), "situacao": R(O, "STATUS")})
    baseAprov = [dtO, f'({R(O,"STATUS")}="Aprovado")'] + d.opt_conds({"resp": R(O, "VENDEDOR")})
    emitidos = d.sp_count(baseO)
    aprovados = d.sp_count(baseAprov)
    valor_prop = d.sp_sum(R(O, "VALOR_PROPOSTO"), baseO)
    valor_aprov = d.sp_sum(R(O, "VALOR_PROPOSTO"), baseAprov)
    meta_ano = f'SUMIFS({R(M,"META_FATURAMENTO")},{R(M,"ANO")},CFG_ANO)'
    realizado_ano = f'SUMIFS({R("VEN_PEDIDOS","RECEITA_LIQUIDA")},{R("VEN_PEDIDOS","ANO")},CFG_ANO,{R("VEN_PEDIDOS","FATURADO")},"Sim")'
    kpis = [
        dict(label="ORÇAMENTOS EMITIDOS NO PERÍODO", formula=emitidos, fmt="int", hint="VEN_ORCAMENTOS com data no período; filtros de vendedor e situação."),
        dict(label="VALOR PROPOSTO TOTAL", formula=valor_prop, fmt="money", hint="Soma do valor proposto dos orçamentos filtrados."),
        dict(label="ORÇAMENTOS APROVADOS", formula=aprovados, fmt="int", hint="Orçamentos com situação Aprovado no período."),
        dict(label="TAXA DE CONVERSÃO DE ORÇAMENTOS", formula=f"=IFERROR({aprovados[1:]}/{emitidos[1:]},0)", fmt="pct", hint="Aprovados ÷ emitidos no período (sem filtro de situação)."),
        dict(label="TICKET MÉDIO APROVADO", formula=f'=IFERROR({valor_aprov[1:]}/{aprovados[1:]},0)', fmt="money", hint="Valor proposto aprovado ÷ quantidade de aprovados."),
        dict(label="VALOR PONDERADO DO PIPELINE", formula=d.sp_sum(R(O, "VALOR_PONDERADO"), baseO), fmt="money", hint="Valor proposto × probabilidade por situação (100% aprovado; 50% enviado; 10% rascunho)."),
        dict(label="MARGEM ESTIMADA MÉDIA (APROVADOS)", formula=f'=IFERROR(({valor_aprov[1:]}-{d.sp_sum(R(O,"CUSTO_ESTIMADO"), baseAprov)[1:]})/{valor_aprov[1:]},0)', fmt="pct", hint="(Valor aprovado − custo estimado) ÷ valor aprovado."),
        dict(label="ORÇAMENTOS VENCIDOS (SITUAÇÃO)", formula=d.sp_count([dtO, f'({R(O,"SITUACAO_VALIDADE")}="Expirado")'] + d.opt_conds({"resp": R(O, "VENDEDOR")})), fmt="int", hint="Orçamentos não aprovados/cancelados com validade vencida."),
        dict(label="ORÇAMENTOS COM PEDIDO GERADO", formula=d.sp_count([dtO, f'({R(O,"ID_PEDIDO_GERADO")}<>"")'] + d.opt_conds({"resp": R(O, "VENDEDOR")})), fmt="int", hint="Orçamentos que já possuem ID_PEDIDO_GERADO preenchido."),
        dict(label="META ANUAL DE FATURAMENTO", formula=f"={meta_ano}", fmt="money", hint="Soma das metas de VEN_METAS para o ano CFG_ANO."),
        dict(label="REALIZADO ANUAL (PEDIDOS FATURADOS)", formula=f"={realizado_ano}", fmt="money", hint="Receita líquida dos pedidos faturados/entregues no ano CFG_ANO."),
        dict(label="ATINGIMENTO DA META ANUAL", formula=f'=IFERROR({realizado_ano}/{meta_ano},0)', fmt="pct", hint="Realizado anual ÷ meta anual (0 se não houver meta)."),
    ]
    d.add_kpis(kpis)
    y = "YEAR($C$4)"; Mth = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        dm = f'({R(O,"DATA")}>=MAX({Mth(m)},$C$4))*({R(O,"DATA")}<=MIN({Eo(m)},$E$4))'
        rows.append([MONTHS[m - 1], d.sp_count([dm]), d.sp_count([dm, f'({R(O,"STATUS")}="Aprovado")']),
                     d.sp_sum(R(O, "VALOR_PROPOSTO"), [dm]), d.sp_sum(R(O, "VALOR_PROPOSTO"), [dm, f'({R(O,"STATUS")}="Aprovado")'])])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — ORÇAMENTOS E VALORES", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr = d.table(["Mês", "Orçamentos emitidos", "Aprovados", "Valor proposto (R$)", "Valor aprovado (R$)"], rows,
                 fmts=["center", "int", "int", "money", "money"], header_height=28, row_height=18)
    tr = hr + len(rows)
    for j in range(2, 6):
        Lc = get_column_letter(j); d.ws.cell(tr, j).value = f"=SUM({Lc}{hr + 1}:{Lc}{hr + 12})"
    d.row = tr + 2
    for spec, anchor in ((dict(kind="bar", title="Orçamentos emitidos x aprovados", series=[1, 2], y_title="Qtd."), "B"),
                         (dict(kind="bar", title="Valor proposto x aprovado (R$)", series=[3, 4], color_offset=2, y_title="R$"), "N")):
        ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr, max_row=hr + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties(solidFill=color); s.graphicalProperties.line.solidFill = color
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{anchor}{d.row}")
    d.row += 19
    d.finish()


# ===========================================================================
# DASH_VENDAS
# ===========================================================================
def build_vendas(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_VENDAS", "DASHBOARD DE VENDAS",
             "Pedidos, receita, custos, lucro, margem, comissões, metas e ranking de produtos/serviços. Filtros por período, vendedor e situação do pedido.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("resp", "Vendedor", "text", "text", ""),
              ("situacao", "Situação do pedido", "text", "text", "")],
             "Itens vendidos e receita de serviços consideram o período e pedidos faturados. Rankings detalhados ficam em REL_VENDAS (período próprio daquele relatório).")
    R = d.R
    P, IT, M = "VEN_PEDIDOS", "VEN_ITENS", "VEN_METAS"
    dtP = f'({R(P,"DATA")}>={d.f["inicio"]})*({R(P,"DATA")}<={d.f["fim"]})'
    baseP = [dtP, f'({R(P,"FATURADO")}="Sim")'] + d.opt_conds({"resp": R(P, "VENDEDOR"), "situacao": R(P, "STATUS")})
    rec = d.sp_sum(R(P, "RECEITA_LIQUIDA"), baseP); cus = d.sp_sum(R(P, "CUSTO_TOTAL"), baseP)
    qtd = d.sp_count(baseP)
    baseIt = [f'({R(IT,"DATA_PEDIDO")}>={d.f["inicio"]})*({R(IT,"DATA_PEDIDO")}<={d.f["fim"]})', f'({R(IT,"FATURADO")}="Sim")']
    meta_ano = f'SUMIFS({R(M,"META_FATURAMENTO")},{R(M,"ANO")},CFG_ANO)'
    real_ano = f'SUMIFS({R(P,"RECEITA_LIQUIDA")},{R(P,"ANO")},CFG_ANO,{R(P,"FATURADO")},"Sim")'
    kpis = [
        dict(label="PEDIDOS FATURADOS", formula=qtd, fmt="int", hint="Pedidos Faturados/Entregues no período e filtros."),
        dict(label="RECEITA LÍQUIDA", formula=rec, fmt="money", hint="Receita líquida dos pedidos filtrados."),
        dict(label="FATURAMENTO BRUTO", formula=d.sp_sum(R(P, "VALOR_BRUTO"), baseP), fmt="money", hint="Valor bruto dos itens antes de descontos."),
        dict(label="CUSTOS (CMV/CSV)", formula=cus, fmt="money", hint="Custo dos itens vendidos."),
        dict(label="LUCRO BRUTO", formula=d.sp_sum(R(P, "LUCRO_BRUTO"), baseP), fmt="money", hint="Receita líquida − custos."),
        dict(label="MARGEM BRUTA", formula=f"=IFERROR({d.sp_sum(R(P,'LUCRO_BRUTO'), baseP)[1:]}/{rec[1:]},0)", fmt="pct", hint="Lucro bruto ÷ receita líquida."),
        dict(label="TICKET MÉDIO DE VENDAS", formula=f"=IFERROR({rec[1:]}/{qtd[1:]},0)", fmt="money", hint="Receita líquida ÷ pedidos faturados."),
        dict(label="COMISSÕES ESTIMADAS", formula=d.sp_sum(R(P, "COMISSAO_VALOR"), baseP), fmt="money", hint="Comissão dos pedidos filtrados (percentual do pedido ou CFG_COMISSAO)."),
        dict(label="UNIDADES VENDIDAS (ITENS)", formula=f'=SUMIFS({R(IT,"QUANTIDADE")},{R(IT,"DATA_PEDIDO")},">="&{d.f["inicio"]},{R(IT,"DATA_PEDIDO")},"<="&{d.f["fim"]},{R(IT,"FATURADO")},"Sim")', fmt="qty", hint="Soma das quantidades de itens (produtos e serviços) dos pedidos faturados no período."),
        dict(label="RECEITA DE SERVIÇOS (ITENS)", formula=f'=SUMIFS({R(IT,"SUBTOTAL")},{R(IT,"DATA_PEDIDO")},">="&{d.f["inicio"]},{R(IT,"DATA_PEDIDO")},"<="&{d.f["fim"]},{R(IT,"FATURADO")},"Sim",{R(IT,"TIPO_ITEM")},"Serviço")', fmt="money", hint="Subtotal dos itens do tipo Serviço no período."),
        dict(label="META ANUAL DE FATURAMENTO", formula=f"={meta_ano}", fmt="money", hint="Soma das metas de VEN_METAS no ano CFG_ANO."),
        dict(label="ATINGIMENTO DA META ANUAL", formula=f'=IFERROR({real_ano}/{meta_ano},0)', fmt="pct", hint="Receita líquida faturada no ano ÷ meta anual."),
    ]
    d.add_kpis(kpis)
    # rankings (referência a REL_VENDAS)
    section_bar(d.ws, d.row, 25, "TOP 5 PRODUTOS E TOP 5 SERVIÇOS (CONFORME REL_VENDAS — PERÍODO PRÓPRIO)", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr = d.row
    for label, c1, c2 in (("Ranking", "B", "C"), ("Código", "D", "E"), ("Descrição", "F", "L"), ("Qtd", "M", "N"), ("Receita (R$)", "O", "Q"), ("Margem", "R", "S")):
        merge_set(d.ws, f"{c1}{hr}:{c2}{hr}", label, S.HEADER_FONT, S.FILL["graphite800"], S.ALIGNMENTS["header"], S.THIN_HEADER)
    d.ws.row_dimensions[hr].height = 24
    for i in range(5):
        r = hr + 1 + i
        src_p = 8 + i
        merge_set(d.ws, f"B{r}:C{r}", f"=IF('REL_VENDAS'!$B${src_p}=\"\",\"\",{i+1})", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="center", vertical="center"), S.THIN_FORMULA)
        merge_set(d.ws, f"D{r}:E{r}", f"='REL_VENDAS'!$B${src_p}", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1), S.THIN_FORMULA)
        merge_set(d.ws, f"F{r}:L{r}", f"='REL_VENDAS'!$C${src_p}", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1), S.THIN_FORMULA)
        for (c1, c2, src_col, fmt) in (("M", "N", "D", "qty"), ("O", "Q", "E", "money"), ("R", "S", "H", "pct")):
            top = merge_set(d.ws, f"{c1}{r}:{c2}{r}", f"='REL_VENDAS'!${src_col}${src_p}", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="right", vertical="center", indent=1), S.THIN_FORMULA)
            top.number_format = S.FMT[fmt]
        d.ws.row_dimensions[r].height = 19
    for i in range(5):
        r = hr + 6 + i
        src_s = 21 + i
        merge_set(d.ws, f"B{r}:C{r}", f"=IF('REL_VENDAS'!$B${src_s}=\"\",\"\",{i+1})", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="center", vertical="center"), S.THIN_FORMULA)
        merge_set(d.ws, f"D{r}:E{r}", f"='REL_VENDAS'!$B${src_s}", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1), S.THIN_FORMULA)
        merge_set(d.ws, f"F{r}:L{r}", f"='REL_VENDAS'!$C${src_s}", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="left", vertical="center", indent=1), S.THIN_FORMULA)
        for (c1, c2, src_col, fmt) in (("M", "N", "D", "qty"), ("O", "Q", "E", "money"), ("R", "S", "H", "pct")):
            top = merge_set(d.ws, f"{c1}{r}:{c2}{r}", f"='REL_VENDAS'!${src_col}${src_s}", S.BASE_FONT, S.FILL["chrome"], Alignment(horizontal="right", vertical="center", indent=1), S.THIN_FORMULA)
            top.number_format = S.FMT[fmt]
        d.ws.row_dimensions[r].height = 19
    d.row = hr + 13
    # série mensal
    y = "YEAR($C$4)"; Mth = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        dm = f'({R(P,"DATA")}>=MAX({Mth(m)},$C$4))*({R(P,"DATA")}<=MIN({Eo(m)},$E$4))*({R(P,"FATURADO")}="Sim")'
        rows.append([MONTHS[m - 1], d.sp_count([dm]), d.sp_sum(R(P, "RECEITA_LIQUIDA"), [dm]),
                     d.sp_sum(R(P, "CUSTO_TOTAL"), [dm]), d.sp_sum(R(P, "LUCRO_BRUTO"), [dm])])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — PEDIDOS, RECEITA, CUSTO E LUCRO", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr2 = d.table(["Mês", "Pedidos faturados", "Receita líquida", "Custo total", "Lucro bruto"], rows,
                  fmts=["center", "int", "money", "money", "money"], header_height=28, row_height=18)
    tr = hr2 + len(rows)
    for j in range(2, 6):
        Lc = get_column_letter(j); d.ws.cell(tr, j).value = f"=SUM({Lc}{hr2 + 1}:{Lc}{hr2 + 12})"
    d.row = tr + 2
    for spec, anchor in ((dict(kind="bar", title="Receita, custo e lucro bruto por mês (R$)", series=[2, 3, 4], y_title="R$"), "B"),
                         (dict(kind="line", title="Pedidos faturados por mês", series=[1], color_offset=1, y_title="Pedidos"), "N")):
        ch = BarChart() if spec["kind"] == "bar" else LineChart()
        if spec["kind"] == "bar":
            ch.type = "col"; ch.grouping = "clustered"
        ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr2, max_row=hr2 + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr2 + 1, max_row=hr2 + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties()
            if spec["kind"] == "bar":
                s.graphicalProperties.solidFill = color; s.graphicalProperties.line.solidFill = color
            else:
                s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{anchor}{d.row}")
    d.row += 19
    d.finish()


# ===========================================================================
# DASH_COMPRAS
# ===========================================================================
def build_compras(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_COMPRAS", "DASHBOARD DE COMPRAS",
             "Compras, recebimentos, contas a pagar, prazos de entrega, atrasos e cotações. Filtros por período, fornecedor e situação da compra.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("resp", "ID Fornecedor", "text", "text", ""),
              ("situacao", "Situação da compra", "text", "text", "")],
             "O campo 'ID Fornecedor' filtra fornecedor (use o ID, ex.: FOR-001). Em branco = todos.")
    R = d.R
    C, F, Q = "COM_COMPRAS", "COM_FORNECEDORES", "COM_COTACOES"
    dtC = f'({R(C,"DATA_PEDIDO")}>={d.f["inicio"]})*({R(C,"DATA_PEDIDO")}<={d.f["fim"]})'
    baseOk = [dtC, f'(({R(C,"STATUS")}="Aprovada")+({R(C,"STATUS")}="Enviada")+({R(C,"STATUS")}="Recebida")>0)'] + d.opt_conds({"resp": R(C, "ID_FORNECEDOR"), "situacao": R(C, "STATUS")})
    baseRec = [dtC, f'({R(C,"STATUS")}="Recebida")'] + d.opt_conds({"resp": R(C, "ID_FORNECEDOR")})
    basePend = [dtC, f'(({R(C,"STATUS")}="Solicitada")+({R(C,"STATUS")}="Em cotação")+({R(C,"STATUS")}="Aprovada")+({R(C,"STATUS")}="Enviada")>0)'] + d.opt_conds({"resp": R(C, "ID_FORNECEDOR"), "situacao": R(C, "STATUS")})
    compras_qtd = d.sp_count(baseOk)
    compras_val = d.sp_sum(R(C, "CUSTO_TOTAL"), baseOk)
    atraso_conds = [dtC, f'({R(C,"ENTREGA_ATRASADA")}="Sim")'] + d.opt_conds({"resp": R(C, "ID_FORNECEDOR")})
    def _avg_prazo(com_filtro):
        f = (f'AVERAGEIFS({R(C,"DIAS_ENTREGA")},{R(C,"STATUS")},"Recebida",'
             f'{R(C,"DATA_PEDIDO")},">="&{d.f["inicio"]},{R(C,"DATA_PEDIDO")},"<="&{d.f["fim"]}')
        if com_filtro:
            f += f',{R(C,"ID_FORNECEDOR")},{d.f["resp"]}'
        return f + ")"
    prazo = f'=IFERROR(IF({d.f["resp"]}="",{_avg_prazo(False)},{_avg_prazo(True)}),"")'
    kpis = [
        dict(label="COMPRAS REALIZADAS (QTD)", formula=compras_qtd, fmt="int", hint="Compras Aprovadas/Enviadas/Recebidas no período; filtros de fornecedor e situação."),
        dict(label="VALOR TOTAL DAS COMPRAS", formula=compras_val, fmt="money", hint="Custo total (produtos + frete + outras despesas) das compras realizadas."),
        dict(label="COMPRAS RECEBIDAS (QTD)", formula=d.sp_count(baseRec), fmt="int", hint="Compras com situação Recebida no período (filtro de fornecedor)."),
        dict(label="VALOR RECEBIDO NO PERÍODO", formula=d.sp_sum(R(C, "CUSTO_TOTAL"), baseRec), fmt="money", hint="Custo total das compras recebidas."),
        dict(label="COMPRAS EM ANDAMENTO", formula=d.sp_count(basePend), fmt="int", hint="Solicitadas, Em cotação, Aprovadas ou Enviadas no período."),
        dict(label="CONTAS A PAGAR EM ABERTO", formula=f"=SUM({R('FIN_PAGAR','SALDO')})+SUM({R('FIN_PAGAR_AVULSO','SALDO')})", fmt="money", hint="Saldo em aberto de compras e títulos avulsos."),
        dict(label="CONTAS A PAGAR VENCIDAS", formula=f'=SUMIFS({R("FIN_PAGAR","SALDO")},{R("FIN_PAGAR","SITUACAO")},"Vencido")+SUMIFS({R("FIN_PAGAR_AVULSO","SALDO")},{R("FIN_PAGAR_AVULSO","SITUACAO")},"Vencido")', fmt="money", hint="Saldo vencido de contas a pagar."),
        dict(label="PRAZO MÉDIO DE ENTREGA (DIAS)", formula=prazo, fmt="qty", hint="Média de dias entre pedido e recebimento das compras recebidas no período."),
        dict(label="ENTREGAS ATRASADAS", formula=d.sp_count(atraso_conds), fmt="int", hint="Compras com previsão vencida e ainda não recebidas/canceladas, no período do pedido."),
        dict(label="FORNECEDORES ATIVOS", formula=f'=COUNTIF({R(F,"SITUACAO")},"Ativo")', fmt="int", hint="Cadastro de fornecedores com situação Ativo."),
        dict(label="COTAÇÕES EM ANÁLISE", formula=f'=COUNTIF({R(Q,"STATUS")},"Em análise")', fmt="int", hint="Cotações aguardando decisão."),
        dict(label="TICKET MÉDIO DE COMPRA", formula=f"=IFERROR({compras_val[1:]}/{compras_qtd[1:]},0)", fmt="money", hint="Valor total das compras ÷ quantidade de compras realizadas."),
    ]
    d.add_kpis(kpis)
    y = "YEAR($C$4)"; Mth = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        dm = f'({R(C,"DATA_PEDIDO")}>=MAX({Mth(m)},$C$4))*({R(C,"DATA_PEDIDO")}<=MIN({Eo(m)},$E$4))'
        ok = [dm, f'(({R(C,"STATUS")}="Aprovada")+({R(C,"STATUS")}="Enviada")+({R(C,"STATUS")}="Recebida")>0)']
        rec = [dm, f'({R(C,"STATUS")}="Recebida")']
        rows.append([MONTHS[m - 1], d.sp_count(ok), d.sp_sum(R(C, "CUSTO_TOTAL"), ok), d.sp_sum(R(C, "CUSTO_TOTAL"), rec), d.sp_count(rec)])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — COMPRAS E RECEBIMENTOS", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr = d.table(["Mês", "Compras realizadas (qtd)", "Valor comprado (R$)", "Valor recebido (R$)", "Compras recebidas (qtd)"], rows,
                 fmts=["center", "int", "money", "money", "int"], header_height=28, row_height=18)
    tr = hr + len(rows)
    for j in range(2, 6):
        Lc = get_column_letter(j); d.ws.cell(tr, j).value = f"=SUM({Lc}{hr + 1}:{Lc}{hr + 12})"
    d.row = tr + 2
    for spec, anchor in ((dict(kind="bar", title="Valor comprado x recebido (R$)", series=[2, 3], y_title="R$"), "B"),
                         (dict(kind="line", title="Compras realizadas x recebidas (qtd)", series=[1, 4], color_offset=1, y_title="Qtd."), "N")):
        ch = BarChart() if spec["kind"] == "bar" else LineChart()
        if spec["kind"] == "bar":
            ch.type = "col"; ch.grouping = "clustered"
        ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr, max_row=hr + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties()
            if spec["kind"] == "bar":
                s.graphicalProperties.solidFill = color; s.graphicalProperties.line.solidFill = color
            else:
                s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{anchor}{d.row}")
    d.row += 19
    d.finish()


# ===========================================================================
# DASH_ESTOQUE
# ===========================================================================
def build_estoque(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_ESTOQUE", "DASHBOARD DE ESTOQUE",
             "Valor imobilizado, itens críticos, alertas de reposição, giro, cobertura e classificação ABC. Filtros por categoria e status do estoque.",
             [("categoria", "Categoria do produto", "text", "text", ""),
              ("situacao", "Status do estoque", "text", "text", "")],
             "Filtros opcionais aplicam-se aos cartões quando o campo existe em EST_SALDOS. Tabelas e gráficos de resumo ABC/status usam todos os produtos.")
    R = d.R; E = "EST_SALDOS"
    cat = d.opt("categoria", R(E, "CATEGORIA")); sit = d.opt("situacao", R(E, "STATUS_ESTOQUE"))
    def val(extra=None):
        conds = [cat, sit] + ([extra] if extra else [])
        return d.sp_sum(R(E, "VALOR_ESTOQUE"), conds)
    def cnt(extra=None):
        conds = [cat, sit, f'({R(E,"CODIGO")}<>"")'] + ([extra] if extra else [])
        return d.sp_count(conds)
    total_val = val()
    kpis = [
        dict(label="VALOR TOTAL DO ESTOQUE", formula=total_val, fmt="money", hint="Saldo atual × custo médio efetivo (EST_SALDOS)."),
        dict(label="ITENS CADASTRADOS", formula=cnt(), fmt="int", hint="Produtos com código preenchido."),
        dict(label="ITENS EM ESTOQUE CRÍTICO / RUPTURA", formula=cnt(f'(({R(E,"STATUS_ESTOQUE")}="Crítico")+({R(E,"STATUS_ESTOQUE")}="Ruptura")>0)'), fmt="int", hint="Saldo ≤ mínimo ou ≤ 0."),
        dict(label="ITENS EM ATENÇÃO", formula=cnt(f'({R(E,"STATUS_ESTOQUE")}="Atenção")'), fmt="int", hint="Saldo ≤ estoque de segurança."),
        dict(label="ITENS COM ALERTA DE REPOSIÇÃO", formula=cnt(f'({R(E,"ALERTA_REPOSICAO")}="Repor")'), fmt="int", hint="Saldo ≤ ponto de reposição."),
        dict(label="VALOR IMOBILIZADO — CLASSE A", formula=val(f'({R(E,"CLASSE_ABC")}="A")'), fmt="money", hint="Valor dos itens classificados como A."),
        dict(label="VALOR IMOBILIZADO — CLASSE B", formula=val(f'({R(E,"CLASSE_ABC")}="B")'), fmt="money", hint="Valor dos itens classificados como B."),
        dict(label="VALOR IMOBILIZADO — CLASSE C", formula=val(f'({R(E,"CLASSE_ABC")}="C")'), fmt="money", hint="Valor dos itens classificados como C."),
        dict(label="COBERTURA MÉDIA (DIAS)", formula=f'=IFERROR(AVERAGEIFS({R(E,"DIAS_COBERTURA")},{R(E,"DIAS_COBERTURA")},">0"),"")', fmt="qty", hint="Média de dias de cobertura (itens com cobertura calculada)."),
        dict(label="GIRO MÉDIO (90 DIAS)", formula=f'=IFERROR(AVERAGEIFS({R(E,"GIRO_90D")},{R(E,"GIRO_90D")},">0"),"")', fmt="qty", hint="Média do giro dos itens com giro calculado."),
        dict(label="MAIOR VALOR IMOBILIZADO (ITEM)", formula=f'=MAX({R(E,"VALOR_ESTOQUE")})', fmt="money", hint="Maior valor de estoque entre os produtos."),
        dict(label="TOTAL DE UNIDADES EM ESTOQUE", formula=f'=SUM({R(E,"SALDO_ATUAL")})', fmt="qty", hint="Soma dos saldos atuais (pode incluir saldos negativos por inconsistência de lançamentos)."),
    ]
    d.add_kpis(kpis)
    # Resumo ABC
    section_bar(d.ws, d.row, 25, "CLASSIFICAÇÃO ABC — RESUMO", fill=S.FILL["graphite700"], height=22); d.row += 1
    abc_rows = []
    for cl in ("A", "B", "C"):
        abc_rows.append([f"Classe {cl}", f'=COUNTIF({R(E,"CLASSE_ABC")},"{cl}")', f'=SUMIFS({R(E,"VALOR_ESTOQUE")},{R(E,"CLASSE_ABC")},"{cl}")', f'=IFERROR(SUMIFS({R(E,"VALOR_ESTOQUE")},{R(E,"CLASSE_ABC")},"{cl}")/SUM({R(E,"VALOR_ESTOQUE")}),0)'])
    abc_rows.append(["TOTAL", "=SUM(C__HR__:C__END__)", "=SUM(D__HR__:D__END__)", "=SUM(E__HR__:E__END__)"])
    hr_abc = d.table(["Classe", "Itens", "Valor imobilizado (R$)", "% do valor"], abc_rows, fmts=["text", "int", "money", "pct"], header_height=26, row_height=20)
    tr_abc = hr_abc + len(abc_rows)
    end_abc = tr_abc - 1
    # corrige total e referências
    d.ws.cell(tr_abc, 2).value = "TOTAL"
    d.ws.cell(tr_abc, 3).value = f"=SUM(C{hr_abc + 1}:C{end_abc})"
    d.ws.cell(tr_abc, 4).value = f"=SUM(D{hr_abc + 1}:D{end_abc})"
    d.ws.cell(tr_abc, 5).value = f"=SUM(E{hr_abc + 1}:E{end_abc})"
    # Resumo status (lado a lado? tabela abaixo)
    section_bar(d.ws, d.row, 25, "STATUS DO ESTOQUE — RESUMO", fill=S.FILL["graphite700"], height=22); d.row += 1
    st_rows = []
    for st in ("Ruptura", "Crítico", "Atenção", "Normal"):
        st_rows.append([st, f'=COUNTIF({R(E,"STATUS_ESTOQUE")},"{st}")', f'=SUMIFS({R(E,"VALOR_ESTOQUE")},{R(E,"STATUS_ESTOQUE")},"{st}")', f'=IFERROR(SUMIFS({R(E,"VALOR_ESTOQUE")},{R(E,"STATUS_ESTOQUE")},"{st}")/SUM({R(E,"VALOR_ESTOQUE")}),0)'])
    hr_st = d.table(["Status", "Itens", "Valor imobilizado (R$)", "% do valor"], st_rows, fmts=["text", "int", "money", "pct"], header_height=26, row_height=20)
    # Gráficos ABC e status a partir das tabelas
    ch1 = PieChart(); ch1.title = "Valor do estoque por classe ABC"; ch1.style = 2; ch1.height = 7.6; ch1.width = 11.5
    ch1.add_data(Reference(d.ws, min_col=4, min_row=hr_abc, max_row=hr_abc + 3), titles_from_data=True)
    ch1.set_categories(Reference(d.ws, min_col=2, min_row=hr_abc + 1, max_row=hr_abc + 3))
    ch1.legend.position = "b"
    d.ws.add_chart(ch1, f"B{d.row}")
    ch2 = BarChart(); ch2.type = "col"; ch2.grouping = "clustered"; ch2.title = "Valor por status do estoque (R$)"; ch2.style = 2; ch2.height = 7.6; ch2.width = 13.0
    ch2.add_data(Reference(d.ws, min_col=4, min_row=hr_st, max_row=hr_st + 4), titles_from_data=True)
    ch2.set_categories(Reference(d.ws, min_col=2, min_row=hr_st + 1, max_row=hr_st + 4))
    ch2.y_axis.numFmt = "#,##0"; ch2.legend.position = "b"
    ch2.series[0].graphicalProperties = GraphicalProperties(solidFill="2A2F39")
    d.ws.add_chart(ch2, f"N{d.row}")
    d.row += 17
    d.finish()


# ===========================================================================
# DASH_OPERACOES
# ===========================================================================
def build_operacoes(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_OPERACOES", "DASHBOARD DE OPERAÇÕES E SERVIÇOS",
             "Ordens de serviço, horas, custos, resultado, projetos e tarefas. Filtros por período, responsável e situação da OS.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("resp", "Responsável", "text", "text", ""),
              ("situacao", "Situação da OS", "text", "text", "")],
             "Período aplica-se à data de abertura das OS e à data dos apontamentos. Projetos e tarefas refletem a posição atual.")
    R = d.R
    OS, AP, PRJ, TAR = "SRV_ORDENS", "SRV_APONTAMENTOS", "PRJ_PROJETOS", "PRJ_TAREFAS"
    dtOS = f'({R(OS,"DATA_ABERTURA")}>={d.f["inicio"]})*({R(OS,"DATA_ABERTURA")}<={d.f["fim"]})'
    baseOS = [dtOS] + d.opt_conds({"resp": R(OS, "RESPONSAVEL"), "situacao": R(OS, "STATUS")})
    baseConc = [dtOS, f'({R(OS,"STATUS")}="Concluída")'] + d.opt_conds({"resp": R(OS, "RESPONSAVEL")})
    val = d.sp_sum(R(OS, "VALOR_COBRADO"), baseOS); cus = d.sp_sum(R(OS, "CUSTO_TOTAL"), baseOS)
    dtAP = f'({R(AP,"DATA")}>={d.f["inicio"]})*({R(AP,"DATA")}<={d.f["fim"]})'
    baseAPh = [dtAP, f'({R(AP,"TIPO")}="Hora")'] + d.opt_conds({"resp": R(AP, "RESPONSAVEL")})
    kpis = [
        dict(label="ORDENS DE SERVIÇO ABERTAS", formula=d.sp_count(baseOS), fmt="int", hint="OS com data de abertura no período; filtros de responsável e situação."),
        dict(label="OS CONCLUÍDAS", formula=d.sp_count(baseConc), fmt="int", hint="OS concluídas abertas no período."),
        dict(label="RECEITA COBRADA EM OS", formula=val, fmt="money", hint="Soma do valor cobrado das OS filtradas."),
        dict(label="CUSTO DAS OS", formula=cus, fmt="money", hint="Custo de horas e materiais apontados nas OS filtradas."),
        dict(label="RESULTADO DAS OS", formula=f"={val[1:]}-{cus[1:]}", fmt="money", hint="Valor cobrado − custo."),
        dict(label="MARGEM MÉDIA DAS OS", formula=f'=IFERROR(({val[1:]}-{cus[1:]})/{val[1:]},0)', fmt="pct", hint="Resultado ÷ valor cobrado."),
        dict(label="HORAS APONTADAS NO PERÍODO", formula=d.sp_sum(R(AP, "QUANTIDADE"), baseAPh), fmt="hours", hint="Apontamentos do tipo Hora no período."),
        dict(label="OS ATRASADAS / COM ATRASO", formula=d.sp_count([dtOS] + d.opt_conds({"resp": R(OS, "RESPONSAVEL")}) + [f'(({R(OS,"SITUACAO_PRAZO")}="Atrasada")+({R(OS,"SITUACAO_PRAZO")}="Concluída com atraso")>0)']), fmt="int", hint="OS com prazo vencido ou concluídas após a previsão."),
        dict(label="PROJETOS EM ANDAMENTO", formula=f'=COUNTIF({R(PRJ,"STATUS")},"Em andamento")', fmt="int", hint="Projetos com situação Em andamento."),
        dict(label="TAREFAS ATRASADAS", formula=f'=COUNTIF({R(TAR,"ATRASADA")},"Sim")', fmt="int", hint="Tarefas com prazo vencido e não concluídas/canceladas."),
        dict(label="TAREFAS CONCLUÍDAS NO PERÍODO", formula=f'=COUNTIFS({R(TAR,"DATA_CONCLUSAO")},">="&{d.f["inicio"]},{R(TAR,"DATA_CONCLUSAO")},"<="&{d.f["fim"]})', fmt="int", hint="Tarefas com data de conclusão no período."),
        dict(label="CUSTO DAS TAREFAS (CARTEIRA)", formula=f'=SUM({R(TAR,"CUSTO_REALIZADO")})', fmt="money", hint="Soma do custo realizado de todas as tarefas cadastradas."),
    ]
    d.add_kpis(kpis)
    y = "YEAR($C$4)"; Mth = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        dm = f'({R(OS,"DATA_ABERTURA")}>=MAX({Mth(m)},$C$4))*({R(OS,"DATA_ABERTURA")}<=MIN({Eo(m)},$E$4))'
        dap = f'({R(AP,"DATA")}>=MAX({Mth(m)},$C$4))*({R(AP,"DATA")}<=MIN({Eo(m)},$E$4))*({R(AP,"TIPO")}="Hora")'
        rows.append([MONTHS[m - 1], d.sp_count([dm]), d.sp_count([dm, f'({R(OS,"STATUS")}="Concluída")']),
                     d.sp_sum(R(AP, "QUANTIDADE"), [dap]), d.sp_sum(R(OS, "VALOR_COBRADO"), [dm])])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — OS, HORAS E RECEITA", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr = d.table(["Mês", "OS abertas", "OS concluídas", "Horas apontadas", "Receita de OS (R$)"], rows,
                 fmts=["center", "int", "int", "hours", "money"], header_height=28, row_height=18)
    tr = hr + len(rows)
    for j in range(2, 6):
        Lc = get_column_letter(j); d.ws.cell(tr, j).value = f"=SUM({Lc}{hr + 1}:{Lc}{hr + 12})"
    d.row = tr + 2
    for spec, anchor in ((dict(kind="bar", title="OS abertas x concluídas", series=[1, 2], y_title="OS"), "B"),
                         (dict(kind="line", title="Horas apontadas por mês", series=[3], color_offset=2, y_title="Horas"), "N")):
        ch = BarChart() if spec["kind"] == "bar" else LineChart()
        if spec["kind"] == "bar":
            ch.type = "col"; ch.grouping = "clustered"
        ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr, max_row=hr + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties()
            if spec["kind"] == "bar":
                s.graphicalProperties.solidFill = color; s.graphicalProperties.line.solidFill = color
            else:
                s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{anchor}{d.row}")
    d.row += 19
    d.finish()


# ===========================================================================
# DASH_PRODUCAO
# ===========================================================================
def build_producao(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_PRODUCAO", "DASHBOARD DE PRODUÇÃO",
             "Ordens de produção, rendimento, custos, perdas e consumo de materiais. Filtros por período e situação da OP.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("situacao", "Situação da OP", "text", "text", "")],
             "Período aplica-se à data de abertura das ordens de produção e à data dos consumos.")
    R = d.R
    OP, CONS, FIC = "PRO_ORDENS", "PRO_CONSUMOS", "PRO_FICHAS"
    dtOP = f'({R(OP,"DATA_ABERTURA")}>={d.f["inicio"]})*({R(OP,"DATA_ABERTURA")}<={d.f["fim"]})'
    baseOP = [dtOP] + d.opt_conds({"situacao": R(OP, "STATUS")})
    baseConc = [dtOP, f'({R(OP,"STATUS")}="Concluída")']
    plan = d.sp_sum(R(OP, "QUANTIDADE_PLANEJADA"), baseOP); prod = d.sp_sum(R(OP, "QUANTIDADE_PRODUZIDA"), baseOP)
    custo = d.sp_sum(R(OP, "CUSTO_TOTAL"), baseOP)
    kpis = [
        dict(label="ORDENS DE PRODUÇÃO NO PERÍODO", formula=d.sp_count(baseOP), fmt="int", hint="OPs com abertura no período; filtro de situação."),
        dict(label="OP CONCLUÍDAS", formula=d.sp_count(baseConc), fmt="int", hint="OPs concluídas abertas no período."),
        dict(label="QUANTIDADE PLANEJADA", formula=plan, fmt="qty", hint="Soma das quantidades planejadas das OPs filtradas."),
        dict(label="QUANTIDADE PRODUZIDA", formula=prod, fmt="qty", hint="Soma das quantidades produzidas das OPs filtradas."),
        dict(label="RENDIMENTO MÉDIO", formula=f"=IFERROR({prod[1:]}/{plan[1:]},0)", fmt="pct", hint="Quantidade produzida ÷ quantidade planejada."),
        dict(label="CUSTO TOTAL DE PRODUÇÃO", formula=custo, fmt="money", hint="Material real + mão de obra + outros custos das OPs filtradas."),
        dict(label="CUSTO MÉDIO POR UNIDADE", formula=f"=IFERROR({custo[1:]}/{prod[1:]},0)", fmt="money", hint="Custo total ÷ quantidade produzida."),
        dict(label="CUSTO DE MATERIAL REAL", formula=d.sp_sum(R(OP, "CUSTO_MATERIAL_REAL"), baseOP), fmt="money", hint="Soma dos consumos reais das OPs filtradas."),
        dict(label="VARIAÇÃO DE MATERIAL (REAL − PLANEJADO)", formula=d.sp_sum(R(OP, "VARIACAO_MATERIAL"), baseOP), fmt="money", hint="Positivo indica custo real acima do planejado pela ficha técnica."),
        dict(label="PERDAS REGISTRADAS (QTD)", formula=d.sp_sum(R(OP, "PERDAS"), baseOP), fmt="qty", hint="Soma das perdas informadas nas OPs filtradas."),
        dict(label="CONSUMOS REGISTRADOS NO PERÍODO", formula=f'=COUNTIFS({R(CONS,"DATA")},">="&{d.f["inicio"]},{R(CONS,"DATA")},"<="&{d.f["fim"]})', fmt="int", hint="Linhas de consumo de materiais em PRO_CONSUMOS."),
        dict(label="LINHAS DE FICHA TÉCNICA", formula=f'=COUNTA({R(FIC,"ID_FICHA")})', fmt="int", hint="Componentes cadastrados nas fichas técnicas."),
    ]
    d.add_kpis(kpis)
    y = "YEAR($C$4)"; Mth = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        dm = f'({R(OP,"DATA_ABERTURA")}>=MAX({Mth(m)},$C$4))*({R(OP,"DATA_ABERTURA")}<=MIN({Eo(m)},$E$4))'
        rows.append([MONTHS[m - 1], d.sp_count([dm]), d.sp_count([dm, f'({R(OP,"STATUS")}="Concluída")']),
                     d.sp_sum(R(OP, "QUANTIDADE_PRODUZIDA"), [dm]), d.sp_sum(R(OP, "CUSTO_TOTAL"), [dm])])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — ORDENS, PRODUÇÃO E CUSTO", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr = d.table(["Mês", "OP abertas", "OP concluídas", "Qtd. produzida", "Custo total (R$)"], rows,
                 fmts=["center", "int", "int", "qty", "money"], header_height=28, row_height=18)
    tr = hr + len(rows)
    for j in range(2, 6):
        Lc = get_column_letter(j); d.ws.cell(tr, j).value = f"=SUM({Lc}{hr + 1}:{Lc}{hr + 12})"
    d.row = tr + 2
    for spec, anchor in ((dict(kind="bar", title="OP abertas x concluídas", series=[1, 2], y_title="OP"), "B"),
                         (dict(kind="line", title="Quantidade produzida e custo total", series=[3, 4], color_offset=1, y_title="Qtd. / R$"), "N")):
        ch = BarChart() if spec["kind"] == "bar" else LineChart()
        if spec["kind"] == "bar":
            ch.type = "col"; ch.grouping = "clustered"
        ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr, max_row=hr + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties()
            if spec["kind"] == "bar":
                s.graphicalProperties.solidFill = color; s.graphicalProperties.line.solidFill = color
            else:
                s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{anchor}{d.row}")
    d.row += 19
    d.finish()


# ===========================================================================
# DASH_MARKETING
# ===========================================================================
def build_marketing(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_MARKETING", "DASHBOARD DE MARKETING",
             "Campanhas, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS. Filtros por período, canal e situação da campanha.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM"),
              ("resp", "Canal", "text", "text", ""),
              ("situacao", "Situação da campanha", "text", "text", "")],
             "O campo 'Canal' filtra pelo nome do canal (ex.: Instagram). Período aplica-se à data de início das campanhas. Receita atribuída vem de VEN_PEDIDOS.")
    R = d.R; MK = "MKT_CAMPANHAS"
    dt = f'({R(MK,"DATA_INICIO")}>={d.f["inicio"]})*({R(MK,"DATA_INICIO")}<={d.f["fim"]})'
    base = [dt] + d.opt_conds({"resp": R(MK, "CANAL"), "situacao": R(MK, "STATUS")})
    inv = d.sp_sum(R(MK, "INVESTIMENTO"), base)
    leads = d.sp_sum(R(MK, "LEADS_GERADOS"), base)
    conv = d.sp_sum(R(MK, "CONVERSOES"), base)
    rec = d.sp_sum(R(MK, "RECEITA_ATRIBUIDA"), base)
    orc = d.sp_sum(R(MK, "ORCAMENTO"), base)
    kpis = [
        dict(label="CAMPANHAS NO PERÍODO", formula=d.sp_count(base), fmt="int", hint="Campanhas com início no período; filtros de canal e situação."),
        dict(label="INVESTIMENTO TOTAL", formula=inv, fmt="money", hint="Soma do investimento das campanhas filtradas."),
        dict(label="LEADS GERADOS", formula=leads, fmt="int", hint="Soma de leads do CRM atribuídos às campanhas (CRM_LEADS.CAMPANHA)."),
        dict(label="CONVERSÕES", formula=conv, fmt="int", hint="Leads convertidos atribuídos às campanhas."),
        dict(label="TAXA DE CONVERSÃO", formula=f"=IFERROR({conv[1:]}/{leads[1:]},0)", fmt="pct", hint="Conversões ÷ leads gerados."),
        dict(label="RECEITA ATRIBUÍDA", formula=rec, fmt="money", hint="Receita líquida de pedidos faturados vinculados às campanhas."),
        dict(label="CPL — CUSTO POR LEAD", formula=f"=IFERROR({inv[1:]}/{leads[1:]},0)", fmt="money", hint="Investimento ÷ leads gerados."),
        dict(label="CAC — CUSTO DE AQUISIÇÃO", formula=f"=IFERROR({inv[1:]}/{conv[1:]},0)", fmt="money", hint="Investimento ÷ conversões."),
        dict(label="ROI", formula=f'=IFERROR(({rec[1:]}-{inv[1:]})/{inv[1:]},0)', fmt="pct", hint="(Receita atribuída − investimento) ÷ investimento."),
        dict(label="ROAS", formula=f"=IFERROR({rec[1:]}/{inv[1:]},0)", fmt="qty", hint="Receita atribuída ÷ investimento."),
        dict(label="ORÇAMENTO TOTAL", formula=orc, fmt="money", hint="Soma do orçamento das campanhas filtradas."),
        dict(label="CAMPANHAS ACIMA DO ORÇAMENTO", formula=d.sp_count(base + [f'({R(MK,"STATUS_ORCAMENTO")}="Acima do orçamento")']), fmt="int", hint="Campanhas cujo investimento superou o orçamento informado."),
    ]
    d.add_kpis(kpis)
    # resumo por canal (tabela 11 canais) + gráfico
    section_bar(d.ws, d.row, 25, "RESUMO POR CANAL (CAMPANHAS INICIADAS NO PERÍODO)", fill=S.FILL["graphite700"], height=22); d.row += 1
    canais = ["Instagram", "Facebook", "Google Ads", "Meta Ads", "LinkedIn", "TikTok", "E-mail", "WhatsApp", "Evento", "Indicação", "Outro"]
    rows = []
    for canal in canais:
        dm = [dt, f'({R(MK,"CANAL")}="{canal}")']
        rows.append([canal, d.sp_sum(R(MK, "INVESTIMENTO"), dm), d.sp_sum(R(MK, "LEADS_GERADOS"), dm),
                     d.sp_sum(R(MK, "CONVERSOES"), dm), d.sp_sum(R(MK, "RECEITA_ATRIBUIDA"), dm),
                     f'=IFERROR(({d.sp_sum(R(MK,"RECEITA_ATRIBUIDA"), dm)[1:]}-{d.sp_sum(R(MK,"INVESTIMENTO"), dm)[1:]})/{d.sp_sum(R(MK,"INVESTIMENTO"), dm)[1:]},0)'])
    hr = d.table(["Canal", "Investimento (R$)", "Leads", "Conversões", "Receita atribuída (R$)", "ROI"], rows,
                 fmts=["text", "money", "int", "int", "money", "pct"], header_height=28, row_height=18)
    tr = hr + len(rows) + 1
    d.ws.cell(tr, 2).value = "TOTAL"
    d.ws.cell(tr, 2).font = S.BOLD_FONT
    d.ws.cell(tr, 2).fill = S.FILL["infoLight"]
    for j, fmt in ((3, "money"), (4, "int"), (5, "int"), (6, "money")):
        Lc = get_column_letter(j)
        c = d.ws.cell(tr, j, f"=SUM({Lc}{hr + 1}:{Lc}{hr + len(rows)})")
        c.font = S.BOLD_FONT; c.fill = S.FILL["infoLight"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="right", vertical="center"); c.number_format = S.FMT[fmt]
    c = d.ws.cell(tr, 7, f'=IFERROR(({d.ws.cell(tr,6).coordinate}-{d.ws.cell(tr,3).coordinate})/{d.ws.cell(tr,3).coordinate},0)')
    c.font = S.BOLD_FONT; c.fill = S.FILL["infoLight"]; c.border = S.THIN_FORMULA; c.alignment = Alignment(horizontal="right", vertical="center"); c.number_format = S.FMT["pct"]
    d.row = tr + 2
    ch = BarChart(); ch.type = "col"; ch.grouping = "clustered"; ch.title = "Investimento x receita atribuída por canal (R$)"; ch.style = 2; ch.height = 8.2; ch.width = 22
    ch.add_data(Reference(d.ws, min_col=3, min_row=hr, max_row=hr + len(rows)), titles_from_data=True)
    ch.add_data(Reference(d.ws, min_col=6, min_row=hr, max_row=hr + len(rows)), titles_from_data=True)
    ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + len(rows)))
    ch.y_axis.numFmt = "#,##0"; ch.legend.position = "b"
    ch.series[0].graphicalProperties = GraphicalProperties(solidFill="2A2F39")
    ch.series[1].graphicalProperties = GraphicalProperties(solidFill="9AA4B2")
    d.ws.add_chart(ch, f"B{d.row}")
    d.row += 19
    d.finish()


# ===========================================================================
# DASH_ADMINISTRATIVO
# ===========================================================================
def build_administrativo(wb, layout: Layout) -> None:
    d = Dash(wb, layout, "DASH_ADMINISTRATIVO", "DASHBOARD ADMINISTRATIVO",
             "Documentos, obrigações fiscais, documentos fiscais, tributos, pessoas, horas, ausências e reembolsos. Filtros por período.",
             [("inicio", "Data inicial", "date", "date", "=CFG_PERIODO_INICIO"),
              ("fim", "Data final", "date", "date", "=CFG_PERIODO_FIM")],
             "Período aplica-se a obrigações pagas, documentos fiscais emitidos, horas, ausências e reembolsos. Contagens de documentos e obrigações em aberto são posição atual.")
    R = d.R
    DOC, FIS, FOB, PES, HOR, AUS, REE = "DOC_DOCUMENTOS", "FIS_DOCUMENTOS", "FIS_OBRIGACOES", "PES_COLABORADORES", "PES_HORAS", "PES_AUSENCIAS", "PES_REEMBOLSOS"
    ini, fim = d.f["inicio"], d.f["fim"]
    kpis = [
        dict(label="DOCUMENTOS VIGENTES", formula=f'=COUNTIF({R(DOC,"SITUACAO_DOC")},"Vigente")', fmt="int", hint="Documentos com validade futura e não arquivados."),
        dict(label="DOCUMENTOS A VENCER", formula=f'=COUNTIF({R(DOC,"SITUACAO_DOC")},"A vencer")', fmt="int", hint="Validade dentro de CFG_ALERTA_DOC dias."),
        dict(label="DOCUMENTOS VENCIDOS", formula=f'=COUNTIF({R(DOC,"SITUACAO_DOC")},"Vencido")', fmt="int", hint="Validade anterior à data de referência."),
        dict(label="DOCUMENTOS SEM VALIDADE", formula=f'=COUNTIF({R(DOC,"SITUACAO_DOC")},"Sem validade")', fmt="int", hint="Documentos sem data de validade informada."),
        dict(label="OBRIGAÇÕES PENDENTES", formula=f'=COUNTIF({R(FOB,"SITUACAO")},"Pendente")', fmt="int", hint="Obrigações em aberto fora da janela de alerta."),
        dict(label="OBRIGAÇÕES A VENCER", formula=f'=COUNTIF({R(FOB,"SITUACAO")},"A vencer")', fmt="int", hint="Vencimento dentro de CFG_ALERTA_OBRIG dias."),
        dict(label="OBRIGAÇÕES ATRASADAS", formula=f'=COUNTIF({R(FOB,"SITUACAO")},"Atrasada")', fmt="int", hint="Vencidas e sem pagamento registrado."),
        dict(label="OBRIGAÇÕES PAGAS NO PERÍODO", formula=f'=COUNTIFS({R(FOB,"DATA_PAGAMENTO")},">="&{ini},{R(FOB,"DATA_PAGAMENTO")},"<="&{fim})', fmt="int", hint="Obrigações com data de pagamento no período."),
        dict(label="VALOR PAGO EM OBRIGAÇÕES", formula=f'=SUMIFS({R(FOB,"VALOR_PAGO")},{R(FOB,"DATA_PAGAMENTO")},">="&{ini},{R(FOB,"DATA_PAGAMENTO")},"<="&{fim})', fmt="money", hint="Soma do valor pago das obrigações no período."),
        dict(label="DOCUMENTOS FISCAIS NO PERÍODO", formula=f'=COUNTIFS({R(FIS,"DATA_EMISSAO")},">="&{ini},{R(FIS,"DATA_EMISSAO")},"<="&{fim})', fmt="int", hint="Documentos fiscais com emissão no período (controle gerencial)."),
        dict(label="TRIBUTOS DESTACADOS NO PERÍODO", formula=f'=SUMIFS({R(FIS,"TOTAL_TRIBUTOS")},{R(FIS,"DATA_EMISSAO")},">="&{ini},{R(FIS,"DATA_EMISSAO")},"<="&{fim})', fmt="money", hint="Soma dos tributos destacados nos documentos fiscais do período."),
        dict(label="COLABORADORES ATIVOS", formula=f'=COUNTIF({R(PES,"STATUS")},"Ativo")', fmt="int", hint="Cadastro gerencial com situação Ativo."),
        dict(label="HORAS REGISTRADAS NO PERÍODO", formula=f'=SUMIFS({R(HOR,"HORAS")},{R(HOR,"DATA")},">="&{ini},{R(HOR,"DATA")},"<="&{fim})', fmt="hours", hint="Horas apontadas no período."),
        dict(label="DIAS DE AUSÊNCIA NO PERÍODO", formula=f'=SUMIFS({R(AUS,"DIAS")},{R(AUS,"DATA_INICIO")},">="&{ini},{R(AUS,"DATA_INICIO")},"<="&{fim})', fmt="int", hint="Soma dos dias de ausências iniciadas no período."),
        dict(label="REEMBOLSOS PENDENTES", formula=f'=SUMIFS({R(REE,"VALOR")},{R(REE,"STATUS")},"Pendente")', fmt="money", hint="Valor de reembolsos/adiantamentos com situação Pendente."),
        dict(label="REEMBOLSOS PAGOS NO PERÍODO", formula=f'=SUMIFS({R(REE,"VALOR")},{R(REE,"DATA_PAGAMENTO")},">="&{ini},{R(REE,"DATA_PAGAMENTO")},"<="&{fim})', fmt="money", hint="Valor pago no período (data de pagamento)."),
    ]
    d.add_kpis(kpis)
    y = "YEAR($C$4)"; Mth = lambda m: f"DATE({y},{m},1)"; Eo = lambda m: f"EOMONTH(DATE({y},{m},1),0)"
    rows = []
    for m in range(1, 13):
        df = f'({R(FIS,"DATA_EMISSAO")}>=MAX({Mth(m)},$C$4))*({R(FIS,"DATA_EMISSAO")}<=MIN({Eo(m)},$E$4))'
        dp = f'({R(FOB,"DATA_PAGAMENTO")}>=MAX({Mth(m)},$C$4))*({R(FOB,"DATA_PAGAMENTO")}<=MIN({Eo(m)},$E$4))'
        dh = f'({R(HOR,"DATA")}>=MAX({Mth(m)},$C$4))*({R(HOR,"DATA")}<=MIN({Eo(m)},$E$4))'
        rows.append([MONTHS[m - 1], d.sp_count([df]), d.sp_sum(R(FIS, "TOTAL_TRIBUTOS"), [df]),
                     d.sp_sum(R(FOB, "VALOR_PAGO"), [dp]), d.sp_sum(R(HOR, "HORAS"), [dh])])
    rows.append(["TOTAL"] + [f"=SUM({get_column_letter(3 + j)}__HR__:{get_column_letter(3 + j)}__END__)" for j in range(4)])
    section_bar(d.ws, d.row, 25, "EVOLUÇÃO MENSAL — FISCAL, OBRIGAÇÕES E HORAS", fill=S.FILL["graphite700"], height=22); d.row += 1
    hr = d.table(["Mês", "Documentos fiscais", "Tributos destacados (R$)", "Obrigações pagas (R$)", "Horas registradas"], rows,
                 fmts=["center", "int", "money", "money", "hours"], header_height=28, row_height=18)
    tr = hr + len(rows)
    for j in range(2, 6):
        Lc = get_column_letter(j); d.ws.cell(tr, j).value = f"=SUM({Lc}{hr + 1}:{Lc}{hr + 12})"
    d.row = tr + 2
    for spec, anchor in ((dict(kind="bar", title="Tributos destacados e obrigações pagas (R$)", series=[2, 3], y_title="R$"), "B"),
                         (dict(kind="line", title="Horas registradas por mês", series=[4], color_offset=2, y_title="Horas"), "N")):
        ch = BarChart() if spec["kind"] == "bar" else LineChart()
        if spec["kind"] == "bar":
            ch.type = "col"; ch.grouping = "clustered"
        ch.title = spec["title"]; ch.style = 2; ch.height = 8.0; ch.width = 13.2
        for j in spec["series"]:
            ch.add_data(Reference(d.ws, min_col=2 + j, min_row=hr, max_row=hr + 12), titles_from_data=True)
        ch.set_categories(Reference(d.ws, min_col=2, min_row=hr + 1, max_row=hr + 12))
        for i, s in enumerate(ch.series):
            color = CHART_COLORS[(i + spec.get("color_offset", 0)) % len(CHART_COLORS)]
            s.graphicalProperties = GraphicalProperties()
            if spec["kind"] == "bar":
                s.graphicalProperties.solidFill = color; s.graphicalProperties.line.solidFill = color
            else:
                s.graphicalProperties.line.solidFill = color; s.graphicalProperties.line.width = 22000
        ch.y_axis.numFmt = "#,##0"; ch.y_axis.title = spec["y_title"]; ch.legend.position = "b"
        d.ws.add_chart(ch, f"{anchor}{d.row}")
    d.row += 19
    d.finish()


DASH_BUILDERS = {
    "DASH_EXECUTIVO": build_executivo,
    "DASH_FINANCEIRO": build_financeiro,
    "DASH_CRM": build_crm,
    "DASH_COMERCIAL": build_comercial,
    "DASH_VENDAS": build_vendas,
    "DASH_COMPRAS": build_compras,
    "DASH_ESTOQUE": build_estoque,
    "DASH_OPERACOES": build_operacoes,
    "DASH_PRODUCAO": build_producao,
    "DASH_MARKETING": build_marketing,
    "DASH_ADMINISTRATIVO": build_administrativo,
}

DASH_META = {
    "DASH_EXECUTIVO": ("DASHBOARD EXECUTIVO", "Visão consolidada de vendas, resultado, caixa, carteira, estoque e alertas."),
    "DASH_FINANCEIRO": ("DASHBOARD FINANCEIRO", "Caixa, carteira a receber/pagar, inadimplência, despesas e resultado gerencial."),
    "DASH_CRM": ("DASHBOARD DE CRM", "Leads, conversão, pipeline, clientes, atividades e relacionamento."),
    "DASH_COMERCIAL": ("DASHBOARD COMERCIAL", "Orçamentos, propostas, conversão, valor ponderado e metas."),
    "DASH_VENDAS": ("DASHBOARD DE VENDAS", "Pedidos, receita, custos, lucro, margem, comissões e ranking."),
    "DASH_COMPRAS": ("DASHBOARD DE COMPRAS", "Compras, recebimentos, contas a pagar, prazos, atrasos e cotações."),
    "DASH_ESTOQUE": ("DASHBOARD DE ESTOQUE", "Valor imobilizado, itens críticos, reposição, giro, cobertura e ABC."),
    "DASH_OPERACOES": ("DASHBOARD DE OPERAÇÕES", "Ordens de serviço, horas, custos, resultado, projetos e tarefas."),
    "DASH_PRODUCAO": ("DASHBOARD DE PRODUÇÃO", "Ordens de produção, rendimento, custos, perdas e consumo."),
    "DASH_MARKETING": ("DASHBOARD DE MARKETING", "Campanhas, investimento, leads, conversões, CPL, CAC, ROI e ROAS."),
    "DASH_ADMINISTRATIVO": ("DASHBOARD ADMINISTRATIVO", "Documentos, obrigações fiscais, tributos, pessoas, horas e reembolsos."),
}
