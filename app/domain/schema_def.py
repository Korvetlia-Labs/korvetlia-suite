"""Contrato canonico de dados da Korvetlia Suite (fonte unica de verdade).

Este modulo define TODAS as entidades canonicas (`.schema` §8.4), seus campos,
enums e relacoes. A partir dele sao gerados:
  - schema/*.json (schema.json, data_dictionary.json, enums.json,
    relationships.json, schema_version.json) via scripts/generate_schema.py;
  - o DDL SQLite (schema/migrations/0001_initial.sql);
  - as tabelas tecnicas da planilha universal (workbook builder).

Regras (secao 8.3 da especificacao):
  - chave primaria = UUID persistente (`id`); `codigo` legivel e secundario e unico;
  - valores monetarios = `money_cents` (inteiro em centavos) no SQLite/banco;
    na planilha sao celulas numericas em unidades monetarias (2 casas);
  - datas/horas reais; textos com validacao anti formula-injection na escrita;
  - cabecalho e itens separados (vendas/orcamentos/pedidos/compras);
  - titulos separados de liquidacoes; competencia separada de caixa;
  - metadados created_at/updated_at em todas as entidades;
  - exclusao lógica via `arquivado` (preserva historico).

Tipos de campo:
  uuid, code, text, longtext, int, money_cents, decimal, percent, date,
  datetime, time, bool, email, phone, url, enum:<EnumName>, fk:<ENTIDADE>
"""

SCHEMA_VERSION = "1.0.0"


def F(name, type_, required=False, default=None, desc="", unique=False):
    return {
        "name": name,
        "type": type_,
        "required": bool(required),
        "default": default,
        "description": desc,
        "unique": bool(unique),
    }


STD = [
    F("created_at", "datetime", required=True, desc="Data/hora de criacao (UTC ISO 8601)."),
    F("updated_at", "datetime", required=True, desc="Data/hora da ultima atualizacao (UTC ISO 8601)."),
    F("arquivado", "bool", default=False, desc="Exclusao logica: preserva historico e referencias."),
]

ENUMS = {
    "StatusRegistro": ["ATIVO", "INATIVO", "ARQUIVADO"],
    "TipoPessoa": ["FISICA", "JURIDICA"],
    "SimNao": ["NAO", "SIM"],
    "StatusCliente": ["PROSPECT", "NOVO", "ATIVO", "RECORRENTE", "INATIVO", "VIP",
                      "CORPORATIVO", "INADIMPLENTE", "RECUPERACAO", "PERDIDO"],
    "OrigemContato": ["INDICACAO", "SITE", "REDES_SOCIAIS", "FEIRA", "LIGACAO",
                      "WHATSAPP", "E-MAIL", "ANUNCIO", "VENDEDOR", "OUTRO"],
    "StatusLead": ["NOVO", "EM_CONTATO", "QUALIFICADO", "DESQUALIFICADO", "CONVERTIDO"],
    "EtapaPipeline": ["LEAD_RECEBIDO", "QUALIFICADO", "PRIMEIRO_CONTATO",
                     "NECESSIDADE_IDENTIFICADA", "ORCAMENTO_SOLICITADO",
                     "ORCAMENTO_PREPARADO", "PROPOSTA_ENVIADA", "NEGOCIACAO",
                     "AGUARDANDO_APROVACAO", "GANHO", "PERDIDO", "POS_VENDA"],
    "ProbabilidadePadrao": ["0", "10", "25", "50", "75", "90", "100"],
    "TipoInteracao": ["LIGACAO", "MENSAGEM", "REUNIAO", "EMAIL", "PROPOSTA",
                      "VENDA", "SERVICO", "PAGAMENTO", "RECLAMACAO", "SOLICITACAO", "NOTA"],
    "Prioridade": ["BAIXA", "NORMAL", "ALTA", "URGENTE"],
    "StatusTarefa": ["PENDENTE", "EM_ANDAMENTO", "CONCLUIDA", "CANCELADA", "ATRASADA"],
    "TipoCatalogo": ["PRODUTO_FISICO", "PRODUTO_DIGITAL", "SERVICO", "PACOTE", "COMBO",
                     "ASSINATURA", "LICENCA", "CONSULTORIA", "SERVICO_RECORRENTE", "ENCOMENDA"],
    "StatusCatalogo": ["ATIVO", "INATIVO", "DESCONTINUADO"],
    "StatusVenda": ["ORCAMENTO", "CONFIRMADA", "FATURADA", "ENTREGUE", "CANCELADA", "DEVOLVIDA"],
    "StatusOrcamento": ["RASCUNHO", "ENVIADO", "APROVADO", "RECUSADO", "EXPIRADO", "CONVERTIDO", "CANCELADO"],
    "StatusPedido": ["ABERTO", "CONFIRMADO", "SEPARACAO", "ENVIADO", "ENTREGUE", "CANCELADO", "DEVOLVIDO"],
    "TipoTitulo": ["RECEBER", "PAGAR"],
    "StatusTitulo": ["ABERTO", "PARCIAL", "QUITADO", "CANCELADO", "ESTORNADO"],
    "TipoLancamentoFinanceiro": ["RECEITA", "DESPESA", "TRANSFERENCIA", "APORTE", "RETIRADA", "PROLABORE"],
    "TipoMovimentacaoEstoque": ["ENTRADA", "SAIDA", "PERDA", "AVARIA", "DEVOLUCAO",
                                "AJUSTE", "TRANSFERENCIA", "INVENTARIO"],
    "StatusCompra": ["SOLICITADA", "COTACAO", "PEDIDO", "RECEBIDA_PARCIAL", "RECEBIDA", "CANCELADA"],
    "StatusAgendamento": ["AGENDADO", "CONFIRMADO", "CONCLUIDO", "CANCELADO", "FALTOU", "REAGENDADO"],
    "StatusOrdemServico": ["ABERTA", "EM_EXECUCAO", "CONCLUIDA", "ENTREGUE", "CANCELADA"],
    "VinculoEquipe": ["CLT", "PJ", "PRESTADOR", "SOCIO", "ESTAGIARIO", "FREELA"],
    "StatusEquipe": ["ATIVO", "FERIAS", "AFASTADO", "DESLIGADO"],
    "StatusCampanha": ["PLANEJADA", "ATIVA", "PAUSADA", "ENCERRADA"],
    "StatusPosVenda": ["ABERTO", "EM_ANALISE", "RESOLVIDO", "ENCERRADO"],
    "TipoDocumento": ["PROPOSTA", "ORCAMENTO", "CONTRATO", "RECIBO", "RELATORIO",
                      "COMPROVANTE", "CARTA", "ATA", "FICHA", "OUTRO"],
    "StatusDocumentoGerado": ["RASCUNHO", "FINALIZADO", "CANCELADO"],
    "TipoTemplate": ["PLANILHA", "FORMULARIO", "DASHBOARD", "SISTEMA_COMPOSTO", "DOCUMENTO"],
    "Complexidade": ["BASICA", "INTERMEDIARIA", "AVANCADA"],
    "TipoCampoDinamico": ["TEXTO_CURTO", "TEXTO_LONGO", "INTEIRO", "DECIMAL", "MOEDA",
                          "PERCENTUAL", "DATA", "HORARIO", "DATA_HORA", "SIM_NAO",
                          "LISTA_UNICA", "LISTA_MULTIPLA", "REFERENCIA_ENTIDADE",
                          "CALCULADO", "OBSERVACAO", "ENDERECO", "LINK"],
    "TipoComponenteKit": ["DOCUMENTO", "FORMULARIO", "CHECKLIST", "POP", "BRIEFING",
                          "ROTEIRO", "MENSAGEM", "PLANO_ACAO", "MANUAL", "TREINAMENTO", "TAREFA"],
    "CategoriaKit": ["ADMINISTRATIVO", "COMERCIAL", "FINANCEIRO", "COMPRAS", "ESTOQUE",
                     "SERVICOS", "PROJETOS", "MARKETING", "EQUIPE", "ONBOARDING", "QUALIDADE"],
    "StatusExecucaoKit": ["NAO_INICIADO", "PREPARACAO", "EM_ANDAMENTO",
                          "AGUARDANDO_INFORMACAO", "AGUARDANDO_APROVACAO", "BLOQUEADO",
                          "PENDENTE", "CONCLUIDO", "CANCELADO", "ARQUIVADO"],
    "StatusItemChecklist": ["PENDENTE", "FEITO", "NAO_APLICAVEL", "BLOQUEADO"],
    "TipoCampoFormulario": ["TEXTO_CURTO", "TEXTO_LONGO", "INTEIRO", "DECIMAL", "MOEDA",
                            "DATA", "HORARIO", "DATA_HORA", "SIM_NAO", "LISTA_UNICA",
                            "LISTA_MULTIPLA", "REFERENCIA_ENTIDADE", "OBSERVACAO"],
    "TipoEtapaPop": ["PREPARACAO", "EXECUCAO", "VERIFICACAO", "REGISTRO", "ENTREGA"],
    "MoedaISO": ["BRL", "USD", "EUR", "GBP", "ARS", "MXN", "COP", "CLP", "PEN", "UYU"],
    "RegraComissaoTipo": ["PERCENTUAL_VENDA", "PERCENTUAL_MARGEM", "VALOR_FIXO", "META_BONUS"],
    "CanalMarketing": ["SITE", "INSTAGRAM", "WHATSAPP", "GOOGLE", "MARKETPLACE",
                       "E-MAIL", "INDICACAO", "PRESENCIAL", "OUTRO"],
    "Frequencia": ["DIARIA", "SEMANAL", "QUINZENAL", "MENSAL", "TRIMESTRAL", "ANUAL", "UNICA"],
}

