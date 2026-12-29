# MÓDULOS E FUNCIONALIDADES — KORVETLIA SUITE
A versão 1.0.0 é composta por 121 planilhas integradas: 68 planilhas de dados/configuração, 11 dashboards, 4 relatórios, 3 demonstrativos financeiros customizados, 45 calculadoras, 1 hub de calculadoras e 7 planilhas institucionais/de interface. Todas as fórmulas são nativas (sem macros obrigatórias) e funcionam offline.

## Mapa de módulos
| Módulo | Planilhas principais |
|---|---|
| Módulo 01 — Central e Dashboard Executivo | `DASH_EXECUTIVO`, `DASH_FINANCEIRO`, `DASH_CRM`, `DASH_COMERCIAL`, `DASH_VENDAS`, `DASH_COMPRAS`, `DASH_ESTOQUE`, `DASH_OPERACOES`, `DASH_PRODUCAO`, `DASH_MARKETING`, `DASH_ADMINISTRATIVO` |
| Módulo 02 — Configurações Empresariais | `00_CONFIG`, `00_EMPRESAS`, `00_FILIAIS`, `00_CENTROS_CUSTO`, `00_CATEGORIAS`, `00_CONTAS`, `00_FORMAS_PAGTO`, `00_TABELAS` |
| Módulo 03 — CRM | `CRM_PIPELINE`, `CRM_LEADS`, `CRM_CLIENTES`, `CRM_ATIVIDADES` |
| Módulo 04 — Vendas e Comercial | `VEN_PRODUTOS`, `VEN_SERVICOS`, `VEN_ORCAMENTOS`, `VEN_PEDIDOS`, `VEN_ITENS`, `VEN_METAS`, `REL_VENDAS`, `REL_CLIENTES` |
| Módulo 05 — Compras e Fornecedores | `COM_FORNECEDORES`, `COM_COTACOES`, `COM_COMPRAS` |
| Módulo 06 — Estoque e Logística | `EST_DEPOSITOS`, `EST_MOVIMENTOS`, `EST_INVENTARIO`, `EST_SALDOS` |
| Módulo 07 — Financeiro | `FIN_RECEBER`, `FIN_RECEBER_AVULSO`, `FIN_RECEBIMENTOS`, `FIN_PAGAR`, `FIN_PAGAR_AVULSO`, `FIN_PAGAMENTOS`, `FIN_MOV_CAIXA`, `FIN_TRANSFERENCIAS`, `FIN_SALDOS_CONTAS`, `FIN_ORCAMENTO`, `FIN_FLUXO`, `FIN_FLUXO_DIARIO`, `FIN_DRE`, `REL_FINANCEIRO` |
| Módulo 08 — Serviços e Operações | `SRV_ORDENS`, `SRV_APONTAMENTOS`, `PRJ_PROJETOS`, `PRJ_TAREFAS` |
| Módulo 09 — Produção | `PRO_FICHAS`, `PRO_ORDENS`, `PRO_CONSUMOS` |
| Módulo 10 — Marketing | `MKT_CAMPANHAS` |
| Módulo 11 — Pessoas e Equipe | `PES_COLABORADORES`, `PES_HORAS`, `PES_AUSENCIAS`, `PES_REEMBOLSOS` |
| Módulo 12 — Documentos e Controle Administrativo | `DOC_DOCUMENTOS` |
| Módulo 13 — Controle Fiscal Gerencial | `FIS_DOCUMENTOS`, `FIS_OBRIGACOES` |
| Módulo 14 — Relatórios | `REL_VENDAS`, `REL_ESTOQUE`, `REL_FINANCEIRO`, `REL_CLIENTES` |
| Módulo 15 — Central de Calculadoras | CALCULADORAS + 45 abas C01_* … T05_* |
| Módulo 16 — Interface, Intercâmbio, Mobile e Licença | `IMP_EXPORT`, `LICENCA`, `MOB_PAINEL`, `MOB_FINANCEIRO`, `MOB_COMERCIAL` |


## Módulo 01 — Central e Dashboard Executivo

### DASH_EXECUTIVO — DASHBOARD EXECUTIVO (customizada)

Visão consolidada de vendas, resultado, caixa, carteira, estoque e alertas.

- Planilha calculada, com filtros na própria aba.

### DASH_FINANCEIRO — DASHBOARD FINANCEIRO (customizada)

Caixa, carteira a receber/pagar, inadimplência, despesas e resultado gerencial.

- Planilha calculada, com filtros na própria aba.

### DASH_CRM — DASHBOARD DE CRM (customizada)

Leads, conversão, pipeline, clientes, atividades e relacionamento.

- Planilha calculada, com filtros na própria aba.

### DASH_COMERCIAL — DASHBOARD COMERCIAL (customizada)

Orçamentos, propostas, conversão, valor ponderado e metas.

- Planilha calculada, com filtros na própria aba.

### DASH_VENDAS — DASHBOARD DE VENDAS (customizada)

Pedidos, receita, custos, lucro, margem, comissões e ranking.

- Planilha calculada, com filtros na própria aba.

### DASH_COMPRAS — DASHBOARD DE COMPRAS (customizada)

Compras, recebimentos, contas a pagar, prazos, atrasos e cotações.

- Planilha calculada, com filtros na própria aba.

### DASH_ESTOQUE — DASHBOARD DE ESTOQUE (customizada)

Valor imobilizado, itens críticos, reposição, giro, cobertura e ABC.

- Planilha calculada, com filtros na própria aba.

### DASH_OPERACOES — DASHBOARD DE OPERAÇÕES (customizada)

Ordens de serviço, horas, custos, resultado, projetos e tarefas.

- Planilha calculada, com filtros na própria aba.

### DASH_PRODUCAO — DASHBOARD DE PRODUÇÃO (customizada)

Ordens de produção, rendimento, custos, perdas e consumo.

- Planilha calculada, com filtros na própria aba.

### DASH_MARKETING — DASHBOARD DE MARKETING (customizada)

Campanhas, investimento, leads, conversões, CPL, CAC, ROI e ROAS.

- Planilha calculada, com filtros na própria aba.

### DASH_ADMINISTRATIVO — DASHBOARD ADMINISTRATIVO (customizada)

Documentos, obrigações fiscais, tributos, pessoas, horas e reembolsos.

- Planilha calculada, com filtros na própria aba.

## Módulo 02 — Configurações Empresariais

### 00_CONFIG — CONFIGURAÇÕES DO SISTEMA

Parâmetros globais do Korvetlia Suite. Centralize aqui os percentuais e limites usados nos cálculos gerenciais.

- Capacidade: **32** linhas de dados (linhas 5 a 36); cabeçalho na linha 4.
- Campos de entrada: Valor.
- Observação: Células de valor são editáveis. Fórmulas usam nomes definidos (ex.: CFG_JUROS_MORA).

### 00_EMPRESAS — EMPRESAS

Cadastro das empresas do grupo. Cada registro recebe um ID único e separa os lançamentos por empresa.

