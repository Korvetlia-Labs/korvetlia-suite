# Matriz de paridade — Korvetlia Suite Dashboard 0.3.0 × Planilha v1.0.0 / planilha completa (139 abas)

**Legenda de status**
- **Implementado** — funcionalidade existe, persiste em SQLite e tem teste automatizado ou evidência de execução (coluna *Evidência*).
- **Parcial** — existe versão funcional com escopo menor que o da planilha (lacuna descrita).
- **Pendente** — não implementado nesta build.

> Esta matriz é intencionalmente conservadora. O dashboard **não** é um port 1:1 das 121 abas: é um aplicativo local com CRM+ERP no que foi implementado, biblioteca de templates e kits operacionais executáveis. Tudo que não foi construído está marcado como Pendente/Parcial.

## 1. Evidências de teste (executadas nesta máquina, Linux x86_64)

| Evidência | Comando | Resultado |
|---|---|---|
| Testes Rust (11 suítes de integração + unitários) | `cargo test` em `src-tauri/` | **49 testes de integração + 8 unitários aprovados** (backup 3, calculators 6, crud_domain 9, http_api 2, interchange 3, library 5, license 4, parity 4, serial_activation 3, updater 5, workbook 5) |
| Lint | `cargo clippy --all-targets -- -D warnings` | 0 avisos/erros |
| Formatação | `cargo fmt --check` | ok |
| Typecheck + build UI | `pnpm build` em `frontend/` | `tsc --noEmit` + Vite 6.4.6 ok |
| Smoke de API | `scripts/smoke.sh` | **45/45 verificações** (inclui bloqueio sem token de sessão, licença/device/keyring, workbook info 139 abas/56 entidades, export XLSX vazio, import preview roundtrip, import sem confirmação recusado) |
| Smoke visual | `scripts/ui-smoke.mjs` (Chrome headless via CDP) | **25/25 telas** (desktop e mobile, inclui `/relatorios`) sem erros de console e sem overflow horizontal; relatório em `screenshots/ui-smoke-report.json` |
| Fluxo real de ativação por serial | Chrome headless + servidor local sem agente + serial dev | Gate `Ativar Korvetlia Suite` → colar serial → `ATIVAR LICENÇA` → dashboard liberado → `Minha Licença` (Vitalícia/Sem expiração/Pagamento único/Atualizações vitalícias/LIC-661C978529AD) → exportação XLSX com dados (5.724.843 bytes) ok |

## 2. Calculadoras (schema.json — 45 de 45)

Todas as 45 são avaliadas pelo motor Rust (`calc.rs`) com as fórmulas originais do schema (sem reescrever regras de negócio). **Status: Implementado (45/45)**. Teste de referência em `tests/calculators.rs` (valores esperados extraídos de `03_TESTES/run_tests.py`, conferidos contra o recálculo oficial em LibreOffice).

