# Modelo de dados — Korvetlia Suite Dashboard 0.1.0

Fonte de verdade: `shared/dashboard/entities.json` (gerado de `01_PRODUCAO/KORVETLIA_SUITE/data_model/schema.json` por `apps/korvetlia-suite-dashboard/scripts/extract_schema.py`). O banco é **SQLite** com `PRAGMA journal_mode=WAL`, `foreign_keys=ON`, `busy_timeout=5000`, `synchronous=NORMAL`.

## 1. Convenções

- **Tabelas:** 44 no total — 40 tabelas de entidades físicas + `schema_migrations`, `audit_log`, `kit_execution_items`, `kit_execution_checks`. `stock_balances` é uma entidade **virtual** (calculada, sem tabela).
- **Chave primária:** toda tabela tem `id TEXT PRIMARY KEY NOT NULL` — ID estável legível (ex.: `CLI-0001`, `PED-0003`, `IT-0007`, `TIN-0001`, `EXE-0001`, `KXI-0001`, `KXC-0001`). Gerado em Rust pelo maior sufixo numérico existente do prefixo (`next_id`), nunca por índice de linha. IDs podem ser informados em criação/importação (validados por `[A-Za-z0-9_.:-]{1,64}`). Exceção: `settings.id` é a própria chave `CFG_*`.
- **Nomes de campos:** `snake_case` minúsculo derivado das chaves da planilha (ex.: `CRM_CLIENTES.NOME` → `clients.nome`; `VEN_PEDIDOS.ID_CLIENTE` → `orders.id_cliente`). A coluna `id` de `clients` corresponde a `ID_CLIENTE`, e assim por diante.
- **Tipos de campo:** `text`, `textarea`, `select` (lista fechada), `text`+`suggest` (sugestões livres), `ref` (FK → `tabela.id`, `ON DELETE RESTRICT`), `date` (`AAAA-MM-DD`), `datetime` (`AAAA-MM-DD HH:MM:SS` local), `boolean` (`0/1`), `integer`, `number` (REAL), `percent` (**fração** 0.15 = 15%; a UI exibe/edita em %), `money`, `json` (TEXT com JSON válido), `id`, e campos `computed` (nunca persistidos).
- **Dinheiro em centavos:** campos `money` são armazenados como `INTEGER` em centavos. A API recebe e devolve reais decimais (ex.: `18.5`). Conversão: `centavos = round_half_away_from_zero(reais × 100)` (`(v*100).round()` em Rust); leitura `reais = centavos / 100.0`. Strings pt-BR (`"1.234,56"`) são aceitas na entrada e em CSV.
- **Arredondamento de cálculos:** cada etapa monetária é arredondada a centavos com meio para longe do zero; percentuais/margens são `f64` e só são arredondados para exibição. Quantidades são `f64`.
- **FKs e exclusão:** todas as referências usam `ON DELETE RESTRICT`; excluir registro referenciado retorna **409**. Componentes de kit são removidos junto com o kit personalizado; itens/subitens de execução usam `ON DELETE CASCADE` a partir de `kit_executions`.
- **Auditoria:** `audit_log(id, ts, ator, acao, entidade, registro_id, detalhes)`; `ator` é `local` (ou `demo` no seed de demonstração).

## 2. Entidades por módulo (41 no metadado)

| Módulo | Entidades (tabela) |
|---|---|
| Configuração | `settings`, `companies`, `cost_centers`, `finance_categories`, `finance_accounts`, `payment_methods` |
| CRM | `pipeline_stages`, `leads`, `clients`, `activities` |
| Vendas | `products`, `services`, `orders`, `order_items` |
| Compras | `suppliers`, `purchases` |
| Estoque | `stock_movements`, `stock_balances` (virtual) |
| Financeiro | `finance_titles`, `settlements` |
| Serviços | `service_orders` |
| Projetos | `projects`, `tasks` |
| Equipe | `employees` |
| Marketing | `campaigns` |
| Documentos | `documents` |
| Templates | `templates`, `template_instances` |
| Kits e Operações | `forms`, `form_responses`, `checklists`, `checklist_items`, `procedures`, `briefings`, `messages`, `journeys`, `action_plans`, `manuals`, `kits`, `kit_components`, `kit_executions` |

Tabelas internas (sem CRUD genérico): `kit_execution_items`, `kit_execution_checks` (detalhadas em `library.rs`), `audit_log`, `schema_migrations`.