- Capacidade: **50** linhas de dados (linhas 5 a 54); cabeçalho na linha 4.
- Campos de entrada: ID Empresa, Razão social, Nome fantasia, CNPJ (somente números), Inscrição estadual, Inscrição municipal, CNAE, Logradouro, Número, Complemento, Bairro, CEP (somente números), Município, UF, Telefone, E-mail, Responsável, Regime tributário, Início de atividades, Atividade principal, Logotipo (caminho local), Situação, Observações.
- Colunas calculadas: CNPJ válido?.
- Obrigatórios: ID Empresa, Razão social, Situação.

### 00_FILIAIS — FILIAIS

Filiais, unidades e pontos de operação vinculados às empresas.

- Capacidade: **50** linhas de dados (linhas 5 a 54); cabeçalho na linha 4.
- Campos de entrada: ID Filial, ID Empresa, Nome da filial, CNPJ (somente números), Município, UF, Responsável, Situação, Observações.
- Obrigatórios: ID Filial, ID Empresa, Nome da filial, Situação.

### 00_CENTROS_CUSTO — CENTROS DE CUSTO

Centros de custo para rateio gerencial de despesas, compras, pedidos e serviços.

- Capacidade: **100** linhas de dados (linhas 5 a 104); cabeçalho na linha 4.
- Campos de entrada: ID Centro de custo, Nome, ID Empresa, Responsável, Situação, Observações.
- Obrigatórios: ID Centro de custo, Nome, Situação.

### 00_CATEGORIAS — CATEGORIAS FINANCEIRAS

Plano de categorias financeiras. O grupo define como o lançamento entra no DRE gerencial e no orçamento.

- Capacidade: **100** linhas de dados (linhas 5 a 104); cabeçalho na linha 4.
- Campos de entrada: ID Categoria, Nome, Grupo financeiro, Situação, Observações.
- Obrigatórios: ID Categoria, Nome, Grupo financeiro, Situação.

### 00_CONTAS — CONTAS DE CAIXA E BANCOS

Contas financeiras usadas em recebimentos, pagamentos, movimentos de caixa e transferências. O saldo calculado fica em FIN_SALDOS_CONTAS.

- Capacidade: **50** linhas de dados (linhas 5 a 54); cabeçalho na linha 4.
- Campos de entrada: ID Conta, Nome da conta, Tipo, Banco, Agência, Número da conta, Saldo inicial, Data do saldo inicial, Situação, Observações.
- Obrigatórios: ID Conta, Nome da conta, Tipo, Situação.

### 00_FORMAS_PAGTO — FORMAS DE PAGAMENTO

Formas de pagamento brasileiras (Pix, boleto, cartão, transferência, dinheiro etc.) com taxas e prazos configuráveis.

- Capacidade: **30** linhas de dados (linhas 5 a 34); cabeçalho na linha 4.
- Campos de entrada: ID Forma, Nome, Tipo, Taxa (%), Taxa fixa (R$), Prazo (dias), Situação, Observações.
- Obrigatórios: ID Forma, Nome, Tipo, Situação.

### 00_TABELAS — TABELAS AUXILIARES

Listas de opções usadas nas validações. Edite com moderação: os nomes alimentam os menus suspensos e indicadores.

- Capacidade: **27** linhas de dados (linhas 5 a 31); cabeçalho na linha 4.
- Campos de entrada: Sim / Não, UF, Situação do cadastro, Prioridade, Origem do lead, Segmento, Estágio do pipeline, Situação do lead, Tipo de pessoa, Classificação do cliente, Tipo de item, Unidade, Situação do orçamento, Situação do pedido, Condição de pagamento, Forma de pagamento, Tipo de conta, Grupo financeiro, Situação da compra, Situação da cotação, Tipo de movimento, Tipo de depósito, Situação do inventário, Situação da OS, Tipo de apontamento, Situação do projeto, Situação da tarefa, Tipo de produto, Situação da ordem de produção, Canal de marketing, Situação da campanha, Tipo de pessoa (equipe), Tipo de hora, Tipo de ausência, Tipo de reembolso, Situação do reembolso, Categoria documental, Tipo de documento fiscal, Tipo de obrigação, Regime tributário, Tipo de atividade, Situação da atividade, Tipo de lançamento, Periodicidade, Situação do documento fiscal, Tipo de orçamento.
- Observação: Cada coluna é uma lista independente. Não renomeie os cabeçalhos.

## Módulo 03 — CRM

### CRM_PIPELINE — PIPELINE COMERCIAL — ESTÁGIOS E FUNIL

Estágios do pipeline (personalizáveis nas linhas em branco), probabilidades e totais do funil por estágio. As probabilidades alimentam o valor ponderado dos leads.

- Capacidade: **12** linhas de dados (linhas 5 a 16); cabeçalho na linha 4.
- Campos de entrada: Estágio, Probabilidade, Ordem.
- Colunas calculadas: Leads no estágio, Valor potencial, Valor ponderado, % do funil.
- Obrigatórios: Estágio.
- Observação: Altere probabilidades conforme a realidade comercial. O estágio 'Ganho' deve ter 100% e 'Perdido' 0%.

### CRM_LEADS — CRM — LEADS

Cadastro de leads e oportunidades. Cada linha é um lead; estágio alimenta o pipeline e as probabilidades ponderam o valor potencial.

- Capacidade: **1000** linhas de dados (linhas 5 a 1004); cabeçalho na linha 4.
- Campos de entrada: ID Lead, Data de entrada, Nome do contato, Empresa, CPF/CNPJ (só números), Telefone, E-mail, Origem, ID Campanha, Segmento, Cidade, UF, Responsável, Interesse, Valor potencial (R$), Prioridade, Estágio, Situação, Data de conversão, ID Cliente convertido, Observações.
- Colunas calculadas: Documento válido?, Probabilidade, Valor ponderado (R$), Dias em aberto.
- Obrigatórios: ID Lead, Data de entrada, Nome do contato, Origem, Estágio, Situação.
- Observação: Preencha primeiro o ID e a data. Campos obrigatórios vazios ficam destacados em amarelo.

### CRM_CLIENTES — CRM — CLIENTES

Cadastro único de clientes (pessoas físicas e jurídicas). Histórico de compras, ticket médio, última compra e relacionamento são calculados a partir dos pedidos.

- Capacidade: **1000** linhas de dados (linhas 5 a 1004); cabeçalho na linha 4.
- Campos de entrada: ID Cliente, Tipo de pessoa, Nome / Razão social, Nome fantasia, CPF/CNPJ (só números), Inscrição estadual, E-mail, Telefone, Pessoa de contato, Logradouro, Número, Complemento, Bairro, Cidade, UF, CEP, Segmento, Classificação, Origem, Responsável, Data de cadastro, Situação, Observações.
- Colunas calculadas: Documento válido?, Qtd. compras, Total comprado (R$), Ticket médio (R$), Última compra, Dias sem comprar, Frequência média (dias), Relacionamento.
- Obrigatórios: ID Cliente, Tipo de pessoa, Nome / Razão social, Data de cadastro, Situação.
- Observação: O histórico de compras é derivado de VEN_PEDIDOS; não digite valores nas colunas de fórmula.

