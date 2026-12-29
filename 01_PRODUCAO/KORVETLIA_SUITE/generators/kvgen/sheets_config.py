"""Planilhas de referência: tabelas auxiliares, configuração e cadastros-base."""
from __future__ import annotations

from openpyxl.utils import get_column_letter

from .model import (
    SheetDef, Column, col, Validation, CF,
    cf_unique, cf_fk, cf_required, RED_FILL, RED_FONT, YEL_FILL, YEL_FONT,
)
from .validators import doc_valido_formula

TABELAS = "00_TABELAS"

# (chave, título, valores, descrição)
AUX_LISTS: list[tuple[str, str, list[str], str]] = [
    ("SIM_NAO", "Sim / Não", ["Sim", "Não"], "Respostas binárias."),
    ("UF", "UF", ["AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS",
                  "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC",
                  "SP", "SE", "TO"], "Unidades federativas do Brasil."),
    ("SITUACAO_CADASTRO", "Situação do cadastro", ["Ativo", "Inativo", "Suspenso", "Cancelado"], "Situação de cadastros."),
    ("PRIORIDADE", "Prioridade", ["Baixa", "Média", "Alta", "Urgente"], "Prioridade de atividades, tarefas e OS."),
    ("ORIGEM_LEAD", "Origem do lead", ["Indicação", "Site", "Instagram", "Facebook", "WhatsApp", "Google",
                                       "Evento", "Prospecção ativa", "Cliente antigo", "Outro"], "Canal de origem."),
    ("SEGMENTO", "Segmento", ["Comércio", "Serviços", "Indústria", "Tecnologia", "Saúde", "Educação",
                              "Construção", "Alimentação", "Logística", "Outro"], "Segmento econômico."),
    ("ESTAGIO_PIPELINE", "Estágio do pipeline", ["Novo lead", "Qualificação", "Primeiro contato", "Diagnóstico",
                                                  "Proposta", "Negociação", "Ganho", "Perdido"], "Etapas do funil comercial."),
    ("STATUS_LEAD", "Situação do lead", ["Aberto", "Em andamento", "Qualificado", "Convertido", "Perdido", "Descartado"], "Situação do lead."),
    ("TIPO_PESSOA", "Tipo de pessoa", ["Pessoa Física", "Pessoa Jurídica"], "Natureza do cliente/fornecedor."),
    ("CLASSIFICACAO_CLIENTE", "Classificação do cliente", ["A", "B", "C", "D"], "Classificação gerencial (A = prioritário)."),
    ("TIPO_ITEM", "Tipo de item", ["Produto", "Serviço"], "Diferencia produto de serviço nos pedidos."),
    ("UNIDADE", "Unidade", ["UN", "KG", "G", "L", "ML", "M", "M2", "M3", "CX", "PCT", "PAR", "HORA", "DIA", "MÊS", "SERVIÇO"], "Unidade de medida."),
    ("STATUS_ORCAMENTO", "Situação do orçamento", ["Rascunho", "Enviado", "Aprovado", "Recusado", "Expirado", "Cancelado"], "Ciclo do orçamento."),
    ("STATUS_PEDIDO", "Situação do pedido", ["Orçamento", "Aguardando aprovação", "Em separação", "Faturado", "Entregue", "Cancelado", "Devolvido"], "Ciclo do pedido."),
    ("CONDICAO_PAGAMENTO", "Condição de pagamento", ["À vista", "Parcelado", "Entrada + parcelas", "Boleto", "Pix", "Cartão", "Transferência", "Dinheiro", "Prazo 30 dias", "Outro"], "Condição comercial."),
    ("FORMA_PAGAMENTO", "Forma de pagamento", ["Pix", "Boleto", "Cartão de crédito", "Cartão de débito", "Transferência", "Dinheiro", "Cheque", "Outro"], "Meio de pagamento/recebimento."),
    ("TIPO_CONTA", "Tipo de conta", ["Caixa", "Conta bancária", "Cartão", "Aplicação", "Outro"], "Tipo de conta financeira."),
    ("GRUPO_FINANCEIRO", "Grupo financeiro", ["Receita", "Custo", "Despesa", "Investimento", "Outro"], "Grupo para DRE e orçamento."),
    ("STATUS_COMPRA", "Situação da compra", ["Solicitada", "Em cotação", "Aprovada", "Enviada", "Recebida", "Cancelada"], "Ciclo da compra."),
    ("STATUS_COTACAO", "Situação da cotação", ["Em análise", "Aprovada", "Recusada", "Expirada"], "Ciclo da cotação."),
    ("TIPO_MOV_ESTOQUE", "Tipo de movimento", ["Saldo inicial", "Entrada", "Saída", "Ajuste positivo", "Ajuste negativo", "Transferência", "Devolução", "Perda"], "Natureza do movimento manual de estoque."),
    ("TIPO_DEPOSITO", "Tipo de depósito", ["Depósito", "Loja", "Armazém", "Fábrica", "Trânsito", "Outro"], "Tipo de local de estocagem."),
    ("STATUS_INVENTARIO", "Situação do inventário", ["Pendente", "Contado", "Ajustado", "Cancelado"], "Ciclo do inventário."),
    ("STATUS_OS", "Situação da OS", ["Aberta", "Aguardando aprovação", "Aprovada", "Em execução", "Pausada", "Concluída", "Cancelada"], "Ciclo da ordem de serviço."),
    ("TIPO_APONTAMENTO", "Tipo de apontamento", ["Hora", "Material", "Deslocamento", "Outro"], "Natureza do apontamento de serviço."),
    ("STATUS_PROJETO", "Situação do projeto", ["Planejado", "Em andamento", "Pausado", "Concluído", "Cancelado"], "Ciclo do projeto."),
    ("STATUS_TAREFA", "Situação da tarefa", ["Pendente", "Em andamento", "Concluída", "Cancelada"], "Ciclo da tarefa."),
    ("TIPO_PRODUTO", "Tipo de produto", ["Revenda", "Matéria-prima", "Insumo", "Produto acabado", "Uso e consumo", "Outro"], "Classificação do produto."),
    ("STATUS_OP", "Situação da ordem de produção", ["Planejada", "Liberada", "Em produção", "Concluída", "Cancelada"], "Ciclo da ordem de produção."),
    ("CANAL_MKT", "Canal de marketing", ["Instagram", "Facebook", "Google Ads", "Meta Ads", "LinkedIn", "TikTok", "E-mail", "WhatsApp", "Evento", "Indicação", "Outro"], "Canal da campanha."),
    ("STATUS_CAMPANHA", "Situação da campanha", ["Planejada", "Ativa", "Pausada", "Encerrada"], "Ciclo da campanha."),
    ("TIPO_PESSOA_EQUIPE", "Tipo de pessoa (equipe)", ["Colaborador", "Prestador", "Estagiário", "Sócio"], "Vínculo gerencial (não substitui folha oficial)."),
    ("TIPO_HORA", "Tipo de hora", ["Hora normal", "Hora extra", "Interno", "Projeto"], "Natureza do apontamento de horas."),
    ("TIPO_AUSENCIA", "Tipo de ausência", ["Férias", "Falta", "Atestado", "Licença", "Folga", "Outro"], "Natureza da ausência."),
    ("TIPO_REEMBOLSO", "Tipo de reembolso", ["Reembolso", "Adiantamento", "Ajuda de custo", "Outro"], "Natureza do reembolso/adiantamento."),
    ("STATUS_REEMBOLSO", "Situação do reembolso", ["Pendente", "Aprovado", "Pago", "Recusado"], "Ciclo do reembolso."),
    ("CATEGORIA_DOC", "Categoria documental", ["Contrato", "Proposta", "Comprovante", "Nota fiscal", "Documento de fornecedor", "Documento de cliente", "Certidão", "Licença", "Outro"], "Categoria do documento."),
    ("TIPO_DOC_FISCAL", "Tipo de documento fiscal", ["NF-e", "NFS-e", "NFC-e", "CT-e", "Recibo", "Outro"], "Espécie de documento fiscal (referência)."),
    ("TIPO_OBRIGACAO", "Tipo de obrigação", ["DAS", "DARF", "ISS", "ICMS", "PIS/COFINS", "FGTS", "INSS", "IRPJ", "CSLL", "Taxa municipal", "Outra"], "Obrigação tributária/gerencial."),
    ("REGIME_TRIBUTARIO", "Regime tributário", ["Simples Nacional", "Lucro Presumido", "Lucro Real", "MEI", "Outro"], "Regime tributário da empresa."),
    ("TIPO_ATIVIDADE", "Tipo de atividade", ["Tarefa", "Reunião", "Retorno", "Follow-up", "Ligação", "E-mail", "Outro"], "Tipo de atividade de CRM."),
    ("STATUS_ATIVIDADE", "Situação da atividade", ["Pendente", "Em andamento", "Concluída", "Cancelada"], "Ciclo da atividade."),
    ("TIPO_LANCAMENTO", "Tipo de lançamento", ["Entrada", "Saída"], "Fluxo de caixa manual."),
    ("PERIODICIDADE", "Periodicidade", ["Mensal", "Quinzenal", "Semanal", "Anual", "Única"], "Periodicidade de recorrências."),
    ("STATUS_DOC_FISCAL", "Situação do documento fiscal", ["Recebido", "Em conferência", "Cancelado", "Denegado"], "Situação do documento fiscal de referência."),
    ("TIPO_ORCAMENTO", "Tipo de orçamento", ["Receita", "Despesa"], "Classificação da linha de orçamento empresarial."),
]

