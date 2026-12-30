# Korvetlia Suite Dashboard — 0.4.0 (candidato a release; não publicado)

Aplicativo local (desktop) da **Korvetlia Suite**: CRM + ERP em SQLite, biblioteca de templates e biblioteca/execução de kits operacionais, com 45 calculadoras do schema oficial e UI React responsiva em pt-BR.

> **Runtime desta build:** servidor HTTP local em Rust (`127.0.0.1`) + UI React/Vite embutida no binário + SQLite. **Não é um shell Tauri compilado** (veja "Limites honestos"). Nenhum dado sai da máquina; sem telemetria, sem CDN.

## Início rápido

Pré-requisitos: Rust estável (testado 1.101) e Node 22 + pnpm 9 (para compilar a UI). O SQLite é embutido via `rusqlite`/`bundled`.

```bash
# 1) UI (precisa existir antes do build Rust: é embutida com include_dir!)
cd frontend
pnpm install --frozen-lockfile
pnpm build

# 2) Backend + UI embutida
cd ../src-tauri
cargo build            # ou cargo build --release

# 3) Executar (abre http://127.0.0.1:7878 no navegador padrão)
./target/debug/korvetlia-suite-dashboard

# Opcional: dados fictícios de demonstração (banco sem clientes) e execução sem abrir navegador
./target/debug/korvetlia-suite-dashboard demo-data --data-dir /tmp/kv-demo
./target/debug/korvetlia-suite-dashboard --no-open --port 7900 --data-dir /tmp/kv-demo
```

Opções: `--port N`, `--data-dir DIR`, `--no-open`, `demo-data`, `version`, `--help`. Variáveis: `KORVETLIA_PORT`, `KORVETLIA_DATA_DIR`, `KORVETLIA_NO_BROWSER`, `KORVETLIA_UOL_AGENT` (legado opcional), `KORVETLIA_UOL_KEYRING` (keyring público alternativo), `KORVETLIA_UPDATER_MODE`, `KORVETLIA_UPDATER_PUBLIC_KEY`.

Dados padrão: `~/.local/share/korvetlia-suite-dashboard/` (`korvetlia.db` + `backups/`).

## O que está implementado

- **Banco:** SQLite WAL + `foreign_keys=ON` + `busy_timeout`, 6 migrações versionadas, seed do catálogo, 59 tabelas. **58 entidades** (57 físicas + `stock_balances` derivada) em **15 módulos** (inclui Produção e Fiscal gerencial).
- **CRUD genérico:** `/api/meta` descreve entidades/campos; UI "Dados" cria/edita/exclui com validação, busca, ordenação, paginação, exportação CSV/JSON e importação com simulação + confirmação + backup.
- **Regras derivadas (Rust):** totais de pedidos e itens; saldo/custo médio/valor de estoque a partir de movimentos; financeiro com liquidações parciais, situação, aging, juros/multa estimados e saldo de contas; pipeline CRM ponderado; clientes; compras/fornecedores; projetos/tarefas; campanhas (CPL/CAC/ROI/ROAS); documentos; prazos de OS.
- **Dashboard:** KPIs reais, alertas, metas, 6 gráficos ECharts (vendas mensais, fluxo financeiro, funil, top produtos/serviços, despesas por grupo, metas) e tabelas.
- **Calculadoras:** 45/45 do `schema.json` com fórmulas originais, memória de cálculo, interpretação, exemplo e avisos; testes de referência para todas.
- **Templates:** 16 modelos integrados; busca/filtros; preview; instalar (cria instância); personalizar campos/seções; duplicar; atualizar para nova versão do modelo preservando personalizações (rebase); ativar/desativar; desinstalar; CRUD de modelos personalizados.
- **Kits:** 11 kits integrados (72 componentes) + biblioteca de 63 componentes (formulários, checklists, POPs, briefings, mensagens, jornadas, planos de ação, manuais); criar/derivar/editar/reordenar/remover/versionar; execução ponta a ponta com snapshot, checklist com evidências, formulário validado, progresso, atraso, conclusão e relatório markdown.
- **Licença UOL por serial textual:** gate de primeira execução `Ativar Korvetlia Suite`, Computer ID copiável (`uol-hw-v1`, sem IP/MAC), verificação **Ed25519** offline do serial `KVS1…` emitido pelo License Manager privado, registro local `activation.json` (`0600` no Unix) e tela **Minha Licença** (vitalícia, sem expiração, pagamento único, atualizações vitalícias gratuitas, componentes, computador, datas e versões). Fallback legado via `uol-agent` mantido; sem chaves privadas.
- **Planilha completa ODS/XLSX:** `EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE` (139 abas, fórmulas/gráficos/validações preservados; com dados ou vazia; ODS e PDF nativos sem LibreOffice, em desktop e mobile) e **importação controlada** (pré-visualização, duplicidades/erros, confirmação, backup automático, transação). A planilha é incluída gratuitamente na licença, funciona offline e sem segunda ativação. Gate de licença ativa para exportar/importar.
- **Backup/restauração:** `VACUUM INTO` + ZIP + manifesto SHA-256; criptografia opcional por senha (Argon2id + XChaCha20-Poly1305); verificação; restauração validada com cópia `pre-restore-*.db`.
- **Atualizador:** manifesto assinado Ed25519 + SHA-256, modos `assistida`/`manual`/`desativada`, staging, confirmação, backup e rollback; feed oficial ainda não publicado.
- **Segurança:** bind `127.0.0.1`, CSP, cabeçalhos, limite de corpo, SQL parametrizado, sem shell, sem CORS.

