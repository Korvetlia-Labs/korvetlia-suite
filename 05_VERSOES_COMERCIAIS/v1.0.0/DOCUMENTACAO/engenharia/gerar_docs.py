#!/usr/bin/env python3
"""Gera documentação técnica a partir do modelo lógico central (schema.json).

Arquivos gerados (em 04_DOCUMENTACAO/usuario/):
  - DICIONARIO-DE-DADOS.md
  - FORMULAS-E-CALCULADORAS.md
  - MODULOS-E-FUNCIONALIDADES.md
  - MANUAL-COMPLETO.md
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SUITE = REPO / "01_PRODUCAO" / "KORVETLIA_SUITE"
SCHEMA = json.loads((SUITE / "data_model" / "schema.json").read_text(encoding="utf-8"))
OUT = REPO / "04_DOCUMENTACAO" / "usuario"
OUT.mkdir(parents=True, exist_ok=True)
SCHEETS = {s["name"]: s for s in SCHEMA["sheets"]}
CALCS = SCHEMA["calculators"]

MODULES = [
    ("Módulo 01 — Central e Dashboard Executivo", ["DASH_EXECUTIVO", "DASH_FINANCEIRO", "DASH_CRM", "DASH_COMERCIAL", "DASH_VENDAS", "DASH_COMPRAS", "DASH_ESTOQUE", "DASH_OPERACOES", "DASH_PRODUCAO", "DASH_MARKETING", "DASH_ADMINISTRATIVO"], []),
    ("Módulo 02 — Configurações Empresariais", ["00_CONFIG", "00_EMPRESAS", "00_FILIAIS", "00_CENTROS_CUSTO", "00_CATEGORIAS", "00_CONTAS", "00_FORMAS_PAGTO", "00_TABELAS"], []),
    ("Módulo 03 — CRM", ["CRM_PIPELINE", "CRM_LEADS", "CRM_CLIENTES", "CRM_ATIVIDADES"], []),
    ("Módulo 04 — Vendas e Comercial", ["VEN_PRODUTOS", "VEN_SERVICOS", "VEN_ORCAMENTOS", "VEN_PEDIDOS", "VEN_ITENS", "VEN_METAS"], ["REL_VENDAS", "REL_CLIENTES"]),
    ("Módulo 05 — Compras e Fornecedores", ["COM_FORNECEDORES", "COM_COTACOES", "COM_COMPRAS"], []),
    ("Módulo 06 — Estoque e Logística", ["EST_DEPOSITOS", "EST_MOVIMENTOS", "EST_INVENTARIO", "EST_SALDOS"], []),
    ("Módulo 07 — Financeiro", ["FIN_RECEBER", "FIN_RECEBER_AVULSO", "FIN_RECEBIMENTOS", "FIN_PAGAR", "FIN_PAGAR_AVULSO", "FIN_PAGAMENTOS", "FIN_MOV_CAIXA", "FIN_TRANSFERENCIAS", "FIN_SALDOS_CONTAS", "FIN_ORCAMENTO"], ["FIN_FLUXO", "FIN_FLUXO_DIARIO", "FIN_DRE", "REL_FINANCEIRO"]),
    ("Módulo 08 — Serviços e Operações", ["SRV_ORDENS", "SRV_APONTAMENTOS", "PRJ_PROJETOS", "PRJ_TAREFAS"], []),
    ("Módulo 09 — Produção", ["PRO_FICHAS", "PRO_ORDENS", "PRO_CONSUMOS"], []),
    ("Módulo 10 — Marketing", ["MKT_CAMPANHAS"], []),
    ("Módulo 11 — Pessoas e Equipe", ["PES_COLABORADORES", "PES_HORAS", "PES_AUSENCIAS", "PES_REEMBOLSOS"], []),
    ("Módulo 12 — Documentos e Controle Administrativo", ["DOC_DOCUMENTOS"], []),
    ("Módulo 13 — Controle Fiscal Gerencial", ["FIS_DOCUMENTOS", "FIS_OBRIGACOES"], []),
    ("Módulo 14 — Relatórios", ["REL_VENDAS", "REL_ESTOQUE", "REL_FINANCEIRO", "REL_CLIENTES"], []),
    ("Módulo 15 — Central de Calculadoras", [], []),
    ("Módulo 16 — Interface, Intercâmbio, Mobile e Licença", ["IMP_EXPORT", "LICENCA", "MOB_PAINEL", "MOB_FINANCEIRO", "MOB_COMERCIAL"], []),
]

GUIDES = {
    "Módulo 01 — Central e Dashboard Executivo": {
        "objetivo": "Oferecer visão executiva e painéis especializados por área, com indicadores calculados em tempo real a partir dos registros internos.",
        "onde": "00_INICIO (capa e navegação), 00_AJUDA (guia) e abas DASH_* (11 dashboards).",
        "preencher": ["Alimente primeiro os módulos operacionais (CRM, vendas, compras, estoque e financeiro).",
                      "Em cada dashboard, ajuste os filtros da linha 4 (período e filtros opcionais). Campos em branco = todos.",
                      "Clique nos cartões e gráficos apenas para leitura; eles são calculados."],
        "formulas": "SUMIFS, COUNTIFS, SUMPRODUCT, IFERROR, AVERAGEIFS, EOMONTH, DATE e YEAR; séries mensais em blocos 'BASE DE CÁLCULO'/'EVOLUÇÃO MENSAL'.",
        "relacoes": "DASH_EXECUTIVO lê VEN_PEDIDOS, VEN_ITENS, FIN_RECEBER/PAGAR, EST_SALDOS, SRV_APONTAMENTOS e REL_VENDAS. Dashboards especializados leem os módulos correspondentes.",
        "resultados": "Cartões de KPI, alertas operacionais, gráficos de barras/linhas/pizza e séries mensais.",
        "exemplo": "No DASH_EXECUTIVO, ajuste o período para 01/01/2026 a 15/06/2026: são somados apenas pedidos faturados no período; saldo disponível e carteira em aberto permanecem posição atual.",
        "limitacoes": ["Os filtros opcionais aplicam-se quando o campo existe na tabela de origem; o hint de cada cartão informa a regra.",
                       "A série mensal usa o ano do início do período e não aplica filtros opcionais.",
                       "Produto/serviço mais vendido no Executivo referencia REL_VENDAS (que possui período próprio)."],
        "cuidados": ["Mantenha 00_CONFIG!DATA_REFERENCIA atualizada; ela define vencimentos e alertas.",
                     "Não edite as células de fórmula dos dashboards; para mudar o critério, altere os dados de origem."],
    },
    "Módulo 02 — Configurações Empresariais": {
        "objetivo": "Centralizar parâmetros, cadastros e listas que alimentam todos os módulos.",
        "onde": "Abas 00_CONFIG, 00_EMPRESAS, 00_FILIAIS, 00_CENTROS_CUSTO, 00_CATEGORIAS, 00_CONTAS, 00_FORMAS_PAGTO e 00_TABELAS.",
        "preencher": ["Em 00_CONFIG, revise DATA_REFERENCIA (padrão =HOJE()), juros, multa, comissão, taxas, estoque e alíquotas estimadas.",
                      "Cadastre empresas/filiais com ID único; centros de custo, categorias financeiras (com grupo), contas com saldo inicial e formas de pagamento.",
                      "Em 00_TABELAS, edite as listas apenas se necessário; os cabeçalhos não devem ser renomeados."],
        "formulas": "DATA_REFERENCIA (nome definido) = HOJE(); parâmetros CFG_* usados em todo o arquivo; validação de CPF/CNPJ e dígitos.",
        "relacoes": "IDs de empresa, filial, centro de custo, categoria, conta e forma de pagamento são referenciados nos demais módulos e validados por contagem.",
        "resultados": "Parâmetros globais e listas de seleção; cadastros de base.",
        "exemplo": "Cadastre CAT-DESP-ADM com grupo Despesa para que os títulos a pagar avulsos dessa categoria sejam somados nas Despesas do DRE e do DASH_EXECUTIVO.",
        "limitacoes": ["Empresas e filiais não isolam fisicamente os dados: o filtro por ID é feito nos dashboards e relatórios.",
                       "A lista de contas não integra bancos; saldos são calculados a partir dos lançamentos."],
        "cuidados": ["Não reutilize IDs já usados; duplicidades são sinalizadas em vermelho.",
                     "Não renomeie abas nem cabeçalhos: as fórmulas usam referências absolutas."],
    },
    "Módulo 03 — CRM": {
        "objetivo": "Gerenciar leads, clientes, pipeline comercial e atividades/follow-ups com visão analítica.",
        "onde": "Abas CRM_PIPELINE, CRM_LEADS, CRM_CLIENTES, CRM_ATIVIDADES e DASH_CRM.",
        "preencher": ["Cadastre os estágios e probabilidades em CRM_PIPELINE (já vêm com 8 estágios padrão; é possível acrescentar até 12).",
                      "Registre leads em CRM_LEADS com ID, data, origem, valor potencial, estágio e situação.",
                      "Ao converter, preencha ID_CLIENTE e DATA_CONVERSAO; cadastre o cliente em CRM_CLIENTES.",
                      "Registre tarefas, ligações, reuniões e follow-ups em CRM_ATIVIDADES com prazo e responsável."],
        "formulas": "PROBABILIDADE = INDEX/MATCH em CRM_PIPELINE; VALOR_PONDERADO = valor potencial × probabilidade; DIAS_EM_ABERTO; QTD_COMPRAS/TOTAL_COMPRADO/TICKET_MEDIO/ULTIMA_COMPRA (SUMPRODUCT/MAX) em clientes; ATRASADA em atividades.",
        "relacoes": "CRM_LEADS.CAMPANHA → MKT_CAMPANHAS; CRM_LEADS.ID_CLIENTE → CRM_CLIENTES; CRM_ATIVIDADES.ID_LEAD/ID_CLIENTE; CRM_CLIENTES é referenciado por pedidos, orçamentos, OS, projetos e títulos.",
        "resultados": "Funil por estágio, valor potencial e ponderado, conversão de leads, clientes ativos/inativos, ticket médio, última compra e alertas de atividades atrasadas.",
        "exemplo": "Lead LD-0001 com valor potencial R$ 10.000 no estágio Ganho (100%) tem valor ponderado R$ 10.000; no estágio Qualificação (15%) teria R$ 1.500.",
        "limitacoes": ["O funil usa uma linha por lead e um estágio por vez (sem histórico de mudanças de estágio).",
                       "A classificação de inatividade usa 180 dias fixos e a DATA_REFERENCIA."],
        "cuidados": ["Use IDs únicos e nunca o número da linha; ao ordenar/filtrar, os IDs permanecem.",
                     "Datas de conversão alimentam o tempo em aberto; mantenha o estágio coerente com a situação."],
    },
    "Módulo 04 — Vendas e Comercial": {
        "objetivo": "Controlar catálogo de produtos/serviços, orçamentos, pedidos, itens, comissões e metas, integrando estoque e financeiro.",
        "onde": "VEN_PRODUTOS, VEN_SERVICOS, VEN_ORCAMENTOS, VEN_PEDIDOS, VEN_ITENS, VEN_METAS, REL_VENDAS, REL_CLIENTES e DASH_COMERCIAL/DASH_VENDAS.",
        "preencher": ["Cadastre produtos (código, custo, preço, estoque mínimo/segurança) e serviços (preço, custo base, duração).",
                      "Registre orçamentos com validade, valor proposto, custo estimado e situação.",
                      "Para cada pedido, crie o cabeçalho em VEN_PEDIDOS (ID, data, cliente, parcelas, 1º vencimento, status) e depois uma ou mais linhas em VEN_ITENS com o mesmo ID_PEDIDO.",
                      "Baixe recebíveis em FIN_RECEBIMENTOS usando o ID_TITULO gerado (ex.: PED-0001-01)."],
        "formulas": "Itens: DESCRICAO/CUSTO_UNITARIO/CATEGORIA_ITEM por INDEX/MATCH; BRUTO=QTD×PREÇO; SUBTOTAL=BRUTO−DESCONTO; CUSTO_TOTAL=QTD×CUSTO; LUCRO/MARGEM. Pedidos: VALOR_BRUTO, DESCONTOS_ITENS, RECEITA_LIQUIDA, CUSTO_TOTAL, LUCRO_BRUTO, MARGEM_BRUTA, COMISSAO_VALOR, FATURADO.",
        "relacoes": "VEN_ITENS.ID_PEDIDO → VEN_PEDIDOS; VEN_PEDIDOS.ID_CLIENTE → CRM_CLIENTES; itens faturados geram SAÍDAS em EST_SALDOS; pedidos faturados/entregues geram parcelas em FIN_RECEBER e receita no DRE/dashboards.",
        "resultados": "Faturamento bruto, receita líquida, lucro/margem por item e pedido, comissão, ticket médio, ranking de produtos/serviços, metas e conversão de orçamentos.",
        "exemplo": "PED-001 com itens de R$ 360,00, desconto extra de R$ 100,00, custo de R$ 180,00: receita líquida R$ 260,00, lucro R$ 80,00, margem 30,77% e comissão de 5% = R$ 13,00.",
        "limitacoes": ["Cada pedido gera até 12 parcelas mensais a partir do 1º vencimento (não há parcelas irregulares).",
                       "A receita é reconhecida integralmente quando o status é Faturado ou Entregue (não há competência por entrega parcial).",
                       "Metas são mensais por vendedor; não há cálculo de meta por produto."],
        "cuidados": ["Não digite em FIN_RECEBER: as parcelas são geradas automaticamente.",
                     "Descontos por item e desconto extra são tratados separadamente; a receita líquida nunca fica negativa.",
                     "Um pedido cancelado/devolvido não gera receita nem baixa estoque; os títulos automáticos deixam de existir."],
    },
    "Módulo 05 — Compras e Fornecedores": {
        "objetivo": "Controlar fornecedores, cotações e compras, integrando estoque, custo médio e contas a pagar.",
        "onde": "COM_FORNECEDORES, COM_COTACOES, COM_COMPRAS, DASH_COMPRAS.",
        "preencher": ["Cadastre fornecedores com ID único, documento, prazo e condição padrão.",
                      "Registre cotações por produto/fornecedor para comparação de preço, prazo e condição.",
                      "Registre cada compra em COM_COMPRAS (uma linha por produto comprado), com frete, outras despesas, parcelas, 1º vencimento, previsão e data de recebimento; mude o status para Recebida quando o material chegar."],
        "formulas": "TOTAL=QTD×PREÇO; CUSTO_TOTAL=TOTAL+FRETE+OUTRAS; DIAS_ENTREGA=DATA_RECEBIMENTO−DATA_PEDIDO; ENTREGA_ATRASADA; DESCRICAO por lookup; em fornecedores, QTD_COMPRAS, TOTAL_COMPRADO, ULTIMA_COMPRA e PRAZO_MEDIO_ENTREGA.",
        "relacoes": "COM_COMPRAS.ID_FORNECEDOR → COM_FORNECEDORES; CODIGO_PRODUTO → VEN_PRODUTOS; compras Recebidas entram em EST_SALDOS e no custo médio; Aprovada/Enviada/Recebida geram parcelas em FIN_PAGAR.",
        "resultados": "Total de compras, valor recebido, contas a pagar, prazo médio de entrega, atrasos, cotações em análise e custo médio dos produtos.",
        "exemplo": "CMP-001: 100 unidades × R$ 50,00 = R$ 5.000,00 recebidas em 5 dias; gera 2 parcelas de R$ 2.500,00 e custo médio de R$ 50,00 para o produto.",
        "limitacoes": ["Cada linha de COM_COMPRAS é uma compra de um único produto; compras com vários produtos usam linhas/IDs distintos.",
                       "A baixa de estoque ocorre na data de recebimento informada, não por lote/validade."],
        "cuidados": ["Só marque como Recebida após a conferência física; isso afeta estoque, custo médio e contas a pagar.",
                     "Frete e outras despesas compõem o custo total rateado por unidade na valoração do estoque."],
    },
    "Módulo 06 — Estoque e Logística": {
        "objetivo": "Apurar saldo, valor imobilizado, giro, cobertura, ponto de reposição e classificação ABC, com movimentos manuais, inventário e depósitos.",
        "onde": "EST_DEPOSITOS, EST_MOVIMENTOS, EST_INVENTARIO, EST_SALDOS, REL_ESTOQUE, DASH_ESTOQUE.",
        "preencher": ["Cadastre depósitos em EST_DEPOSITOS.",
                      "Lance saldos iniciais e ajustes/transferências/perdas em EST_MOVIMENTOS.",
                      "Conte fisicamente em EST_INVENTARIO; se houver diferença, registre um movimento de Ajuste positivo/negativo correspondente.",
                      "Mantenha mínimo, máximo e segurança nos produtos; o saldo é calculado em EST_SALDOS (não digite nele)."],
        "formulas": "SALDO_ATUAL = compras recebidas + movimentos manuais + produção concluída − vendas faturadas de produtos − consumo em produção; CUSTO_MEDIO_COMPRAS = compras recebidas R$ ÷ qtd; CUSTO_MEDIO_EFETIVO; VALOR_ESTOQUE; STATUS_ESTOQUE; VENDAS_90D; MÉDIA/DIA; PONTO_REPOSICAO; DIAS_COBERTURA; GIRO_90D; ranking e CLASSE_ABC por valor acumulado.",
        "relacoes": "Lê VEN_PRODUTOS (espelho na mesma linha), COM_COMPRAS, VEN_ITENS, EST_MOVIMENTOS, PRO_ORDENS, PRO_CONSUMOS. O estoque alimenta dashboards, relatórios e custo dos itens vendidos.",
        "resultados": "Saldo por produto, valor imobilizado, itens em ruptura/crítico/atenção, alerta de reposição, ABC, giro e cobertura.",
        "exemplo": "Produto com saldo inicial 10, compras recebidas 100, vendas faturadas 6 e ajuste negativo 4 tem saldo 100. A classificação ABC considera A enquanto o acumulado anterior é < 80% (CFG_ABC_A).",
        "limitacoes": ["O saldo é consolidado por produto, não segregado por depósito nesta versão; depósitos são registrados nos movimentos.",
                       "Transferências não alteram o saldo consolidado.",
                       "O inventário não altera o saldo automaticamente: o ajuste deve ser lançado em EST_MOVIMENTOS."],
        "cuidados": ["Não use saldo negativo como estoque real: investigue vendas sem entrada ou erros de digitação.",
                     "Produtos sem movimentação nos últimos 90 dias têm cobertura em branco; verifique itens parados pelo valor imobilizado."],
    },
    "Módulo 07 — Financeiro": {
        "objetivo": "Controlar contas a receber e a pagar, recebimentos, pagamentos, caixa/bancos, transferências, fluxo de caixa, DRE gerencial e orçamento.",
        "onde": "FIN_RECEBER, FIN_RECEBER_AVULSO, FIN_RECEBIMENTOS, FIN_PAGAR, FIN_PAGAR_AVULSO, FIN_PAGAMENTOS, FIN_MOV_CAIXA, FIN_TRANSFERENCIAS, FIN_SALDOS_CONTAS, FIN_FLUXO, FIN_FLUXO_DIARIO, FIN_DRE, FIN_ORCAMENTO, REL_FINANCEIRO, DASH_FINANCEIRO.",
        "preencher": ["Cadastre contas em 00_CONTAS com saldo inicial e categorias em 00_CATEGORIAS com grupo financeiro.",
                      "Títulos de venda e compra são automáticos (FIN_RECEBER/FIN_PAGAR). Outras receitas/despesas entram em FIN_RECEBER_AVULSO/FIN_PAGAR_AVULSO.",
                      "Registre baixas (totais ou parciais) em FIN_RECEBIMENTOS/FIN_PAGAMENTOS usando o ID_TITULO e a conta.",
                      "Registre aportes, retiradas e tarifas em FIN_MOV_CAIXA e transferências em FIN_TRANSFERENCIAS.",
                      "Defina o ano em FIN_FLUXO e FIN_DRE (célula B4) e o mês/ano em FIN_FLUXO_DIARIO (B4/D4)."],
        "formulas": "Parcelas automáticas: EDATE(1º vencimento, parcela−1), valor = ROUND(total/parcelas,2) com ajuste na última; SALDO=MAX(0,VALOR−recebido); SITUACAO (Recebido/Parcial/Vencido/Em aberto); juros/multa estimados por CFG_JUROS_MORA/CFG_MULTA; saldos por conta; DRE por competência; fluxo por caixa.",
        "relacoes": "VEN_PEDIDOS → FIN_RECEBER → FIN_RECEBIMENTOS; COM_COMPRAS → FIN_PAGAR → FIN_PAGAMENTOS; 00_CONTAS → FIN_SALDOS_CONTAS; FIN_PAGAR_AVULSO (Despesa) e VEN_PEDIDOS (Faturado) → FIN_DRE/FIN_ORCAMENTO; tudo alimenta FIN_FLUXO e dashboards.",
        "resultados": "Carteira em aberto, inadimplência, aging, saldo por conta, fluxo realizado/projetado, DRE gerencial, orçamento previsto x realizado.",
        "exemplo": "Pedido de R$ 260,00 em 3 parcelas com 1º vencimento em 10/03/2026 gera 10/03 (R$ 86,67), 10/04 (R$ 86,67) e 10/05 (R$ 86,66). Um recebimento de R$ 86,67 em 15/03 quita a primeira parcela.",
        "limitacoes": ["Não há conciliação bancária automática nem importação de extrato OFX; use CSV de movimentos/recebimentos/pagamentos.",
                       "Juros/multa são estimativas configuráveis, não cálculo contratual nem contábil.",
                       "Provisões e recorrências são sinalizadas por colunas (RECORRENTE, PERIODICIDADE, PROVISAO), sem geração automática de lançamentos futuros.",
                       "DRE é gerencial e simplificado; não substitui contabilidade oficial."],
        "cuidados": ["Não digite em FIN_RECEBER/FIN_PAGAR nem em FIN_SALDOS_CONTAS: são calculados.",
                     "Use IDs de título exatos (ex.: PED-0001-01, CMP-0001-01, REC-0001, PAG-0001); o TITULO_VALIDO confere.",
                     "Despesas recorrentes devem ser lançadas mês a mês (cópia/importação CSV)."],
    },
    "Módulo 08 — Serviços e Operações": {
        "objetivo": "Controlar ordens de serviço, apontamentos de horas/materiais, projetos, tarefas, prazos e rentabilidade.",
        "onde": "SRV_ORDENS, SRV_APONTAMENTOS, PRJ_PROJETOS, PRJ_TAREFAS, DASH_OPERACOES.",
        "preencher": ["Abra a OS em SRV_ORDENS com cliente, serviço, responsável, prioridade, prazo e valor cobrado.",
                      "Aponte horas, materiais e deslocamentos em SRV_APONTAMENTOS usando o ID_OS.",
                      "Cadastre projetos em PRJ_PROJETOS e tarefas em PRJ_TAREFAS (responsável = nome do colaborador para produtividade)."],
        "formulas": "OS: HORAS_APONTADAS/ CUSTO_TOTAL por SUMIFS; RESULTADO=valor−custo; MARGEM; DIAS_EXECUCAO; SITUACAO_PRAZO. Projetos: HORAS/CUSTO das tarefas, PERCENTUAL_CONCLUIDO (média), RESULTADO_ESTIMADO, TAREFAS_ATRASADAS.",
        "relacoes": "SRV_APONTAMENTOS.ID_OS → SRV_ORDENS; PRJ_TAREFAS.ID_PROJETO → PRJ_PROJETOS; responsáveis alimentam a produtividade em PES_COLABORADORES; horas e OS entram nos dashboards.",
        "resultados": "Custo, receita, resultado, margem e prazo das OS; progresso, atrasos e resultado estimado dos projetos; horas apontadas.",
        "exemplo": "OS com 3 horas a R$ 60,00 + material de R$ 50,00 = custo R$ 230,00; valor cobrado R$ 500,00 → resultado R$ 270,00 e margem 54%.",
        "limitacoes": ["As horas não são cronometradas automaticamente; dependem de apontamento.",
                       "Os indicadores da OS são gerenciais e não substituem apuração contábil de serviços."],
        "cuidados": ["Informe custo unitário real das horas/materiais; sem isso o resultado fica superestimado.",
                     "Use os status Concluída/Cancelada corretamente para prazos e dashboards."],
    },
    "Módulo 09 — Produção": {
        "objetivo": "Estruturar fichas técnicas, ordens de produção, consumo de materiais, custos, rendimento e variações.",
        "onde": "PRO_FICHAS, PRO_ORDENS, PRO_CONSUMOS, DASH_PRODUCAO.",
        "preencher": ["Cadastre a ficha técnica em PRO_FICHAS: produto acabado, componente, quantidade por unidade e perda.",
                      "Abra a OP em PRO_ORDENS com quantidade planejada, mão de obra e outros custos.",
                      "Registre os consumos reais em PRO_CONSUMOS; ao concluir, informe quantidade produzida, perdas, data de conclusão e status Concluída."],
        "formulas": "Ficha: CUSTO_UNITARIO (custo médio do componente), CUSTO_COMPONENTE=qtd×(1+perda)×custo. OP: custo material planejado = qtd planejada × soma ficha; custo real = SUMIFS consumos; custo total = real + mão de obra + outros; custo/unidade; rendimento; variação de material.",
        "relacoes": "PRO_FICHAS liga VEN_PRODUTOS (acabado e componentes); PRO_CONSUMOS baixa componentes em EST_SALDOS; OP Concluída dá entrada do produto acabado; custos aparecem no DASH_PRODUCAO.",
        "resultados": "Custo planejado x real, custo por unidade, rendimento, perdas e variação de material; estoque de acabados e consumo de insumos.",
        "exemplo": "Ficha: 2 unidades de componente a R$ 5,00 = R$ 10,00 por acabado. OP de 10 unidades consome 20 componentes (R$ 100,00), mão de obra R$ 100,00 e outros R$ 20,00: custo total R$ 220,00 (R$ 22,00/un.).",
        "limitacoes": ["Sem controle de ordens de produção por estágio/centro de trabalho ou apontamento de horas de máquina.",
                       "Não há baixa automática de componentes pela ficha técnica: o consumo real deve ser informado em PRO_CONSUMOS."],
        "cuidados": ["Se o consumo não for lançado, o custo real fica menor e o estoque de componentes não é baixado.",
                     "Ordens canceladas não geram entrada de acabados nem custo no dashboard."],
    },
    "Módulo 10 — Marketing": {
        "objetivo": "Avaliar campanhas, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS sem integrações online.",
        "onde": "MKT_CAMPANHAS, DASH_MARKETING.",
        "preencher": ["Cadastre a campanha com ID, canal, datas, investimento, orçamento e situação.",
                      "Informe o ID da campanha em CRM_LEADS.CAMPANHA e em VEN_PEDIDOS.CAMPANHA para atribuição.",
                      "Atualize investimento realizado; o restante é calculado."],
        "formulas": "LEADS_GERADOS = COUNTIFS em CRM_LEADS; CONVERSOES = leads convertidos; TAXA_CONVERSAO; RECEITA_ATRIBUIDA = SUMIFS em pedidos faturados; CUSTO_POR_LEAD; CAC; ROI=(receita−investimento)/investimento; ROAS=receita/investimento; STATUS_ORCAMENTO.",
        "relacoes": "CRM_LEADS.CAMPANHA e VEN_PEDIDOS.CAMPANHA → MKT_CAMPANHAS.ID_CAMPANHA.",
        "resultados": "Custo por lead, CAC, ROI, ROAS, conversão e receita atribuída por campanha e por canal no dashboard.",
        "exemplo": "Campanha com investimento R$ 500,00, 2 leads, 1 conversão e receita atribuída de R$ 570,00: CPL R$ 250,00, CAC R$ 500,00, ROI 14% e ROAS 1,14.",
        "limitacoes": ["Atribuição é manual (ID_CAMPANHA nos leads/pedidos); não há rastreamento de cliques ou pixels.",
                       "O ROI usa receita líquida antes de custos dos produtos; para lucro real, considere o CMV."],
        "cuidados": ["Sem campanha preenchida nos leads/pedidos, não há atribuição.",
                     "Mantenha o investimento atualizado para CPL/CAC/ROI confiáveis."],
    },
    "Módulo 11 — Pessoas e Equipe": {
        "objetivo": "Controle gerencial de colaboradores/prestadores, horas, ausências, reembolsos, tarefas e custo de pessoal.",
        "onde": "PES_COLABORADORES, PES_HORAS, PES_AUSENCIAS, PES_REEMBOLSOS, DASH_ADMINISTRATIVO.",
        "preencher": ["Cadastre pessoas em PES_COLABORADORES com custo mensal e status.",
                      "Registre horas em PES_HORAS (com projeto/OS opcional), ausências em PES_AUSENCIAS e reembolsos/adiantamentos em PES_REEMBOLSOS.",
                      "Use o mesmo nome do colaborador em PRJ_TAREFAS.RESPONSAVEL para produtividade."],
        "formulas": "CUSTO_HORA = custo mensal ÷ (CFG_DIAS_UTEIS×8); CUSTO_TOTAL = horas×custo hora; em colaboradores: horas, custo das horas, tarefas abertas/concluídas, taxa de conclusão, dias de ausência, reembolsos pendentes; DIAS de ausência = fim−início+1.",
        "relacoes": "PES_HORAS → PES_COLABORADORES; PES_HORAS.ID_PROJETO/ID_OS opcionais; PRJ_TAREFAS.RESPONSAVEL por nome; reembolsos não geram automaticamente contas a pagar.",
        "resultados": "Custo de horas, produtividade em tarefas, ausências e reembolsos pendentes.",
        "exemplo": "Custo mensal R$ 4.400,00 ÷ (22×8) = R$ 25,00/hora; 4 horas registradas = R$ 100,00 de custo.",
        "limitacoes": ["NÃO substitui folha de pagamento oficial, eSocial ou controle trabalhista legal.",
                       "Custo mensal é gerencial; encargos e benefícios devem ser informados manualmente no custo."],
        "cuidados": ["O custo/hora é uma estimativa gerencial e pode variar com dias úteis e faltas.",
                     "Reembolsos pagos não baixam automaticamente o caixa; registre o pagamento no financeiro."],
    },
    "Módulo 12 — Documentos e Controle Administrativo": {
        "objetivo": "Registrar contratos, certidões, propostas e comprovantes com validade, alertas e link local para o arquivo.",
        "onde": "DOC_DOCUMENTOS e DASH_ADMINISTRATIVO.",
        "preencher": ["Cadastre o documento com categoria, título, número, emissão, validade e caminho local do arquivo.",
                      "Marque ARQUIVADO = Sim quando não precisar mais de alerta.",
                      "Use a coluna LINK ou o caminho local para abrir o arquivo."],
        "formulas": "DIAS_PARA_VENCER = validade − DATA_REFERENCIA; SITUACAO_DOC (Vigente, A vencer se ≤ CFG_ALERTA_DOC dias, Vencido, Sem validade, Arquivado); LINK via HYPERLINK local.",
        "relacoes": "ID_CLIENTE/ID_FORNECEDOR opcionais para relacionamento; dashboard administrativo conta vencidos e a vencer.",
        "resultados": "Painel de documentos vencidos/a vencer; histórico documental.",
        "exemplo": "Documento com validade 30/06/2026 e DATA_REFERENCIA 15/06/2026 (alerta de 30 dias) aparece como 'A vencer'.",
        "limitacoes": ["Os arquivos não são armazenados dentro da planilha; apenas o caminho local é registrado.",
                       "Links locais podem quebrar se o arquivo for movido ou o caminho mudar de computador."],
        "cuidados": ["Não use caminhos de rede/URLs externas se precisar de funcionamento 100% offline.",
                     "Proteja os arquivos referenciados com backup próprio."],
    },
    "Módulo 13 — Controle Fiscal Gerencial": {
        "objetivo": "Registrar referências de documentos fiscais, tributos destacados, obrigações, vencimentos e pagamentos para controle gerencial.",
        "onde": "FIS_DOCUMENTOS, FIS_OBRIGACOES, DASH_ADMINISTRATIVO.",
        "preencher": ["Registre NF-e/NFS-e/NFC-e/CT-e recebidos ou emitidos com valores e tributos destacados.",
                      "Cadastre obrigações com competência, vencimento, valor estimado, pagamento e caminho da guia.",
                      "Ajuste as alíquotas estimadas em 00_CONFIG."],
        "formulas": "TOTAL_TRIBUTOS = soma dos tributos destacados; ALIQUOTA_EFETIVA = total tributos ÷ valor total; em obrigações: DIAS_PARA_VENCER, SITUACAO (Paga, Atrasada, A vencer, Pendente) e LINK da guia.",
        "relacoes": "ID_FORNECEDOR/ID_CLIENTE/ID_COMPRA opcionais; obrigações e documentos alimentam DASH_ADMINISTRATIVO e alertas.",
        "resultados": "Carga tributária destacada, obrigações a vencer/atrasadas/pagas e histórico.",
        "exemplo": "NF-e de R$ 5.000,00 com ICMS R$ 600,00, PIS R$ 100,00 e COFINS R$ 200,00: total R$ 900,00 (alíquota efetiva 18%).",
        "limitacoes": ["NÃO emite documentos fiscais, NÃO transmite declarações e NÃO calcula tributos oficiais.",
                       "Alíquotas são estimativas configuráveis sujeitas à validação de profissional habilitado."],
        "cuidados": ["Não use este módulo como escrituração fiscal oficial.",
                     "Mantenha guias e comprovantes em caminhos locais seguros."],
    },
    "Módulo 14 — Relatórios": {
        "objetivo": "Oferecer relatórios prontos com rankings, séries mensais e posição financeira/estoque.",
        "onde": "REL_VENDAS, REL_CLIENTES, REL_ESTOQUE, REL_FINANCEIRO.",
        "preencher": ["Ajuste o período em B4/D4 (REL_VENDAS, REL_CLIENTES, REL_FINANCEIRO); REL_ESTOQUE é posição atual.",
                      "Os blocos 'BASE DE CÁLCULO' são calculados; não digite neles."],
        "formulas": "Rankings por SMALL + MATCH em colunas de rank calculadas; SUMIFS/COUNTIFS para séries; aging com SUMIFS por faixa de vencimento.",
        "relacoes": "Leem VEN_PEDIDOS, VEN_ITENS, CRM_CLIENTES, EST_SALDOS, FIN_RECEBER/PAGAR, FIN_RECEBIMENTOS/PAGAMENTOS.",
        "resultados": "Top 10 produtos/serviços, evolução mensal de vendas, top 15 clientes, top 15 estoque, aging e resumo de caixa.",
        "exemplo": "No REL_VENDAS com período 01/01/2026–15/06/2026, o top produto é definido pela receita de itens faturados no período; produtos sem venda não aparecem.",
        "limitacoes": ["Os rankings usam o período próprio de cada relatório; não herdam filtros dos dashboards.",
                       "A receita de itens não inclui rateio do desconto extra do pedido."],
        "cuidados": ["Períodos invertidos (início > fim) retornam zeros; confira as datas.",
                     "Para detalhamento por cliente/produto, use filtros nas tabelas de origem."],
    },
    "Módulo 15 — Central de Calculadoras": {
        "objetivo": "Disponibilizar 45 calculadoras independentes com entradas, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas.",
        "onde": "CALCULADORAS (hub) e abas C01_* a T05_* (45 abas).",
        "preencher": ["Abra a calculadora desejada pelo hub ou pela aba; edite apenas as células brancas (DADOS DE ENTRADA).",
                      "Leia os resultados e a memória de cálculo; verifique premissas e avisos antes de decidir."],
        "formulas": "Fórmulas financeiras e comerciais padrão (juros simples/compostos, Price, VP/VF, ROI, payback, ponto de equilíbrio, custo médio, ABC etc.), documentadas em cada aba e em FORMULAS-E-CALCULADORAS.md.",
        "relacoes": "Algumas calculadoras usam parâmetros CFG_* (ex.: CFG_ABC_A, CFG_COMISSAO) e E09 consulta o valor total de EST_SALDOS; por padrão são independentes.",
        "resultados": "Até 8 indicadores por calculadora, com memória e interpretação em texto.",
        "exemplo": "C01 Markup: custo R$ 100,00 e markup 40% → preço R$ 140,00, lucro R$ 40,00 e margem 28,57%.",
        "limitacoes": ["São calculadoras gerenciais; não substituem laudos, contabilidade ou análise jurídica.",
                       "Alguns resultados são textuais (ex.: regime tributário indicado) e dependem de premissas do usuário."],
        "cuidados": ["Confira a unidade (R$, %, dias, meses) antes de interpretar.",
                     "Percentuais devem ser digitados como % (ex.: 10%); a planilha armazena 10% como 0,10 internamente."],
    },
    "Módulo 16 — Interface, Intercâmbio, Mobile e Licença": {
        "objetivo": "Integrar navegação, importação/exportação, backup, painéis mobile e painel de licença offline UOL.",
        "onde": "00_INICIO, 00_AJUDA, IMP_EXPORT, LICENCA, MOB_PAINEL, MOB_FINANCEIRO, MOB_COMERCIAL.",
        "preencher": ["Use 00_INICIO/00_AJUDA para navegar; IMP_EXPORT descreve formatos, modelos e comandos da CLI.",
                      "Nos painéis mobile, edite apenas as datas do período (B4/D4).",
                      "Para licenciamento, siga os 5 passos em LICENCA e execute o adaptador (macro) em desktop suportado."],
        "formulas": "Painéis mobile reutilizam SUMIFS/COUNTIFS/SUMPRODUCT dos módulos; LICENCA expõe intervalos nomeados LIC_* preenchidos pelo adaptador via UOL Agent.",
        "relacoes": "A CLI intercambio.py opera sobre o arquivo .xlsx (importação/exportação/backup); o UOL Agent e o License Manager ficam em repositório separado.",
        "resultados": "Navegação integrada, modelos CSV, backups com SHA-256, painéis de bolso e status de licença.",
        "exemplo": "Importe clientes com 'intercambio.py importar ... --validar' e depois '--aplicar --backup-dir 06_BACKUPS/'.",
        "limitacoes": ["Os painéis mobile são abas de largura reduzida no mesmo arquivo; não são um aplicativo nativo.",
                       "Em aplicativos móveis/visualizadores sem macros, o painel LICENCA é apenas informativo."],
        "cuidados": ["Mantenha backups versionados antes de importações; a CLI preserva os dados existentes, mas não substitui backup externo.",
                     "Não embuta chaves privadas em nenhum arquivo do produto."],
    },
}


def md_escape(s) -> str:
    if s is None:
        return ""
    return str(s).replace("|", "\\|").replace("\n", " ")


def gen_dicionario():
    out = []
    out.append("# DICIONÁRIO DE DADOS — KORVETLIA SUITE\n")
    out.append("> Gerado automaticamente a partir de `01_PRODUCAO/KORVETLIA_SUITE/data_model/schema.json` na versão 1.0.0.\n")
    out.append("Convenções: linha 4 = cabeçalho; dados a partir da linha 5; colunas `input`/`config` são editáveis; colunas `formula` são calculadas e protegidas. "
               "Capacidade = quantidade de linhas de dados pré-dimensionadas. Consulte também `FORMULAS-E-CALCULADORAS.md`.\n")
    out.append("## Resumo de capacidades\n")
    out.append("| Planilha | Título | Categoria | Linhas | Faixa de dados | Descrição |\n|---|---|---|---:|---|---|\n")
    for s in SCHEMA["sheets"]:
        out.append(f"| `{s['name']}` | {md_escape(s['title'])} | {s['category']} | {s['capacity']} | 5–{s['last_row']} | {md_escape(s['description'])} |\n")
    out.append("\n## Colunas por planilha\n")
    for s in SCHEMA["sheets"]:
        out.append(f"\n### {s['name']} — {s['title']}\n\n**Objetivo:** {s['description']}\n\n")
        if s.get("notes"):
            out.append(f"**Observações:** {s['notes']}\n\n")
        out.append("| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |\n|---|---|---|---|---|---|---|---|\n")
        for c in s["columns"]:
            out.append("| `{key}` | {header} | {kind} | {fmt} | {req} | {desc} | {ex} | {rel} |\n".format(
                key=c["key"], header=md_escape(c["header"]), kind=c["kind"], fmt=c.get("format") or "geral",
                req="Sim" if c["required"] else "", desc=md_escape(c.get("description")), ex=md_escape(c.get("example")),
                rel=md_escape(c.get("relation")) or ""))
    out.append("\n## Parâmetros de configuração (00_CONFIG)\n\n| Nome definido | Parâmetro | Valor padrão | Unidade | Descrição |\n|---|---|---|---|---|\n")
    for p in SCHEMA["config_parameters"]:
        out.append(f"| `{p['defined_name']}` | {md_escape(p['name'])} | `{md_escape(p['default'])}` | {p['unit']} | {md_escape(p['description'])} |\n")
    out.append("\n## Listas auxiliares (00_TABELAS)\n\n| Chave | Título | Valores | Descrição |\n|---|---|---|---|\n")
    for l in SCHEMA["aux_lists"]:
        out.append(f"| `{l['key']}` | {l['title']} | {', '.join(l['values'])} | {md_escape(l['description'])} |\n")
    out.append("\n## Relacionamentos principais\n")
    rels = [
        "`VEN_ITENS.ID_PEDIDO` → `VEN_PEDIDOS.ID_PEDIDO`; `VEN_PEDIDOS.ID_CLIENTE` → `CRM_CLIENTES.ID_CLIENTE`.",
        "`VEN_PEDIDOS` (status Faturado/Entregue) → parcelas em `FIN_RECEBER` → baixas em `FIN_RECEBIMENTOS`.",
        "`VEN_ITENS` (Produto, pedido faturado) → saída em `EST_SALDOS`; `VEN_ITENS.CODIGO_ITEM` → `VEN_PRODUTOS.CODIGO` ou `VEN_SERVICOS.CODIGO_SERVICO`.",
        "`COM_COMPRAS` (Recebida) → entrada e custo médio em `EST_SALDOS`/`VEN_PRODUTOS`; (Aprovada/Enviada/Recebida) → parcelas em `FIN_PAGAR` → `FIN_PAGAMENTOS`.",
        "`PRO_FICHAS` → custo planejado em `PRO_ORDENS`; `PRO_CONSUMOS` → baixa de componentes; `PRO_ORDENS` (Concluída) → entrada de acabados.",
        "`SRV_APONTAMENTOS.ID_OS` → `SRV_ORDENS`; `PRJ_TAREFAS.ID_PROJETO` → `PRJ_PROJETOS`; `RESPONSAVEL` (nome) → `PES_COLABORADORES.NOME` na produtividade.",
        "`CRM_LEADS.CAMPANHA` e `VEN_PEDIDOS.CAMPANHA` → `MKT_CAMPANHAS.ID_CAMPANHA`.",
        "`FIN_RECEBER`/`FIN_RECEBER_AVULSO` e `FIN_PAGAR`/`FIN_PAGAR_AVULSO` → saldos e aging; `FIN_MOV_CAIXA`/`FIN_TRANSFERENCIAS` → `FIN_SALDOS_CONTAS`.",
        "`00_CATEGORIAS.GRUPO` define o grupo no DRE/orçamento; `00_CENTROS_CUSTO` é opcional em despesas, compras e pedidos.",
    ]
    for x in rels:
        out.append(f"- {x}\n")
    out.append("\n## Limites e desempenho\n")
    out.append("- Capacidades: ver tabela de resumo. As tabelas derivadas `FIN_RECEBER` e `FIN_PAGAR` têm 500 × 12 = 6.000 linhas cada.\n")
    out.append("- Não insira colunas no meio das tabelas nem renomeie abas/cabeçalhos; as fórmulas usam referências absolutas e nomes definidos.\n")
    out.append("- Para ampliar capacidade, replique o padrão de fórmulas e ajuste os intervalos com apoio técnico; teste o recálculo no Excel e no LibreOffice.\n")
    out.append("- Fórmulas evitam referências de coluna inteira; `TODAY()` é centralizado em `DATA_REFERENCIA`; não há funções dinâmicas (FILTER, XLOOKUP, LET etc.).\n")
    (OUT / "DICIONARIO-DE-DADOS.md").write_text("".join(out), encoding="utf-8")


def gen_formulas():
    out = []
    out.append("# FÓRMULAS E CALCULADORAS — KORVETLIA SUITE\n")
    out.append("> Gerado a partir do modelo lógico central. As fórmulas abaixo são as fórmulas reais gravadas nas células (com referências relativas convertidas em tokens `{r}`, `{c:CHAVE}`, `{rng:CHAVE}`).\n")
    out.append("## Convenções de fórmula\n")
    out.append("- `{r}` = linha atual; `{c:CHAVE}{r}` = célula da coluna CHAVE na linha atual; `{rng:CHAVE}` = intervalo absoluto da coluna CHAVE; `{rng:ABA.CHAVE}` = intervalo em outra aba.\n")
    out.append("- Funções usadas: IF, IFERROR, AND, OR, NOT, SUM, SUMIFS, COUNTIFS, COUNTIF, INDEX, MATCH, VLOOKUP (não usado), EDATE, EOMONTH, YEAR, MONTH, DATE, TEXT, ROUND, ROUNDUP, MAX, MIN, ABS, ISNUMBER, LEN, MID, LEFT, REPT, HYPERLINK, SUMPRODUCT, AVERAGEIFS, SQRT. Nenhuma função dinâmica moderna (FILTER/UNIQUE/SORT/XLOOKUP/LET) e nenhuma referência de coluna inteira.\n")
    out.append("- `DATA_REFERENCIA` centraliza HOJE() (padrão); parâmetros `CFG_*` ficam em 00_CONFIG e podem ser alterados sem editar fórmulas.\n")
    out.append("- Validações e formatação condicional são aplicadas por intervalo; não constituem criptografia.\n\n")
    out.append("## Fórmulas por planilha\n")
    for s in SCHEMA["sheets"]:
        fcols = [c for c in s["columns"] if c.get("formula")]
        if not fcols:
            continue
        out.append(f"\n### {s['name']} — {s['title']}\n\n")
        out.append("| Coluna | Fórmula (modelo) | Descrição |\n|---|---|---|\n")
        for c in fcols:
            out.append(f"| {md_escape(c['header'])} (`{c['key']}`) | `{md_escape(c['formula'])}` | {md_escape(c.get('description'))} |\n")
    out.append("\n## Calculadoras — 45 calculadoras\n")
    for c in CALCS:
        out.append(f"\n### {c['code']} — {c['title']} ({c['category']})\n\n**Objetivo:** {c['objective']}\n\n")
        out.append("**Entradas:**\n\n| Chave | Parâmetro | Unidade | Padrão | Explicação |\n|---|---|---|---|---|\n")
        for i in c["inputs"]:
            out.append(f"| `{i['key']}` | {md_escape(i['label'])} | {i['unit']} | {i['default']} | {md_escape(i['desc'])} |\n")
        out.append("\n**Resultados e fórmulas:**\n\n| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |\n|---|---|---|---|---|\n")
        for o in c["outputs"]:
            out.append(f"| `{o['key']}` | {md_escape(o['label'])} | {o['unit']} | `{md_escape(o['formula'])}` | {md_escape(o['formula_text'])} |\n")
        out.append("\n**Memória de cálculo:** " + "; ".join(f"{m['label']} = `{m['formula']}`" for m in c["memory"]) + ".\n")
        out.append(f"\n**Interpretação:** `{md_escape(c['interpretation'])}`\n\n**Exemplo:** {c['example']}\n\n**Avisos:** " + " ".join("• " + w for w in c["warnings"]) + "\n")
    (OUT / "FORMULAS-E-CALCULADORAS.md").write_text("".join(out), encoding="utf-8")


# complete missing sheet definitions for custom sheets (for the manual)
CUSTOM_DESC = {
    "REL_VENDAS": ("Relatório de vendas", "Top 10 produtos e serviços por receita de itens no período; evolução mensal de vendas faturadas."),
    "REL_ESTOQUE": ("Relatório de estoque", "Posição consolidada, resumo ABC e top 15 produtos por valor imobilizado."),
    "REL_FINANCEIRO": ("Relatório financeiro", "Resumo de caixa do período, aging de recebíveis/pagáveis e evolução mensal."),
    "REL_CLIENTES": ("Relatório de clientes", "Top 15 clientes por receita líquida no período e base por cliente."),
    "FIN_FLUXO": ("Fluxo de caixa mensal", "Entradas/saídas realizadas e valores em aberto por vencimento; saldos acumulados realizado e projetado; gráficos."),
    "FIN_FLUXO_DIARIO": ("Fluxo de caixa diário e semanal", "Detalhamento diário do mês selecionado e resumo semanal."),
    "FIN_DRE": ("DRE gerencial", "Receita bruta, deduções, custos, despesas, tributos estimados, resultado e margens por mês."),
    "IMP_EXPORT": ("Central de intercâmbio e backup", "Formatos, modelos CSV, comandos da CLI, política de importação e backup."),
    "LICENCA": ("Licença e ativação UOL", "Painel de licenciamento, instruções, diagnóstico e limites offline."),
    "MOB_PAINEL": ("Mobile — painel essencial", "Indicadores essenciais em coluna única para telas pequenas."),
    "MOB_FINANCEIRO": ("Mobile — financeiro", "Entradas, saídas, resultado de caixa, vencidos e saldo."),
    "MOB_COMERCIAL": ("Mobile — comercial e CRM", "Vendas, pedidos, orçamentos, conversão, leads e clientes."),
}
for _d in SCHEMA.get("dashboards", []):
    CUSTOM_DESC[_d["sheet"]] = (_d["title"], _d["description"])


def gen_modulos():
    out = []
    out.append("# MÓDULOS E FUNCIONALIDADES — KORVETLIA SUITE\n")
    out.append("A versão 1.0.0 é composta por 121 planilhas integradas: 68 planilhas de dados/configuração, 11 dashboards, 4 relatórios, 3 demonstrativos financeiros customizados, 45 calculadoras, 1 hub de calculadoras e 7 planilhas institucionais/de interface. "
               "Todas as fórmulas são nativas (sem macros obrigatórias) e funcionam offline.\n")
    out.append("\n## Mapa de módulos\n")
    out.append("| Módulo | Planilhas principais |\n|---|---|\n")
    for title, sheets, custom in MODULES:
        if "Calculadoras" in title:
            content = "CALCULADORAS + 45 abas C01_* … T05_*"
        else:
            names = [f"`{x}`" for x in sheets] + [f"`{x}`" for x in custom]
            content = ", ".join(names)
        out.append(f"| {title} | {content} |\n")
    out.append("\n")
    for title, sheets, custom in MODULES:
        out.append(f"\n## {title}\n")
        if "Calculadoras" in title:
            out.append("\n**Funcionalidades:** 45 calculadoras independentes organizadas em 4 categorias (Comercial e precificação — 14; Financeiras — 16; Estoque — 10; Tributárias e empresariais — 5), cada uma com dados de entrada, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas.\n")
            out.append("\n| Código | Calculadora | Categoria | Aba |\n|---|---|---|---|\n")
            for c in CALCS:
                out.append(f"| {c['code']} | {c['title']} | {c['category']} | `{c['sheet']}` |\n")
            continue
        for name in sheets:
            if name not in SCHEETS:
                desc = CUSTOM_DESC.get(name)
                if desc:
                    out.append(f"\n### {name} — {desc[0]} (customizada)\n\n{desc[1]}\n\n- Planilha calculada, com filtros na própria aba.\n")
                continue
            s = SCHEETS[name]
            out.append(f"\n### {s['name']} — {s['title']}\n\n{s['description']}\n\n")
            out.append(f"- Capacidade: **{s['capacity']}** linhas de dados (linhas 5 a {s['last_row']}); cabeçalho na linha 4.\n")
            inputs = [c["header"] for c in s["columns"] if c["kind"] in ("input", "config")]
            formulas = [c["header"] for c in s["columns"] if c["kind"] == "formula"]
            if inputs:
                out.append(f"- Campos de entrada: {', '.join(inputs)}.\n")
            if formulas:
                out.append(f"- Colunas calculadas: {', '.join(formulas)}.\n")
            req = [c["header"] for c in s["columns"] if c["required"]]
            if req:
                out.append(f"- Obrigatórios: {', '.join(req)}.\n")
            if s.get("notes"):
                out.append(f"- Observação: {s['notes']}\n")
        for name in custom:
            desc = CUSTOM_DESC.get(name)
            if desc:
                out.append(f"\n### {name} — {desc[0]} (customizada)\n\n{desc[1]}\n\n- Planilha calculada, sem entrada de dados (exceto filtros/período indicados na própria aba).\n")
    out.append("\n## Recursos transversais\n")
    out.append("- **Navegação:** 00_INICIO (capa com logotipo, KPIs e 27 atalhos), 00_AJUDA (guia), links '◀ Início' em todas as abas e hyperlinks internos.\n")
    out.append("- **Importação/exportação/backup:** IMP_EXPORT + CLI `interfaces/intercambio.py` (CSV UTF-8, XLSX, ODS via LibreOffice, PDF, JSON; backup ZIP com manifesto e SHA-256; restauração verificada).\n")
    out.append("- **Mobile:** MOB_PAINEL, MOB_FINANCEIRO e MOB_COMERCIAL (colunas estreitas, cartões empilhados, filtros de período).\n")
    out.append("- **Licenciamento:** LICENCA + UOL Agent no desktop + adaptadores Excel/LibreOffice; limites documentados.\n")
    out.append("- **Privacidade:** sem macros obrigatórias, sem telemetria, sem links externos obrigatórios, sem chamadas de rede.\n")
    (OUT / "MODULOS-E-FUNCIONALIDADES.md").write_text("".join(out), encoding="utf-8")


def gen_manual():
    out = []
    out.append("# MANUAL COMPLETO — KORVETLIA SUITE v1.0.0\n")
    out.append("> KORVETLIA SUITE — Gestão Empresarial Integrada. Software proprietário. PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Contato: jonathandebritolabs@gmail.com.\n")
    out.append("\n## 1. Apresentação\n")
    out.append("O Korvetlia Suite é um software de gestão empresarial baseado em planilhas eletrônicas, offline e local-first. "
               "Reúne CRM, ERP, BI, dashboards, financeiro, comercial, estoque, compras, serviços, produção, marketing, pessoas, documentos, fiscal gerencial e 45 calculadoras em um único arquivo `.xlsx`/`.ods`. "
               "Os dados permanecem no arquivo local; não há telemetria, login em nuvem ou envio automático de informações.\n")
    out.append("\n## 2. Formatos e requisitos\n")
    out.append("- Formatos oficiais: Microsoft Excel `.xlsx` e LibreOffice Calc `.ods` (além de CSV UTF-8, PDF e JSON para intercâmbio).\n")
    out.append("- Requisitos: Excel desktop (preferencial Windows) ou LibreOffice Calc; 4 GB de RAM recomendados; não requer internet.\n")
    out.append("- Macros são opcionais e usadas apenas para o adaptador de licenciamento UOL; nenhuma operação de gestão depende de macros.\n")
    out.append("\n## 3. Primeiros passos\n")
    out.append("1. Abra o arquivo e leia `00_AJUDA` e `00_INICIO`.\n2. Em `00_CONFIG`, ajuste `DATA_REFERENCIA`, juros, multa, comissão, taxas, parâmetros de estoque, alertas e alíquotas estimadas.\n"
               "3. Cadastre empresas, filiais, centros de custo, categorias, contas e formas de pagamento (`00_*`).\n"
               "4. Cadastre produtos e serviços.\n5. Alimente CRM, vendas, compras, estoque, financeiro, serviços, produção, marketing, pessoas, documentos e fiscal.\n"
               "6. Consulte dashboards, relatórios e calculadoras.\n7. Exporte/importe com `IMP_EXPORT` e a CLI; gere backups em `06_BACKUPS/`.\n")
    out.append("\n## 4. Convenções visuais e regras de preenchimento\n")
    out.append("- Branco = entrada manual; cinza-prata = fórmula automática (protegida); destaque = resultado; cinza claro = configuração; amarelo/vermelho = atenção/erro.\n")
    out.append("- IDs são únicos e definidos pelo usuário; nunca use o número da linha como identificador.\n")
    out.append("- Preencha a partir da primeira linha vazia; as tabelas são pré-dimensionadas. Não insira colunas no meio das tabelas.\n")
    out.append("- Proteção de planilha é contra edição acidental, sem senha; não é criptografia. Guarde backups e controle o acesso ao arquivo.\n")
    out.append("- O status Faturado/Entregue no pedido reconhece receita, gera recebíveis e baixa estoque; Aprovada/Enviada/Recebida na compra gera contas a pagar; Recebida na compra dá entrada no estoque.\n")
    out.append("\n## 5. Módulos — guia detalhado\n")
    for title, sheets, custom in MODULES:
        g = GUIDES[title]
        out.append(f"\n### {title}\n")
        out.append(f"**Objetivo:** {g['objetivo']}\n\n")
        out.append(f"**Onde encontrar:** {g['onde']}\n\n")
        out.append("**Como preencher:**\n" + "".join(f"- {x}\n" for x in g["preencher"]) + "\n")
        out.append(f"**Fórmulas utilizadas:** {g['formulas']}\n\n")
        out.append(f"**Relacionamentos:** {g['relacoes']}\n\n")
        out.append(f"**Resultados:** {g['resultados']}\n\n")
        out.append(f"**Exemplo:** {g['exemplo']}\n\n")
        out.append("**Limitações:**\n" + "".join(f"- {x}\n" for x in g["limitacoes"]) + "\n")
        out.append("**Cuidados e erros comuns:**\n" + "".join(f"- {x}\n" for x in g["cuidados"]) + "\n")
        if "Calculadoras" in title:
            out.append("\n**Calculadoras disponíveis:**\n\n| Código | Calculadora | Categoria |\n|---|---|---|\n")
            for c in CALCS:
                out.append(f"| {c['code']} | {c['title']} | {c['category']} |\n")
        else:
            out.append("\n**Planilhas do módulo:**\n\n| Planilha | Função | Capacidade |\n|---|---|---:|\n")
            for name in sheets:
                if name not in SCHEETS:
                    desc = CUSTOM_DESC.get(name)
                    if desc:
                        out.append(f"| `{name}` | {md_escape(desc[0])}: {md_escape(desc[1])} | — |\n")
                    continue
                s = SCHEETS[name]
                out.append(f"| `{s['name']}` | {md_escape(s['description'])} | {s['capacity']} |\n")
            for name in custom:
                desc = CUSTOM_DESC.get(name)
                if desc:
                    out.append(f"| `{name}` | {md_escape(desc[0])}: {md_escape(desc[1])} | — |\n")
        out.append("\n")
    out.append("\n## 6. Dashboards, relatórios e BI\n")
    out.append("Os 11 dashboards calculam indicadores ao vivo a partir dos registros. Use os filtros da linha 4: período (datas) e filtros opcionais por empresa, filial, centro de custo, vendedor/responsável, situação, categoria, fornecedor, canal etc., conforme o painel. "
               "Campos em branco significam 'todos'. A série mensal usa o ano do início do período.\n")
    out.append("Os relatórios (`REL_*`) possuem período próprio e rankings (top 10 produtos/serviços, top 15 clientes/estoque) e aging financeiro. "
               "Para exportar qualquer planilha, use a CLI ou copie/cole em outro arquivo; para PDF, exporte via LibreOffice/Excel.\n")
    out.append("\n## 7. Importação, exportação e backup\n")
    out.append("Consulte `IMPORTACAO-E-EXPORTACAO.md` e `BACKUP-E-RESTAURACAO.md`. Resumo: a CLI `intercambio.py` valida CSV UTF-8 antes de gravar, detecta duplicidades e chaves estrangeiras, gera relatório de erros, faz backup automático antes de aplicar e nunca exclui registros existentes. "
               "Backups ZIP contêm o .xlsx e um manifesto com SHA-256; a restauração verifica o hash e a integridade do XLSX.\n")
    out.append("\n## 8. Calculadoras — premissas\n")
    out.append("Cada calculadora traz suas próprias premissas, exemplo e avisos. As fórmulas estão em `FORMULAS-E-CALCULADORAS.md`. "
               "As calculadoras são ferramentas gerenciais de apoio e não substituem avaliação contábil, jurídica ou tributária profissional. "
               "Alíquotas estimadas (CFG_ALIQ_*) e taxas são configuráveis e não constituem alíquota legal universal.\n")
    out.append("\n## 9. Licenciamento\n")
    out.append("O painel `LICENCA` mostra estado, produto, ID, titular, validade, chave, dispositivo e diagnóstico. "
               "A ativação offline usa o UOL Agent (repositório separado): `uol-agent request` gera `.uolreq`; o License Manager emite `.uollic`; `uol-agent activate` ativa; `uol-agent status --format kv` alimenta o adaptador (macro VBA/LibreOffice Basic) que atualiza a planilha. "
               "Sem agente/adaptador (inclusive em aplicativos móveis), o painel é apenas informativo e não há verificação criptográfica. Suspensão/revogação não se propaga automaticamente a clientes offline. "
               "Chave privada nunca é distribuída. Consulte `04_DOCUMENTACAO/licenciamento/` e o README do License Manager.\n")
    out.append("\n## 10. Segurança, privacidade e limitações\n")
    out.append("- Sem telemetria, rastreamento, publicidade, contas em nuvem ou envio automático de dados.\n")
    out.append("- Proteção de planilha não é criptografia; o arquivo não é criptografado por padrão.\n")
    out.append("- Fórmulas foram testadas com recálculo real no LibreOffice Calc 26.2; Excel desktop, OnlyOffice, WPS e apps móveis requerem validação no respectivo ambiente (ver COMPATIBILIDADE.md).\n")
    out.append("- O controle fiscal é gerencial: não emite NF-e/NFS-e/NFC-e, não transmite declarações e não substitui a escrita fiscal. Pessoas não substitui folha oficial. DRE é gerencial e simplificado.\n")
    out.append("\n## 11. Solução de problemas\n")
    out.append("Consulte `SOLUCAO-DE-PROBLEMAS.md`. Erros comuns: ID duplicado (vermelho), campo obrigatório vazio (amarelo), vínculo inexistente (vermelho), status incompatível (ex.: pedido não faturado não gera receita), data de referência desatualizada, uso de vírgula/ponto decimal fora do locale, macros desabilitadas.\n")
    out.append("\n## 12. Suporte e contato\n")
    out.append("Contato oficial: jonathandebritolabs@gmail.com. Ao relatar um problema, informe versão (1.0.0), formato (.xlsx/.ods), aplicativo/versão, passo a passo e mensagem de erro — sem enviar dados sensíveis desnecessários.\n")
    (OUT / "MANUAL-COMPLETO.md").write_text("".join(out), encoding="utf-8")


if __name__ == "__main__":
    gen_dicionario()
    gen_formulas()
    gen_modulos()
    gen_manual()
    print("Documentos gerados em", OUT)
