#!/usr/bin/env python3
"""Gera os metadados compartilhados do dashboard a partir do schema.json oficial.

Uso (na raiz do repositório korvetlia-suite):
    python3 apps/korvetlia-suite-dashboard/scripts/extract_schema.py

Saídas (versionadas em shared/dashboard/):
  - calculators.json : as 45 calculadoras do schema.json (fórmulas, memórias,
                       interpretação, exemplo e avisos), sem alterações de fórmula.
  - entities.json    : metadados de entidades/tabelas do app (módulos, campos,
                       tipos, obrigatoriedade, opções, FKs e campos derivados).
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
SCHEMA = ROOT / "01_PRODUCAO" / "KORVETLIA_SUITE" / "data_model" / "schema.json"
OUT_DIR = ROOT / "shared" / "dashboard"


def F(key, label, typ="text", req=False, **kw):
    d = {"key": key, "label": label, "type": typ, "required": bool(req)}
    d.update(kw)
    return d


def ID():
    return F("id", "ID", "id", readonly=True, help="Gerado pelo backend (TEXT estável) quando não informado.")


def C(key, label, typ="number", **kw):
    return {"key": key, "label": label, "type": typ, "required": False, "computed": True, "readonly": True, **kw}


def TS():
    return [
        F("created_at", "Criado em", "datetime", readonly=True, auto=True),
        F("updated_at", "Atualizado em", "datetime", readonly=True, auto=True),
    ]


def build_entities(aux):
    A = lambda name: list(aux[name])  # noqa: E731

    E = {}

    def ent(name, label, module, prefix, fields, **kw):
        d = {
            "label": label,
            "table": name,
            "module": module,
            "prefix": prefix,
            "fields": [ID()] + fields,
        }
        d.update(kw)
        E[name] = d

    # ------------------------------------------------------------------ config
    ent(
        "settings", "Parâmetros do sistema", "config", None,
        [
            F("valor", "Valor", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("grupo", "Grupo", "text"),
        ],
        id_label="Chave", id_editable=True,
        help="Parâmetros globais (CFG_*). Usados por calculadoras e estimativas (juros, multa, limites ABC).",
    )
    ent(
        "companies", "Empresas", "config", "EMP",
        [
            F("razao_social", "Razão social", "text", True),
            F("nome_fantasia", "Nome fantasia"),
            F("cnpj", "CNPJ"),
            F("inscricao_estadual", "Inscrição estadual"),
            F("regime_tributario", "Regime tributário", "select", options=A("REGIME_TRIBUTARIO")),
            F("email", "E-mail"),
            F("telefone", "Telefone"),
            F("cidade", "Cidade"),
            F("uf", "UF", "select", options=A("UF")),
            F("data_inicio", "Início das atividades", "date"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
    )
    ent(
        "branches", "Filiais", "config", "FIL",
        [
            F("id_empresa", "Empresa", "ref", True, ref="companies", ref_label="razao_social"),
            F("nome", "Nome da filial", "text", True),
            F("cnpj", "CNPJ"),
            F("municipio", "Município"),
            F("uf", "UF", "select", options=A("UF")),
            F("responsavel", "Responsável"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
        help="Filiais, unidades e pontos de operação vinculados às empresas; use id_filial em pedidos/compras para segregação gerencial.",
    )
    ent(
        "cost_centers", "Centros de custo", "config", "CC",
        [
            F("nome", "Nome", "text", True),
            F("responsavel", "Responsável"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
    )
    ent(
        "finance_categories", "Categorias financeiras", "config", "CAT",
        [
            F("nome", "Nome", "text", True),
            F("grupo", "Grupo", "select", True, options=A("GRUPO_FINANCEIRO"), default="Despesa"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
    )
    ent(
        "finance_accounts", "Contas e caixas", "config", "CTA",
        [
            F("nome", "Nome", "text", True),
            F("tipo", "Tipo", "select", True, options=A("TIPO_CONTA"), default="Conta bancária"),
            F("banco", "Banco"),
            F("agencia", "Agência"),
            F("numero_conta", "Número da conta"),
            F("saldo_inicial", "Saldo inicial", "money"),
            F("data_saldo_inicial", "Data do saldo inicial", "date"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[C("saldo_atual", "Saldo atual (derivado)", "money")],
    )
    ent(
        "payment_methods", "Formas de pagamento", "config", "FPG",
        [
            F("nome", "Nome", "text", True),
            F("tipo", "Tipo", "select", True, options=A("FORMA_PAGAMENTO"), default="Pix"),
            F("taxa_percentual", "Taxa percentual", "percent"),
            F("taxa_fixa", "Tarifa fixa", "money"),
            F("prazo_dias", "Prazo de liquidação (dias)", "integer"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
    )

    # ------------------------------------------------------------------ CRM
    ent(
        "pipeline_stages", "Estágios do pipeline", "crm", "PIPE",
        [
            F("estagio", "Estágio", "text", True, unique=True),
            F("probabilidade", "Probabilidade", "percent", True, default=0.1, help="Fração de 0 a 1 (ex.: 0,5 = 50%)."),
            F("ordem", "Ordem", "integer", default=1),
            F("ativo", "Ativo", "boolean", default=True),
        ],
        computed=[
            C("qtd_leads", "Leads no estágio"),
            C("valor_potencial", "Valor potencial no estágio", "money"),
            C("valor_ponderado", "Valor ponderado no estágio", "money"),
        ],
    )
    ent(
        "leads", "Leads", "crm", "LD",
        [
            F("data_entrada", "Data de entrada", "date", True),
            F("nome", "Nome do contato", "text", True),
            F("empresa", "Empresa"),
            F("documento", "CPF/CNPJ"),
            F("telefone", "Telefone/WhatsApp"),
            F("email", "E-mail", "text", format="email"),
            F("origem", "Origem", "select", True, options=A("ORIGEM_LEAD"), default="Site"),
            F("id_campanha", "Campanha", "ref", ref="campaigns", ref_label="nome"),
            F("segmento", "Segmento", "select", options=A("SEGMENTO")),
            F("cidade", "Cidade"),
            F("uf", "UF", "select", options=A("UF")),
            F("responsavel", "Responsável"),
            F("interesse", "Interesse / necessidade", "textarea"),
            F("valor_potencial", "Valor potencial", "money"),
            F("prioridade", "Prioridade", "select", options=A("PRIORIDADE")),
            F("estagio", "Estágio", "text", True, default="Novo lead", suggest=A("ESTAGIO_PIPELINE")),
            F("situacao", "Situação", "select", True, options=A("STATUS_LEAD"), default="Aberto"),
            F("data_conversao", "Data de conversão", "date"),
            F("id_cliente", "Cliente gerado", "ref", ref="clients", ref_label="nome"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("probabilidade", "Probabilidade do estágio (derivado)", "percent"),
            C("valor_ponderado", "Valor ponderado (derivado)", "money"),
            C("dias_em_aberto", "Dias em aberto"),
            C("estagio_probabilidade", "Fonte", "text"),
        ],
        default_order="data_entrada DESC, id DESC",
    )
    ent(
        "clients", "Clientes", "crm", "CLI",
        [
            F("tipo_pessoa", "Tipo de pessoa", "select", True, options=A("TIPO_PESSOA"), default="Pessoa Física"),
            F("nome", "Nome / Razão social", "text", True),
            F("nome_fantasia", "Nome fantasia"),
            F("documento", "CPF/CNPJ"),
            F("inscricao_estadual", "Inscrição estadual"),
            F("email", "E-mail", "text", format="email"),
            F("telefone", "Telefone"),
            F("contato", "Contato"),
            F("logradouro", "Logradouro"),
            F("numero", "Número"),
            F("complemento", "Complemento"),
            F("bairro", "Bairro"),
            F("cidade", "Cidade"),
            F("uf", "UF", "select", options=A("UF")),
            F("cep", "CEP"),
            F("segmento", "Segmento", "select", options=A("SEGMENTO")),
            F("classificacao", "Classificação", "select", options=A("CLASSIFICACAO_CLIENTE")),
            F("origem", "Origem", "select", options=A("ORIGEM_LEAD")),
            F("responsavel", "Responsável"),
            F("data_cadastro", "Data de cadastro", "date", True),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("total_pedidos", "Pedidos (derivado)"),
            C("receita_total", "Receita líquida (derivado)", "money"),
            C("ticket_medio", "Ticket médio (derivado)", "money"),
            C("ultima_compra", "Última compra", "date"),
        ],
    )
    ent(
        "activities", "Atividades e follow-ups", "crm", "ATV",
        [
            F("data", "Data", "date", True),
            F("tipo", "Tipo", "select", True, options=A("TIPO_ATIVIDADE"), default="Follow-up"),
            F("assunto", "Assunto", "text", True),
            F("id_lead", "Lead", "ref", ref="leads", ref_label="nome"),
            F("id_cliente", "Cliente", "ref", ref="clients", ref_label="nome"),
            F("responsavel", "Responsável"),
            F("prioridade", "Prioridade", "select", options=A("PRIORIDADE"), default="Média"),
            F("status", "Status", "select", True, options=A("STATUS_ATIVIDADE"), default="Pendente"),
            F("prazo", "Prazo", "date"),
            F("data_conclusao", "Data de conclusão", "date"),
            F("descricao", "Descrição", "textarea"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[C("atrasada", "Atrasada", "boolean")],
        default_order="data DESC, id DESC",
    )

    # ------------------------------------------------------------------ vendas
    ent(
        "products", "Produtos e SKUs", "vendas", "PRD",
        [
            F("codigo", "Código / SKU", "text", True, unique=True),
            F("descricao", "Descrição", "text", True),
            F("tipo_produto", "Tipo de produto", "select", options=A("TIPO_PRODUTO"), default="Revenda"),
            F("categoria", "Categoria"),
            F("unidade", "Unidade", "text", True, default="UN", suggest=A("UNIDADE")),
            F("codigo_barras", "Código de barras"),
            F("preco_custo", "Preço de custo", "money", True, default=0),
            F("preco_venda", "Preço de venda", "money", True, default=0),
            F("estoque_minimo", "Estoque mínimo", "number", default=0),
            F("estoque_maximo", "Estoque máximo", "number", default=0),
            F("estoque_seguranca", "Estoque de segurança", "number", default=0),
            F("localizacao", "Localização"),
            F("id_fornecedor", "Fornecedor preferencial", "ref", ref="suppliers", ref_label="razao_social"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("estoque_atual", "Estoque atual (derivado)"),
            C("custo_medio", "Custo médio (derivado)", "money"),
            C("valor_estoque", "Valor em estoque (derivado)", "money"),
            C("margem_bruta", "Margem bruta (derivado)", "percent"),
            C("markup", "Markup (derivado)", "percent"),
            C("status_estoque", "Status do estoque", "text"),
        ],
    )
    ent(
        "services", "Serviços", "vendas", "SRV",
        [
            F("codigo", "Código do serviço", "text", True, unique=True),
            F("descricao", "Descrição", "text", True),
            F("categoria", "Categoria"),
            F("unidade", "Unidade de cobrança", "text", default="SERVIÇO", suggest=A("UNIDADE")),
            F("preco_base", "Preço base", "money", True, default=0),
            F("custo_base", "Custo base", "money", default=0),
            F("duracao_estimada_h", "Duração estimada (h)", "number"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("margem_bruta", "Margem bruta (derivado)", "percent"),
            C("markup", "Markup (derivado)", "percent"),
        ],
    )
    ent(
        "orders", "Pedidos de venda", "vendas", "PED",
        [
            F("data", "Data", "date", True),
            F("id_cliente", "Cliente", "ref", True, ref="clients", ref_label="nome"),
            F("id_empresa", "Empresa", "ref", ref="companies", ref_label="razao_social"),
            F("id_filial", "Filial", "ref", ref="branches", ref_label="nome"),
            F("id_centro_custo", "Centro de custo", "ref", ref="cost_centers", ref_label="nome"),
            F("vendedor", "Vendedor"),
            F("id_campanha", "Campanha", "ref", ref="campaigns", ref_label="nome"),
            F("condicao_pagamento", "Condição de pagamento", "text", suggest=A("CONDICAO_PAGAMENTO")),
            F("forma_pagamento", "Forma de pagamento", "text", suggest=A("FORMA_PAGAMENTO")),
            F("parcelas", "Parcelas", "integer", default=1, min=1, max=12),
            F("primeiro_vencimento", "1º vencimento", "date"),
            F("status", "Status", "select", True, options=A("STATUS_PEDIDO"), default="Orçamento"),
            F("desconto_extra", "Desconto extra (cabeçalho)", "money", default=0),
            F("comissao_perc", "Comissão (%)", "percent", default=0),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("quantidade_itens", "Itens"),
            C("receita_bruta", "Receita bruta", "money"),
            C("descontos", "Descontos", "money"),
            C("receita_liquida", "Receita líquida", "money"),
            C("custo_total", "Custo total", "money"),
            C("lucro_bruto", "Lucro bruto", "money"),
            C("margem_bruta", "Margem bruta", "percent"),
            C("comissao_valor", "Comissão", "money"),
        ],
        default_order="data DESC, id DESC",
    )
    ent(
        "sales_goals", "Metas comerciais", "vendas", "META",
        [
            F("ano", "Ano", "integer", True, min=2000, max=2100),
            F("mes", "Mês (1-12)", "integer", True, min=1, max=12),
            F("vendedor", "Vendedor", "text", True),
            F("meta_faturamento", "Meta de faturamento", "money", True, default=0),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("realizado", "Realizado no período (derivado)", "money"),
            C("atingimento", "Atingimento (derivado)", "percent"),
            C("falta", "Falta para a meta (derivado)", "money"),
        ],
        default_order="ano DESC, mes DESC, vendedor ASC, id ASC",
        help="Metas mensais por vendedor; o realizado soma pedidos Faturado/Entregue do mesmo vendedor, ano e mês.",
    )
    ent(
        "order_items", "Itens de pedido", "vendas", "IT",
        [
            F("id_pedido", "Pedido", "ref", True, ref="orders", ref_label="id"),
            F("tipo_item", "Tipo de item", "select", True, options=A("TIPO_ITEM"), default="Produto"),
            F("id_produto", "Produto", "ref", ref="products", ref_label="descricao"),
            F("id_servico", "Serviço", "ref", ref="services", ref_label="descricao"),
            F("descricao", "Descrição"),
            F("quantidade", "Quantidade", "number", True, default=1, min=0),
            F("preco_unitario", "Preço unitário", "money", True, default=0),
            F("desconto_pct", "Desconto (%)", "percent", default=0),
            F("desconto_valor", "Desconto (valor)", "money", default=0),
            F("custo_unitario", "Custo unitário (vazio = custo do cadastro)", "money"),
            F("comissao_pct", "Comissão (%) (vazio = do pedido)", "percent"),
        ],
        computed=[
            C("receita_bruta", "Receita bruta", "money"),
            C("desconto", "Desconto", "money"),
            C("receita_liquida", "Receita líquida", "money"),
            C("custo_total", "Custo total", "money"),
            C("lucro_bruto", "Lucro bruto", "money"),
            C("margem_bruta", "Margem bruta", "percent"),
        ],
    )

    # ------------------------------------------------------------------ compras
    ent(
        "suppliers", "Fornecedores", "compras", "FOR",
        [
            F("razao_social", "Razão social", "text", True),
            F("nome_fantasia", "Nome fantasia"),
            F("cnpj", "CNPJ/CPF"),
            F("inscricao_estadual", "Inscrição estadual"),
            F("email", "E-mail", "text", format="email"),
            F("telefone", "Telefone"),
            F("contato", "Contato"),
            F("endereco", "Endereço"),
            F("cidade", "Cidade"),
            F("uf", "UF", "select", options=A("UF")),
            F("categoria", "Categoria"),
            F("forma_pagto_padrao", "Forma de pagamento padrão", "text", suggest=A("FORMA_PAGAMENTO")),
            F("prazo_pagto_dias", "Prazo de pagamento (dias)", "integer"),
            F("avaliacao", "Avaliação (1-5)", "integer", min=1, max=5),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("qtd_compras", "Compras recebidas"),
            C("total_comprado", "Total comprado", "money"),
            C("ultima_compra", "Última compra", "date"),
        ],
    )
    ent(
        "purchases", "Compras", "compras", "CMP",
        [
            F("data_pedido", "Data do pedido", "date", True),
            F("id_fornecedor", "Fornecedor", "ref", True, ref="suppliers", ref_label="razao_social"),
            F("id_produto", "Produto", "ref", True, ref="products", ref_label="descricao"),
            F("quantidade", "Quantidade", "number", True, default=1, min=0),
            F("preco_unitario", "Preço unitário", "money", True, default=0),
            F("frete", "Frete", "money", default=0),
            F("outras_despesas", "Outras despesas", "money", default=0),
            F("id_categoria", "Categoria financeira", "ref", ref="finance_categories", ref_label="nome"),
            F("id_centro_custo", "Centro de custo", "ref", ref="cost_centers", ref_label="nome"),
            F("id_empresa", "Empresa", "ref", ref="companies", ref_label="razao_social"),
            F("id_filial", "Filial", "ref", ref="branches", ref_label="nome"),
            F("condicao_pagamento", "Condição de pagamento", "text", suggest=A("CONDICAO_PAGAMENTO")),
            F("parcelas", "Parcelas", "integer", default=1, min=1, max=12),
            F("primeiro_vencimento", "1º vencimento", "date"),
            F("data_prevista", "Entrega prevista", "date"),
            F("data_recebimento", "Data de recebimento", "date"),
            F("status", "Status", "select", True, options=A("STATUS_COMPRA"), default="Solicitada"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("total", "Total dos produtos", "money"),
            C("custo_total", "Custo total", "money"),
            C("custo_unitario_final", "Custo unitário final", "money"),
            C("dias_entrega", "Dias de entrega"),
            C("entrega_atrasada", "Entrega atrasada", "text"),
        ],
        default_order="data_pedido DESC, id DESC",
    )

    # ------------------------------------------------------------------ estoque
    ent(
        "stock_movements", "Movimentos de estoque", "estoque", "MOV",
        [
            F("data", "Data", "date", True),
            F("tipo", "Tipo de movimento", "select", True, options=A("TIPO_MOV_ESTOQUE"), default="Entrada"),
            F("id_produto", "Produto", "ref", True, ref="products", ref_label="descricao"),
            F("id_deposito", "Depósito", "ref", ref="warehouses", ref_label="nome"),
            F("id_deposito_destino", "Depósito de destino (transferência)", "ref", ref="warehouses", ref_label="nome"),
            F("quantidade", "Quantidade", "number", True, default=0),
            F("custo_unitario", "Custo unitário", "money"),
            F("origem", "Origem", "select", options=["Manual", "Compra", "Venda", "Devolução", "Outro"], default="Manual"),
            F("id_origem", "Documento de origem", "text"),
            F("descricao", "Descrição"),
            F("responsavel", "Responsável"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[C("efeito_saldo", "Efeito no saldo", "number")],
        help="Saldos nunca são editados manualmente: são derivados deste livro de movimentos.",
        default_order="data DESC, id DESC",
    )
    E["stock_balances"] = {
        "label": "Saldos de estoque (derivado)",
        "table": None,
        "module": "estoque",
        "virtual": True,
        "readonly": True,
        "prefix": None,
        "fields": [
            C("id", "ID do produto", "text"),
            C("codigo", "Código / SKU", "text"),
            C("descricao", "Descrição", "text"),
            C("unidade", "Unidade", "text"),
            C("saldo_atual", "Saldo atual"),
            C("custo_medio", "Custo médio", "money"),
            C("valor_estoque", "Valor em estoque", "money"),
            C("estoque_minimo", "Estoque mínimo"),
            C("estoque_maximo", "Estoque máximo"),
            C("status", "Status", "text"),
            C("total_entradas", "Entradas"),
            C("total_saidas", "Saídas"),
        ],
        "help": "Calculado em tempo real a partir de stock_movements; não possui tabela própria.",
    }

    # ------------------------------------------------------------------ financeiro
    ent(
        "finance_titles", "Títulos financeiros", "financeiro", "TIT",
        [
            F("tipo", "Tipo", "select", True, options=["Receber", "Pagar"], default="Receber"),
            F("descricao", "Descrição", "text", True),
            F("id_cliente", "Cliente", "ref", ref="clients", ref_label="nome"),
            F("id_fornecedor", "Fornecedor", "ref", ref="suppliers", ref_label="razao_social"),
            F("id_categoria", "Categoria", "ref", ref="finance_categories", ref_label="nome"),
            F("id_centro_custo", "Centro de custo", "ref", ref="cost_centers", ref_label="nome"),
            F("id_conta", "Conta", "ref", ref="finance_accounts", ref_label="nome"),
            F("documento", "Documento"),
            F("data_emissao", "Data de emissão", "date", True),
            F("vencimento", "Vencimento", "date", True),
            F("valor_original", "Valor original", "money", True, default=0),
            F("desconto", "Desconto", "money", default=0),
            F("juros", "Juros", "money", default=0),
            F("multa", "Multa", "money", default=0),
            F("cancelado", "Cancelado", "boolean", default=False),
            F("origem", "Origem", "select", options=["Avulso", "Venda", "Compra"], default="Avulso"),
            F("id_origem", "ID de origem"),
            F("parcela", "Parcela", "integer", default=1),
            F("total_parcelas", "Total de parcelas", "integer", default=1),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("valor_atual", "Valor atual", "money"),
            C("valor_liquidado", "Valor liquidado", "money"),
            C("saldo", "Saldo", "money"),
            C("situacao", "Situação", "text"),
            C("dias_atraso", "Dias de atraso"),
            C("faixa_aging", "Faixa de aging", "text"),
            C("juros_multa_est", "Juros/multa estimados", "money"),
            C("grupo_categoria", "Grupo da categoria", "text"),
            C("contraparte", "Cliente / Fornecedor", "text"),
        ],
        help="Situação (Em aberto, Parcial, Recebido/Pago, Vencido, Cancelado) é sempre derivada dos settlements.",
        default_order="vencimento ASC, id ASC",
    )
    ent(
        "settlements", "Liquidações (recebimentos e pagamentos)", "financeiro", "LIQ",
        [
            F("id_titulo", "Título", "ref", True, ref="finance_titles", ref_label="descricao"),
            F("data", "Data", "date", True),
            F("valor", "Valor", "money", True, default=0),
            F("id_conta", "Conta", "ref", ref="finance_accounts", ref_label="nome"),
            F("forma_pagamento", "Forma de pagamento", "text", suggest=A("FORMA_PAGAMENTO")),
            F("conciliado", "Conciliado", "boolean", default=False),
            F("observacao", "Observação", "textarea"),
        ],
        computed=[C("tipo_titulo", "Tipo do título", "text")],
        help="Um título pode ter várias liquidações parciais. O saldo e a situação são recalculados automaticamente.",
        default_order="data DESC, id DESC",
    )

    # ------------------------------------------------------------------ servicos
    ent(
        "service_orders", "Ordens de serviço", "servicos", "OS",
        [
            F("data_abertura", "Data de abertura", "date", True),
            F("id_cliente", "Cliente", "ref", True, ref="clients", ref_label="nome"),
            F("id_servico", "Serviço", "ref", ref="services", ref_label="descricao"),
            F("descricao", "Descrição", "text", True),
            F("responsavel", "Responsável"),
            F("prioridade", "Prioridade", "select", options=A("PRIORIDADE"), default="Média"),
            F("status", "Status", "select", True, options=A("STATUS_OS"), default="Aberta"),
            F("data_previsao", "Previsão de conclusão", "date"),
            F("data_conclusao", "Data de conclusão", "date"),
            F("horas_estimadas", "Horas estimadas", "number"),
            F("valor_cobrado", "Valor cobrado", "money", default=0),
            F("id_centro_custo", "Centro de custo", "ref", ref="cost_centers", ref_label="nome"),
            F("aprovacao", "Aprovação do cliente", "select", options=A("SIM_NAO")),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("dias_execucao", "Dias de execução"),
            C("situacao_prazo", "Situação do prazo", "text"),
            C("horas_apontadas", "Horas apontadas", "number"),
            C("custo_total", "Custo total dos apontamentos", "money"),
            C("resultado", "Resultado", "money"),
            C("margem", "Margem", "percent"),
        ],
        default_order="data_abertura DESC, id DESC",
    )

    # ------------------------------------------------------------------ projetos
    ent(
        "projects", "Projetos", "projetos", "PRJ",
        [
            F("nome", "Nome", "text", True),
            F("id_cliente", "Cliente", "ref", ref="clients", ref_label="nome"),
            F("responsavel", "Responsável"),
            F("data_inicio", "Início", "date"),
            F("data_fim_prevista", "Fim previsto", "date"),
            F("data_fim_real", "Fim real", "date"),
            F("status", "Status", "select", True, options=A("STATUS_PROJETO"), default="Planejado"),
            F("orcamento", "Orçamento", "money", default=0),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("total_tarefas", "Tarefas"),
            C("tarefas_concluidas", "Tarefas concluídas"),
            C("percentual_concluido", "Percentual concluído", "percent"),
            C("custo_tarefas", "Custo das tarefas", "money"),
            C("resultado_estimado", "Resultado estimado", "money"),
            C("tarefas_atrasadas", "Tarefas atrasadas"),
            C("dias_restantes", "Dias restantes"),
        ],
    )
    ent(
        "tasks", "Tarefas", "projetos", "TRF",
        [
            F("id_projeto", "Projeto", "ref", True, ref="projects", ref_label="nome"),
            F("titulo", "Título", "text", True),
            F("responsavel", "Responsável"),
            F("prioridade", "Prioridade", "select", options=A("PRIORIDADE"), default="Média"),
            F("status", "Status", "select", True, options=A("STATUS_TAREFA"), default="Pendente"),
            F("data_inicio", "Início", "date"),
            F("prazo", "Prazo", "date"),
            F("data_conclusao", "Conclusão", "date"),
            F("horas_estimadas", "Horas estimadas", "number"),
            F("horas_realizadas", "Horas realizadas", "number"),
            F("custo_realizado", "Custo realizado", "money", default=0),
            F("percentual", "Percentual concluído", "percent", default=0),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("atrasada", "Atrasada", "boolean"),
            C("dias_atraso", "Dias de atraso"),
        ],
        default_order="prazo ASC, id ASC",
    )

    # ------------------------------------------------------------------ equipe
    ent(
        "employees", "Equipe e prestadores", "equipe", "COL",
        [
            F("nome", "Nome", "text", True),
            F("tipo", "Tipo", "select", True, options=A("TIPO_PESSOA_EQUIPE"), default="Colaborador"),
            F("departamento", "Departamento"),
            F("funcao", "Função"),
            F("email", "E-mail", "text", format="email"),
            F("telefone", "Telefone"),
            F("data_admissao", "Data de admissão", "date"),
            F("custo_mensal", "Custo mensal", "money"),
            F("status", "Status", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("tarefas_abertas", "Tarefas abertas"),
            C("tarefas_concluidas", "Tarefas concluídas"),
            C("horas_registradas", "Horas registradas", "number"),
            C("custo_horas", "Custo das horas", "money"),
            C("ausencias_dias", "Dias de ausência", "number"),
            C("reembolsos_pendentes", "Reembolsos pendentes", "money"),
        ],
    )

    # ------------------------------------------------------------------ marketing
    ent(
        "campaigns", "Campanhas de marketing", "marketing", "MKT",
        [
            F("nome", "Nome", "text", True),
            F("canal", "Canal", "select", True, options=A("CANAL_MKT"), default="Instagram"),
            F("data_inicio", "Início", "date"),
            F("data_fim", "Fim", "date"),
            F("investimento", "Investimento", "money", True, default=0),
            F("orcamento", "Orçamento aprovado", "money"),
            F("status", "Status", "select", True, options=A("STATUS_CAMPANHA"), default="Planejada"),
            F("responsavel", "Responsável"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("leads_gerados", "Leads gerados"),
            C("conversoes", "Conversões"),
            C("taxa_conversao", "Taxa de conversão", "percent"),
            C("receita_atribuida", "Receita atribuída", "money"),
            C("custo_por_lead", "Custo por lead", "money"),
            C("cac", "CAC", "money"),
            C("roi", "ROI", "percent"),
            C("roas", "ROAS", "number"),
            C("status_orcamento", "Status do orçamento", "text"),
        ],
    )

    # ------------------------------------------------------------------ documentos
    ent(
        "documents", "Documentos", "documentos", "DOC",
        [
            F("categoria", "Categoria", "select", True, options=A("CATEGORIA_DOC"), default="Contrato"),
            F("titulo", "Título", "text", True),
            F("parte_relacionada", "Parte relacionada"),
            F("id_cliente", "Cliente", "ref", ref="clients", ref_label="nome"),
            F("id_fornecedor", "Fornecedor", "ref", ref="suppliers", ref_label="razao_social"),
            F("numero", "Número / referência"),
            F("data_emissao", "Emissão", "date"),
            F("data_validade", "Validade", "date"),
            F("arquivo_local", "Caminho local do arquivo"),
            F("responsavel", "Responsável"),
            F("arquivado", "Arquivado", "boolean", default=False),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("dias_para_vencer", "Dias para vencer"),
            C("situacao_doc", "Situação", "text"),
        ],
    )

    # ------------------------------------------------------------------ templates
    ent(
        "templates", "Modelos (templates)", "templates", "TPL",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("nome", "Nome", "text", True),
            F("categoria", "Categoria", "text", True),
            F("segmento", "Segmento", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("conteudo_json", "Conteúdo (JSON)", "json", True),
            F("instrucoes", "Instruções de uso", "textarea"),
            F("versao", "Versão", "text", default="1.0.0"),
            F("changelog", "Changelog", "textarea"),
            F("dependencias_json", "Dependências (JSON)", "json"),
            F("builtin", "Modelo integrado", "boolean", default=False),
            F("ativo", "Ativo", "boolean", default=True),
        ] + TS(),
        managed=True,
        help="Modelos integrados (builtin) não podem ser excluídos; duplique para criar variações.",
    )
    ent(
        "template_instances", "Instâncias de modelos", "templates", "TIN",
        [
            F("id_template", "Modelo", "ref", True, ref="templates", ref_label="nome"),
            F("id_cliente", "Cliente / empresa", "ref", ref="clients", ref_label="nome"),
            F("nome_personalizado", "Nome da instância", "text", True),
            F("conteudo_json", "Conteúdo base (snapshot)", "json"),
            F("personalizacoes_json", "Personalizações (JSON)", "json"),
            F("versao_template_origem", "Versão de origem", "text"),
            F("status", "Status", "select", True, options=["Ativo", "Inativo"], default="Ativo"),
        ] + TS(),
        managed=True,
    )

    # ------------------------------------------------------------------ operações / kits
    ent(
        "forms", "Formulários", "kits", "FRM",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("titulo", "Título", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("categoria", "Categoria"),
            F("schema_json", "Campos do formulário (JSON)", "json", True),
            F("ativo", "Ativo", "boolean", default=True),
        ],
        help='schema_json: lista de campos [{"key","label","type":"text|textarea|select|number|date|boolean","required":true,"options":[]}].',
    )
    ent(
        "form_responses", "Respostas de formulários", "kits", "RSP",
        [
            F("id_form", "Formulário", "ref", True, ref="forms", ref_label="titulo"),
            F("id_cliente", "Cliente", "ref", ref="clients", ref_label="nome"),
            F("id_kit_execution", "Execução de kit", "text", auto=True),
            F("respondente", "Respondente"),
            F("data_resposta", "Data da resposta", "date", True),
            F("respostas_json", "Respostas (JSON)", "json", True),
            F("status", "Status", "select", options=["Rascunho", "Concluído"], default="Concluído"),
        ],
    )
    ent(
        "checklists", "Checklists", "kits", "CHK",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("titulo", "Título", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("categoria", "Categoria"),
            F("ativo", "Ativo", "boolean", default=True),
        ],
    )
    ent(
        "checklist_items", "Itens de checklist", "kits", "CHI",
        [
            F("id_checklist", "Checklist", "ref", True, ref="checklists", ref_label="titulo"),
            F("ordem", "Ordem", "integer", default=1),
            F("titulo", "Título", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("obrigatorio", "Obrigatório", "boolean", default=True),
            F("prazo_dias", "Prazo (dias)", "integer"),
        ],
    )
    ent(
        "procedures", "POPs (procedimentos operacionais)", "kits", "POP",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("titulo", "Título", "text", True),
            F("objetivo", "Objetivo", "textarea"),
            F("conteudo", "Conteúdo", "textarea", True),
            F("categoria", "Categoria"),
            F("versao", "Versão", "text", default="1.0.0"),
            F("ativo", "Ativo", "boolean", default=True),
        ],
    )
    ent(
        "briefings", "Briefings", "kits", "BRF",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("titulo", "Título", "text", True),
            F("publico", "Público-alvo"),
            F("objetivo", "Objetivo", "textarea"),
            F("conteudo", "Conteúdo", "textarea", True),
            F("categoria", "Categoria"),
            F("ativo", "Ativo", "boolean", default=True),
        ],
    )
    ent(
        "messages", "Mensagens e scripts", "kits", "MSG",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("titulo", "Título", "text", True),
            F("canal", "Canal", "text", suggest=A("CANAL_MKT") + ["WhatsApp", "Telefone", "SMS"]),
            F("assunto", "Assunto"),
            F("corpo", "Corpo da mensagem", "textarea", True),
            F("categoria", "Categoria"),
            F("ativo", "Ativo", "boolean", default=True),
        ],
    )
    ent(
        "journeys", "Jornadas", "kits", "JRN",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("nome", "Nome", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("objetivo", "Objetivo", "textarea"),
            F("etapas_json", "Etapas (JSON)", "json", True),
            F("categoria", "Categoria"),
            F("ativo", "Ativo", "boolean", default=True),
        ],
        help='etapas_json: lista [{"nome","prazo_dias","descricao","canal"}].',
    )
    ent(
        "action_plans", "Planos de ação (modelos)", "kits", "PLA",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("nome", "Nome", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("objetivo", "Objetivo", "textarea"),
            F("horizonte", "Horizonte"),
            F("itens_json", "Itens do plano (JSON)", "json", True),
            F("categoria", "Categoria"),
            F("ativo", "Ativo", "boolean", default=True),
        ],
        help='itens_json: lista [{"acao","responsavel","prazo_dias","indicador"}].',
    )
    ent(
        "manuals", "Manuais e treinamentos", "kits", "MAN",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("titulo", "Título", "text", True),
            F("descricao", "Descrição", "textarea"),
            F("conteudo", "Conteúdo", "textarea", True),
            F("categoria", "Categoria"),
            F("versao", "Versão", "text", default="1.0.0"),
            F("ativo", "Ativo", "boolean", default=True),
        ],
    )
    ent(
        "kits", "Kits operacionais", "kits", "KIT",
        [
            F("codigo", "Código", "text", True, unique=True),
            F("nome", "Nome", "text", True),
            F("categoria", "Categoria"),
            F("segmento", "Segmento"),
            F("descricao", "Descrição", "textarea"),
            F("objetivo", "Objetivo", "textarea"),
            F("versao", "Versão", "text", default="1.0.0"),
            F("status", "Status", "select", True, options=["Rascunho", "Publicado", "Arquivado"], default="Publicado"),
            F("builtin", "Kit integrado", "boolean", default=False),
            F("changelog", "Changelog", "textarea"),
        ] + TS(),
        managed=True,
        computed=[C("total_componentes", "Componentes")],
    )
    ent(
        "kit_components", "Componentes do kit", "kits", "KCO",
        [
            F("id_kit", "Kit", "ref", True, ref="kits", ref_label="nome"),
            F("ordem", "Ordem", "integer", default=1),
            F("tipo", "Tipo", "select", True, options=["Formulário", "Checklist", "POP", "Briefing", "Mensagem", "Jornada", "Plano de Ação", "Manual"]),
            F("id_componente", "Componente", "text", True),
            F("titulo", "Título no kit"),
            F("obrigatorio", "Obrigatório", "boolean", default=True),
            F("prazo_dias", "Prazo (dias)", "integer"),
            F("instrucoes", "Instruções", "textarea"),
        ],
        computed=[C("componente_nome", "Nome do componente", "text")],
    )
    ent(
        "kit_executions", "Execuções de kits", "kits", "EXE",
        [
            F("id_kit", "Kit", "ref", True, ref="kits", ref_label="nome"),
            F("id_cliente", "Cliente", "ref", ref="clients", ref_label="nome"),
            F("id_projeto", "Projeto", "ref", ref="projects", ref_label="nome"),
            F("nome", "Nome da execução", "text", True),
            F("responsavel", "Responsável"),
            F("status", "Status", "select", True, options=["Em andamento", "Concluído", "Cancelado"], default="Em andamento"),
            F("data_inicio", "Início", "date", True),
            F("prazo", "Prazo final", "date"),
            F("data_conclusao", "Conclusão", "date"),
            F("resumo", "Resumo do relatório", "textarea"),
        ] + TS(),
        computed=[
            C("progresso_percentual", "Progresso", "percent"),
            C("total_itens", "Itens"),
            C("itens_concluidos", "Itens concluídos"),
            C("atrasada", "Atrasada", "boolean"),
        ],
        default_order="data_inicio DESC, id DESC",
    )

    # ------------------------------------------------------------------ paridade Prompt Mestre (0.3.0)
    ent(
        "quotes", "Cotações de compra", "compras", "COT",
        [
            F("data", "Data", "date", True),
            F("id_compra", "Compra", "ref", ref="purchases", ref_label="id"),
            F("id_fornecedor", "Fornecedor", "ref", True, ref="suppliers", ref_label="razao_social"),
            F("id_produto", "Produto", "ref", True, ref="products", ref_label="descricao"),
            F("descricao", "Descrição"),
            F("quantidade", "Quantidade", "number", True, default=1, min=0),
            F("preco_unitario", "Preço unitário", "money", True, default=0),
            F("prazo_entrega_dias", "Prazo de entrega (dias)", "integer", min=0),
            F("condicao_pagamento", "Condição de pagamento", "text", suggest=A("CONDICAO_PAGAMENTO")),
            F("status", "Situação", "select", True, options=A("STATUS_COTACAO"), default="Em análise"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("total", "Total", "money"),
            C("data_prevista_entrega", "Previsão de entrega", "date"),
        ],
        default_order="data DESC, id DESC",
    )
    ent(
        "warehouses", "Depósitos e armazéns", "estoque", "DEP",
        [
            F("nome", "Nome", "text", True),
            F("tipo", "Tipo", "select", True, options=A("TIPO_DEPOSITO"), default="Depósito"),
            F("endereco", "Endereço"),
            F("responsavel", "Responsável"),
            F("situacao", "Situação", "select", True, options=A("SITUACAO_CADASTRO"), default="Ativo"),
            F("observacoes", "Observações", "textarea"),
        ],
    )
    ent(
        "stock_counts", "Inventário físico", "estoque", "INV",
        [
            F("data", "Data da contagem", "date", True),
            F("id_deposito", "Depósito", "ref", ref="warehouses", ref_label="nome"),
            F("id_produto", "Produto", "ref", True, ref="products", ref_label="descricao"),
            F("qtd_sistema", "Qtd. no sistema", "number", True, default=0),
            F("qtd_contada", "Qtd. contada", "number", True, default=0),
            F("custo_unitario", "Custo unitário", "money"),
            F("status", "Situação", "select", True, options=A("STATUS_INVENTARIO"), default="Pendente"),
            F("responsavel", "Responsável"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("diferenca", "Diferença", "number"),
            C("valor_ajuste", "Valor do ajuste", "money"),
        ],
        default_order="data DESC, id DESC",
    )
    ent(
        "bom_items", "Fichas técnicas (BOM)", "producao", "FIC",
        [
            F("id_produto", "Produto acabado", "ref", True, ref="products", ref_label="descricao"),
            F("id_componente", "Componente / matéria-prima", "ref", True, ref="products", ref_label="descricao"),
            F("quantidade_por_unidade", "Quantidade por unidade", "number", True, default=1, min=0),
            F("perda_percentual", "Perda estimada (%)", "percent", default=0),
            F("unidade", "Unidade"),
            F("custo_unitario", "Custo unitário (vazio = custo do componente)", "money"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[C("custo_componente", "Custo do componente", "money")],
    )
    ent(
        "production_orders", "Ordens de produção", "producao", "OP",
        [
            F("data_abertura", "Data de abertura", "date", True),
            F("id_produto", "Produto acabado", "ref", True, ref="products", ref_label="descricao"),
            F("quantidade_planejada", "Quantidade planejada", "number", True, default=1, min=0),
            F("quantidade_produzida", "Quantidade produzida", "number", default=0, min=0),
            F("perdas", "Perdas (qtd)", "number", default=0, min=0),
            F("status", "Situação", "select", True, options=A("STATUS_OP"), default="Planejada"),
            F("data_previsao", "Previsão de conclusão", "date"),
            F("data_conclusao", "Data de conclusão", "date"),
            F("id_deposito", "Depósito de entrada", "ref", ref="warehouses", ref_label="nome"),
            F("custo_mao_obra", "Mão de obra", "money", default=0),
            F("custo_outros", "Outros custos", "money", default=0),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("custo_material_planejado", "Custo material planejado", "money"),
            C("custo_material_real", "Custo material real", "money"),
            C("custo_total", "Custo total", "money"),
            C("custo_por_unidade", "Custo por unidade", "money"),
            C("rendimento", "Rendimento", "percent"),
            C("variacao_material", "Variação de material", "money"),
        ],
        default_order="data_abertura DESC, id DESC",
    )
    ent(
        "production_consumptions", "Consumos de produção", "producao", "CON",
        [
            F("data", "Data", "date", True),
            F("id_ordem", "Ordem de produção", "ref", True, ref="production_orders", ref_label="id"),
            F("id_componente", "Componente", "ref", True, ref="products", ref_label="descricao"),
            F("quantidade", "Quantidade consumida", "number", True, default=0, min=0),
            F("custo_unitario", "Custo unitário", "money"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[C("custo_total", "Custo total", "money")],
        default_order="data DESC, id DESC",
    )
    ent(
        "fiscal_documents", "Documentos fiscais (controle gerencial)", "fiscal", "DOF",
        [
            F("tipo", "Tipo", "select", True, options=A("TIPO_DOC_FISCAL"), default="NF-e"),
            F("numero", "Número"),
            F("serie", "Série"),
            F("chave_acesso", "Chave de acesso"),
            F("data_emissao", "Data de emissão", "date", True),
            F("id_fornecedor", "Fornecedor", "ref", ref="suppliers", ref_label="razao_social"),
            F("id_cliente", "Cliente", "ref", ref="clients", ref_label="nome"),
            F("id_compra", "Compra", "ref", ref="purchases", ref_label="id"),
            F("cnpj_emitente", "CNPJ do emitente"),
            F("valor_total", "Valor total", "money", default=0),
            F("base_calculo", "Base de cálculo", "money"),
            F("icms", "ICMS", "money"),
            F("iss", "ISS", "money"),
            F("pis", "PIS", "money"),
            F("cofins", "COFINS", "money"),
            F("irrf", "IRRF", "money"),
            F("inss", "INSS", "money"),
            F("outros_tributos", "Outros tributos", "money"),
            F("status", "Situação", "select", True, options=A("STATUS_DOC_FISCAL"), default="Recebido"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("total_tributos", "Total de tributos", "money"),
            C("aliquota_efetiva", "Alíquota efetiva", "percent"),
        ],
    )
    ent(
        "fiscal_obligations", "Obrigações fiscais", "fiscal", "OBR",
        [
            F("tipo", "Tipo", "select", True, options=A("TIPO_OBRIGACAO"), default="DAS"),
            F("descricao", "Descrição", "text", True),
            F("regime", "Regime tributário", "select", options=A("REGIME_TRIBUTARIO")),
            F("competencia", "Competência", "text", True),
            F("vencimento", "Vencimento", "date", True),
            F("valor_estimado", "Valor estimado", "money", default=0),
            F("data_pagamento", "Data do pagamento", "date"),
            F("valor_pago", "Valor pago", "money"),
            F("guia_arquivo", "Guia (caminho local)"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("dias_para_vencer", "Dias para vencer", "integer"),
            C("situacao", "Situação", "text"),
        ],
        default_order="vencimento ASC, id ASC",
    )
    ent(
        "timesheets", "Apontamento de horas", "equipe", "HOR",
        [
            F("data", "Data", "date", True),
            F("id_colaborador", "Colaborador", "ref", True, ref="employees", ref_label="nome"),
            F("id_projeto", "Projeto", "ref", ref="projects", ref_label="nome"),
            F("id_os", "Ordem de serviço", "ref", ref="service_orders", ref_label="id"),
            F("tipo", "Tipo de hora", "select", True, options=A("TIPO_HORA"), default="Hora normal"),
            F("horas", "Horas", "number", True, default=0, min=0),
            F("descricao", "Descrição"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("custo_hora", "Custo/hora", "money"),
            C("custo_total", "Custo total", "money"),
        ],
        default_order="data DESC, id DESC",
    )
    ent(
        "absences", "Ausências", "equipe", "AUS",
        [
            F("id_colaborador", "Colaborador", "ref", True, ref="employees", ref_label="nome"),
            F("tipo", "Tipo", "select", True, options=A("TIPO_AUSENCIA"), default="Férias"),
            F("data_inicio", "Início", "date", True),
            F("data_fim", "Fim", "date", True),
            F("motivo", "Motivo"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[C("dias", "Dias", "integer")],
        default_order="data_inicio DESC, id DESC",
    )
    ent(
        "reimbursements", "Reembolsos e adiantamentos", "equipe", "REE",
        [
            F("data", "Data", "date", True),
            F("id_colaborador", "Colaborador", "ref", True, ref="employees", ref_label="nome"),
            F("tipo", "Tipo", "select", True, options=A("TIPO_REEMBOLSO"), default="Reembolso"),
            F("descricao", "Descrição", "text", True),
            F("valor", "Valor", "money", True, default=0),
            F("status", "Situação", "select", True, options=A("STATUS_REEMBOLSO"), default="Pendente"),
            F("data_pagamento", "Data do pagamento", "date"),
            F("comprovante", "Comprovante (caminho local)"),
            F("observacoes", "Observações", "textarea"),
        ],
        default_order="data DESC, id DESC",
    )
    ent(
        "cash_movements", "Movimentos de caixa avulsos", "financeiro", "CX",
        [
            F("data", "Data", "date", True),
            F("id_conta", "Conta", "ref", True, ref="finance_accounts", ref_label="nome"),
            F("tipo", "Tipo", "select", True, options=A("TIPO_LANCAMENTO"), default="Entrada"),
            F("descricao", "Descrição", "text", True),
            F("id_categoria", "Categoria", "ref", ref="finance_categories", ref_label="nome"),
            F("id_centro_custo", "Centro de custo", "ref", ref="cost_centers", ref_label="nome"),
            F("valor", "Valor", "money", True, default=0),
            F("documento", "Documento"),
            F("conciliado", "Conciliado", "boolean", default=False),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("efeito", "Efeito no caixa", "money"),
            C("ano", "Ano", "integer"),
            C("mes", "Mês", "integer"),
        ],
        default_order="data DESC, id DESC",
    )
    ent(
        "transfers", "Transferências entre contas", "financeiro", "TRF",
        [
            F("data", "Data", "date", True),
            F("id_conta_origem", "Conta origem", "ref", True, ref="finance_accounts", ref_label="nome"),
            F("id_conta_destino", "Conta destino", "ref", True, ref="finance_accounts", ref_label="nome"),
            F("valor", "Valor", "money", True, default=0),
            F("descricao", "Descrição"),
            F("conciliado", "Conciliado", "boolean", default=False),
        ],
        computed=[C("valida", "Contas diferentes?", "boolean")],
        default_order="data DESC, id DESC",
    )
    ent(
        "budgets", "Orçamento empresarial (previsto × realizado)", "financeiro", "BGT",
        [
            F("ano", "Ano", "integer", True),
            F("mes", "Mês (1-12)", "integer", True, min=1, max=12),
            F("tipo", "Tipo", "select", True, options=A("TIPO_ORCAMENTO"), default="Despesa"),
            F("id_categoria", "Categoria", "ref", ref="finance_categories", ref_label="nome"),
            F("descricao", "Descrição", "text", True),
            F("valor_orcado", "Valor orçado", "money", True, default=0),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[
            C("valor_realizado", "Realizado", "money"),
            C("variacao", "Variação", "money"),
            C("atingimento", "Atingimento", "percent"),
        ],
    )
    ent(
        "service_time_entries", "Apontamentos de serviços", "servicos", "APT",
        [
            F("data", "Data", "date", True),
            F("id_os", "Ordem de serviço", "ref", True, ref="service_orders", ref_label="id"),
            F("tipo", "Tipo", "select", True, options=A("TIPO_APONTAMENTO"), default="Hora"),
            F("descricao", "Descrição"),
            F("quantidade", "Quantidade", "number", True, default=0, min=0),
            F("custo_unitario", "Custo unitário", "money"),
            F("responsavel", "Responsável"),
            F("observacoes", "Observações", "textarea"),
        ],
        computed=[C("custo_total", "Custo total", "money")],
        default_order="data DESC, id DESC",
    )

    return E


MODULES = [
    {"id": "crm", "label": "CRM"},
    {"id": "vendas", "label": "Vendas"},
    {"id": "compras", "label": "Compras"},
    {"id": "estoque", "label": "Estoque"},
    {"id": "financeiro", "label": "Financeiro"},
    {"id": "servicos", "label": "Serviços"},
    {"id": "producao", "label": "Produção"},
    {"id": "fiscal", "label": "Fiscal gerencial"},
    {"id": "projetos", "label": "Projetos"},
    {"id": "equipe", "label": "Equipe"},
    {"id": "marketing", "label": "Marketing"},
    {"id": "documentos", "label": "Documentos"},
    {"id": "templates", "label": "Templates"},
    {"id": "kits", "label": "Kits e Operações"},
    {"id": "config", "label": "Configuração"},
]


def main():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    aux = {a["key"]: a["values"] for a in schema["aux_lists"]}

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    calcs = {
        "source": "01_PRODUCAO/KORVETLIA_SUITE/data_model/schema.json",
        "product": schema["product"],
        "schema_version": schema["schema_version"],
        "generated_at": schema["generated_at"],
        "calculators": schema["calculators"],
    }
    (OUT_DIR / "calculators.json").write_text(
        json.dumps(calcs, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    entities = build_entities(aux)
    meta = {
        "product": "KORVETLIA SUITE",
        "product_id": "korvetlia-suite",
        "schema_version": schema["schema_version"],
        "modules": MODULES,
        "entities": entities,
        "config_defaults": [
            {"key": "CFG_MOEDA", "valor": "R$", "grupo": "Geral", "descricao": "Moeda principal."},
            {"key": "CFG_META_FAT", "valor": "0", "grupo": "Metas", "descricao": "Meta anual de faturamento."},
            {"key": "CFG_META_MARGEM", "valor": "0.2", "grupo": "Metas", "descricao": "Meta de margem bruta (fração)."},
            {"key": "CFG_JUROS_MORA", "valor": "0.02", "grupo": "Financeiro", "descricao": "Juros de mora mensal (fração)."},
            {"key": "CFG_MULTA", "valor": "0.02", "grupo": "Financeiro", "descricao": "Multa por atraso (fração)."},
            {"key": "CFG_DESCONTO_MAX", "valor": "0.2", "grupo": "Comercial", "descricao": "Desconto máximo de referência (fração)."},
            {"key": "CFG_COMISSAO", "valor": "0.05", "grupo": "Comercial", "descricao": "Comissão padrão (fração)."},
            {"key": "CFG_TAXA_CARTAO", "valor": "0.03", "grupo": "Financeiro", "descricao": "Taxa de cartão (fração)."},
            {"key": "CFG_TAXA_PIX", "valor": "0", "grupo": "Financeiro", "descricao": "Taxa de Pix (fração)."},
            {"key": "CFG_ABC_A", "valor": "0.8", "grupo": "Estoque", "descricao": "Limite ABC — classe A (fração)."},
            {"key": "CFG_ABC_B", "valor": "0.95", "grupo": "Estoque", "descricao": "Limite ABC — classe B (fração)."},
            {"key": "CFG_ALIQ_SIMPLES", "valor": "0.06", "grupo": "Tributos", "descricao": "Alíquota estimada — Simples Nacional (fração)."},
            {"key": "CFG_ALIQ_ISS", "valor": "0.05", "grupo": "Tributos", "descricao": "Alíquota estimada — ISS (fração)."},
            {"key": "CFG_ALIQ_ICMS", "valor": "0.18", "grupo": "Tributos", "descricao": "Alíquota estimada — ICMS (fração)."},
            {"key": "CFG_JUROS_FIN", "valor": "0.01", "grupo": "Financeiro", "descricao": "Juros padrão de financiamento ao mês (fração)."},
            {"key": "CFG_TAXA_DESCONTO", "valor": "0.01", "grupo": "Financeiro", "descricao": "Taxa de desconto para valor presente ao mês (fração)."},
            {"key": "CFG_DIAS_UTEIS_MES", "valor": "22", "grupo": "Geral", "descricao": "Dias úteis por mês."},
            {"key": "CFG_REGIME", "valor": "Simples Nacional", "grupo": "Tributos", "descricao": "Regime tributário padrão."},
            {"key": "CFG_VERSAO", "valor": "1.0.0", "grupo": "Geral", "descricao": "Versão do produto de referência (planilha)."},
            {"key": "CFG_IDIOMA", "valor": "pt-BR", "grupo": "Geral", "descricao": "Idioma."},
            {"key": "CFG_PIPELINE_PROBABILIDADES", "valor": "Novo lead=0.10; Qualificação=0.25; Primeiro contato=0.30; Diagnóstico=0.40; Proposta=0.50; Negociação=0.75; Ganho=1.00; Perdido=0", "grupo": "CRM", "descricao": "Probabilidade padrão por estágio quando o estágio não está cadastrado em pipeline_stages."},
        ],
    }
    (OUT_DIR / "entities.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"calculators: {len(calcs['calculators'])}; entities: {len(entities)}")


if __name__ == "__main__":
    main()
