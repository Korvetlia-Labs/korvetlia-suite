"""MÓDULO 07 — FINANCEIRO: receber, pagar, caixa, contas e derivados."""
from __future__ import annotations

from .model import SheetDef, Column, col, CF, cf_fk, cf_unique, RED_FILL, RED_FONT, YEL_FILL, YEL_FONT, GRN_FILL, GRN_FONT, BLU_FILL, BLU_FONT
from .sheets_config import vlist, vnum, vpct, vdate

MONTHS = 12


# ---------------------------------------------------------------------------
# FIN_RECEBER — parcelas automáticas geradas pelos pedidos faturados
# ---------------------------------------------------------------------------
def _receber_formula(col: str) -> str:
    R, S, P = "{r}", "{slot12}", "{parcela12}"
    oid = f"INDEX({{rng:VEN_PEDIDOS.ID_PEDIDO}},{S})"
    ativo = (f"AND({oid}<>\"\",{P}<=IFERROR(INDEX({{rng:VEN_PEDIDOS.PARCELAS}},{S}),0),"
             f"INDEX({{rng:VEN_PEDIDOS.FATURADO}},{S})=\"Sim\","
             f"ISNUMBER(INDEX({{rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO}},{S})),"
             f"INDEX({{rng:VEN_PEDIDOS.RECEITA_LIQUIDA}},{S})>0)")
    val = (f"INDEX({{rng:VEN_PEDIDOS.RECEITA_LIQUIDA}},{S})")
    par = f"INDEX({{rng:VEN_PEDIDOS.PARCELAS}},{S})"
    venc = f"EDATE(INDEX({{rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO}},{S}),{P}-1)"
    if col == "ID_TITULO":
        return f'=IF({ativo},{oid}&"-"&TEXT({P},"00"),"")'
    if col == "ID_PEDIDO":
        return f'=IF({ativo},{oid},"")'
    if col == "PARCELA":
        return f'=IF({ativo},{P},"")'
    if col == "ID_CLIENTE":
        return f'=IF({ativo},INDEX({{rng:VEN_PEDIDOS.ID_CLIENTE}},{S}),"")'
    if col == "CLIENTE":
        return (f'=IF({ativo},IFERROR(INDEX({{rng:CRM_CLIENTES.NOME}},MATCH(INDEX({{rng:VEN_PEDIDOS.ID_CLIENTE}},{S}),'
                f'{{rng:CRM_CLIENTES.ID_CLIENTE}},0)),""),"")')
    if col == "VENCIMENTO":
        return f'=IF({ativo},{venc},"")'
    if col == "VALOR":
        return (f'=IF({ativo},IF({P}={par},ROUND({val},2)-ROUND({val}/{par},2)*({par}-1),ROUND({val}/{par},2)),"")')
    if col == "VALOR_RECEBIDO":
        return f'=IF({{c:ID_TITULO}}{R}="","",SUMIFS({{rng:FIN_RECEBIMENTOS.VALOR}},{{rng:FIN_RECEBIMENTOS.ID_TITULO}},{{c:ID_TITULO}}{R}))'
    if col == "SALDO":
        return f'=IF({{c:ID_TITULO}}{R}="","",MAX(0,ROUND({{c:VALOR}}{R}-{{c:VALOR_RECEBIDO}}{R},2)))'
    if col == "SITUACAO":
        return (f'=IF({{c:ID_TITULO}}{R}="","",IF({{c:SALDO}}{R}<=0.005,"Recebido",'
                f'IF(AND(ISNUMBER({{c:VENCIMENTO}}{R}),{{c:VENCIMENTO}}{R}<DATA_REFERENCIA),"Vencido",'
                f'IF({{c:VALOR_RECEBIDO}}{R}>0,"Parcial","Em aberto"))))')
    if col == "DIAS_ATRASO":
        return (f'=IF(AND({{c:SITUACAO}}{R}="Vencido",ISNUMBER({{c:VENCIMENTO}}{R})),'
                f'DATA_REFERENCIA-{{c:VENCIMENTO}}{R},0)')
    if col == "JUROS_MULTA":
        return (f'=IF({{c:SITUACAO}}{R}="Vencido",ROUND({{c:SALDO}}{R}*(CFG_MULTA+CFG_JUROS_MORA*'
                f'({{c:DIAS_ATRASO}}{R}/30)),2),0)')
    if col == "ORIGEM":
        return f'=IF({{c:ID_TITULO}}{R}="","","Venda")'
    raise KeyError(col)