### CRM_ATIVIDADES — CRM — ATIVIDADES E FOLLOW-UPS

Tarefas, reuniões, retornos, ligações e e-mails. Atividades com prazo vencido e não concluídas são sinalizadas como atrasadas.

- Capacidade: **1200** linhas de dados (linhas 5 a 1204); cabeçalho na linha 4.
- Campos de entrada: ID Atividade, Data, Tipo, Assunto, ID Lead, ID Cliente, Responsável, Prioridade, Situação, Prazo, Data de conclusão, Descrição / histórico, Observações.
- Colunas calculadas: Atrasada?, Dias de atraso.
- Obrigatórios: ID Atividade, Data, Tipo, Assunto, Situação, Prazo.
- Observação: Use um registro por atividade. O atraso considera a DATA_REFERENCIA configurada em 00_CONFIG.

## Módulo 04 — Vendas e Comercial

### VEN_PRODUTOS — PRODUTOS E SKUs

Catálogo de produtos. Preço, custo, margem, markup e custo médio alimentam vendas, estoque, compras e calculadoras. O saldo físico consolidado fica em EST_SALDOS.

- Capacidade: **600** linhas de dados (linhas 5 a 604); cabeçalho na linha 4.
- Campos de entrada: Código (SKU), Descrição, Tipo de produto, Categoria, Unidade, Código de barras, Custo unitário (R$), Preço de venda (R$), Estoque mínimo, Estoque máximo, Estoque de segurança, Localização, Fornecedor padrão, Situação, Observações.
- Colunas calculadas: Custo médio (R$), Margem bruta, Markup, Estoque atual.
- Obrigatórios: Código (SKU), Descrição, Unidade, Custo unitário (R$), Preço de venda (R$), Situação.
- Observação: O custo médio considera compras com situação 'Recebida'. O estoque atual é uma leitura de EST_SALDOS.

### VEN_SERVICOS — SERVIÇOS

Catálogo de serviços com preço base, custo, margem, markup e duração estimada. Usado em pedidos, ordens de serviço e calculadoras.

- Capacidade: **300** linhas de dados (linhas 5 a 304); cabeçalho na linha 4.
- Campos de entrada: Código do serviço, Descrição, Categoria, Unidade, Preço base (R$), Custo base (R$), Duração estimada (h), Situação, Observações.
- Colunas calculadas: Margem bruta, Markup.
- Obrigatórios: Código do serviço, Descrição, Preço base (R$), Situação.

### VEN_ORCAMENTOS — ORÇAMENTOS E PROPOSTAS

Orçamentos e propostas comerciais. A conversão em pedido é registrada em ID_PEDIDO_GERADO; os dashboards calculam taxa de conversão e valor ponderado.

- Capacidade: **600** linhas de dados (linhas 5 a 604); cabeçalho na linha 4.
- Campos de entrada: ID Orçamento, Data, ID Cliente, ID Lead, Descrição / escopo, Valor proposto (R$), Custo estimado (R$), Validade, Situação, Vendedor / responsável, ID Campanha, Pedido gerado, Observações.
- Colunas calculadas: Margem estimada, Probabilidade, Valor ponderado (R$), Dias até a validade, Situação da validade.
- Obrigatórios: ID Orçamento, Data, Descrição / escopo, Valor proposto (R$), Situação.

### VEN_PEDIDOS — PEDIDOS DE VENDA — CABEÇALHO

Cabeçalho dos pedidos. Os valores são calculados a partir de VEN_ITENS. Pedidos faturados/entregues geram parcelas em FIN_RECEBER e saída de estoque; itens de serviço não movimentam estoque.

- Capacidade: **500** linhas de dados (linhas 5 a 504); cabeçalho na linha 4.
- Campos de entrada: ID Pedido, Data, ID Cliente, ID Orçamento, ID Empresa, ID Filial, ID Centro de custo, Vendedor / responsável, ID Campanha, Condição de pagamento, Forma de pagamento, Parcelas, 1º vencimento, Situação, Desconto extra (R$), Comissão (%), Observações.
- Colunas calculadas: Faturado?, Ano, Mês, Qtd. itens, Valor bruto (R$), Descontos itens (R$), Receita líquida (R$), Custo total (R$), Lucro bruto (R$), Margem bruta, Comissão (R$), Resultado após comissão (R$), Dias p/ 1º vencimento.
- Obrigatórios: ID Pedido, Data, ID Cliente, Situação.
- Observação: Cadastre primeiro o cabeçalho e depois os itens em VEN_ITENS usando o mesmo ID_PEDIDO. Parcelas: 1 a 12.

### VEN_ITENS — PEDIDOS DE VENDA — ITENS

Itens dos pedidos. Produtos baixam estoque (quando o pedido está faturado/entregue); serviços não movimentam estoque. Custo, lucro e margem são calculados por item.

- Capacidade: **1500** linhas de dados (linhas 5 a 1504); cabeçalho na linha 4.
- Campos de entrada: ID Item, ID Pedido, Tipo de item, Código do produto/serviço, Quantidade, Preço unitário (R$), Desconto item (R$).
- Colunas calculadas: Descrição, Bruto (R$), Subtotal (R$), Custo unitário (R$), Custo total (R$), Lucro (R$), Margem, Categoria do item, Data do pedido, Situação do pedido, Faturado?.
- Obrigatórios: ID Item, ID Pedido, Tipo de item, Código do produto/serviço, Quantidade, Preço unitário (R$).
- Observação: Cada linha é um item. Produtos: o código deve existir em VEN_PRODUTOS. Serviços: o código deve existir em VEN_SERVICOS.

### VEN_METAS — METAS COMERCIAIS

Metas mensais por vendedor. O realizado é calculado automaticamente a partir dos pedidos faturados/entregues.

- Capacidade: **120** linhas de dados (linhas 5 a 124); cabeçalho na linha 4.
- Campos de entrada: ID Meta, Ano, Mês (1-12), Vendedor, Meta de faturamento (R$), Observações.
- Colunas calculadas: Realizado (R$), Atingimento, Falta para a meta (R$).
- Obrigatórios: ID Meta, Ano, Mês (1-12), Vendedor, Meta de faturamento (R$).

### REL_VENDAS — Relatório de vendas (customizada)

Top 10 produtos e serviços por receita de itens no período; evolução mensal de vendas faturadas.

- Planilha calculada, sem entrada de dados (exceto filtros/período indicados na própria aba).

### REL_CLIENTES — Relatório de clientes (customizada)

Top 15 clientes por receita líquida no período e base por cliente.

- Planilha calculada, sem entrada de dados (exceto filtros/período indicados na própria aba).

## Módulo 05 — Compras e Fornecedores

### COM_FORNECEDORES — FORNECEDORES

Cadastro de fornecedores com histórico de compras, última compra e prazo médio de entrega calculados a partir de COM_COMPRAS.

