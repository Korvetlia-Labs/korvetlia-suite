# Processo de releases — Dashboard 0.3.0 (em desenvolvimento)

> **Direito às atualizações:** a licença comercial vigente inclui **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas, sem pagamento adicional**. O que esta build entrega é a **fundação técnica** do atualizador; verificação de rede/instalação/rollback automático permanece pendente e não cria modalidade de atualização paga.

## 1. O que foi produzido e verificado nesta versão

| Artefato | Estado | Observação |
|---|---|---|
| Binário local Linux x86_64 `korvetlia-suite-dashboard` (Rust, UI embutida) | **Compilado e testado** (debug + release) | `src-tauri/target/debug` e `target/release` (não versionados) |
| Testes e smoke locais | **Executados** | 45 testes de integração + unitários; 44/44 smoke API; 24/24 telas; fluxo CDP de ativação por serial + exportação XLSX |
| Linux `.deb`/RPM/AppImage (x86_64 e ARM64) | **Compilado e empacotado (não assinado)** em CI (run `52606315205`) | artefatos de validação sem assinatura; ver `validation-builds-0.3.0.md`; instalação GUI não homologada |
| Windows `.msi`/NSIS `.exe` (x64 e ARM64) | **Compilado e empacotado (não assinado)** em CI (run `52606315205`) | sem Authenticode; instalação/execução não homologadas |
| macOS Apple Silicon `.dmg` | **Compilado e empacotado (sem codesign/notarização)** em CI (run `52606315205`) | macOS Intel (`macos-15-intel`) ficou na fila de runners; sem assinatura Apple |
| Android ARM64/ARMv7/x86_64 (APK/AAB assinado) | **Não construído** | requer inicialização Android (Java/SDK/NDK indisponíveis neste ambiente), keystore própria e testes em dispositivo/emulador |
| iOS/iPadOS ARM64 | **Não construído** | requer macOS + Xcode + credenciais Apple/TestFlight |
| Publicação (GitHub Releases, lojas) | **Não executada** | nenhuma release/tag nova criada; artefatos atuais são builds de validação não assinados (artifacts do Actions, retenção 14 dias), não releases comerciais |

O repositório **não** publica releases automaticamente. `.github/workflows/dashboard-ci.yml` permanece somente leitura/validação, sem deploy nem push.

## 2. Versionamento

- Versão do app: `Cargo.toml` / `frontend/package.json` = `0.3.0`, refletida em `/api/health`, `/api/meta` e `/api/updates/status`. Número escolhido para não reutilizar as tags históricas `v0.1.0`, `v0.2.0` e `v1.0.0`; **nenhuma tag/release nova foi criada**.
- Planilha comercial: `v1.0.0` congelada em `05_VERSOES_COMERCIAIS/v1.0.0/` (intocada). O template de exportação do Dashboard é derivado separadamente em `shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx` (137 abas).
- `product_id` UOL/atualizador: sempre `korvetlia-suite`.
- Changelog: `docs/desktop-mobile/CHANGELOG.md` e `CHANGELOG.md` da raiz.
- **Próxima versão comercial** (diretório em `05_VERSOES_COMERCIAIS/`, manifesto/hashes/notas/tag/GitHub Release) só deve ser criada quando houver artefatos reais compilados, empacotados, assinados e homologados. Nada disso foi fabricado nesta execução.

## 3. Checklist de release (quando o ambiente permitir)

1. Gerar par de chaves UOL de **produção** no License Manager privado, distribuir apenas a chave pública e validar o keyring de produção no Dashboard; manter a chave dev rotulada apenas para testes.
2. `python3 apps/korvetlia-suite-dashboard/scripts/build_export_template.py` (se schema/biblioteca/template mudarem) — conferir 137 abas, 25 gráficos e mapeamento.
3. `cd frontend && pnpm install --frozen-lockfile && pnpm build`; `cd ../src-tauri && cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test && cargo build --release`.
4. `bash scripts/smoke.sh docs/desktop-mobile/screenshots` (API + UI; anexar `ui-smoke-report.json`).
5. Compilar/empacotar por SO/arquitetura em runners nativos: Windows x64/ARM64 (NSIS/MSI + Authenticode), Linux x86_64/ARM64 (AppImage/DEB/RPM), macOS Intel/Apple Silicon (`.app`/`.dmg` + codesign/notarização), Android ARM64/ARMv7/x86_64 (APK/AAB assinado), iOS/iPadOS ARM64 (archive/TestFlight) — cada um com evidência de instalação, execução, banco local, backup/restauração, exportação/importação, licenciamento e atualização.
6. Gerar SBOM, SHA-256, manifesto de atualização assinado (Ed25519) com chave privada de release fora do repositório; nunca reutilizar chaves entre UOL, updater, Authenticode, Apple e Android.
7. Criar nova pasta em `05_VERSOES_COMERCIAIS/` para a nova versão, manifesto/hashes/notas, tag nova e GitHub Release somente após autorização expressa; atualizar website/downloads com artefatos reais e hashes.
8. Atualizar `CHANGELOG.md`, `PROJECT_STATUS.md`, `FEATURE_PARITY_MATRIX.md`, `PARITY_GAPS.md`, `TESTING.md`, este documento e o site.

## 4. Suporte a plataformas (expectativa × evidência)

| Plataforma | Status real |
|---|---|
| Linux x86_64 — runtime local + UI (Chromium headless) | **Compilado, testado e homologado localmente** (sem instalador empacotado) |
| Linux x86_64 — Tauri `.deb`/RPM/AppImage | **Compilado/empacotado em CI como validação não assinada** (run `52606315205`) |
| Linux ARM64 | **Compilado/empacotado em runner ARM64 como validação não assinada** |
| Windows x64 / ARM64 | **Compilado/empacotado em runners Windows (NSIS/MSI x64, NSIS ARM64) como validação não assinada** |
| macOS Apple Silicon / Intel | **Apple Silicon: compilado/empacotado `.dmg` em CI (sem codesign/notarização); Intel: job `macos-15-intel` pendente de runner** |
| Android ARM64 / ARMv7 / x86_64 | **Não construído nem testado** (requer Android SDK/NDK, keystore, testes em dispositivo/emulador) |
| iOS / iPadOS ARM64 | **Não construído nem testado** (requer macOS/Xcode/credenciais Apple) |
| Planilha XLSX/ODS (exportada) | Homologada em **LibreOffice Calc 26.2 (Linux)** + leitura/escrita `calamine`; Excel Desktop/OnlyOffice/WPS/mobile **não homologados** |