LIST_INDEX = {k: i for i, (k, *_rest) in enumerate(AUX_LISTS)}
LIST_LEN = {k: len(vals) for k, _, vals, _ in AUX_LISTS}
LIST_TITLE = {k: title for k, title, _, _ in AUX_LISTS}
LIST_DESC = {k: desc for k, _, _, desc in AUX_LISTS}


def lref(key: str) -> str:
    """Referência absoluta da lista na planilha 00_TABELAS."""
    idx = LIST_INDEX[key]
    L = get_column_letter(idx + 1)
    n = LIST_LEN[key]
    return f"'{TABELAS}'!${L}$5:${L}${5 + n - 1}"


def vlist(key: str, prompt: str | None = None) -> Validation:
    return Validation(
        type="list", formula1=lref(key), allow_blank=True,
        prompt_title=("Seleção" if prompt else None), prompt=prompt,
        error_title="Valor inválido", error="Selecione um valor da lista disponível.",
    )


def vnum(minimum: float | None = 0, maximum: float | None = None, integer: bool = False) -> Validation:
    if integer:
        kind = "whole"
        f1 = str(int(minimum)) if minimum is not None else None
        f2 = str(int(maximum)) if maximum is not None else None
        if minimum is not None and maximum is None:
            return Validation(type=kind, operator="greaterThanOrEqual", formula1=f1,
                              error_title="Número inválido", error="Informe um número inteiro maior ou igual ao mínimo.")
        if minimum is None and maximum is not None:
            return Validation(type=kind, operator="lessThanOrEqual", formula1=f2,
                              error_title="Número inválido", error="Informe um número inteiro menor ou igual ao máximo.")
        return Validation(type=kind, operator="between", formula1=f1 or "0", formula2=f2 or "999999999",
                          error_title="Número inválido", error="Informe um número inteiro dentro do intervalo.")
    f1 = str(minimum) if minimum is not None else None
    f2 = str(maximum) if maximum is not None else None
    if minimum is not None and maximum is None:
        return Validation(type="decimal", operator="greaterThanOrEqual", formula1=f1,
                          error_title="Valor inválido", error="Informe um valor maior ou igual ao mínimo permitido.")
    if minimum is None and maximum is not None:
        return Validation(type="decimal", operator="lessThanOrEqual", formula1=f2,
                          error_title="Valor inválido", error="Informe um valor menor ou igual ao máximo permitido.")
    return Validation(type="decimal", operator="between", formula1=f1 or "-1000000000", formula2=f2 or "1000000000",
                      error_title="Valor inválido", error="Informe um valor dentro do intervalo permitido.")