# Entidade -> (prefixo do codigo legivel, rotulo, campos proprios)
ENTITIES = {}


def _ent(name, prefix, label, fields):
    ENTITIES[name] = {"prefix": prefix, "label": label, "fields": fields + STD}


_ent("EMPRESA_CONFIG", "CFG", "Configuracao da empresa", [
    F("nome_empresa", "text", required=True),
    F("nome_fantasia", "text"), F("tipo_pessoa", "enum:TipoPessoa"),
    F("documento", "text", desc="CPF ou CNPJ (somente digitos; validado no pacote BR)."),
    F("email", "email"), F("telefone", "phone"), F("cep", "text"),
    F("endereco", "text"), F("cidade", "text"), F("uf", "text"),
    F("moeda_padrao", "enum:MoedaISO", default="BRL"),
    F("idioma_padrao", "text", default="pt-BR", desc="BCP-47: pt-BR, en-US, es-419."),
    F("fuso_horario", "text", default="America/Sao_Paulo"),
    F("modo_avancado", "bool", default=False),
    F("tema", "enum:StatusRegistro", desc="Reservado p/ temas claro/escuro/automatico (UI)."),
])
_ent("CONFIG_CATEGORIAS", "CAT", "Categorias configuraveis", [
    F("nome", "text", required=True), F("tipo", "text", required=True,
    desc="Ex.: CLIENTE, PRODUTO, FINANCEIRO, TAREFA."), F("descricao", "longtext")])
_ent("CONFIG_STATUS", "STA", "Status configuraveis", [
    F("nome", "text", required=True), F("entidade", "text", required=True),
    F("cor_sugerida", "text"), F("ordem", "int", default=0)])
_ent("CONFIG_LISTAS", "LST", "Listas configuraveis", [
    F("nome", "text", required=True, unique=True), F("descricao", "longtext"),
    F("valores_json", "longtext", required=True, desc="JSON: lista de opcoes.")])
_ent("CONFIG_CAMPOS_PERSONALIZADOS", "CMP", "Campos personalizados", [
    F("entidade", "text", required=True), F("nome_campo", "text", required=True),
    F("rotulo", "text", required=True), F("tipo", "enum:TipoCampoDinamico", required=True),
    F("obrigatorio", "bool", default=False), F("opcoes_json", "longtext")])
_ent("ID_RESERVAS", "RES", "Reserva de IDs da planilha", [
    F("prefixo", "text", required=True), F("proximo_numero", "int", required=True, default=1),
    F("observacao", "text")])

