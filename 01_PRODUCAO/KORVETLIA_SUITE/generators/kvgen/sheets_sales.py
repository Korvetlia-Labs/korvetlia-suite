"""MÓDULOS 04 e 05 — VENDAS/COMERCIAL e COMPRAS/FORNECEDORES."""
from __future__ import annotations

from .model import SheetDef, Column, col, CF, cf_fk, RED_FILL, RED_FONT, YEL_FILL, YEL_FONT, GRN_FILL, GRN_FONT, BLU_FILL, BLU_FONT
from .sheets_config import vlist, vnum, vpct, vdate
from .validators import doc_valido_formula


# ---------------------------------------------------------------------------
# VEN_PRODUTOS
# ---------------------------------------------------------------------------
def sheet_ven_produtos() -> SheetDef:
    cols = [
        col("CODIGO", "Código (SKU)", kind="input", width=14, fmt="text", required=True, desc="Código único do produto/SKU (ex.: PRD-001).", example="PRD-001", data_type="text"),
        col("DESCRICAO", "Descrição", kind="input", width=34, required=True, desc="Descrição do produto.", data_type="text"),
        col("TIPO_PRODUTO", "Tipo de produto", kind="input", width=15, fmt="text", validation=vlist("TIPO_PRODUTO"), desc="Revenda, matéria-prima, insumo, produto acabado etc.", data_type="text"),
        col("CATEGORIA", "Categoria", kind="input", width=18, desc="Categoria comercial do produto (usada em relatórios e filtros).", data_type="text"),
        col("UNIDADE", "Unidade", kind="input", width=9, fmt="text", validation=vlist("UNIDADE"), required=True, desc="Unidade de medida.", data_type="text"),
        col("CODIGO_BARRAS", "Código de barras", kind="input", width=16, fmt="text", desc="EAN/GTIN ou código interno de barras.", data_type="text"),
        col("PRECO_CUSTO", "Custo unitário (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Custo de aquisição/reposição por unidade.", data_type="money"),
        col("PRECO_VENDA", "Preço de venda (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Preço de venda padrão por unidade.", data_type="money"),
        col("CUSTO_MEDIO", "Custo médio (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:CODIGO}{r}="","",IFERROR(IF(SUMIFS({rng:COM_COMPRAS.QUANTIDADE},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida")>0,SUMIFS({rng:COM_COMPRAS.CUSTO_TOTAL},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida")/SUMIFS({rng:COM_COMPRAS.QUANTIDADE},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida"),{c:PRECO_CUSTO}{r}),{c:PRECO_CUSTO}{r}))',
            desc="Custo médio ponderado das compras recebidas; usa o custo unitário cadastrado quando não há compras recebidas.", data_type="money"),
        col("MARGEM_BRUTA", "Margem bruta", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:PRECO_VENDA}{r})),{c:PRECO_VENDA}{r}<=0),"",({c:PRECO_VENDA}{r}-{c:PRECO_CUSTO}{r})/{c:PRECO_VENDA}{r})',
            desc="(Preço de venda − custo unitário) ÷ preço de venda.", data_type="percent",
            cf=[CF(formula='AND(ISNUMBER({c:MARGEM_BRUTA}5),{c:MARGEM_BRUTA}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("MARKUP", "Markup", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:PRECO_CUSTO}{r})),{c:PRECO_CUSTO}{r}<=0),"",({c:PRECO_VENDA}{r}-{c:PRECO_CUSTO}{r})/{c:PRECO_CUSTO}{r})',
            desc="(Preço de venda − custo unitário) ÷ custo unitário.", data_type="percent"),
        col("ESTOQUE_ATUAL", "Estoque atual", kind="formula", width=12, fmt="qty",
            formula='=IF({c:CODIGO}{r}="","",IFERROR(INDEX({rng:EST_SALDOS.SALDO_ATUAL},MATCH({c:CODIGO}{r},{rng:EST_SALDOS.CODIGO},0)),0))',
            desc="Saldo consolidado calculado em EST_SALDOS (compras recebidas − vendas faturadas ± movimentos ± produção ± inventário).", data_type="number"),
        col("ESTOQUE_MINIMO", "Estoque mínimo", kind="input", width=12, fmt="qty", validation=vnum(0), desc="Quantidade mínima desejada.", data_type="number"),
        col("ESTOQUE_MAXIMO", "Estoque máximo", kind="input", width=12, fmt="qty", validation=vnum(0), desc="Quantidade máxima de armazenagem/referência.", data_type="number"),
        col("ESTOQUE_SEGURANCA", "Estoque de segurança", kind="input", width=13, fmt="qty", validation=vnum(0), desc="Quantidade de proteção contra variações de demanda.", data_type="number"),
        col("LOCALIZACAO", "Localização", kind="input", width=16, desc="Endereço/posição no depósito.", data_type="text"),
        col("ID_FORNECEDOR", "Fornecedor padrão", kind="input", width=13, fmt="text", desc="Fornecedor preferencial do produto.", cf=[cf_fk("ID_FORNECEDOR", "COM_FORNECEDORES", "ID_FORNECEDOR")], data_type="text", relation="COM_FORNECEDORES.ID_FORNECEDOR"),
        col("SITUACAO", "Situação", kind="input", width=11, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=34, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef(
        "VEN_PRODUTOS", "PRODUTOS E SKUs", "vendas",
        "Catálogo de produtos. Preço, custo, margem, markup e custo médio alimentam vendas, estoque, compras e calculadoras. O saldo físico consolidado fica em EST_SALDOS.",
        cols, capacity=600, tab_color="9AA4B2", notes="O custo médio considera compras com situação 'Recebida'. O estoque atual é uma leitura de EST_SALDOS.",
    )


# ---------------------------------------------------------------------------
# VEN_SERVICOS
# ---------------------------------------------------------------------------
def sheet_ven_servicos() -> SheetDef:
    cols = [
        col("CODIGO_SERVICO", "Código do serviço", kind="input", width=14, fmt="text", required=True, desc="Código único do serviço (ex.: SRV-001).", example="SRV-001", data_type="text"),
        col("DESCRICAO", "Descrição", kind="input", width=36, required=True, desc="Descrição do serviço.", data_type="text"),
        col("CATEGORIA", "Categoria", kind="input", width=18, desc="Categoria do serviço.", data_type="text"),
        col("UNIDADE", "Unidade", kind="input", width=10, fmt="text", validation=vlist("UNIDADE"), desc="Unidade de cobrança (HORA, SERVIÇO, MÊS etc.).", data_type="text"),
        col("PRECO_BASE", "Preço base (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Preço de referência do serviço.", data_type="money"),
        col("CUSTO_BASE", "Custo base (R$)", kind="input", width=14, fmt="money", validation=vnum(0), desc="Custo direto estimado do serviço.", data_type="money"),
        col("MARGEM_BRUTA", "Margem bruta", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:CODIGO_SERVICO}{r}="",NOT(ISNUMBER({c:PRECO_BASE}{r})),{c:PRECO_BASE}{r}<=0),"",({c:PRECO_BASE}{r}-{c:CUSTO_BASE}{r})/{c:PRECO_BASE}{r})',
            desc="(Preço base − custo base) ÷ preço base.", data_type="percent",
            cf=[CF(formula='AND(ISNUMBER({c:MARGEM_BRUTA}5),{c:MARGEM_BRUTA}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("MARKUP", "Markup", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:CODIGO_SERVICO}{r}="",NOT(ISNUMBER({c:CUSTO_BASE}{r})),{c:CUSTO_BASE}{r}<=0),"",({c:PRECO_BASE}{r}-{c:CUSTO_BASE}{r})/{c:CUSTO_BASE}{r})',
            desc="(Preço base − custo base) ÷ custo base.", data_type="percent"),
        col("DURACAO_ESTIMADA_H", "Duração estimada (h)", kind="input", width=12, fmt="hours", validation=vnum(0), desc="Tempo estimado de execução em horas.", data_type="number"),
        col("SITUACAO", "Situação", kind="input", width=11, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=34, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef(
        "VEN_SERVICOS", "SERVIÇOS", "vendas",
        "Catálogo de serviços com preço base, custo, margem, markup e duração estimada. Usado em pedidos, ordens de serviço e calculadoras.",
        cols, capacity=300, tab_color="9AA4B2",
    )


# ---------------------------------------------------------------------------
# VEN_ORCAMENTOS
# ---------------------------------------------------------------------------
def sheet_ven_orcamentos() -> SheetDef:
    cols = [
        col("ID_ORCAMENTO", "ID Orçamento", kind="input", width=14, fmt="text", required=True, desc="Identificador único do orçamento/proposta (ex.: ORC-0001).", example="ORC-0001", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de emissão.", data_type="date"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=13, fmt="text", desc="Cliente do orçamento (opcional para lead).", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("ID_LEAD", "ID Lead", kind="input", width=12, fmt="text", desc="Lead relacionado (opcional).", cf=[cf_fk("ID_LEAD", "CRM_LEADS", "ID_LEAD")], data_type="text", relation="CRM_LEADS.ID_LEAD"),
        col("DESCRICAO", "Descrição / escopo", kind="input", width=38, required=True, desc="Resumo do que está sendo orado.", data_type="text"),
        col("VALOR_PROPOSTO", "Valor proposto (R$)", kind="input", width=15, fmt="money", validation=vnum(0), required=True, desc="Valor total da proposta.", data_type="money"),
        col("CUSTO_ESTIMADO", "Custo estimado (R$)", kind="input", width=14, fmt="money", validation=vnum(0), desc="Custo estimado para executar a proposta.", data_type="money"),
        col("VALIDADE", "Validade", kind="input", width=12, fmt="date", validation=vdate(), desc="Data limite de validade da proposta.", data_type="date"),
        col("STATUS", "Situação", kind="input", width=13, fmt="text", validation=vlist("STATUS_ORCAMENTO"), required=True, desc="Situação do orçamento.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Aprovado"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Recusado",{c:STATUS}5="Expirado",{c:STATUS}5="Cancelado")', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:STATUS}5="Enviado"', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("VENDEDOR", "Vendedor / responsável", kind="input", width=18, desc="Responsável comercial.", data_type="text"),
        col("CAMPANHA", "ID Campanha", kind="input", width=13, fmt="text", desc="Campanha relacionada (opcional).", cf=[cf_fk("CAMPANHA", "MKT_CAMPANHAS", "ID_CAMPANHA")], data_type="text", relation="MKT_CAMPANHAS.ID_CAMPANHA"),
        col("ID_PEDIDO_GERADO", "Pedido gerado", kind="input", width=13, fmt="text", desc="Pedido convertido a partir do orçamento (opcional).", cf=[cf_fk("ID_PEDIDO_GERADO", "VEN_PEDIDOS", "ID_PEDIDO")], data_type="text", relation="VEN_PEDIDOS.ID_PEDIDO"),
        col("MARGEM_ESTIMADA", "Margem estimada", kind="formula", width=12, fmt="pct",
            formula='=IF(OR({c:ID_ORCAMENTO}{r}="",NOT(ISNUMBER({c:VALOR_PROPOSTO}{r})),{c:VALOR_PROPOSTO}{r}<=0),"",({c:VALOR_PROPOSTO}{r}-{c:CUSTO_ESTIMADO}{r})/{c:VALOR_PROPOSTO}{r})',
            desc="(Valor proposto − custo estimado) ÷ valor proposto.", data_type="percent",
            cf=[CF(formula='AND(ISNUMBER({c:MARGEM_ESTIMADA}5),{c:MARGEM_ESTIMADA}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("PROBABILIDADE", "Probabilidade", kind="formula", width=11, fmt="pct",
            formula='=IF({c:ID_ORCAMENTO}{r}="","",IF({c:STATUS}{r}="Aprovado",1,IF({c:STATUS}{r}="Enviado",0.5,IF({c:STATUS}{r}="Rascunho",0.1,0))))',
            desc="Peso gerencial por situação: Aprovado 100%, Enviado 50%, Rascunho 10%, demais 0%.", data_type="percent"),
        col("VALOR_PONDERADO", "Valor ponderado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_ORCAMENTO}{r}="","",IFERROR({c:VALOR_PROPOSTO}{r}*{c:PROBABILIDADE}{r},0))',
            desc="Valor proposto × probabilidade.", data_type="money"),
        col("DIAS_VALIDADE", "Dias até a validade", kind="formula", width=11, fmt="int",
            formula='=IF(OR({c:ID_ORCAMENTO}{r}="",NOT(ISNUMBER({c:VALIDADE}{r}))),"",{c:VALIDADE}{r}-DATA_REFERENCIA)',
            desc="Validade − data de referência (negativo se vencido).", data_type="number"),
        col("SITUACAO_VALIDADE", "Situação da validade", kind="formula", width=13, fmt="text",
            formula='=IF({c:ID_ORCAMENTO}{r}="","",IF(OR({c:STATUS}{r}="Aprovado"),"Aprovado",IF(OR({c:STATUS}{r}="Recusado",{c:STATUS}{r}="Cancelado"),{c:STATUS}{r},IF(AND(ISNUMBER({c:VALIDADE}{r}),{c:VALIDADE}{r}<DATA_REFERENCIA),"Expirado",IF({c:STATUS}{r}="Enviado","Vigente","Rascunho")))))',
            desc="Leitura da validade considerando a situação do orçamento.", data_type="text",
            cf=[CF(formula='OR({c:SITUACAO_VALIDADE}5="Expirado",{c:SITUACAO_VALIDADE}5="Recusado",{c:SITUACAO_VALIDADE}5="Cancelado")', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='{c:SITUACAO_VALIDADE}5="Aprovado"', fill=GRN_FILL, font_color=GRN_FONT)]),
        col("OBSERVACOES", "Observações", kind="input", width=34, desc="Condições, premissas e histórico.", data_type="text"),
    ]
    return SheetDef(
        "VEN_ORCAMENTOS", "ORÇAMENTOS E PROPOSTAS", "vendas",
        "Orçamentos e propostas comerciais. A conversão em pedido é registrada em ID_PEDIDO_GERADO; os dashboards calculam taxa de conversão e valor ponderado.",
        cols, capacity=600, tab_color="9AA4B2",
    )


# ---------------------------------------------------------------------------
# VEN_PEDIDOS (cabeçalho)
# ---------------------------------------------------------------------------
def sheet_ven_pedidos() -> SheetDef:
    cols = [
        col("ID_PEDIDO", "ID Pedido", kind="input", width=14, fmt="text", required=True, desc="Identificador único do pedido (ex.: PED-0001).", example="PED-0001", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data do pedido.", data_type="date"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=13, fmt="text", required=True, desc="Cliente do pedido.", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("ID_ORCAMENTO", "ID Orçamento", kind="input", width=13, fmt="text", desc="Orçamento de origem (opcional).", cf=[cf_fk("ID_ORCAMENTO", "VEN_ORCAMENTOS", "ID_ORCAMENTO")], data_type="text", relation="VEN_ORCAMENTOS.ID_ORCAMENTO"),
        col("ID_EMPRESA", "ID Empresa", kind="input", width=12, fmt="text", desc="Empresa emissora (opcional; usado em filtros).", cf=[cf_fk("ID_EMPRESA", "00_EMPRESAS", "ID_EMPRESA")], data_type="text", relation="00_EMPRESAS.ID_EMPRESA"),
        col("ID_FILIAL", "ID Filial", kind="input", width=12, fmt="text", desc="Filial do pedido (opcional).", cf=[cf_fk("ID_FILIAL", "00_FILIAIS", "ID_FILIAL")], data_type="text", relation="00_FILIAIS.ID_FILIAL"),
        col("ID_CENTRO_CUSTO", "ID Centro de custo", kind="input", width=13, fmt="text", desc="Centro de custo para resultado gerencial.", cf=[cf_fk("ID_CENTRO_CUSTO", "00_CENTROS_CUSTO", "ID_CENTRO_CUSTO")], data_type="text", relation="00_CENTROS_CUSTO.ID_CENTRO_CUSTO"),
        col("VENDEDOR", "Vendedor / responsável", kind="input", width=18, desc="Vendedor responsável pela venda.", data_type="text"),
        col("CAMPANHA", "ID Campanha", kind="input", width=13, fmt="text", desc="Campanha atribuída à receita (opcional).", cf=[cf_fk("CAMPANHA", "MKT_CAMPANHAS", "ID_CAMPANHA")], data_type="text", relation="MKT_CAMPANHAS.ID_CAMPANHA"),
        col("CONDICAO_PAGAMENTO", "Condição de pagamento", kind="input", width=16, fmt="text", validation=vlist("CONDICAO_PAGAMENTO"), desc="Condição comercial.", data_type="text"),
        col("FORMA_PAGAMENTO", "Forma de pagamento", kind="input", width=16, fmt="text", validation=vlist("FORMA_PAGAMENTO"), desc="Meio de pagamento previsto.", data_type="text"),
        col("PARCELAS", "Parcelas", kind="input", width=9, fmt="int", validation=vnum(1, 12, integer=True), desc="Número de parcelas do recebimento (1 a 12). Gera as parcelas automáticas em FIN_RECEBER.", data_type="number"),
        col("PRIMEIRO_VENCIMENTO", "1º vencimento", kind="input", width=13, fmt="date", validation=vdate(), desc="Vencimento da primeira parcela.", data_type="date"),
        col("STATUS", "Situação", kind="input", width=16, fmt="text", validation=vlist("STATUS_PEDIDO"), required=True, desc="Situação do pedido. 'Faturado' e 'Entregue' geram receita, recebíveis e saída de estoque.", data_type="text",
            cf=[CF(formula='OR({c:STATUS}5="Faturado",{c:STATUS}5="Entregue")', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Cancelado",{c:STATUS}5="Devolvido")', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='OR({c:STATUS}5="Aguardando aprovação",{c:STATUS}5="Em separação")', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DESCONTO_EXTRA", "Desconto extra (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Desconto concedido no total do pedido, além dos descontos por item.", data_type="money"),
        col("COMISSAO_PERC", "Comissão (%)", kind="input", width=11, fmt="pct", validation=vpct(True), desc="Percentual de comissão específico do pedido. Se vazio, usa CFG_COMISSAO.", data_type="percent"),
        col("OBSERVACOES", "Observações", kind="input", width=32, desc="Informações complementares.", data_type="text"),
        col("FATURADO", "Faturado?", kind="formula", width=10, fmt="text",
            formula='=IF({c:ID_PEDIDO}{r}="","",IF(OR({c:STATUS}{r}="Faturado",{c:STATUS}{r}="Entregue"),"Sim","Não"))',
            desc="Sim para pedidos com situação Faturado ou Entregue (reconhecimento gerencial de receita).", data_type="text"),
        col("ANO", "Ano", kind="formula", width=7, fmt="int",
            formula='=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",YEAR({c:DATA}{r}))', desc="Ano do pedido.", data_type="number"),
        col("MES", "Mês", kind="formula", width=6, fmt="int",
            formula='=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",MONTH({c:DATA}{r}))', desc="Mês do pedido (1 a 12).", data_type="number"),
        col("QTD_ITENS", "Qtd. itens", kind="formula", width=8, fmt="int",
            formula='=IF({c:ID_PEDIDO}{r}="","",COUNTIFS({rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))',
            desc="Quantidade de linhas de item vinculadas ao pedido.", data_type="number"),
        col("VALOR_BRUTO", "Valor bruto (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_PEDIDO}{r}="","",SUMIFS({rng:VEN_ITENS.BRUTO},{rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))',
            desc="Soma de quantidade × preço unitário dos itens, antes de descontos.", data_type="money"),
        col("DESCONTOS_ITENS", "Descontos itens (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_PEDIDO}{r}="","",SUMIFS({rng:VEN_ITENS.DESCONTO},{rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))',
            desc="Soma dos descontos informados nos itens.", data_type="money"),
        col("RECEITA_LIQUIDA", "Receita líquida (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_PEDIDO}{r}="","",MAX(0,{c:VALOR_BRUTO}{r}-{c:DESCONTOS_ITENS}{r}-IF(ISNUMBER({c:DESCONTO_EXTRA}{r}),{c:DESCONTO_EXTRA}{r},0)))',
            desc="Valor bruto − descontos dos itens − desconto extra do pedido.", data_type="money"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_PEDIDO}{r}="","",SUMIFS({rng:VEN_ITENS.CUSTO_TOTAL},{rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))',
            desc="Soma do custo dos itens (produto: custo médio; serviço: custo base).", data_type="money"),
        col("LUCRO_BRUTO", "Lucro bruto (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_PEDIDO}{r}="","",{c:RECEITA_LIQUIDA}{r}-{c:CUSTO_TOTAL}{r})',
            desc="Receita líquida − custo total.", data_type="money",
            cf=[CF(formula='AND(ISNUMBER({c:LUCRO_BRUTO}5),{c:LUCRO_BRUTO}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("MARGEM_BRUTA", "Margem bruta", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:RECEITA_LIQUIDA}{r})),{c:RECEITA_LIQUIDA}{r}<=0),"",{c:LUCRO_BRUTO}{r}/{c:RECEITA_LIQUIDA}{r})',
            desc="Lucro bruto ÷ receita líquida.", data_type="percent"),
        col("COMISSAO_VALOR", "Comissão (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_PEDIDO}{r}="","",{c:RECEITA_LIQUIDA}{r}*IF(ISNUMBER({c:COMISSAO_PERC}{r}),{c:COMISSAO_PERC}{r},CFG_COMISSAO))',
            desc="Receita líquida × comissão do pedido (ou CFG_COMISSAO).", data_type="money"),
        col("RESULTADO_APOS_COMISSAO", "Resultado após comissão (R$)", kind="formula", width=16, fmt="money",
            formula='=IF({c:ID_PEDIDO}{r}="","",{c:LUCRO_BRUTO}{r}-{c:COMISSAO_VALOR}{r})',
            desc="Lucro bruto − comissão.", data_type="money"),
        col("DIAS_PARA_VENCER", "Dias p/ 1º vencimento", kind="formula", width=11, fmt="int",
            formula='=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:PRIMEIRO_VENCIMENTO}{r}))),"",{c:PRIMEIRO_VENCIMENTO}{r}-DATA_REFERENCIA)',
            desc="Primeiro vencimento − data de referência.", data_type="number"),
    ]
    return SheetDef(
        "VEN_PEDIDOS", "PEDIDOS DE VENDA — CABEÇALHO", "vendas",
        "Cabeçalho dos pedidos. Os valores são calculados a partir de VEN_ITENS. Pedidos faturados/entregues geram parcelas em FIN_RECEBER e saída de estoque; itens de serviço não movimentam estoque.",
        cols, capacity=500, tab_color="9AA4B2",
        notes="Cadastre primeiro o cabeçalho e depois os itens em VEN_ITENS usando o mesmo ID_PEDIDO. Parcelas: 1 a 12.",
    )


# ---------------------------------------------------------------------------
# VEN_ITENS
# ---------------------------------------------------------------------------
def sheet_ven_itens() -> SheetDef:
    cols = [
        col("ID_ITEM", "ID Item", kind="input", width=12, fmt="text", required=True, desc="Identificador único da linha do item (ex.: IT-000001).", example="IT-000001", data_type="text"),
        col("ID_PEDIDO", "ID Pedido", kind="input", width=13, fmt="text", required=True, desc="Pedido ao qual o item pertence.", cf=[cf_fk("ID_PEDIDO", "VEN_PEDIDOS", "ID_PEDIDO")], data_type="text", relation="VEN_PEDIDOS.ID_PEDIDO"),
        col("TIPO_ITEM", "Tipo de item", kind="input", width=12, fmt="text", validation=vlist("TIPO_ITEM"), required=True, desc="Produto (baixa estoque) ou Serviço (não movimenta estoque).", data_type="text"),
        col("CODIGO_ITEM", "Código do produto/serviço", kind="input", width=15, fmt="text", required=True, desc="Código em VEN_PRODUTOS (se Produto) ou VEN_SERVICOS (se Serviço).", data_type="text",
            cf=[CF(formula='AND({c:TIPO_ITEM}5="Produto",{c:CODIGO_ITEM}5<>"",COUNTIF({rng:VEN_PRODUTOS.CODIGO},{c:CODIGO_ITEM}5)=0)', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True),
                CF(formula='AND({c:TIPO_ITEM}5="Serviço",{c:CODIGO_ITEM}5<>"",COUNTIF({rng:VEN_SERVICOS.CODIGO_SERVICO},{c:CODIGO_ITEM}5)=0)', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("DESCRICAO", "Descrição", kind="formula", width=32, fmt="text",
            formula='=IF({c:ID_ITEM}{r}="","",IF({c:TIPO_ITEM}{r}="Produto",IFERROR(INDEX({rng:VEN_PRODUTOS.DESCRICAO},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_PRODUTOS.CODIGO},0)),"PRODUTO NÃO ENCONTRADO"),IF({c:TIPO_ITEM}{r}="Serviço",IFERROR(INDEX({rng:VEN_SERVICOS.DESCRICAO},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_SERVICOS.CODIGO_SERVICO},0)),"SERVIÇO NÃO ENCONTRADO"),"")))',
            desc="Descrição obtida automaticamente do cadastro de produto ou serviço.", data_type="text",
            cf=[CF(formula='ISNUMBER(SEARCH("NÃO ENCONTRADO",{c:DESCRICAO}5))', fill=RED_FILL, font_color=RED_FONT)]),
        col("QUANTIDADE", "Quantidade", kind="input", width=10, fmt="qty", validation=vnum(0.0001), required=True, desc="Quantidade vendida.", data_type="number"),
        col("PRECO_UNITARIO", "Preço unitário (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Preço unitário praticado no item.", data_type="money"),
        col("DESCONTO", "Desconto item (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Desconto em valor absoluto neste item.", data_type="money"),
        col("BRUTO", "Bruto (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_ITEM}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:PRECO_UNITARIO}{r},0))',
            desc="Quantidade × preço unitário.", data_type="money"),
        col("SUBTOTAL", "Subtotal (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_ITEM}{r}="","",MAX(0,{c:BRUTO}{r}-IF(ISNUMBER({c:DESCONTO}{r}),{c:DESCONTO}{r},0)))',
            desc="Bruto − desconto do item.", data_type="money"),
        col("CUSTO_UNITARIO", "Custo unitário (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_ITEM}{r}="","",IF({c:TIPO_ITEM}{r}="Produto",IFERROR(INDEX({rng:VEN_PRODUTOS.CUSTO_MEDIO},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_PRODUTOS.CODIGO},0)),0),IF({c:TIPO_ITEM}{r}="Serviço",IFERROR(INDEX({rng:VEN_SERVICOS.CUSTO_BASE},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_SERVICOS.CODIGO_SERVICO},0)),0),0)))',
            desc="Custo unitário do produto (custo médio) ou do serviço (custo base).", data_type="money"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_ITEM}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:CUSTO_UNITARIO}{r},0))',
            desc="Quantidade × custo unitário.", data_type="money"),
        col("LUCRO", "Lucro (R$)", kind="formula", width=13, fmt="money",
            formula='=IF({c:ID_ITEM}{r}="","",{c:SUBTOTAL}{r}-{c:CUSTO_TOTAL}{r})',
            desc="Subtotal − custo total.", data_type="money",
            cf=[CF(formula='AND(ISNUMBER({c:LUCRO}5),{c:LUCRO}5<0)', fill=RED_FILL, font_color=RED_FONT)]),
        col("MARGEM", "Margem", kind="formula", width=10, fmt="pct",
            formula='=IF(OR({c:ID_ITEM}{r}="",NOT(ISNUMBER({c:SUBTOTAL}{r})),{c:SUBTOTAL}{r}<=0),"",{c:LUCRO}{r}/{c:SUBTOTAL}{r})',
            desc="Lucro ÷ subtotal.", data_type="percent"),
        col("CATEGORIA_ITEM", "Categoria do item", kind="formula", width=16,
            formula='=IF({c:ID_ITEM}{r}="","",IF({c:TIPO_ITEM}{r}="Produto",IFERROR(INDEX({rng:VEN_PRODUTOS.CATEGORIA},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_PRODUTOS.CODIGO},0)),""),IF({c:TIPO_ITEM}{r}="Serviço",IFERROR(INDEX({rng:VEN_SERVICOS.CATEGORIA},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_SERVICOS.CODIGO_SERVICO},0)),""),"")))',
            desc="Categoria do produto/serviço obtida do cadastro.", data_type="text"),
        col("DATA_PEDIDO", "Data do pedido", kind="formula", width=12, fmt="date",
            formula='=IF({c:ID_PEDIDO}{r}="","",IFERROR(IF(INDEX({rng:VEN_PEDIDOS.DATA},MATCH({c:ID_PEDIDO}{r},{rng:VEN_PEDIDOS.ID_PEDIDO},0))="","",INDEX({rng:VEN_PEDIDOS.DATA},MATCH({c:ID_PEDIDO}{r},{rng:VEN_PEDIDOS.ID_PEDIDO},0))),""))',
            desc="Data do pedido (lookup em VEN_PEDIDOS) usada nos relatórios por período.", data_type="date"),
        col("STATUS_PEDIDO", "Situação do pedido", kind="formula", width=14,
            formula='=IF({c:ID_PEDIDO}{r}="","",IFERROR(INDEX({rng:VEN_PEDIDOS.STATUS},MATCH({c:ID_PEDIDO}{r},{rng:VEN_PEDIDOS.ID_PEDIDO},0)),""))',
            desc="Situação do pedido (lookup).", data_type="text"),
        col("FATURADO", "Faturado?", kind="formula", width=10, fmt="text",
            formula='=IF({c:STATUS_PEDIDO}{r}="","",IF(OR({c:STATUS_PEDIDO}{r}="Faturado",{c:STATUS_PEDIDO}{r}="Entregue"),"Sim","Não"))',
            desc="Sim quando o pedido está Faturado ou Entregue.", data_type="text"),
    ]
    return SheetDef(
        "VEN_ITENS", "PEDIDOS DE VENDA — ITENS", "vendas",
        "Itens dos pedidos. Produtos baixam estoque (quando o pedido está faturado/entregue); serviços não movimentam estoque. Custo, lucro e margem são calculados por item.",
        cols, capacity=1500, tab_color="9AA4B2",
        notes="Cada linha é um item. Produtos: o código deve existir em VEN_PRODUTOS. Serviços: o código deve existir em VEN_SERVICOS.",
    )


# ---------------------------------------------------------------------------
# VEN_METAS
# ---------------------------------------------------------------------------
def sheet_ven_metas() -> SheetDef:
    cols = [
        col("ID_META", "ID Meta", kind="input", width=12, fmt="text", required=True, desc="Identificador único da meta (ex.: MT-001).", data_type="text"),
        col("ANO", "Ano", kind="input", width=8, fmt="int", validation=vnum(2000, 2099, integer=True), required=True, desc="Ano da meta.", data_type="number"),
        col("MES", "Mês (1-12)", kind="input", width=8, fmt="int", validation=vnum(1, 12, integer=True), required=True, desc="Mês da meta.", data_type="number"),
        col("VENDEDOR", "Vendedor", kind="input", width=20, required=True, desc="Nome do vendedor exatamente como informado em VEN_PEDIDOS.", data_type="text"),
        col("META_FATURAMENTO", "Meta de faturamento (R$)", kind="input", width=16, fmt="money", validation=vnum(0), required=True, desc="Meta de receita líquida no mês.", data_type="money"),
        col("REALIZADO", "Realizado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_META}{r}="","",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.ANO},{c:ANO}{r},{rng:VEN_PEDIDOS.MES},{c:MES}{r},{rng:VEN_PEDIDOS.VENDEDOR},{c:VENDEDOR}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))',
            desc="Receita líquida realizada pelo vendedor no ano/mês.", data_type="money"),
        col("ATINGIMENTO", "Atingimento", kind="formula", width=11, fmt="pct",
            formula='=IF(OR({c:ID_META}{r}="",NOT(ISNUMBER({c:META_FATURAMENTO}{r})),{c:META_FATURAMENTO}{r}<=0),"",{c:REALIZADO}{r}/{c:META_FATURAMENTO}{r})',
            desc="Realizado ÷ meta.", data_type="percent",
            cf=[CF(formula='AND(ISNUMBER({c:ATINGIMENTO}5),{c:ATINGIMENTO}5>=1)', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='AND(ISNUMBER({c:ATINGIMENTO}5),{c:ATINGIMENTO}5<0.7)', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("FALTA", "Falta para a meta (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_META}{r}="","",IFERROR({c:META_FATURAMENTO}{r}-{c:REALIZADO}{r},0))',
            desc="Meta − realizado (negativo quando superada).", data_type="money"),
        col("OBSERVACOES", "Observações", kind="input", width=30, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("VEN_METAS", "METAS COMERCIAIS", "vendas", "Metas mensais por vendedor. O realizado é calculado automaticamente a partir dos pedidos faturados/entregues.", cols, capacity=120, tab_color="9AA4B2")


# ---------------------------------------------------------------------------
# COM_FORNECEDORES
# ---------------------------------------------------------------------------
def sheet_com_fornecedores() -> SheetDef:
    cols = [
        col("ID_FORNECEDOR", "ID Fornecedor", kind="input", width=14, fmt="text", required=True, desc="Identificador único do fornecedor (ex.: FOR-001).", example="FOR-001", data_type="text"),
        col("RAZAO_SOCIAL", "Razão social", kind="input", width=30, required=True, desc="Razão social do fornecedor.", data_type="text"),
        col("NOME_FANTASIA", "Nome fantasia", kind="input", width=22, desc="Nome comercial.", data_type="text"),
        col("CNPJ", "CNPJ/CPF (só números)", kind="input", width=18, fmt="text", desc="14 dígitos (CNPJ) ou 11 (CPF), sem pontuação.", data_type="text"),
        col("DOC_VALIDO", "Documento válido?", kind="formula", width=13, fmt="text",
            formula=doc_valido_formula("{c:CNPJ}{r}"), desc="Validação automática de CPF/CNPJ.", data_type="text",
            cf=[CF(formula='{c:DOC_VALIDO}5="Inválido"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("INSCRICAO_ESTADUAL", "Inscrição estadual", kind="input", width=16, fmt="text", desc="IE ou ISENTO.", data_type="text"),
        col("EMAIL", "E-mail", kind="input", width=26, desc="E-mail principal.", data_type="text"),
        col("TELEFONE", "Telefone", kind="input", width=16, fmt="text", desc="Telefone com DDD.", data_type="text"),
        col("CONTATO", "Contato", kind="input", width=20, desc="Pessoa de contato.", data_type="text"),
        col("ENDERECO", "Endereço", kind="input", width=30, desc="Endereço completo.", data_type="text"),
        col("CIDADE", "Cidade", kind="input", width=18, desc="Cidade.", data_type="text"),
        col("UF", "UF", kind="input", width=7, fmt="text", validation=vlist("UF"), desc="Estado.", data_type="text"),
        col("CATEGORIA", "Categoria de fornecimento", kind="input", width=20, desc="Categoria/segmento do fornecedor.", data_type="text"),
        col("FORMA_PAGTO_PADRAO", "Forma de pagamento padrão", kind="input", width=17, fmt="text", validation=vlist("FORMA_PAGAMENTO"), desc="Forma de pagamento habitual.", data_type="text"),
        col("PRAZO_PAGTO_DIAS", "Prazo padrão (dias)", kind="input", width=11, fmt="int", validation=vnum(0, 365, integer=True), desc="Prazo negociado em dias.", data_type="number"),
        col("AVALIACAO", "Avaliação (1-5)", kind="input", width=11, fmt="int", validation=vnum(1, 5, integer=True), desc="Avaliação gerencial do fornecedor.", data_type="number"),
        col("SITUACAO", "Situação", kind="input", width=11, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("QTD_COMPRAS", "Qtd. compras", kind="formula", width=10, fmt="int",
            formula='=IF({c:ID_FORNECEDOR}{r}="","",COUNTIFS({rng:COM_COMPRAS.ID_FORNECEDOR},{c:ID_FORNECEDOR}{r},{rng:COM_COMPRAS.STATUS},"Recebida"))',
            desc="Quantidade de compras recebidas do fornecedor.", data_type="number"),
        col("TOTAL_COMPRADO", "Total comprado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_FORNECEDOR}{r}="","",SUMIFS({rng:COM_COMPRAS.CUSTO_TOTAL},{rng:COM_COMPRAS.ID_FORNECEDOR},{c:ID_FORNECEDOR}{r},{rng:COM_COMPRAS.STATUS},"Recebida"))',
            desc="Custo total das compras recebidas do fornecedor.", data_type="money"),
        col("ULTIMA_COMPRA", "Última compra", kind="formula", width=12, fmt="date",
            formula='=IF({c:ID_FORNECEDOR}{r}="","",IF(SUMPRODUCT(MAX(({rng:COM_COMPRAS.ID_FORNECEDOR}={c:ID_FORNECEDOR}{r})*({rng:COM_COMPRAS.STATUS}="Recebida")*({rng:COM_COMPRAS.DATA_PEDIDO})))=0,"",SUMPRODUCT(MAX(({rng:COM_COMPRAS.ID_FORNECEDOR}={c:ID_FORNECEDOR}{r})*({rng:COM_COMPRAS.STATUS}="Recebida")*({rng:COM_COMPRAS.DATA_PEDIDO})))))',
            desc="Data da última compra recebida.", data_type="date"),
        col("PRAZO_MEDIO_ENTREGA", "Prazo médio de entrega (dias)", kind="formula", width=13, fmt="int",
            formula='=IF({c:ID_FORNECEDOR}{r}="","",IFERROR(AVERAGEIFS({rng:COM_COMPRAS.DIAS_ENTREGA},{rng:COM_COMPRAS.ID_FORNECEDOR},{c:ID_FORNECEDOR}{r},{rng:COM_COMPRAS.STATUS},"Recebida"),""))',
            desc="Média de dias entre o pedido e o recebimento das compras recebidas.", data_type="number"),
        col("OBSERVACOES", "Observações", kind="input", width=34, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("COM_FORNECEDORES", "FORNECEDORES", "compras",
                    "Cadastro de fornecedores com histórico de compras, última compra e prazo médio de entrega calculados a partir de COM_COMPRAS.", cols, capacity=300, tab_color="3C434F")


# ---------------------------------------------------------------------------
# COM_COTACOES
# ---------------------------------------------------------------------------
def sheet_com_cotacoes() -> SheetDef:
    cols = [
        col("ID_COTACAO", "ID Cotação", kind="input", width=13, fmt="text", required=True, desc="Identificador único da cotação (ex.: COT-0001).", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data da cotação.", data_type="date"),
        col("ID_COMPRA", "ID Compra", kind="input", width=13, fmt="text", desc="Compra relacionada (opcional).", cf=[cf_fk("ID_COMPRA", "COM_COMPRAS", "ID_COMPRA")], data_type="text", relation="COM_COMPRAS.ID_COMPRA"),
        col("ID_FORNECEDOR", "ID Fornecedor", kind="input", width=14, fmt="text", required=True, desc="Fornecedor cotado.", cf=[cf_fk("ID_FORNECEDOR", "COM_FORNECEDORES", "ID_FORNECEDOR")], data_type="text", relation="COM_FORNECEDORES.ID_FORNECEDOR"),
        col("CODIGO_PRODUTO", "Código do produto", kind="input", width=14, fmt="text", required=True, desc="Produto cotado (código em VEN_PRODUTOS).", cf=[cf_fk("CODIGO_PRODUTO", "VEN_PRODUTOS", "CODIGO")], data_type="text", relation="VEN_PRODUTOS.CODIGO"),
        col("DESCRICAO", "Descrição", kind="formula", width=28,
            formula='=IF({c:ID_COTACAO}{r}="","",IFERROR(INDEX({rng:VEN_PRODUTOS.DESCRICAO},MATCH({c:CODIGO_PRODUTO}{r},{rng:VEN_PRODUTOS.CODIGO},0)),"PRODUTO NÃO ENCONTRADO"))',
            desc="Descrição do produto (lookup).", data_type="text",
            cf=[CF(formula='ISNUMBER(SEARCH("NÃO ENCONTRADO",{c:DESCRICAO}5))', fill=RED_FILL, font_color=RED_FONT)]),
        col("QUANTIDADE", "Quantidade", kind="input", width=10, fmt="qty", validation=vnum(0.0001), required=True, desc="Quantidade cotada.", data_type="number"),
        col("PRECO_UNITARIO", "Preço unitário (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Preço unitário ofertado.", data_type="money"),
        col("TOTAL", "Total (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_COTACAO}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:PRECO_UNITARIO}{r},0))', desc="Quantidade × preço unitário.", data_type="money"),
        col("PRAZO_ENTREGA_DIAS", "Prazo de entrega (dias)", kind="input", width=11, fmt="int", validation=vnum(0, 3650, integer=True), desc="Prazo ofertado em dias.", data_type="number"),
        col("DATA_PREVISTA_ENTREGA", "Previsão de entrega", kind="formula", width=12, fmt="date",
            formula='=IF(OR({c:ID_COTACAO}{r}="",NOT(ISNUMBER({c:DATA}{r})),NOT(ISNUMBER({c:PRAZO_ENTREGA_DIAS}{r}))),"",{c:DATA}{r}+{c:PRAZO_ENTREGA_DIAS}{r})',
            desc="Data da cotação + prazo de entrega.", data_type="date"),
        col("CONDICAO_PAGAMENTO", "Condição de pagamento", kind="input", width=16, fmt="text", validation=vlist("CONDICAO_PAGAMENTO"), desc="Condição ofertada.", data_type="text"),
        col("STATUS", "Situação", kind="input", width=12, fmt="text", validation=vlist("STATUS_COTACAO"), required=True, desc="Situação da cotação.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Aprovada"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Recusada",{c:STATUS}5="Expirada")', fill=RED_FILL, font_color=RED_FONT)]),
        col("OBSERVACOES", "Observações", kind="input", width=32, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("COM_COTACOES", "COTAÇÕES DE COMPRA", "compras",
                    "Cotações de fornecedores para comparação de preços, prazos e condições por produto. A aprovação pode originar uma compra em COM_COMPRAS.", cols, capacity=1000, tab_color="3C434F")


# ---------------------------------------------------------------------------
# COM_COMPRAS
# ---------------------------------------------------------------------------
def sheet_com_compras() -> SheetDef:
    cols = [
        col("ID_COMPRA", "ID Compra", kind="input", width=14, fmt="text", required=True, desc="Identificador único da compra/ordem de compra (ex.: CMP-0001). Cada linha representa uma compra de um produto.", example="CMP-0001", data_type="text"),
        col("DATA_PEDIDO", "Data do pedido", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de emissão da compra.", data_type="date"),
        col("ID_FORNECEDOR", "ID Fornecedor", kind="input", width=14, fmt="text", required=True, desc="Fornecedor da compra.", cf=[cf_fk("ID_FORNECEDOR", "COM_FORNECEDORES", "ID_FORNECEDOR")], data_type="text", relation="COM_FORNECEDORES.ID_FORNECEDOR"),
        col("CODIGO_PRODUTO", "Código do produto", kind="input", width=14, fmt="text", required=True, desc="Produto comprado (código em VEN_PRODUTOS).", cf=[cf_fk("CODIGO_PRODUTO", "VEN_PRODUTOS", "CODIGO")], data_type="text", relation="VEN_PRODUTOS.CODIGO"),
        col("DESCRICAO", "Descrição", kind="formula", width=28,
            formula='=IF({c:ID_COMPRA}{r}="","",IFERROR(INDEX({rng:VEN_PRODUTOS.DESCRICAO},MATCH({c:CODIGO_PRODUTO}{r},{rng:VEN_PRODUTOS.CODIGO},0)),"PRODUTO NÃO ENCONTRADO"))',
            desc="Descrição do produto (lookup).", data_type="text",
            cf=[CF(formula='ISNUMBER(SEARCH("NÃO ENCONTRADO",{c:DESCRICAO}5))', fill=RED_FILL, font_color=RED_FONT)]),
        col("QUANTIDADE", "Quantidade", kind="input", width=10, fmt="qty", validation=vnum(0.0001), required=True, desc="Quantidade comprada.", data_type="number"),
        col("PRECO_UNITARIO", "Preço unitário (R$)", kind="input", width=14, fmt="money", validation=vnum(0), required=True, desc="Preço unitário de compra.", data_type="money"),
        col("FRETE", "Frete (R$)", kind="input", width=11, fmt="money", validation=vnum(0), desc="Frete atribuído à compra.", data_type="money"),
        col("OUTRAS_DESPESAS", "Outras despesas (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Despesas acessórias (seguro, taxas etc.).", data_type="money"),
        col("TOTAL", "Total produtos (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_COMPRA}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:PRECO_UNITARIO}{r},0))', desc="Quantidade × preço unitário.", data_type="money"),
        col("CUSTO_TOTAL", "Custo total (R$)", kind="formula", width=14, fmt="money",
            formula='=IF({c:ID_COMPRA}{r}="","",{c:TOTAL}{r}+IF(ISNUMBER({c:FRETE}{r}),{c:FRETE}{r},0)+IF(ISNUMBER({c:OUTRAS_DESPESAS}{r}),{c:OUTRAS_DESPESAS}{r},0))',
            desc="Total dos produtos + frete + outras despesas (base do custo médio e das parcelas).", data_type="money"),
        col("ID_CATEGORIA", "ID Categoria financeira", kind="input", width=14, fmt="text", desc="Categoria financeira da compra (opcional).", cf=[cf_fk("ID_CATEGORIA", "00_CATEGORIAS", "ID_CATEGORIA")], data_type="text", relation="00_CATEGORIAS.ID_CATEGORIA"),
        col("ID_CENTRO_CUSTO", "ID Centro de custo", kind="input", width=13, fmt="text", desc="Centro de custo (opcional).", cf=[cf_fk("ID_CENTRO_CUSTO", "00_CENTROS_CUSTO", "ID_CENTRO_CUSTO")], data_type="text", relation="00_CENTROS_CUSTO.ID_CENTRO_CUSTO"),
        col("ID_EMPRESA", "ID Empresa", kind="input", width=12, fmt="text", desc="Empresa compradora (opcional).", cf=[cf_fk("ID_EMPRESA", "00_EMPRESAS", "ID_EMPRESA")], data_type="text", relation="00_EMPRESAS.ID_EMPRESA"),
        col("ID_FILIAL", "ID Filial", kind="input", width=12, fmt="text", desc="Filial compradora (opcional).", cf=[cf_fk("ID_FILIAL", "00_FILIAIS", "ID_FILIAL")], data_type="text", relation="00_FILIAIS.ID_FILIAL"),
        col("CONDICAO_PAGAMENTO", "Condição de pagamento", kind="input", width=16, fmt="text", validation=vlist("CONDICAO_PAGAMENTO"), desc="Condição negociada.", data_type="text"),
        col("PARCELAS", "Parcelas", kind="input", width=9, fmt="int", validation=vnum(1, 12, integer=True), desc="Número de parcelas do pagamento (1 a 12). Gera parcelas em FIN_PAGAR quando a compra está Aprovada/Enviada/Recebida.", data_type="number"),
        col("PRIMEIRO_VENCIMENTO", "1º vencimento", kind="input", width=13, fmt="date", validation=vdate(), desc="Vencimento da primeira parcela.", data_type="date"),
        col("DATA_PREVISTA", "Previsão de recebimento", kind="input", width=13, fmt="date", validation=vdate(), desc="Data prevista de entrega.", data_type="date"),
        col("DATA_RECEBIMENTO", "Data de recebimento", kind="input", width=13, fmt="date", validation=vdate(), desc="Data efetiva de recebimento (preencher quando recebida).", data_type="date"),
        col("STATUS", "Situação", kind="input", width=14, fmt="text", validation=vlist("STATUS_COMPRA"), required=True, desc="Situação da compra. 'Recebida' entra no estoque e no custo médio; Aprovada/Enviada/Recebida geram contas a pagar.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Recebida"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='{c:STATUS}5="Cancelada"', fill=RED_FILL, font_color=RED_FONT),
                CF(formula='OR({c:STATUS}5="Aprovada",{c:STATUS}5="Enviada")', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("DIAS_ENTREGA", "Dias de entrega", kind="formula", width=10, fmt="int",
            formula='=IF(OR({c:ID_COMPRA}{r}="",NOT(ISNUMBER({c:DATA_PEDIDO}{r})),NOT(ISNUMBER({c:DATA_RECEBIMENTO}{r}))),"",{c:DATA_RECEBIMENTO}{r}-{c:DATA_PEDIDO}{r})',
            desc="Data de recebimento − data do pedido.", data_type="number"),
        col("ENTREGA_ATRASADA", "Entrega atrasada?", kind="formula", width=11, fmt="text",
            formula='=IF({c:ID_COMPRA}{r}="","",IF(AND({c:STATUS}{r}<>"Recebida",{c:STATUS}{r}<>"Cancelada",ISNUMBER({c:DATA_PREVISTA}{r}),{c:DATA_PREVISTA}{r}<DATA_REFERENCIA),"Sim","Não"))',
            desc="Sim quando a previsão venceu e a compra ainda não foi recebida/cancelada.", data_type="text",
            cf=[CF(formula='{c:ENTREGA_ATRASADA}5="Sim"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("OBSERVACOES", "Observações", kind="input", width=30, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef(
        "COM_COMPRAS", "COMPRAS E ORDENS DE COMPRA", "compras",
        "Compras e ordens de compra (uma linha por compra de produto). Compras recebidas alimentam estoque e custo médio; compras aprovadas/enviadas/recebidas geram parcelas automáticas em FIN_PAGAR.",
        cols, capacity=500, tab_color="3C434F",
        notes="Use uma linha por produto comprado. O total inclui frete e outras despesas. Parcelas: 1 a 12.",
    )


def sales_sheets() -> list[SheetDef]:
    return [
        sheet_ven_produtos(), sheet_ven_servicos(), sheet_ven_orcamentos(),
        sheet_ven_pedidos(), sheet_ven_itens(), sheet_ven_metas(),
        sheet_com_fornecedores(), sheet_com_cotacoes(), sheet_com_compras(),
    ]