- Capacidade: **300** linhas de dados (linhas 5 a 304); cabeçalho na linha 4.
- Campos de entrada: ID Fornecedor, Razão social, Nome fantasia, CNPJ/CPF (só números), Inscrição estadual, E-mail, Telefone, Contato, Endereço, Cidade, UF, Categoria de fornecimento, Forma de pagamento padrão, Prazo padrão (dias), Avaliação (1-5), Situação, Observações.
- Colunas calculadas: Documento válido?, Qtd. compras, Total comprado (R$), Última compra, Prazo médio de entrega (dias).
- Obrigatórios: ID Fornecedor, Razão social, Situação.

### COM_COTACOES — COTAÇÕES DE COMPRA

Cotações de fornecedores para comparação de preços, prazos e condições por produto. A aprovação pode originar uma compra em COM_COMPRAS.

- Capacidade: **1000** linhas de dados (linhas 5 a 1004); cabeçalho na linha 4.
- Campos de entrada: ID Cotação, Data, ID Compra, ID Fornecedor, Código do produto, Quantidade, Preço unitário (R$), Prazo de entrega (dias), Condição de pagamento, Situação, Observações.
- Colunas calculadas: Descrição, Total (R$), Previsão de entrega.
- Obrigatórios: ID Cotação, Data, ID Fornecedor, Código do produto, Quantidade, Preço unitário (R$), Situação.

### COM_COMPRAS — COMPRAS E ORDENS DE COMPRA

Compras e ordens de compra (uma linha por compra de produto). Compras recebidas alimentam estoque e custo médio; compras aprovadas/enviadas/recebidas geram parcelas automáticas em FIN_PAGAR.

- Capacidade: **500** linhas de dados (linhas 5 a 504); cabeçalho na linha 4.
- Campos de entrada: ID Compra, Data do pedido, ID Fornecedor, Código do produto, Quantidade, Preço unitário (R$), Frete (R$), Outras despesas (R$), ID Categoria financeira, ID Centro de custo, ID Empresa, ID Filial, Condição de pagamento, Parcelas, 1º vencimento, Previsão de recebimento, Data de recebimento, Situação, Observações.
- Colunas calculadas: Descrição, Total produtos (R$), Custo total (R$), Dias de entrega, Entrega atrasada?.
- Obrigatórios: ID Compra, Data do pedido, ID Fornecedor, Código do produto, Quantidade, Preço unitário (R$), Situação.
- Observação: Use uma linha por produto comprado. O total inclui frete e outras despesas. Parcelas: 1 a 12.

## Módulo 06 — Estoque e Logística

### EST_DEPOSITOS — DEPÓSITOS E ARMAZÉNS

Cadastro de depósitos, lojas, armazéns e locais de estocagem. O saldo consolidado por produto fica em EST_SALDOS; os movimentos registram o depósito de origem/destino.

- Capacidade: **50** linhas de dados (linhas 5 a 54); cabeçalho na linha 4.
- Campos de entrada: ID Depósito, Nome, Tipo, Endereço, Responsável, Situação, Observações.
- Obrigatórios: ID Depósito, Nome, Tipo, Situação.

### EST_MOVIMENTOS — MOVIMENTOS MANUAIS DE ESTOQUE

Movimentos manuais: saldo inicial, entradas avulsas, saídas, ajustes, devoluções, perdas e transferências. Compras recebidas e vendas faturadas entram automaticamente em EST_SALDOS, sem precisar de lançamento manual.

- Capacidade: **1000** linhas de dados (linhas 5 a 1004); cabeçalho na linha 4.
- Campos de entrada: ID Movimento, Data, Tipo de movimento, Código do produto, Depósito de origem, Depósito de destino, Quantidade, Custo unitário (R$), Documento, Descrição / motivo, Responsável, Observações.
- Colunas calculadas: Valor total (R$), Efeito no estoque.
- Obrigatórios: ID Movimento, Data, Tipo de movimento, Código do produto, Quantidade.
- Observação: Para transferências, informe origem e destino; o saldo consolidado por produto não muda. Para importar saldo inicial, use o tipo 'Saldo inicial'.

### EST_INVENTARIO — INVENTÁRIO FÍSICO

Contagem física e apuração de diferenças. Após contar, registre o ajuste em EST_MOVIMENTOS (Ajuste positivo ou Ajuste negativo) com a diferença apurada e marque o inventário como 'Ajustado'.

- Capacidade: **500** linhas de dados (linhas 5 a 504); cabeçalho na linha 4.
- Campos de entrada: ID Inventário, Data da contagem, ID Depósito, Código do produto, Qtd. contada, Situação, Responsável, Observações.
- Colunas calculadas: Qtd. no sistema, Diferença, Custo unitário (R$), Valor do ajuste (R$).
- Obrigatórios: ID Inventário, Data da contagem, Código do produto, Qtd. contada, Situação.
- Observação: O inventário NÃO altera o saldo automaticamente: o ajuste é lançado em EST_MOVIMENTOS para manter trilha auditável. Evite contar duas vezes o mesmo produto no mesmo dia.

### EST_SALDOS — SALDOS E CLASSIFICAÇÃO ABC DO ESTOQUE

Visão calculada do estoque por produto (espelha VEN_PRODUTOS na mesma linha). Combina compras recebidas, vendas faturadas, produção, consumo, movimentos manuais, custo médio, ponto de reposição, cobertura, giro e classificação ABC.

- Capacidade: **600** linhas de dados (linhas 5 a 604); cabeçalho na linha 4.
- Colunas calculadas: Código do produto, Descrição, Unidade, Categoria, Estoque mínimo, Estoque máximo, Estoque de segurança, Custo unitário (R$), Compras recebidas (qtd), Compras recebidas (R$), Custo médio das compras (R$), Custo médio efetivo (R$), Movimentos manuais (qtd), Produção concluída (qtd), Vendas faturadas (qtd), Consumo em produção (qtd), Saldo atual, Valor imobilizado (R$), Status do estoque, Vendas 90 dias (qtd), Média de vendas/dia, Ponto de reposição, Alerta de reposição, Cobertura (dias), Custo vendas 90d (R$), Giro (90 dias), Ranking por valor, Valor acumulado (R$), % acumulado, Classe ABC.
- Observação: Planilha 100% calculada. O saldo consolidado considera o total da empresa (não segrega saldo por depósito). Para saldo inicial, lance um movimento do tipo 'Saldo inicial'.

## Módulo 07 — Financeiro

### FIN_RECEBER — CONTAS A RECEBER — PARCELAS DE VENDAS

Parcelas a receber geradas automaticamente pelos pedidos com situação Faturado ou Entregue. Cada pedido gera até 12 parcelas (conforme o campo PARCELAS) com vencimentos mensais a partir do 1º vencimento. Os recebimentos são registrados em FIN_RECEBIMENTOS.