## 3. Regras derivadas (calculadas em Rust, nunca armazenadas)

### 3.1 Pedidos (`orders`, `order_items`)
Para cada item:
- `receita_bruta = round(quantidade × preço_unitário)`
- `desconto = min(bruto, round(bruto × desconto_pct) + desconto_valor)`; `receita_líquida = bruto − desconto`
- `custo_unitário` = valor informado no item; se vazio, `products.preco_custo` (Produto) ou `services.custo_base` (Serviço); `custo_total = round(qtd × custo_unit)`
- `lucro_bruto = receita_líquida − custo_total`; `margem_bruta = lucro / receita_líquida` (0 se receita ≤ 0)
- comissão do item = `round(receita_líquida × comissao_pct)`; `comissao_pct` do item ou, se vazio, do pedido.

Pedido: `receita_bruta = Σ`, `descontos = Σ descontos dos itens + desconto_extra` (limitado ao que resta após descontos dos itens), `receita_líquida = bruta − descontos`, `custo_total = Σ`, `lucro_bruto = líquida − custo`, `margem_bruta = lucro / líquida`, `comissao_valor = Σ comissões`.
**Pedido de receita** = status `Faturado` ou `Entregue` (usado em clientes, campanhas e dashboard).

### 3.2 Estoque (`stock_movements` → `products`, `stock_balances`)
- Sinais: `Saldo inicial`, `Entrada`, `Devolução`, `Ajuste positivo` = **+**; `Saída`, `Ajuste negativo`, `Perda` = **−**; `Transferência` = **0** (neutra no saldo consolidado).
- `saldo_atual = Σ sinal × quantidade`; `total_entradas`/`total_saidas` = somas dos positivos/negativos.
- `custo_medio` = média ponderada das entradas com `custo_unitario > 0` (Σ qtd×custo ÷ Σ qtd); se não houver, `products.preco_custo`.
- `valor_estoque = round(saldo × custo_medio)` (pode ser negativo se o saldo for negativo).
- `status`: `Sem estoque` (saldo ≤ 0 e mínimo > 0), `Abaixo do mínimo`, `Excesso` (saldo > máximo > 0), `OK`.
- `products.margem_bruta = (preço_venda − preço_custo) / preço_venda`; `markup = (preço_venda − preço_custo) / preço_custo`.

### 3.3 Financeiro (`finance_titles`, `settlements`, `finance_accounts`)
- `valor_atual = valor_original − desconto + juros + multa`
- `valor_liquidado = Σ settlements.valor do título`; `saldo = max(0, valor_atual − liquidado)`
- `situacao`: `Cancelado` (cancelado=1) → `Recebido`/`Pago` (saldo = 0, conforme tipo) → `Vencido` (saldo > 0 e vencimento < data de referência) → `Parcial` (0 < liquidado < valor_atual) → `Em aberto`.
- `dias_atraso = (data_ref − vencimento)` em dias quando vencido e não cancelado; senão 0.
- `faixa_aging`: `A vencer`, `1 a 30 dias`, `31 a 60 dias`, `61 a 90 dias`, `Acima de 90 dias`, `Liquidado`, `Cancelado`.
- `juros_multa_est = round(saldo × (CFG_MULTA + CFG_JUROS_MORA × dias_atraso / 30))` quando vencido.
- `grupo_categoria` (lookup da categoria) e `contraparte` (cliente ou fornecedor).
- `finance_accounts.saldo_atual = saldo_inicial + Σ(settlements de títulos não cancelados: + Receber, − Pagar)`.
- `inadimplência %` no dashboard = saldo vencido ÷ saldo em aberto (títulos Receber não cancelados).

### 3.4 CRM
- `leads.probabilidade` = probabilidade do estágio em `pipeline_stages` (case-insensitive, ativo=1); se não houver, usa o parâmetro `CFG_PIPELINE_PROBABILIDADES` (`"Estágio=0.40; Outro=0.20"`); senão 0.
- `leads.valor_ponderado = round(valor_potencial × probabilidade)`.
- `leads.dias_em_aberto`: `data_conversao` se situação ∈ {Convertido, Perdido, Descartado} (ou data ref se ausente); caso contrário `data_ref − data_entrada`.
- `pipeline_stages`: `qtd_leads`, `valor_potencial`, `valor_ponderado` (Σ × probabilidade do estágio).
- `clients`: `total_pedidos`, `receita_total`, `ticket_medio`, `ultima_compra` sobre pedidos de receita.

