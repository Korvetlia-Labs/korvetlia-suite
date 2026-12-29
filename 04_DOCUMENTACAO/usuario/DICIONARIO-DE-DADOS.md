# DICIONÁRIO DE DADOS — KORVETLIA SUITE
> Gerado automaticamente a partir de `01_PRODUCAO/KORVETLIA_SUITE/data_model/schema.json` na versão 1.0.0.
Convenções: linha 4 = cabeçalho; dados a partir da linha 5; colunas `input`/`config` são editáveis; colunas `formula` são calculadas e protegidas. Capacidade = quantidade de linhas de dados pré-dimensionadas. Consulte também `FORMULAS-E-CALCULADORAS.md`.
## Resumo de capacidades
| Planilha | Título | Categoria | Linhas | Faixa de dados | Descrição |
|---|---|---|---:|---|---|
| `00_CONFIG` | CONFIGURAÇÕES DO SISTEMA | config | 32 | 5–36 | Parâmetros globais do Korvetlia Suite. Centralize aqui os percentuais e limites usados nos cálculos gerenciais. |
| `00_EMPRESAS` | EMPRESAS | config | 50 | 5–54 | Cadastro das empresas do grupo. Cada registro recebe um ID único e separa os lançamentos por empresa. |
| `00_FILIAIS` | FILIAIS | config | 50 | 5–54 | Filiais, unidades e pontos de operação vinculados às empresas. |
| `00_CENTROS_CUSTO` | CENTROS DE CUSTO | config | 100 | 5–104 | Centros de custo para rateio gerencial de despesas, compras, pedidos e serviços. |
| `00_CATEGORIAS` | CATEGORIAS FINANCEIRAS | config | 100 | 5–104 | Plano de categorias financeiras. O grupo define como o lançamento entra no DRE gerencial e no orçamento. |
| `00_CONTAS` | CONTAS DE CAIXA E BANCOS | config | 50 | 5–54 | Contas financeiras usadas em recebimentos, pagamentos, movimentos de caixa e transferências. O saldo calculado fica em FIN_SALDOS_CONTAS. |
| `00_FORMAS_PAGTO` | FORMAS DE PAGAMENTO | config | 30 | 5–34 | Formas de pagamento brasileiras (Pix, boleto, cartão, transferência, dinheiro etc.) com taxas e prazos configuráveis. |
| `00_TABELAS` | TABELAS AUXILIARES | config | 27 | 5–31 | Listas de opções usadas nas validações. Edite com moderação: os nomes alimentam os menus suspensos e indicadores. |
| `CRM_PIPELINE` | PIPELINE COMERCIAL — ESTÁGIOS E FUNIL | crm | 12 | 5–16 | Estágios do pipeline (personalizáveis nas linhas em branco), probabilidades e totais do funil por estágio. As probabilidades alimentam o valor ponderado dos leads. |
| `CRM_LEADS` | CRM — LEADS | crm | 1000 | 5–1004 | Cadastro de leads e oportunidades. Cada linha é um lead; estágio alimenta o pipeline e as probabilidades ponderam o valor potencial. |
| `CRM_CLIENTES` | CRM — CLIENTES | crm | 1000 | 5–1004 | Cadastro único de clientes (pessoas físicas e jurídicas). Histórico de compras, ticket médio, última compra e relacionamento são calculados a partir dos pedidos. |
| `CRM_ATIVIDADES` | CRM — ATIVIDADES E FOLLOW-UPS | crm | 1200 | 5–1204 | Tarefas, reuniões, retornos, ligações e e-mails. Atividades com prazo vencido e não concluídas são sinalizadas como atrasadas. |
| `VEN_PRODUTOS` | PRODUTOS E SKUs | vendas | 600 | 5–604 | Catálogo de produtos. Preço, custo, margem, markup e custo médio alimentam vendas, estoque, compras e calculadoras. O saldo físico consolidado fica em EST_SALDOS. |
| `VEN_SERVICOS` | SERVIÇOS | vendas | 300 | 5–304 | Catálogo de serviços com preço base, custo, margem, markup e duração estimada. Usado em pedidos, ordens de serviço e calculadoras. |
| `VEN_ORCAMENTOS` | ORÇAMENTOS E PROPOSTAS | vendas | 600 | 5–604 | Orçamentos e propostas comerciais. A conversão em pedido é registrada em ID_PEDIDO_GERADO; os dashboards calculam taxa de conversão e valor ponderado. |
| `VEN_PEDIDOS` | PEDIDOS DE VENDA — CABEÇALHO | vendas | 500 | 5–504 | Cabeçalho dos pedidos. Os valores são calculados a partir de VEN_ITENS. Pedidos faturados/entregues geram parcelas em FIN_RECEBER e saída de estoque; itens de serviço não movimentam estoque. |
| `VEN_ITENS` | PEDIDOS DE VENDA — ITENS | vendas | 1500 | 5–1504 | Itens dos pedidos. Produtos baixam estoque (quando o pedido está faturado/entregue); serviços não movimentam estoque. Custo, lucro e margem são calculados por item. |
| `VEN_METAS` | METAS COMERCIAIS | vendas | 120 | 5–124 | Metas mensais por vendedor. O realizado é calculado automaticamente a partir dos pedidos faturados/entregues. |
| `COM_FORNECEDORES` | FORNECEDORES | compras | 300 | 5–304 | Cadastro de fornecedores com histórico de compras, última compra e prazo médio de entrega calculados a partir de COM_COMPRAS. |
| `COM_COTACOES` | COTAÇÕES DE COMPRA | compras | 1000 | 5–1004 | Cotações de fornecedores para comparação de preços, prazos e condições por produto. A aprovação pode originar uma compra em COM_COMPRAS. |
| `COM_COMPRAS` | COMPRAS E ORDENS DE COMPRA | compras | 500 | 5–504 | Compras e ordens de compra (uma linha por compra de produto). Compras recebidas alimentam estoque e custo médio; compras aprovadas/enviadas/recebidas geram parcelas automáticas em FIN_PAGAR. |
| `EST_DEPOSITOS` | DEPÓSITOS E ARMAZÉNS | estoque | 50 | 5–54 | Cadastro de depósitos, lojas, armazéns e locais de estocagem. O saldo consolidado por produto fica em EST_SALDOS; os movimentos registram o depósito de origem/destino. |
| `EST_MOVIMENTOS` | MOVIMENTOS MANUAIS DE ESTOQUE | estoque | 1000 | 5–1004 | Movimentos manuais: saldo inicial, entradas avulsas, saídas, ajustes, devoluções, perdas e transferências. Compras recebidas e vendas faturadas entram automaticamente em EST_SALDOS, sem precisar de lançamento manual. |
| `EST_INVENTARIO` | INVENTÁRIO FÍSICO | estoque | 500 | 5–504 | Contagem física e apuração de diferenças. Após contar, registre o ajuste em EST_MOVIMENTOS (Ajuste positivo ou Ajuste negativo) com a diferença apurada e marque o inventário como 'Ajustado'. |
| `EST_SALDOS` | SALDOS E CLASSIFICAÇÃO ABC DO ESTOQUE | estoque | 600 | 5–604 | Visão calculada do estoque por produto (espelha VEN_PRODUTOS na mesma linha). Combina compras recebidas, vendas faturadas, produção, consumo, movimentos manuais, custo médio, ponto de reposição, cobertura, giro e classificação ABC. |
| `FIN_RECEBER` | CONTAS A RECEBER — PARCELAS DE VENDAS | financeiro | 6000 | 5–6004 | Parcelas a receber geradas automaticamente pelos pedidos com situação Faturado ou Entregue. Cada pedido gera até 12 parcelas (conforme o campo PARCELAS) com vencimentos mensais a partir do 1º vencimento. Os recebimentos são registrados em FIN_RECEBIMENTOS. |
| `FIN_RECEBER_AVULSO` | CONTAS A RECEBER — TÍTULOS AVULSOS | financeiro | 500 | 5–504 | Receitas não originadas de pedidos de venda (aluguéis, juros, reembolsos, outras receitas). Títulos de venda são gerados automaticamente em FIN_RECEBER. |
| `FIN_RECEBIMENTOS` | RECEBIMENTOS | financeiro | 1500 | 5–1504 | Baixas de títulos a receber. Cada linha representa um recebimento (total ou parcial) vinculado a um ID_TITULO. Alimenta o fluxo de caixa, a conciliação e o DRE pelo regime de caixa. |
| `FIN_PAGAR` | CONTAS A PAGAR — PARCELAS DE COMPRAS | financeiro | 6000 | 5–6004 | Parcelas a pagar geradas automaticamente pelas compras com situação Aprovada, Enviada ou Recebida. Cada compra gera até 12 parcelas mensais a partir do 1º vencimento. Os pagamentos são registrados em FIN_PAGAMENTOS. |
| `FIN_PAGAR_AVULSO` | CONTAS A PAGAR — TÍTULOS AVULSOS | financeiro | 1000 | 5–1004 | Despesas, custos e investimentos não originados de compras de produtos (aluguel, energia, serviços, impostos, recorrências, provisões). Compras geram parcelas automáticas em FIN_PAGAR. |
| `FIN_PAGAMENTOS` | PAGAMENTOS | financeiro | 1500 | 5–1504 | Baixas de títulos a pagar. Cada linha representa um pagamento (total ou parcial) vinculado a um ID_TITULO. Alimenta fluxo de caixa, conciliação e DRE de caixa. |
| `FIN_MOV_CAIXA` | MOVIMENTOS DE CAIXA AVULSOS | financeiro | 1000 | 5–1004 | Entradas e saídas de caixa não vinculadas a títulos (aportes, retiradas, tarifas, rendimentos, ajustes de caixa). Alimentam o saldo das contas e o fluxo de caixa; não entram no DRE de competência. |
| `FIN_TRANSFERENCIAS` | TRANSFERÊNCIAS ENTRE CONTAS | financeiro | 300 | 5–304 | Transferências internas entre contas. Saem da conta de origem e entram na conta de destino, sem alterar o saldo total consolidado. |
| `FIN_SALDOS_CONTAS` | SALDOS POR CONTA | financeiro | 50 | 5–54 | Saldo calculado de cada conta (espelha 00_CONTAS na mesma linha): saldo inicial + recebimentos + movimentos de caixa + transferências − pagamentos. O saldo disponível do dashboard é a soma desta coluna. |
| `FIN_ORCAMENTO` | ORÇAMENTO EMPRESARIAL — PREVISTO X REALIZADO | financeiro | 300 | 5–304 | Orçamento mensal por tipo (Receita/Despesa) e categoria. O realizado é calculado a partir dos pedidos faturados, receitas avulsas e despesas avulsas do grupo Despesa. |
| `SRV_ORDENS` | ORDENS DE SERVIÇO | operacoes | 500 | 5–504 | Ordens de serviço e atendimentos: abertura, responsável, prazo, aprovação, horas e materiais apontados, receita, custo, resultado e margem. |
| `SRV_APONTAMENTOS` | APONTAMENTOS DE SERVIÇOS | operacoes | 1500 | 5–1504 | Horas trabalhadas, materiais utilizados e outros custos por ordem de serviço. |
| `PRJ_PROJETOS` | PROJETOS | operacoes | 200 | 5–204 | Projetos com orçamento, prazos, responsável e indicadores consolidados das tarefas (horas, custo, conclusão, atrasos e resultado estimado). |
| `PRJ_TAREFAS` | TAREFAS DE PROJETOS | operacoes | 600 | 5–604 | Tarefas dos projetos e também base de produtividade por responsável (PES_COLABORADORES). O responsável deve usar o mesmo nome do colaborador. |
| `PRO_FICHAS` | FICHAS TÉCNICAS (BOM) | producao | 1000 | 5–1004 | Estrutura de materiais (ficha técnica) por produto acabado: componentes, quantidades, perdas e custo. Alimenta o custo planejado das ordens de produção. |
| `PRO_ORDENS` | ORDENS DE PRODUÇÃO | producao | 300 | 5–304 | Ordens de produção com custo planejado pela ficha técnica, consumo real, mão de obra, outros custos, rendimento e variação. Ordens concluídas dão entrada do produto acabado em EST_SALDOS. |
| `PRO_CONSUMOS` | CONSUMOS DE PRODUÇÃO | producao | 1500 | 5–1504 | Materiais efetivamente consumidos por ordem de produção. Reduzem o saldo dos componentes em EST_SALDOS e compõem o custo real da OP. |
| `MKT_CAMPANHAS` | CAMPANHAS DE MARKETING | marketing | 100 | 5–104 | Campanhas, canais, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS. Tudo calculado a partir do CRM e dos pedidos, sem integração online. |
| `PES_COLABORADORES` | COLABORADORES E PRESTADORES | pessoas | 200 | 5–204 | Controle gerencial de colaboradores, prestadores, departamentos, funções, custo mensal, horas, produtividade em tarefas, ausências e reembolsos. NÃO substitui folha de pagamento oficial nem sistema trabalhista legal. |
| `PES_HORAS` | APONTAMENTO DE HORAS | pessoas | 1500 | 5–1504 | Horas trabalhadas por colaborador/prestador, com projeto/OS opcional e custo estimado pela taxa horária derivada do custo mensal. |
| `PES_AUSENCIAS` | AUSÊNCIAS | pessoas | 500 | 5–504 | Registro gerencial de férias, faltas, atestados, licenças e folgas. Não substitui controles legais/trabalhistas oficiais. |
| `PES_REEMBOLSOS` | REEMBOLSOS E ADIANTAMENTOS | pessoas | 500 | 5–504 | Controle gerencial de reembolsos, adiantamentos e ajudas de custo, com situação e data de pagamento. |
| `DOC_DOCUMENTOS` | GESTÃO DOCUMENTAL | documentos | 600 | 5–604 | Registro de contratos, propostas, comprovantes, certidões e documentos de clientes/fornecedores, com vencimentos, alertas e link local para o arquivo. Nenhum arquivo é enviado para a nuvem. |
| `FIS_DOCUMENTOS` | DOCUMENTOS FISCAIS — CONTROLE GERENCIAL | fiscal | 600 | 5–604 | Registro gerencial de NF-e, NFS-e, NFC-e, CT-e e outros documentos recebidos/emitidos, com tributos destacados e alíquota efetiva. O Korvetlia Suite NÃO emite documentos fiscais, NÃO transmite declarações e NÃO substitui a escrita fiscal oficial. |
| `FIS_OBRIGACOES` | OBRIGAÇÕES FISCAIS E GUIA DE CONTROLE | fiscal | 300 | 5–304 | Controle gerencial de obrigações tributárias, vencimentos, estimativas, pagamentos e guias locais. Não gera guias oficiais nem transmite declarações; valores e parâmetros devem ser validados por profissional contábil. |

## Colunas por planilha

### 00_CONFIG — CONFIGURAÇÕES DO SISTEMA

**Objetivo:** Parâmetros globais do Korvetlia Suite. Centralize aqui os percentuais e limites usados nos cálculos gerenciais.

**Observações:** Células de valor são editáveis. Fórmulas usam nomes definidos (ex.: CFG_JUROS_MORA).

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `CHAVE` | Parâmetro | info | text |  | Chave técnica do parâmetro (não alterar). |  |  |
| `VALOR` | Valor | config | text |  | Valor configurável do parâmetro. |  |  |
| `UNIDADE` | Unidade | info | text |  | Unidade do parâmetro. |  |  |
| `DESCRICAO` | Descrição | info | text |  | Explicação do parâmetro e impacto. |  |  |
| `OBS` | Observação | info | text |  | Campo informativo. |  |  |

### 00_EMPRESAS — EMPRESAS