| Código | Título | Status | Evidência |
|---|---|---|---|
| C01 | Markup | Implementado | `reference_values_all_45_calculators` (preco 140, margem 2/7); casos-limite markup negativo |
| C02 | Margem de contribuição | Implementado | teste (mc_unit 35, pe_un 100, pe_valor 10000) |
| C03 | Margem bruta | Implementado | teste (margem 0,4) |
| C04 | Margem líquida estimada | Implementado | teste (lucro_liquido 24000, margem 0,12) |
| C05 | Formação de preço por dentro | Implementado | teste (preco 100/0,57); deduções ≥100% => preço nulo |
| C06 | Preço mínimo | Implementado | teste (preco_min 105/0,77, desconto_max); soma ≥100% => nulo |
| C07 | Preço de venda sugerido com frete | Implementado | teste (preco 85/0,64) |
| C08 | Descontos | Implementado | teste (lucro_depois 300, queda_lucro 0,25) |
| C09 | Acréscimos | Implementado | teste (valor_final 570, pct_efetivo 0,14) |
| C10 | Comissões | Implementado | teste (comissao_un 500, liquido 9500) |
| C11 | Taxas de pagamento | Implementado | teste (liquido_antecip, taxa_total 31) |
| C12 | Comparação de preços | Implementado | teste (melhor "Fornecedor B", vp_a, vp_b) |
| C13 | Rentabilidade de produto | Implementado | teste (lucro 6000, margem 0,375) |
| C14 | Rentabilidade de serviço | Implementado | teste (lucro 1600, margem 0,32, lucro_hora 40) |
| F01 | Juros simples | Implementado | teste (juros 1800, montante 11800) |
| F02 | Juros compostos | Implementado | teste (montante 10000×1,01¹²); taxa zero com aportes = 2200 |
| F03 | Desconto simples | Implementado | teste (presente 9400) |
| F04 | Parcelamentos | Implementado | teste (parcela pela fórmula Price); taxa zero = 750 |
| F05 | Financiamentos | Implementado | teste (parcela 50000×0,01/(1−1,01⁻⁶⁰)); taxa zero |
| F06 | Valor presente | Implementado | teste (vp 10000/1,01¹²) |
| F07 | Valor futuro | Implementado | teste (vf 10000×1,01¹²) |
| F08 | Rentabilidade | Implementado | teste (rent_total 0,4) |
| F09 | ROI | Implementado | teste (roi 0,375) |
| F10 | Payback | Implementado | teste (payback_meses 12); fluxo zero => nulo |
| F11 | Fluxo projetado | Implementado | teste (saldo_final com aportes) |
| F12 | Capital de giro líquido | Implementado | teste (cgl 60000, liquidez 150000/90000) |
| F13 | Necessidade de capital | Implementado | teste (necessidade 80000, folga −60000) |
| F14 | Ponto de equilíbrio | Implementado | teste (pe_un 1500, margem_seguranca 0,25) |
| F15 | Orçamento | Implementado | teste (execucao, projecao 1240000) |
| F16 | Cenários | Implementado | teste (lucro_pess, lucro_otim) |
| E01 | Custo médio | Implementado | teste (custo_medio 1600/150); quantidades zero => nulo |
| E02 | Giro de estoque | Implementado | teste (dias_estoque 365/6) |
| E03 | Estoque mínimo | Implementado | teste (estoque_min 190) |
| E04 | Estoque máximo | Implementado | teste (estoque_max 490, lote_compra 300) |
| E05 | Ponto de reposição | Implementado | teste (ponto 190, alerta "REPOR AGORA") |
| E06 | Estoque de segurança | Implementado | teste (demanda_prazo 140, seguranca_un); z=0 => 0 |
| E07 | Classificação ABC (item) | Implementado | teste (classe A/B/C, acumulado 0,75); lê `CFG_ABC_A/B` de `settings` |
| E08 | Cobertura de estoque | Implementado | teste (dias 30) |
| E09 | Valor imobilizado em estoque | Implementado | teste (valor_custo 6000, participacao 6000/50000); `{__total_estoque}` vem do estoque real do banco |
| E10 | Rentabilidade de estoque | Implementado | teste (rent_estoque 1,2) |
| T01 | Simulação de tributos | Implementado | teste (lucro_depois 14000) |
| T02 | Cenários tributários | Implementado | teste (melhor "Simples Nacional", economia 216000) |
| T03 | Simulação de custos | Implementado | teste (custo_unit_total 25) |
| T04 | Simulação de despesas | Implementado | teste (resultado 40000) |
| T05 | Orçamento empresarial | Implementado | teste (resultado 324000) |

**Observações honestas sobre calculadoras**
- Os limites `min`/`max` do schema são aplicados como **avisos** (como a validação branda da planilha), permitindo casos-limite (ex.: markup negativo). Texto não numérico retorna 422.
- Funções suportadas no avaliador seguro: `IF`, `IFERROR`, `ISNUMBER`, `NOT`, `AND`, `OR`, `ROUND`, `ROUNDUP`, `SQRT`, `ABS`, `MAX`, `MIN`, `SUM`, `POWER`, `MOD`, além de `+ − × ÷ ^ & = <> < > <= >=`. Nenhuma fórmula é executada como código.
- `memory` e `interpretation` são avaliadas com o mesmo motor. Arredondamento: meio para longe do zero com epsilon de 1e-9 (documentado em `DATA_MODEL.md`).
- Integração com o banco: `E09` usa o valor imobilizado real (produtos × movimentos) e `E07` usa parâmetros `CFG_ABC_A/B` editáveis em Parâmetros.

## 3. Módulos/abas da planilha (50 abas de dados/config + customizadas)

### 3.1 Configuração

