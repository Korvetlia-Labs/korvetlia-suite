# MANUAL COMPLETO — KORVETLIA SUITE v1.0.0

> **Atualização do fluxo de licenciamento (Dashboard 0.3.0):** a ativação oficial do Korvetlia Suite é feita **exclusivamente no Dashboard**, digitando um **serial textual** recebido do suporte — sem importar `.uolreq`/`.uollic`. A planilha completa ODS/XLSX é incluída gratuitamente na mesma licença, funciona offline e **não exige segunda ativação**. As menções a `uol-agent`/`.uolreq`/`.uollic` nestes guias referem-se ao fluxo histórico/legado de administração; consulte `04_DOCUMENTACAO/licenciamento/ATIVACAO-PASSO-A-PASSO.md` e `docs/desktop-mobile/LICENSING.md`.


## 1. Apresentação
O Korvetlia Suite é um software de gestão empresarial baseado em planilhas eletrônicas, offline e local-first. Reúne CRM, ERP, BI, dashboards, financeiro, comercial, estoque, compras, serviços, produção, marketing, pessoas, documentos, fiscal gerencial e 45 calculadoras em um único arquivo `.xlsx`/`.ods`. Os dados permanecem no arquivo local; não há telemetria, login em nuvem ou envio automático de informações.

## 2. Formatos e requisitos
- Formatos oficiais: Microsoft Excel `.xlsx` e LibreOffice Calc `.ods` (além de CSV UTF-8, PDF e JSON para intercâmbio).
- Requisitos: Excel desktop (preferencial Windows) ou LibreOffice Calc; 4 GB de RAM recomendados; não requer internet.
- Macros são opcionais e usadas apenas para o adaptador de licenciamento UOL; nenhuma operação de gestão depende de macros.

## 3. Primeiros passos
1. Abra o arquivo e leia `00_AJUDA` e `00_INICIO`.
2. Em `00_CONFIG`, ajuste `DATA_REFERENCIA`, juros, multa, comissão, taxas, parâmetros de estoque, alertas e alíquotas estimadas.
3. Cadastre empresas, filiais, centros de custo, categorias, contas e formas de pagamento (`00_*`).
4. Cadastre produtos e serviços.
5. Alimente CRM, vendas, compras, estoque, financeiro, serviços, produção, marketing, pessoas, documentos e fiscal.
6. Consulte dashboards, relatórios e calculadoras.
7. Exporte/importe com `IMP_EXPORT` e a CLI; gere backups em `06_BACKUPS/`.

## 4. Convenções visuais e regras de preenchimento
- Branco = entrada manual; cinza-prata = fórmula automática (protegida); destaque = resultado; cinza claro = configuração; amarelo/vermelho = atenção/erro.
- IDs são únicos e definidos pelo usuário; nunca use o número da linha como identificador.
- Preencha a partir da primeira linha vazia; as tabelas são pré-dimensionadas. Não insira colunas no meio das tabelas.
- Proteção de planilha é contra edição acidental, sem senha; não é criptografia. Guarde backups e controle o acesso ao arquivo.
- O status Faturado/Entregue no pedido reconhece receita, gera recebíveis e baixa estoque; Aprovada/Enviada/Recebida na compra gera contas a pagar; Recebida na compra dá entrada no estoque.

## 5. Módulos — guia detalhado

### Módulo 01 — Central e Dashboard Executivo
**Objetivo:** Oferecer visão executiva e painéis especializados por área, com indicadores calculados em tempo real a partir dos registros internos.

**Onde encontrar:** 00_INICIO (capa e navegação), 00_AJUDA (guia) e abas DASH_* (11 dashboards).

**Como preencher:**
- Alimente primeiro os módulos operacionais (CRM, vendas, compras, estoque e financeiro).
- Em cada dashboard, ajuste os filtros da linha 4 (período e filtros opcionais). Campos em branco = todos.
- Clique nos cartões e gráficos apenas para leitura; eles são calculados.

**Fórmulas utilizadas:** SUMIFS, COUNTIFS, SUMPRODUCT, IFERROR, AVERAGEIFS, EOMONTH, DATE e YEAR; séries mensais em blocos 'BASE DE CÁLCULO'/'EVOLUÇÃO MENSAL'.

**Relacionamentos:** DASH_EXECUTIVO lê VEN_PEDIDOS, VEN_ITENS, FIN_RECEBER/PAGAR, EST_SALDOS, SRV_APONTAMENTOS e REL_VENDAS. Dashboards especializados leem os módulos correspondentes.

**Resultados:** Cartões de KPI, alertas operacionais, gráficos de barras/linhas/pizza e séries mensais.

**Exemplo:** No DASH_EXECUTIVO, ajuste o período para 01/01/2026 a 15/06/2026: são somados apenas pedidos faturados no período; saldo disponível e carteira em aberto permanecem posição atual.

**Limitações:**
- Os filtros opcionais aplicam-se quando o campo existe na tabela de origem; o hint de cada cartão informa a regra.
- A série mensal usa o ano do início do período e não aplica filtros opcionais.
- Produto/serviço mais vendido no Executivo referencia REL_VENDAS (que possui período próprio).

**Cuidados e erros comuns:**
- Mantenha 00_CONFIG!DATA_REFERENCIA atualizada; ela define vencimentos e alertas.
- Não edite as células de fórmula dos dashboards; para mudar o critério, altere os dados de origem.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `DASH_EXECUTIVO` | DASHBOARD EXECUTIVO: Visão consolidada de vendas, resultado, caixa, carteira, estoque e alertas. | — |
| `DASH_FINANCEIRO` | DASHBOARD FINANCEIRO: Caixa, carteira a receber/pagar, inadimplência, despesas e resultado gerencial. | — |
| `DASH_CRM` | DASHBOARD DE CRM: Leads, conversão, pipeline, clientes, atividades e relacionamento. | — |
| `DASH_COMERCIAL` | DASHBOARD COMERCIAL: Orçamentos, propostas, conversão, valor ponderado e metas. | — |
| `DASH_VENDAS` | DASHBOARD DE VENDAS: Pedidos, receita, custos, lucro, margem, comissões e ranking. | — |
| `DASH_COMPRAS` | DASHBOARD DE COMPRAS: Compras, recebimentos, contas a pagar, prazos, atrasos e cotações. | — |
| `DASH_ESTOQUE` | DASHBOARD DE ESTOQUE: Valor imobilizado, itens críticos, reposição, giro, cobertura e ABC. | — |
| `DASH_OPERACOES` | DASHBOARD DE OPERAÇÕES: Ordens de serviço, horas, custos, resultado, projetos e tarefas. | — |
| `DASH_PRODUCAO` | DASHBOARD DE PRODUÇÃO: Ordens de produção, rendimento, custos, perdas e consumo. | — |
| `DASH_MARKETING` | DASHBOARD DE MARKETING: Campanhas, investimento, leads, conversões, CPL, CAC, ROI e ROAS. | — |
| `DASH_ADMINISTRATIVO` | DASHBOARD ADMINISTRATIVO: Documentos, obrigações fiscais, tributos, pessoas, horas e reembolsos. | — |


### Módulo 02 — Configurações Empresariais
**Objetivo:** Centralizar parâmetros, cadastros e listas que alimentam todos os módulos.

**Onde encontrar:** Abas 00_CONFIG, 00_EMPRESAS, 00_FILIAIS, 00_CENTROS_CUSTO, 00_CATEGORIAS, 00_CONTAS, 00_FORMAS_PAGTO e 00_TABELAS.