_ent("CLIENTES", "CLI", "Clientes", [
    F("nome", "text", required=True), F("tipo_pessoa", "enum:TipoPessoa", required=True),
    F("documento", "text", desc="CPF/CNPJ conforme pacote regional."),
    F("email", "email"), F("telefone", "phone"), F("whatsapp", "phone"),
    F("site", "url"), F("cep", "text"), F("endereco", "text"), F("cidade", "text"),
    F("uf", "text"), F("pais", "text", default="BR"),
    F("segmento", "text", desc="Segmento de negocio do cliente."),
    F("categoria", "text"), F("origem", "enum:OrigemContato"),
    F("status", "enum:StatusCliente", default="PROSPECT"),
    F("responsavel_id", "fk:EQUIPE"), F("preferencia_contato", "text"),
    F("consentimento_contato", "bool", default=False),
    F("limite_credito_cents", "money_cents", default=0),
    F("indicado_por_id", "fk:CLIENTES"), F("observacoes", "longtext"),
    F("recorrencia_dias", "int", desc="Janela de recorrencia (dias) p/ segmentacao RFM simplificada."),
    F("etiquetas", "text", desc="Etiquetas separadas por virgula.")])
_ent("CONTATOS", "CON", "Contatos", [
    F("cliente_id", "fk:CLIENTES", required=True),
    F("nome", "text", required=True), F("cargo", "text"),
    F("telefone", "phone"), F("whatsapp", "phone"), F("email", "email"),
    F("data_nascimento", "date"), F("principal", "bool", default=False),
    F("observacoes", "longtext")])
_ent("LEADS", "LEA", "Leads", [
    F("nome", "text", required=True), F("empresa", "text"),
    F("telefone", "phone"), F("whatsapp", "phone"), F("email", "email"),
    F("origem", "enum:OrigemContato"), F("campanha_id", "fk:CAMPANHAS"),
    F("status", "enum:StatusLead", default="NOVO"),
    F("responsavel_id", "fk:EQUIPE"), F("cliente_id", "fk:CLIENTES",
    desc="Preenchido na conversao."),
    F("necessidade", "longtext"), F("valor_estimado_cents", "money_cents"),
    F("data_primeiro_contato", "datetime"), F("data_qualificacao", "datetime"),
    F("motivo_desqualificacao", "text"), F("observacoes", "longtext")])
_ent("OPORTUNIDADES", "OPP", "Oportunidades (pipeline)", [
    F("titulo", "text", required=True), F("cliente_id", "fk:CLIENTES"),
    F("contato_id", "fk:CONTATOS"), F("lead_id", "fk:LEADS"),
    F("etapa", "enum:EtapaPipeline", default="LEAD_RECEBIDO", required=True),
    F("valor_estimado_cents", "money_cents", default=0),
    F("probabilidade_pct", "percent", default=0),
    F("data_abertura", "date"), F("data_previsao_fechamento", "date"),
    F("data_fechamento", "date"), F("responsavel_id", "fk:EQUIPE"),
    F("origem", "enum:OrigemContato"), F("concorrente", "text"),
    F("campanha_id", "fk:CAMPANHAS"), F("motivo_perda", "text"),
    F("proxima_acao", "text"), F("data_proximo_followup", "datetime"),
    F("orcamento_id", "fk:ORCAMENTOS"), F("observacoes", "longtext")])
_ent("INTERACOES", "INT", "Interacoes / historico", [
    F("tipo", "enum:TipoInteracao", required=True),
    F("cliente_id", "fk:CLIENTES"), F("contato_id", "fk:CONTATOS"),
    F("oportunidade_id", "fk:OPORTUNIDADES"), F("lead_id", "fk:LEADS"),
    F("responsavel_id", "fk:EQUIPE"), F("data_hora", "datetime", required=True),
    F("resumo", "longtext", required=True), F("resultado", "text"),
    F("proxima_acao", "text"), F("data_followup", "datetime")])
_ent("TAREFAS", "TAR", "Tarefas", [
    F("titulo", "text", required=True), F("descricao", "longtext"),
    F("status", "enum:StatusTarefa", default="PENDENTE"),
    F("prioridade", "enum:Prioridade", default="NORMAL"),
    F("responsavel_id", "fk:EQUIPE"), F("cliente_id", "fk:CLIENTES"),
    F("projeto_id", "fk:PROJETOS"), F("kit_execucao_id", "fk:KIT_EXECUCOES"),
    F("data_inicio", "date"), F("data_vencimento", "date"),
    F("data_conclusao", "datetime"), F("recorrencia", "enum:Frequencia", default="UNICA"),
    F("horas_estimadas", "decimal", default=0), F("horas_reais", "decimal", default=0)])
_ent("FIDELIDADE", "FID", "Fidelidade e pontos", [
    F("cliente_id", "fk:CLIENTES", required=True),
    F("pontos", "int", default=0), F("nivel", "text", default="BASE"),
    F("beneficio", "text"), F("data_adesao", "date"),
    F("saldo_credito_cents", "money_cents", default=0),
    F("historico_json", "longtext", desc="Lancamentos de pontos/creditos (JSON).")])

_ent("PRODUTOS", "PRO", "Produtos", [
    F("nome", "text", required=True), F("sku", "text", unique=True),
    F("codigo_barras", "text"), F("tipo", "enum:TipoCatalogo", default="PRODUTO_FISICO"),
    F("descricao", "longtext"), F("categoria", "text"), F("marca", "text"),
    F("modelo", "text"), F("unidade", "text", default="UN"),
    F("fornecedor_id", "fk:FORNECEDORES"),
    F("custo_unitario_cents", "money_cents", default=0),
    F("frete_unitario_cents", "money_cents", default=0),
    F("custos_adicionais_cents", "money_cents", default=0),
    F("preco_venda_cents", "money_cents", default=0),
    F("estoque_minimo", "decimal", default=0), F("estoque_maximo", "decimal", default=0),
    F("estoque_seguranca", "decimal", default=0),
    F("local_id", "fk:LOCAIS_ESTOQUE"), F("lote_padrao", "text"),
    F("validade_dias", "int"), F("numero_serie_aplicavel", "bool", default=False),
    F("status", "enum:StatusCatalogo", default="ATIVO"), F("foto_ref", "text")])
_ent("SERVICOS", "SER", "Servicos", [
    F("nome", "text", required=True), F("codigo_interno", "text", unique=True),
    F("tipo", "enum:TipoCatalogo", default="SERVICO"),
    F("descricao", "longtext"), F("categoria", "text"),
    F("duracao_minutos", "int", default=0),
    F("mao_obra_cents", "money_cents", default=0),
    F("materiais_cents", "money_cents", default=0),
    F("custos_indiretos_cents", "money_cents", default=0),
    F("preco_venda_cents", "money_cents", default=0),
    F("profissional_id", "fk:EQUIPE"),
    F("comissao_pct", "percent", default=0),
    F("disponibilidade", "text"), F("status", "enum:StatusCatalogo", default="ATIVO")])
