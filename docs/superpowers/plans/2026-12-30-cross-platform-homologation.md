# Compatibilidade multiplataforma e homologação — Plano de Implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (execução inline) ou superpowers:subagent-driven-development. Passos usam checkbox (`- [ ]`).

**Goal:** Evoluir o Korvetlia Suite 0.3.0 com reconciliação de efeitos, atualizador funcional, builds mobile reais (Android/iOS) e CI de homologação, preservando UOL de produção, `v1.0.0` e a política comercial.

**Architecture:** O núcleo de negócio continua no crate Rust `korvetlia-dashboard` (SQLite + regras). O shell Tauri 2 reutiliza o servidor local em loopback e expõe a mesma UI responsiva para desktop e mobile. O atualizador usa manifesto Ed25519 com chave independente da UOL. Pipelines GitHub Actions geram validação não assinada por SO/arquitetura; assinatura e publicação ficam bloqueadas até credenciais/autorização.

**Tech Stack:** Rust, rusqlite, tiny_http, Tauri 2, React/Vite/TypeScript, GitHub Actions, Android SDK/NDK, Xcode, LibreOffice (Local), `calamine`.

**Spec:** Solicitação mestre “KORVETLIA SUITE — PROJETO COMPLETO DE COMPATIBILIDADE MULTIPLATAFORMA” (30/12/2026), sem arquivo separado.

## Global Constraints
- Não modificar `.korvetlia-private/lm-prod/`, a chave UOL de produção, `05_VERSOES_COMERCIAIS/v1.0.0/`, visibilidade dos repositórios ou histórico Git.
- Não publicar releases, tags, deploy do site ou artefatos não assinados como estáveis sem autorização expressa.
- Sem telemetria, sem sync automática, sem segredos em repositórios públicos, sem force-push.
- `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, testes e frontend build devem passar antes de cada commit.
- Estados de entrega devem distinguir: compilado, empacotado, instalado, executado, testado, homologado, assinado.

## Review Focus
- Sincronização repetida de pedido/compra após edição ou exclusão de item não pode duplicar títulos/movimentos nem deixar efeitos órfãos.
- Inventário só gera ajuste único quando status vira `Ajustado`; cancelar/reabrir não pode duplicar movimento.
- Produção conclusion deve consumir BOM/consumos e dar entrada do produto acabado uma única vez, sem duplicar em reexecução.
- Atualizador deve rejeitar manifesto/artefato adulterado, exigir confirmação, preservar backup e permitir rollback sem perder licença/dados.
- Mobile precisa de build real e execução em emulador/simulador; ausência de credencial de assinatura deve gerar artefato explicitamente não assinado, nunca simulado.

---

### Task 1: Reconciliação de efeitos e automações de estoque/produção

**Files:**
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/domain.rs`
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/server.rs`
- Test: `apps/korvetlia-suite-dashboard/src-tauri/tests/parity.rs`

**Interfaces:**
- Produz: `domain::reconcile_order_effects(conn, order_id, actor)`, `domain::clear_order_effects(conn, order_id, actor)`, `domain::reconcile_purchase_effects(conn, purchase_id, actor)`, `domain::clear_purchase_effects(conn, purchase_id, actor)`, `domain::sync_stock_count_effect(conn, count_id, actor)`, `domain::reconcile_production_effects(conn, order_id, actor)`.
- `server::apply_entity_side_effects` passa a reconciliar criação/edição e `server` limpa efeitos em exclusão/mudança de pai.

- [ ] Teste: editar quantidade de item de pedido faturado atualiza parcela e movimento sem duplicar; reduzir parcelas remove excedentes não liquidados; status Cancelado remove efeitos não liquidados; excluir pedido remove efeitos.
- [ ] Teste: compra recebida editada atualiza entrada e título; cancelar remove efeitos; excluir compra remove efeitos.
- [ ] Teste: inventário `Ajustado` gera um movimento de ajuste idempotente; reabrir/cancelar não duplica.
- [ ] Teste: OP `Concluída` gera consumo de componentes (BOM × produzida + perdas) e entrada do produto acabado uma vez; reexecução não duplica.
- [ ] Implementar funções e chamadas no servidor; rodar `cargo test --test parity`.
- [ ] Commit.

### Task 2: Atualizador funcional com chave independente

**Files:**
- Create: `shared/updater-keyring.json` (chave pública de produção do atualizador; privada fora do repo)
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/updater.rs`
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/server.rs`
- Modify: `apps/korvetlia-suite-dashboard/frontend/src/pages/UpdatesPage.tsx`, `frontend/src/api.ts`, `frontend/src/types.ts`
- Test: `apps/korvetlia-suite-dashboard/src-tauri/tests/updater.rs`

**Interfaces:**
- `updater::Updater { data_dir, mode, feed_url, public_key }` ou funções `check_remote_in`, `download_update_in`, `apply_update_in`, `rollback_update_in`, `history_in`.
- Rotas: `POST /api/updates/check`, `POST /api/updates/download`, `POST /api/updates/apply`, `POST /api/updates/rollback`, `GET /api/updates/history`.
- `KORVETLIA_UPDATER_FEED_URL` (JSON manifest direto), `KORVETLIA_UPDATER_INSTALL_TARGET` (testes), `KORVETLIA_UPDATER_PUBLIC_KEY` (sobrescreve keyring embutido em testes).

- [ ] Teste: manifesto assinado com chave de teste via servidor HTTP local; check retorna atualização disponível; download verifica SHA-256 e tamanho; apply sem confirmação falha; apply com confirmação cria backup, substitui alvo e registra histórico; rollback restaura binário e banco.
- [ ] Teste: manifesto adulterado/artefato com hash divergente/modo desativado são rejeitados sem alterar alvo.
- [ ] Implementar cliente HTTP (ureq/rustls ou equivalente), staging em `data_dir/updates`, verificação, backup via `backup::create_backup`, instalação atômica no alvo, migração ao abrir, rollback e histórico em `updates-history.json`.
- [ ] Gerar par Ed25519 independente em `.korvetlia-private/updater/` (`0600`) e embutir somente chave pública em `shared/updater-keyring.json`; nunca reutilizar chave UOL.
- [ ] Atualizar página e testes; rodar `cargo test --test updater` e typecheck/build.
- [ ] Commit.

### Task 3: Mobile Tauri 2 (Android/iOS) e arquitetura

**Files:**
- Modify: `apps/korvetlia-suite-dashboard/desktop/src-tauri/Cargo.toml`, `src/lib.rs`, `tauri.conf.json`
- Create: `apps/korvetlia-suite-dashboard/desktop/src-tauri/tauri.android.conf.json`, `tauri.ios.conf.json`, `mobile/` scripts se necessário
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/fingerprint.rs`, `license.rs`
- Create/Modify: `.github/workflows/dashboard-mobile.yml`