**Como preencher:**
- Em 00_CONFIG, revise DATA_REFERENCIA (padrão =HOJE()), juros, multa, comissão, taxas, estoque e alíquotas estimadas.
- Cadastre empresas/filiais com ID único; centros de custo, categorias financeiras (com grupo), contas com saldo inicial e formas de pagamento.
- Em 00_TABELAS, edite as listas apenas se necessário; os cabeçalhos não devem ser renomeados.

**Fórmulas utilizadas:** DATA_REFERENCIA (nome definido) = HOJE(); parâmetros CFG_* usados em todo o arquivo; validação de CPF/CNPJ e dígitos.

**Relacionamentos:** IDs de empresa, filial, centro de custo, categoria, conta e forma de pagamento são referenciados nos demais módulos e validados por contagem.

**Resultados:** Parâmetros globais e listas de seleção; cadastros de base.

**Exemplo:** Cadastre CAT-DESP-ADM com grupo Despesa para que os títulos a pagar avulsos dessa categoria sejam somados nas Despesas do DRE e do DASH_EXECUTIVO.

**Limitações:**
- Empresas e filiais não isolam fisicamente os dados: o filtro por ID é feito nos dashboards e relatórios.
- A lista de contas não integra bancos; saldos são calculados a partir dos lançamentos.

**Cuidados e erros comuns:**
- Não reutilize IDs já usados; duplicidades são sinalizadas em vermelho.
- Não renomeie abas nem cabeçalhos: as fórmulas usam referências absolutas.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `00_CONFIG` | Parâmetros globais do Korvetlia Suite. Centralize aqui os percentuais e limites usados nos cálculos gerenciais. | 32 |
| `00_EMPRESAS` | Cadastro das empresas do grupo. Cada registro recebe um ID único e separa os lançamentos por empresa. | 50 |
| `00_FILIAIS` | Filiais, unidades e pontos de operação vinculados às empresas. | 50 |
| `00_CENTROS_CUSTO` | Centros de custo para rateio gerencial de despesas, compras, pedidos e serviços. | 100 |
| `00_CATEGORIAS` | Plano de categorias financeiras. O grupo define como o lançamento entra no DRE gerencial e no orçamento. | 100 |
| `00_CONTAS` | Contas financeiras usadas em recebimentos, pagamentos, movimentos de caixa e transferências. O saldo calculado fica em FIN_SALDOS_CONTAS. | 50 |
| `00_FORMAS_PAGTO` | Formas de pagamento brasileiras (Pix, boleto, cartão, transferência, dinheiro etc.) com taxas e prazos configuráveis. | 30 |
| `00_TABELAS` | Listas de opções usadas nas validações. Edite com moderação: os nomes alimentam os menus suspensos e indicadores. | 27 |


### Módulo 03 — CRM
**Objetivo:** Gerenciar leads, clientes, pipeline comercial e atividades/follow-ups com visão analítica.

**Onde encontrar:** Abas CRM_PIPELINE, CRM_LEADS, CRM_CLIENTES, CRM_ATIVIDADES e DASH_CRM.

**Como preencher:**
- Cadastre os estágios e probabilidades em CRM_PIPELINE (já vêm com 8 estágios padrão; é possível acrescentar até 12).
- Registre leads em CRM_LEADS com ID, data, origem, valor potencial, estágio e situação.
- Ao converter, preencha ID_CLIENTE e DATA_CONVERSAO; cadastre o cliente em CRM_CLIENTES.
- Registre tarefas, ligações, reuniões e follow-ups em CRM_ATIVIDADES com prazo e responsável.

**Fórmulas utilizadas:** PROBABILIDADE = INDEX/MATCH em CRM_PIPELINE; VALOR_PONDERADO = valor potencial × probabilidade; DIAS_EM_ABERTO; QTD_COMPRAS/TOTAL_COMPRADO/TICKET_MEDIO/ULTIMA_COMPRA (SUMPRODUCT/MAX) em clientes; ATRASADA em atividades.

**Relacionamentos:** CRM_LEADS.CAMPANHA → MKT_CAMPANHAS; CRM_LEADS.ID_CLIENTE → CRM_CLIENTES; CRM_ATIVIDADES.ID_LEAD/ID_CLIENTE; CRM_CLIENTES é referenciado por pedidos, orçamentos, OS, projetos e títulos.

**Resultados:** Funil por estágio, valor potencial e ponderado, conversão de leads, clientes ativos/inativos, ticket médio, última compra e alertas de atividades atrasadas.

**Exemplo:** Lead LD-0001 com valor potencial R$ 10.000 no estágio Ganho (100%) tem valor ponderado R$ 10.000; no estágio Qualificação (15%) teria R$ 1.500.

**Limitações:**
- O funil usa uma linha por lead e um estágio por vez (sem histórico de mudanças de estágio).
- A classificação de inatividade usa 180 dias fixos e a DATA_REFERENCIA.

**Cuidados e erros comuns:**
- Use IDs únicos e nunca o número da linha; ao ordenar/filtrar, os IDs permanecem.
- Datas de conversão alimentam o tempo em aberto; mantenha o estágio coerente com a situação.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `CRM_PIPELINE` | Estágios do pipeline (personalizáveis nas linhas em branco), probabilidades e totais do funil por estágio. As probabilidades alimentam o valor ponderado dos leads. | 12 |
| `CRM_LEADS` | Cadastro de leads e oportunidades. Cada linha é um lead; estágio alimenta o pipeline e as probabilidades ponderam o valor potencial. | 1000 |
| `CRM_CLIENTES` | Cadastro único de clientes (pessoas físicas e jurídicas). Histórico de compras, ticket médio, última compra e relacionamento são calculados a partir dos pedidos. | 1000 |
| `CRM_ATIVIDADES` | Tarefas, reuniões, retornos, ligações e e-mails. Atividades com prazo vencido e não concluídas são sinalizadas como atrasadas. | 1200 |


### Módulo 04 — Vendas e Comercial
**Objetivo:** Controlar catálogo de produtos/serviços, orçamentos, pedidos, itens, comissões e metas, integrando estoque e financeiro.

**Onde encontrar:** VEN_PRODUTOS, VEN_SERVICOS, VEN_ORCAMENTOS, VEN_PEDIDOS, VEN_ITENS, VEN_METAS, REL_VENDAS, REL_CLIENTES e DASH_COMERCIAL/DASH_VENDAS.

**Como preencher:**
- Cadastre produtos (código, custo, preço, estoque mínimo/segurança) e serviços (preço, custo base, duração).
- Registre orçamentos com validade, valor proposto, custo estimado e situação.
- Para cada pedido, crie o cabeçalho em VEN_PEDIDOS (ID, data, cliente, parcelas, 1º vencimento, status) e depois uma ou mais linhas em VEN_ITENS com o mesmo ID_PEDIDO.
- Baixe recebíveis em FIN_RECEBIMENTOS usando o ID_TITULO gerado (ex.: PED-0001-01).

**Fórmulas utilizadas:** Itens: DESCRICAO/CUSTO_UNITARIO/CATEGORIA_ITEM por INDEX/MATCH; BRUTO=QTD×PREÇO; SUBTOTAL=BRUTO−DESCONTO; CUSTO_TOTAL=QTD×CUSTO; LUCRO/MARGEM. Pedidos: VALOR_BRUTO, DESCONTOS_ITENS, RECEITA_LIQUIDA, CUSTO_TOTAL, LUCRO_BRUTO, MARGEM_BRUTA, COMISSAO_VALOR, FATURADO.

