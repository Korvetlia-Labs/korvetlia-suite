# Finalização Comercial Multiplataforma — Plano de Execução

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Levar o Korvetlia Suite ao maior grau de prontidão comercial verificável neste ambiente, fechando lacunas técnicas independentes de credenciais e preparando a publicação oficial para ocorrer somente com artefatos assinados/homologados.

**Architecture:** O núcleo Rust (`apps/korvetlia-suite-dashboard/src-tauri`) concentra dados, regras, segurança, licença, exportação e atualizador; o shell Tauri reutiliza o mesmo servidor local em desktop/mobile. Assinaturas e publicação ficam em workflows com credenciais protegidas. Nada unsigned é publicado como release comercial.

**Tech Stack:** Rust, rusqlite/SQLite, tiny_http, Tauri 2, React/Vite/TypeScript, GitHub Actions, Android SDK/NDK/Gradle, Xcode, LibreOffice (apenas validação), quick-xml.

**Spec:** Solicitação do usuário “OPERAÇÃO DEFINITIVA DE LANÇAMENTO COMERCIAL MULTIPLATAFORMA” (30/12/2026).

## Global Constraints

- Preservar `05_VERSOES_COMERCIAIS/v1.0.0/` intacta; não reutilizar tags; sem force-push/reescrita de histórico.
- Não alterar visibilidade dos três repositórios; License Manager permanece privado.
- Não ler/copiar/modificar a chave privada UOL em `.korvetlia-private/lm-prod/`; não reutilizar chaves entre UOL, atualizador e assinatura de apps.
- Não versionar segredos; não fabricar certificados, assinaturas, homologações ou dados cadastrais.
- Não publicar artefatos unsigned como release comercial; não inventar links de download.
- Licença: uma compra = uma licença vitalícia = um único serial do titular em todos os dispositivos/plataformas, offline Ed25519, sem limite quantitativo; uso individual não compartilhável.
- Toda alegação de conclusão exige comando/evidência verificável.

## Review Focus

- Valores mascarados/formatação de CPF/CNPJ/CEP (com e sem pontuação) e documentos inválidos repetidos (`111...`) devem ser rejeitados sem quebrar registros históricos vazios.
- ODS/PDF nativos em mobile devem gerar arquivos válidos sem `soffice` e sem perder os dados mapeados; XLSX/ODS/PDF devem permanecer acessíveis offline.
- Rate limiting não pode bloquear o smoke/uso normal nem permitir burst ilimitado; respostas 429 devem ser JSON claras.
- Backups criptografados precisam detectar senha errada/adulteração e manter compatibilidade com backups v1 existentes.
- Workflow de release deve falhar fechado quando faltar segredo/assinatura e nunca publicar artefato de validação.

---

### Task 1: Assinatura Android de release e validação das credenciais existentes

**Files:**
- Modify: `apps/korvetlia-suite-dashboard/desktop/src-tauri/gen/android/app/build.gradle.kts`
- Modify: `.github/workflows/dashboard-mobile.yml`
- Modify: `docs/desktop-mobile/SIGNING.md`, `docs/desktop-mobile/HOMOLOGATION.md`, `docs/desktop-mobile/validation-builds-0.3.0.md`

- [ ] Configurar `signingConfigs.release` lendo `keystore.properties` (fora do Git) apenas quando presente.
- [ ] No CI, materializar keystore e `keystore.properties` a partir dos secrets `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` com permissões `0600` e limpeza em `always()`.
- [ ] Gerar APK universal, APK por ABI e AAB release assinados; verificar com `apksigner verify --print-certs` e `jarsigner -verify`; falhar se release estiver sem assinatura quando os secrets existirem.
- [ ] Registrar hashes, fingerprints e run de evidência; não publicar AAB/APK em loja sem conta de serviço.

### Task 2: Validações brasileiras e hardening de segurança