**Interfaces:**
- `fingerprint::current_fingerprint_in(data_dir: Option<&Path>)`: desktop mantém IDs do SO; mobile usa identificador estável de instalação por app (persistido em diretório privado do app; sem MAC/IMEI) e plataforma `android`/`ios`.
- `lib.rs` mantém `#[cfg_attr(mobile, tauri::mobile_entry_point)]`, cria dados em `app_data_dir`, servidor em `127.0.0.1:0` e janela externa; configurações móveis liberam apenas loopback e safe areas.
- Workflow mobile gera projeto Android via `tauri android init --ci` e compila APKs/AAB não assinados (ou assinados com debug keystore gerada no runner) e iOS simulator/device sem codesign em runners macOS; publica artifacts de validação.

- [ ] Ajustar `crate-type` e config para compilar targets mobile.
- [ ] Implementar fingerprint/ativação mobile sem quebrar desktop; testes existentes + teste de identidade persistente.
- [ ] Workflow Android com build ARM64/ARMv7/x86_64/x86 e AAB; job de emulador x86_64 executando instalação, abertura e smoke (logcat/screenshot).
- [ ] Workflow iOS com build simulador (ARM64 e x86_64 se suportado) e dispositivo ARM64 sem assinatura; archive não assinado.
- [ ] Rodar workflows, baixar/inspecionar artefatos (APK `aapt`/unzip, AAB, `.app`/`.ipa` se houver) e registrar limitações de assinatura.
- [ ] Documentar UX mobile, seletores nativos, compartilhamento, limitações de PDF/ODS mobile e estratégia (XLSX nativo no cliente; ODS/PDF via exportação compatível ou fallback).
- [ ] Commit.

### Task 4: Homologação automatizada desktop e distribuição Linux

**Files:**
- Modify: `.github/workflows/dashboard-desktop.yml`, `docs/desktop-mobile/*`
- Create (se aplicável): `apps/korvetlia-suite-dashboard/desktop/flatpak/...` ou manifesto.

- [ ] Adicionar execução de testes Rust em Windows x64 e macOS runners (e Linux ARM64 se suportado).
- [ ] Adicionar smoke de instalação/execução headless do `.deb` em Linux (instalar, iniciar com `xvfb-run`/timeout, verificar processo/banco, desinstalar) e smoke de pacote MSI/NSIS onde runner permitir.
- [ ] Avaliar Flatpak (documentar decisão; só adicionar se build reprodutível).
- [ ] Registrar evidências reais no relatório de builds e testes, sem declarar homologação GUI completa.

### Task 5: Documentação, site e verificação final

- [ ] Atualizar `ARCHITECTURE_DESKTOP_MOBILE.md`, `COMPATIBILITY.md`, `MOBILE.md`, `PARITY_GAPS.md`, `FEATURE_PARITY_MATRIX.md`, `UPDATER.md`, `RELEASES.md`, `SECURITY.md`, `TESTING.md`, `CHANGELOG.md`, `README.md`, `PROJECT_STATUS.md`.
- [ ] Atualizar website somente com estado real (sem links fictícios, sem downloads não assinados); rodar `check_site.py`.
- [ ] Gerar SBOM atualizado se novas crates forem adicionadas.
- [ ] Rodar `cargo fmt --check`, clippy, todos os testes, `pnpm build`, smoke API/visual; verificar `v1.0.0` SHA-256 e segredos.
- [ ] Relatório final separado por área com estados individuais e bloqueios externos.