_ent("PACOTES", "PCT", "Pacotes e combos", [
    F("nome", "text", required=True), F("descricao", "longtext"),
    F("preco_venda_cents", "money_cents", default=0),
    F("status", "enum:StatusCatalogo", default="ATIVO")])
_ent("PACOTE_ITENS", "PCI", "Itens de pacote", [
    F("pacote_id", "fk:PACOTES", required=True),
    F("produto_id", "fk:PRODUTOS"), F("servico_id", "fk:SERVICOS"),
    F("quantidade", "decimal", default=1), F("obrigatorio", "bool", default=True)])
_ent("VENDAS", "VEN", "Vendas", [
    F("cliente_id", "fk:CLIENTES"), F("oportunidade_id", "fk:OPORTUNIDADES"),
    F("vendedor_id", "fk:EQUIPE"), F("orcamento_origem_id", "fk:ORCAMENTOS"),
    F("data", "date", required=True), F("status", "enum:StatusVenda", default="CONFIRMADA"),
    F("canal", "enum:CanalMarketing"), F("campanha_id", "fk:CAMPANHAS"),
    F("desconto_cents", "money_cents", default=0),
    F("acrescimo_cents", "money_cents", default=0),
    F("frete_cents", "money_cents", default=0),
    F("impostos_estimados_cents", "money_cents", default=0),
    F("forma_pagamento", "text"), F("numero_parcelas", "int", default=1),
    F("snapshot_json", "longtext", desc="Retrato imutavel dos itens/precos apos finalizar."),
    F("observacoes", "longtext")])
_ent("ITENS_VENDA", "IVN", "Itens de venda", [
    F("venda_id", "fk:VENDAS", required=True),
    F("produto_id", "fk:PRODUTOS"), F("servico_id", "fk:SERVICOS"),
    F("descricao_snapshot", "text"), F("quantidade", "decimal", required=True, default=1),
    F("unidade", "text", default="UN"),
    F("preco_unitario_cents", "money_cents", required=True, default=0),
    F("desconto_item_cents", "money_cents", default=0),
    F("custo_unitario_cents", "money_cents", default=0)])
_ent("ORCAMENTOS", "ORC", "Orcamentos", [
    F("cliente_id", "fk:CLIENTES"), F("oportunidade_id", "fk:OPORTUNIDADES"),
    F("vendedor_id", "fk:EQUIPE"), F("briefing_id", "fk:BRIEFINGS"),
    F("data_emissao", "date", required=True), F("data_validade", "date"),
    F("versao", "int", default=1), F("status", "enum:StatusOrcamento", default="RASCUNHO"),
    F("condicoes", "longtext"), F("prazo_execucao_dias", "int"),
    F("desconto_cents", "money_cents", default=0),
    F("frete_cents", "money_cents", default=0),
    F("snapshot_json", "longtext"), F("observacoes", "longtext")])
_ent("ITENS_ORCAMENTO", "IOR", "Itens de orcamento", [
    F("orcamento_id", "fk:ORCAMENTOS", required=True),
    F("produto_id", "fk:PRODUTOS"), F("servico_id", "fk:SERVICOS"),
    F("descricao_snapshot", "text"), F("quantidade", "decimal", required=True, default=1),
    F("unidade", "text", default="UN"),
    F("preco_unitario_cents", "money_cents", required=True, default=0),
    F("custo_unitario_cents", "money_cents", default=0)])
_ent("PEDIDOS", "PED", "Pedidos", [
    F("cliente_id", "fk:CLIENTES"), F("venda_id", "fk:VENDAS"),
    F("compra_id", "fk:COMPRAS"), F("data_pedido", "date", required=True),
    F("data_previsao", "date"), F("data_entrega", "date"),
    F("status", "enum:StatusPedido", default="ABERTO"),
    F("endereco_entrega", "text"), F("observacoes", "longtext")])

_ent("TITULOS_FINANCEIROS", "TIT", "Titulos financeiros", [
    F("tipo", "enum:TipoTitulo", required=True),
    F("descricao", "text", required=True),
    F("cliente_id", "fk:CLIENTES"), F("fornecedor_id", "fk:FORNECEDORES"),
    F("venda_id", "fk:VENDAS"), F("compra_id", "fk:COMPRAS"),
    F("categoria_id", "fk:CATEGORIAS_FINANCEIRAS"),
    F("centro_custo_id", "fk:CENTROS_CUSTO"),
    F("conta_id", "fk:CONTAS_FINANCEIRAS"),
    F("valor_total_cents", "money_cents", required=True),
    F("valor_liquido_cents", "money_cents",
    desc="Apos descontos/juros/multa provisionados (gerencial)."),
    F("data_emissao", "date"), F("data_vencimento", "date", required=True),
    F("data_competencia", "date", desc="Regime de competencia (separado do caixa)."),
    F("status", "enum:StatusTitulo", default="ABERTO"),
    F("numero_parcela", "int", default=1), F("total_parcelas", "int", default=1),
    F("titulo_pai_id", "fk:TITULOS_FINANCEIROS"),
    F("juros_pct_mes", "percent", default=0), F("multa_pct", "percent", default=0),
    F("recorrencia", "enum:Frequencia", default="UNICA"), F("observacoes", "longtext")])
_ent("LIQUIDACOES_FINANCEIRAS", "LIQ", "Liquidacoes financeiras", [
    F("titulo_id", "fk:TITULOS_FINANCEIROS", required=True),
    F("conta_id", "fk:CONTAS_FINANCEIRAS"),
    F("data_liquidacao", "date", required=True),
    F("data_caixa", "date", required=True, desc="Data de caixa (separada da competencia)."),
    F("valor_pago_cents", "money_cents", required=True),
    F("juros_cobrado_cents", "money_cents", default=0),
    F("multa_cobrada_cents", "money_cents", default=0),
    F("desconto_concedido_cents", "money_cents", default=0),
    F("forma_pagamento", "text"), F("comprovante_ref", "text"),
    F("estornada", "bool", default=False), F("observacoes", "longtext")])
