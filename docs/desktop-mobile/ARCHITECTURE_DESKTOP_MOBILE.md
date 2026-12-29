# Arquitetura desktop/mobile — Korvetlia Suite Dashboard 0.3.0

## 1. Decisão de runtime (honesta)

Este ambiente **não** permite compilar Tauri (faltam WebKitGTK/GTK dev headers e `pkg-config`). Em vez de simular um build Tauri, a versão 0.3.0 entrega um **runtime desktop local** real e funcional:

```
┌──────────────────────────────────────────────────────────────────────────┐
│  korvetlia-suite-dashboard (binário Rust — src-tauri/, sem dependência   │
│  de Tauri nesta build)                                                    │
│                                                                          │
│  ┌────────────────┐   HTTP 127.0.0.1:<porta>   ┌──────────────────────┐  │
│  │  UI React/Vite │ ◀────────────────────────── │  Servidor tiny_http  │  │
│  │  embutida      │   /api/* (JSON) + estáticos │  (thread por req.)   │  │
│  │  (include_dir) │ ──────────────────────────▶ │  + CSP/headers       │  │
│  └────────────────┘                              └──────────┬───────────┘  │
│                                                             │              │
│                              ┌──────────────────────────────▼───────────┐  │
│                              │ AppState (Mutex<Connection>)              │  │
│                              │  SQLite WAL + migrações + regras Rust     │  │
│                              │  calc.rs · domain.rs · entities.rs        │  │
│                              │  library.rs · backup.rs · license.rs      │  │
│                              │  updater.rs · interchange.rs              │  │
│                              └───────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────┘
          │                                   │
          ▼                                   ▼
  ~/.local/share/korvetlia-suite-dashboard/   uol-agent (opcional, via env/path)
   ├── korvetlia.db (+ -wal/-shm)               └─ status --product korvetlia-suite --json
   └── backups/*.zip, pre-restore-*.db
```

- **Binário:** `korvetlia-suite-dashboard` (Cargo package `korvetlia-suite-dashboard`, lib `korvetlia_dashboard`). Crate em `apps/korvetlia-suite-dashboard/src-tauri/` — o nome do diretório segue a convenção Tauri, mas **não há dependência `tauri`** no `Cargo.toml`.
- **Frontend:** React 18 + TypeScript strict + Vite 6, compilado para `frontend/dist` e **embutido no binário** via `include_dir!` (nenhum CDN, fonte ou script remoto). O binário é autocontido após o build.
- **Rede:** o servidor escuta apenas em `127.0.0.1` (porta padrão 7878; se ocupada, tenta as 19 seguintes). Não há cliente HTTP de saída (sem telemetria, sem CDN, sem updater de rede).
- **Navegador:** o binário tenta abrir a URL no navegador padrão (`xdg-open`/`open`/`cmd`), a menos que `--no-open` ou `KORVETLIA_NO_BROWSER=1`. Em servidor/headless basta acessar a URL impressa.

### 1.1 Por que não há `tauri.conf.json`/`src-tauri/tauri.conf.json` "de fachada"
Um scaffold Tauri não compilado poderia sugerir um shell desktop que não existe. A fronteira para Tauri está documentada na seção 5 e o código já está organizado para isso (lib separada do `main`, estado e rotas independentes do servidor HTTP).

## 2. Módulos do backend (`src-tauri/src/`)

| Módulo | Responsabilidade |
|---|---|
| `main.rs` | CLI: `--port`, `--data-dir`, `--no-open`, `demo-data`, `version`, `--help`; escolha de porta livre; abertura do navegador. |
| `lib.rs` | Exporta módulos públicos e `open_database(data_dir)`. |
| `server.rs` | `AppState`, roteamento `/api/*`, leitura de corpo com limite (2 MiB JSON; 32 MiB importação), respostas JSON/download, arquivos estáticos, CSP e cabeçalhos de segurança. |
| `static_assets.rs` | Resolve arquivos da UI embutida (`include_dir!`) com MIME e fallback SPA para `index.html`. |
| `meta.rs` | Carrega `shared/dashboard/entities.json`, `calculators.json` e `library.json` (embutidos com `include_str!`). |
| `db.rs` | PRAGMAs (WAL, `foreign_keys=ON`, `busy_timeout=5000`, `synchronous=NORMAL`), migrações versionadas, seed do catálogo, auditoria, carga de config. |
| `entities.rs` | CRUD genérico dirigido por metadados: validação de tipos/obrigatórios/opções/FKs, conversão BRL ↔ centavos, geração de IDs estáveis, busca/filtro/ordenação/paginação, opções para selects. |
| `domain.rs` | Regras derivadas (pedidos, estoque, financeiro, CRM, compras, fornecedores, clientes, projetos, tarefas, campanhas, documentos, quitações) e agregação do dashboard. |
| `calc.rs` | Tokenizer, parser e avaliador seguro das fórmulas do schema; registro das 45 calculadoras; validação de entradas. |
| `library.rs` | Templates (instalar/personalizar/rebase/duplicar/desinstalar), kits (builder/versão) e execuções (checklist, formulário, conclusão, relatório). |
| `interchange.rs` | Exportação/importação CSV e JSON, parser CSV (aspas, `;`/`,`, BOM, quebras de linha), simulação, confirmação e backup pré-importação. |
| `backup.rs` | Snapshot `VACUUM INTO`, ZIP com manifesto, SHA-256, listagem/verificação, restauração com `integrity_check` e cópia pré-restauração. |
| `license.rs` | Ativação por serial local (`activation.json` 0600), status/minha licença, fallback legado via `uol-agent` (env `KORVETLIA_UOL_AGENT`/PATH). |
| `fingerprint.rs` | Computer ID estável `uol-hw-v1` (SHA-256, sem IP/MAC). |
| `serial.rs` | Verificação de serial textual KVS1 (payload canônico + Ed25519 + produto/dispositivo/modalidade) e keyring público. |
| `workbook.rs` | Exportação da planilha completa XLSX/ODS (139 abas) e importação controlada (preview/apply com backup e transação). |
| `updater.rs` | Modelo do manifesto assinado, canonicalização, SHA-256, Ed25519, modos e status. |
| `demo.rs` | Dados fictícios via CLI `demo-data` (nunca automático). |
| `error.rs` | `AppError` com status HTTP, mensagem pt-BR e detalhes por campo. |