**Objetivo:** Cadastro das empresas do grupo. Cada registro recebe um ID único e separa os lançamentos por empresa.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_EMPRESA` | ID Empresa | input | text | Sim | Identificador único da empresa (ex.: EMP-001). Não use o número da linha. | EMP-001 |  |
| `RAZAO_SOCIAL` | Razão social | input | geral | Sim | Razão social completa. | Empresa Exemplo Ltda. |  |
| `NOME_FANTASIA` | Nome fantasia | input | geral |  | Nome comercial. | Exemplo Comércio |  |
| `CNPJ` | CNPJ (somente números) | input | text |  | 14 dígitos, sem pontuação. A coluna ao lado valida os dígitos verificadores. | 11222333000181 |  |
| `CNPJ_VALIDO` | CNPJ válido? | formula | text |  | Validação automática dos dígitos verificadores do CNPJ. |  |  |
| `INSCRICAO_ESTADUAL` | Inscrição estadual | input | text |  | IE ou ISENTO. |  |  |
| `INSCRICAO_MUNICIPAL` | Inscrição municipal | input | text |  | IM, quando aplicável. |  |  |
| `CNAE` | CNAE | input | text |  | Código CNAE principal. |  |  |
| `LOGRADOURO` | Logradouro | input | geral |  | Rua, avenida etc. |  |  |
| `NUMERO` | Número | input | geral |  | Número do endereço. |  |  |
| `COMPLEMENTO` | Complemento | input | geral |  | Sala, andar, bloco. |  |  |
| `BAIRRO` | Bairro | input | geral |  | Bairro. |  |  |
| `CEP` | CEP (somente números) | input | text |  | 8 dígitos, sem hífen. |  |  |
| `MUNICIPIO` | Município | input | geral |  | Cidade. |  |  |
| `UF` | UF | input | text |  | Unidade federativa. |  |  |
| `TELEFONE` | Telefone | input | text |  | Telefone com DDD. |  |  |
| `EMAIL` | E-mail | input | geral |  | E-mail de contato. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pelo cadastro. |  |  |
| `REGIME_TRIBUTARIO` | Regime tributário | input | text |  | Regime tributário da empresa. |  |  |
| `DATA_INICIO` | Início de atividades | input | date |  | Data de início das atividades. |  |  |
| `ATIVIDADE_PRINCIPAL` | Atividade principal | input | geral |  | Descrição da atividade econômica. |  |  |
| `LOGOTIPO` | Logotipo (caminho local) | input | geral |  | Caminho local opcional para o logotipo da empresa. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### 00_FILIAIS — FILIAIS

**Objetivo:** Filiais, unidades e pontos de operação vinculados às empresas.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_FILIAL` | ID Filial | input | text | Sim | Identificador único da filial. | FIL-001 |  |
| `ID_EMPRESA` | ID Empresa | input | text | Sim | Empresa à qual a filial pertence. |  | 00_EMPRESAS.ID_EMPRESA |
| `NOME` | Nome da filial | input | geral | Sim | Nome da filial/unidade. |  |  |
| `CNPJ` | CNPJ (somente números) | input | text |  | CNPJ da filial, se houver. |  |  |
| `MUNICIPIO` | Município | input | geral |  | Cidade da filial. |  |  |
| `UF` | UF | input | text |  | Estado da filial. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pela filial. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### 00_CENTROS_CUSTO — CENTROS DE CUSTO

**Objetivo:** Centros de custo para rateio gerencial de despesas, compras, pedidos e serviços.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_CENTRO_CUSTO` | ID Centro de custo | input | text | Sim | Identificador único do centro de custo. | CC-001 |  |
| `NOME` | Nome | input | geral | Sim | Nome do centro de custo. |  |  |
| `ID_EMPRESA` | ID Empresa | input | text |  | Empresa relacionada (opcional). |  | 00_EMPRESAS.ID_EMPRESA |
| `RESPONSAVEL` | Responsável | input | geral |  | Gestor responsável. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### 00_CATEGORIAS — CATEGORIAS FINANCEIRAS

**Objetivo:** Plano de categorias financeiras. O grupo define como o lançamento entra no DRE gerencial e no orçamento.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_CATEGORIA` | ID Categoria | input | text | Sim | Identificador único da categoria. | CAT-001 |  |
| `NOME` | Nome | input | geral | Sim | Nome da categoria financeira. |  |  |
| `GRUPO` | Grupo financeiro | input | text | Sim | Grupo usado no DRE e orçamento (Receita, Custo, Despesa, Investimento, Outro). |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### 00_CONTAS — CONTAS DE CAIXA E BANCOS

**Objetivo:** Contas financeiras usadas em recebimentos, pagamentos, movimentos de caixa e transferências. O saldo calculado fica em FIN_SALDOS_CONTAS.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_CONTA` | ID Conta | input | text | Sim | Identificador único da conta. | CX-001 |  |
| `NOME` | Nome da conta | input | geral | Sim | Nome da conta de caixa/banco. |  |  |
| `TIPO` | Tipo | input | text | Sim | Tipo da conta. |  |  |
| `BANCO` | Banco | input | geral |  | Instituição financeira. |  |  |
| `AGENCIA` | Agência | input | text |  | Agência. |  |  |
| `NUMERO_CONTA` | Número da conta | input | text |  | Número da conta. |  |  |
| `SALDO_INICIAL` | Saldo inicial | input | money |  | Saldo inicial na data informada. |  |  |
| `DATA_SALDO_INICIAL` | Data do saldo inicial | input | date |  | Data de referência do saldo inicial. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação da conta. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### 00_FORMAS_PAGTO — FORMAS DE PAGAMENTO

**Objetivo:** Formas de pagamento brasileiras (Pix, boleto, cartão, transferência, dinheiro etc.) com taxas e prazos configuráveis.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_FORMA` | ID Forma | input | text | Sim | Identificador único da forma de pagamento. | FP-001 |  |
| `NOME` | Nome | input | geral | Sim | Nome exibido da forma de pagamento. |  |  |
| `TIPO` | Tipo | input | text | Sim | Tipo padronizado. |  |  |
| `TAXA_PERCENTUAL` | Taxa (%) | input | pct |  | Taxa percentual estimada. |  |  |
| `TAXA_FIXA` | Taxa fixa (R$) | input | money |  | Tarifa fixa estimada por transação. |  |  |
| `PRAZO_DIAS` | Prazo (dias) | input | int |  | Prazo de liquidação em dias. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### 00_TABELAS — TABELAS AUXILIARES

**Objetivo:** Listas de opções usadas nas validações. Edite com moderação: os nomes alimentam os menus suspensos e indicadores.

**Observações:** Cada coluna é uma lista independente. Não renomeie os cabeçalhos.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `SIM_NAO` | Sim / Não | input | @ |  | Respostas binárias. |  |  |
| `UF` | UF | input | @ |  | Unidades federativas do Brasil. |  |  |
| `SITUACAO_CADASTRO` | Situação do cadastro | input | @ |  | Situação de cadastros. |  |  |
| `PRIORIDADE` | Prioridade | input | @ |  | Prioridade de atividades, tarefas e OS. |  |  |
| `ORIGEM_LEAD` | Origem do lead | input | @ |  | Canal de origem. |  |  |
| `SEGMENTO` | Segmento | input | @ |  | Segmento econômico. |  |  |
| `ESTAGIO_PIPELINE` | Estágio do pipeline | input | @ |  | Etapas do funil comercial. |  |  |
| `STATUS_LEAD` | Situação do lead | input | @ |  | Situação do lead. |  |  |
| `TIPO_PESSOA` | Tipo de pessoa | input | @ |  | Natureza do cliente/fornecedor. |  |  |
| `CLASSIFICACAO_CLIENTE` | Classificação do cliente | input | @ |  | Classificação gerencial (A = prioritário). |  |  |
| `TIPO_ITEM` | Tipo de item | input | @ |  | Diferencia produto de serviço nos pedidos. |  |  |
| `UNIDADE` | Unidade | input | @ |  | Unidade de medida. |  |  |
| `STATUS_ORCAMENTO` | Situação do orçamento | input | @ |  | Ciclo do orçamento. |  |  |
| `STATUS_PEDIDO` | Situação do pedido | input | @ |  | Ciclo do pedido. |  |  |
| `CONDICAO_PAGAMENTO` | Condição de pagamento | input | @ |  | Condição comercial. |  |  |
| `FORMA_PAGAMENTO` | Forma de pagamento | input | @ |  | Meio de pagamento/recebimento. |  |  |
| `TIPO_CONTA` | Tipo de conta | input | @ |  | Tipo de conta financeira. |  |  |
| `GRUPO_FINANCEIRO` | Grupo financeiro | input | @ |  | Grupo para DRE e orçamento. |  |  |
| `STATUS_COMPRA` | Situação da compra | input | @ |  | Ciclo da compra. |  |  |
| `STATUS_COTACAO` | Situação da cotação | input | @ |  | Ciclo da cotação. |  |  |
| `TIPO_MOV_ESTOQUE` | Tipo de movimento | input | @ |  | Natureza do movimento manual de estoque. |  |  |
| `TIPO_DEPOSITO` | Tipo de depósito | input | @ |  | Tipo de local de estocagem. |  |  |
| `STATUS_INVENTARIO` | Situação do inventário | input | @ |  | Ciclo do inventário. |  |  |
| `STATUS_OS` | Situação da OS | input | @ |  | Ciclo da ordem de serviço. |  |  |
| `TIPO_APONTAMENTO` | Tipo de apontamento | input | @ |  | Natureza do apontamento de serviço. |  |  |
| `STATUS_PROJETO` | Situação do projeto | input | @ |  | Ciclo do projeto. |  |  |
| `STATUS_TAREFA` | Situação da tarefa | input | @ |  | Ciclo da tarefa. |  |  |
| `TIPO_PRODUTO` | Tipo de produto | input | @ |  | Classificação do produto. |  |  |
| `STATUS_OP` | Situação da ordem de produção | input | @ |  | Ciclo da ordem de produção. |  |  |
| `CANAL_MKT` | Canal de marketing | input | @ |  | Canal da campanha. |  |  |
| `STATUS_CAMPANHA` | Situação da campanha | input | @ |  | Ciclo da campanha. |  |  |
| `TIPO_PESSOA_EQUIPE` | Tipo de pessoa (equipe) | input | @ |  | Vínculo gerencial (não substitui folha oficial). |  |  |
| `TIPO_HORA` | Tipo de hora | input | @ |  | Natureza do apontamento de horas. |  |  |
| `TIPO_AUSENCIA` | Tipo de ausência | input | @ |  | Natureza da ausência. |  |  |
| `TIPO_REEMBOLSO` | Tipo de reembolso | input | @ |  | Natureza do reembolso/adiantamento. |  |  |
| `STATUS_REEMBOLSO` | Situação do reembolso | input | @ |  | Ciclo do reembolso. |  |  |
| `CATEGORIA_DOC` | Categoria documental | input | @ |  | Categoria do documento. |  |  |
| `TIPO_DOC_FISCAL` | Tipo de documento fiscal | input | @ |  | Espécie de documento fiscal (referência). |  |  |
| `TIPO_OBRIGACAO` | Tipo de obrigação | input | @ |  | Obrigação tributária/gerencial. |  |  |
| `REGIME_TRIBUTARIO` | Regime tributário | input | @ |  | Regime tributário da empresa. |  |  |
| `TIPO_ATIVIDADE` | Tipo de atividade | input | @ |  | Tipo de atividade de CRM. |  |  |
| `STATUS_ATIVIDADE` | Situação da atividade | input | @ |  | Ciclo da atividade. |  |  |
| `TIPO_LANCAMENTO` | Tipo de lançamento | input | @ |  | Fluxo de caixa manual. |  |  |
| `PERIODICIDADE` | Periodicidade | input | @ |  | Periodicidade de recorrências. |  |  |
| `STATUS_DOC_FISCAL` | Situação do documento fiscal | input | @ |  | Situação do documento fiscal de referência. |  |  |
| `TIPO_ORCAMENTO` | Tipo de orçamento | input | @ |  | Classificação da linha de orçamento empresarial. |  |  |

### CRM_PIPELINE — PIPELINE COMERCIAL — ESTÁGIOS E FUNIL

**Objetivo:** Estágios do pipeline (personalizáveis nas linhas em branco), probabilidades e totais do funil por estágio. As probabilidades alimentam o valor ponderado dos leads.

**Observações:** Altere probabilidades conforme a realidade comercial. O estágio 'Ganho' deve ter 100% e 'Perdido' 0%.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ESTAGIO` | Estágio | input | text | Sim | Nome do estágio do pipeline. Pode personalizar até 12 estágios nesta tabela. |  |  |
| `PROBABILIDADE` | Probabilidade | input | pct |  | Probabilidade de fechamento atribuída ao estágio (0% a 100%). |  |  |
| `ORDEM` | Ordem | input | int |  | Ordem de apresentação no funil. |  |  |
| `QTD_LEADS` | Leads no estágio | formula | int |  | Quantidade de leads atualmente neste estágio. |  |  |
| `VALOR_POTENCIAL` | Valor potencial | formula | money |  | Soma do valor potencial dos leads no estágio. |  |  |
| `VALOR_PONDERADO` | Valor ponderado | formula | money |  | Soma do valor ponderado pela probabilidade. |  |  |
| `PERCENTUAL_FUNIL` | % do funil | formula | pct |  | Participação do estágio no total de leads. |  |  |

### CRM_LEADS — CRM — LEADS

**Objetivo:** Cadastro de leads e oportunidades. Cada linha é um lead; estágio alimenta o pipeline e as probabilidades ponderam o valor potencial.

**Observações:** Preencha primeiro o ID e a data. Campos obrigatórios vazios ficam destacados em amarelo.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_LEAD` | ID Lead | input | text | Sim | Identificador único do lead (ex.: LD-0001). Nunca use o número da linha. | LD-0001 |  |
| `DATA_ENTRADA` | Data de entrada | input | date | Sim | Data em que o lead entrou no funil. |  |  |
| `NOME` | Nome do contato | input | geral | Sim | Nome da pessoa de contato. |  |  |
| `EMPRESA` | Empresa | input | geral |  | Empresa do lead (se pessoa jurídica). |  |  |
| `DOCUMENTO` | CPF/CNPJ (só números) | input | text |  | 11 dígitos (CPF) ou 14 (CNPJ), sem pontuação. |  |  |
| `DOC_VALIDO` | Documento válido? | formula | text |  | Validação automática de CPF/CNPJ. |  |  |
| `TELEFONE` | Telefone | input | text |  | Telefone/WhatsApp com DDD. |  |  |
| `EMAIL` | E-mail | input | geral |  | E-mail do contato. |  |  |
| `ORIGEM` | Origem | input | text | Sim | Canal de origem do lead. |  |  |
| `CAMPANHA` | ID Campanha | input | text |  | Campanha de marketing relacionada (opcional). |  | MKT_CAMPANHAS.ID_CAMPANHA |
| `SEGMENTO` | Segmento | input | text |  | Segmento econômico. |  |  |
| `CIDADE` | Cidade | input | geral |  | Cidade do lead. |  |  |
| `UF` | UF | input | text |  | Estado do lead. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Pessoa responsável pelo lead. |  |  |
| `INTERESSE` | Interesse | input | geral |  | Produto/serviço de interesse ou necessidade. |  |  |
| `VALOR_POTENCIAL` | Valor potencial (R$) | input | money |  | Valor estimado do negócio. |  |  |
| `PRIORIDADE` | Prioridade | input | text |  | Prioridade do lead. |  |  |
| `ESTAGIO` | Estágio | input | text | Sim | Etapa atual no pipeline comercial. |  |  |
| `PROBABILIDADE` | Probabilidade | formula | pct |  | Probabilidade do estágio (tabela CRM_PIPELINE). |  |  |
| `VALOR_PONDERADO` | Valor ponderado (R$) | formula | money |  | Valor potencial × probabilidade do estágio. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do lead. |  |  |
| `DATA_CONVERSAO` | Data de conversão | input | date |  | Data de conversão em cliente ou fechamento. |  |  |
| `ID_CLIENTE` | ID Cliente convertido | input | text |  | Cliente gerado após a conversão. |  | CRM_CLIENTES.ID_CLIENTE |
| `DIAS_EM_ABERTO` | Dias em aberto | formula | int |  | Dias entre a entrada e a conversão (ou a data de referência). |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Anotações e histórico resumido. |  |  |

### CRM_CLIENTES — CRM — CLIENTES

**Objetivo:** Cadastro único de clientes (pessoas físicas e jurídicas). Histórico de compras, ticket médio, última compra e relacionamento são calculados a partir dos pedidos.