**Relacionamentos:** VEN_ITENS.ID_PEDIDO → VEN_PEDIDOS; VEN_PEDIDOS.ID_CLIENTE → CRM_CLIENTES; itens faturados geram SAÍDAS em EST_SALDOS; pedidos faturados/entregues geram parcelas em FIN_RECEBER e receita no DRE/dashboards.

**Resultados:** Faturamento bruto, receita líquida, lucro/margem por item e pedido, comissão, ticket médio, ranking de produtos/serviços, metas e conversão de orçamentos.

**Exemplo:** PED-001 com itens de R$ 360,00, desconto extra de R$ 100,00, custo de R$ 180,00: receita líquida R$ 260,00, lucro R$ 80,00, margem 30,77% e comissão de 5% = R$ 13,00.

**Limitações:**
- Cada pedido gera até 12 parcelas mensais a partir do 1º vencimento (não há parcelas irregulares).
- A receita é reconhecida integralmente quando o status é Faturado ou Entregue (não há competência por entrega parcial).
- Metas são mensais por vendedor; não há cálculo de meta por produto.

**Cuidados e erros comuns:**
- Não digite em FIN_RECEBER: as parcelas são geradas automaticamente.
- Descontos por item e desconto extra são tratados separadamente; a receita líquida nunca fica negativa.
- Um pedido cancelado/devolvido não gera receita nem baixa estoque; os títulos automáticos deixam de existir.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `VEN_PRODUTOS` | Catálogo de produtos. Preço, custo, margem, markup e custo médio alimentam vendas, estoque, compras e calculadoras. O saldo físico consolidado fica em EST_SALDOS. | 600 |
| `VEN_SERVICOS` | Catálogo de serviços com preço base, custo, margem, markup e duração estimada. Usado em pedidos, ordens de serviço e calculadoras. | 300 |
| `VEN_ORCAMENTOS` | Orçamentos e propostas comerciais. A conversão em pedido é registrada em ID_PEDIDO_GERADO; os dashboards calculam taxa de conversão e valor ponderado. | 600 |
| `VEN_PEDIDOS` | Cabeçalho dos pedidos. Os valores são calculados a partir de VEN_ITENS. Pedidos faturados/entregues geram parcelas em FIN_RECEBER e saída de estoque; itens de serviço não movimentam estoque. | 500 |
| `VEN_ITENS` | Itens dos pedidos. Produtos baixam estoque (quando o pedido está faturado/entregue); serviços não movimentam estoque. Custo, lucro e margem são calculados por item. | 1500 |
| `VEN_METAS` | Metas mensais por vendedor. O realizado é calculado automaticamente a partir dos pedidos faturados/entregues. | 120 |
| `REL_VENDAS` | Relatório de vendas: Top 10 produtos e serviços por receita de itens no período; evolução mensal de vendas faturadas. | — |
| `REL_CLIENTES` | Relatório de clientes: Top 15 clientes por receita líquida no período e base por cliente. | — |


### Módulo 05 — Compras e Fornecedores
**Objetivo:** Controlar fornecedores, cotações e compras, integrando estoque, custo médio e contas a pagar.

**Onde encontrar:** COM_FORNECEDORES, COM_COTACOES, COM_COMPRAS, DASH_COMPRAS.

**Como preencher:**
- Cadastre fornecedores com ID único, documento, prazo e condição padrão.
- Registre cotações por produto/fornecedor para comparação de preço, prazo e condição.
- Registre cada compra em COM_COMPRAS (uma linha por produto comprado), com frete, outras despesas, parcelas, 1º vencimento, previsão e data de recebimento; mude o status para Recebida quando o material chegar.

**Fórmulas utilizadas:** TOTAL=QTD×PREÇO; CUSTO_TOTAL=TOTAL+FRETE+OUTRAS; DIAS_ENTREGA=DATA_RECEBIMENTO−DATA_PEDIDO; ENTREGA_ATRASADA; DESCRICAO por lookup; em fornecedores, QTD_COMPRAS, TOTAL_COMPRADO, ULTIMA_COMPRA e PRAZO_MEDIO_ENTREGA.

**Relacionamentos:** COM_COMPRAS.ID_FORNECEDOR → COM_FORNECEDORES; CODIGO_PRODUTO → VEN_PRODUTOS; compras Recebidas entram em EST_SALDOS e no custo médio; Aprovada/Enviada/Recebida geram parcelas em FIN_PAGAR.

**Resultados:** Total de compras, valor recebido, contas a pagar, prazo médio de entrega, atrasos, cotações em análise e custo médio dos produtos.

**Exemplo:** CMP-001: 100 unidades × R$ 50,00 = R$ 5.000,00 recebidas em 5 dias; gera 2 parcelas de R$ 2.500,00 e custo médio de R$ 50,00 para o produto.

**Limitações:**
- Cada linha de COM_COMPRAS é uma compra de um único produto; compras com vários produtos usam linhas/IDs distintos.
- A baixa de estoque ocorre na data de recebimento informada, não por lote/validade.

**Cuidados e erros comuns:**
- Só marque como Recebida após a conferência física; isso afeta estoque, custo médio e contas a pagar.
- Frete e outras despesas compõem o custo total rateado por unidade na valoração do estoque.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `COM_FORNECEDORES` | Cadastro de fornecedores com histórico de compras, última compra e prazo médio de entrega calculados a partir de COM_COMPRAS. | 300 |
| `COM_COTACOES` | Cotações de fornecedores para comparação de preços, prazos e condições por produto. A aprovação pode originar uma compra em COM_COMPRAS. | 1000 |
| `COM_COMPRAS` | Compras e ordens de compra (uma linha por compra de produto). Compras recebidas alimentam estoque e custo médio; compras aprovadas/enviadas/recebidas geram parcelas automáticas em FIN_PAGAR. | 500 |


### Módulo 06 — Estoque e Logística
**Objetivo:** Apurar saldo, valor imobilizado, giro, cobertura, ponto de reposição e classificação ABC, com movimentos manuais, inventário e depósitos.

**Onde encontrar:** EST_DEPOSITOS, EST_MOVIMENTOS, EST_INVENTARIO, EST_SALDOS, REL_ESTOQUE, DASH_ESTOQUE.

**Como preencher:**
- Cadastre depósitos em EST_DEPOSITOS.
- Lance saldos iniciais e ajustes/transferências/perdas em EST_MOVIMENTOS.
- Conte fisicamente em EST_INVENTARIO; se houver diferença, registre um movimento de Ajuste positivo/negativo correspondente.
- Mantenha mínimo, máximo e segurança nos produtos; o saldo é calculado em EST_SALDOS (não digite nele).

**Fórmulas utilizadas:** SALDO_ATUAL = compras recebidas + movimentos manuais + produção concluída − vendas faturadas de produtos − consumo em produção; CUSTO_MEDIO_COMPRAS = compras recebidas R$ ÷ qtd; CUSTO_MEDIO_EFETIVO; VALOR_ESTOQUE; STATUS_ESTOQUE; VENDAS_90D; MÉDIA/DIA; PONTO_REPOSICAO; DIAS_COBERTURA; GIRO_90D; ranking e CLASSE_ABC por valor acumulado.