| Aba da planilha | Entidade do app | Status | Evidência / lacuna |
|---|---|---|---|
| 00_CONFIG | `settings` (21 parâmetros CFG_*) | Implementado | seed + edição via CRUD; `CFG_*` não pode ser excluído; teste `crud_lifecycle_ids_and_validation` |
| 00_EMPRESAS | `companies` | Implementado | CRUD genérico validado |
| 00_FILIAIS | — | Pendente | filial não modelada |
| 00_CENTROS_CUSTO | `cost_centers` | Implementado | CRUD + uso em pedidos/títulos/OS |
| 00_CATEGORIAS | `finance_categories` | Implementado | grupo financeiro usado no DRE simplificado e despesas por grupo |
| 00_CONTAS | `finance_accounts` | Parcial | saldo inicial + liquidações (derivado); sem transferências entre contas nem lançamentos avulsos de caixa |
| 00_FORMAS_PAGTO | `payment_methods` | Implementado | CRUD (taxas não aplicadas automaticamente a títulos) |
| 00_TABELAS | listas `aux_lists` embutidas | Parcial | usadas como opções/sugestões; não editáveis pelo usuário |

### 3.2 CRM

| Aba | Entidade | Status | Evidência / lacuna |
|---|---|---|---|
| CRM_PIPELINE | `pipeline_stages` (6 estágios semeados) | Implementado | qtd/valor/ponderado derivados; teste `crm_pipeline_probability_and_weighted_value` |
| CRM_LEADS | `leads` | Parcial | probabilidade e valor ponderado derivados (pipeline ou `CFG_PIPELINE_PROBABILIDADES`), dias em aberto; sem validação de CPF/CNPJ |
| CRM_CLIENTES | `clients` | Parcial | total de pedidos, receita, ticket médio e última compra derivados; sem validação de dígitos de CPF/CNPJ |
| CRM_ATIVIDADES | `activities` | Implementado | atraso derivado por prazo |

### 3.3 Vendas

| Aba | Entidade | Status | Evidência / lacuna |
|---|---|---|---|
| VEN_PRODUTOS | `products` | Implementado | estoque atual, custo médio, valor em estoque, margem, markup e status derivados; teste `stock_balances_are_derived_from_movements_only` |
| VEN_SERVICOS | `services` | Implementado | margem/markup derivados |
| VEN_ORCAMENTOS | — | Parcial | orçamento representado como pedido com status "Orçamento"; sem entidade/fluxo separado |
| VEN_PEDIDOS | `orders` | Parcial | receita bruta/líquida, descontos, custo, lucro, margem e comissão derivados dos itens (teste `order_totals_are_derived_from_items`); **não** gera parcelas em finance_titles automaticamente |
| VEN_ITENS | `order_items` | Implementado | totais por item; custo do cadastro quando não informado; comissão do pedido como padrão |
| VEN_METAS | `settings` (`CFG_META_FAT`, `CFG_META_MARGEM`) | Parcial | metas anuais exibidas no dashboard; sem tabela de metas por período/vendedor |

### 3.4 Compras e Estoque

| Aba | Entidade | Status | Evidência / lacuna |
|---|---|---|---|
| COM_FORNECEDORES | `suppliers` | Implementado | qtd compras, total comprado e última compra derivados |
| COM_COTACOES | — | Pendente | — |
| COM_COMPRAS | `purchases` | Parcial | total, custo total, custo unitário final, dias de entrega e atraso derivados; compra recebida **não** gera movimento de estoque nem título a pagar automaticamente |
| EST_DEPOSITOS | — | Pendente | transferência registrada é neutra no saldo consolidado |
| EST_MOVIMENTOS | `stock_movements` | Implementado | livro de movimentos (saldo inicial, entrada, saída, ajustes, devolução, perda, transferência); saldo nunca é editável |
| EST_INVENTARIO | — | Parcial | contagem realizada por lançamento de ajuste; sem entidade de inventário |
| EST_SALDOS | `stock_balances` (virtual) | Parcial | saldo, custo médio ponderado das entradas, valor a custo, status mínimo/excesso; sem colunas ABC/giro/cobertura automáticos (calculadoras E02/E07/E08 disponíveis) |

### 3.5 Financeiro