Detalhes e lacunas: [`docs/desktop-mobile/FEATURE_PARITY_MATRIX.md`](../../docs/desktop-mobile/FEATURE_PARITY_MATRIX.md) e [`PARITY_GAPS.md`](../../docs/desktop-mobile/PARITY_GAPS.md).

## Rotas da UI

| Rota | Página |
|---|---|
| `/` | Dashboard executivo |
| `/dados/:entity` | Workbench CRUD genérico (ex.: `/dados/clients`, `/dados/orders`, `/dados/finance_titles`, `/dados/stock_balances`) |
| `/calculadoras`, `/calculadoras/:code` | Calculadoras (ex.: `/calculadoras/C01`) |
| `/templates` | Biblioteca de templates + instâncias |
| `/kits`, `/kits/:id` | Kits operacionais + builder/detalhe |
| `/execucoes`, `/execucoes/:id` | Execuções de kits + execução/relatório |
| `/planilha/exportar` | Exportar planilha completa (XLSX/ODS, com dados ou vazia) |
| `/relatorios` | Relatórios gerenciais (JSON/CSV/PDF) e modelos CSV |
| `/planilha/importar` | Importar planilha (pré-visualização, confirmação, backup, relatório) |
| `/licenca` | Minha Licença / Ativar Korvetlia Suite (serial textual) |
| `/documentos`, `/ajuda`, `/configuracoes` | Documentos, guia rápido e configurações |
| `/backup` | Backup e restauração |
| `/atualizacoes` | Atualizações |
| `/auditoria` | Trilha de auditoria |

## API HTTP (resumo)

| Método e rota | Função |
|---|---|
| `GET /api/health`, `GET /api/meta`, `GET /api/migrations` | Diagnóstico e metadados |
| `GET /api/dashboard?date=AAAA-MM-DD` | KPIs, alertas, séries |
| `GET /api/entities/:entity` · `POST` · `GET/PUT/DELETE /api/entities/:entity/:id` | CRUD genérico (busca `search`, filtros por coluna, `sort`, `limit`, `offset`, `date`) |
| `GET /api/entities/:entity/export?format=csv\|json` · `POST /api/entities/:entity/import` | Exportação/importação |
| `GET /api/options/:entity` | Opções para selects de referência |
| `GET /api/calculators` · `POST /api/calculators/:code/evaluate` | Calculadoras |
| `GET/POST /api/templates` · `GET/PUT/DELETE /api/templates/:id` · `POST /api/templates/:id/install` | Templates |
| `GET /api/template-instances` · `GET/PUT/DELETE /api/template-instances/:id` · `POST .../duplicate` · `POST .../rebase` | Instâncias |
| `GET/POST /api/kits` · `GET/PUT/DELETE /api/kits/:id` · `POST .../new-version` · `POST .../components` · `PUT .../components/order` · `PUT/DELETE .../components/:cid` | Kits e builder |
| `GET/POST /api/kit-executions` · `GET/PUT /api/kit-executions/:id` · `POST .../finish` · `GET .../report` · `POST .../items/:itemId/{complete,reopen,form,checks/:checkId}` | Execuções |
| `GET /api/license/status`, `GET /api/license/device`, `GET /api/license/keyring`, `POST /api/license/activate-serial` | Status/Minha Licença, Computer ID, keyring público e ativação por serial |
| `GET /api/workbook/info`, `POST /api/export/workbook`, `POST /api/workbook/import/{preview,apply}` | Planilha completa e importação controlada |
| `GET /api/reports`, `GET /api/reports/:code?format=json|csv|pdf`, `GET /api/models/csv[/:entity]` | Relatórios, PDF nativo e modelos CSV |
| `GET /api/updates/status` · `POST /api/updates/verify` | Atualizador |
| `GET/POST /api/backups` · `POST /api/backups/:id/{verify,restore}` · `GET /api/backups/:id/download` | Backup |
| `GET /api/export/all` · `GET /api/audit` | Exportação total e auditoria |