_ent("CONTAS_FINANCEIRAS", "CTA", "Contas financeiras", [
    F("nome", "text", required=True), F("tipo", "text", required=True,
    desc="Ex.: CAIXA, CONTA_CORRENTE, CARTEIRA, PERMANENTE."),
    F("saldo_inicial_cents", "money_cents", default=0),
    F("limite_cents", "money_cents", default=0), F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("TRANSFERENCIAS", "TRF", "Transferencias entre contas", [
    F("conta_origem_id", "fk:CONTAS_FINANCEIRAS", required=True),
    F("conta_destino_id", "fk:CONTAS_FINANCEIRAS", required=True),
    F("valor_cents", "money_cents", required=True),
    F("data", "date", required=True), F("data_caixa", "date"),
    F("descricao", "text"),
    F("efeito_resultado", "bool", default=False,
    desc="Transferencia interna NAO eh receita/despesa (sempre falso por regra).")])
_ent("CENTROS_CUSTO", "CCU", "Centros de custo", [
    F("nome", "text", required=True, unique=True), F("descricao", "longtext")])
_ent("CATEGORIAS_FINANCEIRAS", "CFI", "Categorias financeiras", [
    F("nome", "text", required=True), F("tipo", "enum:TipoLancamentoFinanceiro", required=True),
    F("centro_custo_id", "fk:CENTROS_CUSTO"), F("descricao", "longtext")])
_ent("ORCAMENTO_FINANCEIRO", "OFI", "Orcamento financeiro (planejado x realizado)", [
    F("categoria_id", "fk:CATEGORIAS_FINANCEIRAS", required=True),
    F("centro_custo_id", "fk:CENTROS_CUSTO"),
    F("ano", "int", required=True), F("mes", "int", required=True),
    F("valor_planejado_cents", "money_cents", default=0),
    F("observacoes", "text")])
_ent("APORTES_RETIRADAS", "APR", "Aportes, retiradas e pro-labore", [
    F("tipo", "enum:TipoLancamentoFinanceiro", required=True),
    F("conta_id", "fk:CONTAS_FINANCEIRAS"),
    F("valor_cents", "money_cents", required=True),
    F("data", "date", required=True), F("data_caixa", "date"),
    F("descricao", "text", required=True),
    F("eh_despesa_operacional", "bool", default=False,
    desc="Retirada/pro-labore NAO sao despesas operacionais.")])

_ent("FORNECEDORES", "FOR", "Fornecedores", [
    F("nome", "text", required=True), F("tipo_pessoa", "enum:TipoPessoa"),
    F("documento", "text"), F("email", "email"), F("telefone", "phone"),
    F("whatsapp", "phone"), F("cep", "text"), F("endereco", "text"),
    F("cidade", "text"), F("uf", "text"), F("pais", "text", default="BR"),
    F("prazo_entrega_dias", "int"), F("avaliacao", "decimal", desc="0 a 5."),
    F("status", "enum:StatusRegistro", default="ATIVO"), F("observacoes", "longtext")])
_ent("COMPRAS", "CMP2", "Compras", [
    F("fornecedor_id", "fk:FORNECEDORES", required=True),
    F("data", "date", required=True), F("data_previsao", "date"),
    F("status", "enum:StatusCompra", default="PEDIDO"),
    F("frete_cents", "money_cents", default=0),
    F("desconto_cents", "money_cents", default=0),
    F("titulo_pagar_id", "fk:TITULOS_FINANCEIROS"),
    F("snapshot_json", "longtext"), F("observacoes", "longtext")])
_ent("ITENS_COMPRA", "ICP", "Itens de compra", [
    F("compra_id", "fk:COMPRAS", required=True),
    F("produto_id", "fk:PRODUTOS", required=True),
    F("quantidade_pedida", "decimal", required=True, default=1),
    F("quantidade_recebida", "decimal", default=0),
    F("custo_unitario_cents", "money_cents", required=True, default=0),
    F("lote", "text"), F("validade", "date")])
_ent("MOVIMENTACOES_ESTOQUE", "MOV", "Movimentacoes de estoque", [
    F("produto_id", "fk:PRODUTOS", required=True),
    F("tipo", "enum:TipoMovimentacaoEstoque", required=True),
    F("quantidade", "decimal", required=True,
    desc="Positiva em entradas; sinal definido pelo tipo nas regras."),
    F("custo_unitario_cents", "money_cents", default=0),
    F("local_id", "fk:LOCAIS_ESTOQUE"), F("lote", "text"),
    F("data_hora", "datetime", required=True),
    F("referencia_tipo", "text", desc="Ex.: VENDA, COMPRA, AJUSTE."),
    F("referencia_id", "fk:VENDAS", desc="Referencia generica principal (venda)."),
    F("compra_id", "fk:COMPRAS"), F("responsavel_id", "fk:EQUIPE"),
    F("observacao", "text")])
_ent("LOCAIS_ESTOQUE", "LOC", "Locais de estoque", [
    F("nome", "text", required=True, unique=True), F("descricao", "text")])
_ent("LOTES", "LOT", "Lotes", [
    F("produto_id", "fk:PRODUTOS", required=True), F("codigo_lote", "text", required=True),
    F("data_validade", "date"), F("quantidade_inicial", "decimal", default=0),
    F("numero_serie", "text")])

_ent("EQUIPE", "EQI", "Equipe", [
    F("nome", "text", required=True), F("cargo", "text"), F("funcao", "text"),
    F("vinculo", "enum:VinculoEquipe"), F("status", "enum:StatusEquipe", default="ATIVO"),
    F("email", "email"), F("telefone", "phone"), F("whatsapp", "phone"),
    F("especialidades", "text"), F("disponibilidade", "longtext"),
    F("salario_cents", "money_cents", default=0),
    F("data_admissao", "date"), F("cliente_fornecedor_ref", "text"),
    F("observacoes", "longtext")])
_ent("REGRAS_COMISSAO", "RCF", "Regras de comissao", [
    F("nome", "text", required=True),
    F("tipo", "enum:RegraComissaoTipo", required=True),
    F("valor_pct", "percent", default=0), F("valor_fixo_cents", "money_cents", default=0),
    F("meta_cents", "money_cents"), F("bonus_cents", "money_cents", default=0),
    F("equipe_id", "fk:EQUIPE"), F("vigencia_inicio", "date"), F("vigencia_fim", "date")])
_ent("COMISSOES", "COM", "Comissoes", [
    F("equipe_id", "fk:EQUIPE", required=True),
    F("regra_id", "fk:REGRAS_COMISSAO"), F("venda_id", "fk:VENDAS"),
    F("base_cents", "money_cents", required=True),
    F("valor_cents", "money_cents", required=True),
    F("data_calculo", "date", required=True), F("data_pagamento", "date"),
    F("estornada", "bool", default=False), F("observacoes", "text")])
_ent("AGENDAMENTOS", "AGE", "Agendamentos e ordens", [
    F("tipo", "enum:TipoCatalogo", default="SERVICO"),
    F("titulo", "text", required=True),
    F("cliente_id", "fk:CLIENTES"), F("contato_id", "fk:CONTATOS"),
    F("servico_id", "fk:SERVICOS"), F("profissional_id", "fk:EQUIPE"),
    F("local", "text"), F("data_inicio", "datetime", required=True),
    F("duracao_minutos", "int", default=0),
    F("valor_cents", "money_cents", default=0), F("sinal_cents", "money_cents", default=0),
    F("status", "enum:StatusAgendamento", default="AGENDADO"),
    F("ordem_servico", "enum:StatusOrdemServico"),
    F("recorrencia", "enum:Frequencia", default="UNICA"),
    F("diagnostico", "longtext"), F("materiais_json", "longtext"),
    F("horas_executadas", "decimal", default=0), F("observacoes", "longtext")])
_ent("CAMPANHAS", "CAM", "Campanhas de marketing", [
    F("nome", "text", required=True), F("canal", "enum:CanalMarketing"),
    F("objetivo", "longtext"), F("orcamento_cents", "money_cents", default=0),
    F("investimento_cents", "money_cents", default=0),
    F("data_inicio", "date"), F("data_fim", "date"),
    F("status", "enum:StatusCampanha", default="PLANEJADA"),
    F("leads_gerados", "int", default=0), F("vendas_geradas", "int", default=0),
    F("receita_gerada_cents", "money_cents", default=0)])
_ent("POS_VENDA", "POS", "Pos-venda", [
    F("cliente_id", "fk:CLIENTES"), F("venda_id", "fk:VENDAS"),
    F("tipo", "enum:TipoInteracao"), F("descricao", "longtext", required=True),
    F("status", "enum:StatusPosVenda", default="ABERTO"),
    F("prioridade", "enum:Prioridade", default="NORMAL"),
    F("prazo", "date"), F("satisfacao_nota", "int", desc="1 a 5."),
    F("reembolso_cents", "money_cents", default=0), F("resolucao", "longtext")])
_ent("METAS", "MET", "Metas e indicadores-alvo", [
    F("titulo", "text", required=True), F("descricao", "longtext"),
    F("indicador", "text", required=True),
    F("valor_alvo", "decimal", required=True),
    F("unidade", "text"), F("data_inicio", "date"), F("data_fim", "date"),
    F("responsavel_id", "fk:EQUIPE"), F("projeto_id", "fk:PROJETOS"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("PROJETOS", "PRJ", "Projetos", [
    F("nome", "text", required=True), F("descricao", "longtext"),
    F("cliente_id", "fk:CLIENTES"), F("responsavel_id", "fk:EQUIPE"),
    F("status", "enum:StatusTarefa", default="PENDENTE"),
    F("data_inicio", "date"), F("data_fim_prevista", "date"), F("data_conclusao", "date"),
    F("orcamento_cents", "money_cents", default=0),
    F("custo_realizado_cents", "money_cents", default=0),
    F("escopo", "longtext"), F("riscos_json", "longtext"), F("eap_json", "longtext"),
    F("observacoes", "longtext")])

_ent("TEMPLATES", "TMP", "Templates", [
    F("nome", "text", required=True), F("descricao", "longtext"),
    F("finalidade", "longtext"), F("problema_resolvido", "longtext"),
    F("categoria", "text", required=True), F("subcategoria", "text"),
    F("segmento", "text"), F("profissao", "text"), F("tipo_negocio", "text"),
    F("complexidade", "enum:Complexidade", default="BASICA"),
    F("publico", "text"), F("pre_requisitos", "longtext"),
    F("modulos_relacionados", "text", desc="IDs/nomes de modulos separados por virgula."),
    F("entidades_utilizadas", "text"), F("formulas_descricao", "longtext"),
    F("indicadores_descricao", "longtext"),
    F("formato", "text", default="ODS"),
    F("versao", "text", default="1.0.0"),
    F("licenca", "text", default="PROPRIETARIA-KORVETLIA"),
    F("instrucoes", "longtext"), F("limitacoes", "longtext"),
    F("origem", "text", default="KORVETLIA_ORIGINAL"),
    F("status", "enum:StatusRegistro", default="ATIVO"),
    F("favorito", "bool", default=False),
    F("composicao_json", "longtext", desc="Para sistemas compostos: membros/dependencias.")])
_ent("TEMPLATE_CAMPOS", "TMC", "Campos do template", [
    F("template_id", "fk:TEMPLATES", required=True),
    F("nome_campo", "text", required=True), F("rotulo", "text", required=True),
    F("tipo", "enum:TipoCampoDinamico", required=True),
    F("obrigatorio", "bool", default=False),
    F("valor_padrao", "text"), F("minimo", "decimal"), F("maximo", "decimal"),
    F("entidade_ref", "text"), F("formula", "text"), F("ordem", "int", default=0),
    F("opcoes_json", "longtext")])
_ent("TEMPLATE_VERSOES", "TMV", "Versoes do template", [
    F("template_id", "fk:TEMPLATES", required=True),
    F("versao", "text", required=True), F("data", "datetime"),
    F("resumo_mudancas", "longtext"), F("snapshot_json", "longtext")])
_ent("TEMPLATE_INSTANCIAS", "TMI", "Instancias de template", [
    F("template_id", "fk:TEMPLATES", required=True),
    F("nome", "text", required=True), F("cliente_id", "fk:CLIENTES"),
    F("status", "enum:StatusRegistro", default="ATIVO"), F("observacoes", "longtext")])
_ent("TEMPLATE_INSTANCIA_DADOS", "TMD", "Dados da instancia", [
    F("instancia_id", "fk:TEMPLATE_INSTANCIAS", required=True),
    F("campo_id", "fk:TEMPLATE_CAMPOS", required=True),
    F("valor_texto", "text"), F("valor_numero", "decimal"),
    F("valor_data", "date"), F("valor_json", "longtext")])

_ent("KITS", "KIT", "Kits operacionais", [
    F("nome", "text", required=True), F("descricao", "longtext"),
    F("categoria", "enum:CategoriaKit", required=True),
    F("segmento", "text"), F("profissao", "text"),
    F("objetivo", "longtext"), F("publico", "text"),
    F("versao", "text", default="1.0.0"),
    F("licenca", "text", default="PROPRIETARIA-KORVETLIA"),
    F("instrucoes", "longtext"), F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("KIT_COMPONENTES", "KCO", "Componentes do kit", [
    F("kit_id", "fk:KITS", required=True),
    F("tipo", "enum:TipoComponenteKit", required=True),
    F("referencia_id", "text", desc="ID do componente-fonte (documento/checklist/pop...)."),
    F("titulo", "text", required=True), F("grupo", "text"), F("etapa", "text"),
    F("depende_de_json", "longtext"), F("responsavel_id", "fk:EQUIPE"),
    F("prazo_dias", "int"), F("obrigatorio", "bool", default=True),
    F("criterio_conclusao", "text"), F("ordem", "int", default=0)])
_ent("KIT_INSTANCIAS", "KIN", "Instancias de kit", [
    F("kit_id", "fk:KITS", required=True), F("nome", "text", required=True),
    F("cliente_id", "fk:CLIENTES"), F("projeto_id", "fk:PROJETOS"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("KIT_EXECUCOES", "KEX", "Execucoes de kit", [
    F("instancia_id", "fk:KIT_INSTANCIAS", required=True),
    F("cliente_id", "fk:CLIENTES"), F("responsavel_id", "fk:EQUIPE"),
    F("status", "enum:StatusExecucaoKit", default="NAO_INICIADO", required=True),
    F("data_inicio", "datetime"), F("data_previsao", "date"), F("data_conclusao", "datetime"),
    F("progresso_pct", "percent", default=0),
    F("pendencias_json", "longtext"), F("evidencias_json", "longtext"),
    F("decisoes_json", "longtext"), F("relatorio_ref", "text"),
    F("observacoes", "longtext")])
_ent("DOCUMENTOS_MODELOS", "DOC", "Modelos de documento", [
    F("nome", "text", required=True), F("tipo", "enum:TipoDocumento", required=True),
    F("categoria", "text"), F("corpo_template", "longtext", required=True,
    desc="Texto com marcadores {{campo}}; nunca apresentado como documento fiscal oficial."),
    F("instrucoes", "longtext"), F("versao", "text", default="1.0.0"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("DOCUMENTOS_GERADOS", "DGR", "Documentos gerados (snapshot)", [
    F("modelo_id", "fk:DOCUMENTOS_MODELOS", required=True),
    F("cliente_id", "fk:CLIENTES"), F("venda_id", "fk:VENDAS"),
    F("orcamento_id", "fk:ORCAMENTOS"),
    F("tipo", "enum:TipoDocumento"), F("titulo", "text", required=True),
    F("conteudo_snapshot", "longtext", required=True,
    desc="Retrato final imutavel do documento gerado."),
    F("data_geracao", "datetime", required=True),
    F("status", "enum:StatusDocumentoGerado", default="FINALIZADO")])
_ent("CHECKLIST_MODELOS", "CHM", "Modelos de checklist", [
    F("nome", "text", required=True), F("categoria", "enum:CategoriaKit"),
    F("descricao", "longtext"), F("versao", "text", default="1.0.0"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("CHECKLIST_MODELO_ITENS", "CHI", "Itens do modelo de checklist", [
    F("modelo_id", "fk:CHECKLIST_MODELOS", required=True),
    F("titulo", "text", required=True), F("descricao", "text"),
    F("obrigatorio", "bool", default=True),
    F("responsavel_texto", "text"), F("prazo_dias", "int"),
    F("criterio", "text"), F("evidencia_esperada", "text"), F("ordem", "int", default=0)])
_ent("CHECKLIST_EXECUCOES", "CHE", "Execucoes de checklist", [
    F("modelo_id", "fk:CHECKLIST_MODELOS", required=True),
    F("kit_execucao_id", "fk:KIT_EXECUCOES"), F("cliente_id", "fk:CLIENTES"),
    F("responsavel_id", "fk:EQUIPE"), F("titulo", "text", required=True),
    F("data_inicio", "datetime"), F("data_conclusao", "datetime"),
    F("status", "enum:StatusExecucaoKit", default="NAO_INICIADO"),
    F("resultado", "text")])
_ent("CHECKLIST_EXECUCAO_ITENS", "CEI", "Itens executados do checklist", [
    F("execucao_id", "fk:CHECKLIST_EXECUCOES", required=True),
    F("item_modelo_id", "fk:CHECKLIST_MODELO_ITENS", required=True),
    F("titulo_snapshot", "text"), F("obrigatorio_snapshot", "bool", default=True),
    F("status", "enum:StatusItemChecklist", default="PENDENTE"),
    F("evidencia_ref", "text"), F("observacao", "text"),
    F("concluido_em", "datetime"), F("concluido_por_id", "fk:EQUIPE")])
_ent("FORMULARIOS_MODELOS", "FRM", "Modelos de formulario", [
    F("nome", "text", required=True), F("categoria", "enum:CategoriaKit"),
    F("descricao", "longtext"), F("versao", "text", default="1.0.0"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("FORMULARIOS_CAMPOS", "FRC", "Campos do formulario", [
    F("formulario_id", "fk:FORMULARIOS_MODELOS", required=True),
    F("secao", "text"), F("nome_campo", "text", required=True),
    F("rotulo", "text", required=True), F("tipo", "enum:TipoCampoFormulario", required=True),
    F("obrigatorio", "bool", default=False), F("valor_padrao", "text"),
    F("condicional_json", "longtext"), F("entidade_ref", "text"),
    F("opcoes_json", "longtext"), F("ordem", "int", default=0)])
_ent("FORMULARIOS_RESPOSTAS", "FRR", "Respostas de formulario", [
    F("formulario_id", "fk:FORMULARIOS_MODELOS", required=True),
    F("cliente_id", "fk:CLIENTES"), F("kit_execucao_id", "fk:KIT_EXECUCOES"),
    F("respostas_json", "longtext", required=True),
    F("status", "enum:StatusRegistro", default="ATIVO"),
    F("data_envio", "datetime"), F("revisado", "bool", default=False,
    desc="Respostas so criam/atualizam registros apos revisao e confirmacao.")])
_ent("POPS", "POP", "Procedimentos operacionais (POPs)", [
    F("nome", "text", required=True), F("categoria", "enum:CategoriaKit"),
    F("objetivo", "longtext"), F("escopo", "longtext"),
    F("responsaveis", "text"), F("participantes", "text"),
    F("pre_requisitos", "longtext"), F("materiais", "longtext"),
    F("entradas", "longtext"), F("criterios_qualidade", "longtext"),
    F("saidas", "longtext"), F("indicadores", "longtext"), F("riscos", "longtext"),
    F("controles", "longtext"), F("excecoes", "longtext"),
    F("versao", "text", default="1.0.0"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("POP_ETAPAS", "POE", "Etapas do POP", [
    F("pop_id", "fk:POPS", required=True),
    F("tipo", "enum:TipoEtapaPop", default="EXECUCAO"),
    F("titulo", "text", required=True), F("instrucoes", "longtext", required=True),
    F("responsavel_texto", "text"), F("documentos_ref", "text"), F("ordem", "int", default=0)])
_ent("POP_REVISOES", "POR", "Revisoes do POP", [
    F("pop_id", "fk:POPS", required=True), F("versao", "text", required=True),
    F("data", "datetime"), F("autor", "text"), F("resumo", "longtext"),
    F("aprovacao_interna", "text",
    desc="Aprovacao interna registrada manualmente; nao eh certificacao normativa.")])
_ent("BRIEFINGS", "BRF", "Briefings", [
    F("cliente_id", "fk:CLIENTES"), F("oportunidade_id", "fk:OPORTUNIDADES"),
    F("orcamento_id", "fk:ORCAMENTOS"), F("tipo", "text", required=True,
    desc="Ex.: EMPRESA, CLIENTE, COMERCIAL, MARKETING, PROJETO, EVENTO."),
    F("titulo", "text", required=True), F("conteudo_json", "longtext", required=True),
    F("status", "enum:StatusRegistro", default="ATIVO"), F("data", "date")])
_ent("ROTEIROS_MODELOS", "ROT", "Roteiros", [
    F("nome", "text", required=True), F("tipo", "text", required=True,
    desc="Ex.: PRIMEIRO_CONTATO, QUALIFICACAO, NEGOCIACAO, POS_VENDA."),
    F("roteiro_texto", "longtext", required=True),
    F("objetivo", "longtext"), F("dicas", "longtext"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("MENSAGENS_MODELOS", "MSG", "Modelos de mensagem", [
    F("nome", "text", required=True), F("tipo", "text", required=True,
    desc="Ex.: AGRADECIMENTO, CONFIRMACAO, LEMBRETE, COBRANCA_ADMINISTRATIVA."),
    F("canal_sugerido", "enum:CanalMarketing"),
    F("texto_template", "longtext", required=True,
    desc="Mensagem editavel; o envio externo nao eh executado pelo sistema."),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("MANUAIS", "MAN", "Manuais", [
    F("nome", "text", required=True), F("categoria", "text"),
    F("descricao", "longtext"), F("versao", "text", default="1.0.0"),
    F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("MANUAL_SECOES", "MSC", "Secoes do manual", [
    F("manual_id", "fk:MANUAIS", required=True), F("titulo", "text", required=True),
    F("conteudo", "longtext", required=True), F("ordem", "int", default=0)])
_ent("TREINAMENTOS", "TRN", "Treinamentos", [
    F("nome", "text", required=True), F("categoria", "text"),
    F("descricao", "longtext"), F("etapas_json", "longtext"),
    F("exercicios_json", "longtext"), F("criterio_conclusao", "longtext"),
    F("versao", "text", default="1.0.0"), F("status", "enum:StatusRegistro", default="ATIVO")])
_ent("TREINAMENTO_RESULTADOS", "TRT", "Resultados de treinamento", [
    F("treinamento_id", "fk:TREINAMENTOS", required=True),
    F("equipe_id", "fk:EQUIPE"), F("nota", "decimal"),
    F("concluido", "bool", default=False), F("data", "date"), F("observacoes", "text")])

_ent("AUDITORIA_OPERACIONAL", "AUD", "Auditoria operacional", [
    F("entidade", "text", required=True), F("registro_id", "text", required=True),
    F("acao", "text", required=True), F("usuario", "text"),
    F("data_hora", "datetime", required=True),
    F("detalhe_json", "longtext"),
    F("nota", "text", desc="Historico editavel: nao constitui prova imutavel.")])
_ent("ANEXOS_REFERENCIAS", "ANX", "Anexos e referencias", [
    F("entidade", "text", required=True), F("registro_id", "text", required=True),
    F("titulo", "text", required=True), F("tipo_ref", "text"),
    F("caminho_ou_url", "text", desc="Referencia externa; binarios nao sao embutidos."),
    F("descricao", "text")])
_ent("IMPORTACOES", "IMP", "Importacoes", [
    F("arquivo", "text", required=True), F("formato", "text", required=True),
    F("data_hora", "datetime", required=True),
    F("registros_lidos", "int", default=0), F("registros_validos", "int", default=0),
    F("registros_rejeitados", "int", default=0), F("detalhe_json", "longtext")])
_ent("EXPORTACOES", "EXP", "Exportacoes", [
    F("escopo", "text", required=True), F("formato", "text", required=True),
    F("data_hora", "datetime", required=True),
    F("registros", "int", default=0), F("checksum_sha256", "text")])
_ent("DICIONARIO_DE_DADOS", "DIC", "Dicionario de dados", [
    F("entidade", "text", required=True), F("campo", "text", required=True),
    F("tipo", "text", required=True), F("descricao", "longtext"),
    F("obrigatorio", "bool", default=False), F("referencia", "text")])
_ent("LOG_ERROS", "ERR", "Registro de erros", [
    F("codigo_erro", "text", required=True, desc="Codigo permanente do catalogo de erros."),
    F("modulo", "text"), F("entidade", "text"), F("registro_id", "text"),
    F("mensagem", "longtext"), F("causa_provavel", "text"),
    F("local_exato", "text"), F("gravidade", "text"), F("data_hora", "datetime", required=True),
    F("diagnostico_id", "text")])

assert len(ENTITIES) == 78, len(ENTITIES)