**Relacionamentos:** Lê VEN_PRODUTOS (espelho na mesma linha), COM_COMPRAS, VEN_ITENS, EST_MOVIMENTOS, PRO_ORDENS, PRO_CONSUMOS. O estoque alimenta dashboards, relatórios e custo dos itens vendidos.

**Resultados:** Saldo por produto, valor imobilizado, itens em ruptura/crítico/atenção, alerta de reposição, ABC, giro e cobertura.

**Exemplo:** Produto com saldo inicial 10, compras recebidas 100, vendas faturadas 6 e ajuste negativo 4 tem saldo 100. A classificação ABC considera A enquanto o acumulado anterior é < 80% (CFG_ABC_A).

**Limitações:**
- O saldo é consolidado por produto, não segregado por depósito nesta versão; depósitos são registrados nos movimentos.
- Transferências não alteram o saldo consolidado.
- O inventário não altera o saldo automaticamente: o ajuste deve ser lançado em EST_MOVIMENTOS.

**Cuidados e erros comuns:**
- Não use saldo negativo como estoque real: investigue vendas sem entrada ou erros de digitação.
- Produtos sem movimentação nos últimos 90 dias têm cobertura em branco; verifique itens parados pelo valor imobilizado.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `EST_DEPOSITOS` | Cadastro de depósitos, lojas, armazéns e locais de estocagem. O saldo consolidado por produto fica em EST_SALDOS; os movimentos registram o depósito de origem/destino. | 50 |
| `EST_MOVIMENTOS` | Movimentos manuais: saldo inicial, entradas avulsas, saídas, ajustes, devoluções, perdas e transferências. Compras recebidas e vendas faturadas entram automaticamente em EST_SALDOS, sem precisar de lançamento manual. | 1000 |
| `EST_INVENTARIO` | Contagem física e apuração de diferenças. Após contar, registre o ajuste em EST_MOVIMENTOS (Ajuste positivo ou Ajuste negativo) com a diferença apurada e marque o inventário como 'Ajustado'. | 500 |
| `EST_SALDOS` | Visão calculada do estoque por produto (espelha VEN_PRODUTOS na mesma linha). Combina compras recebidas, vendas faturadas, produção, consumo, movimentos manuais, custo médio, ponto de reposição, cobertura, giro e classificação ABC. | 600 |


### Módulo 07 — Financeiro
**Objetivo:** Controlar contas a receber e a pagar, recebimentos, pagamentos, caixa/bancos, transferências, fluxo de caixa, DRE gerencial e orçamento.

**Onde encontrar:** FIN_RECEBER, FIN_RECEBER_AVULSO, FIN_RECEBIMENTOS, FIN_PAGAR, FIN_PAGAR_AVULSO, FIN_PAGAMENTOS, FIN_MOV_CAIXA, FIN_TRANSFERENCIAS, FIN_SALDOS_CONTAS, FIN_FLUXO, FIN_FLUXO_DIARIO, FIN_DRE, FIN_ORCAMENTO, REL_FINANCEIRO, DASH_FINANCEIRO.

**Como preencher:**
- Cadastre contas em 00_CONTAS com saldo inicial e categorias em 00_CATEGORIAS com grupo financeiro.
- Títulos de venda e compra são automáticos (FIN_RECEBER/FIN_PAGAR). Outras receitas/despesas entram em FIN_RECEBER_AVULSO/FIN_PAGAR_AVULSO.
- Registre baixas (totais ou parciais) em FIN_RECEBIMENTOS/FIN_PAGAMENTOS usando o ID_TITULO e a conta.
- Registre aportes, retiradas e tarifas em FIN_MOV_CAIXA e transferências em FIN_TRANSFERENCIAS.
- Defina o ano em FIN_FLUXO e FIN_DRE (célula B4) e o mês/ano em FIN_FLUXO_DIARIO (B4/D4).

**Fórmulas utilizadas:** Parcelas automáticas: EDATE(1º vencimento, parcela−1), valor = ROUND(total/parcelas,2) com ajuste na última; SALDO=MAX(0,VALOR−recebido); SITUACAO (Recebido/Parcial/Vencido/Em aberto); juros/multa estimados por CFG_JUROS_MORA/CFG_MULTA; saldos por conta; DRE por competência; fluxo por caixa.

**Relacionamentos:** VEN_PEDIDOS → FIN_RECEBER → FIN_RECEBIMENTOS; COM_COMPRAS → FIN_PAGAR → FIN_PAGAMENTOS; 00_CONTAS → FIN_SALDOS_CONTAS; FIN_PAGAR_AVULSO (Despesa) e VEN_PEDIDOS (Faturado) → FIN_DRE/FIN_ORCAMENTO; tudo alimenta FIN_FLUXO e dashboards.

**Resultados:** Carteira em aberto, inadimplência, aging, saldo por conta, fluxo realizado/projetado, DRE gerencial, orçamento previsto x realizado.

**Exemplo:** Pedido de R$ 260,00 em 3 parcelas com 1º vencimento em 10/03/2026 gera 10/03 (R$ 86,67), 10/04 (R$ 86,67) e 10/05 (R$ 86,66). Um recebimento de R$ 86,67 em 15/03 quita a primeira parcela.

**Limitações:**
- Não há conciliação bancária automática nem importação de extrato OFX; use CSV de movimentos/recebimentos/pagamentos.
- Juros/multa são estimativas configuráveis, não cálculo contratual nem contábil.
- Provisões e recorrências são sinalizadas por colunas (RECORRENTE, PERIODICIDADE, PROVISAO), sem geração automática de lançamentos futuros.
- DRE é gerencial e simplificado; não substitui contabilidade oficial.

**Cuidados e erros comuns:**
- Não digite em FIN_RECEBER/FIN_PAGAR nem em FIN_SALDOS_CONTAS: são calculados.
- Use IDs de título exatos (ex.: PED-0001-01, CMP-0001-01, REC-0001, PAG-0001); o TITULO_VALIDO confere.
- Despesas recorrentes devem ser lançadas mês a mês (cópia/importação CSV).


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `FIN_RECEBER` | Parcelas a receber geradas automaticamente pelos pedidos com situação Faturado ou Entregue. Cada pedido gera até 12 parcelas (conforme o campo PARCELAS) com vencimentos mensais a partir do 1º vencimento. Os recebimentos são registrados em FIN_RECEBIMENTOS. | 6000 |
| `FIN_RECEBER_AVULSO` | Receitas não originadas de pedidos de venda (aluguéis, juros, reembolsos, outras receitas). Títulos de venda são gerados automaticamente em FIN_RECEBER. | 500 |
| `FIN_RECEBIMENTOS` | Baixas de títulos a receber. Cada linha representa um recebimento (total ou parcial) vinculado a um ID_TITULO. Alimenta o fluxo de caixa, a conciliação e o DRE pelo regime de caixa. | 1500 |
| `FIN_PAGAR` | Parcelas a pagar geradas automaticamente pelas compras com situação Aprovada, Enviada ou Recebida. Cada compra gera até 12 parcelas mensais a partir do 1º vencimento. Os pagamentos são registrados em FIN_PAGAMENTOS. | 6000 |
| `FIN_PAGAR_AVULSO` | Despesas, custos e investimentos não originados de compras de produtos (aluguel, energia, serviços, impostos, recorrências, provisões). Compras geram parcelas automáticas em FIN_PAGAR. | 1000 |
| `FIN_PAGAMENTOS` | Baixas de títulos a pagar. Cada linha representa um pagamento (total ou parcial) vinculado a um ID_TITULO. Alimenta fluxo de caixa, conciliação e DRE de caixa. | 1500 |
| `FIN_MOV_CAIXA` | Entradas e saídas de caixa não vinculadas a títulos (aportes, retiradas, tarifas, rendimentos, ajustes de caixa). Alimentam o saldo das contas e o fluxo de caixa; não entram no DRE de competência. | 1000 |
| `FIN_TRANSFERENCIAS` | Transferências internas entre contas. Saem da conta de origem e entram na conta de destino, sem alterar o saldo total consolidado. | 300 |
| `FIN_SALDOS_CONTAS` | Saldo calculado de cada conta (espelha 00_CONTAS na mesma linha): saldo inicial + recebimentos + movimentos de caixa + transferências − pagamentos. O saldo disponível do dashboard é a soma desta coluna. | 50 |
| `FIN_ORCAMENTO` | Orçamento mensal por tipo (Receita/Despesa) e categoria. O realizado é calculado a partir dos pedidos faturados, receitas avulsas e despesas avulsas do grupo Despesa. | 300 |
| `FIN_FLUXO` | Fluxo de caixa mensal: Entradas/saídas realizadas e valores em aberto por vencimento; saldos acumulados realizado e projetado; gráficos. | — |
| `FIN_FLUXO_DIARIO` | Fluxo de caixa diário e semanal: Detalhamento diário do mês selecionado e resumo semanal. | — |
| `FIN_DRE` | DRE gerencial: Receita bruta, deduções, custos, despesas, tributos estimados, resultado e margens por mês. | — |
| `REL_FINANCEIRO` | Relatório financeiro: Resumo de caixa do período, aging de recebíveis/pagáveis e evolução mensal. | — |