**Files:**
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/entities.rs`
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/server.rs`
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/backup.rs`
- Create/Modify tests: `apps/korvetlia-suite-dashboard/src-tauri/tests/crud_domain.rs`, `tests/http_api.rs`, `tests/backup.rs`

- [ ] Implementar validação backend de CPF/CNPJ (dígitos verificadores, rejeição de repetidos) nos campos `documento`/`cnpj` e CEP (`8` dígitos) nos campos `cep`, aceitando pontuação e vazio opcional; adicionar testes.
- [ ] Implementar rate limiting por janela deslizante/token bucket no `/api/*` (resposta 429 + `Retry-After`), com testes unitários e de integração sem afetar o smoke.
- [ ] Restringir arquivos temporários de backup (`0600`, diretório controlado, limpeza garantida).
- [ ] Adicionar criptografia autenticada opcional de backups com senha (Argon2id + AES-256-GCM ou ChaCha20-Poly1305), compatível com backups v1; testar senha correta/errada/adulteração.
- [ ] Executar `cargo audit`/`pnpm audit` quando disponíveis e registrar resultados; adicionar testes de entradas malformadas (fuzz-like) para parsers críticos.

### Task 3: Exportação local multiplataforma de ODS e PDF do workbook (sem LibreOffice)

**Files:**
- Create: `shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.ods` (template derivado do XLSX oficial, versionado)
- Modify: `apps/korvetlia-suite-dashboard/src-tauri/src/workbook.rs`
- Modify: `apps/korvetlia-suite-dashboard/frontend/src/pages/WorkbookExportPage.tsx`, `pages/HelpPage.tsx`
- Modify tests: `apps/korvetlia-suite-dashboard/src-tauri/tests/workbook.rs`

- [ ] Gerar o template ODS oficial a partir do XLSX com LibreOffice local (uma vez, em validação), verificar 139 abas/mimetype, versionar.
- [ ] Implementar `export_ods` nativo: carregar template ODS e injetar os valores mapeados em `content.xml` (respeitando repetições de linhas/colunas e preservando fórmulas/gráficos/estilos); manter fallback de conversão? Não: ODS local sempre disponível.
- [ ] Implementar `export_pdf` nativo multiplataforma do workbook (139 abas) sem `soffice`, usando gerador PDF nativo; validar `%PDF-` e conteúdo.
- [ ] Atualizar UI/docs: ODS e PDF habilitados em desktop e mobile; testes provam ausência de `soffice`.

### Task 4: Paridade funcional pendente

**Files:**
- Modify: `shared/dashboard/entities.json` (se necessário), `src-tauri/src/db.rs`, `domain.rs`, `frontend/src/pages/DashboardPage.tsx`
- Tests: `tests/parity.rs`, `tests/crud_domain.rs`

- [ ] DRE por competência: separar visão de caixa e competência (títulos por vencimento/emissão), com testes de mês/ano e consistência.
- [ ] Metas por período e vendedor: estrutura persistida (tabela dedicada ou entidade) + cálculo de atingimento por vendedor/mês/ano + teste.
- [ ] Filiais: modelar vínculo de filial (empresa/filial) e filtro/atribuição em pedidos e títulos com migração idempotente + teste.
- [ ] Atualizar contagem de entidades/migrações e mapeamento da planilha/documentação de forma consistente (sem quebrar exportação XLSX/ODS).

### Task 5: Automação de release e documentação de credenciais

**Files:**
- Create: `.github/workflows/dashboard-release.yml`, `scripts/verify_release_artifacts.py`, `scripts/sign_update_manifest.py` (existente)
- Modify: `docs/desktop-mobile/RELEASES.md`, `SIGNING.md`, `docs/superpowers/plans/...`

- [ ] Workflow de release por tag/dispatch com verificação fail-closed de secrets (Android, Windows, Apple, updater, Play/App Store), builds assinados, SBOM, SHA-256, manifesto do atualizador, GitHub Release draft/condicional.
- [ ] Script/checklist que falha se qualquer artefato required estiver unsigned ou ausente.
- [ ] Preencher relatório de credenciais existentes (Android presente; Windows/Apple/Play/App Store/updater ausentes) sem expor valores.

### Task 6: Verificação final, documentação e integração

- [ ] `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test --locked`, `pnpm build`, `scripts/smoke.sh`, `check_site.py` (se website atualizado).
- [ ] Reexecutar `sha256sum -c` de `v1.0.0`; confirmar segredos não versionados e visibilidade.
- [ ] Atualizar `HOMOLOGATION.md`, `PARITY_GAPS.md`, `FEATURE_PARITY_MATRIX.md`, `SECURITY.md`, `SIGNING.md`, `RELEASES.md`, `CHANGELOG.md`, status/site.
- [ ] Commitar, push sem force, atualizar espelhos, confirmar CI/deploy e entregar relatório final honesto (publicado vs bloqueado).
