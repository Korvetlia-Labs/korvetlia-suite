"""MÓDULO 03 — CRM (leads, clientes, pipeline, atividades)."""
from __future__ import annotations

from .model import SheetDef, Column, col, CF, cf_fk, cf_unique, RED_FILL, RED_FONT, YEL_FILL, YEL_FONT, GRN_FILL, GRN_FONT, BLU_FILL, BLU_FONT
from .sheets_config import vlist, vnum, vpct, vdate
from .validators import doc_valido_formula


def sheet_crm_pipeline() -> SheetDef:
    stages = [("Novo lead", 0.05), ("Qualificação", 0.15), ("Primeiro contato", 0.25), ("Diagnóstico", 0.35),
              ("Proposta", 0.50), ("Negociação", 0.70), ("Ganho", 1.00), ("Perdido", 0.00)]
    cols = [
        col("ESTAGIO", "Estágio", kind="input", width=22, fmt="text", required=True,
            desc="Nome do estágio do pipeline. Pode personalizar até 12 estágios nesta tabela.", data_type="text"),
        col("PROBABILIDADE", "Probabilidade", kind="input", width=13, fmt="pct", validation=vpct(),
            desc="Probabilidade de fechamento atribuída ao estágio (0% a 100%).", data_type="percent"),
        col("ORDEM", "Ordem", kind="input", width=8, fmt="int", validation=vnum(0, 99, integer=True),
            desc="Ordem de apresentação no funil.", data_type="number"),
        col("QTD_LEADS", "Leads no estágio", kind="formula", width=14, fmt="int",
            formula='=IF({c:ESTAGIO}{r}="","",COUNTIFS({rng:CRM_LEADS.ESTAGIO},{c:ESTAGIO}{r}))',
            desc="Quantidade de leads atualmente neste estágio.", data_type="number"),
        col("VALOR_POTENCIAL", "Valor potencial", kind="formula", width=16, fmt="money",
            formula='=IF({c:ESTAGIO}{r}="","",SUMIFS({rng:CRM_LEADS.VALOR_POTENCIAL},{rng:CRM_LEADS.ESTAGIO},{c:ESTAGIO}{r}))',
            desc="Soma do valor potencial dos leads no estágio.", data_type="money"),
        col("VALOR_PONDERADO", "Valor ponderado", kind="formula", width=16, fmt="money",
            formula='=IF({c:ESTAGIO}{r}="","",SUMIFS({rng:CRM_LEADS.VALOR_PONDERADO},{rng:CRM_LEADS.ESTAGIO},{c:ESTAGIO}{r}))',
            desc="Soma do valor ponderado pela probabilidade.", data_type="money"),
        col("PERCENTUAL_FUNIL", "% do funil", kind="formula", width=12, fmt="pct",
            formula='=IF({c:ESTAGIO}{r}="","",IFERROR({c:QTD_LEADS}{r}/SUM({rng:QTD_LEADS}),0))',
            desc="Participação do estágio no total de leads.", data_type="percent"),
    ]
    fixed = [{"ESTAGIO": s, "PROBABILIDADE": p, "ORDEM": i + 1} for i, (s, p) in enumerate(stages)]
    return SheetDef(
        "CRM_PIPELINE", "PIPELINE COMERCIAL — ESTÁGIOS E FUNIL", "crm",
        "Estágios do pipeline (personalizáveis nas linhas em branco), probabilidades e totais do funil por estágio. "
        "As probabilidades alimentam o valor ponderado dos leads.",
        cols, capacity=12, fixed_rows=fixed, freeze="B5", auto_filter=False, tab_color="56606E",
        notes="Altere probabilidades conforme a realidade comercial. O estágio 'Ganho' deve ter 100% e 'Perdido' 0%.",
    )