| Aba | Entidade | Status | Evidência / lacuna |
|---|---|---|---|
| FIN_RECEBER | `finance_titles` (tipo Receber, origem Venda) | Parcial | títulos com liquidações parciais, situação, aging, juros/multa estimados; parcelas não são geradas automaticamente pelo pedido |
| FIN_RECEBER_AVULSO | `finance_titles` (tipo Receber, origem Avulso) | Implementado | teste `finance_partial_settlements_status_aging_and_accounts` |
| FIN_RECEBIMENTOS | `settlements` | Implementado | liquidação parcial/total; saldo e situação derivados |
| FIN_PAGAR | `finance_titles` (tipo Pagar, origem Compra) | Parcial | idem FIN_RECEBER |
| FIN_PAGAR_AVULSO | `finance_titles` (tipo Pagar, origem Avulso) | Implementado | idem |
| FIN_PAGAMENTOS | `settlements` | Implementado | idem |
| FIN_MOV_CAIXA | — | Pendente | sem lançamentos avulsos de caixa |
| FIN_TRANSFERENCIAS | — | Pendente | — |
| FIN_SALDOS_CONTAS | `finance_accounts.saldo_atual` (derivado) | Implementado | saldo inicial + liquidações de títulos não cancelados |
| FIN_ORCAMENTO | — | Pendente | — |
| DRE gerencial / Fluxo (custom) | `/api/dashboard` (`kpis`, `series.financeiro_mensal`, `series.despesas_categoria`) | Parcial | DRE simplificado (receita líquida, custos, despesas por grupo) e fluxo mensal previsto × realizado; sem DRE completo por regime de competência |

### 3.6 Serviços, Projetos, Produção, Marketing, Pessoas, Documentos, Fiscal

| Aba | Entidade | Status | Evidência / lacuna |
|---|---|---|---|
| SRV_ORDENS | `service_orders` | Parcial | dias de execução e situação de prazo derivados; sem apontamentos/custo total |
| SRV_APONTAMENTOS | — | Pendente | — |
| PRJ_PROJETOS | `projects` | Implementado | tarefas concluídas, percentual, custo, resultado estimado, atrasadas e dias restantes derivados |
| PRJ_TAREFAS | `tasks` | Implementado | atraso e dias de atraso derivados |
| PRO_FICHAS / PRO_ORDENS / PRO_CONSUMOS | — | Pendente | produção não modelada |
| MKT_CAMPANHAS | `campaigns` | Parcial | leads, conversões, taxa, receita atribuída (pedidos vinculados), CPL, CAC, ROI, ROAS e status do orçamento derivados; sem entidade de receita por lead |
| PES_COLABORADORES | `employees` | Parcial | tarefas abertas/concluídas por nome; sem horas, ausências, reembolsos e custo/hora |
| PES_HORAS / PES_AUSENCIAS / PES_REEMBOLSOS | — | Pendente | — |
| DOC_DOCUMENTOS | `documents` | Implementado | dias para vencer e situação (Vigente/A vencer/Vencido/Arquivado) derivados; caminho local sem validação de existência |
| FIS_DOCUMENTOS / FIS_OBRIGACOES | — | Pendente | controle fiscal gerencial não modelado |

### 3.7 Abas customizadas / institucionais

| Aba | Equivalente no app | Status | Evidência |
|---|---|---|---|
| 00_INICIO / 00_AJUDA | Dashboard com orientação inicial; docs | Parcial | onboarding exibido quando o banco está vazio |
| IMP_EXPORT | Exportação/importação CSV/JSON por entidade + **exportação da planilha completa XLSX/ODS (139 abas) e importação controlada** | Implementado (com lacunas) | testes `interchange.rs` e `workbook.rs`; 38/41 entidades mapeadas; **sem PDF nem 14 modelos CSV** |
| LICENCA | `/licenca` (Minha Licença/Ativação) + `/api/license/{status,device,keyring,activate-serial}` | Implementado | serial textual KVS1 + Ed25519 + gate de primeira execução; fallback legado `uol-agent`; testes `serial_activation.rs`, `license.rs`; fluxo CDP |
| MOB_PAINEL / MOB_FINANCEIRO / MOB_COMERCIAL | UI responsiva (drawer, bottom-nav, tabelas com rolagem, gráficos empilhados) | Parcial | screenshots mobile 390×844; sem app nativo |
| REL_* (4 relatórios) | — | Pendente | — |
| Calculadoras (hub 12 abas) | Página `/calculadoras` | Implementado | 45/45 |

## 4. Dashboards (11)

