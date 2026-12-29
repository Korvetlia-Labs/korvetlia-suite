# Processo de releases — 0.1.0

> **Direito às atualizações:** a licença comercial vigente inclui **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas, sem pagamento adicional** (sem obrigação de periodicidade/quantidade mínima nem de desenvolvimento; mudança de numeração/arquitetura/interface/tecnologia não cria automaticamente produto novo; produtos independentes não incluídos). O que esta build entrega é apenas a **fundação técnica** do atualizador; a verificação de rede/instalação/rollback automático permanece pendente e não cria modalidade de atualização paga.

## 1. O que foi produzido e verificado nesta versão

| Artefato | Estado | Observação |
|---|---|---|
| Binário local Linux x86_64 `korvetlia-suite-dashboard` (Rust, UI embutida) | **Compilado e testado** (`cargo build` / `cargo test`; debug validado em smoke) | `src-tauri/target/debug/korvetlia-suite-dashboard` (não versionado) |
| Build de release otimizada (`cargo build --release --locked`, Linux x86_64) | **Compilado** (binário de ~6,5 MB, `opt-level=2`, `strip=true`) | `src-tauri/target/release/korvetlia-suite-dashboard` (não versionado; smoke usa o build debug) |
| Instalador Linux `.deb`/AppImage | **Pendente** | requer empacotador (ex.: `cargo-deb`, `tauri-bundler`) |
| Instalador Windows `.msi`/`.exe` | **Não construído** (ambiente Linux sem toolchain/WebView2) | — |
| Instalador macOS `.dmg`/`.app` | **Não construído** | — |
| Android / iOS | **Não construído** | ver `MOBILE.md` |
| Publicação (GitHub Releases, lojas, site) | **Não executada** | nenhum workflow de publicação foi criado |

O repositório **não** publica releases automaticamente. O workflow `.github/workflows/dashboard-ci.yml` tem apenas `contents: read` e não faz deploy nem push.

## 2. Versionamento

- Versão do app: `Cargo.toml` (`version = "0.1.0"`), refletida em `GET /api/health`, `/api/meta` e `/api/updates/status`.
- Versão do produto/planilha de referência: `schema_version` `1.0.0` (não confundir com a versão do app).
- `product_id` do UOL e do atualizador: **sempre** `korvetlia-suite` (não criar novo product_id em releases).
- Banco: versão de schema controlada por `schema_migrations` (ver `DATABASE_MIGRATIONS.md`); um app novo pode abrir bancos de versões anteriores aplicando migrações pendentes.
- Changelog: `docs/desktop-mobile/CHANGELOG.md` (e `THIRD_PARTY_NOTICES.md` atualizado se dependências mudarem).

## 3. Checklist de release (quando o ambiente permitir)

1. `python3 apps/korvetlia-suite-dashboard/scripts/extract_schema.py` e `build_library.py` (se schema/biblioteca mudarem) — conferir diff em `shared/dashboard/`.
2. `cd frontend && pnpm install --frozen-lockfile && pnpm build` (typecheck + bundle em `frontend/dist`).
3. `cd src-tauri && cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test && cargo build --release`.
4. `bash scripts/smoke.sh` (API + UI headless; anexar `ui-smoke-report.json`).
5. Atualizar `CHANGELOG.md`, `FEATURE_PARITY_MATRIX.md` e `PARITY_GAPS.md` com o que mudou de fato.
6. Gerar manifesto de atualização (`korvetlia-update-manifest`) com hashes SHA-256 dos artefatos e assinar com a chave privada de release **fora do repositório** (a chave pública correspondente entra via `KORVETLIA_UPDATER_PUBLIC_KEY` ou keyring de build).
7. Assinar instaladores (Authenticode no Windows, codesign/notarização no macOS, pacote assinado no Linux).
8. Publicar manualmente (fora do CI deste repositório) e anexar hashes/assinaturas.

## 4. Suporte a plataformas (expectativa x evidência)

| Plataforma | Status |
|---|---|
| Linux x86_64 (navegador Chromium) | **Verificado** nesta máquina (build, testes, smoke, screenshots) |
| Linux desktop via Tauri | Projetado (ver `ARCHITECTURE_DESKTOP_MOBILE.md` §4), **não compilado** (sem WebKitGTK/GTK dev) |
| Windows 10/11 | Não construído nem testado; Rust/SQLite/UI portáveis; requer MSVC/WebView2 e teste real |
| macOS | Não construído nem testado |
| Android / iOS | Não construído nem testado |