- Capacidade: **6000** linhas de dados (linhas 5 a 6004); cabeçalho na linha 4.
- Colunas calculadas: ID Título, ID Pedido, Parcela, ID Cliente, Cliente, Vencimento, Valor (R$), Recebido (R$), Saldo (R$), Situação, Dias de atraso, Juros/multa estimados (R$), Origem.
- Observação: Tabela 100% calculada: 500 pedidos × 12 parcelas. Não digite nesta planilha. Para receber, lance em FIN_RECEBIMENTOS usando o ID_TITULO (ex.: PED-0001-01).

### FIN_RECEBER_AVULSO — CONTAS A RECEBER — TÍTULOS AVULSOS

Receitas não originadas de pedidos de venda (aluguéis, juros, reembolsos, outras receitas). Títulos de venda são gerados automaticamente em FIN_RECEBER.

- Capacidade: **500** linhas de dados (linhas 5 a 504); cabeçalho na linha 4.
- Campos de entrada: ID Título, Data de emissão, ID Cliente, Descrição, ID Categoria, ID Centro de custo, ID Conta de recebimento, Documento, Vencimento, Valor original (R$), Desconto (R$), Juros (R$), Multa (R$), Cancelado?, Recorrente?, Periodicidade, Provisão?, Observações.
- Colunas calculadas: Valor atual (R$), Recebido (R$), Saldo (R$), Situação, Dias de atraso, Juros/multa estimados (R$), Grupo da categoria, Ano, Mês.
- Obrigatórios: ID Título, Data de emissão, Descrição, ID Categoria, Vencimento, Valor original (R$).

### FIN_RECEBIMENTOS — RECEBIMENTOS

Baixas de títulos a receber. Cada linha representa um recebimento (total ou parcial) vinculado a um ID_TITULO. Alimenta o fluxo de caixa, a conciliação e o DRE pelo regime de caixa.

- Capacidade: **1500** linhas de dados (linhas 5 a 1504); cabeçalho na linha 4.
- Campos de entrada: ID Recebimento, Data do recebimento, ID Título, ID Conta, Forma de pagamento, Valor recebido (R$), Conciliado?, Observação.
- Colunas calculadas: Título válido?.
- Obrigatórios: ID Recebimento, Data do recebimento, ID Título, ID Conta, Valor recebido (R$).

### FIN_PAGAR — CONTAS A PAGAR — PARCELAS DE COMPRAS

Parcelas a pagar geradas automaticamente pelas compras com situação Aprovada, Enviada ou Recebida. Cada compra gera até 12 parcelas mensais a partir do 1º vencimento. Os pagamentos são registrados em FIN_PAGAMENTOS.

- Capacidade: **6000** linhas de dados (linhas 5 a 6004); cabeçalho na linha 4.
- Colunas calculadas: ID Título, ID Compra, Parcela, ID Fornecedor, Fornecedor, ID Categoria, ID Centro de custo, Vencimento, Valor (R$), Pago (R$), Saldo (R$), Situação, Dias de atraso, Juros/multa estimados (R$), Origem.
- Observação: Tabela 100% calculada: 500 compras × 12 parcelas. Para pagar, lance em FIN_PAGAMENTOS usando o ID_TITULO (ex.: CMP-0001-01).

### FIN_PAGAR_AVULSO — CONTAS A PAGAR — TÍTULOS AVULSOS

Despesas, custos e investimentos não originados de compras de produtos (aluguel, energia, serviços, impostos, recorrências, provisões). Compras geram parcelas automáticas em FIN_PAGAR.

- Capacidade: **1000** linhas de dados (linhas 5 a 1004); cabeçalho na linha 4.
- Campos de entrada: ID Título, Data de emissão, ID Fornecedor, Descrição, ID Categoria, ID Centro de custo, ID Conta de pagamento, Documento, Vencimento, Valor original (R$), Desconto (R$), Juros (R$), Multa (R$), Cancelado?, Recorrente?, Periodicidade, Provisão?, Observações.
- Colunas calculadas: Fornecedor, Valor atual (R$), Pago (R$), Saldo (R$), Situação, Dias de atraso, Juros/multa estimados (R$), Grupo da categoria, Ano, Mês.
- Obrigatórios: ID Título, Data de emissão, Descrição, ID Categoria, Vencimento, Valor original (R$).

### FIN_PAGAMENTOS — PAGAMENTOS

Baixas de títulos a pagar. Cada linha representa um pagamento (total ou parcial) vinculado a um ID_TITULO. Alimenta fluxo de caixa, conciliação e DRE de caixa.

- Capacidade: **1500** linhas de dados (linhas 5 a 1504); cabeçalho na linha 4.
- Campos de entrada: ID Pagamento, Data do pagamento, ID Título, ID Conta, Forma de pagamento, Valor pago (R$), Conciliado?, Observação.
- Colunas calculadas: Título válido?.
- Obrigatórios: ID Pagamento, Data do pagamento, ID Título, ID Conta, Valor pago (R$).

### FIN_MOV_CAIXA — MOVIMENTOS DE CAIXA AVULSOS

Entradas e saídas de caixa não vinculadas a títulos (aportes, retiradas, tarifas, rendimentos, ajustes de caixa). Alimentam o saldo das contas e o fluxo de caixa; não entram no DRE de competência.

- Capacidade: **1000** linhas de dados (linhas 5 a 1004); cabeçalho na linha 4.
- Campos de entrada: ID Movimento, Data, ID Conta, Tipo, Descrição, ID Categoria, ID Centro de custo, Valor (R$), Documento, Conciliado?, Observações.
- Colunas calculadas: Efeito no caixa (R$), Ano, Mês.
- Obrigatórios: ID Movimento, Data, ID Conta, Tipo, Descrição, Valor (R$).

### FIN_TRANSFERENCIAS — TRANSFERÊNCIAS ENTRE CONTAS

Transferências internas entre contas. Saem da conta de origem e entram na conta de destino, sem alterar o saldo total consolidado.

- Capacidade: **300** linhas de dados (linhas 5 a 304); cabeçalho na linha 4.
- Campos de entrada: ID Transferência, Data, ID Conta origem, ID Conta destino, Valor (R$), Descrição, Conciliado?.
- Colunas calculadas: Contas diferentes?.
- Obrigatórios: ID Transferência, Data, ID Conta origem, ID Conta destino, Valor (R$).

### FIN_SALDOS_CONTAS — SALDOS POR CONTA

Saldo calculado de cada conta (espelha 00_CONTAS na mesma linha): saldo inicial + recebimentos + movimentos de caixa + transferências − pagamentos. O saldo disponível do dashboard é a soma desta coluna.

- Capacidade: **50** linhas de dados (linhas 5 a 54); cabeçalho na linha 4.
- Colunas calculadas: ID Conta, Nome da conta, Tipo, Saldo inicial (R$), Entradas (R$), Saídas (R$), Saldo calculado (R$), Pendente de conciliação (R$).
- Observação: Planilha calculada. Informe saldos iniciais em 00_CONTAS. Lançamentos sem conciliação aparecem na última coluna.

### FIN_ORCAMENTO — ORÇAMENTO EMPRESARIAL — PREVISTO X REALIZADO