### Módulo 08 — Serviços e Operações
**Objetivo:** Controlar ordens de serviço, apontamentos de horas/materiais, projetos, tarefas, prazos e rentabilidade.

**Onde encontrar:** SRV_ORDENS, SRV_APONTAMENTOS, PRJ_PROJETOS, PRJ_TAREFAS, DASH_OPERACOES.

**Como preencher:**
- Abra a OS em SRV_ORDENS com cliente, serviço, responsável, prioridade, prazo e valor cobrado.
- Aponte horas, materiais e deslocamentos em SRV_APONTAMENTOS usando o ID_OS.
- Cadastre projetos em PRJ_PROJETOS e tarefas em PRJ_TAREFAS (responsável = nome do colaborador para produtividade).

**Fórmulas utilizadas:** OS: HORAS_APONTADAS/ CUSTO_TOTAL por SUMIFS; RESULTADO=valor−custo; MARGEM; DIAS_EXECUCAO; SITUACAO_PRAZO. Projetos: HORAS/CUSTO das tarefas, PERCENTUAL_CONCLUIDO (média), RESULTADO_ESTIMADO, TAREFAS_ATRASADAS.

**Relacionamentos:** SRV_APONTAMENTOS.ID_OS → SRV_ORDENS; PRJ_TAREFAS.ID_PROJETO → PRJ_PROJETOS; responsáveis alimentam a produtividade em PES_COLABORADORES; horas e OS entram nos dashboards.

**Resultados:** Custo, receita, resultado, margem e prazo das OS; progresso, atrasos e resultado estimado dos projetos; horas apontadas.

**Exemplo:** OS com 3 horas a R$ 60,00 + material de R$ 50,00 = custo R$ 230,00; valor cobrado R$ 500,00 → resultado R$ 270,00 e margem 54%.

**Limitações:**
- As horas não são cronometradas automaticamente; dependem de apontamento.
- Os indicadores da OS são gerenciais e não substituem apuração contábil de serviços.

**Cuidados e erros comuns:**
- Informe custo unitário real das horas/materiais; sem isso o resultado fica superestimado.
- Use os status Concluída/Cancelada corretamente para prazos e dashboards.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `SRV_ORDENS` | Ordens de serviço e atendimentos: abertura, responsável, prazo, aprovação, horas e materiais apontados, receita, custo, resultado e margem. | 500 |
| `SRV_APONTAMENTOS` | Horas trabalhadas, materiais utilizados e outros custos por ordem de serviço. | 1500 |
| `PRJ_PROJETOS` | Projetos com orçamento, prazos, responsável e indicadores consolidados das tarefas (horas, custo, conclusão, atrasos e resultado estimado). | 200 |
| `PRJ_TAREFAS` | Tarefas dos projetos e também base de produtividade por responsável (PES_COLABORADORES). O responsável deve usar o mesmo nome do colaborador. | 600 |


### Módulo 09 — Produção
**Objetivo:** Estruturar fichas técnicas, ordens de produção, consumo de materiais, custos, rendimento e variações.

**Onde encontrar:** PRO_FICHAS, PRO_ORDENS, PRO_CONSUMOS, DASH_PRODUCAO.

**Como preencher:**
- Cadastre a ficha técnica em PRO_FICHAS: produto acabado, componente, quantidade por unidade e perda.
- Abra a OP em PRO_ORDENS com quantidade planejada, mão de obra e outros custos.
- Registre os consumos reais em PRO_CONSUMOS; ao concluir, informe quantidade produzida, perdas, data de conclusão e status Concluída.

**Fórmulas utilizadas:** Ficha: CUSTO_UNITARIO (custo médio do componente), CUSTO_COMPONENTE=qtd×(1+perda)×custo. OP: custo material planejado = qtd planejada × soma ficha; custo real = SUMIFS consumos; custo total = real + mão de obra + outros; custo/unidade; rendimento; variação de material.

**Relacionamentos:** PRO_FICHAS liga VEN_PRODUTOS (acabado e componentes); PRO_CONSUMOS baixa componentes em EST_SALDOS; OP Concluída dá entrada do produto acabado; custos aparecem no DASH_PRODUCAO.

**Resultados:** Custo planejado x real, custo por unidade, rendimento, perdas e variação de material; estoque de acabados e consumo de insumos.

**Exemplo:** Ficha: 2 unidades de componente a R$ 5,00 = R$ 10,00 por acabado. OP de 10 unidades consome 20 componentes (R$ 100,00), mão de obra R$ 100,00 e outros R$ 20,00: custo total R$ 220,00 (R$ 22,00/un.).

**Limitações:**
- Sem controle de ordens de produção por estágio/centro de trabalho ou apontamento de horas de máquina.
- Não há baixa automática de componentes pela ficha técnica: o consumo real deve ser informado em PRO_CONSUMOS.

**Cuidados e erros comuns:**
- Se o consumo não for lançado, o custo real fica menor e o estoque de componentes não é baixado.
- Ordens canceladas não geram entrada de acabados nem custo no dashboard.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `PRO_FICHAS` | Estrutura de materiais (ficha técnica) por produto acabado: componentes, quantidades, perdas e custo. Alimenta o custo planejado das ordens de produção. | 1000 |
| `PRO_ORDENS` | Ordens de produção com custo planejado pela ficha técnica, consumo real, mão de obra, outros custos, rendimento e variação. Ordens concluídas dão entrada do produto acabado em EST_SALDOS. | 300 |
| `PRO_CONSUMOS` | Materiais efetivamente consumidos por ordem de produção. Reduzem o saldo dos componentes em EST_SALDOS e compõem o custo real da OP. | 1500 |


### Módulo 10 — Marketing
**Objetivo:** Avaliar campanhas, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS sem integrações online.