Erros retornam `{"error": "...", "details": [...]}` com status adequado (400/404/405/409/413/422/500). `GET /` e `/assets/*` servem a UI embutida.

## Testes e verificação

```bash
cd src-tauri
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test                                      # 37 testes

cd ../frontend && pnpm build                    # tsc strict + Vite

cd .. && bash scripts/smoke.sh                  # 38 verificações de API (+ visual se houver Chrome/Node)
# Para regenerar screenshots em docs/desktop-mobile/screenshots:
bash scripts/smoke.sh ../../docs/desktop-mobile/screenshots
```

Evidências: `docs/desktop-mobile/TESTING.md`, `docs/desktop-mobile/screenshots/` (16 PNGs reais + `ui-smoke-report.json`).

## Estrutura

```
apps/korvetlia-suite-dashboard/
├── README.md · THIRD_PARTY_NOTICES.md · .gitignore
├── frontend/                 # React + TS + Vite (src/, index.html, package.json, pnpm-lock.yaml)
├── src-tauri/                # crate Rust `korvetlia-suite-dashboard` (SEM dependência Tauri)
│   ├── Cargo.toml · Cargo.lock
│   ├── src/                  # main, server, db, meta, entities, domain, calc, library, backup, license, updater, interchange, demo, error, static_assets
│   └── tests/                # 8 suítes (37 testes)
├── scripts/
│   ├── extract_schema.py     # gera shared/dashboard/{calculators,entities}.json do schema.json
│   ├── build_library.py      # gera shared/dashboard/library.json (catálogo autoral)
│   ├── smoke.sh              # smoke de API + visual
│   └── ui-smoke.mjs          # Chrome headless via CDP (sem dependências)
└── ../../shared/dashboard/   # metadados e catálogo embutidos no binário (versionados)
```

Documentação completa em [`docs/desktop-mobile/`](../../docs/desktop-mobile/): arquitetura, modelo de dados, paridade, lacunas, licenciamento, atualizador, backup, rollback, migrações, segurança, privacidade, compatibilidade, testes, build, troubleshooting, changelog e avisos de terceiros.

## Limites honestos (resumo)

- **Sem Tauri compilado / sem instaladores Windows, macOS, Linux empacotados ou apps mobile nativos.** O runtime entregue é o servidor local Rust + navegador; o roteiro para Tauri está em `docs/desktop-mobile/ARCHITECTURE_DESKTOP_MOBILE.md`.
- **Sem autenticação** na API local (modelo single-user; ver `SECURITY.md`).
- **Paridade parcial com a planilha de 121 abas**: produção, fiscal, cotações, depósitos, inventário, horas/ausências/reembolsos, transferências/orçamento financeiro, DRE completo, relatórios e geração automática de parcelas/movimentos não existem; dashboards são recortes. Lista completa em `PARITY_GAPS.md`.
- **Paridade parcial em detalhes:** exportação/importação XLSX/ODS cobre 58/58 entidades (68 abas); ODS e PDF do workbook são nativos em desktop/mobile (sem LibreOffice; PDF traz rótulos/dados, não recalcula fórmulas/gráficos). Excel Desktop/OnlyOffice/WPS/mobile não homologados. Rateios fiscais finos/inscrição estadual/CNPJ alfanumérico permanecem pendentes; ver `docs/desktop-mobile/PARITY_GAPS.md`.
- **Atualizador sem rede** (verificação de manifesto implementada; download/instalação pendentes).
- Shell Tauri 2 em `desktop/` (builds de validação em CI; instaladores assinados/mobile e releases oficiais ainda não publicados). Atualizador sem rede/download/rollback; sem autenticação multiusuário (token de sessão local + Host/Origin + permissões 0600).
- **Criptografia em repouso:** não há criptografia transparente do SQLite; proteção por permissões `0600`/`0700`, disco do SO e backup manual. API local usa token de sessão por processo e validação de Host/Origin.

Licença do app: proprietária (ver `LICENSE-PROPRIETARIA.md` e `EULA.md` na raiz do repositório Korvetlia Suite; `docs/desktop-mobile/LICENSING.md`). Política comercial vigente: **pagamento único + licença vitalícia, sem prazo de expiração, com atualizações vitalícias e gratuitas do mesmo produto**; preço definido individualmente por proposta personalizada. O app está em 0.4.0 (candidato a release; sem release publicada — ver `PARITY_GAPS.md`). Bibliotecas de terceiros: ver `THIRD_PARTY_NOTICES.md`.