Orçamento mensal por tipo (Receita/Despesa) e categoria. O realizado é calculado a partir dos pedidos faturados, receitas avulsas e despesas avulsas do grupo Despesa.

- Capacidade: **300** linhas de dados (linhas 5 a 304); cabeçalho na linha 4.
- Campos de entrada: ID Orçamento, Ano, Mês (1-12), Tipo, ID Categoria, Descrição, Valor orçado (R$), Observações.
- Colunas calculadas: Realizado (R$), Variação (R$), Atingimento.
- Obrigatórios: ID Orçamento, Ano, Mês (1-12), Tipo, Descrição, Valor orçado (R$).
- Observação: Para despesa, informe ID_CATEGORIA; o realizado soma FIN_PAGAR_AVULSO do grupo Despesa daquela categoria no mês (situação diferente de Cancelado).

### FIN_FLUXO — Fluxo de caixa mensal (customizada)

Entradas/saídas realizadas e valores em aberto por vencimento; saldos acumulados realizado e projetado; gráficos.

- Planilha calculada, sem entrada de dados (exceto filtros/período indicados na própria aba).

### FIN_FLUXO_DIARIO — Fluxo de caixa diário e semanal (customizada)

Detalhamento diário do mês selecionado e resumo semanal.

- Planilha calculada, sem entrada de dados (exceto filtros/período indicados na própria aba).

### FIN_DRE — DRE gerencial (customizada)

Receita bruta, deduções, custos, despesas, tributos estimados, resultado e margens por mês.

- Planilha calculada, sem entrada de dados (exceto filtros/período indicados na própria aba).

### REL_FINANCEIRO — Relatório financeiro (customizada)

Resumo de caixa do período, aging de recebíveis/pagáveis e evolução mensal.

- Planilha calculada, sem entrada de dados (exceto filtros/período indicados na própria aba).

## Módulo 08 — Serviços e Operações

### SRV_ORDENS — ORDENS DE SERVIÇO

Ordens de serviço e atendimentos: abertura, responsável, prazo, aprovação, horas e materiais apontados, receita, custo, resultado e margem.

- Capacidade: **500** linhas de dados (linhas 5 a 504); cabeçalho na linha 4.
- Campos de entrada: ID OS, Data de abertura, ID Cliente, Código do serviço, Descrição / solicitação, Responsável, Prioridade, Situação, Previsão de conclusão, Data de conclusão, Horas estimadas, Valor cobrado (R$), ID Centro de custo, Aprovação do cliente, Observações.
- Colunas calculadas: Horas apontadas, Custo total (R$), Resultado (R$), Margem, Dias de execução, Situação do prazo.
- Obrigatórios: ID OS, Data de abertura, ID Cliente, Descrição / solicitação, Situação.
- Observação: Aponte horas e materiais em SRV_APONTAMENTOS usando o ID_OS. O custo e a margem são calculados automaticamente.

### SRV_APONTAMENTOS — APONTAMENTOS DE SERVIÇOS

Horas trabalhadas, materiais utilizados e outros custos por ordem de serviço.

- Capacidade: **1500** linhas de dados (linhas 5 a 1504); cabeçalho na linha 4.
- Campos de entrada: ID Apontamento, Data, ID OS, Tipo, Descrição, Quantidade, Custo unitário (R$), Responsável, Observações.
- Colunas calculadas: Custo total (R$).
- Obrigatórios: ID Apontamento, Data, ID OS, Tipo, Descrição, Quantidade.

### PRJ_PROJETOS — PROJETOS

Projetos com orçamento, prazos, responsável e indicadores consolidados das tarefas (horas, custo, conclusão, atrasos e resultado estimado).

- Capacidade: **200** linhas de dados (linhas 5 a 204); cabeçalho na linha 4.
- Campos de entrada: ID Projeto, Nome do projeto, ID Cliente, Responsável, Data de início, Fim previsto, Fim real, Situação, Orçamento (R$), Observações.
- Colunas calculadas: Horas realizadas, Custo das tarefas (R$), Concluído, Resultado estimado (R$), Tarefas atrasadas, Dias restantes.
- Obrigatórios: ID Projeto, Nome do projeto, Situação.

### PRJ_TAREFAS — TAREFAS DE PROJETOS

Tarefas dos projetos e também base de produtividade por responsável (PES_COLABORADORES). O responsável deve usar o mesmo nome do colaborador.

- Capacidade: **600** linhas de dados (linhas 5 a 604); cabeçalho na linha 4.
- Campos de entrada: ID Tarefa, ID Projeto, Título, Responsável, Prioridade, Situação, Início, Prazo, Conclusão, Horas estimadas, Horas realizadas, Custo realizado (R$), Percentual concluído, Observações.
- Colunas calculadas: Atrasada?, Dias de atraso.
- Obrigatórios: ID Tarefa, ID Projeto, Título, Situação.

## Módulo 09 — Produção

### PRO_FICHAS — FICHAS TÉCNICAS (BOM)

Estrutura de materiais (ficha técnica) por produto acabado: componentes, quantidades, perdas e custo. Alimenta o custo planejado das ordens de produção.

- Capacidade: **1000** linhas de dados (linhas 5 a 1004); cabeçalho na linha 4.
- Campos de entrada: ID Ficha, Produto acabado, Componente / matéria-prima, Quantidade por unidade, Perda estimada (%), Unidade, Observações.
- Colunas calculadas: Custo unitário (R$), Custo do componente (R$).
- Obrigatórios: ID Ficha, Produto acabado, Componente / matéria-prima, Quantidade por unidade.

### PRO_ORDENS — ORDENS DE PRODUÇÃO

Ordens de produção com custo planejado pela ficha técnica, consumo real, mão de obra, outros custos, rendimento e variação. Ordens concluídas dão entrada do produto acabado em EST_SALDOS.

- Capacidade: **300** linhas de dados (linhas 5 a 304); cabeçalho na linha 4.
- Campos de entrada: ID Ordem de produção, Data de abertura, Produto acabado, Quantidade planejada, Quantidade produzida, Perdas (qtd), Situação, Previsão de conclusão, Data de conclusão, ID Depósito de entrada, Mão de obra (R$), Outros custos (R$), Observações.
- Colunas calculadas: Custo material planejado (R$), Custo material real (R$), Custo total (R$), Custo por unidade (R$), Rendimento, Variação de material (R$).
- Obrigatórios: ID Ordem de produção, Data de abertura, Produto acabado, Quantidade planejada, Situação.
- Observação: Registre os materiais efetivamente consumidos em PRO_CONSUMOS. A quantidade produzida entra no estoque quando a OP é marcada como Concluída.

### PRO_CONSUMOS — CONSUMOS DE PRODUÇÃO

Materiais efetivamente consumidos por ordem de produção. Reduzem o saldo dos componentes em EST_SALDOS e compõem o custo real da OP.