**Onde encontrar:** MKT_CAMPANHAS, DASH_MARKETING.

**Como preencher:**
- Cadastre a campanha com ID, canal, datas, investimento, orçamento e situação.
- Informe o ID da campanha em CRM_LEADS.CAMPANHA e em VEN_PEDIDOS.CAMPANHA para atribuição.
- Atualize investimento realizado; o restante é calculado.

**Fórmulas utilizadas:** LEADS_GERADOS = COUNTIFS em CRM_LEADS; CONVERSOES = leads convertidos; TAXA_CONVERSAO; RECEITA_ATRIBUIDA = SUMIFS em pedidos faturados; CUSTO_POR_LEAD; CAC; ROI=(receita−investimento)/investimento; ROAS=receita/investimento; STATUS_ORCAMENTO.

**Relacionamentos:** CRM_LEADS.CAMPANHA e VEN_PEDIDOS.CAMPANHA → MKT_CAMPANHAS.ID_CAMPANHA.

**Resultados:** Custo por lead, CAC, ROI, ROAS, conversão e receita atribuída por campanha e por canal no dashboard.

**Exemplo:** Campanha com investimento R$ 500,00, 2 leads, 1 conversão e receita atribuída de R$ 570,00: CPL R$ 250,00, CAC R$ 500,00, ROI 14% e ROAS 1,14.

**Limitações:**
- Atribuição é manual (ID_CAMPANHA nos leads/pedidos); não há rastreamento de cliques ou pixels.
- O ROI usa receita líquida antes de custos dos produtos; para lucro real, considere o CMV.

**Cuidados e erros comuns:**
- Sem campanha preenchida nos leads/pedidos, não há atribuição.
- Mantenha o investimento atualizado para CPL/CAC/ROI confiáveis.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `MKT_CAMPANHAS` | Campanhas, canais, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS. Tudo calculado a partir do CRM e dos pedidos, sem integração online. | 100 |


### Módulo 11 — Pessoas e Equipe
**Objetivo:** Controle gerencial de colaboradores/prestadores, horas, ausências, reembolsos, tarefas e custo de pessoal.

**Onde encontrar:** PES_COLABORADORES, PES_HORAS, PES_AUSENCIAS, PES_REEMBOLSOS, DASH_ADMINISTRATIVO.

**Como preencher:**
- Cadastre pessoas em PES_COLABORADORES com custo mensal e status.
- Registre horas em PES_HORAS (com projeto/OS opcional), ausências em PES_AUSENCIAS e reembolsos/adiantamentos em PES_REEMBOLSOS.
- Use o mesmo nome do colaborador em PRJ_TAREFAS.RESPONSAVEL para produtividade.

**Fórmulas utilizadas:** CUSTO_HORA = custo mensal ÷ (CFG_DIAS_UTEIS×8); CUSTO_TOTAL = horas×custo hora; em colaboradores: horas, custo das horas, tarefas abertas/concluídas, taxa de conclusão, dias de ausência, reembolsos pendentes; DIAS de ausência = fim−início+1.

**Relacionamentos:** PES_HORAS → PES_COLABORADORES; PES_HORAS.ID_PROJETO/ID_OS opcionais; PRJ_TAREFAS.RESPONSAVEL por nome; reembolsos não geram automaticamente contas a pagar.

**Resultados:** Custo de horas, produtividade em tarefas, ausências e reembolsos pendentes.

**Exemplo:** Custo mensal R$ 4.400,00 ÷ (22×8) = R$ 25,00/hora; 4 horas registradas = R$ 100,00 de custo.

**Limitações:**
- NÃO substitui folha de pagamento oficial, eSocial ou controle trabalhista legal.
- Custo mensal é gerencial; encargos e benefícios devem ser informados manualmente no custo.

**Cuidados e erros comuns:**
- O custo/hora é uma estimativa gerencial e pode variar com dias úteis e faltas.
- Reembolsos pagos não baixam automaticamente o caixa; registre o pagamento no financeiro.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `PES_COLABORADORES` | Controle gerencial de colaboradores, prestadores, departamentos, funções, custo mensal, horas, produtividade em tarefas, ausências e reembolsos. NÃO substitui folha de pagamento oficial nem sistema trabalhista legal. | 200 |
| `PES_HORAS` | Horas trabalhadas por colaborador/prestador, com projeto/OS opcional e custo estimado pela taxa horária derivada do custo mensal. | 1500 |
| `PES_AUSENCIAS` | Registro gerencial de férias, faltas, atestados, licenças e folgas. Não substitui controles legais/trabalhistas oficiais. | 500 |
| `PES_REEMBOLSOS` | Controle gerencial de reembolsos, adiantamentos e ajudas de custo, com situação e data de pagamento. | 500 |


### Módulo 12 — Documentos e Controle Administrativo
**Objetivo:** Registrar contratos, certidões, propostas e comprovantes com validade, alertas e link local para o arquivo.

**Onde encontrar:** DOC_DOCUMENTOS e DASH_ADMINISTRATIVO.

**Como preencher:**
- Cadastre o documento com categoria, título, número, emissão, validade e caminho local do arquivo.
- Marque ARQUIVADO = Sim quando não precisar mais de alerta.
- Use a coluna LINK ou o caminho local para abrir o arquivo.

**Fórmulas utilizadas:** DIAS_PARA_VENCER = validade − DATA_REFERENCIA; SITUACAO_DOC (Vigente, A vencer se ≤ CFG_ALERTA_DOC dias, Vencido, Sem validade, Arquivado); LINK via HYPERLINK local.

**Relacionamentos:** ID_CLIENTE/ID_FORNECEDOR opcionais para relacionamento; dashboard administrativo conta vencidos e a vencer.

**Resultados:** Painel de documentos vencidos/a vencer; histórico documental.

**Exemplo:** Documento com validade 30/06/2026 e DATA_REFERENCIA 15/06/2026 (alerta de 30 dias) aparece como 'A vencer'.

**Limitações:**
- Os arquivos não são armazenados dentro da planilha; apenas o caminho local é registrado.
- Links locais podem quebrar se o arquivo for movido ou o caminho mudar de computador.

**Cuidados e erros comuns:**
- Não use caminhos de rede/URLs externas se precisar de funcionamento 100% offline.
- Proteja os arquivos referenciados com backup próprio.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `DOC_DOCUMENTOS` | Registro de contratos, propostas, comprovantes, certidões e documentos de clientes/fornecedores, com vencimentos, alertas e link local para o arquivo. Nenhum arquivo é enviado para a nuvem. | 600 |


### Módulo 13 — Controle Fiscal Gerencial
**Objetivo:** Registrar referências de documentos fiscais, tributos destacados, obrigações, vencimentos e pagamentos para controle gerencial.

**Onde encontrar:** FIS_DOCUMENTOS, FIS_OBRIGACOES, DASH_ADMINISTRATIVO.

**Como preencher:**
- Registre NF-e/NFS-e/NFC-e/CT-e recebidos ou emitidos com valores e tributos destacados.
- Cadastre obrigações com competência, vencimento, valor estimado, pagamento e caminho da guia.
- Ajuste as alíquotas estimadas em 00_CONFIG.

**Fórmulas utilizadas:** TOTAL_TRIBUTOS = soma dos tributos destacados; ALIQUOTA_EFETIVA = total tributos ÷ valor total; em obrigações: DIAS_PARA_VENCER, SITUACAO (Paga, Atrasada, A vencer, Pendente) e LINK da guia.