**Observações:** O histórico de compras é derivado de VEN_PEDIDOS; não digite valores nas colunas de fórmula.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_CLIENTE` | ID Cliente | input | text | Sim | Identificador único do cliente (ex.: CLI-0001). | CLI-0001 |  |
| `TIPO_PESSOA` | Tipo de pessoa | input | text | Sim | Pessoa Física ou Jurídica. |  |  |
| `NOME` | Nome / Razão social | input | geral | Sim | Nome completo ou razão social. |  |  |
| `NOME_FANTASIA` | Nome fantasia | input | geral |  | Nome comercial. |  |  |
| `DOCUMENTO` | CPF/CNPJ (só números) | input | text |  | 11 dígitos (CPF) ou 14 (CNPJ), sem pontuação. |  |  |
| `DOC_VALIDO` | Documento válido? | formula | text |  | Validação automática dos dígitos verificadores. |  |  |
| `INSCRICAO_ESTADUAL` | Inscrição estadual | input | text |  | IE ou ISENTO. |  |  |
| `EMAIL` | E-mail | input | geral |  | E-mail principal. |  |  |
| `TELEFONE` | Telefone | input | text |  | Telefone com DDD. |  |  |
| `CONTATO` | Pessoa de contato | input | geral |  | Contato responsável na empresa. |  |  |
| `LOGRADOURO` | Logradouro | input | geral |  | Rua, avenida etc. |  |  |
| `NUMERO` | Número | input | geral |  | Número. |  |  |
| `COMPLEMENTO` | Complemento | input | geral |  | Sala, andar, bloco. |  |  |
| `BAIRRO` | Bairro | input | geral |  | Bairro. |  |  |
| `CIDADE` | Cidade | input | geral |  | Cidade. |  |  |
| `UF` | UF | input | text |  | Estado. |  |  |
| `CEP` | CEP | input | text |  | CEP (8 dígitos). |  |  |
| `SEGMENTO` | Segmento | input | text |  | Segmento econômico. |  |  |
| `CLASSIFICACAO` | Classificação | input | text |  | Classificação gerencial A–D. |  |  |
| `ORIGEM` | Origem | input | text |  | Origem do cliente. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pelo relacionamento. |  |  |
| `DATA_CADASTRO` | Data de cadastro | input | date | Sim | Data de inclusão do cliente. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação cadastral. |  |  |
| `QTD_COMPRAS` | Qtd. compras | formula | int |  | Quantidade de pedidos faturados/entregues do cliente. |  |  |
| `TOTAL_COMPRADO` | Total comprado (R$) | formula | money |  | Receita líquida acumulada do cliente em pedidos faturados/entregues. |  |  |
| `TICKET_MEDIO` | Ticket médio (R$) | formula | money |  | Total comprado dividido pela quantidade de compras. |  |  |
| `ULTIMA_COMPRA` | Última compra | formula | date |  | Data do último pedido faturado/entregue do cliente. |  |  |
| `DIAS_SEM_COMPRAR` | Dias sem comprar | formula | int |  | Dias desde a última compra até a data de referência. |  |  |
| `FREQUENCIA_MEDIA` | Frequência média (dias) | formula | int |  | Intervalo médio aproximado entre compras (dias desde o cadastro ÷ quantidade de compras). |  |  |
| `SITUACAO_RELACIONAMENTO` | Relacionamento | formula | text |  | Leitura gerencial do relacionamento: ativo, inativo (>180 dias) ou sem compras. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Anotações gerais. |  |  |

### CRM_ATIVIDADES — CRM — ATIVIDADES E FOLLOW-UPS

**Objetivo:** Tarefas, reuniões, retornos, ligações e e-mails. Atividades com prazo vencido e não concluídas são sinalizadas como atrasadas.

**Observações:** Use um registro por atividade. O atraso considera a DATA_REFERENCIA configurada em 00_CONFIG.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_ATIVIDADE` | ID Atividade | input | text | Sim | Identificador único da atividade (ex.: AT-0001). | AT-0001 |  |
| `DATA` | Data | input | date | Sim | Data de registro/realização. |  |  |
| `TIPO` | Tipo | input | text | Sim | Tarefa, reunião, retorno, follow-up, ligação ou e-mail. |  |  |
| `ASSUNTO` | Assunto | input | geral | Sim | Resumo da atividade. |  |  |
| `ID_LEAD` | ID Lead | input | text |  | Lead relacionado (opcional). |  | CRM_LEADS.ID_LEAD |
| `ID_CLIENTE` | ID Cliente | input | text |  | Cliente relacionado (opcional). |  | CRM_CLIENTES.ID_CLIENTE |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pela atividade. |  |  |
| `PRIORIDADE` | Prioridade | input | text |  | Prioridade. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da atividade. |  |  |
| `PRAZO` | Prazo | input | date | Sim | Data limite para conclusão. |  |  |
| `DATA_CONCLUSAO` | Data de conclusão | input | date |  | Data em que a atividade foi concluída. |  |  |
| `DESCRICAO` | Descrição / histórico | input | geral |  | Detalhes do contato e próximos passos. |  |  |
| `ATRASADA` | Atrasada? | formula | text |  | Sim quando o prazo venceu e a atividade não foi concluída/cancelada. |  |  |
| `DIAS_ATRASO` | Dias de atraso | formula | int |  | Dias corridos de atraso. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### VEN_PRODUTOS — PRODUTOS E SKUs

**Objetivo:** Catálogo de produtos. Preço, custo, margem, markup e custo médio alimentam vendas, estoque, compras e calculadoras. O saldo físico consolidado fica em EST_SALDOS.

**Observações:** O custo médio considera compras com situação 'Recebida'. O estoque atual é uma leitura de EST_SALDOS.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `CODIGO` | Código (SKU) | input | text | Sim | Código único do produto/SKU (ex.: PRD-001). | PRD-001 |  |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição do produto. |  |  |
| `TIPO_PRODUTO` | Tipo de produto | input | text |  | Revenda, matéria-prima, insumo, produto acabado etc. |  |  |
| `CATEGORIA` | Categoria | input | geral |  | Categoria comercial do produto (usada em relatórios e filtros). |  |  |
| `UNIDADE` | Unidade | input | text | Sim | Unidade de medida. |  |  |
| `CODIGO_BARRAS` | Código de barras | input | text |  | EAN/GTIN ou código interno de barras. |  |  |
| `PRECO_CUSTO` | Custo unitário (R$) | input | money | Sim | Custo de aquisição/reposição por unidade. |  |  |
| `PRECO_VENDA` | Preço de venda (R$) | input | money | Sim | Preço de venda padrão por unidade. |  |  |
| `CUSTO_MEDIO` | Custo médio (R$) | formula | money |  | Custo médio ponderado das compras recebidas; usa o custo unitário cadastrado quando não há compras recebidas. |  |  |
| `MARGEM_BRUTA` | Margem bruta | formula | pct |  | (Preço de venda − custo unitário) ÷ preço de venda. |  |  |
| `MARKUP` | Markup | formula | pct |  | (Preço de venda − custo unitário) ÷ custo unitário. |  |  |
| `ESTOQUE_ATUAL` | Estoque atual | formula | qty |  | Saldo consolidado calculado em EST_SALDOS (compras recebidas − vendas faturadas ± movimentos ± produção ± inventário). |  |  |
| `ESTOQUE_MINIMO` | Estoque mínimo | input | qty |  | Quantidade mínima desejada. |  |  |
| `ESTOQUE_MAXIMO` | Estoque máximo | input | qty |  | Quantidade máxima de armazenagem/referência. |  |  |
| `ESTOQUE_SEGURANCA` | Estoque de segurança | input | qty |  | Quantidade de proteção contra variações de demanda. |  |  |
| `LOCALIZACAO` | Localização | input | geral |  | Endereço/posição no depósito. |  |  |
| `ID_FORNECEDOR` | Fornecedor padrão | input | text |  | Fornecedor preferencial do produto. |  | COM_FORNECEDORES.ID_FORNECEDOR |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### VEN_SERVICOS — SERVIÇOS

**Objetivo:** Catálogo de serviços com preço base, custo, margem, markup e duração estimada. Usado em pedidos, ordens de serviço e calculadoras.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `CODIGO_SERVICO` | Código do serviço | input | text | Sim | Código único do serviço (ex.: SRV-001). | SRV-001 |  |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição do serviço. |  |  |
| `CATEGORIA` | Categoria | input | geral |  | Categoria do serviço. |  |  |
| `UNIDADE` | Unidade | input | text |  | Unidade de cobrança (HORA, SERVIÇO, MÊS etc.). |  |  |
| `PRECO_BASE` | Preço base (R$) | input | money | Sim | Preço de referência do serviço. |  |  |
| `CUSTO_BASE` | Custo base (R$) | input | money |  | Custo direto estimado do serviço. |  |  |
| `MARGEM_BRUTA` | Margem bruta | formula | pct |  | (Preço base − custo base) ÷ preço base. |  |  |
| `MARKUP` | Markup | formula | pct |  | (Preço base − custo base) ÷ custo base. |  |  |
| `DURACAO_ESTIMADA_H` | Duração estimada (h) | input | hours |  | Tempo estimado de execução em horas. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### VEN_ORCAMENTOS — ORÇAMENTOS E PROPOSTAS

**Objetivo:** Orçamentos e propostas comerciais. A conversão em pedido é registrada em ID_PEDIDO_GERADO; os dashboards calculam taxa de conversão e valor ponderado.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_ORCAMENTO` | ID Orçamento | input | text | Sim | Identificador único do orçamento/proposta (ex.: ORC-0001). | ORC-0001 |  |
| `DATA` | Data | input | date | Sim | Data de emissão. |  |  |
| `ID_CLIENTE` | ID Cliente | input | text |  | Cliente do orçamento (opcional para lead). |  | CRM_CLIENTES.ID_CLIENTE |
| `ID_LEAD` | ID Lead | input | text |  | Lead relacionado (opcional). |  | CRM_LEADS.ID_LEAD |
| `DESCRICAO` | Descrição / escopo | input | geral | Sim | Resumo do que está sendo orado. |  |  |
| `VALOR_PROPOSTO` | Valor proposto (R$) | input | money | Sim | Valor total da proposta. |  |  |
| `CUSTO_ESTIMADO` | Custo estimado (R$) | input | money |  | Custo estimado para executar a proposta. |  |  |
| `VALIDADE` | Validade | input | date |  | Data limite de validade da proposta. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação do orçamento. |  |  |
| `VENDEDOR` | Vendedor / responsável | input | geral |  | Responsável comercial. |  |  |
| `CAMPANHA` | ID Campanha | input | text |  | Campanha relacionada (opcional). |  | MKT_CAMPANHAS.ID_CAMPANHA |
| `ID_PEDIDO_GERADO` | Pedido gerado | input | text |  | Pedido convertido a partir do orçamento (opcional). |  | VEN_PEDIDOS.ID_PEDIDO |
| `MARGEM_ESTIMADA` | Margem estimada | formula | pct |  | (Valor proposto − custo estimado) ÷ valor proposto. |  |  |
| `PROBABILIDADE` | Probabilidade | formula | pct |  | Peso gerencial por situação: Aprovado 100%, Enviado 50%, Rascunho 10%, demais 0%. |  |  |
| `VALOR_PONDERADO` | Valor ponderado (R$) | formula | money |  | Valor proposto × probabilidade. |  |  |
| `DIAS_VALIDADE` | Dias até a validade | formula | int |  | Validade − data de referência (negativo se vencido). |  |  |
| `SITUACAO_VALIDADE` | Situação da validade | formula | text |  | Leitura da validade considerando a situação do orçamento. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Condições, premissas e histórico. |  |  |

### VEN_PEDIDOS — PEDIDOS DE VENDA — CABEÇALHO

**Objetivo:** Cabeçalho dos pedidos. Os valores são calculados a partir de VEN_ITENS. Pedidos faturados/entregues geram parcelas em FIN_RECEBER e saída de estoque; itens de serviço não movimentam estoque.

**Observações:** Cadastre primeiro o cabeçalho e depois os itens em VEN_ITENS usando o mesmo ID_PEDIDO. Parcelas: 1 a 12.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_PEDIDO` | ID Pedido | input | text | Sim | Identificador único do pedido (ex.: PED-0001). | PED-0001 |  |
| `DATA` | Data | input | date | Sim | Data do pedido. |  |  |
| `ID_CLIENTE` | ID Cliente | input | text | Sim | Cliente do pedido. |  | CRM_CLIENTES.ID_CLIENTE |
| `ID_ORCAMENTO` | ID Orçamento | input | text |  | Orçamento de origem (opcional). |  | VEN_ORCAMENTOS.ID_ORCAMENTO |
| `ID_EMPRESA` | ID Empresa | input | text |  | Empresa emissora (opcional; usado em filtros). |  | 00_EMPRESAS.ID_EMPRESA |
| `ID_FILIAL` | ID Filial | input | text |  | Filial do pedido (opcional). |  | 00_FILIAIS.ID_FILIAL |
| `ID_CENTRO_CUSTO` | ID Centro de custo | input | text |  | Centro de custo para resultado gerencial. |  | 00_CENTROS_CUSTO.ID_CENTRO_CUSTO |
| `VENDEDOR` | Vendedor / responsável | input | geral |  | Vendedor responsável pela venda. |  |  |
| `CAMPANHA` | ID Campanha | input | text |  | Campanha atribuída à receita (opcional). |  | MKT_CAMPANHAS.ID_CAMPANHA |
| `CONDICAO_PAGAMENTO` | Condição de pagamento | input | text |  | Condição comercial. |  |  |
| `FORMA_PAGAMENTO` | Forma de pagamento | input | text |  | Meio de pagamento previsto. |  |  |
| `PARCELAS` | Parcelas | input | int |  | Número de parcelas do recebimento (1 a 12). Gera as parcelas automáticas em FIN_RECEBER. |  |  |
| `PRIMEIRO_VENCIMENTO` | 1º vencimento | input | date |  | Vencimento da primeira parcela. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação do pedido. 'Faturado' e 'Entregue' geram receita, recebíveis e saída de estoque. |  |  |
| `DESCONTO_EXTRA` | Desconto extra (R$) | input | money |  | Desconto concedido no total do pedido, além dos descontos por item. |  |  |
| `COMISSAO_PERC` | Comissão (%) | input | pct |  | Percentual de comissão específico do pedido. Se vazio, usa CFG_COMISSAO. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `FATURADO` | Faturado? | formula | text |  | Sim para pedidos com situação Faturado ou Entregue (reconhecimento gerencial de receita). |  |  |
| `ANO` | Ano | formula | int |  | Ano do pedido. |  |  |
| `MES` | Mês | formula | int |  | Mês do pedido (1 a 12). |  |  |
| `QTD_ITENS` | Qtd. itens | formula | int |  | Quantidade de linhas de item vinculadas ao pedido. |  |  |
| `VALOR_BRUTO` | Valor bruto (R$) | formula | money |  | Soma de quantidade × preço unitário dos itens, antes de descontos. |  |  |
| `DESCONTOS_ITENS` | Descontos itens (R$) | formula | money |  | Soma dos descontos informados nos itens. |  |  |
| `RECEITA_LIQUIDA` | Receita líquida (R$) | formula | money |  | Valor bruto − descontos dos itens − desconto extra do pedido. |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Soma do custo dos itens (produto: custo médio; serviço: custo base). |  |  |
| `LUCRO_BRUTO` | Lucro bruto (R$) | formula | money |  | Receita líquida − custo total. |  |  |
| `MARGEM_BRUTA` | Margem bruta | formula | pct |  | Lucro bruto ÷ receita líquida. |  |  |
| `COMISSAO_VALOR` | Comissão (R$) | formula | money |  | Receita líquida × comissão do pedido (ou CFG_COMISSAO). |  |  |
| `RESULTADO_APOS_COMISSAO` | Resultado após comissão (R$) | formula | money |  | Lucro bruto − comissão. |  |  |
| `DIAS_PARA_VENCER` | Dias p/ 1º vencimento | formula | int |  | Primeiro vencimento − data de referência. |  |  |

### VEN_ITENS — PEDIDOS DE VENDA — ITENS

**Objetivo:** Itens dos pedidos. Produtos baixam estoque (quando o pedido está faturado/entregue); serviços não movimentam estoque. Custo, lucro e margem são calculados por item.