- Capacidade: **1500** linhas de dados (linhas 5 a 1504); cabeçalho na linha 4.
- Campos de entrada: ID Consumo, Data, ID Ordem de produção, Componente, Quantidade consumida, Custo unitário (R$), Observações.
- Colunas calculadas: Custo total (R$).
- Obrigatórios: ID Consumo, Data, ID Ordem de produção, Componente, Quantidade consumida, Custo unitário (R$).

## Módulo 10 — Marketing

### MKT_CAMPANHAS — CAMPANHAS DE MARKETING

Campanhas, canais, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS. Tudo calculado a partir do CRM e dos pedidos, sem integração online.

- Capacidade: **100** linhas de dados (linhas 5 a 104); cabeçalho na linha 4.
- Campos de entrada: ID Campanha, Nome da campanha, Canal, Início, Fim, Investimento (R$), Orçamento (R$), Situação, Responsável, Observações.
- Colunas calculadas: Leads gerados, Conversões, Taxa de conversão, Receita atribuída (R$), Custo por lead (R$), CAC (R$), ROI, ROAS, Orçamento.
- Obrigatórios: ID Campanha, Nome da campanha, Canal, Investimento (R$), Situação.

## Módulo 11 — Pessoas e Equipe

### PES_COLABORADORES — COLABORADORES E PRESTADORES

Controle gerencial de colaboradores, prestadores, departamentos, funções, custo mensal, horas, produtividade em tarefas, ausências e reembolsos. NÃO substitui folha de pagamento oficial nem sistema trabalhista legal.

- Capacidade: **200** linhas de dados (linhas 5 a 204); cabeçalho na linha 4.
- Campos de entrada: ID Colaborador, Nome, Tipo de vínculo, Departamento, Função, E-mail, Telefone, Data de admissão/início, Custo mensal (R$), Situação, Observações.
- Colunas calculadas: Horas registradas, Custo das horas (R$), Tarefas abertas, Tarefas concluídas, Taxa de conclusão, Dias de ausência, Reembolsos pendentes (R$).
- Obrigatórios: ID Colaborador, Nome, Tipo de vínculo, Situação.

### PES_HORAS — APONTAMENTO DE HORAS

Horas trabalhadas por colaborador/prestador, com projeto/OS opcional e custo estimado pela taxa horária derivada do custo mensal.

- Capacidade: **1500** linhas de dados (linhas 5 a 1504); cabeçalho na linha 4.
- Campos de entrada: ID Hora, Data, ID Colaborador, ID Projeto, ID OS, Tipo de hora, Horas, Descrição, Observações.
- Colunas calculadas: Custo/hora (R$), Custo total (R$).
- Obrigatórios: ID Hora, Data, ID Colaborador, Horas.

### PES_AUSENCIAS — AUSÊNCIAS

Registro gerencial de férias, faltas, atestados, licenças e folgas. Não substitui controles legais/trabalhistas oficiais.

- Capacidade: **500** linhas de dados (linhas 5 a 504); cabeçalho na linha 4.
- Campos de entrada: ID Ausência, ID Colaborador, Tipo, Início, Fim, Motivo, Observações.
- Colunas calculadas: Dias.
- Obrigatórios: ID Ausência, ID Colaborador, Tipo, Início, Fim.

### PES_REEMBOLSOS — REEMBOLSOS E ADIANTAMENTOS

Controle gerencial de reembolsos, adiantamentos e ajudas de custo, com situação e data de pagamento.

- Capacidade: **500** linhas de dados (linhas 5 a 504); cabeçalho na linha 4.
- Campos de entrada: ID Reembolso, Data, ID Colaborador, Tipo, Descrição, Valor (R$), Situação, Data do pagamento, Comprovante (caminho local), Observações.
- Obrigatórios: ID Reembolso, Data, ID Colaborador, Tipo, Descrição, Valor (R$), Situação.

## Módulo 12 — Documentos e Controle Administrativo

### DOC_DOCUMENTOS — GESTÃO DOCUMENTAL

Registro de contratos, propostas, comprovantes, certidões e documentos de clientes/fornecedores, com vencimentos, alertas e link local para o arquivo. Nenhum arquivo é enviado para a nuvem.

- Capacidade: **600** linhas de dados (linhas 5 a 604); cabeçalho na linha 4.
- Campos de entrada: ID Documento, Categoria, Título / descrição, Parte relacionada, ID Cliente, ID Fornecedor, Número do documento, Data de emissão, Validade / vencimento, Arquivo local (caminho), Responsável, Arquivado?, Observações.
- Colunas calculadas: Dias para vencer, Situação, Abrir arquivo.
- Obrigatórios: ID Documento, Categoria, Título / descrição.

## Módulo 13 — Controle Fiscal Gerencial

### FIS_DOCUMENTOS — DOCUMENTOS FISCAIS — CONTROLE GERENCIAL

Registro gerencial de NF-e, NFS-e, NFC-e, CT-e e outros documentos recebidos/emitidos, com tributos destacados e alíquota efetiva. O Korvetlia Suite NÃO emite documentos fiscais, NÃO transmite declarações e NÃO substitui a escrita fiscal oficial.

- Capacidade: **600** linhas de dados (linhas 5 a 604); cabeçalho na linha 4.
- Campos de entrada: ID Documento fiscal, Tipo, Número, Série, Chave de acesso, Data de emissão, ID Fornecedor, ID Cliente, ID Compra, CNPJ do emitente, Valor total (R$), Base de cálculo (R$), ICMS (R$), ISS (R$), PIS (R$), COFINS (R$), IRRF (R$), INSS (R$), Outros tributos (R$), Situação, Observações.
- Colunas calculadas: Total de tributos (R$), Alíquota efetiva.
- Obrigatórios: ID Documento fiscal, Tipo, Data de emissão, Valor total (R$), Situação.

### FIS_OBRIGACOES — OBRIGAÇÕES FISCAIS E GUIA DE CONTROLE

Controle gerencial de obrigações tributárias, vencimentos, estimativas, pagamentos e guias locais. Não gera guias oficiais nem transmite declarações; valores e parâmetros devem ser validados por profissional contábil.

- Capacidade: **300** linhas de dados (linhas 5 a 304); cabeçalho na linha 4.
- Campos de entrada: ID Obrigação, Tipo, Descrição, Regime tributário, Competência, Vencimento, Valor estimado (R$), Data do pagamento, Valor pago (R$), Guia (caminho local), Observações.
- Colunas calculadas: Dias para vencer, Situação, Abrir guia.
- Obrigatórios: ID Obrigação, Tipo, Descrição, Vencimento.

## Módulo 14 — Relatórios

### REL_VENDAS — Relatório de vendas (customizada)

Top 10 produtos e serviços por receita de itens no período; evolução mensal de vendas faturadas.

- Planilha calculada, com filtros na própria aba.

### REL_ESTOQUE — Relatório de estoque (customizada)

Posição consolidada, resumo ABC e top 15 produtos por valor imobilizado.

- Planilha calculada, com filtros na própria aba.

### REL_FINANCEIRO — Relatório financeiro (customizada)

Resumo de caixa do período, aging de recebíveis/pagáveis e evolução mensal.