**Relacionamentos:** ID_FORNECEDOR/ID_CLIENTE/ID_COMPRA opcionais; obrigações e documentos alimentam DASH_ADMINISTRATIVO e alertas.

**Resultados:** Carga tributária destacada, obrigações a vencer/atrasadas/pagas e histórico.

**Exemplo:** NF-e de R$ 5.000,00 com ICMS R$ 600,00, PIS R$ 100,00 e COFINS R$ 200,00: total R$ 900,00 (alíquota efetiva 18%).

**Limitações:**
- NÃO emite documentos fiscais, NÃO transmite declarações e NÃO calcula tributos oficiais.
- Alíquotas são estimativas configuráveis sujeitas à validação de profissional habilitado.

**Cuidados e erros comuns:**
- Não use este módulo como escrituração fiscal oficial.
- Mantenha guias e comprovantes em caminhos locais seguros.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `FIS_DOCUMENTOS` | Registro gerencial de NF-e, NFS-e, NFC-e, CT-e e outros documentos recebidos/emitidos, com tributos destacados e alíquota efetiva. O Korvetlia Suite NÃO emite documentos fiscais, NÃO transmite declarações e NÃO substitui a escrita fiscal oficial. | 600 |
| `FIS_OBRIGACOES` | Controle gerencial de obrigações tributárias, vencimentos, estimativas, pagamentos e guias locais. Não gera guias oficiais nem transmite declarações; valores e parâmetros devem ser validados por profissional contábil. | 300 |


### Módulo 14 — Relatórios
**Objetivo:** Oferecer relatórios prontos com rankings, séries mensais e posição financeira/estoque.

**Onde encontrar:** REL_VENDAS, REL_CLIENTES, REL_ESTOQUE, REL_FINANCEIRO.

**Como preencher:**
- Ajuste o período em B4/D4 (REL_VENDAS, REL_CLIENTES, REL_FINANCEIRO); REL_ESTOQUE é posição atual.
- Os blocos 'BASE DE CÁLCULO' são calculados; não digite neles.

**Fórmulas utilizadas:** Rankings por SMALL + MATCH em colunas de rank calculadas; SUMIFS/COUNTIFS para séries; aging com SUMIFS por faixa de vencimento.

**Relacionamentos:** Leem VEN_PEDIDOS, VEN_ITENS, CRM_CLIENTES, EST_SALDOS, FIN_RECEBER/PAGAR, FIN_RECEBIMENTOS/PAGAMENTOS.

**Resultados:** Top 10 produtos/serviços, evolução mensal de vendas, top 15 clientes, top 15 estoque, aging e resumo de caixa.

**Exemplo:** No REL_VENDAS com período 01/01/2026–15/06/2026, o top produto é definido pela receita de itens faturados no período; produtos sem venda não aparecem.

**Limitações:**
- Os rankings usam o período próprio de cada relatório; não herdam filtros dos dashboards.
- A receita de itens não inclui rateio do desconto extra do pedido.

**Cuidados e erros comuns:**
- Períodos invertidos (início > fim) retornam zeros; confira as datas.
- Para detalhamento por cliente/produto, use filtros nas tabelas de origem.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `REL_VENDAS` | Relatório de vendas: Top 10 produtos e serviços por receita de itens no período; evolução mensal de vendas faturadas. | — |
| `REL_ESTOQUE` | Relatório de estoque: Posição consolidada, resumo ABC e top 15 produtos por valor imobilizado. | — |
| `REL_FINANCEIRO` | Relatório financeiro: Resumo de caixa do período, aging de recebíveis/pagáveis e evolução mensal. | — |
| `REL_CLIENTES` | Relatório de clientes: Top 15 clientes por receita líquida no período e base por cliente. | — |


### Módulo 15 — Central de Calculadoras
**Objetivo:** Disponibilizar 45 calculadoras independentes com entradas, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas.

**Onde encontrar:** CALCULADORAS (hub) e abas C01_* a T05_* (45 abas).

**Como preencher:**
- Abra a calculadora desejada pelo hub ou pela aba; edite apenas as células brancas (DADOS DE ENTRADA).
- Leia os resultados e a memória de cálculo; verifique premissas e avisos antes de decidir.

**Fórmulas utilizadas:** Fórmulas financeiras e comerciais padrão (juros simples/compostos, Price, VP/VF, ROI, payback, ponto de equilíbrio, custo médio, ABC etc.), documentadas em cada aba e em FORMULAS-E-CALCULADORAS.md.

**Relacionamentos:** Algumas calculadoras usam parâmetros CFG_* (ex.: CFG_ABC_A, CFG_COMISSAO) e E09 consulta o valor total de EST_SALDOS; por padrão são independentes.

**Resultados:** Até 8 indicadores por calculadora, com memória e interpretação em texto.

**Exemplo:** C01 Markup: custo R$ 100,00 e markup 40% → preço R$ 140,00, lucro R$ 40,00 e margem 28,57%.

**Limitações:**
- São calculadoras gerenciais; não substituem laudos, contabilidade ou análise jurídica.
- Alguns resultados são textuais (ex.: regime tributário indicado) e dependem de premissas do usuário.

**Cuidados e erros comuns:**
- Confira a unidade (R$, %, dias, meses) antes de interpretar.
- Percentuais devem ser digitados como % (ex.: 10%); a planilha armazena 10% como 0,10 internamente.


**Calculadoras disponíveis:**

| Código | Calculadora | Categoria |
|---|---|---|
| C01 | Markup | Comercial e precificação |
| C02 | Margem de contribuição | Comercial e precificação |
| C03 | Margem bruta | Comercial e precificação |
| C04 | Margem líquida estimada | Comercial e precificação |
| C05 | Formação de preço por dentro | Comercial e precificação |
| C06 | Preço mínimo | Comercial e precificação |
| C07 | Preço de venda sugerido (com frete) | Comercial e precificação |
| C08 | Descontos e impacto no lucro | Comercial e precificação |
| C09 | Acréscimos e juros | Comercial e precificação |
| C10 | Comissões | Comercial e precificação |
| C11 | Taxas de meios de pagamento | Comercial e precificação |
| C12 | Comparação de preços de fornecedores | Comercial e precificação |
| C13 | Rentabilidade por produto | Comercial e precificação |
| C14 | Rentabilidade por serviço | Comercial e precificação |
| F01 | Juros simples | Financeiras |
| F02 | Juros compostos | Financeiras |
| F03 | Desconto simples | Financeiras |
| F04 | Parcelamentos | Financeiras |
| F05 | Financiamentos | Financeiras |
| F06 | Valor presente | Financeiras |
| F07 | Valor futuro | Financeiras |
| F08 | Rentabilidade | Financeiras |
| F09 | ROI — Retorno sobre investimento | Financeiras |
| F10 | Payback | Financeiras |
| F11 | Fluxo de caixa projetado | Financeiras |
| F12 | Capital de giro | Financeiras |
| F13 | Necessidade de capital de giro | Financeiras |
| F14 | Ponto de equilíbrio | Financeiras |
| F15 | Acompanhamento orçamentário | Financeiras |
| F16 | Comparação de cenários | Financeiras |
| E01 | Custo médio ponderado | Estoque |
| E02 | Giro de estoque | Estoque |
| E03 | Estoque mínimo | Estoque |
| E04 | Estoque máximo | Estoque |
| E05 | Ponto de reposição | Estoque |
| E06 | Estoque de segurança | Estoque |
| E07 | Classificação ABC (item) | Estoque |
| E08 | Cobertura de estoque | Estoque |
| E09 | Valor imobilizado em estoque | Estoque |
| E10 | Rentabilidade do estoque | Estoque |
| T01 | Simulação de tributos configuráveis | Tributárias e empresariais |
| T02 | Comparação de cenários tributários | Tributárias e empresariais |
| T03 | Simulação de custos | Tributárias e empresariais |
| T04 | Simulação de despesas | Tributárias e empresariais |
| T05 | Formação de orçamento empresarial | Tributárias e empresariais |