**Observações:** Cada linha é um item. Produtos: o código deve existir em VEN_PRODUTOS. Serviços: o código deve existir em VEN_SERVICOS.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_ITEM` | ID Item | input | text | Sim | Identificador único da linha do item (ex.: IT-000001). | IT-000001 |  |
| `ID_PEDIDO` | ID Pedido | input | text | Sim | Pedido ao qual o item pertence. |  | VEN_PEDIDOS.ID_PEDIDO |
| `TIPO_ITEM` | Tipo de item | input | text | Sim | Produto (baixa estoque) ou Serviço (não movimenta estoque). |  |  |
| `CODIGO_ITEM` | Código do produto/serviço | input | text | Sim | Código em VEN_PRODUTOS (se Produto) ou VEN_SERVICOS (se Serviço). |  |  |
| `DESCRICAO` | Descrição | formula | text |  | Descrição obtida automaticamente do cadastro de produto ou serviço. |  |  |
| `QUANTIDADE` | Quantidade | input | qty | Sim | Quantidade vendida. |  |  |
| `PRECO_UNITARIO` | Preço unitário (R$) | input | money | Sim | Preço unitário praticado no item. |  |  |
| `DESCONTO` | Desconto item (R$) | input | money |  | Desconto em valor absoluto neste item. |  |  |
| `BRUTO` | Bruto (R$) | formula | money |  | Quantidade × preço unitário. |  |  |
| `SUBTOTAL` | Subtotal (R$) | formula | money |  | Bruto − desconto do item. |  |  |
| `CUSTO_UNITARIO` | Custo unitário (R$) | formula | money |  | Custo unitário do produto (custo médio) ou do serviço (custo base). |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Quantidade × custo unitário. |  |  |
| `LUCRO` | Lucro (R$) | formula | money |  | Subtotal − custo total. |  |  |
| `MARGEM` | Margem | formula | pct |  | Lucro ÷ subtotal. |  |  |
| `CATEGORIA_ITEM` | Categoria do item | formula | geral |  | Categoria do produto/serviço obtida do cadastro. |  |  |
| `DATA_PEDIDO` | Data do pedido | formula | date |  | Data do pedido (lookup em VEN_PEDIDOS) usada nos relatórios por período. |  |  |
| `STATUS_PEDIDO` | Situação do pedido | formula | geral |  | Situação do pedido (lookup). |  |  |
| `FATURADO` | Faturado? | formula | text |  | Sim quando o pedido está Faturado ou Entregue. |  |  |

### VEN_METAS — METAS COMERCIAIS

**Objetivo:** Metas mensais por vendedor. O realizado é calculado automaticamente a partir dos pedidos faturados/entregues.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_META` | ID Meta | input | text | Sim | Identificador único da meta (ex.: MT-001). |  |  |
| `ANO` | Ano | input | int | Sim | Ano da meta. |  |  |
| `MES` | Mês (1-12) | input | int | Sim | Mês da meta. |  |  |
| `VENDEDOR` | Vendedor | input | geral | Sim | Nome do vendedor exatamente como informado em VEN_PEDIDOS. |  |  |
| `META_FATURAMENTO` | Meta de faturamento (R$) | input | money | Sim | Meta de receita líquida no mês. |  |  |
| `REALIZADO` | Realizado (R$) | formula | money |  | Receita líquida realizada pelo vendedor no ano/mês. |  |  |
| `ATINGIMENTO` | Atingimento | formula | pct |  | Realizado ÷ meta. |  |  |
| `FALTA` | Falta para a meta (R$) | formula | money |  | Meta − realizado (negativo quando superada). |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### COM_FORNECEDORES — FORNECEDORES