- Planilha calculada, com filtros na própria aba.

### REL_CLIENTES — Relatório de clientes (customizada)

Top 15 clientes por receita líquida no período e base por cliente.

- Planilha calculada, com filtros na própria aba.

## Módulo 15 — Central de Calculadoras

**Funcionalidades:** 45 calculadoras independentes organizadas em 4 categorias (Comercial e precificação — 14; Financeiras — 16; Estoque — 10; Tributárias e empresariais — 5), cada uma com dados de entrada, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas.

| Código | Calculadora | Categoria | Aba |
|---|---|---|---|
| C01 | Markup | Comercial e precificação | `C01_MARKUP` |
| C02 | Margem de contribuição | Comercial e precificação | `C02_MARGEM_CONTRIB` |
| C03 | Margem bruta | Comercial e precificação | `C03_MARGEM_BRUTA` |
| C04 | Margem líquida estimada | Comercial e precificação | `C04_MARGEM_LIQUIDA` |
| C05 | Formação de preço por dentro | Comercial e precificação | `C05_FORMACAO_PRECO` |
| C06 | Preço mínimo | Comercial e precificação | `C06_PRECO_MINIMO` |
| C07 | Preço de venda sugerido (com frete) | Comercial e precificação | `C07_PRECO_SUGERIDO` |
| C08 | Descontos e impacto no lucro | Comercial e precificação | `C08_DESCONTOS` |
| C09 | Acréscimos e juros | Comercial e precificação | `C09_ACRESCIMOS` |
| C10 | Comissões | Comercial e precificação | `C10_COMISSOES` |
| C11 | Taxas de meios de pagamento | Comercial e precificação | `C11_TAXAS_PAGTO` |
| C12 | Comparação de preços de fornecedores | Comercial e precificação | `C12_COMPARA_PRECOS` |
| C13 | Rentabilidade por produto | Comercial e precificação | `C13_RENT_PRODUTO` |
| C14 | Rentabilidade por serviço | Comercial e precificação | `C14_RENT_SERVICO` |
| F01 | Juros simples | Financeiras | `F01_JUROS_SIMPLES` |
| F02 | Juros compostos | Financeiras | `F02_JUROS_COMPOSTOS` |
| F03 | Desconto simples | Financeiras | `F03_DESCONTO_SIMPLES` |
| F04 | Parcelamentos | Financeiras | `F04_PARCELAMENTOS` |
| F05 | Financiamentos | Financeiras | `F05_FINANCIAMENTOS` |
| F06 | Valor presente | Financeiras | `F06_VALOR_PRESENTE` |
| F07 | Valor futuro | Financeiras | `F07_VALOR_FUTURO` |
| F08 | Rentabilidade | Financeiras | `F08_RENTABILIDADE` |
| F09 | ROI — Retorno sobre investimento | Financeiras | `F09_ROI` |
| F10 | Payback | Financeiras | `F10_PAYBACK` |
| F11 | Fluxo de caixa projetado | Financeiras | `F11_FLUXO_PROJETADO` |
| F12 | Capital de giro | Financeiras | `F12_CAPITAL_GIRO` |
| F13 | Necessidade de capital de giro | Financeiras | `F13_NECESSIDADE_CAPITAL` |
| F14 | Ponto de equilíbrio | Financeiras | `F14_PONTO_EQUILIBRIO` |
| F15 | Acompanhamento orçamentário | Financeiras | `F15_ORCAMENTO` |
| F16 | Comparação de cenários | Financeiras | `F16_CENARIOS` |
| E01 | Custo médio ponderado | Estoque | `E01_CUSTO_MEDIO` |
| E02 | Giro de estoque | Estoque | `E02_GIRO_ESTOQUE` |
| E03 | Estoque mínimo | Estoque | `E03_ESTOQUE_MINIMO` |
| E04 | Estoque máximo | Estoque | `E04_ESTOQUE_MAXIMO` |
| E05 | Ponto de reposição | Estoque | `E05_PONTO_REPOSICAO` |
| E06 | Estoque de segurança | Estoque | `E06_ESTOQUE_SEGURANCA` |
| E07 | Classificação ABC (item) | Estoque | `E07_CLASSIFICACAO_ABC` |
| E08 | Cobertura de estoque | Estoque | `E08_COBERTURA_ESTOQUE` |
| E09 | Valor imobilizado em estoque | Estoque | `E09_VALOR_IMOBILIZADO` |
| E10 | Rentabilidade do estoque | Estoque | `E10_RENT_ESTOQUE` |
| T01 | Simulação de tributos configuráveis | Tributárias e empresariais | `T01_SIMULACAO_TRIBUTOS` |
| T02 | Comparação de cenários tributários | Tributárias e empresariais | `T02_CENARIOS_TRIBUTARIOS` |
| T03 | Simulação de custos | Tributárias e empresariais | `T03_SIMULACAO_CUSTOS` |
| T04 | Simulação de despesas | Tributárias e empresariais | `T04_SIMULACAO_DESPESAS` |
| T05 | Formação de orçamento empresarial | Tributárias e empresariais | `T05_ORCAMENTO_EMPRESARIAL` |

## Módulo 16 — Interface, Intercâmbio, Mobile e Licença

### IMP_EXPORT — Central de intercâmbio e backup (customizada)

Formatos, modelos CSV, comandos da CLI, política de importação e backup.

- Planilha calculada, com filtros na própria aba.

### LICENCA — Licença e ativação UOL (customizada)

Painel de licenciamento, instruções, diagnóstico e limites offline.

- Planilha calculada, com filtros na própria aba.

### MOB_PAINEL — Mobile — painel essencial (customizada)

Indicadores essenciais em coluna única para telas pequenas.

- Planilha calculada, com filtros na própria aba.

### MOB_FINANCEIRO — Mobile — financeiro (customizada)

Entradas, saídas, resultado de caixa, vencidos e saldo.

- Planilha calculada, com filtros na própria aba.

### MOB_COMERCIAL — Mobile — comercial e CRM (customizada)

Vendas, pedidos, orçamentos, conversão, leads e clientes.

- Planilha calculada, com filtros na própria aba.

## Recursos transversais
- **Navegação:** 00_INICIO (capa com logotipo, KPIs e 27 atalhos), 00_AJUDA (guia), links '◀ Início' em todas as abas e hyperlinks internos.
- **Importação/exportação/backup:** IMP_EXPORT + CLI `interfaces/intercambio.py` (CSV UTF-8, XLSX, ODS via LibreOffice, PDF, JSON; backup ZIP com manifesto e SHA-256; restauração verificada).
- **Mobile:** MOB_PAINEL, MOB_FINANCEIRO e MOB_COMERCIAL (colunas estreitas, cartões empilhados, filtros de período).
- **Licenciamento:** LICENCA + UOL Agent no desktop + adaptadores Excel/LibreOffice; limites documentados.
- **Privacidade:** sem macros obrigatórias, sem telemetria, sem links externos obrigatórios, sem chamadas de rede.
