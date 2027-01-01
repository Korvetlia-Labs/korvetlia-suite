# Korvetlia Suite Dashboard — 0.6.0 (release oficial v0.6.0)

Aplicativo local da **Korvetlia Suite**: CRM + ERP em SQLite, biblioteca de templates e execução de kits, 45 calculadoras, planilha completa 139 abas (XLSX/ODS/PDF nativos), 5 relatórios (JSON/CSV/PDF), backup/restauração, atualizador assinado e licenciamento offline **KVS2 → KVR → KVA + KRL**. UI React/Vite em pt-BR embutida no binário Rust; shell Tauri 2 para desktop/mobile.

> **Runtime:** servidor HTTP local em Rust (`127.0.0.1`, token de sessão, Host/Origin, rate limit, CSP) + UI React embutida via `include_dir!` + SQLite WAL. Nenhum dado sai da máquina; sem telemetria, sem CDN.

## Início rápido

Requisitos: Rust estável e Node 22 + pnpm 9 (UI embutida no build Rust). SQLite é compilado via `rusqlite/bundled`.

```bash
cd frontend && pnpm install --frozen-lockfile && pnpm build
cd ../src-tauri && cargo build --release
./target/release/korvetlia-suite-dashboard --no-open --port 7878   # http://127.0.0.1:7878
```

Opções: `--port N`, `--data-dir DIR`, `--no-open`, `demo-data`, `version`, `--help`.
Variáveis: `KORVETLIA_PORT`, `KORVETLIA_DATA_DIR`, `KORVETLIA_NO_BROWSER`, `KORVETLIA_KVA_KEYRING` (apenas testes; o build de produção usa o keyring embutido), `KORVETLIA_UPDATER_MODE`, `KORVETLIA_UPDATER_PUBLIC_KEY`.
Dados padrão: `~/.local/share/korvetlia-suite-dashboard/` (`korvetlia.db`, `backups/`, `license/`).

## Licenciamento offline (0.6.0)

- **KVS2:** serial comercial assinado pelo License Manager (identifica licença, titular, produto e `max_installations`); **não ativa sozinho**. KVS1 e chaves antigas são rejeitados.
- **KVR:** o Dashboard gera uma solicitação exclusiva da instalação (chave Ed25519 local + hashes de hardware) e salva/copia o `.kvr`.
- **KVA:** o administrador emite no License Manager uma autorização individual assinada com Ed25519; o Dashboard valida assinatura, hash, produto, licença, instalação, hardware (tolerância de 1 componente), expiração, integridade e revogação local usando apenas o keyring público embutido (`shared/dashboard/kva-keyring.json`).
- **KRL:** lista de revogação offline assinada e monotônica; importável em Minha Licença/Ativação, com rejeição de rollback.
- **Armazenamento local:** `license/installation.json` (chave da instalação) e `license/activation.json` (KVA + vínculo local), ambos `0600`; o serial comercial não é armazenado.

Keyring embutido 0.6.0: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED histórica, `key_0d4fd685edbeda4f` RETIRED histórica. Endpoints: `GET /api/license/status|device|installation|keyring`, `POST /api/license/request`, `POST /api/license/preview-kva`, `POST /api/license/activate-kva`, `POST /api/license/import-revocation-list`. `POST /api/license/activate-serial` retorna `422 LEGACY_FLOW_REMOVED`.

## Funcionalidades

- **Banco:** SQLite WAL + `foreign_keys=ON` + `busy_timeout`, migrações versionadas, 58 entidades em 15 módulos, CRUD schema-driven com validação, busca, ordenação, paginação, CSV/JSON, simulação + confirmação + backup na importação.
- **Regras derivadas em Rust:** totais de pedidos/itens, estoque/custo médio, financeiro/liquidações/aging, funil CRM, compras, projetos, campanhas, documentos, prazos de OS.
- **Dashboard:** KPIs, alertas, metas, 7 gráficos ECharts e tabelas.
- **Calculadoras:** 45/45 com fórmulas, memória de cálculo, interpretação e exemplos.
- **Templates e kits:** 16 templates integrados e 11 kits operacionais; instâncias, personalizações, execuções com formulários/checklists/briefings e relatórios.
- **Planilha completa:** 139 abas em XLSX/ODS/PDF nativos (com dados ou vazia) e importação controlada com pré-visualização/backup/transação; sem LibreOffice.
- **Relatórios:** 5 relatórios (inclui DRE) em JSON/CSV/PDF + modelos CSV por entidade.
- **Backup/restauração:** ZIP/SQLite com manifesto, SHA-256 e restauração preservando banco anterior.
- **Atualizador:** manifesto assinado, staging, verificação SHA-256, confirmação, backup, rollback e histórico.
- **Desktop/mobile:** shell Tauri 2 em `desktop/src-tauri` com capability para UI local (`remote.urls 127.0.0.1/localhost`) e diálogo nativo (`dialog:allow-save/open`, `fs` leitura/escrita); builds Linux/Windows/macOS/Android e iOS ARM64 (IPA não assinado).

## Testes

```bash
cd src-tauri
cargo test --locked
cargo clippy --locked --all-targets -- -D warnings
cargo fmt --check
cd .. && bash scripts/smoke.sh            # API + (se Chrome) telas reais
python3 scripts/verify_acl.py
```

Evidências em `docs/desktop-mobile/HOMOLOGATION.md`; notas em `docs/desktop-mobile/RELEASE-NOTES-0.6.0.md`.