**Objetivo:** Cadastro de fornecedores com histórico de compras, última compra e prazo médio de entrega calculados a partir de COM_COMPRAS.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_FORNECEDOR` | ID Fornecedor | input | text | Sim | Identificador único do fornecedor (ex.: FOR-001). | FOR-001 |  |
| `RAZAO_SOCIAL` | Razão social | input | geral | Sim | Razão social do fornecedor. |  |  |
| `NOME_FANTASIA` | Nome fantasia | input | geral |  | Nome comercial. |  |  |
| `CNPJ` | CNPJ/CPF (só números) | input | text |  | 14 dígitos (CNPJ) ou 11 (CPF), sem pontuação. |  |  |
| `DOC_VALIDO` | Documento válido? | formula | text |  | Validação automática de CPF/CNPJ. |  |  |
| `INSCRICAO_ESTADUAL` | Inscrição estadual | input | text |  | IE ou ISENTO. |  |  |
| `EMAIL` | E-mail | input | geral |  | E-mail principal. |  |  |
| `TELEFONE` | Telefone | input | text |  | Telefone com DDD. |  |  |
| `CONTATO` | Contato | input | geral |  | Pessoa de contato. |  |  |
| `ENDERECO` | Endereço | input | geral |  | Endereço completo. |  |  |
| `CIDADE` | Cidade | input | geral |  | Cidade. |  |  |
| `UF` | UF | input | text |  | Estado. |  |  |
| `CATEGORIA` | Categoria de fornecimento | input | geral |  | Categoria/segmento do fornecedor. |  |  |
| `FORMA_PAGTO_PADRAO` | Forma de pagamento padrão | input | text |  | Forma de pagamento habitual. |  |  |
| `PRAZO_PAGTO_DIAS` | Prazo padrão (dias) | input | int |  | Prazo negociado em dias. |  |  |
| `AVALIACAO` | Avaliação (1-5) | input | int |  | Avaliação gerencial do fornecedor. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `QTD_COMPRAS` | Qtd. compras | formula | int |  | Quantidade de compras recebidas do fornecedor. |  |  |
| `TOTAL_COMPRADO` | Total comprado (R$) | formula | money |  | Custo total das compras recebidas do fornecedor. |  |  |
| `ULTIMA_COMPRA` | Última compra | formula | date |  | Data da última compra recebida. |  |  |
| `PRAZO_MEDIO_ENTREGA` | Prazo médio de entrega (dias) | formula | int |  | Média de dias entre o pedido e o recebimento das compras recebidas. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### COM_COTACOES — COTAÇÕES DE COMPRA

**Objetivo:** Cotações de fornecedores para comparação de preços, prazos e condições por produto. A aprovação pode originar uma compra em COM_COMPRAS.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_COTACAO` | ID Cotação | input | text | Sim | Identificador único da cotação (ex.: COT-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data da cotação. |  |  |
| `ID_COMPRA` | ID Compra | input | text |  | Compra relacionada (opcional). |  | COM_COMPRAS.ID_COMPRA |
| `ID_FORNECEDOR` | ID Fornecedor | input | text | Sim | Fornecedor cotado. |  | COM_FORNECEDORES.ID_FORNECEDOR |
| `CODIGO_PRODUTO` | Código do produto | input | text | Sim | Produto cotado (código em VEN_PRODUTOS). |  | VEN_PRODUTOS.CODIGO |
| `DESCRICAO` | Descrição | formula | geral |  | Descrição do produto (lookup). |  |  |
| `QUANTIDADE` | Quantidade | input | qty | Sim | Quantidade cotada. |  |  |
| `PRECO_UNITARIO` | Preço unitário (R$) | input | money | Sim | Preço unitário ofertado. |  |  |
| `TOTAL` | Total (R$) | formula | money |  | Quantidade × preço unitário. |  |  |
| `PRAZO_ENTREGA_DIAS` | Prazo de entrega (dias) | input | int |  | Prazo ofertado em dias. |  |  |
| `DATA_PREVISTA_ENTREGA` | Previsão de entrega | formula | date |  | Data da cotação + prazo de entrega. |  |  |
| `CONDICAO_PAGAMENTO` | Condição de pagamento | input | text |  | Condição ofertada. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da cotação. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### COM_COMPRAS — COMPRAS E ORDENS DE COMPRA

**Objetivo:** Compras e ordens de compra (uma linha por compra de produto). Compras recebidas alimentam estoque e custo médio; compras aprovadas/enviadas/recebidas geram parcelas automáticas em FIN_PAGAR.

**Observações:** Use uma linha por produto comprado. O total inclui frete e outras despesas. Parcelas: 1 a 12.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_COMPRA` | ID Compra | input | text | Sim | Identificador único da compra/ordem de compra (ex.: CMP-0001). Cada linha representa uma compra de um produto. | CMP-0001 |  |
| `DATA_PEDIDO` | Data do pedido | input | date | Sim | Data de emissão da compra. |  |  |
| `ID_FORNECEDOR` | ID Fornecedor | input | text | Sim | Fornecedor da compra. |  | COM_FORNECEDORES.ID_FORNECEDOR |
| `CODIGO_PRODUTO` | Código do produto | input | text | Sim | Produto comprado (código em VEN_PRODUTOS). |  | VEN_PRODUTOS.CODIGO |
| `DESCRICAO` | Descrição | formula | geral |  | Descrição do produto (lookup). |  |  |
| `QUANTIDADE` | Quantidade | input | qty | Sim | Quantidade comprada. |  |  |
| `PRECO_UNITARIO` | Preço unitário (R$) | input | money | Sim | Preço unitário de compra. |  |  |
| `FRETE` | Frete (R$) | input | money |  | Frete atribuído à compra. |  |  |
| `OUTRAS_DESPESAS` | Outras despesas (R$) | input | money |  | Despesas acessórias (seguro, taxas etc.). |  |  |
| `TOTAL` | Total produtos (R$) | formula | money |  | Quantidade × preço unitário. |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Total dos produtos + frete + outras despesas (base do custo médio e das parcelas). |  |  |
| `ID_CATEGORIA` | ID Categoria financeira | input | text |  | Categoria financeira da compra (opcional). |  | 00_CATEGORIAS.ID_CATEGORIA |
| `ID_CENTRO_CUSTO` | ID Centro de custo | input | text |  | Centro de custo (opcional). |  | 00_CENTROS_CUSTO.ID_CENTRO_CUSTO |
| `ID_EMPRESA` | ID Empresa | input | text |  | Empresa compradora (opcional). |  | 00_EMPRESAS.ID_EMPRESA |
| `ID_FILIAL` | ID Filial | input | text |  | Filial compradora (opcional). |  | 00_FILIAIS.ID_FILIAL |
| `CONDICAO_PAGAMENTO` | Condição de pagamento | input | text |  | Condição negociada. |  |  |
| `PARCELAS` | Parcelas | input | int |  | Número de parcelas do pagamento (1 a 12). Gera parcelas em FIN_PAGAR quando a compra está Aprovada/Enviada/Recebida. |  |  |
| `PRIMEIRO_VENCIMENTO` | 1º vencimento | input | date |  | Vencimento da primeira parcela. |  |  |
| `DATA_PREVISTA` | Previsão de recebimento | input | date |  | Data prevista de entrega. |  |  |
| `DATA_RECEBIMENTO` | Data de recebimento | input | date |  | Data efetiva de recebimento (preencher quando recebida). |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da compra. 'Recebida' entra no estoque e no custo médio; Aprovada/Enviada/Recebida geram contas a pagar. |  |  |
| `DIAS_ENTREGA` | Dias de entrega | formula | int |  | Data de recebimento − data do pedido. |  |  |
| `ENTREGA_ATRASADA` | Entrega atrasada? | formula | text |  | Sim quando a previsão venceu e a compra ainda não foi recebida/cancelada. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### EST_DEPOSITOS — DEPÓSITOS E ARMAZÉNS

**Objetivo:** Cadastro de depósitos, lojas, armazéns e locais de estocagem. O saldo consolidado por produto fica em EST_SALDOS; os movimentos registram o depósito de origem/destino.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_DEPOSITO` | ID Depósito | input | text | Sim | Identificador único do depósito/armazém (ex.: DEP-01). | DEP-01 |  |
| `NOME` | Nome | input | geral | Sim | Nome do depósito, loja ou armazém. |  |  |
| `TIPO` | Tipo | input | text | Sim | Tipo do local de estocagem. |  |  |
| `ENDERECO` | Endereço | input | geral |  | Endereço do depósito. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pelo depósito. |  |  |
| `SITUACAO` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### EST_MOVIMENTOS — MOVIMENTOS MANUAIS DE ESTOQUE

**Objetivo:** Movimentos manuais: saldo inicial, entradas avulsas, saídas, ajustes, devoluções, perdas e transferências. Compras recebidas e vendas faturadas entram automaticamente em EST_SALDOS, sem precisar de lançamento manual.

**Observações:** Para transferências, informe origem e destino; o saldo consolidado por produto não muda. Para importar saldo inicial, use o tipo 'Saldo inicial'.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_MOVIMENTO` | ID Movimento | input | text | Sim | Identificador único do movimento manual (ex.: MOV-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data do movimento. |  |  |
| `TIPO` | Tipo de movimento | input | text | Sim | Saldo inicial, Entrada, Saída, Ajuste positivo/negativo, Transferência, Devolução ou Perda. |  |  |
| `CODIGO_PRODUTO` | Código do produto | input | text | Sim | Produto movimentado (código em VEN_PRODUTOS). |  | VEN_PRODUTOS.CODIGO |
| `ID_DEPOSITO` | Depósito de origem | input | text |  | Depósito de origem/estocagem. |  | EST_DEPOSITOS.ID_DEPOSITO |
| `ID_DEPOSITO_DESTINO` | Depósito de destino | input | text |  | Destino (apenas para Transferência). |  | EST_DEPOSITOS.ID_DEPOSITO |
| `QUANTIDADE` | Quantidade | input | qty | Sim | Quantidade movimentada (sempre positiva). |  |  |
| `CUSTO_UNITARIO` | Custo unitário (R$) | input | money |  | Custo unitário para valorizar o movimento. |  |  |
| `VALOR_TOTAL` | Valor total (R$) | formula | money |  | Quantidade × custo unitário. |  |  |
| `DOCUMENTO` | Documento | input | text |  | NF, recibo ou referência do movimento. |  |  |
| `DESCRICAO` | Descrição / motivo | input | geral |  | Motivo do movimento manual. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pelo lançamento. |  |  |
| `EFEITO_ESTOQUE` | Efeito no estoque | formula | qty |  | Quantidade com sinal: entradas positivas, saídas negativas; Transferência não altera o saldo consolidado. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### EST_INVENTARIO — INVENTÁRIO FÍSICO

**Objetivo:** Contagem física e apuração de diferenças. Após contar, registre o ajuste em EST_MOVIMENTOS (Ajuste positivo ou Ajuste negativo) com a diferença apurada e marque o inventário como 'Ajustado'.

**Observações:** O inventário NÃO altera o saldo automaticamente: o ajuste é lançado em EST_MOVIMENTOS para manter trilha auditável. Evite contar duas vezes o mesmo produto no mesmo dia.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_INVENTARIO` | ID Inventário | input | text | Sim | Identificador único da contagem (ex.: INV-0001). |  |  |
| `DATA` | Data da contagem | input | date | Sim | Data da contagem física. |  |  |
| `ID_DEPOSITO` | ID Depósito | input | text |  | Depósito inventariado. |  | EST_DEPOSITOS.ID_DEPOSITO |
| `CODIGO_PRODUTO` | Código do produto | input | text | Sim | Produto contado. |  | VEN_PRODUTOS.CODIGO |
| `QTD_SISTEMA` | Qtd. no sistema | formula | qty |  | Saldo atual do produto em EST_SALDOS no momento do cálculo. |  |  |
| `QTD_CONTADA` | Qtd. contada | input | qty | Sim | Quantidade física encontrada na contagem. |  |  |
| `DIFERENCA` | Diferença | formula | qty |  | Quantidade contada − quantidade no sistema (positiva = sobra; negativa = falta). |  |  |
| `CUSTO_UNITARIO` | Custo unitário (R$) | formula | money |  | Custo médio efetivo do produto (lookup em EST_SALDOS). |  |  |
| `VALOR_AJUSTE` | Valor do ajuste (R$) | formula | money |  | Diferença × custo unitário. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da contagem. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pela contagem. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Justificativa da diferença e providências. |  |  |

### EST_SALDOS — SALDOS E CLASSIFICAÇÃO ABC DO ESTOQUE

**Objetivo:** Visão calculada do estoque por produto (espelha VEN_PRODUTOS na mesma linha). Combina compras recebidas, vendas faturadas, produção, consumo, movimentos manuais, custo médio, ponto de reposição, cobertura, giro e classificação ABC.

**Observações:** Planilha 100% calculada. O saldo consolidado considera o total da empresa (não segrega saldo por depósito). Para saldo inicial, lance um movimento do tipo 'Saldo inicial'.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `CODIGO` | Código do produto | formula | text |  | Espelho do código em VEN_PRODUTOS (mesma linha). |  |  |
| `DESCRICAO` | Descrição | formula | geral |  | Espelho da descrição. |  |  |
| `UNIDADE` | Unidade | formula | geral |  | Espelho da unidade. |  |  |
| `CATEGORIA` | Categoria | formula | geral |  | Espelho da categoria do produto. |  |  |
| `ESTOQUE_MINIMO` | Estoque mínimo | formula | qty |  | Mínimo do produto ou CFG_ESTOQUE_MIN. |  |  |
| `ESTOQUE_MAXIMO` | Estoque máximo | formula | qty |  | Máximo do produto ou CFG_ESTOQUE_MAX. |  |  |
| `ESTOQUE_SEGURANCA` | Estoque de segurança | formula | qty |  | Estoque de segurança do produto. |  |  |
| `CUSTO_UNITARIO` | Custo unitário (R$) | formula | money |  | Custo cadastrado no produto. |  |  |
| `COMPRAS_QTD` | Compras recebidas (qtd) | formula | qty |  | Soma das quantidades de compras com situação Recebida. |  |  |
| `COMPRAS_VALOR` | Compras recebidas (R$) | formula | money |  | Custo total das compras recebidas (inclui frete e outras despesas). |  |  |
| `CUSTO_MEDIO_COMPRAS` | Custo médio das compras (R$) | formula | money |  | Compras recebidas (R$) ÷ compras recebidas (qtd). |  |  |
| `CUSTO_MEDIO_EFETIVO` | Custo médio efetivo (R$) | formula | money |  | Custo médio das compras ou, na ausência, custo cadastrado. |  |  |
| `MOVIMENTOS` | Movimentos manuais (qtd) | formula | qty |  | Efeito líquido dos movimentos manuais (saldo inicial, entradas, saídas, ajustes etc.). |  |  |
| `PRODUCAO_ENTRADA` | Produção concluída (qtd) | formula | qty |  | Quantidade produzida em ordens de produção concluídas. |  |  |
| `SAIDAS_VENDAS` | Vendas faturadas (qtd) | formula | qty |  | Quantidade vendida em pedidos faturados/entregues (somente itens do tipo Produto). |  |  |
| `CONSUMO_PRODUCAO` | Consumo em produção (qtd) | formula | qty |  | Quantidade consumida como componente em ordens de produção. |  |  |
| `SALDO_ATUAL` | Saldo atual | formula | qty |  | Compras recebidas + movimentos + produção − vendas faturadas − consumo em produção. |  |  |
| `VALOR_ESTOQUE` | Valor imobilizado (R$) | formula | money |  | Saldo atual × custo médio efetivo. Pode ficar negativo se houver saída sem entrada. |  |  |
| `STATUS_ESTOQUE` | Status do estoque | formula | text |  | Ruptura (≤0), Crítico (≤ mínimo), Atenção (≤ segurança) ou Normal. |  |  |
| `VENDAS_90D` | Vendas 90 dias (qtd) | formula | qty |  | Quantidade vendida (produto) nos 90 dias anteriores à data de referência. |  |  |
| `MEDIA_VENDAS_DIA` | Média de vendas/dia | formula | qty |  | Vendas dos últimos 90 dias ÷ 90. |  |  |
| `PONTO_REPOSICAO` | Ponto de reposição | formula | qty |  | Média de vendas/dia × prazo de segurança + estoque de segurança; se sem vendas, usa o estoque mínimo. |  |  |
| `ALERTA_REPOSICAO` | Alerta de reposição | formula | text |  | 'Repor' quando o saldo atual está igual ou abaixo do ponto de reposição. |  |  |
| `DIAS_COBERTURA` | Cobertura (dias) | formula | int |  | Saldo atual ÷ média de vendas/dia. |  |  |
| `CUSTO_VENDAS_90D` | Custo vendas 90d (R$) | formula | money |  | Custo dos produtos vendidos nos últimos 90 dias. |  |  |
| `GIRO_90D` | Giro (90 dias) | formula | qty |  | Custo das vendas de 90 dias ÷ valor do estoque (giro do período de 90 dias). |  |  |
| `RANK_VALOR` | Ranking por valor | formula | int |  | Posição do produto por valor imobilizado (1 = maior), com desempate pelo código. |  |  |
| `VALOR_ACUMULADO` | Valor acumulado (R$) | formula | money |  | Soma do valor dos produtos com ranking menor ou igual ao do produto. |  |  |
| `PERCENTUAL_ACUMULADO` | % acumulado | formula | pct |  | Valor acumulado ÷ valor total do estoque. |  |  |
| `CLASSE_ABC` | Classe ABC | formula | text |  | Classe definida pelo valor acumulado anterior: A enquanto o acumulado anterior for menor que CFG_ABC_A; B enquanto menor que CFG_ABC_B; C nos demais. O item que cruza o limite pertence à classe que está sendo encerrada. |  |  |

### FIN_RECEBER — CONTAS A RECEBER — PARCELAS DE VENDAS

**Objetivo:** Parcelas a receber geradas automaticamente pelos pedidos com situação Faturado ou Entregue. Cada pedido gera até 12 parcelas (conforme o campo PARCELAS) com vencimentos mensais a partir do 1º vencimento. Os recebimentos são registrados em FIN_RECEBIMENTOS.

**Observações:** Tabela 100% calculada: 500 pedidos × 12 parcelas. Não digite nesta planilha. Para receber, lance em FIN_RECEBIMENTOS usando o ID_TITULO (ex.: PED-0001-01).

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_TITULO` | ID Título | formula | text |  | Identificador da parcela (ID_PEDIDO-PARCELA). |  |  |
| `ID_PEDIDO` | ID Pedido | formula | text |  | Pedido de origem. |  |  |
| `PARCELA` | Parcela | formula | int |  | Número da parcela (1 a 12). |  |  |
| `ID_CLIENTE` | ID Cliente | formula | text |  | Cliente do pedido. |  |  |
| `CLIENTE` | Cliente | formula | text |  | Nome do cliente. |  |  |
| `VENCIMENTO` | Vencimento | formula | date |  | Vencimento da parcela (1º vencimento + (parcela-1) meses). |  |  |
| `VALOR` | Valor (R$) | formula | money |  | Valor da parcela; a última absorve o arredondamento para fechar o total. |  |  |
| `VALOR_RECEBIDO` | Recebido (R$) | formula | money |  | Soma dos recebimentos vinculados ao ID_TITULO em FIN_RECEBIMENTOS. |  |  |
| `SALDO` | Saldo (R$) | formula | money |  | Valor − recebido (mínimo zero). |  |  |
| `SITUACAO` | Situação | formula | text |  | Recebido, Vencido, Parcial ou Em aberto. |  |  |
| `DIAS_ATRASO` | Dias de atraso | formula | int |  | Dias corridos desde o vencimento quando vencido. |  |  |
| `JUROS_MULTA` | Juros/multa estimados (R$) | formula | money |  | Estimativa configurável (CFG_MULTA + CFG_JUROS_MORA) — não substitui contrato. |  |  |
| `ORIGEM` | Origem | formula | text |  | Origem do título (Venda). |  |  |

### FIN_RECEBER_AVULSO — CONTAS A RECEBER — TÍTULOS AVULSOS

**Objetivo:** Receitas não originadas de pedidos de venda (aluguéis, juros, reembolsos, outras receitas). Títulos de venda são gerados automaticamente em FIN_RECEBER.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_TITULO` | ID Título | input | text | Sim | Identificador único do título avulso (ex.: REC-0001). |  |  |
| `DATA_EMISSAO` | Data de emissão | input | date | Sim | Data de emissão/reconhecimento da receita. |  |  |
| `ID_CLIENTE` | ID Cliente | input | text |  | Cliente relacionado (opcional). |  | CRM_CLIENTES.ID_CLIENTE |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição da receita. |  |  |
| `ID_CATEGORIA` | ID Categoria | input | text | Sim | Categoria financeira (preferencialmente grupo Receita). |  | 00_CATEGORIAS.ID_CATEGORIA |
| `ID_CENTRO_CUSTO` | ID Centro de custo | input | text |  | Centro de custo (opcional). |  | 00_CENTROS_CUSTO.ID_CENTRO_CUSTO |
| `ID_CONTA` | ID Conta de recebimento | input | text |  | Conta sugerida para o recebimento (opcional). |  | 00_CONTAS.ID_CONTA |
| `DOCUMENTO` | Documento | input | text |  | Número do documento/recibo. |  |  |
| `VENCIMENTO` | Vencimento | input | date | Sim | Data de vencimento. |  |  |
| `VALOR_ORIGINAL` | Valor original (R$) | input | money | Sim | Valor original do título. |  |  |
| `DESCONTO` | Desconto (R$) | input | money |  | Desconto concedido. |  |  |
| `JUROS` | Juros (R$) | input | money |  | Juros cobrados. |  |  |
| `MULTA` | Multa (R$) | input | money |  | Multa cobrada. |  |  |
| `CANCELADO` | Cancelado? | input | text |  | Sim para cancelar o título (não entra em aberto). |  |  |
| `RECORRENTE` | Recorrente? | input | text |  | Sim para receitas recorrentes (controle gerencial). |  |  |
| `PERIODICIDADE` | Periodicidade | input | text |  | Periodicidade da recorrência (quando aplicável). |  |  |
| `PROVISAO` | Provisão? | input | text |  | Sim para provisão gerencial (estimativa). |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `VALOR_ATUAL` | Valor atual (R$) | formula | money |  | Valor original − desconto + juros + multa. |  |  |
| `VALOR_RECEBIDO` | Recebido (R$) | formula | money |  | Soma dos recebimentos vinculados ao título. |  |  |
| `SALDO` | Saldo (R$) | formula | money |  | Valor atual − recebido. |  |  |
| `SITUACAO` | Situação | formula | text |  | Recebido, Vencido, Parcial, Em aberto ou Cancelado. |  |  |
| `DIAS_ATRASO` | Dias de atraso | formula | int |  | Dias corridos de atraso. |  |  |
| `JUROS_MULTA_EST` | Juros/multa estimados (R$) | formula | money |  | Encargos estimados conforme parâmetros configuráveis. |  |  |
| `GRUPO_CATEGORIA` | Grupo da categoria | formula | text |  | Grupo financeiro da categoria (lookup). |  |  |
| `ANO` | Ano | formula | int |  | Ano da emissão. |  |  |
| `MES` | Mês | formula | int |  | Mês da emissão. |  |  |

### FIN_RECEBIMENTOS — RECEBIMENTOS

**Objetivo:** Baixas de títulos a receber. Cada linha representa um recebimento (total ou parcial) vinculado a um ID_TITULO. Alimenta o fluxo de caixa, a conciliação e o DRE pelo regime de caixa.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_RECEBIMENTO` | ID Recebimento | input | text | Sim | Identificador único do recebimento (ex.: RC-0001). |  |  |
| `DATA` | Data do recebimento | input | date | Sim | Data em que o valor entrou na conta. |  |  |
| `ID_TITULO` | ID Título | input | text | Sim | Título recebido: ID_TITULO de FIN_RECEBER (ex.: PED-0001-01) ou FIN_RECEBER_AVULSO (ex.: REC-0001). |  |  |
| `TITULO_VALIDO` | Título válido? | formula | text |  | Confere se o título existe em FIN_RECEBER ou FIN_RECEBER_AVULSO. |  |  |
| `ID_CONTA` | ID Conta | input | text | Sim | Conta de caixa/banco que recebeu o valor. |  | 00_CONTAS.ID_CONTA |
| `FORMA_PAGAMENTO` | Forma de pagamento | input | text |  | Forma utilizada. |  |  |
| `VALOR` | Valor recebido (R$) | input | money | Sim | Valor efetivamente recebido. |  |  |
| `CONCILIADO` | Conciliado? | input | text |  | Sim quando o lançamento foi conferido com o extrato. |  |  |
| `OBSERVACAO` | Observação | input | geral |  | Detalhes do recebimento. |  |  |

### FIN_PAGAR — CONTAS A PAGAR — PARCELAS DE COMPRAS

**Objetivo:** Parcelas a pagar geradas automaticamente pelas compras com situação Aprovada, Enviada ou Recebida. Cada compra gera até 12 parcelas mensais a partir do 1º vencimento. Os pagamentos são registrados em FIN_PAGAMENTOS.

**Observações:** Tabela 100% calculada: 500 compras × 12 parcelas. Para pagar, lance em FIN_PAGAMENTOS usando o ID_TITULO (ex.: CMP-0001-01).

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_TITULO` | ID Título | formula | text |  | Identificador da parcela (ID_COMPRA-PARCELA). |  |  |
| `ID_COMPRA` | ID Compra | formula | text |  | Compra de origem. |  |  |
| `PARCELA` | Parcela | formula | int |  | Número da parcela (1 a 12). |  |  |
| `ID_FORNECEDOR` | ID Fornecedor | formula | text |  | Fornecedor da compra. |  |  |
| `FORNECEDOR` | Fornecedor | formula | text |  | Razão social do fornecedor. |  |  |
| `ID_CATEGORIA` | ID Categoria | formula | text |  | Categoria financeira da compra. |  |  |
| `ID_CENTRO_CUSTO` | ID Centro de custo | formula | text |  | Centro de custo da compra. |  |  |
| `VENCIMENTO` | Vencimento | formula | date |  | Vencimento da parcela. |  |  |
| `VALOR` | Valor (R$) | formula | money |  | Valor da parcela (custo total da compra ÷ parcelas; a última ajusta o arredondamento). |  |  |
| `VALOR_PAGO` | Pago (R$) | formula | money |  | Soma dos pagamentos vinculados ao ID_TITULO em FIN_PAGAMENTOS. |  |  |
| `SALDO` | Saldo (R$) | formula | money |  | Valor − pago (mínimo zero). |  |  |
| `SITUACAO` | Situação | formula | text |  | Pago, Vencido, Parcial ou Em aberto. |  |  |
| `DIAS_ATRASO` | Dias de atraso | formula | int |  | Dias corridos desde o vencimento quando vencido. |  |  |
| `JUROS_MULTA` | Juros/multa estimados (R$) | formula | money |  | Estimativa configurável. |  |  |
| `ORIGEM` | Origem | formula | text |  | Origem do título (Compra). |  |  |

### FIN_PAGAR_AVULSO — CONTAS A PAGAR — TÍTULOS AVULSOS

**Objetivo:** Despesas, custos e investimentos não originados de compras de produtos (aluguel, energia, serviços, impostos, recorrências, provisões). Compras geram parcelas automáticas em FIN_PAGAR.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_TITULO` | ID Título | input | text | Sim | Identificador único do título avulso (ex.: PAG-0001). |  |  |
| `DATA_EMISSAO` | Data de emissão | input | date | Sim | Data de emissão/competência da despesa. |  |  |
| `ID_FORNECEDOR` | ID Fornecedor | input | text |  | Fornecedor relacionado (opcional). |  | COM_FORNECEDORES.ID_FORNECEDOR |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição da despesa. |  |  |
| `ID_CATEGORIA` | ID Categoria | input | text | Sim | Categoria financeira (grupo Custo, Despesa, Investimento etc.). |  | 00_CATEGORIAS.ID_CATEGORIA |
| `ID_CENTRO_CUSTO` | ID Centro de custo | input | text |  | Centro de custo (opcional). |  | 00_CENTROS_CUSTO.ID_CENTRO_CUSTO |
| `ID_CONTA` | ID Conta de pagamento | input | text |  | Conta sugerida para pagamento (opcional). |  | 00_CONTAS.ID_CONTA |
| `DOCUMENTO` | Documento | input | text |  | Número do documento/boleto. |  |  |
| `VENCIMENTO` | Vencimento | input | date | Sim | Data de vencimento. |  |  |
| `VALOR_ORIGINAL` | Valor original (R$) | input | money | Sim | Valor original do título. |  |  |
| `DESCONTO` | Desconto (R$) | input | money |  | Desconto obtido. |  |  |
| `JUROS` | Juros (R$) | input | money |  | Juros incorridos. |  |  |
| `MULTA` | Multa (R$) | input | money |  | Multa incorrida. |  |  |
| `CANCELADO` | Cancelado? | input | text |  | Sim para cancelar o título. |  |  |
| `RECORRENTE` | Recorrente? | input | text |  | Sim para despesas recorrentes (controle gerencial). |  |  |
| `PERIODICIDADE` | Periodicidade | input | text |  | Mensal, Quinzenal, Semanal, Anual ou Única. |  |  |
| `PROVISAO` | Provisão? | input | text |  | Sim para provisão gerencial (estimativa). |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `FORNECEDOR` | Fornecedor | formula | text |  | Razão social do fornecedor (lookup). |  |  |
| `VALOR_ATUAL` | Valor atual (R$) | formula | money |  | Valor original − desconto + juros + multa. |  |  |
| `VALOR_PAGO` | Pago (R$) | formula | money |  | Soma dos pagamentos vinculados ao título. |  |  |
| `SALDO` | Saldo (R$) | formula | money |  | Valor atual − pago. |  |  |
| `SITUACAO` | Situação | formula | text |  | Pago, Vencido, Parcial, Em aberto ou Cancelado. |  |  |
| `DIAS_ATRASO` | Dias de atraso | formula | int |  | Dias corridos de atraso. |  |  |
| `JUROS_MULTA_EST` | Juros/multa estimados (R$) | formula | money |  | Encargos estimados conforme parâmetros configuráveis. |  |  |
| `GRUPO_CATEGORIA` | Grupo da categoria | formula | text |  | Grupo financeiro da categoria (lookup). |  |  |
| `ANO` | Ano | formula | int |  | Ano da emissão. |  |  |
| `MES` | Mês | formula | int |  | Mês da emissão. |  |  |

### FIN_PAGAMENTOS — PAGAMENTOS

**Objetivo:** Baixas de títulos a pagar. Cada linha representa um pagamento (total ou parcial) vinculado a um ID_TITULO. Alimenta fluxo de caixa, conciliação e DRE de caixa.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_PAGAMENTO` | ID Pagamento | input | text | Sim | Identificador único do pagamento (ex.: PG-0001). |  |  |
| `DATA` | Data do pagamento | input | date | Sim | Data em que o valor saiu da conta. |  |  |
| `ID_TITULO` | ID Título | input | text | Sim | Título pago: ID_TITULO de FIN_PAGAR (ex.: CMP-0001-01) ou FIN_PAGAR_AVULSO (ex.: PAG-0001). |  |  |
| `TITULO_VALIDO` | Título válido? | formula | text |  | Confere se o título existe em FIN_PAGAR ou FIN_PAGAR_AVULSO. |  |  |
| `ID_CONTA` | ID Conta | input | text | Sim | Conta de caixa/banco que pagou o valor. |  | 00_CONTAS.ID_CONTA |
| `FORMA_PAGAMENTO` | Forma de pagamento | input | text |  | Forma utilizada. |  |  |
| `VALOR` | Valor pago (R$) | input | money | Sim | Valor efetivamente pago. |  |  |
| `CONCILIADO` | Conciliado? | input | text |  | Sim quando conferido com o extrato. |  |  |
| `OBSERVACAO` | Observação | input | geral |  | Detalhes do pagamento. |  |  |

### FIN_MOV_CAIXA — MOVIMENTOS DE CAIXA AVULSOS

**Objetivo:** Entradas e saídas de caixa não vinculadas a títulos (aportes, retiradas, tarifas, rendimentos, ajustes de caixa). Alimentam o saldo das contas e o fluxo de caixa; não entram no DRE de competência.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_MOVIMENTO` | ID Movimento | input | text | Sim | Identificador único do movimento de caixa (ex.: MC-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data do movimento. |  |  |
| `ID_CONTA` | ID Conta | input | text | Sim | Conta de caixa/banco movimentada. |  | 00_CONTAS.ID_CONTA |
| `TIPO` | Tipo | input | text | Sim | Entrada ou Saída. |  |  |
| `DESCRICAO` | Descrição | input | geral | Sim | Histórico do movimento (ex.: aporte, retirada, tarifa). |  |  |
| `ID_CATEGORIA` | ID Categoria | input | text |  | Categoria financeira (opcional). |  | 00_CATEGORIAS.ID_CATEGORIA |
| `ID_CENTRO_CUSTO` | ID Centro de custo | input | text |  | Centro de custo (opcional). |  | 00_CENTROS_CUSTO.ID_CENTRO_CUSTO |
| `VALOR` | Valor (R$) | input | money | Sim | Valor do movimento (sempre positivo). |  |  |
| `DOCUMENTO` | Documento | input | text |  | Documento/comprovante. |  |  |
| `CONCILIADO` | Conciliado? | input | text |  | Sim quando conferido com o extrato. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `EFEITO` | Efeito no caixa (R$) | formula | money |  | Entrada positiva; Saída negativa. |  |  |
| `ANO` | Ano | formula | int |  | Ano do movimento. |  |  |
| `MES` | Mês | formula | int |  | Mês do movimento. |  |  |

### FIN_TRANSFERENCIAS — TRANSFERÊNCIAS ENTRE CONTAS

**Objetivo:** Transferências internas entre contas. Saem da conta de origem e entram na conta de destino, sem alterar o saldo total consolidado.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_TRANSFERENCIA` | ID Transferência | input | text | Sim | Identificador único da transferência (ex.: TR-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data da transferência. |  |  |
| `ID_CONTA_ORIGEM` | ID Conta origem | input | text | Sim | Conta de saída. |  | 00_CONTAS.ID_CONTA |
| `ID_CONTA_DESTINO` | ID Conta destino | input | text | Sim | Conta de entrada (deve ser diferente da origem). |  | 00_CONTAS.ID_CONTA |
| `VALOR` | Valor (R$) | input | money | Sim | Valor transferido. |  |  |
| `DESCRICAO` | Descrição | input | geral |  | Motivo da transferência. |  |  |
| `CONCILIADO` | Conciliado? | input | text |  | Sim quando conferido nos extratos. |  |  |
| `VALIDA` | Contas diferentes? | formula | text |  | Alerta quando origem e destino são a mesma conta. |  |  |

### FIN_SALDOS_CONTAS — SALDOS POR CONTA

**Objetivo:** Saldo calculado de cada conta (espelha 00_CONTAS na mesma linha): saldo inicial + recebimentos + movimentos de caixa + transferências − pagamentos. O saldo disponível do dashboard é a soma desta coluna.

**Observações:** Planilha calculada. Informe saldos iniciais em 00_CONTAS. Lançamentos sem conciliação aparecem na última coluna.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_CONTA` | ID Conta | formula | text |  | Espelho do ID em 00_CONTAS. |  |  |
| `NOME` | Nome da conta | formula | geral |  | Espelho do nome da conta. |  |  |
| `TIPO` | Tipo | formula | geral |  | Espelho do tipo. |  |  |
| `SALDO_INICIAL` | Saldo inicial (R$) | formula | money |  | Saldo inicial informado em 00_CONTAS. |  |  |
| `ENTRADAS` | Entradas (R$) | formula | money |  | Recebimentos + entradas manuais de caixa + transferências recebidas. |  |  |
| `SAIDAS` | Saídas (R$) | formula | money |  | Pagamentos + saídas manuais de caixa + transferências enviadas. |  |  |
| `SALDO_CALCULADO` | Saldo calculado (R$) | formula | money |  | Saldo inicial + entradas − saídas. |  |  |
| `PENDENTE_CONCILIACAO` | Pendente de conciliação (R$) | formula | money |  | Soma de recebimentos, pagamentos e movimentos de caixa ainda não marcados como conciliados. |  |  |

### FIN_ORCAMENTO — ORÇAMENTO EMPRESARIAL — PREVISTO X REALIZADO

**Objetivo:** Orçamento mensal por tipo (Receita/Despesa) e categoria. O realizado é calculado a partir dos pedidos faturados, receitas avulsas e despesas avulsas do grupo Despesa.

**Observações:** Para despesa, informe ID_CATEGORIA; o realizado soma FIN_PAGAR_AVULSO do grupo Despesa daquela categoria no mês (situação diferente de Cancelado).

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_ORCAMENTO` | ID Orçamento | input | text | Sim | Identificador único da linha de orçamento (ex.: ORC-001). |  |  |
| `ANO` | Ano | input | int | Sim | Ano do orçamento. |  |  |
| `MES` | Mês (1-12) | input | int | Sim | Mês do orçamento. |  |  |
| `TIPO` | Tipo | input | text | Sim | Receita ou Despesa. |  |  |
| `ID_CATEGORIA` | ID Categoria | input | text |  | Categoria financeira (obrigatória para Despesa; opcional para Receita). |  | 00_CATEGORIAS.ID_CATEGORIA |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição da linha orçamentária. |  |  |
| `VALOR_ORCADO` | Valor orçado (R$) | input | money | Sim | Valor planejado para o mês. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Premissas e comentários. |  |  |
| `VALOR_REALIZADO` | Realizado (R$) | formula | money |  | Realizado conforme o tipo: Receita = pedidos faturados + receitas avulsas (emitidas no mês); Despesa = títulos avulsos do grupo Despesa da categoria informada. |  |  |
| `VARIACAO` | Variação (R$) | formula | money |  | Realizado − orçado. Para despesa, positivo significa gasto acima do orçado. |  |  |
| `ATINGIMENTO` | Atingimento | formula | pct |  | Realizado ÷ orçado. |  |  |

### SRV_ORDENS — ORDENS DE SERVIÇO

**Objetivo:** Ordens de serviço e atendimentos: abertura, responsável, prazo, aprovação, horas e materiais apontados, receita, custo, resultado e margem.

**Observações:** Aponte horas e materiais em SRV_APONTAMENTOS usando o ID_OS. O custo e a margem são calculados automaticamente.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_OS` | ID OS | input | text | Sim | Identificador único da ordem de serviço (ex.: OS-0001). |  |  |
| `DATA_ABERTURA` | Data de abertura | input | date | Sim | Data de abertura da OS. |  |  |
| `ID_CLIENTE` | ID Cliente | input | text | Sim | Cliente da OS. |  | CRM_CLIENTES.ID_CLIENTE |
| `ID_SERVICO` | Código do serviço | input | text |  | Serviço do catálogo (opcional). |  | VEN_SERVICOS.CODIGO_SERVICO |
| `DESCRICAO` | Descrição / solicitação | input | geral | Sim | Descrição do serviço solicitado. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Técnico/responsável pela execução. |  |  |
| `PRIORIDADE` | Prioridade | input | text |  | Prioridade da OS. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da OS. |  |  |
| `DATA_PREVISAO` | Previsão de conclusão | input | date |  | Prazo previsto de conclusão. |  |  |
| `DATA_CONCLUSAO` | Data de conclusão | input | date |  | Data efetiva de conclusão. |  |  |
| `HORAS_ESTIMADAS` | Horas estimadas | input | hours |  | Horas estimadas para execução. |  |  |
| `VALOR_COBRADO` | Valor cobrado (R$) | input | money |  | Receita cobrada do cliente pela OS. |  |  |
| `ID_CENTRO_CUSTO` | ID Centro de custo | input | text |  | Centro de custo (opcional). |  | 00_CENTROS_CUSTO.ID_CENTRO_CUSTO |
| `APROVACAO` | Aprovação do cliente | input | text |  | Sim/Não para aprovação formal do cliente. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `HORAS_APONTADAS` | Horas apontadas | formula | hours |  | Soma das horas apontadas (tipo Hora) em SRV_APONTAMENTOS. |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Custo de horas e materiais apontados. |  |  |
| `RESULTADO` | Resultado (R$) | formula | money |  | Valor cobrado − custo total. |  |  |
| `MARGEM` | Margem | formula | pct |  | Resultado ÷ valor cobrado. |  |  |
| `DIAS_EXECUCAO` | Dias de execução | formula | int |  | Dias entre a abertura e a conclusão (ou a data de referência). |  |  |
| `SITUACAO_PRAZO` | Situação do prazo | formula | text |  | No prazo, Atrasada, Concluída com atraso ou Cancelada. |  |  |

### SRV_APONTAMENTOS — APONTAMENTOS DE SERVIÇOS

**Objetivo:** Horas trabalhadas, materiais utilizados e outros custos por ordem de serviço.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_APONTAMENTO` | ID Apontamento | input | text | Sim | Identificador único do apontamento (ex.: AP-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data do apontamento. |  |  |
| `ID_OS` | ID OS | input | text | Sim | Ordem de serviço relacionada. |  | SRV_ORDENS.ID_OS |
| `TIPO` | Tipo | input | text | Sim | Hora, Material, Deslocamento ou Outro. |  |  |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição do trabalho/material. |  |  |
| `QUANTIDADE` | Quantidade | input | qty | Sim | Horas ou quantidade de material. |  |  |
| `CUSTO_UNITARIO` | Custo unitário (R$) | input | money |  | Custo por hora/unidade. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Profissional responsável. |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Quantidade × custo unitário. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### PRJ_PROJETOS — PROJETOS

**Objetivo:** Projetos com orçamento, prazos, responsável e indicadores consolidados das tarefas (horas, custo, conclusão, atrasos e resultado estimado).

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_PROJETO` | ID Projeto | input | text | Sim | Identificador único do projeto (ex.: PRJ-001). |  |  |
| `NOME` | Nome do projeto | input | geral | Sim | Nome do projeto. |  |  |
| `ID_CLIENTE` | ID Cliente | input | text |  | Cliente relacionado (opcional). |  | CRM_CLIENTES.ID_CLIENTE |
| `RESPONSAVEL` | Responsável | input | geral |  | Gestor do projeto. |  |  |
| `DATA_INICIO` | Data de início | input | date |  | Data de início. |  |  |
| `DATA_FIM_PREVISTA` | Fim previsto | input | date |  | Data prevista de término. |  |  |
| `DATA_FIM_REAL` | Fim real | input | date |  | Data efetiva de término. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação do projeto. |  |  |
| `ORCAMENTO` | Orçamento (R$) | input | money |  | Orçamento aprovado do projeto. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `HORAS_TAREFAS` | Horas realizadas | formula | hours |  | Soma das horas realizadas nas tarefas do projeto. |  |  |
| `CUSTO_TAREFAS` | Custo das tarefas (R$) | formula | money |  | Soma dos custos realizados das tarefas. |  |  |
| `PERCENTUAL_CONCLUIDO` | Concluído | formula | pct |  | Média do percentual de conclusão das tarefas do projeto. |  |  |
| `RESULTADO_ESTIMADO` | Resultado estimado (R$) | formula | money |  | Orçamento − custo das tarefas. |  |  |
| `TAREFAS_ATRASADAS` | Tarefas atrasadas | formula | int |  | Quantidade de tarefas atrasadas do projeto. |  |  |
| `DIAS_RESTANTES` | Dias restantes | formula | int |  | Fim previsto − data de referência (para projetos abertos). |  |  |

### PRJ_TAREFAS — TAREFAS DE PROJETOS

**Objetivo:** Tarefas dos projetos e também base de produtividade por responsável (PES_COLABORADORES). O responsável deve usar o mesmo nome do colaborador.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_TAREFA` | ID Tarefa | input | text | Sim | Identificador único da tarefa (ex.: TRF-0001). |  |  |
| `ID_PROJETO` | ID Projeto | input | text | Sim | Projeto da tarefa. |  | PRJ_PROJETOS.ID_PROJETO |
| `TITULO` | Título | input | geral | Sim | Título da tarefa. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável (nome igual ao cadastro em PES_COLABORADORES para produtividade). |  |  |
| `PRIORIDADE` | Prioridade | input | text |  | Prioridade. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da tarefa. |  |  |
| `DATA_INICIO` | Início | input | date |  | Data de início. |  |  |
| `PRAZO` | Prazo | input | date |  | Prazo da tarefa. |  |  |
| `DATA_CONCLUSAO` | Conclusão | input | date |  | Data de conclusão. |  |  |
| `HORAS_ESTIMADAS` | Horas estimadas | input | hours |  | Horas estimadas. |  |  |
| `HORAS_REALIZADAS` | Horas realizadas | input | hours |  | Horas realizadas. |  |  |
| `CUSTO_REALIZADO` | Custo realizado (R$) | input | money |  | Custo realizado da tarefa. |  |  |
| `PERCENTUAL` | Percentual concluído | input | pct |  | Percentual de conclusão (0% a 100%). |  |  |
| `ATRASADA` | Atrasada? | formula | text |  | Sim quando o prazo venceu e a tarefa não foi concluída/cancelada. |  |  |
| `DIAS_ATRASO` | Dias de atraso | formula | int |  | Dias corridos de atraso. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### PRO_FICHAS — FICHAS TÉCNICAS (BOM)

**Objetivo:** Estrutura de materiais (ficha técnica) por produto acabado: componentes, quantidades, perdas e custo. Alimenta o custo planejado das ordens de produção.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_FICHA` | ID Ficha | input | text | Sim | Identificador único da linha da ficha técnica (ex.: FT-0001). |  |  |
| `CODIGO_PRODUTO` | Produto acabado | input | text | Sim | Produto acabado (código em VEN_PRODUTOS). |  | VEN_PRODUTOS.CODIGO |
| `CODIGO_COMPONENTE` | Componente / matéria-prima | input | text | Sim | Componente (código em VEN_PRODUTOS). |  | VEN_PRODUTOS.CODIGO |
| `QUANTIDADE_POR_UNIDADE` | Quantidade por unidade | input | qty | Sim | Quantidade do componente para produzir 1 unidade do produto acabado. |  |  |
| `PERDA_PERCENTUAL` | Perda estimada (%) | input | pct |  | Percentual de perda/rendimento do componente. |  |  |
| `UNIDADE` | Unidade | input | text |  | Unidade do componente. |  |  |
| `CUSTO_UNITARIO` | Custo unitário (R$) | formula | money |  | Custo médio do componente (ou custo cadastrado). |  |  |
| `CUSTO_COMPONENTE` | Custo do componente (R$) | formula | money |  | Quantidade × (1 + perda) × custo unitário. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### PRO_ORDENS — ORDENS DE PRODUÇÃO

**Objetivo:** Ordens de produção com custo planejado pela ficha técnica, consumo real, mão de obra, outros custos, rendimento e variação. Ordens concluídas dão entrada do produto acabado em EST_SALDOS.

**Observações:** Registre os materiais efetivamente consumidos em PRO_CONSUMOS. A quantidade produzida entra no estoque quando a OP é marcada como Concluída.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_OP` | ID Ordem de produção | input | text | Sim | Identificador único da ordem de produção (ex.: OP-0001). |  |  |
| `DATA_ABERTURA` | Data de abertura | input | date | Sim | Data de abertura da OP. |  |  |
| `CODIGO_PRODUTO` | Produto acabado | input | text | Sim | Produto a ser produzido (código em VEN_PRODUTOS). |  | VEN_PRODUTOS.CODIGO |
| `QUANTIDADE_PLANEJADA` | Quantidade planejada | input | qty | Sim | Quantidade planejada de produção. |  |  |
| `QUANTIDADE_PRODUZIDA` | Quantidade produzida | input | qty |  | Quantidade efetivamente produzida (entra no estoque quando Concluída). |  |  |
| `PERDAS` | Perdas (qtd) | input | qty |  | Quantidade perdida/refugada. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da OP. 'Concluída' dá entrada do produto acabado no estoque. |  |  |
| `DATA_PREVISTA` | Previsão de conclusão | input | date |  | Previsão de término. |  |  |
| `DATA_CONCLUSAO` | Data de conclusão | input | date |  | Data efetiva de conclusão. |  |  |
| `ID_DEPOSITO` | ID Depósito de entrada | input | text |  | Depósito de entrada do produto acabado (opcional). |  | EST_DEPOSITOS.ID_DEPOSITO |
| `CUSTO_MAO_OBRA` | Mão de obra (R$) | input | money |  | Custo da mão de obra direta da OP. |  |  |
| `CUSTO_OUTROS` | Outros custos (R$) | input | money |  | Energia, embalagem, terceiros etc. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `CUSTO_MATERIAL_PLANEJADO` | Custo material planejado (R$) | formula | money |  | Quantidade planejada × custo da ficha técnica por unidade. |  |  |
| `CUSTO_MATERIAL_REAL` | Custo material real (R$) | formula | money |  | Soma dos consumos reais registrados em PRO_CONSUMOS. |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Material real + mão de obra + outros custos. |  |  |
| `CUSTO_POR_UNIDADE` | Custo por unidade (R$) | formula | money |  | Custo total ÷ quantidade produzida. |  |  |
| `RENDIMENTO` | Rendimento | formula | pct |  | Quantidade produzida ÷ quantidade planejada. |  |  |
| `VARIACAO_MATERIAL` | Variação de material (R$) | formula | money |  | Custo real − custo planejado de material (positivo = custo acima do previsto). |  |  |

### PRO_CONSUMOS — CONSUMOS DE PRODUÇÃO

**Objetivo:** Materiais efetivamente consumidos por ordem de produção. Reduzem o saldo dos componentes em EST_SALDOS e compõem o custo real da OP.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_CONSUMO` | ID Consumo | input | text | Sim | Identificador único do consumo (ex.: CS-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data do consumo. |  |  |
| `ID_OP` | ID Ordem de produção | input | text | Sim | OP relacionada. |  | PRO_ORDENS.ID_OP |
| `CODIGO_COMPONENTE` | Componente | input | text | Sim | Componente consumido (código em VEN_PRODUTOS). |  | VEN_PRODUTOS.CODIGO |
| `QUANTIDADE` | Quantidade consumida | input | qty | Sim | Quantidade efetivamente consumida. |  |  |
| `CUSTO_UNITARIO` | Custo unitário (R$) | input | money | Sim | Custo unitário do componente. |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Quantidade × custo unitário. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### MKT_CAMPANHAS — CAMPANHAS DE MARKETING

**Objetivo:** Campanhas, canais, investimento, leads, conversões, receita atribuída, CPL, CAC, ROI e ROAS. Tudo calculado a partir do CRM e dos pedidos, sem integração online.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_CAMPANHA` | ID Campanha | input | text | Sim | Identificador único da campanha (ex.: CMP-MKT-01). |  |  |
| `NOME` | Nome da campanha | input | geral | Sim | Nome da campanha. |  |  |
| `CANAL` | Canal | input | text | Sim | Canal de marketing. |  |  |
| `DATA_INICIO` | Início | input | date |  | Início da campanha. |  |  |
| `DATA_FIM` | Fim | input | date |  | Fim da campanha. |  |  |
| `INVESTIMENTO` | Investimento (R$) | input | money | Sim | Valor investido na campanha. |  |  |
| `ORCAMENTO` | Orçamento (R$) | input | money |  | Orçamento aprovado para a campanha. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação da campanha. |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pela campanha. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `LEADS_GERADOS` | Leads gerados | formula | int |  | Leads do CRM atribuídos à campanha. |  |  |
| `CONVERSOES` | Conversões | formula | int |  | Leads da campanha com situação Convertido. |  |  |
| `TAXA_CONVERSAO` | Taxa de conversão | formula | pct |  | Conversões ÷ leads gerados. |  |  |
| `RECEITA_ATRIBUIDA` | Receita atribuída (R$) | formula | money |  | Receita líquida de pedidos faturados/entregues vinculados à campanha. |  |  |
| `CUSTO_POR_LEAD` | Custo por lead (R$) | formula | money |  | Investimento ÷ leads gerados. |  |  |
| `CAC` | CAC (R$) | formula | money |  | Investimento ÷ conversões (custo de aquisição). |  |  |
| `ROI` | ROI | formula | pct |  | (Receita atribuída − investimento) ÷ investimento (receita antes de custos). |  |  |
| `ROAS` | ROAS | formula | qty |  | Receita atribuída ÷ investimento (retorno por real investido). |  |  |
| `STATUS_ORCAMENTO` | Orçamento | formula | text |  | Compara investimento realizado com o orçamento. |  |  |

### PES_COLABORADORES — COLABORADORES E PRESTADORES

**Objetivo:** Controle gerencial de colaboradores, prestadores, departamentos, funções, custo mensal, horas, produtividade em tarefas, ausências e reembolsos. NÃO substitui folha de pagamento oficial nem sistema trabalhista legal.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_COLABORADOR` | ID Colaborador | input | text | Sim | Identificador único do colaborador/prestador (ex.: COL-001). |  |  |
| `NOME` | Nome | input | geral | Sim | Nome completo (use o mesmo nome como responsável em tarefas para produtividade). |  |  |
| `TIPO` | Tipo de vínculo | input | text | Sim | Colaborador, Prestador, Estagiário ou Sócio. |  |  |
| `DEPARTAMENTO` | Departamento | input | geral |  | Departamento/área. |  |  |
| `FUNCAO` | Função | input | geral |  | Cargo/função gerencial. |  |  |
| `EMAIL` | E-mail | input | geral |  | E-mail. |  |  |
| `TELEFONE` | Telefone | input | text |  | Telefone. |  |  |
| `DATA_ADMISSAO` | Data de admissão/início | input | date |  | Data de início. |  |  |
| `CUSTO_MENSAL` | Custo mensal (R$) | input | money |  | Custo mensal gerencial (salário/contrato + encargos estimados). |  |  |
| `STATUS` | Situação | input | text | Sim | Situação do cadastro. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `HORAS_REGISTRADAS` | Horas registradas | formula | hours |  | Soma das horas em PES_HORAS. |  |  |
| `CUSTO_HORAS` | Custo das horas (R$) | formula | money |  | Custo estimado das horas registradas. |  |  |
| `TAREFAS_ABERTAS` | Tarefas abertas | formula | int |  | Tarefas pendentes/em andamento atribuídas ao nome do colaborador. |  |  |
| `TAREFAS_CONCLUIDAS` | Tarefas concluídas | formula | int |  | Tarefas concluídas atribuídas ao nome do colaborador. |  |  |
| `TAXA_CONCLUSAO` | Taxa de conclusão | formula | pct |  | Tarefas concluídas ÷ (abertas + concluídas). |  |  |
| `AUSENCIAS_DIAS` | Dias de ausência | formula | int |  | Soma dos dias de ausência registrados. |  |  |
| `REEMBOLSOS_PENDENTES` | Reembolsos pendentes (R$) | formula | money |  | Valor de reembolsos/adiantamentos com situação Pendente. |  |  |

### PES_HORAS — APONTAMENTO DE HORAS

**Objetivo:** Horas trabalhadas por colaborador/prestador, com projeto/OS opcional e custo estimado pela taxa horária derivada do custo mensal.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_HORA` | ID Hora | input | text | Sim | Identificador único do apontamento (ex.: HR-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data do apontamento. |  |  |
| `ID_COLABORADOR` | ID Colaborador | input | text | Sim | Colaborador/prestador. |  | PES_COLABORADORES.ID_COLABORADOR |
| `ID_PROJETO` | ID Projeto | input | text |  | Projeto relacionado (opcional). |  | PRJ_PROJETOS.ID_PROJETO |
| `ID_OS` | ID OS | input | text |  | Ordem de serviço relacionada (opcional). |  | SRV_ORDENS.ID_OS |
| `TIPO` | Tipo de hora | input | text |  | Hora normal, extra, interna ou de projeto. |  |  |
| `HORAS` | Horas | input | hours | Sim | Quantidade de horas. |  |  |
| `DESCRICAO` | Descrição | input | geral |  | Atividade realizada. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `CUSTO_HORA` | Custo/hora (R$) | formula | money |  | Custo mensal ÷ (CFG_DIAS_UTEIS × 8 horas). |  |  |
| `CUSTO_TOTAL` | Custo total (R$) | formula | money |  | Horas × custo/hora. |  |  |

### PES_AUSENCIAS — AUSÊNCIAS

**Objetivo:** Registro gerencial de férias, faltas, atestados, licenças e folgas. Não substitui controles legais/trabalhistas oficiais.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_AUSENCIA` | ID Ausência | input | text | Sim | Identificador único da ausência (ex.: AU-0001). |  |  |
| `ID_COLABORADOR` | ID Colaborador | input | text | Sim | Colaborador ausente. |  | PES_COLABORADORES.ID_COLABORADOR |
| `TIPO` | Tipo | input | text | Sim | Férias, falta, atestado, licença, folga ou outro. |  |  |
| `DATA_INICIO` | Início | input | date | Sim | Primeiro dia da ausência. |  |  |
| `DATA_FIM` | Fim | input | date | Sim | Último dia da ausência. |  |  |
| `DIAS` | Dias | formula | int |  | Dias corridos inclusivos entre início e fim. |  |  |
| `MOTIVO` | Motivo | input | geral |  | Motivo/observação. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### PES_REEMBOLSOS — REEMBOLSOS E ADIANTAMENTOS

**Objetivo:** Controle gerencial de reembolsos, adiantamentos e ajudas de custo, com situação e data de pagamento.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_REEMBOLSO` | ID Reembolso | input | text | Sim | Identificador único (ex.: RB-0001). |  |  |
| `DATA` | Data | input | date | Sim | Data da despesa/solicitação. |  |  |
| `ID_COLABORADOR` | ID Colaborador | input | text | Sim | Colaborador/prestador. |  | PES_COLABORADORES.ID_COLABORADOR |
| `TIPO` | Tipo | input | text | Sim | Reembolso, adiantamento, ajuda de custo ou outro. |  |  |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição da despesa/adiantamento. |  |  |
| `VALOR` | Valor (R$) | input | money | Sim | Valor solicitado. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação do reembolso. |  |  |
| `DATA_PAGAMENTO` | Data do pagamento | input | date |  | Data do reembolso efetivo. |  |  |
| `COMPROVANTE` | Comprovante (caminho local) | input | geral |  | Caminho local do comprovante. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |

### DOC_DOCUMENTOS — GESTÃO DOCUMENTAL

**Objetivo:** Registro de contratos, propostas, comprovantes, certidões e documentos de clientes/fornecedores, com vencimentos, alertas e link local para o arquivo. Nenhum arquivo é enviado para a nuvem.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_DOCUMENTO` | ID Documento | input | text | Sim | Identificador único do documento (ex.: DOC-0001). |  |  |
| `CATEGORIA` | Categoria | input | text | Sim | Categoria documental. |  |  |
| `TITULO` | Título / descrição | input | geral | Sim | Título ou descrição do documento. |  |  |
| `PARTE_RELACIONADA` | Parte relacionada | input | geral |  | Cliente, fornecedor, colaborador ou órgão relacionado. |  |  |
| `ID_CLIENTE` | ID Cliente | input | text |  | Cliente relacionado (opcional). |  | CRM_CLIENTES.ID_CLIENTE |
| `ID_FORNECEDOR` | ID Fornecedor | input | text |  | Fornecedor relacionado (opcional). |  | COM_FORNECEDORES.ID_FORNECEDOR |
| `NUMERO` | Número do documento | input | text |  | Número/referência. |  |  |
| `DATA_EMISSAO` | Data de emissão | input | date |  | Data de emissão/assinatura. |  |  |
| `DATA_VALIDADE` | Validade / vencimento | input | date |  | Validade ou vencimento (opcional). |  |  |
| `ARQUIVO_LOCAL` | Arquivo local (caminho) | input | geral |  | Caminho local do arquivo (ex.: C:\Documentos\contrato.pdf ou /home/usuario/contrato.pdf). |  |  |
| `RESPONSAVEL` | Responsável | input | geral |  | Responsável pela guarda/renovação. |  |  |
| `ARQUIVADO` | Arquivado? | input | text |  | Sim para documentos arquivados (fora dos alertas). |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `DIAS_PARA_VENCER` | Dias para vencer | formula | int |  | Validade − data de referência. |  |  |
| `SITUACAO_DOC` | Situação | formula | text |  | Vigente, A vencer, Vencido, Sem validade ou Arquivado. |  |  |
| `LINK` | Abrir arquivo | formula | text |  | Link local para o arquivo informado em ARQUIVO_LOCAL (quando preenchido). |  |  |

### FIS_DOCUMENTOS — DOCUMENTOS FISCAIS — CONTROLE GERENCIAL

**Objetivo:** Registro gerencial de NF-e, NFS-e, NFC-e, CT-e e outros documentos recebidos/emitidos, com tributos destacados e alíquota efetiva. O Korvetlia Suite NÃO emite documentos fiscais, NÃO transmite declarações e NÃO substitui a escrita fiscal oficial.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_DOC_FISCAL` | ID Documento fiscal | input | text | Sim | Identificador único do registro (ex.: DF-0001). |  |  |
| `TIPO` | Tipo | input | text | Sim | NF-e, NFS-e, NFC-e, CT-e, Recibo ou Outro (apenas referência/controle). |  |  |
| `NUMERO` | Número | input | text |  | Número do documento. |  |  |
| `SERIE` | Série | input | text |  | Série. |  |  |
| `CHAVE_ACESSO` | Chave de acesso | input | text |  | Chave de acesso (44 dígitos) quando aplicável. |  |  |
| `DATA_EMISSAO` | Data de emissão | input | date | Sim | Data de emissão do documento. |  |  |
| `ID_FORNECEDOR` | ID Fornecedor | input | text |  | Fornecedor/emitente relacionado (opcional). |  | COM_FORNECEDORES.ID_FORNECEDOR |
| `ID_CLIENTE` | ID Cliente | input | text |  | Cliente relacionado (opcional). |  | CRM_CLIENTES.ID_CLIENTE |
| `ID_COMPRA` | ID Compra | input | text |  | Compra relacionada (opcional). |  | COM_COMPRAS.ID_COMPRA |
| `CNPJ_EMITENTE` | CNPJ do emitente | input | text |  | CNPJ do emitente (14 dígitos). |  |  |
| `VALOR_TOTAL` | Valor total (R$) | input | money | Sim | Valor total do documento. |  |  |
| `BASE_CALCULO` | Base de cálculo (R$) | input | money |  | Base de cálculo dos tributos. |  |  |
| `ICMS` | ICMS (R$) | input | money |  | Valor de ICMS destacado. |  |  |
| `ISS` | ISS (R$) | input | money |  | Valor de ISS destacado. |  |  |
| `PIS` | PIS (R$) | input | money |  | Valor de PIS. |  |  |
| `COFINS` | COFINS (R$) | input | money |  | Valor de COFINS. |  |  |
| `IRRF` | IRRF (R$) | input | money |  | Valor de IRRF retido. |  |  |
| `INSS` | INSS (R$) | input | money |  | Valor de INSS retido. |  |  |
| `OUTROS_TRIBUTOS` | Outros tributos (R$) | input | money |  | Outros tributos/encargos. |  |  |
| `STATUS` | Situação | input | text | Sim | Situação do documento. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `TOTAL_TRIBUTOS` | Total de tributos (R$) | formula | money |  | Soma dos tributos destacados no documento. |  |  |
| `ALIQUOTA_EFETIVA` | Alíquota efetiva | formula | pct |  | Total de tributos ÷ valor total. |  |  |

### FIS_OBRIGACOES — OBRIGAÇÕES FISCAIS E GUIA DE CONTROLE

**Objetivo:** Controle gerencial de obrigações tributárias, vencimentos, estimativas, pagamentos e guias locais. Não gera guias oficiais nem transmite declarações; valores e parâmetros devem ser validados por profissional contábil.

| Chave | Cabeçalho | Tipo | Formato | Obrigatório | Descrição | Exemplo | Relação |
|---|---|---|---|---|---|---|---|
| `ID_OBRIGACAO` | ID Obrigação | input | text | Sim | Identificador único (ex.: OB-0001). |  |  |
| `TIPO` | Tipo | input | text | Sim | Tipo de obrigação tributária/gerencial. |  |  |
| `DESCRICAO` | Descrição | input | geral | Sim | Descrição da obrigação. |  |  |
| `REGIME` | Regime tributário | input | text |  | Regime aplicável. |  |  |
| `COMPETENCIA` | Competência | input | date |  | Mês de competência (qualquer data do mês). |  |  |
| `VENCIMENTO` | Vencimento | input | date | Sim | Data de vencimento. |  |  |
| `VALOR_ESTIMADO` | Valor estimado (R$) | input | money |  | Valor estimado/configurado da obrigação. |  |  |
| `DATA_PAGAMENTO` | Data do pagamento | input | date |  | Data do pagamento efetivo. |  |  |
| `VALOR_PAGO` | Valor pago (R$) | input | money |  | Valor efetivamente pago. |  |  |
| `GUIA_ARQUIVO` | Guia (caminho local) | input | geral |  | Caminho local da guia/comprovante. |  |  |
| `OBSERVACOES` | Observações | input | geral |  | Informações complementares. |  |  |
| `DIAS_PARA_VENCER` | Dias para vencer | formula | int |  | Vencimento − data de referência. |  |  |
| `SITUACAO` | Situação | formula | text |  | Paga, Atrasada, A vencer ou Pendente. |  |  |
| `LINK_GUIA` | Abrir guia | formula | text |  | Link local para a guia/comprovante. |  |  |

## Parâmetros de configuração (00_CONFIG)

| Nome definido | Parâmetro | Valor padrão | Unidade | Descrição |
|---|---|---|---|---|
| `DATA_REFERENCIA` | Data de referência | `=TODAY()` | Data | Data-base para vencimentos, atrasos e indicadores. Por padrão usa TODAY(); pode ser sobrescrita manualmente. |
| `CFG_MOEDA` | Moeda principal | `R$` | Texto | Símbolo da moeda principal do sistema. |
| `CFG_ANO` | Ano de referência | `=YEAR(DATA_REFERENCIA)` | Ano | Ano-base dos gráficos, DRE e planejamento. |
| `CFG_PERIODO_INICIO` | Início do período padrão | `=DATE(YEAR(DATA_REFERENCIA),1,1)` | Data | Data inicial sugerida nos filtros dos dashboards. |
| `CFG_PERIODO_FIM` | Fim do período padrão | `=DATA_REFERENCIA` | Data | Data final sugerida nos filtros dos dashboards. |
| `CFG_META_FAT` | Meta anual de faturamento | `0` | R$ | Meta anual de faturamento bruto (0 = sem meta definida). |
| `CFG_META_MARGEM` | Meta de margem bruta | `0.2` | % | Margem bruta desejada para comparação gerencial. |
| `CFG_JUROS_MORA` | Juros de mora mensal | `0.02` | % a.m. | Parâmetro gerencial para estimar encargos em títulos vencidos. Não substitui cálculo contratual. |
| `CFG_MULTA` | Multa por atraso | `0.02` | % | Percentual de multa estimado sobre saldo vencido. |
| `CFG_DESCONTO_MAX` | Desconto máximo de referência | `0.2` | % | Limite gerencial de referência para descontos (não bloqueia lançamentos). |
| `CFG_COMISSAO` | Comissão padrão | `0.05` | % | Percentual padrão de comissão sobre a receita líquida dos pedidos. |
| `CFG_TAXA_CARTAO` | Taxa de cartão | `0.03` | % | Taxa estimada de meios de pagamento no cartão. |
| `CFG_TAXA_PIX` | Taxa de Pix | `0.0` | % | Taxa estimada de Pix (configure conforme seu contrato). |
| `CFG_TAXA_BOLETO` | Tarifa de boleto | `0.0` | R$ | Tarifa fixa estimada por boleto. |
| `CFG_TAXA_ANTECIP` | Taxa de antecipação | `0.015` | % a.m. | Taxa mensal estimada para antecipação de recebíveis. |
| `CFG_ESTOQUE_MIN` | Estoque mínimo padrão | `0` | Qtd | Estoque mínimo sugerido quando o produto não informa valor próprio. |
| `CFG_ESTOQUE_MAX` | Estoque máximo padrão | `0` | Qtd | Estoque máximo de referência quando o produto não informa valor próprio. |
| `CFG_PRAZO_SEG` | Prazo de segurança (dias) | `7` | Dias | Dias de segurança usados no ponto de reposição. |
| `CFG_ABC_A` | Limite ABC — classe A | `0.8` | % | Percentual acumulado do valor de estoque para classe A. |
| `CFG_ABC_B` | Limite ABC — classe B | `0.95` | % | Percentual acumulado do valor de estoque para classe B. |
| `CFG_ALIQ_SIMPLES` | Alíquota estimada — Simples | `0.06` | % | Parâmetro configurável para estimativas. Não é alíquota legal universal; valide com contador. |
| `CFG_ALIQ_ISS` | Alíquota estimada — ISS | `0.05` | % | Parâmetro configurável para estimativa de ISS. |
| `CFG_ALIQ_ICMS` | Alíquota estimada — ICMS | `0.18` | % | Parâmetro configurável para estimativa de ICMS. |
| `CFG_ALIQ_PISCOFINS` | Alíquota estimada — PIS/COFINS | `0.0365` | % | Parâmetro configurável para estimativa de PIS/COFINS. |
| `CFG_ALERTA_DOC` | Alerta de documentos (dias) | `30` | Dias | Antecedência para sinalizar documentos a vencer. |
| `CFG_ALERTA_OBRIG` | Alerta de obrigações (dias) | `15` | Dias | Antecedência para sinalizar obrigações fiscais a vencer. |
| `CFG_JUROS_FIN` | Juros padrão de financiamento | `0.01` | % a.m. | Taxa mensal sugerida em calculadoras de financiamento. |
| `CFG_TAXA_DESCONTO` | Taxa de desconto (VP) | `0.01` | % a.m. | Taxa mensal para cálculo de valor presente. |
| `CFG_DIAS_UTEIS` | Dias úteis por mês | `22` | Dias | Estimativa de dias úteis usada em custos por hora. |
| `CFG_REGIME` | Regime tributário padrão | `Simples Nacional` | Lista | Regime de referência para relatórios e calculadoras. |
| `CFG_VERSAO` | Versão do produto | `1.0.0` | Texto | Versão desta edição do Korvetlia Suite. |
| `CFG_IDIOMA` | Idioma | `pt-BR` | Texto | Idioma do produto. |

## Listas auxiliares (00_TABELAS)

| Chave | Título | Valores | Descrição |
|---|---|---|---|
| `SIM_NAO` | Sim / Não | Sim, Não | Respostas binárias. |
| `UF` | UF | AC, AL, AP, AM, BA, CE, DF, ES, GO, MA, MT, MS, MG, PA, PB, PR, PE, PI, RJ, RN, RS, RO, RR, SC, SP, SE, TO | Unidades federativas do Brasil. |
| `SITUACAO_CADASTRO` | Situação do cadastro | Ativo, Inativo, Suspenso, Cancelado | Situação de cadastros. |
| `PRIORIDADE` | Prioridade | Baixa, Média, Alta, Urgente | Prioridade de atividades, tarefas e OS. |
| `ORIGEM_LEAD` | Origem do lead | Indicação, Site, Instagram, Facebook, WhatsApp, Google, Evento, Prospecção ativa, Cliente antigo, Outro | Canal de origem. |
| `SEGMENTO` | Segmento | Comércio, Serviços, Indústria, Tecnologia, Saúde, Educação, Construção, Alimentação, Logística, Outro | Segmento econômico. |
| `ESTAGIO_PIPELINE` | Estágio do pipeline | Novo lead, Qualificação, Primeiro contato, Diagnóstico, Proposta, Negociação, Ganho, Perdido | Etapas do funil comercial. |
| `STATUS_LEAD` | Situação do lead | Aberto, Em andamento, Qualificado, Convertido, Perdido, Descartado | Situação do lead. |
| `TIPO_PESSOA` | Tipo de pessoa | Pessoa Física, Pessoa Jurídica | Natureza do cliente/fornecedor. |
| `CLASSIFICACAO_CLIENTE` | Classificação do cliente | A, B, C, D | Classificação gerencial (A = prioritário). |
| `TIPO_ITEM` | Tipo de item | Produto, Serviço | Diferencia produto de serviço nos pedidos. |
| `UNIDADE` | Unidade | UN, KG, G, L, ML, M, M2, M3, CX, PCT, PAR, HORA, DIA, MÊS, SERVIÇO | Unidade de medida. |
| `STATUS_ORCAMENTO` | Situação do orçamento | Rascunho, Enviado, Aprovado, Recusado, Expirado, Cancelado | Ciclo do orçamento. |
| `STATUS_PEDIDO` | Situação do pedido | Orçamento, Aguardando aprovação, Em separação, Faturado, Entregue, Cancelado, Devolvido | Ciclo do pedido. |
| `CONDICAO_PAGAMENTO` | Condição de pagamento | À vista, Parcelado, Entrada + parcelas, Boleto, Pix, Cartão, Transferência, Dinheiro, Prazo 30 dias, Outro | Condição comercial. |
| `FORMA_PAGAMENTO` | Forma de pagamento | Pix, Boleto, Cartão de crédito, Cartão de débito, Transferência, Dinheiro, Cheque, Outro | Meio de pagamento/recebimento. |
| `TIPO_CONTA` | Tipo de conta | Caixa, Conta bancária, Cartão, Aplicação, Outro | Tipo de conta financeira. |
| `GRUPO_FINANCEIRO` | Grupo financeiro | Receita, Custo, Despesa, Investimento, Outro | Grupo para DRE e orçamento. |
| `STATUS_COMPRA` | Situação da compra | Solicitada, Em cotação, Aprovada, Enviada, Recebida, Cancelada | Ciclo da compra. |
| `STATUS_COTACAO` | Situação da cotação | Em análise, Aprovada, Recusada, Expirada | Ciclo da cotação. |
| `TIPO_MOV_ESTOQUE` | Tipo de movimento | Saldo inicial, Entrada, Saída, Ajuste positivo, Ajuste negativo, Transferência, Devolução, Perda | Natureza do movimento manual de estoque. |
| `TIPO_DEPOSITO` | Tipo de depósito | Depósito, Loja, Armazém, Fábrica, Trânsito, Outro | Tipo de local de estocagem. |
| `STATUS_INVENTARIO` | Situação do inventário | Pendente, Contado, Ajustado, Cancelado | Ciclo do inventário. |
| `STATUS_OS` | Situação da OS | Aberta, Aguardando aprovação, Aprovada, Em execução, Pausada, Concluída, Cancelada | Ciclo da ordem de serviço. |
| `TIPO_APONTAMENTO` | Tipo de apontamento | Hora, Material, Deslocamento, Outro | Natureza do apontamento de serviço. |
| `STATUS_PROJETO` | Situação do projeto | Planejado, Em andamento, Pausado, Concluído, Cancelado | Ciclo do projeto. |
| `STATUS_TAREFA` | Situação da tarefa | Pendente, Em andamento, Concluída, Cancelada | Ciclo da tarefa. |
| `TIPO_PRODUTO` | Tipo de produto | Revenda, Matéria-prima, Insumo, Produto acabado, Uso e consumo, Outro | Classificação do produto. |
| `STATUS_OP` | Situação da ordem de produção | Planejada, Liberada, Em produção, Concluída, Cancelada | Ciclo da ordem de produção. |
| `CANAL_MKT` | Canal de marketing | Instagram, Facebook, Google Ads, Meta Ads, LinkedIn, TikTok, E-mail, WhatsApp, Evento, Indicação, Outro | Canal da campanha. |
| `STATUS_CAMPANHA` | Situação da campanha | Planejada, Ativa, Pausada, Encerrada | Ciclo da campanha. |
| `TIPO_PESSOA_EQUIPE` | Tipo de pessoa (equipe) | Colaborador, Prestador, Estagiário, Sócio | Vínculo gerencial (não substitui folha oficial). |
| `TIPO_HORA` | Tipo de hora | Hora normal, Hora extra, Interno, Projeto | Natureza do apontamento de horas. |
| `TIPO_AUSENCIA` | Tipo de ausência | Férias, Falta, Atestado, Licença, Folga, Outro | Natureza da ausência. |
| `TIPO_REEMBOLSO` | Tipo de reembolso | Reembolso, Adiantamento, Ajuda de custo, Outro | Natureza do reembolso/adiantamento. |
| `STATUS_REEMBOLSO` | Situação do reembolso | Pendente, Aprovado, Pago, Recusado | Ciclo do reembolso. |
| `CATEGORIA_DOC` | Categoria documental | Contrato, Proposta, Comprovante, Nota fiscal, Documento de fornecedor, Documento de cliente, Certidão, Licença, Outro | Categoria do documento. |
| `TIPO_DOC_FISCAL` | Tipo de documento fiscal | NF-e, NFS-e, NFC-e, CT-e, Recibo, Outro | Espécie de documento fiscal (referência). |
| `TIPO_OBRIGACAO` | Tipo de obrigação | DAS, DARF, ISS, ICMS, PIS/COFINS, FGTS, INSS, IRPJ, CSLL, Taxa municipal, Outra | Obrigação tributária/gerencial. |
| `REGIME_TRIBUTARIO` | Regime tributário | Simples Nacional, Lucro Presumido, Lucro Real, MEI, Outro | Regime tributário da empresa. |
| `TIPO_ATIVIDADE` | Tipo de atividade | Tarefa, Reunião, Retorno, Follow-up, Ligação, E-mail, Outro | Tipo de atividade de CRM. |
| `STATUS_ATIVIDADE` | Situação da atividade | Pendente, Em andamento, Concluída, Cancelada | Ciclo da atividade. |
| `TIPO_LANCAMENTO` | Tipo de lançamento | Entrada, Saída | Fluxo de caixa manual. |
| `PERIODICIDADE` | Periodicidade | Mensal, Quinzenal, Semanal, Anual, Única | Periodicidade de recorrências. |
| `STATUS_DOC_FISCAL` | Situação do documento fiscal | Recebido, Em conferência, Cancelado, Denegado | Situação do documento fiscal de referência. |
| `TIPO_ORCAMENTO` | Tipo de orçamento | Receita, Despesa | Classificação da linha de orçamento empresarial. |

## Relacionamentos principais
- `VEN_ITENS.ID_PEDIDO` → `VEN_PEDIDOS.ID_PEDIDO`; `VEN_PEDIDOS.ID_CLIENTE` → `CRM_CLIENTES.ID_CLIENTE`.
- `VEN_PEDIDOS` (status Faturado/Entregue) → parcelas em `FIN_RECEBER` → baixas em `FIN_RECEBIMENTOS`.
- `VEN_ITENS` (Produto, pedido faturado) → saída em `EST_SALDOS`; `VEN_ITENS.CODIGO_ITEM` → `VEN_PRODUTOS.CODIGO` ou `VEN_SERVICOS.CODIGO_SERVICO`.
- `COM_COMPRAS` (Recebida) → entrada e custo médio em `EST_SALDOS`/`VEN_PRODUTOS`; (Aprovada/Enviada/Recebida) → parcelas em `FIN_PAGAR` → `FIN_PAGAMENTOS`.
- `PRO_FICHAS` → custo planejado em `PRO_ORDENS`; `PRO_CONSUMOS` → baixa de componentes; `PRO_ORDENS` (Concluída) → entrada de acabados.
- `SRV_APONTAMENTOS.ID_OS` → `SRV_ORDENS`; `PRJ_TAREFAS.ID_PROJETO` → `PRJ_PROJETOS`; `RESPONSAVEL` (nome) → `PES_COLABORADORES.NOME` na produtividade.
- `CRM_LEADS.CAMPANHA` e `VEN_PEDIDOS.CAMPANHA` → `MKT_CAMPANHAS.ID_CAMPANHA`.
- `FIN_RECEBER`/`FIN_RECEBER_AVULSO` e `FIN_PAGAR`/`FIN_PAGAR_AVULSO` → saldos e aging; `FIN_MOV_CAIXA`/`FIN_TRANSFERENCIAS` → `FIN_SALDOS_CONTAS`.
- `00_CATEGORIAS.GRUPO` define o grupo no DRE/orçamento; `00_CENTROS_CUSTO` é opcional em despesas, compras e pedidos.

## Limites e desempenho
- Capacidades: ver tabela de resumo. As tabelas derivadas `FIN_RECEBER` e `FIN_PAGAR` têm 500 × 12 = 6.000 linhas cada.
- Não insira colunas no meio das tabelas nem renomeie abas/cabeçalhos; as fórmulas usam referências absolutas e nomes definidos.
- Para ampliar capacidade, replique o padrão de fórmulas e ajuste os intervalos com apoio técnico; teste o recálculo no Excel e no LibreOffice.
- Fórmulas evitam referências de coluna inteira; `TODAY()` é centralizado em `DATA_REFERENCIA`; não há funções dinâmicas (FILTER, XLOOKUP, LET etc.).