| Dashboard da planilha | Status | O que existe no app |
|---|---|---|
| DASH_EXECUTIVO | Parcial | `/api/dashboard` + página inicial: vendas, lucro/margem, caixa, a receber/pagar, estoque, pipeline ponderado, operações, alertas, metas, séries de 6 meses, top produtos, despesas por grupo, contas e últimos pedidos |
| DASH_FINANCEIRO | Parcial | KPIs receber/pagar, inadimplência, aging por título, fluxo mensal previsto × realizado, despesas por grupo; sem gráficos diários/semanais nem orçamento |
| DASH_CRM | Parcial | funil por estágio (qtd, potencial, ponderado), leads abertos, conversão; sem ranking por responsável/origem |
| DASH_COMERCIAL | Parcial | top produtos/serviços, ticket médio, margem, comissão por pedido; sem metas por vendedor |
| DASH_VENDAS | Parcial | série mensal de receita/custos/lucro e últimos pedidos |
| DASH_COMPRAS | Parcial | totais de compras e recebidas no KPI `compras`; sem prazo médio de entrega por fornecedor |
| DASH_ESTOQUE | Parcial | valor imobilizado, itens abaixo do mínimo e status por produto; sem ABC/giro no painel |
| DASH_OPERACOES | Parcial | OS abertas/atrasadas, projetos ativos, tarefas atrasadas |
| DASH_PRODUCAO | Pendente | — |
| DASH_MARKETING | Parcial | investimento, receita atribuída, ROI, leads atribuídos, campanhas |
| DASH_ADMINISTRATIVO | Pendente | — |

## 5. Camadas do produto (além da planilha)

| Capacidade | Status | Evidência |
|---|---|---|
| SQLite WAL, `foreign_keys=ON`, `busy_timeout`, migrações versionadas (4) e seed idempotente | Implementado | `migrations_are_versioned_and_seeded`; 44 tabelas, 71 índices |
| CRUD genérico dirigido por metadados (41 entidades, 13 módulos) | Implementado | `/api/meta`, `/api/entities/*`, página `Dados`; testes `crud_domain.rs`, `http_api.rs` |
| Regras derivadas em Rust (pedidos, estoque, financeiro, CRM, compras, projetos, campanhas, documentos) | Implementado | testes em `crud_domain.rs` |
| Dashboard agregado com valores reais | Implementado | `dashboard_aggregates_real_data`, `demo_seed_populates_a_consistent_dashboard` |
| Biblioteca de templates: 16 modelos integrados, busca/filtros, preview, instalar, personalizar, duplicar, atualizar (rebase) preservando personalizações, desinstalar | Implementado | `library.rs` (testes de templates) e página `/templates` |
| Biblioteca de kits: 11 integrados (72 componentes), derivar, builder (adicionar/remover/reordenar/editar/versionar), preview | Implementado | `seeded_kit_catalog_and_builder_operations`; página `/kits` |
| Execução de kits: iniciar com snapshot, checklist item a item com evidência, formulário validado, concluir/reabrir componente, progresso, atraso, concluir com relatório markdown | Implementado | `kit_execution_end_to_end_...`, `kit_execution_overdue_detection_...`; páginas `/execucoes` |
| Backup consistente (VACUUM INTO + ZIP + manifesto SHA-256), verificação, restauração com cópia pré-restauração | Implementado | `tests/backup.rs`; página `/backup` |
| Exportação/importação JSON e CSV com validação, simulação, confirmação e backup automático | Implementado | `tests/interchange.rs`; página `Dados` |
| Exportação da planilha completa XLSX/ODS (com dados/vazia, 139 abas, fórmulas/gráficos preservados) | Implementado | `tests/workbook.rs` (5 testes, inclui ODS nativo reaberto no LibreOffice) e smoke `POST /api/export/workbook`; página `/planilha/exportar` |
| Importação controlada XLSX/ODS (pré-visualização, duplicidades, confirmação, backup automático, transação) | Implementado | `tests/workbook.rs`; `POST /api/workbook/import/preview|apply`; página `/planilha/importar` |
| Exportação PDF / 14 modelos CSV | Pendente | — |
| Mapeamento Dashboard → planilha | Implementado (56 de 56 entidades; 68 abas mapeadas) | `shared/dashboard/workbook_mapping.json`; `settings`, `settlements` e `stock_balances` não mapeadas (ver `PARITY_GAPS.md`) |
| Licença UOL (status via `uol-agent`, legado) | Implementado | `tests/license.rs`; página `/licenca` |
| **Ativação por serial textual KVS1 no Dashboard** (Ed25519, Computer ID `uol-hw-v1`, offline, registro local `0600`, gate de primeira execução) | Implementado | `tests/serial_activation.rs` (3 testes); `POST /api/license/activate-serial`; `fingerprint.rs`, `serial.rs`, `license.rs`; fluxo UI validado em CDP |
| Minha Licença (modalidade vitalícia, sem expiração, pagamento único, atualizações vitalícias, componentes, dispositivo, ativação, versão) | Implementado | página `/licenca`; campos retornados por `/api/license/status`; validado no fluxo CDP |
| Keyring público de produção UOL | Implementado (chave pública `key_3b2af21d4909fc85`; privada somente em `.korvetlia-private/lm-prod/`) | `shared/dashboard/uol-keyring.json`; `LICENSING.md`; restauração/emissão/ativação testadas |
| Novos módulos de paridade (produção, fiscal, pessoas, cotações, depósitos, inventário, caixa/transferências/orçamento, apontamentos) | Implementado (CRUD + derivações + mapeamento; detalhes de fórmulas da planilha ainda parciais) | `tests/parity.rs` (4 testes); 15 entidades novas; `PARITY_GAPS.md` |
| Relatórios JSON/CSV/PDF nativo + 55 modelos CSV | Implementado | `reports.rs`; `tests/parity.rs`; `/relatorios` |
| Autenticação local (token de sessão + Host/Origin) e permissões 0600/0700 | Implementado | `server::security_tests`; `smoke.sh` (401 sem token); `SECURITY.md` |
| Atualizador: manifesto assinado Ed25519 + SHA-256 + modos | Implementado (fundação) | `tests/updater.rs`; `/api/updates/status`, `/api/updates/verify`; página `/atualizacoes` |
| Atualizador: rede/download/instalação | Pendente | modo `desativada` sem rede; `UPDATER.md` |
| Runtime desktop local (HTTP 127.0.0.1 + UI embutida) | Implementado | `scripts/smoke.sh`; screenshots |
| Shell Tauri compilado / instaladores Windows/macOS/Android/iOS | Pendente | sem WebKitGTK neste ambiente; ver `ARCHITECTURE_DESKTOP_MOBILE.md` e `MOBILE.md` |
| CI (fmt, clippy, testes, build da UI) | Implementado | `.github/workflows/dashboard-ci.yml` (sem release/deploy) |