def vpct(allow_over: bool = False) -> Validation:
    return vnum(0, None if allow_over else 1)


def vdate() -> Validation:
    # 36526 = 01/01/2000 ; 73050 = 31/12/2099 (compatível Excel/LO)
    return Validation(type="date", operator="between", formula1="36526", formula2="73050",
                      allow_blank=True, error_title="Data inválida",
                      error="Informe uma data válida entre 01/01/2000 e 31/12/2099.")


# ---------------------------------------------------------------------------
# 00_TABELAS
# ---------------------------------------------------------------------------
def sheet_tabelas() -> SheetDef:
    cols: list[Column] = []
    for key, title, values, desc in AUX_LISTS:
        width = max(14, min(26, max(len(v) for v in values) + 3))
        cols.append(col(key, title, kind="input", width=width, desc=desc, fmt="@",
                        validation=None, data_type="text"))
    return SheetDef(
        name=TABELAS,
        title="TABELAS AUXILIARES",
        category="config",
        desc="Listas de opções usadas nas validações. Edite com moderação: os nomes alimentam os menus suspensos e indicadores.",
        columns=cols,
        capacity=max(LIST_LEN.values()),
        fixed_rows=[{key: (values[i] if i < len(values) else None) for key, _, values, _ in AUX_LISTS}
                    for i in range(max(LIST_LEN.values()))],
        freeze="B5",
        auto_filter=False,
        tab_color="7A8594",
        notes="Cada coluna é uma lista independente. Não renomeie os cabeçalhos.",
    )


