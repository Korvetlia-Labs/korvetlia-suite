# Testes e evidências — Korvetlia Suite Dashboard 0.3.0 (30/12/2026)

> Evidências separadas por ambiente. Um build compilado não substitui teste de
> execução; um teste em emulador/simulador não substitui dispositivo físico; nada
> aqui é release comercial assinada/publicada.

## 1. Núcleo Rust — 69 testes (8 unitários + 61 integração)

```bash
cd apps/korvetlia-suite-dashboard/frontend && pnpm install --frozen-lockfile && pnpm build
cd ../src-tauri
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
```

| Suíte | Testes | Cobertura |
|---|---|---|
| unitários (`lib`) | 8 | fingerprint `uol-hw-v1` (vetor fixo/componentes), serial/helpers, planilha |
| `tests/backup.rs` | 3 | backup/restauração, manifesto/SHA-256, cópia pré-restauração |
| `tests/calculators.rs` | 6 | 45/45 calculadoras, casos-limite, memória/interpretação/avisos |
| `tests/crud_domain.rs` | 9 | migrações/seed, CRUD/validações, dinheiro, totais, estoque, CRM, financeiro, dashboard |
| `tests/http_api.rs` | 4 | rotas API, CRUD, export/import, efeitos colaterais/limpeza via API, rotas do atualizador |
| `tests/interchange.rs` | 3 | CSV/JSON dry-run/confirmação/backup/upsert/exportação |
| `tests/library.rs` | 5 | 16 templates, 11 kits, builder, execução e atraso |
| `tests/license.rs` | 4 (`cfg(unix)`) | compatibilidade sem agente; agente falso ACTIVE/NOT_ACTIVATED/saída inválida (shell) |
| `tests/mobile_identity.rs` | 2 | identidade Android/iOS persistente, `0600`, escopo de plataforma, regeneração segura |
| `tests/parity.rs` | 8 | novos módulos/derivações, relatórios/DRE/PDF/CSV, 139 abas, reconciliação de efeitos de pedidos/compras, ajuste de inventário, produção (BOM/consumo/entrada), liquidação preservada |
| `tests/serial_activation.rs` | 3 | keyring público, ativação KVS1 ponta a ponta/campos de Minha Licença, mesmo serial aceito em outro Computer ID e serial titular `*`/`uol-any-device-v1`, rejeições de assinatura/produto/modalidade/status |
| `tests/updater.rs` | 5 | base64/key_id, manifesto válido/adulterado, hash de artefato, modos e keyring |
| `tests/updater_flow.rs` | 4 | check→download→apply→rollback com HTTP local, backup banco+binário, rejeição de adulteração/hash, modos, keyring independente, verificação pós-reinício |
| `tests/workbook.rs` | 5 | 139 abas/vazio, dados, ODS nativo (LibreOffice), roundtrip import/preview/apply/backup, duplicidades |

Resultados locais: `cargo fmt --check` OK; `cargo clippy --all-targets -- -D warnings`
OK; `cargo test --locked` — todas as suítes `ok` (workbook ODS ~100 s).

## 2. Testes nativos em CI por sistema

Workflow `Dashboard Desktop Build (Tauri 2)` / `Dashboard Mobile Build`:

| Runner | Teste nativo | Resultado |
|---|---|---|
| Linux x86_64 | testes Linux no job de build + smoke `.deb` | `cargo test` (subset) OK; `.deb` instalado, iniciado 25 s sob Xvfb, `korvetlia.db` criado, removido |
| Linux ARM64 | `cargo test --locked` | **OK** (run `52782879311`, job `Testes nativos Linux ARM64`) |
| Windows x86_64 | `cargo test --locked` | **OK** (run `52782879311`, job `Testes nativos Windows x86_64`) |
| macOS Intel / Apple Silicon | `cargo test --locked` dentro dos jobs de build | execução adicionada no workflow final (ver último run em `HOMOLOGATION.md`) |
| Android | build Gradle/Rust 4 ABIs + emulador x86_64 API 35 | build **OK**; smoke emulador na run final (ver `HOMOLOGATION.md`) |
| iOS | build Xcode simulador ARM64 + execução em simulador | **OK** (run `52782879653`: app lançado `com.korvetlia.suite`, screenshot/log capturados; ver `HOMOLOGATION.md` após correção de viewport) |

## 3. Frontend e smoke local

- `pnpm build` (`tsc --noEmit` + Vite 6): OK; bundle local sem recursos remotos.
- `scripts/smoke.sh`: **45/45 verificações de API** (token/cookie, Host/Origin,
  health/meta, CRUD, calculadoras, templates/kits, licença, workbook 139 abas,
  export XLSX, import preview/sem confirmação, backups, updates/status, headers)
  e **25/25 telas** no smoke visual desktop/mobile (Chrome headless/CDP),
  relatório em `screenshots/ui-smoke-report.json`.
- Fluxo de ativação por serial de produção validado em ambiente controlado
  (restauração de backup UOL de produção → emissão → serial KVS1 → ativação no
  Dashboard, `ACTIVE`/Vitalícia/Sem expiração/Pagamento único).

## 4. Planilha

- Exportação XLSX (139 abas, fórmulas/gráficos/estilos) validada por `calamine` e
  estrutura; modo vazio sem dados de negócio; com dados de todas as 56 entidades.
- ODS nativo convertido/reaberto no LibreOffice Calc 26.2 (Linux) no teste
  `ods_export_is_native_odf_when_libreoffice_available`.
- PDF do workbook completo: requisição HTTP 200, `%PDF-1.7`, **17.322.007 bytes**,
  **72,2 s** (modo vazio, com `soffice`; 139 abas) — lento/grande por natureza.
- Importação XLSX/ODS: preview/apply/backup/transação/idempotência/duplicidades.
- **Não homologado:** Excel Desktop, OnlyOffice, WPS, Google Sheets, Numbers,
  Excel Mobile e aparelhos de baixa memória.

## 5. Desktop e mobile — evidências de execução

- **Linux `.deb` (CI):** instalado com `dpkg -i`, executado com
  `dbus-run-session -- xvfb-run -a` e `timeout 25s`; permaneceu vivo até o timeout
  (exit 124), criou `korvetlia.db` no diretório de dados e foi removido com
  `dpkg -r` (binário ausente após remoção).
- **Android emulador x86_64 API 35 (CI):** ver `HOMOLOGATION.md` para execução,
  atividade em primeiro plano, ausência de `FATAL EXCEPTION`, health local e
  screenshot.
- **iOS simulador ARM64 (CI):** app instalado e lançado com `simctl launch`
  (`com.korvetlia.suite: <pid>`), screenshot e log capturados; ver
  `HOMOLOGATION.md` para evidência final após correção do viewport mobile.

## 6. O que NÃO foi testado / permanece bloqueado

- Assinaturas comerciais e verificação em instalação limpa de pacotes assinados.
- Instalação/execução/atualização/desinstalação GUI completas em Windows 10/11,
  macOS Intel/Apple Silicon, Fedora/openSUSE/Arch/Mint e dispositivos físicos
  Android/iOS/tablets.
- Atualização pelo feed HTTPS real + rollback em instalação empacotada (o fluxo
  foi testado com servidor local e alvo de binário no teste Rust).
- Testes de energia/interrupção, memória baixa, armazenamento cheio, teclado
  virtual, rotação, acessibilidade com leitor de tela e pentest/fuzzing/cargo audit.
- Excel/OnlyOffice/WPS/mobile e carga com ocupação simultânea de 100% das tabelas.