## 3. Frontend (`frontend/src/`)

- `main.tsx` / `App.tsx`: `QueryClientProvider` (TanStack Query), `MetaContext` (metadados de `/api/meta`), `BrowserRouter` com rotas SPA.
- `components/Layout.tsx`: sidebar fixa colapsável no desktop; drawer com overlay e `bottom-nav` no mobile; topbar; toasts (Zustand).
- `components/EntityPage.tsx` + `EntityForm.tsx`: workbench CRUD genérico — tabela com busca/ordenação/paginação, formulário schema-driven (selects, refs com busca de opções, JSON, percentuais em %, valores BRL), importação com simulação, exportação CSV/JSON e exclusão confirmada.
- `pages/DashboardPage.tsx`: KPIs, alertas e 6 gráficos ECharts (vendas mensais, fluxo financeiro, funil CRM, top produtos, despesas por grupo, metas) + tabelas de pedidos e contas.
- `pages/CalculatorsPage.tsx`: lista por categoria + detalhe com entradas, resultados, interpretação, memória, fórmula e avisos.
- `pages/TemplatesPage.tsx`: biblioteca, preview, instalação, personalização por campos/seções, rebase com relatório de preservadas/descartadas, duplicação, ativação, desinstalação.
- `pages/KitsPage.tsx`, `KitDetailPage.tsx`: catálogo, derivar, criar, builder de componentes (adicionar/editar/reordenar/remover), nova versão.
- `pages/ExecutionsPage.tsx`, `ExecutionDetailPage.tsx`: iniciar execução, checklist com evidências, formulário dinâmico validado, concluir/reabrir, progresso, atraso, conclusão com relatório markdown.
- `pages/LicensePage.tsx`, `BackupPage.tsx`, `UpdatesPage.tsx`, `AuditPage.tsx`: painéis dedicados.
- `styles.css`: design system próprio com tokens oficiais de marca (grafite/prata/cromo), responsivo em 1240/1080/900/640 px.

## 4. Fluxo de dados e autoridade

1. Toda validação, geração de ID, cálculo, persistência e backup acontece no **Rust**; o frontend apenas apresenta e envia intenções.
2. Metadados (`/api/meta`) descrevem entidades, campos, tipos, opções, FKs e campos derivados — a UI não tem regras de negócio duplicadas (exceto máscaras/conversão de exibição).
3. Campos derivados **não existem como colunas** no SQLite: são recalculados em cada leitura a partir dos fatos (itens, movimentos, liquidações etc.).
4. Datas de referência: `?date=AAAA-MM-DD` nas rotas de leitura/dashboard (padrão: data local atual); usado para atraso, aging e situação.
5. Acesso ao banco: um `Mutex<Connection>` no `AppState`; cada requisição adquire o lock, executa e libera (SQLite local, uso single-user).

### 4.1 Fronteira "Tauri-ready"
Para transformar este runtime em app Tauri 2 quando o ambiente tiver WebKitGTK/GTK (Linux), WebView2 (Windows) ou WKWebView (macOS):
1. Adicionar `tauri`/`tauri-build` e `tauri.conf.json` apontando `frontendDist` para `../frontend/dist` (o `beforeBuildCommand` já pode ser `pnpm build`).
2. Reutilizar a lib `korvetlia_dashboard` sem alterações: inicializar `AppState` no `setup` e (a) expor comandos `#[tauri::command]` que chamam `server::route`, ou (b) subir o `run_server` em `127.0.0.1` numa porta livre e apontar a janela para a URL.
3. Trocar `~/.local/share/...` por `app.path().app_data_dir()`.
4. Manter `CSP`, limites de corpo e validação no lado Rust.
5. Empacotar por plataforma com assinatura de código (ver `RELEASES.md`).

Nada disso foi executado nesta build; é um roteiro de integração, não uma alegação de funcionamento.

## 5. Limites conhecidos
Ver `PARITY_GAPS.md` e `SECURITY.md`. Em resumo: sem autenticação, sem rede/updater remoto, sem builds nativos Windows/macOS/mobile, sem criptografia em repouso.