# ---------------------------------------------------------------------------
# 00_CONFIG
# ---------------------------------------------------------------------------
CONFIG_PARAMS = [
    dict(key="DATA_REFERENCIA", name="Data de referência", value="=TODAY()", unit="Data", fmt="date",
         desc="Data-base para vencimentos, atrasos e indicadores. Por padrão usa TODAY(); pode ser sobrescrita manualmente.", name_ref="DATA_REFERENCIA"),
    dict(key="MOEDA", name="Moeda principal", value="R$", unit="Texto", fmt="text",
         desc="Símbolo da moeda principal do sistema.", name_ref="CFG_MOEDA"),
    dict(key="ANO_REFERENCIA", name="Ano de referência", value="=YEAR(DATA_REFERENCIA)", unit="Ano", fmt="int",
         desc="Ano-base dos gráficos, DRE e planejamento.", name_ref="CFG_ANO"),
    dict(key="PERIODO_INICIO_PADRAO", name="Início do período padrão", value="=DATE(YEAR(DATA_REFERENCIA),1,1)", unit="Data", fmt="date",
         desc="Data inicial sugerida nos filtros dos dashboards.", name_ref="CFG_PERIODO_INICIO"),
    dict(key="PERIODO_FIM_PADRAO", name="Fim do período padrão", value="=DATA_REFERENCIA", unit="Data", fmt="date",
         desc="Data final sugerida nos filtros dos dashboards.", name_ref="CFG_PERIODO_FIM"),
    dict(key="META_FATURAMENTO_ANO", name="Meta anual de faturamento", value=0, unit="R$", fmt="money",
         desc="Meta anual de faturamento bruto (0 = sem meta definida).", name_ref="CFG_META_FAT", validation=vnum(0)),
    dict(key="META_MARGEM_BRUTA", name="Meta de margem bruta", value=0.20, unit="%", fmt="pct",
         desc="Margem bruta desejada para comparação gerencial.", name_ref="CFG_META_MARGEM", validation=vpct()),
    dict(key="JUROS_MORA_MES", name="Juros de mora mensal", value=0.02, unit="% a.m.", fmt="pct",
         desc="Parâmetro gerencial para estimar encargos em títulos vencidos. Não substitui cálculo contratual.", name_ref="CFG_JUROS_MORA", validation=vpct(True)),
    dict(key="MULTA_ATRASO", name="Multa por atraso", value=0.02, unit="%", fmt="pct",
         desc="Percentual de multa estimado sobre saldo vencido.", name_ref="CFG_MULTA", validation=vpct(True)),
    dict(key="DESCONTO_MAXIMO", name="Desconto máximo de referência", value=0.20, unit="%", fmt="pct",
         desc="Limite gerencial de referência para descontos (não bloqueia lançamentos).", name_ref="CFG_DESCONTO_MAX", validation=vpct()),
    dict(key="COMISSAO_PADRAO", name="Comissão padrão", value=0.05, unit="%", fmt="pct",
         desc="Percentual padrão de comissão sobre a receita líquida dos pedidos.", name_ref="CFG_COMISSAO", validation=vpct()),
    dict(key="TAXA_CARTAO", name="Taxa de cartão", value=0.03, unit="%", fmt="pct",
         desc="Taxa estimada de meios de pagamento no cartão.", name_ref="CFG_TAXA_CARTAO", validation=vpct()),
    dict(key="TAXA_PIX", name="Taxa de Pix", value=0.0, unit="%", fmt="pct",
         desc="Taxa estimada de Pix (configure conforme seu contrato).", name_ref="CFG_TAXA_PIX", validation=vpct()),
    dict(key="TAXA_BOLETO", name="Tarifa de boleto", value=0.0, unit="R$", fmt="money",
         desc="Tarifa fixa estimada por boleto.", name_ref="CFG_TAXA_BOLETO", validation=vnum(0)),
    dict(key="TAXA_ANTECIPACAO_MES", name="Taxa de antecipação", value=0.015, unit="% a.m.", fmt="pct",
         desc="Taxa mensal estimada para antecipação de recebíveis.", name_ref="CFG_TAXA_ANTECIP", validation=vpct(True)),
    dict(key="ESTOQUE_MINIMO_PADRAO", name="Estoque mínimo padrão", value=0, unit="Qtd", fmt="qty",
         desc="Estoque mínimo sugerido quando o produto não informa valor próprio.", name_ref="CFG_ESTOQUE_MIN", validation=vnum(0)),
    dict(key="ESTOQUE_MAXIMO_PADRAO", name="Estoque máximo padrão", value=0, unit="Qtd", fmt="qty",
         desc="Estoque máximo de referência quando o produto não informa valor próprio.", name_ref="CFG_ESTOQUE_MAX", validation=vnum(0)),
    dict(key="PRAZO_SEGURANCA_DIAS", name="Prazo de segurança (dias)", value=7, unit="Dias", fmt="int",
         desc="Dias de segurança usados no ponto de reposição.", name_ref="CFG_PRAZO_SEG", validation=vnum(0, 365, integer=True)),
    dict(key="LIMITE_ABC_A", name="Limite ABC — classe A", value=0.80, unit="%", fmt="pct",
         desc="Percentual acumulado do valor de estoque para classe A.", name_ref="CFG_ABC_A", validation=vpct()),
    dict(key="LIMITE_ABC_B", name="Limite ABC — classe B", value=0.95, unit="%", fmt="pct",
         desc="Percentual acumulado do valor de estoque para classe B.", name_ref="CFG_ABC_B", validation=vpct()),
    dict(key="ALIQUOTA_SIMPLES_EST", name="Alíquota estimada — Simples", value=0.06, unit="%", fmt="pct",
         desc="Parâmetro configurável para estimativas. Não é alíquota legal universal; valide com contador.", name_ref="CFG_ALIQ_SIMPLES", validation=vpct()),
    dict(key="ALIQUOTA_ISS_EST", name="Alíquota estimada — ISS", value=0.05, unit="%", fmt="pct",
         desc="Parâmetro configurável para estimativa de ISS.", name_ref="CFG_ALIQ_ISS", validation=vpct()),
    dict(key="ALIQUOTA_ICMS_EST", name="Alíquota estimada — ICMS", value=0.18, unit="%", fmt="pct",
         desc="Parâmetro configurável para estimativa de ICMS.", name_ref="CFG_ALIQ_ICMS", validation=vpct()),
    dict(key="ALIQUOTA_PIS_COFINS_EST", name="Alíquota estimada — PIS/COFINS", value=0.0365, unit="%", fmt="pct",
         desc="Parâmetro configurável para estimativa de PIS/COFINS.", name_ref="CFG_ALIQ_PISCOFINS", validation=vpct()),
    dict(key="ALERTA_DOC_DIAS", name="Alerta de documentos (dias)", value=30, unit="Dias", fmt="int",
         desc="Antecedência para sinalizar documentos a vencer.", name_ref="CFG_ALERTA_DOC", validation=vnum(0, 365, integer=True)),
    dict(key="ALERTA_OBRIG_DIAS", name="Alerta de obrigações (dias)", value=15, unit="Dias", fmt="int",
         desc="Antecedência para sinalizar obrigações fiscais a vencer.", name_ref="CFG_ALERTA_OBRIG", validation=vnum(0, 365, integer=True)),
    dict(key="JUROS_PADRAO_FINANCIAMENTO", name="Juros padrão de financiamento", value=0.01, unit="% a.m.", fmt="pct",
         desc="Taxa mensal sugerida em calculadoras de financiamento.", name_ref="CFG_JUROS_FIN", validation=vpct(True)),
    dict(key="TAXA_DESCONTO_VP", name="Taxa de desconto (VP)", value=0.01, unit="% a.m.", fmt="pct",
         desc="Taxa mensal para cálculo de valor presente.", name_ref="CFG_TAXA_DESCONTO", validation=vpct(True)),
    dict(key="DIAS_UTEIS_MES", name="Dias úteis por mês", value=22, unit="Dias", fmt="int",
         desc="Estimativa de dias úteis usada em custos por hora.", name_ref="CFG_DIAS_UTEIS", validation=vnum(1, 31, integer=True)),
    dict(key="REGIME_TRIBUTARIO_PADRAO", name="Regime tributário padrão", value="Simples Nacional", unit="Lista", fmt="text",
         desc="Regime de referência para relatórios e calculadoras.", name_ref="CFG_REGIME", validation=vlist("REGIME_TRIBUTARIO")),
    dict(key="VERSAO_PRODUTO", name="Versão do produto", value="1.0.0", unit="Texto", fmt="text",
         desc="Versão desta edição do Korvetlia Suite.", name_ref="CFG_VERSAO"),
    dict(key="IDIOMA", name="Idioma", value="pt-BR", unit="Texto", fmt="text",
         desc="Idioma do produto.", name_ref="CFG_IDIOMA"),
]