## 6. Paridade da planilha completa exportada (139 abas × Dashboard 0.3.0)

| Área | Na planilha completa | No Dashboard | Status de paridade |
|---|---|---|---|
| CRM, vendas, compras, estoque, financeiro, serviços, projetos, marketing, pessoas, documentos, fiscal | Abas operacionais com fórmulas e dashboards | 41 entidades CRUD + regras derivadas + dashboard agregado | **Parcial** (faltam automações e entidades listadas em `PARITY_GAPS.md`) |
| Biblioteca e operações (templates, kits, formulários, checklists, POPs, briefings, roteiros, jornadas, planos de ação, manuais) | 16 abas de biblioteca/operações + `BIBLIOTECA` | Catálogo interativo, builder e execução de kits; exporta registros para as abas mapeadas | **Implementado para dados; Parcial para edição na planilha** |
| Dashboards | 11 dashboards + 25 gráficos | Página inicial + KPIs/séries; DASH_PRODUCAO/ADMINISTRATIVO pendentes | **Parcial** |
| Calculadoras | 45 na aba CALCULADORAS | 45/45 no motor Rust | **Equivalente (45/45)** |
| Dados exportados | 139 abas | 56 de 56 entidades mapeadas (68 abas) | **Implementado (dados)** |
| Importação de alterações | — | 56 entidades mapeadas, pré-visualização + transação | **Implementado com escopo mapeado** |
| Ativação/licença | Painel `LICENCA` informativo, sem 2ª ativação | Serial textual Ed25519 + gate + Minha Licença | **Exclusivo do Dashboard** (a planilha não exige ativação) |
| Atualização automática | — | Fundação de manifesto assinado; sem rede/download | **Pendente de rede/artefatos** |