def sheet_crm_leads() -> SheetDef:
    cols = [
        col("ID_LEAD", "ID Lead", kind="input", width=13, fmt="text", required=True, desc="Identificador único do lead (ex.: LD-0001). Nunca use o número da linha.", example="LD-0001", data_type="text"),
        col("DATA_ENTRADA", "Data de entrada", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data em que o lead entrou no funil.", data_type="date"),
        col("NOME", "Nome do contato", kind="input", width=26, required=True, desc="Nome da pessoa de contato.", data_type="text"),
        col("EMPRESA", "Empresa", kind="input", width=24, desc="Empresa do lead (se pessoa jurídica).", data_type="text"),
        col("DOCUMENTO", "CPF/CNPJ (só números)", kind="input", width=18, fmt="text", desc="11 dígitos (CPF) ou 14 (CNPJ), sem pontuação.", data_type="text"),
        col("DOC_VALIDO", "Documento válido?", kind="formula", width=13, fmt="text",
            formula=doc_valido_formula("{c:DOCUMENTO}{r}"), desc="Validação automática de CPF/CNPJ.", data_type="text",
            cf=[CF(formula='{c:DOC_VALIDO}5="Inválido"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("TELEFONE", "Telefone", kind="input", width=16, fmt="text", desc="Telefone/WhatsApp com DDD.", data_type="text"),
        col("EMAIL", "E-mail", kind="input", width=26, desc="E-mail do contato.", data_type="text"),
        col("ORIGEM", "Origem", kind="input", width=16, fmt="text", validation=vlist("ORIGEM_LEAD"), required=True, desc="Canal de origem do lead.", data_type="text"),
        col("CAMPANHA", "ID Campanha", kind="input", width=13, fmt="text", desc="Campanha de marketing relacionada (opcional).", cf=[cf_fk("CAMPANHA", "MKT_CAMPANHAS", "ID_CAMPANHA")], data_type="text", relation="MKT_CAMPANHAS.ID_CAMPANHA"),
        col("SEGMENTO", "Segmento", kind="input", width=15, fmt="text", validation=vlist("SEGMENTO"), desc="Segmento econômico.", data_type="text"),
        col("CIDADE", "Cidade", kind="input", width=18, desc="Cidade do lead.", data_type="text"),
        col("UF", "UF", kind="input", width=7, fmt="text", validation=vlist("UF"), desc="Estado do lead.", data_type="text"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Pessoa responsável pelo lead.", data_type="text"),
        col("INTERESSE", "Interesse", kind="input", width=30, desc="Produto/serviço de interesse ou necessidade.", data_type="text"),
        col("VALOR_POTENCIAL", "Valor potencial (R$)", kind="input", width=15, fmt="money", validation=vnum(0), desc="Valor estimado do negócio.", data_type="money"),
        col("PRIORIDADE", "Prioridade", kind="input", width=11, fmt="text", validation=vlist("PRIORIDADE"), desc="Prioridade do lead.", data_type="text"),
        col("ESTAGIO", "Estágio", kind="input", width=18, fmt="text", validation=vlist("ESTAGIO_PIPELINE"), required=True, desc="Etapa atual no pipeline comercial.", data_type="text"),
        col("PROBABILIDADE", "Probabilidade", kind="formula", width=12, fmt="pct",
            formula='=IF({c:ID_LEAD}{r}="","",IFERROR(INDEX({rng:CRM_PIPELINE.PROBABILIDADE},MATCH({c:ESTAGIO}{r},{rng:CRM_PIPELINE.ESTAGIO},0)),0))',
            desc="Probabilidade do estágio (tabela CRM_PIPELINE).", data_type="percent"),
        col("VALOR_PONDERADO", "Valor ponderado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_LEAD}{r}="","",IFERROR({c:VALOR_POTENCIAL}{r}*{c:PROBABILIDADE}{r},0))',
            desc="Valor potencial × probabilidade do estágio.", data_type="money"),
        col("SITUACAO", "Situação", kind="input", width=14, fmt="text", validation=vlist("STATUS_LEAD"), required=True, desc="Situação do lead.", data_type="text",
            cf=[CF(formula='OR({c:SITUACAO}5="Convertido")', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:SITUACAO}5="Perdido",{c:SITUACAO}5="Descartado")', fill=RED_FILL, font_color=RED_FONT)]),
        col("DATA_CONVERSAO", "Data de conversão", kind="input", width=12, fmt="date", validation=vdate(), desc="Data de conversão em cliente ou fechamento.", data_type="date"),
        col("ID_CLIENTE", "ID Cliente convertido", kind="input", width=13, fmt="text", desc="Cliente gerado após a conversão.", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("DIAS_EM_ABERTO", "Dias em aberto", kind="formula", width=10, fmt="int",
            formula='=IF(OR({c:ID_LEAD}{r}="",NOT(ISNUMBER({c:DATA_ENTRADA}{r}))),"",IF(ISNUMBER({c:DATA_CONVERSAO}{r}),{c:DATA_CONVERSAO}{r}-{c:DATA_ENTRADA}{r},DATA_REFERENCIA-{c:DATA_ENTRADA}{r}))',
            desc="Dias entre a entrada e a conversão (ou a data de referência).", data_type="number"),
        col("OBSERVACOES", "Observações", kind="input", width=40, desc="Anotações e histórico resumido.", data_type="text"),
    ]
    return SheetDef(
        "CRM_LEADS", "CRM — LEADS", "crm",
        "Cadastro de leads e oportunidades. Cada linha é um lead; estágio alimenta o pipeline e as probabilidades ponderam o valor potencial.",
        cols, capacity=1000, tab_color="56606E", notes="Preencha primeiro o ID e a data. Campos obrigatórios vazios ficam destacados em amarelo.",
    )


def sheet_crm_clientes() -> SheetDef:
    cols = [
        col("ID_CLIENTE", "ID Cliente", kind="input", width=13, fmt="text", required=True, desc="Identificador único do cliente (ex.: CLI-0001).", example="CLI-0001", data_type="text"),
        col("TIPO_PESSOA", "Tipo de pessoa", kind="input", width=14, fmt="text", validation=vlist("TIPO_PESSOA"), required=True, desc="Pessoa Física ou Jurídica.", data_type="text"),
        col("NOME", "Nome / Razão social", kind="input", width=30, required=True, desc="Nome completo ou razão social.", data_type="text"),
        col("NOME_FANTASIA", "Nome fantasia", kind="input", width=24, desc="Nome comercial.", data_type="text"),
        col("DOCUMENTO", "CPF/CNPJ (só números)", kind="input", width=18, fmt="text", desc="11 dígitos (CPF) ou 14 (CNPJ), sem pontuação.", data_type="text"),
        col("DOC_VALIDO", "Documento válido?", kind="formula", width=13, fmt="text",
            formula=doc_valido_formula("{c:DOCUMENTO}{r}"), desc="Validação automática dos dígitos verificadores.", data_type="text",
            cf=[CF(formula='{c:DOC_VALIDO}5="Inválido"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("INSCRICAO_ESTADUAL", "Inscrição estadual", kind="input", width=16, fmt="text", desc="IE ou ISENTO.", data_type="text"),
        col("EMAIL", "E-mail", kind="input", width=26, desc="E-mail principal.", data_type="text"),
        col("TELEFONE", "Telefone", kind="input", width=16, fmt="text", desc="Telefone com DDD.", data_type="text"),
        col("CONTATO", "Pessoa de contato", kind="input", width=20, desc="Contato responsável na empresa.", data_type="text"),
        col("LOGRADOURO", "Logradouro", kind="input", width=26, desc="Rua, avenida etc.", data_type="text"),
        col("NUMERO", "Número", kind="input", width=9, desc="Número.", data_type="text"),
        col("COMPLEMENTO", "Complemento", kind="input", width=14, desc="Sala, andar, bloco.", data_type="text"),
        col("BAIRRO", "Bairro", kind="input", width=16, desc="Bairro.", data_type="text"),
        col("CIDADE", "Cidade", kind="input", width=18, desc="Cidade.", data_type="text"),
        col("UF", "UF", kind="input", width=7, fmt="text", validation=vlist("UF"), desc="Estado.", data_type="text"),
        col("CEP", "CEP", kind="input", width=11, fmt="text", desc="CEP (8 dígitos).", data_type="text"),
        col("SEGMENTO", "Segmento", kind="input", width=15, fmt="text", validation=vlist("SEGMENTO"), desc="Segmento econômico.", data_type="text"),
        col("CLASSIFICACAO", "Classificação", kind="input", width=11, fmt="text", validation=vlist("CLASSIFICACAO_CLIENTE"), desc="Classificação gerencial A–D.", data_type="text"),
        col("ORIGEM", "Origem", kind="input", width=16, fmt="text", validation=vlist("ORIGEM_LEAD"), desc="Origem do cliente.", data_type="text"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Responsável pelo relacionamento.", data_type="text"),
        col("DATA_CADASTRO", "Data de cadastro", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de inclusão do cliente.", data_type="date"),
        col("SITUACAO", "Situação", kind="input", width=12, fmt="text", validation=vlist("SITUACAO_CADASTRO"), required=True, desc="Situação cadastral.", data_type="text",
            cf=[CF(formula='{c:SITUACAO}5="Ativo"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:SITUACAO}5="Cancelado",{c:SITUACAO}5="Inativo")', fill=YEL_FILL, font_color=YEL_FONT)]),
        col("QTD_COMPRAS", "Qtd. compras", kind="formula", width=10, fmt="int",
            formula='=IF({c:ID_CLIENTE}{r}="","",COUNTIFS({rng:VEN_PEDIDOS.ID_CLIENTE},{c:ID_CLIENTE}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))',
            desc="Quantidade de pedidos faturados/entregues do cliente.", data_type="number"),
        col("TOTAL_COMPRADO", "Total comprado (R$)", kind="formula", width=15, fmt="money",
            formula='=IF({c:ID_CLIENTE}{r}="","",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.ID_CLIENTE},{c:ID_CLIENTE}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))',
            desc="Receita líquida acumulada do cliente em pedidos faturados/entregues.", data_type="money"),
        col("TICKET_MEDIO", "Ticket médio (R$)", kind="formula", width=14, fmt="money",
            formula='=IF(OR({c:ID_CLIENTE}{r}="",{c:QTD_COMPRAS}{r}=0),"",{c:TOTAL_COMPRADO}{r}/{c:QTD_COMPRAS}{r})',
            desc="Total comprado dividido pela quantidade de compras.", data_type="money"),
        col("ULTIMA_COMPRA", "Última compra", kind="formula", width=12, fmt="date",
            formula='=IF({c:ID_CLIENTE}{r}="","",IF(SUMPRODUCT(MAX(({rng:VEN_PEDIDOS.ID_CLIENTE}={c:ID_CLIENTE}{r})*({rng:VEN_PEDIDOS.FATURADO}="Sim")*({rng:VEN_PEDIDOS.DATA})))=0,"",SUMPRODUCT(MAX(({rng:VEN_PEDIDOS.ID_CLIENTE}={c:ID_CLIENTE}{r})*({rng:VEN_PEDIDOS.FATURADO}="Sim")*({rng:VEN_PEDIDOS.DATA})))))',
            desc="Data do último pedido faturado/entregue do cliente.", data_type="date"),
        col("DIAS_SEM_COMPRAR", "Dias sem comprar", kind="formula", width=11, fmt="int",
            formula='=IF(OR({c:ID_CLIENTE}{r}="",NOT(ISNUMBER({c:ULTIMA_COMPRA}{r}))),"",DATA_REFERENCIA-{c:ULTIMA_COMPRA}{r})',
            desc="Dias desde a última compra até a data de referência.", data_type="number"),
        col("FREQUENCIA_MEDIA", "Frequência média (dias)", kind="formula", width=12, fmt="int",
            formula='=IF(OR({c:ID_CLIENTE}{r}="",{c:QTD_COMPRAS}{r}=0,NOT(ISNUMBER({c:DATA_CADASTRO}{r}))),"",(DATA_REFERENCIA-{c:DATA_CADASTRO}{r})/{c:QTD_COMPRAS}{r})',
            desc="Intervalo médio aproximado entre compras (dias desde o cadastro ÷ quantidade de compras).", data_type="number"),
        col("SITUACAO_RELACIONAMENTO", "Relacionamento", kind="formula", width=18, fmt="text",
            formula='=IF({c:ID_CLIENTE}{r}="","",IF({c:SITUACAO}{r}<>"Ativo",{c:SITUACAO}{r},IF(NOT(ISNUMBER({c:ULTIMA_COMPRA}{r})),"Sem compras",IF({c:DIAS_SEM_COMPRAR}{r}>180,"Inativo (>180 dias)","Ativo"))))',
            desc="Leitura gerencial do relacionamento: ativo, inativo (>180 dias) ou sem compras.", data_type="text",
            cf=[CF(formula='{c:SITUACAO_RELACIONAMENTO}5="Ativo"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='{c:SITUACAO_RELACIONAMENTO}5="Inativo (>180 dias)"', fill=YEL_FILL, font_color=YEL_FONT),
                CF(formula='{c:SITUACAO_RELACIONAMENTO}5="Sem compras"', fill=BLU_FILL, font_color=BLU_FONT)]),
        col("OBSERVACOES", "Observações", kind="input", width=40, desc="Anotações gerais.", data_type="text"),
    ]
    return SheetDef(
        "CRM_CLIENTES", "CRM — CLIENTES", "crm",
        "Cadastro único de clientes (pessoas físicas e jurídicas). Histórico de compras, ticket médio, última compra e relacionamento são calculados a partir dos pedidos.",
        cols, capacity=1000, tab_color="56606E", notes="O histórico de compras é derivado de VEN_PEDIDOS; não digite valores nas colunas de fórmula.",
    )


def sheet_crm_atividades() -> SheetDef:
    cols = [
        col("ID_ATIVIDADE", "ID Atividade", kind="input", width=13, fmt="text", required=True, desc="Identificador único da atividade (ex.: AT-0001).", example="AT-0001", data_type="text"),
        col("DATA", "Data", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data de registro/realização.", data_type="date"),
        col("TIPO", "Tipo", kind="input", width=13, fmt="text", validation=vlist("TIPO_ATIVIDADE"), required=True, desc="Tarefa, reunião, retorno, follow-up, ligação ou e-mail.", data_type="text"),
        col("ASSUNTO", "Assunto", kind="input", width=28, required=True, desc="Resumo da atividade.", data_type="text"),
        col("ID_LEAD", "ID Lead", kind="input", width=12, fmt="text", desc="Lead relacionado (opcional).", cf=[cf_fk("ID_LEAD", "CRM_LEADS", "ID_LEAD")], data_type="text", relation="CRM_LEADS.ID_LEAD"),
        col("ID_CLIENTE", "ID Cliente", kind="input", width=12, fmt="text", desc="Cliente relacionado (opcional).", cf=[cf_fk("ID_CLIENTE", "CRM_CLIENTES", "ID_CLIENTE")], data_type="text", relation="CRM_CLIENTES.ID_CLIENTE"),
        col("RESPONSAVEL", "Responsável", kind="input", width=18, desc="Responsável pela atividade.", data_type="text"),
        col("PRIORIDADE", "Prioridade", kind="input", width=11, fmt="text", validation=vlist("PRIORIDADE"), desc="Prioridade.", data_type="text"),
        col("STATUS", "Situação", kind="input", width=14, fmt="text", validation=vlist("STATUS_ATIVIDADE"), required=True, desc="Situação da atividade.", data_type="text",
            cf=[CF(formula='{c:STATUS}5="Concluída"', fill=GRN_FILL, font_color=GRN_FONT),
                CF(formula='OR({c:STATUS}5="Cancelada")', fill=RED_FILL, font_color=RED_FONT)]),
        col("PRAZO", "Prazo", kind="input", width=12, fmt="date", validation=vdate(), required=True, desc="Data limite para conclusão.", data_type="date"),
        col("DATA_CONCLUSAO", "Data de conclusão", kind="input", width=12, fmt="date", validation=vdate(), desc="Data em que a atividade foi concluída.", data_type="date"),
        col("DESCRICAO", "Descrição / histórico", kind="input", width=44, desc="Detalhes do contato e próximos passos.", data_type="text"),
        col("ATRASADA", "Atrasada?", kind="formula", width=10, fmt="text",
            formula='=IF({c:ID_ATIVIDADE}{r}="","",IF(AND({c:STATUS}{r}<>"Concluída",{c:STATUS}{r}<>"Cancelada",ISNUMBER({c:PRAZO}{r}),{c:PRAZO}{r}<DATA_REFERENCIA),"Sim","Não"))',
            desc="Sim quando o prazo venceu e a atividade não foi concluída/cancelada.", data_type="text",
            cf=[CF(formula='{c:ATRASADA}5="Sim"', fill=RED_FILL, font_color=RED_FONT, stop_if_true=True)]),
        col("DIAS_ATRASO", "Dias de atraso", kind="formula", width=10, fmt="int",
            formula='=IF({c:ATRASADA}{r}="Sim",DATA_REFERENCIA-{c:PRAZO}{r},0)',
            desc="Dias corridos de atraso.", data_type="number"),
        col("OBSERVACOES", "Observações", kind="input", width=34, desc="Informações complementares.", data_type="text"),
    ]
    return SheetDef(
        "CRM_ATIVIDADES", "CRM — ATIVIDADES E FOLLOW-UPS", "crm",
        "Tarefas, reuniões, retornos, ligações e e-mails. Atividades com prazo vencido e não concluídas são sinalizadas como atrasadas.",
        cols, capacity=1200, tab_color="56606E", notes="Use um registro por atividade. O atraso considera a DATA_REFERENCIA configurada em 00_CONFIG.",
    )


def crm_sheets() -> list[SheetDef]:
    return [sheet_crm_pipeline(), sheet_crm_leads(), sheet_crm_clientes(), sheet_crm_atividades()]