def sheet_fin_receber() -> SheetDef:
    cf_status = [
        CF(formula='{c:SITUACAO}5="Vencido"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True),
        CF(formula='{c:SITUACAO}5="Recebido"', fill=GRN_FILL, font_color=GRN_FONT),
        CF(formula='OR({c:SITUACAO}5="Parcial",{c:SITUACAO}5="Em aberto")', fill=YEL_FILL, font_color=YEL_FONT),
    ]
    specs = [
        ("ID_TITULO", "ID Título", 16, "text", "Identificador da parcela (ID_PEDIDO-PARCELA)."),
        ("ID_PEDIDO", "ID Pedido", 13, "text", "Pedido de origem."),
        ("PARCELA", "Parcela", 8, "int", "Número da parcela (1 a 12)."),
        ("ID_CLIENTE", "ID Cliente", 13, "text", "Cliente do pedido."),
        ("CLIENTE", "Cliente", 28, "text", "Nome do cliente."),
        ("VENCIMENTO", "Vencimento", 12, "date", "Vencimento da parcela (1º vencimento + (parcela-1) meses)."),
        ("VALOR", "Valor (R$)", 14, "money", "Valor da parcela; a última absorve o arredondamento para fechar o total."),
        ("VALOR_RECEBIDO", "Recebido (R$)", 14, "money", "Soma dos recebimentos vinculados ao ID_TITULO em FIN_RECEBIMENTOS."),
        ("SALDO", "Saldo (R$)", 14, "money", "Valor − recebido (mínimo zero)."),
        ("SITUACAO", "Situação", 12, "text", "Recebido, Vencido, Parcial ou Em aberto."),
        ("DIAS_ATRASO", "Dias de atraso", 9, "int", "Dias corridos desde o vencimento quando vencido."),
        ("JUROS_MULTA", "Juros/multa estimados (R$)", 14, "money", "Estimativa configurável (CFG_MULTA + CFG_JUROS_MORA) — não substitui contrato."),
        ("ORIGEM", "Origem", 9, "text", "Origem do título (Venda)."),
    ]
    cols = []
    for key, header, width, typ, desc in specs:
        fmt = {"text": "text", "int": "int", "date": "date", "money": "money"}[typ]
        cf = cf_status if key == "SITUACAO" else ([CF(formula='{c:SALDO}5>0', fill=None)] if key == "SITUACAO" else [])
        cols.append(col(key, header, kind="formula", width=width, fmt=fmt, formula=_receber_formula(key), desc=desc, data_type=typ, cf=cf if key == "SITUACAO" else []))
    return SheetDef(
        "FIN_RECEBER", "CONTAS A RECEBER — PARCELAS DE VENDAS", "financeiro",
        "Parcelas a receber geradas automaticamente pelos pedidos com situação Faturado ou Entregue. Cada pedido gera até 12 parcelas (conforme o campo PARCELAS) com vencimentos mensais a partir do 1º vencimento. Os recebimentos são registrados em FIN_RECEBIMENTOS.",
        cols, capacity=500 * MONTHS, freeze="D5", auto_filter=True, tab_color="111318",
        notes="Tabela 100% calculada: 500 pedidos × 12 parcelas. Não digite nesta planilha. Para receber, lance em FIN_RECEBIMENTOS usando o ID_TITULO (ex.: PED-0001-01).",
    )


# ---------------------------------------------------------------------------
# FIN_RECEBER_AVULSO
# ---------------------------------------------------------------------------
def sheet_fin_receber_avulso() -> SheetDef:
    cols = [
        col("ID_TITULO", "ID Título", kind="input", width=14, fmt="text", required=True, desc="Identificador único do título avulso (ex.: REC-0001).", data_type="text"),
        col("DATA_EMISSAO", "Data de emissão", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de emissão/reconhecimento da receita.", data_type="date"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=12, fmt="text", desc="Cliente relacionado (opcional).", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("DESCRICAO", "Descrição", kind="input", width=30, required=True, desc="Descrição da receita.", data_type="text"),
        col("ID_CATEGORIA", "ID Categoria", kind="input", width=12, fmt="text", required=True, desc="Categoria financeira (preferencialmente grupo Receita).", cf=[cf_fk("ID_CATEGORIA", "00_CATEGORIAS", "ID_CATEGORIA")], data_type="text", relation="00_CATEGORIAS.ID_CATEGORIA"),
        col("ID_CENTRO_CUSTO", "ID Centro de custo", kind="input", width=13, fmt="text", desc="Centro de custo (opcional).", cf=[cf_fk("ID_CENTRO_CUSTO", "00_CENTROS_CUSTO", "ID_CENTRO_CUSTO")], data_type="text", relation="00_CENTROS_CUSTO.ID_CENTRO_CUSTO"),
        col("ID_CONTA", "ID Conta de recebimento", kind="input", width=12, fmt="text", desc="Conta sugerida para o recebimento (opcional).", cf=[cf_fk("ID_CONTA", "00_CONTAS", "ID_CONTA")], data_type="text", relation="00_CONTAS.ID_CONTA"),
        col("DOCUMENTO", "Documento", kind="input", width=14, fmt="text", desc="Número do documento/recibo.", data_type="text"),
        col("VENCIMENTO", "Vencimento", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de vencimento.", data_type="date"),
        col("VALOR_ORIGINAL", "Valor original (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Valor original do título.", data_type="money"),
        col("DESCONTO", "Desconto (R$)", kind="input", width=12, fmt="money", validation=vnum(0), desc="Desconto concedido.", data_type="money"),
        col("JUROS", "Juros (R$)", kind="input", width=12, fmt="money", validation=vnum(0), desc="Juros cobrados.", data_type="money"),
        col("MULTA", "Multa (R$)", kind="input", width=12, fmt="money", validation=vnum(0), desc="Multa cobrada.", data_type="money"),
        col("CANCELADO", "Cancelado?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim para cancelar o título (não entra em aberto).", data_type="text"),
        col("RECORRENTE", "Recorrente?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim para receitas recorrentes (controle gerencial).", data_type="text"),
        col("PERIODICIDADE", "Periodicidade", kind="input", width=12, fmt="text", validation=vlist("PERIODICIDADE"), desc="Periodicidade da recorrência (quando aplicável).", data_type="text"),
        col("PROVISAO", "Provisão?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim para provisão gerencial (estimativa).", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=30, desc="Informações complementares.", data_type="text"),
        col("VALOR_ATUAL", "Valor atual (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_TITULO}{r}="","",MAX(0,IFERROR({c:VALOR_ORIGINAL}{r},0)-IFERROR({c:DESCONTO}{r},0)+IFERROR({c:JUROS}{r},0)+IFERROR({c:MULTA}{r},0)))',
            desc="Valor original − desconto + juros + multa.", data_type="money"),
        col("VALOR_RECEBIDO", "Recebido (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_TITULO}{r}="","",SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.ID_TITULO},{c:ID_TITULO}{r}))',
            desc="Soma dos recebimentos vinculados ao título.", data_type="money"),
        col("SALDO", "Saldo (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_TITULO}{r}="","",MAX(0,ROUND({c:VALOR_ATUAL}{r}-{c:VALOR_RECEBIDO}{r},2)))',
            desc="Valor atual − recebido.", data_type="money"),
        col("SITUACAO", "Situação", kind="formula", width=12, fmt="text",
            formula='=IF({c:ID_TITULO}{r}="","",IF({c:CANCELADO}{r}="Sim","Cancelado",IF({c:SALDO}{r}<=0.005,"Recebido",IF(AND(ISNUMBER({c:VENCIMENTO}{r}),{c:VENCIMENTO}{r}<DATA_REFERENCIA),"Vencido",IF({c:VALOR_RECEBIDO}{r}>0,"Parcial","Em aberto")))))',
            desc="Recebido, Vencido, Parcial, Em aberto ou Cancelado.", data_type="text",
            cf=[CF(formula='OR({c:SITUACAO}5="Vencido",{c:SITUACAO}5="Cancelado")', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True),
                CF(formula='{c:SITUACAO}5="Recebido"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:SITUACAO}5="Parcial",{c:SITUACAO}5="Em aberto")', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DIAS_ATRASO", "Dias de atraso", kind="formula", width=9, fmt="int",
            formula='=IF(AND({c:SITUACAO}{r}="Vencido",ISNUMBER({c:VENCIMENTO}{r})),DATA_REFERENCIA-{c:VENCIMENTO}{r},0)',
            desc="Dias corridos de atraso.", data_type="number"),
        col("JUROS_MULTA_EST", "Juros/multa estimados (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:SITUACAO}{r}="Vencido",ROUND({c:SALDO}{r}*(CFG_MULTA+CFG_JUROS_MORA*({c:DIAS_ATRASO}{r}/30)),2),0)',
            desc="Encargos estimados conforme parâmetros configuráveis.", data_type="money"),
        col("GRUPO_CATEGORIA", "Grupo da categoria", kind="formula", width=13, fmt="text",
            formula='=IF({c:ID_TITULO}{r}="","",IFERROR(INDEX({rng:00_CATEGORIAS.GRUPO},MATCH({c:ID_CATEGORIA}{r},{rng:00_CATEGORIAS.ID_CATEGORIA},0)),""))',
            desc="Grupo financeiro da categoria (lookup).", data_type="text"),
        col("ANO", "Ano", kind="formula", width=7, fmt="int",
            formula='=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",YEAR({c:DATA_EMISSAO}{r}))', desc="Ano da emissão.", data_type="number"),
        col("MES", "Mês", kind="formula", width=6, fmt="int",
            formula='=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",MONTH({c:DATA_EMISSAO}{r}))', desc="Mês da emissão.", data_type="number"),
    ]
    return SheetDef(
        "FIN_RECEBER_AVULSO", "CONTAS A RECEBER — TÍTULOS AVULSOS", "financeiro",
        "Receitas não originadas de pedidos de venda (aluguéis, juros, reembolsos, outras receitas). Títulos de venda são gerados automaticamente em FIN_RECEBER.",
        cols, capacity=500, tab_color="111318",
    )


# ---------------------------------------------------------------------------
# FIN_RECEBIMENTOS
# ---------------------------------------------------------------------------
def sheet_fin_recebimentos() -> SheetDef:
    cols = [
        col("ID_RECEBIMENTO", "ID Recebimento", kind="input", width=13, fmt="text", required=True, desc="Identificador único do recebimento (ex.: RC-0001).", data_type="text"),
        col("DATA", "Data do recebimento", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data em que o valor entrou na conta.", data_type="date"),
        col("ID_TITULO", "ID Título", kind="input", width=16, fmt="text", required=True, desc="Título recebido: ID_TITULO de FIN_RECEBER (ex.: PED-0001-01) ou FIN_RECEBER_AVULSO (ex.: REC-0001).", data_type="text"),
        col("TITULO_VALIDO", "Título válido?", kind="formula", width=11, fmt="text",
            formula='=IF({c:ID_TITULO}{r}="","",IF(OR(COUNTIF({rng:FIN_RECEBER.ID_TITULO},{c:ID_TITULO}{r})>0,COUNTIF({rng:FIN_RECEBER_AVULSO.ID_TITULO},{c:ID_TITULO}{r})>0),"Sim","Não"))',
            desc="Confere se o título existe em FIN_RECEBER ou FIN_RECEBER_AVULSO.", data_type="text",
            cf=[CF(formula='{c:TITULO_VALIDO}5="Não"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("ID_CONTA", "ID Conta", kind="input", width=12, fmt="text", required=True, desc="Conta de caixa/banco que recebeu o valor.", cf=[cf_fk("ID_CONTA", "00_CONTAS", "ID_CONTA")], data_type="text", relation="00_CONTAS.ID_CONTA"),
        col("FORMA_PAGAMENTO", "Forma de pagamento", kind="input", width=16, fmt="text", validation=vlist("FORMA_PAGAMENTO"), desc="Forma utilizada.", data_type="text"),
        col("VALOR", "Valor recebido (R$)", kind="input", width=14, fmt="money", validation=vnum(0.01), required=True, desc="Valor efetivamente recebido.", data_type="money"),
        col("CONCILIADO", "Conciliado?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim quando o lançamento foi conferido com o extrato.", data_type="text"),
        col("OBSERVACAO", "Observação", kind="input", width=30, desc="Detalhes do recebimento.", data_type="text"),
    ]
    return SheetDef("FIN_RECEBIMENTOS", "RECEBIMENTOS", "financeiro",
                    "Baixas de títulos a receber. Cada linha representa um recebimento (total ou parcial) vinculado a um ID_TITULO. Alimenta o fluxo de caixa, a conciliação e o DRE pelo regime de caixa.", cols, capacity=1500, tab_color="111318")


# ---------------------------------------------------------------------------
# FIN_PAGAR — parcelas automáticas geradas pelas compras
# ---------------------------------------------------------------------------
def _pagar_formula(col: str) -> str:
    R, S, P = "{r}", "{slot12}", "{parcela12}"
    cid = f"INDEX({{rng:COM_COMPRAS.ID_COMPRA}},{S})"
    ativo = (f"AND({cid}<>\"\",{P}<=IFERROR(INDEX({{rng:COM_COMPRAS.PARCELAS}},{S}),0),"
             f"OR(INDEX({{rng:COM_COMPRAS.STATUS}},{S})=\"Aprovada\",INDEX({{rng:COM_COMPRAS.STATUS}},{S})=\"Enviada\","
             f"INDEX({{rng:COM_COMPRAS.STATUS}},{S})=\"Recebida\"),"
             f"ISNUMBER(INDEX({{rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO}},{S})),"
             f"INDEX({{rng:COM_COMPRAS.CUSTO_TOTAL}},{S})>0)")
    val = f"INDEX({{rng:COM_COMPRAS.CUSTO_TOTAL}},{S})"
    par = f"INDEX({{rng:COM_COMPRAS.PARCELAS}},{S})"
    venc = f"EDATE(INDEX({{rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO}},{S}),{P}-1)"
    if col == "ID_TITULO":
        return f'=IF({ativo},{cid}&"-"&TEXT({P},"00"),"")'
    if col == "ID_COMPRA":
        return f'=IF({ativo},{cid},"")'
    if col == "PARCELA":
        return f'=IF({ativo},{P},"")'
    if col == "ID_FORNECEDOR":
        return f'=IF({ativo},INDEX({{rng:COM_COMPRAS.ID_FORNECEDOR}},{S}),"")'
    if col == "FORNECEDOR":
        return (f'=IF({ativo},IFERROR(INDEX({{rng:COM_FORNECEDORES.RAZAO_SOCIAL}},MATCH(INDEX({{rng:COM_COMPRAS.ID_FORNECEDOR}},{S}),'
                f'{{rng:COM_FORNECEDORES.ID_FORNECEDOR}},0)),""),"")')
    if col == "ID_CATEGORIA":
        return f'=IF({ativo},INDEX({{rng:COM_COMPRAS.ID_CATEGORIA}},{S}),"")'
    if col == "ID_CENTRO_CUSTO":
        return f'=IF({ativo},INDEX({{rng:COM_COMPRAS.ID_CENTRO_CUSTO}},{S}),"")'
    if col == "VENCIMENTO":
        return f'=IF({ativo},{venc},"")'
    if col == "VALOR":
        return (f'=IF({ativo},IF({P}={par},ROUND({val},2)-ROUND({val}/{par},2)*({par}-1),ROUND({val}/{par},2)),"")')
    if col == "VALOR_PAGO":
        return f'=IF({{c:ID_TITULO}}{R}="","",SUMIFS({{rng:FIN_PAGAMENTOS.VALOR}},{{rng:FIN_PAGAMENTOS.ID_TITULO}},{{c:ID_TITULO}}{R}))'
    if col == "SALDO":
        return f'=IF({{c:ID_TITULO}}{R}="","",MAX(0,ROUND({{c:VALOR}}{R}-{{c:VALOR_PAGO}}{R},2)))'
    if col == "SITUACAO":
        return (f'=IF({{c:ID_TITULO}}{R}="","",IF({{c:SALDO}}{R}<=0.005,"Pago",'
                f'IF(AND(ISNUMBER({{c:VENCIMENTO}}{R}),{{c:VENCIMENTO}}{R}<DATA_REFERENCIA),"Vencido",'
                f'IF({{c:VALOR_PAGO}}{R}>0,"Parcial","Em aberto"))))')
    if col == "DIAS_ATRASO":
        return f'=IF(AND({{c:SITUACAO}}{R}="Vencido",ISNUMBER({{c:VENCIMENTO}}{R})),DATA_REFERENCIA-{{c:VENCIMENTO}}{R},0)'
    if col == "JUROS_MULTA":
        return f'=IF({{c:SITUACAO}}{R}="Vencido",ROUND({{c:SALDO}}{R}*(CFG_MULTA+CFG_JUROS_MORA*({{c:DIAS_ATRASO}}{R}/30)),2),0)'
    if col == "ORIGEM":
        return f'=IF({{c:ID_TITULO}}{R}="","","Compra")'
    raise KeyError(col)


def sheet_fin_pagar() -> SheetDef:
    specs = [
        ("ID_TITULO", "ID Título", 16, "text", "Identificador da parcela (ID_COMPRA-PARCELA)."),
        ("ID_COMPRA", "ID Compra", 13, "text", "Compra de origem."),
        ("PARCELA", "Parcela", 8, "int", "Número da parcela (1 a 12)."),
        ("ID_FORNECEDOR", "ID Fornecedor", 13, "text", "Fornecedor da compra."),
        ("FORNECEDOR", "Fornecedor", 26, "text", "Razão social do fornecedor."),
        ("ID_CATEGORIA", "ID Categoria", 12, "text", "Categoria financeira da compra."),
        ("ID_CENTRO_CUSTO", "ID Centro de custo", 13, "text", "Centro de custo da compra."),
        ("VENCIMENTO", "Vencimento", 12, "date", "Vencimento da parcela."),
        ("VALOR", "Valor (R$)", 14, "money", "Valor da parcela (custo total da compra ÷ parcelas; a última ajusta o arredondamento)."),
        ("VALOR_PAGO", "Pago (R$)", 14, "money", "Soma dos pagamentos vinculados ao ID_TITULO em FIN_PAGAMENTOS."),
        ("SALDO", "Saldo (R$)", 14, "money", "Valor − pago (mínimo zero)."),
        ("SITUACAO", "Situação", 12, "text", "Pago, Vencido, Parcial ou Em aberto."),
        ("DIAS_ATRASO", "Dias de atraso", 9, "int", "Dias corridos desde o vencimento quando vencido."),
        ("JUROS_MULTA", "Juros/multa estimados (R$)", 14, "money", "Estimativa configurável."),
        ("ORIGEM", "Origem", 9, "text", "Origem do título (Compra)."),
    ]
    cols = []
    for key, header, width, typ, desc in specs:
        fmt = {"text": "text", "int": "int", "date": "date", "money": "money"}[typ]
        cf = []
        if key == "SITUACAO":
            cf = [
                CF(formula='{c:SITUACAO}5="Vencido"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True),
                CF(formula='{c:SITUACAO}5="Pago"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:SITUACAO}5="Parcial",{c:SITUACAO}5="Em aberto")', fill=YEL_FILL, font_color=YEL_FONT),
            ]
        cols.append(col(key, header, kind="formula", width=width, fmt=fmt, formula=_pagar_formula(key), desc=desc, data_type=typ, cf=cf))
    return SheetDef(
        "FIN_PAGAR", "CONTAS A PAGAR — PARCELAS DE COMPRAS", "financeiro",
        "Parcelas a pagar geradas automaticamente pelas compras com situação Aprovada, Enviada ou Recebida. Cada compra gera até 12 parcelas mensais a partir do 1º vencimento. Os pagamentos são registrados em FIN_PAGAMENTOS.",
        cols, capacity=500 * MONTHS, freeze="D5", auto_filter=True, tab_color="111318",
        notes="Tabela 100% calculada: 500 compras × 12 parcelas. Para pagar, lance em FIN_PAGAMENTOS usando o ID_TITULO (ex.: CMP-0001-01).",
    )


# ---------------------------------------------------------------------------
# FIN_PAGAR_AVULSO
# ---------------------------------------------------------------------------
def sheet_fin_pagar_avulso() -> SheetDef:
    cols = [
        col("ID_TITULO", "ID Título", kind="input", width=14, fmt="text", required=True, desc="Identificador único do título avulso (ex.: PAG-0001).", data_type="text"),
        col("DATA_EMISSAO", "Data de emissão", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de emissão/competência da despesa.", data_type="date"),
        col("ID_FORNECEDOR", "ID Fornecedor", kind="input", width=13, fmt="text", desc="Fornecedor relacionado (opcional).", cf=[cf_fk("ID_FORNECEDOR", "COM_FORNECEDORES", "ID_FORNECEDOR")], data_type="text", relation="COM_FORNECEDORES.ID_FORNECEDOR"),
        col("DESCRICAO", "Descrição", kind="input", width=30, required=True, desc="Descrição da despesa.", data_type="text"),
        col("ID_CATEGORIA", "ID Categoria", kind="input", width=12, fmt="text", required=True, desc="Categoria financeira (grupo Custo, Despesa, Investimento etc.).", cf=[cf_fk("ID_CATEGORIA", "00_CATEGORIAS", "ID_CATEGORIA")], data_type="text", relation="00_CATEGORIAS.ID_CATEGORIA"),
        col("ID_CENTRO_CUSTO", "ID Centro de custo", kind="input", width=13, fmt="text", desc="Centro de custo (opcional).", cf=[cf_fk("ID_CENTRO_CUSTO", "00_CENTROS_CUSTO", "ID_CENTRO_CUSTO")], data_type="text", relation="00_CENTROS_CUSTO.ID_CENTRO_CUSTO"),
        col("ID_CONTA", "ID Conta de pagamento", kind="input", width=12, fmt="text", desc="Conta sugerida para pagamento (opcional).", cf=[cf_fk("ID_CONTA", "00_CONTAS", "ID_CONTA")], data_type="text", relation="00_CONTAS.ID_CONTA"),
        col("DOCUMENTO", "Documento", kind="input", width=14, fmt="text", desc="Número do documento/boleto.", data_type="text"),
        col("VENCIMENTO", "Vencimento", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de vencimento.", data_type="date"),
        col("VALOR_ORIGINAL", "Valor original (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Valor original do título.", data_type="money"),
        col("DESCONTO", "Desconto (R$)", kind="input", width=12, fmt="money", validation=vnum(0), desc="Desconto obtido.", data_type="money"),
        col("JUROS", "Juros (R$)", kind="input", width=12, fmt="money", validation=vnum(0), desc="Juros incorridos.", data_type="money"),
        col("MULTA", "Multa (R$)", kind="input", width=12, fmt="money", validation=vnum(0), desc="Multa incorrida.", data_type="money"),
        col("CANCELADO", "Cancelado?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim para cancelar o título.", data_type="text"),
        col("RECORRENTE", "Recorrente?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim para despesas recorrentes (controle gerencial).", data_type="text"),
        col("PERIODICIDADE", "Periodicidade", kind="input", width=12, fmt="text", validation=vlist("PERIODICIDADE"), desc="Mensal, Quinzenal, Semanal, Anual ou Única.", data_type="text"),
        col("PROVISAO", "Provisão?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim para provisão gerencial (estimativa).", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=30, desc="Informações complementares.", data_type="text"),
        col("FORNECEDOR", "Fornecedor", kind="formula", width=22, fmt="text",
            formula='=IF({c:ID_TITULO}{r}="","",IFERROR(IF({c:ID_FORNECEDOR}{r}="","",INDEX({rng:COM_FORNECEDORES.RAZAO_SOCIAL},MATCH({c:ID_FORNECEDOR}{r},{rng:COM_FORNECEDORES.ID_FORNECEDOR},0))),""))',
            desc="Razão social do fornecedor (lookup).", data_type="text"),
        col("VALOR_ATUAL", "Valor atual (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_TITULO}{r}="","",MAX(0,IFERROR({c:VALOR_ORIGINAL}{r},0)-IFERROR({c:DESCONTO}{r},0)+IFERROR({c:JUROS}{r},0)+IFERROR({c:MULTA}{r},0)))',
            desc="Valor original − desconto + juros + multa.", data_type="money"),
        col("VALOR_PAGO", "Pago (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_TITULO}{r}="","",SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.ID_TITULO},{c:ID_TITULO}{r}))',
            desc="Soma dos pagamentos vinculados ao título.", data_type="money"),
        col("SALDO", "Saldo (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_TITULO}{r}="","",MAX(0,ROUND({c:VALOR_ATUAL}{r}-{c:VALOR_PAGO}{r},2)))',
            desc="Valor atual − pago.", data_type="money"),
        col("SITUACAO", "Situação", kind="formula", width=12, fmt="text",
            formula='=IF({c:ID_TITULO}{r}="","",IF({c:CANCELADO}{r}="Sim","Cancelado",IF({c:SALDO}{r}<=0.005,"Pago",IF(AND(ISNUMBER({c:VENCIMENTO}{r}),{c:VENCIMENTO}{r}<DATA_REFERENCIA),"Vencido",IF({c:VALOR_PAGO}{r}>0,"Parcial","Em aberto")))))',
            desc="Pago, Vencido, Parcial, Em aberto ou Cancelado.", data_type="text",
            cf=[CF(formula='OR({c:SITUACAO}5="Vencido",{c:SITUACAO}5="Cancelado")', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True),
                CF(formula='{c:SITUACAO}5="Pago"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:SITUACAO}5="Parcial",{c:SITUACAO}5="Em aberto")', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DIAS_ATRASO", "Dias de atraso", kind="formula", width=9, fmt="int",
            formula='=IF(AND({c:SITUACAO}{r}="Vencido",ISNUMBER({c:VENCIMENTO}{r})),DATA_REFERENCIA-{c:VENCIMENTO}{r},0)',
            desc="Dias corridos de atraso.", data_type="number"),
        col("JUROS_MULTA_EST", "Juros/multa estimados (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:SITUACAO}{r}="Vencido",ROUND({c:SALDO}{r}*(CFG_MULTA+CFG_JUROS_MORA*({c:DIAS_ATRASO}{r}/30)),2),0)',
            desc="Encargos estimados conforme parâmetros configuráveis.", data_type="money"),
        col("GRUPO_CATEGORIA", "Grupo da categoria", kind="formula", width=13, fmt="text",
            formula='=IF({c:ID_TITULO}{r}="","",IFERROR(INDEX({rng:00_CATEGORIAS.GRUPO},MATCH({c:ID_CATEGORIA}{r},{rng:00_CATEGORIAS.ID_CATEGORIA},0)),""))',
            desc="Grupo financeiro da categoria (lookup).", data_type="text"),
        col("ANO", "Ano", kind="formula", width=7, fmt="int",
            formula='=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",YEAR({c:DATA_EMISSAO}{r}))', desc="Ano da emissão.", data_type="number"),
        col("MES", "Mês", kind="formula", width=6, fmt="int",
            formula='=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",MONTH({c:DATA_EMISSAO}{r}))', desc="Mês da emissão.", data_type="number"),
    ]
    return SheetDef(
        "FIN_PAGAR_AVULSO", "CONTAS A PAGAR — TÍTULOS AVULSOS", "financeiro",
        "Despesas, custos e investimentos não originados de compras de produtos (aluguel, energia, serviços, impostos, recorrências, provisões). Compras geram parcelas automáticas em FIN_PAGAR.",
        cols, capacity=1000, tab_color="111318",
    )


# ---------------------------------------------------------------------------
# FIN_PAGAMENTOS
# ---------------------------------------------------------------------------
def sheet_fin_pagamentos() -> SheetDef:
    cols = [
        col("ID_PAGAMENTO", "ID Pagamento", kind="input", width=13, fmt="text", required=True, desc="Identificador único do pagamento (ex.: PG-0001).", data_type="text"),
        col("DATA", "Data do pagamento", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data em que o valor saiu da conta.", data_type="date"),
        col("ID_TITULO", "ID Título", kind="input", width=16, fmt="text", required=True, desc="Título pago: ID_TITULO de FIN_PAGAR (ex.: CMP-0001-01) ou FIN_PAGAR_AVULSO (ex.: PAG-0001).", data_type="text"),
        col("TITULO_VALIDO", "Título válido?", kind="formula", width=11, fmt="text",
            formula='=IF({c:ID_TITULO}{r}="","",IF(OR(COUNTIF({rng:FIN_PAGAR.ID_TITULO},{c:ID_TITULO}{r})>0,COUNTIF({rng:FIN_PAGAR_AVULSO.ID_TITULO},{c:ID_TITULO}{r})>0),"Sim","Não"))',
            desc="Confere se o título existe em FIN_PAGAR ou FIN_PAGAR_AVULSO.", data_type="text",
            cf=[CF(formula='{c:TITULO_VALIDO}5="Não"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("ID_CONTA", "ID Conta", kind="input", width=12, fmt="text", required=True, desc="Conta de caixa/banco que pagou o valor.", cf=[cf_fk("ID_CONTA", "00_CONTAS", "ID_CONTA")], data_type="text", relation="00_CONTAS.ID_CONTA"),
        col("FORMA_PAGAMENTO", "Forma de pagamento", kind="input", width=16, fmt="text", validation=vlist("FORMA_PAGAMENTO"), desc="Forma utilizada.", data_type="text"),
        col("VALOR", "Valor pago (R$)", kind="input", width=14, fmt="money", validation=vnum(0.01), required=True, desc="Valor efetivamente pago.", data_type="money"),
        col("CONCILIADO", "Conciliado?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim quando conferido com o extrato.", data_type="text"),
        col("OBSERVACAO", "Observação", kind="input", width=30, desc="Detalhes do pagamento.", data_type="text"),
    ]
    return SheetDef("FIN_PAGAMENTOS", "PAGAMENTOS", "financeiro",
                    "Baixas de títulos a pagar. Cada linha representa um pagamento (total ou parcial) vinculado a um ID_TITULO. Alimenta fluxo de caixa, conciliação e DRE de caixa.", cols, capacity=1500, tab_color="111318")


# ---------------------------------------------------------------------------
# FIN_MOV_CAIXA e FIN_TRANSFERENCIAS
# ---------------------------------------------------------------------------
def sheet_fin_mov_caixa() -> SheetDef:
    cols = [
        col("ID_MOVIMENTO", "ID Movimento", kind="input", width=13, fmt="text", required=True, desc="Identificador único do movimento de caixa (ex.: MC-0001).", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data do movimento.", data_type="date"),
        col("ID_CONTA", "ID Conta", kind="input", width=12, fmt="text", required=True, desc="Conta de caixa/banco movimentada.", cf=[cf_fk("ID_CONTA", "00_CONTAS", "ID_CONTA")], data_type="text", relation="00_CONTAS.ID_CONTA"),
        col("TIPO", "Tipo", kind="input", width=11, fmt="text", validation=vlist("TIPO_LANCAMENTO"), required=True, desc="Entrada ou Saída.", data_type="text"),
        col("DESCRICAO", "Descrição", kind="input", width=30, required=True, desc="Histórico do movimento (ex.: aporte, retirada, tarifa).", data_type="text"),
        col("ID_CATEGORIA", "ID Categoria", kind="input", width=12, fmt="text", desc="Categoria financeira (opcional).", cf=[cf_fk("ID_CATEGORIA", "00_CATEGORIAS", "ID_CATEGORIA")], data_type="text", relation="00_CATEGORIAS.ID_CATEGORIA"),
        col("ID_CENTRO_CUSTO", "ID Centro de custo", kind="input", width=13, fmt="text", desc="Centro de custo (opcional).", cf=[cf_fk("ID_CENTRO_CUSTO", "00_CENTROS_CUSTO", "ID_CENTRO_CUSTO")], data_type="text", relation="00_CENTROS_CUSTO.ID_CENTRO_CUSTO"),
        col("VALOR", "Valor (R$)", kind="input", width=14, fmt="money", validation=vnum(0.01), required=True, desc="Valor do movimento (sempre positivo).", data_type="money"),
        col("DOCUMENTO", "Documento", kind="input", width=14, fmt="text", desc="Documento/comprovante.", data_type="text"),
        col("CONCILIADO", "Conciliado?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim quando conferido com o extrato.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=28, desc="Informações complementares.", data_type="text"),
        col("EFEITO", "Efeito no caixa (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_MOVIMENTO}{r}="","",IF({c:TIPO}{r}="Entrada",{c:VALOR}{r},IF({c:TIPO}{r}="Saída",-{c:VALOR}{r},0)))',
            desc="Entrada positiva; Saída negativa.", data_type="money"),
        col("ANO", "Ano", kind="formula", width=7, fmt="int",
            formula='=IF(OR({c:ID_MOVIMENTO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",YEAR({c:DATA}{r}))', desc="Ano do movimento.", data_type="number"),
        col("MES", "Mês", kind="formula", width=6, fmt="int",
            formula='=IF(OR({c:ID_MOVIMENTO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",MONTH({c:DATA}{r}))', desc="Mês do movimento.", data_type="number"),
    ]
    return SheetDef("FIN_MOV_CAIXA", "MOVIMENTOS DE CAIXA AVULSOS", "financeiro",
                    "Entradas e saídas de caixa não vinculadas a títulos (aportes, retiradas, tarifas, rendimentos, ajustes de caixa). Alimentam o saldo das contas e o fluxo de caixa; não entram no DRE de competência.", cols, capacity=1000, tab_color="111318")


def sheet_fin_transferencias() -> SheetDef:
    cols = [
        col("ID_TRANSFERENCIA", "ID Transferência", kind="input", width=13, fmt="text", required=True, desc="Identificador único da transferência (ex.: TR-0001).", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data da transferência.", data_type="date"),
        col("ID_CONTA_ORIGEM", "ID Conta origem", kind="input", width=12, fmt="text", required=True, desc="Conta de saída.", cf=[cf_fk("ID_CONTA_ORIGEM", "00_CONTAS", "ID_CONTA")], data_type="text", relation="00_CONTAS.ID_CONTA"),
        col("ID_CONTA_DESTINO", "ID Conta destino", kind="input", width=12, fmt="text", required=True, desc="Conta de entrada (deve ser diferente da origem).", cf=[cf_fk("ID_CONTA_DESTINO", "00_CONTAS", "ID_CONTA")], data_type="text", relation="00_CONTAS.ID_CONTA"),
        col("VALOR", "Valor (R$)", kind="input", width=14, fmt="money", validation=vnum(0.01), required=True, desc="Valor transferido.", data_type="money"),
        col("DESCRICAO", "Descrição", kind="input", width=30, desc="Motivo da transferência.", data_type="text"),
        col("CONCILIADO", "Conciliado?", kind="input", width=10, fmt="text", validation=vlist("SIM_NAO"), desc="Sim quando conferido nos extratos.", data_type="text"),
        col("VALIDA", "Contas diferentes?", kind="formula", width=11, fmt="text",
            formula='=IF({c:ID_TRANSFERENCIA}{r}="","",IF({c:ID_CONTA_ORIGEM}{r}={c:ID_CONTA_DESTINO}{r},"Não","Sim"))',
            desc="Alerta quando origem e destino são a mesma conta.", data_type="text",
            cf=[CF(formula='{c:VALIDA}5="Não"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
    ]
    return SheetDef("FIN_TRANSFERENCIAS", "TRANSFERÊNCIAS ENTRE CONTAS", "financeiro",
                    "Transferências internas entre contas. Saem da conta de origem e entram na conta de destino, sem alterar o saldo total consolidado.", cols, capacity=300, tab_color="111318")


# ---------------------------------------------------------------------------
# FIN_SALDOS_CONTAS (derivado de 00_CONTAS)
# ---------------------------------------------------------------------------
def sheet_fin_saldos_contas() -> SheetDef:
    cols = [
        col("ID_CONTA", "ID Conta", kind="formula", width=13, fmt="text",
            formula='=IF({cell:00_CONTAS.ID_CONTA}="","",{cell:00_CONTAS.ID_CONTA})', desc="Espelho do ID em 00_CONTAS.", data_type="text"),
        col("NOME", "Nome da conta", kind="formula", width=24,
            formula='=IF({cell:00_CONTAS.ID_CONTA}="","",{cell:00_CONTAS.NOME})', desc="Espelho do nome da conta.", data_type="text"),
        col("TIPO", "Tipo", kind="formula", width=14,
            formula='=IF({cell:00_CONTAS.ID_CONTA}="","",{cell:00_CONTAS.TIPO})', desc="Espelho do tipo.", data_type="text"),
        col("SALDO_INICIAL", "Saldo inicial (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({cell:00_CONTAS.ID_CONTA}="","",IF(ISNUMBER({cell:00_CONTAS.SALDO_INICIAL}),{cell:00_CONTAS.SALDO_INICIAL},0))', desc="Saldo inicial informado em 00_CONTAS.", data_type="money"),
        col("ENTRADAS", "Entradas (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_CONTA}{r}="","",SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.ID_CONTA},{c:ID_CONTA}{r})+SUMIFS({rng:FIN_MOV_CAIXA.EFEITO},{rng:FIN_MOV_CAIXA.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_MOV_CAIXA.EFEITO},">0")+SUMIFS({rng:FIN_TRANSFERENCIAS.VALOR},{rng:FIN_TRANSFERENCIAS.ID_CONTA_DESTINO},{c:ID_CONTA}{r}))',
            desc="Recebimentos + entradas manuais de caixa + transferências recebidas.", data_type="money"),
        col("SAIDAS", "Saídas (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_CONTA}{r}="","",SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.ID_CONTA},{c:ID_CONTA}{r})-SUMIFS({rng:FIN_MOV_CAIXA.EFEITO},{rng:FIN_MOV_CAIXA.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_MOV_CAIXA.EFEITO},"<0")+SUMIFS({rng:FIN_TRANSFERENCIAS.VALOR},{rng:FIN_TRANSFERENCIAS.ID_CONTA_ORIGEM},{c:ID_CONTA}{r}))',
            desc="Pagamentos + saídas manuais de caixa + transferências enviadas.", data_type="money"),
        col("SALDO_CALCULADO", "Saldo calculado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_CONTA}{r}="","",{c:SALDO_INICIAL}{r}+{c:ENTRADAS}{r}-{c:SAIDAS}{r})',
            desc="Saldo inicial + entradas − saídas.", data_type="money",
            cf=[CF(formula='AND(ISNUMBER({c:SALDO_CALCULADO}5),{c:SALDO_CALCULADO}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("PENDENTE_CONCILIACAO", "Pendente de conciliação (R$)", kind="formula", width=16, fmt="money",
            formula='=IF({c:ID_CONTA}{r}="","",SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_RECEBIMENTOS.CONCILIADO},"<>Sim")+SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_PAGAMENTOS.CONCILIADO},"<>Sim")+SUMIFS({rng:FIN_MOV_CAIXA.VALOR},{rng:FIN_MOV_CAIXA.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_MOV_CAIXA.CONCILIADO},"<>Sim"))',
            desc="Soma de recebimentos, pagamentos e movimentos de caixa ainda não marcados como conciliados.", data_type="money"),
    ]
    return SheetDef("FIN_SALDOS_CONTAS", "SALDOS POR CONTA", "financeiro",
                    "Saldo calculado de cada conta (espelha 00_CONTAS na mesma linha): saldo inicial + recebimentos + movimentos de caixa + transferências − pagamentos. O saldo disponível do dashboard é a soma desta coluna.", cols, capacity=50, freeze="C5", auto_filter=True, tab_color="111318",
                    notes="Planilha calculada. Informe saldos iniciais em 00_CONTAS. Lançamentos sem conciliação aparecem na última coluna.")


def sheet_fin_orcamento() -> SheetDef:
    cols = [
        col("ID_ORCAMENTO", "ID Orçamento", kind="input", width=13, fmt="text", required=True, desc="Identificador único da linha de orçamento (ex.: ORC-001).", data_type="text"),
        col("ANO", "Ano", kind="input", width=8, fmt="int", validation=vnum(2000, 2099, integer=True), required=True, desc="Ano do orçamento.", data_type="number"),
        col("MES", "Mês (1-12)", kind="input", width=8, fmt="int", validation=vnum(1, 12, integer=True), required=True, desc="Mês do orçamento.", data_type="number"),
        col("TIPO", "Tipo", kind="input", width=10, fmt="text", validation=vlist("TIPO_ORCAMENTO"), required=True, desc="Receita ou Despesa.", data_type="text"),
        col("ID_CATEGORIA", "ID Categoria", kind="input", width=12, fmt="text", desc="Categoria financeira (obrigatória para Despesa; opcional para Receita).", cf=[cf_fk("ID_CATEGORIA", "00_CATEGORIAS", "ID_CATEGORIA")], data_type="text", relation="00_CATEGORIAS.ID_CATEGORIA"),
        col("DESCRICAO", "Descrição", kind="input", width=30, required=True, desc="Descrição da linha orçamentária.", data_type="text"),
        col("VALOR_ORCADO", "Valor orçado (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Valor planejado para o mês.", data_type="money"),
        col("OBSERVACOES", "Observações", kind="input", width=26, desc="Premissas e comentários.", data_type="text"),
        col("VALOR_REALIZADO", "Realizado (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_ORCAMENTO}{r}="","",IF({c:TIPO}{r}="Receita",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.ANO},{c:ANO}{r},{rng:VEN_PEDIDOS.MES},{c:MES}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim")+SUMIFS({rng:FIN_RECEBER_AVULSO.VALOR_ATUAL},{rng:FIN_RECEBER_AVULSO.ANO},{c:ANO}{r},{rng:FIN_RECEBER_AVULSO.MES},{c:MES}{r},{rng:FIN_RECEBER_AVULSO.SITUACAO},"<>Cancelado"),IF({c:TIPO}{r}="Despesa",SUMIFS({rng:FIN_PAGAR_AVULSO.VALOR_ATUAL},{rng:FIN_PAGAR_AVULSO.ANO},{c:ANO}{r},{rng:FIN_PAGAR_AVULSO.MES},{c:MES}{r},{rng:FIN_PAGAR_AVULSO.GRUPO_CATEGORIA},"Despesa",{rng:FIN_PAGAR_AVULSO.SITUACAO},"<>Cancelado",{rng:FIN_PAGAR_AVULSO.ID_CATEGORIA},{c:ID_CATEGORIA}{r}),0)))',
            desc="Realizado conforme o tipo: Receita = pedidos faturados + receitas avulsas (emitidas no mês); Despesa = títulos avulsos do grupo Despesa da categoria informada.", data_type="money"),
        col("VARIACAO", "Variação (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_ORCAMENTO}{r}="","",{c:VALOR_REALIZADO}{r}-{c:VALOR_ORCADO}{r})',
            desc="Realizado − orçado. Para despesa, positivo significa gasto acima do orçado.", data_type="money"),
        col("ATINGIMENTO", "Atingimento", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:ID_ORCAMENTO}{r}="",NOT(ISNUMBER({c:VALOR_ORCADO}{r})),{c:VALOR_ORCADO}{r}<=0),"",{c:VALOR_REALIZADO}{r}/{c:VALOR_ORCADO}{r})',
            desc="Realizado ÷ orçado.", data_type="percent",
            cf=[CF(formula='AND({c:TIPO}5="Despesa",ISNUMBER({c:ATINGIMENTO}5),{c:ATINGIMENTO}5>1)', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='AND({c:TIPO}5="Receita",ISNUMBER({c:ATINGIMENTO}5),{c:ATINGIMENTO}5>=1)', fill=GRN_FILL, font_color=GRN_FONT)]),
    ]
    return SheetDef(
        "FIN_ORCAMENTO", "ORÇAMENTO EMPRESARIAL — PREVISTO X REALIZADO", "financeiro",
        "Orçamento mensal por tipo (Receita/Despesa) e categoria. O realizado é calculado a partir dos pedidos faturados, receitas avulsas e despesas avulsas do grupo Despesa.",
        cols, capacity=300, tab_color="111318",
        notes="Para despesa, informe ID_CATEGORIA; o realizado soma FIN_PAGAR_AVULSO do grupo Despesa daquela categoria no mês (situação diferente de Cancelado).",
    )


def finance_sheets() -> list[SheetDef]:
    return [
        sheet_fin_receber(), sheet_fin_receber_avulso(), sheet_fin_recebimentos(),
        sheet_fin_pagar(), sheet_fin_pagar_avulso(), sheet_fin_pagamentos(),
        sheet_fin_mov_caixa(), sheet_fin_transferencias(), sheet_fin_saldos_contas(),
        sheet_fin_orcamento(),
    ]