### 3.5 Compras e fornecedores
- `purchases`: `total = round(qtd × preço_unit)`; `custo_total = total + frete + outras_despesas`; `custo_unitario_final = custo_total / qtd`; `dias_entrega = data_recebimento − data_pedido`; `entrega_atrasada` = `Sim` / `Sim (recebida com atraso)` / `Não`.
- `suppliers`: `qtd_compras`, `total_comprado`, `ultima_compra` sobre compras com status `Recebida`.

### 3.6 Operações, projetos, campanhas, documentos
- `service_orders`: `dias_execucao`; `situacao_prazo` ∈ {No prazo, Atrasada, Concluída, Concluída com atraso, Cancelada}.
- `projects`: `total_tarefas`, `tarefas_concluidas`, `percentual_concluido` (média dos percentuais; concluída sem percentual conta 1), `custo_tarefas`, `resultado_estimado = orçamento − custo_tarefas`, `tarefas_atrasadas`, `dias_restantes`.
- `tasks`: `atrasada`, `dias_atraso`; `activities`: `atrasada`.
- `employees`: `tarefas_abertas`, `tarefas_concluidas` (por nome do responsável).
- `campaigns`: `leads_gerados`, `conversoes` (situação Convertido), `taxa_conversao`, `receita_atribuida` (pedidos de receita vinculados), `custo_por_lead`, `cac`, `roi = (receita − investimento)/investimento`, `roas = receita/investimento`, `status_orcamento`.
- `documents`: `dias_para_vencer`, `situacao_doc` ∈ {Vigente, A vencer (≤30 dias), Vencido, Sem validade, Arquivado}.
- `kits.total_componentes`; `kit_components.componente_nome`; `kit_executions.progresso_percentual`, `total_itens`, `itens_concluidos`, `atrasada`.

## 4. Biblioteca e execução de kits

- `templates.conteudo_json`: `{ "escopo": "...", "secoes": [ { "id", "titulo", "conteudo", "campos": [ { "key", "label", "tipo", "obrigatorio" } ] } ], "checklist_implantacao": [...] }`.
- `template_instances`: snapshot `conteudo_json` (base do modelo no momento da instalação) + `personalizacoes_json` = `{ "campos": {"secao.campo": valor}, "secoes": {"secao_id": "texto"}, "escopo"?: "..." }`. O conteúdo efetivo é a mescla (campos e seções personalizados sobrescrevem o snapshot). `versao_template_origem` registra a versão-base; o rebase troca o snapshot pela versão atual do modelo, mantém personalizações cujos caminhos ainda existem e informa as descartadas.
- **Formulário:** `forms.schema_json` = lista `[{key, label, type: text|textarea|select|number|date|boolean, required, options}]`. Respostas em `form_responses.respostas_json`, com validação de obrigatórios, opções e tipo numérico/booleano.
- **Execução de kit:** ao iniciar, os componentes do kit são copiados para `kit_execution_items` (título, tipo, id do componente, instruções, obrigatório, prazo em dias → `prazo_data = data_inicio + dias`, snapshot JSON do conteúdo). Checklists copiam seus itens para `kit_execution_checks`. O progresso = itens concluídos ÷ total; obrigatórios pendentes bloqueiam a conclusão. Componentes de checklist concluem automaticamente quando todos os subitens são marcados (e reabrem se algum for desmarcado); formulários concluem ao enviar respostas; demais componentes têm conclusão manual com evidência/observação. `resumo` guarda o relatório markdown gerado na conclusão.

## 5. Índices e integridade

- Índices automáticos em todas as FKs e campos únicos (`idx_<tabela>_<coluna>`) + índices compostos/de consulta para datas e status (pedidos, movimentos, títulos, liquidações, tarefas, leads, compras, execuções). Total: 71 índices `idx_*` na migração inicial.
- `CHECK`/`UNIQUE` supridos por validação em Rust + `UNIQUE` no SQLite para campos marcados como únicos (`products.codigo`, `services.codigo`, `templates.codigo`, `kits.codigo`, `forms.codigo`, `checklists.codigo`, `procedures.codigo`, `briefings.codigo`, `messages.codigo`, `journeys.codigo`, `action_plans.codigo`, `manuals.codigo`, `pipeline_stages.estagio`).
- A lista completa de campos, tipos, opções, obrigatoriedade e FKs está em `shared/dashboard/entities.json` e é servida em `GET /api/meta`.