def sheet_config() -> SheetDef:
    cols = [
        col("CHAVE", "Parâmetro", kind="info", width=36, fmt="text", desc="Chave técnica do parâmetro (não alterar).", data_type="text"),
        col("VALOR", "Valor", kind="config", width=20, fmt="text", desc="Valor configurável do parâmetro.", data_type="text"),
        col("UNIDADE", "Unidade", kind="info", width=12, fmt="text", desc="Unidade do parâmetro.", data_type="text"),
        col("DESCRICAO", "Descrição", kind="info", width=78, fmt="text", desc="Explicação do parâmetro e impacto.", data_type="text"),
        col("OBS", "Observação", kind="info", width=28, fmt="text", desc="Campo informativo.", data_type="text"),
    ]
    fixed = [
        {"CHAVE": p["name"], "VALOR": p["value"], "UNIDADE": p["unit"],
         "DESCRICAO": p["desc"], "OBS": f"Referência: {p['name_ref']}"}
        for p in CONFIG_PARAMS
    ]
    # Ajusta formato e validação por linha no builder (config_format_map).
    return SheetDef(
        name="00_CONFIG", title="CONFIGURAÇÕES DO SISTEMA", category="config",
        desc="Parâmetros globais do Korvetlia Suite. Centralize aqui os percentuais e limites usados nos cálculos gerenciais.",
        columns=cols, capacity=len(fixed), fixed_rows=fixed, freeze="A5", auto_filter=False,
        tab_color="7A8594", notes="Células de valor são editáveis. Fórmulas usam nomes definidos (ex.: CFG_JUROS_MORA).",
    )


