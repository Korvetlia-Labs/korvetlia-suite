# Testes e evidências — Korvetlia Suite Dashboard 0.4.0 (30/12/2026)

> Evidências separadas por ambiente. Um build compilado não substitui teste de
> execução; um teste em emulador/simulador não substitui dispositivo físico; nada
> aqui é release comercial assinada/publicada.

## 1. Núcleo Rust — 77 testes (9 unitários + 68 integração)

```bash
cd apps/korvetlia-suite-dashboard/frontend && pnpm install --frozen-lockfile && pnpm build
cd ../src-tauri
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
```

| Suíte | Testes | Cobertura |
|---|---|---|
| unitários (`lib`) | 9 | fingerprint `uol-hw-v1`, serial/helpers, planilha, rate limiter (janela/Retry-After) |
| `tests/backup.rs` | 5 | backup/restauração, manifesto/SHA-256, cópia pré-restauração; backup criptografado (senha errada/adulteração); ZIP gigante malicioso |
| `tests/calculators.rs` | 6 | 45/45 calculadoras, casos-limite, memória/interpretação/avisos |
| `tests/crud_domain.rs` | 12 | migrações/seed, CRUD/validações, CPF/CNPJ/CEP, filiais/metas, DRE competência+caixa, dinheiro, totais, estoque, CRM, financeiro, dashboard |
| `tests/http_api.rs` | 5 | rotas API, CRUD, export/import, efeitos colaterais/limpeza via API, rotas do atualizador, HTTP 429 + Retry-After |
| `tests/interchange.rs` | 3 | CSV/JSON dry-run/confirmação/backup/upsert/exportação |
| `tests/library.rs` | 5 | 16 templates, 11 kits, builder, execução e atraso |
| `tests/license.rs` | 4 (`cfg(unix)`) | compatibilidade sem agente; agente falso ACTIVE/NOT_ACTIVATED/saída inválida (shell) |
| `tests/mobile_identity.rs` | 2 | identidade Android/iOS persistente, `0600`, escopo de plataforma, regeneração segura |
| `tests/parity.rs` | 8 | novos módulos/derivações, relatórios/DRE/PDF/CSV (57 modelos), 139 abas, reconciliação de efeitos de pedidos/compras, ajuste de inventário, produção (BOM/consumo/entrada), liquidação preservada |
| `tests/kva_activation.rs` | 8 | KVS2/KVR/KVA/KRL ponta a ponta, cota/reuso/instalação, KRL/rollback, corrupção/recuperação/reinstalação, migração legada, preview de KVA, keyring embutido 0.6.0 (ACTIVE/REVOKED/RETIRED, 4 chaves, sem segredos) |
| `tests/updater.rs` | 5 | base64/key_id, manifesto válido/adulterado, hash de artefato, modos e keyring |
| `tests/updater_flow.rs` | 4 | check→download→apply→rollback com HTTP local, backup banco+binário, rejeição de adulteração/hash, modos, keyring independente, verificação pós-reinício |
| `tests/workbook.rs` | 6 | 139 abas/vazio, dados, ODS nativo e PDF nativo sem LibreOffice em mobile/desktop, reabertura ODS no LibreOffice, roundtrip import/preview/apply/backup, duplicidades |

Resultados locais: `cargo fmt --check` OK; `cargo clippy --locked --all-targets -- -D warnings` OK; `cargo test --locked` — 77/77 `ok`; `cargo audit` (núcleo e shell) sem vulnerabilidades (só aviso de manutenção do `chrono`); `pnpm audit --prod` sem achados.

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
  estrutura; modo vazio sem dados de negócio; com dados de todas as 58 entidades.
- **ODS nativo** gerado sem LibreOffice (template embutido + injeção em `content.xml`),
  lido diretamente por `calamine` e reaberto/convertido no LibreOffice Calc 26.2
  (Linux) no teste `ods_export_is_native_odf_when_libreoffice_available`.
- **PDF do workbook completo nativo** (139 abas, sem LibreOffice): `%PDF-`, contém
  rótulos/dados das abas; tamanho/desempenho medidos no teste (não recarrega
  fórmulas/gráficos). Relatórios PDF calculados continuam disponíveis.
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

- Assinaturas comerciais desktop/iOS e verificação em instalação limpa de pacotes
  assinados; Android release é assinado no CI, mas ainda sem dispositivo físico/Play.
- Instalação/execução/atualização/desinstalação GUI completas em Windows 10/11,
  macOS Intel/Apple Silicon, Fedora/openSUSE/Arch/Mint e dispositivos físicos
  Android/iOS/tablets.
- Atualização pelo feed HTTPS real + rollback em instalação empacotada (o fluxo
  foi testado com servidor local e alvo de binário no teste Rust).
- Testes de energia/interrupção, memória baixa, armazenamento cheio, teclado
  virtual, rotação, acessibilidade com leitor de tela, pentest e fuzzing externo.
  (Auditoria de dependências `cargo audit`/`pnpm audit` e testes de entradas
  malformadas/limites já são executados.)
- Excel/OnlyOffice/WPS/mobile e carga com ocupação simultânea de 100% das tabelas.


## Atualização 0.6.0

- Novos testes unitários em `src/kva.rs` (6): `verify_sig` aceita ACTIVE/RETIRED, rejeita REVOKED/desconhecida/assinatura inválida/tamanho; parser rejeita JSON/algoritmo/key_id/tamanho/base64 inválidos; keyring embutido valida a política ACTIVE/REVOKED/RETIRED (4 chaves) e ausência de “private”/“seed”.
- `tests/kva_activation.rs` (8): inclui `preview_kva_valida_sem_gravar_e_depois_ativa` e `keyring_embutido_de_producao_aplica_politica_active_revoked_retired`.
- `scripts/e2e_lm_dashboard.py`: **20/20 verificações reais** com o keyring embutido (sem env), incluindo preview KVA sem gravar, persistência real após reinício do Dashboard e política de quatro chaves (ACTIVE/REVOKED/RETIRED).
- `scripts/smoke.sh`: **69/69 API + 25/25 telas reais** em Chrome headless com o novo fluxo/ajuda (execução local 2027-01-01).
- Total Dashboard: **85 testes Rust aprovados** na execução local da 0.6.0 (0 falhas; inclui unitários e integração).