### Módulo 16 — Interface, Intercâmbio, Mobile e Licença
**Objetivo:** Integrar navegação, importação/exportação, backup, painéis mobile e painel de licença offline UOL.

**Onde encontrar:** 00_INICIO, 00_AJUDA, IMP_EXPORT, LICENCA, MOB_PAINEL, MOB_FINANCEIRO, MOB_COMERCIAL.

**Como preencher:**
- Use 00_INICIO/00_AJUDA para navegar; IMP_EXPORT descreve formatos, modelos e comandos da CLI.
- Nos painéis mobile, edite apenas as datas do período (B4/D4).
- Para licenciamento, siga os 5 passos em LICENCA e execute o adaptador (macro) em desktop suportado.

**Fórmulas utilizadas:** Painéis mobile reutilizam SUMIFS/COUNTIFS/SUMPRODUCT dos módulos; LICENCA expõe intervalos nomeados LIC_* preenchidos pelo adaptador via UOL Agent.

**Relacionamentos:** A CLI intercambio.py opera sobre o arquivo .xlsx (importação/exportação/backup); o UOL Agent e o License Manager ficam em repositório separado.

**Resultados:** Navegação integrada, modelos CSV, backups com SHA-256, painéis de bolso e status de licença.

**Exemplo:** Importe clientes com 'intercambio.py importar ... --validar' e depois '--aplicar --backup-dir 06_BACKUPS/'.

**Limitações:**
- Os painéis mobile são abas de largura reduzida no mesmo arquivo; não são um aplicativo nativo.
- Em aplicativos móveis/visualizadores sem macros, o painel LICENCA é apenas informativo.

**Cuidados e erros comuns:**
- Mantenha backups versionados antes de importações; a CLI preserva os dados existentes, mas não substitui backup externo.
- Não embuta chaves privadas em nenhum arquivo do produto.


**Planilhas do módulo:**

| Planilha | Função | Capacidade |
|---|---|---:|
| `IMP_EXPORT` | Central de intercâmbio e backup: Formatos, modelos CSV, comandos da CLI, política de importação e backup. | — |
| `LICENCA` | Licença e ativação UOL: Painel de licenciamento, instruções, diagnóstico e limites offline. | — |
| `MOB_PAINEL` | Mobile — painel essencial: Indicadores essenciais em coluna única para telas pequenas. | — |
| `MOB_FINANCEIRO` | Mobile — financeiro: Entradas, saídas, resultado de caixa, vencidos e saldo. | — |
| `MOB_COMERCIAL` | Mobile — comercial e CRM: Vendas, pedidos, orçamentos, conversão, leads e clientes. | — |


## 6. Dashboards, relatórios e BI
Os 11 dashboards calculam indicadores ao vivo a partir dos registros. Use os filtros da linha 4: período (datas) e filtros opcionais por empresa, filial, centro de custo, vendedor/responsável, situação, categoria, fornecedor, canal etc., conforme o painel. Campos em branco significam 'todos'. A série mensal usa o ano do início do período.
Os relatórios (`REL_*`) possuem período próprio e rankings (top 10 produtos/serviços, top 15 clientes/estoque) e aging financeiro. Para exportar qualquer planilha, use a CLI ou copie/cole em outro arquivo; para PDF, exporte via LibreOffice/Excel.

## 7. Importação, exportação e backup
Consulte `IMPORTACAO-E-EXPORTACAO.md` e `BACKUP-E-RESTAURACAO.md`. Resumo: a CLI `intercambio.py` valida CSV UTF-8 antes de gravar, detecta duplicidades e chaves estrangeiras, gera relatório de erros, faz backup automático antes de aplicar e nunca exclui registros existentes. Backups ZIP contêm o .xlsx e um manifesto com SHA-256; a restauração verifica o hash e a integridade do XLSX.

## 8. Calculadoras — premissas
Cada calculadora traz suas próprias premissas, exemplo e avisos. As fórmulas estão em `FORMULAS-E-CALCULADORAS.md`. As calculadoras são ferramentas gerenciais de apoio e não substituem avaliação contábil, jurídica ou tributária profissional. Alíquotas estimadas (CFG_ALIQ_*) e taxas são configuráveis e não constituem alíquota legal universal.

## 9. Licenciamento
O painel `LICENCA` é **informativo**: a planilha completa ODS/XLSX é incluída gratuitamente na licença do Korvetlia Suite e **não exige segunda ativação nem serial próprio**. A ativação oficial ocorre **exclusivamente no Dashboard**, por **serial textual único do titular** (KVS1, Ed25519, verificação offline) emitido pelo License Manager privado. O mesmo serial funciona em todos os dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo e sem novo pagamento; o Computer ID local (`uol-hw-v1`, sem IP/MAC; em mobile, ID aleatório do sandbox) é apenas identificação de suporte e não vincula obrigatoriamente o serial a um aparelho. O Dashboard registra a ativação localmente e exibe **Minha Licença** (modalidade vitalícia, sem expiração, pagamento único, atualizações vitalícias gratuitas, escopo do titular). A licença é individual e não pode ser compartilhada, revendida ou sublicenciada. O fluxo histórico `uol-agent`/`.uolreq`/`.uollic` e adaptadores VBA/Basic permanece apenas como legado administrativo/técnico, sem verificação criptográfica na planilha. Suspensão/revogação não se propaga automaticamente a clientes offline. Chave privada nunca é distribuída. Consulte `04_DOCUMENTACAO/licenciamento/ATIVACAO-PASSO-A-PASSO.md` e `docs/desktop-mobile/LICENSING.md`.

## 10. Segurança, privacidade e limitações
- Sem telemetria, rastreamento, publicidade, contas em nuvem ou envio automático de dados.
- Proteção de planilha não é criptografia; o arquivo não é criptografado por padrão.
- Fórmulas foram testadas com recálculo real no LibreOffice Calc 26.2; Excel desktop, OnlyOffice, WPS e apps móveis requerem validação no respectivo ambiente (ver COMPATIBILIDADE.md).
- O controle fiscal é gerencial: não emite NF-e/NFS-e/NFC-e, não transmite declarações e não substitui a escrita fiscal. Pessoas não substitui folha oficial. DRE é gerencial e simplificado.

## 11. Solução de problemas
Consulte `SOLUCAO-DE-PROBLEMAS.md`. Erros comuns: ID duplicado (vermelho), campo obrigatório vazio (amarelo), vínculo inexistente (vermelho), status incompatível (ex.: pedido não faturado não gera receita), data de referência desatualizada, uso de vírgula/ponto decimal fora do locale, macros desabilitadas.

## 12. Suporte e contato
Contato oficial: jonathandebritolabs@gmail.com. Ao relatar um problema, informe versão (1.0.0), formato (.xlsx/.ods), aplicativo/versão, passo a passo e mensagem de erro — sem enviar dados sensíveis desnecessários.