# ---------------------------------------------------------------------------
# 00_EMPRESAS / FILIAIS / CENTROS DE CUSTO / CATEGORIAS / CONTAS / FORMAS
# ---------------------------------------------------------------------------
def sheet_empresas() -> SheetDef:
    cols = [
        col("ID_EMPRESA", "ID Empresa", kind="input", width=14, fmt="text", required=True, desc="Identificador único da empresa (ex.: EMP-001). Não use o número da linha.", example="EMP-001", data_type="text"),
        col("RAZAO_SOCIAL", "Razão social", kind="input", width=32, required=True, desc="Razão social completa.", example="Empresa Exemplo Ltda.", data_type="text"),
        col("NOME_FANTASIA", "Nome fantasia", kind="input", width=26, desc="Nome comercial.", example="Exemplo Comércio", data_type="text"),
        col("CNPJ", "CNPJ (somente números)", kind="input", width=18, fmt="text", desc="14 dígitos, sem pontuação. A coluna ao lado valida os dígitos verificadores.", example="11222333000181", data_type="text"),
        col("CNPJ_VALIDO", "CNPJ válido?", kind="formula", width=13, fmt="text",
            formula=doc_valido_formula("{c:CNPJ}{r}"),
            desc="Validação automática dos dígitos verificadores do CNPJ.", data_type="text",
            cf=[CF(formula='{c:CNPJ_VALIDO}5="Inválido"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("INSCRICAO_ESTADUAL", "Inscrição estadual", kind="input", width=18, fmt="text", desc="IE ou ISENTO.", data_type="text"),
        col("INSCRICAO_MUNICIPAL", "Inscrição municipal", kind="input", width=18, fmt="text", desc="IM, quando aplicável.", data_type="text"),
        col("CNAE", "CNAE", kind="input", width=14, fmt="text", desc="Código CNAE principal.", data_type="text"),
        col("LOGRADOURO", "Logradouro", kind="input", width=28, desc="Rua, avenida etc.", data_type="text"),
        col("NUMERO", "Número", kind="input", width=10, desc="Número do endereço.", data_type="text"),
        col("COMPLEMENTO", "Complemento", kind="input", width=16, desc="Sala, andar, bloco.", data_type="text"),
        col("BAIRRO", "Bairro", kind="input", width=18, desc="Bairro.", data_type="text"),
        col("CEP", "CEP (somente números)", kind="input", width=13, fmt="text", desc="8 dígitos, sem hífen.", data_type="text"),
        col("MUNICIPIO", "Município", kind="input", width=20, desc="Cidade.", data_type="text"),
        col("UF", "UF", kind="input", width=7, fmt="text", validation=vlist("UF"), desc="Unidade federativa.", data_type="text"),
        col("TELEFONE", "Telefone", kind="input", width=16, fmt="text", desc="Telefone com DDD.", data_type="text"),
        col("EMAIL", "E-mail", kind="input", width=26, desc="E-mail de contato.", data_type="text"),
        col("RESPONSAVEL", "Responsável", kind="input", width=20, desc="Responsável pelo cadastro.", data_type="text"),
        col("REGIME_TRIBUTARIO", "Regime tributário", kind="input", width=20, fmt="text", validation=vlist("REGIME_TRIBUTARIO"), desc="Regime tributário da empresa.", data_type="text"),
        col("DATA_INICIO", "Início de atividades", kind="input", width=14, fmt="date", validation=vdate(), desc="Data de início das atividades.", data_type="date"),
        col("ATIVIDADE_PRINCIPAL", "Atividade principal", kind="input", width=28, desc="Descrição da atividade econômica.", data_type="text"),
        col("LOGOTIPO", "Logotipo (caminho local)", kind="input", width=28, desc="Caminho local opcional para o logotipo da empresa.", data_type="text"),
        col("SITUACAO", "Situação", kind="input", width=12, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=36, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("00_EMPRESAS", "EMPRESAS", "config",
                    "Cadastro das empresas do grupo. Cada registro recebe um ID único e separa os lançamentos por empresa.",
                    cols, capacity=50, tab_color="7A8594")


def sheet_filiais() -> SheetDef:
    cols = [
        col("ID_FILIAL", "ID Filial", kind="input", width=14, fmt="text", required=True, desc="Identificador único da filial.", example="FIL-001", data_type="text"),
        col("ID_EMPRESA", "ID Empresa", kind="input", width=14, fmt="text", required=True, validation=None, desc="Empresa à qual a filial pertence.", cf=[cf_fk("ID_EMPRESA", "00_EMPRESAS", "ID_EMPRESA")], data_type="text", relation="00_EMPRESAS.ID_EMPRESA"),
        col("NOME", "Nome da filial", kind="input", width=28, required=True, desc="Nome da filial/unidade.", data_type="text"),
        col("CNPJ", "CNPJ (somente números)", kind="input", width=18, fmt="text", desc="CNPJ da filial, se houver.", data_type="text"),
        col("MUNICIPIO", "Município", kind="input", width=20, desc="Cidade da filial.", data_type="text"),
        col("UF", "UF", kind="input", width=7, fmt="text", validation=vlist("UF"), desc="Estado da filial.", data_type="text"),
        col("RESPONSAVEL", "Responsável", kind="input", width=20, desc="Responsável pela filial.", data_type="text"),
        col("SITUACAO", "Situação", kind="input", width=12, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=36, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("00_FILIAIS", "FILIAIS", "config", "Filiais, unidades e pontos de operação vinculados às empresas.", cols, capacity=50, tab_color="7A8594")


def sheet_centros_custo() -> SheetDef:
    cols = [
        col("ID_CENTRO_CUSTO", "ID Centro de custo", kind="input", width=18, fmt="text", required=True, desc="Identificador único do centro de custo.", example="CC-001", data_type="text"),
        col("NOME", "Nome", kind="input", width=30, required=True, desc="Nome do centro de custo.", data_type="text"),
        col("ID_EMPRESA", "ID Empresa", kind="input", width=14, fmt="text", desc="Empresa relacionada (opcional).", cf=[cf_fk("ID_EMPRESA", "00_EMPRESAS", "ID_EMPRESA")], data_type="text", relation="00_EMPRESAS.ID_EMPRESA"),
        col("RESPONSAVEL", "Responsável", kind="input", width=22, desc="Gestor responsável.", data_type="text"),
        col("SITUACAO", "Situação", kind="input", width=12, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=36, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("00_CENTROS_CUSTO", "CENTROS DE CUSTO", "config", "Centros de custo para rateio gerencial de despesas, compras, pedidos e serviços.", cols, capacity=100, tab_color="7A8594")


def sheet_categorias() -> SheetDef:
    cols = [
        col("ID_CATEGORIA", "ID Categoria", kind="input", width=14, fmt="text", required=True, desc="Identificador único da categoria.", example="CAT-001", data_type="text"),
        col("NOME", "Nome", kind="input", width=30, required=True, desc="Nome da categoria financeira.", data_type="text"),
        col("GRUPO", "Grupo financeiro", kind="input", width=16, fmt="text", validation=vlist("GRUPO_FINANCEIRO"), required=True, desc="Grupo usado no DRE e orçamento (Receita, Custo, Despesa, Investimento, Outro).", data_type="text"),
        col("SITUACAO", "Situação", kind="input", width=12, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=40, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("00_CATEGORIAS", "CATEGORIAS FINANCEIRAS", "config", "Plano de categorias financeiras. O grupo define como o lançamento entra no DRE gerencial e no orçamento.", cols, capacity=100, tab_color="7A8594")


def sheet_contas() -> SheetDef:
    cols = [
        col("ID_CONTA", "ID Conta", kind="input", width=14, fmt="text", required=True, desc="Identificador único da conta.", example="CX-001", data_type="text"),
        col("NOME", "Nome da conta", kind="input", width=26, required=True, desc="Nome da conta de caixa/banco.", data_type="text"),
        col("TIPO", "Tipo", kind="input", width=16, fmt="text", validation=vlist("TIPO_CONTA"), required=True, desc="Tipo da conta.", data_type="text"),
        col("BANCO", "Banco", kind="input", width=18, desc="Instituição financeira.", data_type="text"),
        col("AGENCIA", "Agência", kind="input", width=10, fmt="text", desc="Agência.", data_type="text"),
        col("NUMERO_CONTA", "Número da conta", kind="input", width=16, fmt="text", desc="Número da conta.", data_type="text"),
        col("SALDO_INICIAL", "Saldo inicial", kind="input", width=16, fmt="money", validation=vnum(None), desc="Saldo inicial na data informada.", data_type="money"),
        col("DATA_SALDO_INICIAL", "Data do saldo inicial", kind="input", width=14, fmt="date", validation=vdate(), desc="Data de referência do saldo inicial.", data_type="date"),
        col("SITUACAO", "Situação", kind="input", width=12, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação da conta.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=36, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("00_CONTAS", "CONTAS DE CAIXA E BANCOS", "config", "Contas financeiras usadas em recebimentos, pagamentos, movimentos de caixa e transferências. O saldo calculado fica em FIN_SALDOS_CONTAS.", cols, capacity=50, tab_color="7A8594")


def sheet_formas_pagto() -> SheetDef:
    cols = [
        col("ID_FORMA", "ID Forma", kind="input", width=12, fmt="text", required=True, desc="Identificador único da forma de pagamento.", example="FP-001", data_type="text"),
        col("NOME", "Nome", kind="input", width=22, required=True, desc="Nome exibido da forma de pagamento.", data_type="text"),
        col("TIPO", "Tipo", kind="input", width=18, fmt="text", validation=vlist("FORMA_PAGAMENTO"), required=True, desc="Tipo padronizado.", data_type="text"),
        col("TAXA_PERCENTUAL", "Taxa (%)", kind="input", width=11, fmt="pct", validation=vpct(True), desc="Taxa percentual estimada.", data_type="percent"),
        col("TAXA_FIXA", "Taxa fixa (R$)", kind="input", width=13, fmt="money", validation=vnum(0), desc="Tarifa fixa estimada por transação.", data_type="money"),
        col("PRAZO_DIAS", "Prazo (dias)", kind="input", width=11, fmt="int", validation=vnum(0, 365, integer=True), desc="Prazo de liquidação em dias.", data_type="number"),
        col("SITUACAO", "Situação", kind="input", width=12, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação do cadastro.", data_type="text"),
        col("OBSERVACOES", "Observações", kind="input", width=32, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef("00_FORMAS_PAGTO", "FORMAS DE PAGAMENTO", "config", "Formas de pagamento brasileiras (Pix, boleto, cartão, transferência, dinheiro etc.) com taxas e prazos configuráveis.", cols, capacity=30, tab_color="7A8594")
