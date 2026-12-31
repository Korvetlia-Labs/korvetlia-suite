# Processo de releases — Korvetlia Suite 0.4.0 (candidato; não publicado)

> **Direito às atualizações:** a licença comercial vigente inclui **direito
> vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo
> Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas, sem
> pagamento adicional**. O atualizador 0.4.0 está implementado (feed assinado,
> staging, confirmação, backup, rollback e histórico); o feed/release oficiais
> ainda não foram publicados.

## 1. Estado atual (30/12/2026)

| Item | Estado | Observação |
|---|---|---|
| Versão do app | **0.4.0 (candidata a release)** | `Cargo.toml` (núcleo/shell), `package.json`, `tauri.conf.json`, Android `versionName=0.4.0`/`versionCode=4000` |
| Tag comercial | **Não criada** | Próxima tag definida: `v0.4.0`; `v1.0.0` é congelada e não pode ser reutilizada |
| Pasta `05_VERSOES_COMERCIAIS/v0.4.0/` | **Não criada** | Será montada a partir de `dist-release` após builds assinados/homologados |
| Pasta `05_VERSOES_COMERCIAIS/v1.0.0/` | **Congelada e íntegra** | `sha256sum -c SHA256SUMS.txt` OK; não alterar |
| GitHub Release | **Nenhuma** | `publish-github-release` só roda via workflow fail-closed com todos os segredos |
| Google Play / App Store | **Nenhuma** | Contas/service account/chave API ausentes |
| Website | **Sem links de release** | Continua declarando ausência de release; atualizar somente após publicação real |
| Android | **Assinatura configurada** | Keystore nos secrets; APK universal/por ABI e AAB assinados/verificados no CI |
| Windows/macOS/iOS | **Sem assinatura comercial** | Bloqueados por Authenticode/Apple/provisioning; workflow de release falha no preflight |

Artefatos de validação não assinados (CI, retenção curta) não são releases e não
entram em `05_VERSOES_COMERCIAIS/` nem no site.

## 2. Versionamento e preservação

- SemVer do app: `0.4.0` (avanço de `0.3.0` com filiais, metas, DRE
  competência/caixa, ODS/PDF nativos, hardening e pipeline de release).
- Próxima tag comercial: **`v0.4.0`**. Tags existentes (`v0.1.0`,
  `v0.1.0-stable`, `v0.2.0`, `v1.0.0`) não são reutilizadas nem movidas.
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece intacta (verificada por
  `sha256sum -c SHA256SUMS.txt`).
- Chaves: UOL de produção em `.korvetlia-private/lm-prod/` (não modificar);
  atualizador em `.korvetlia-private/updater/` (independente, `0600`); públicas em
  `shared/dashboard/uol-keyring.json` e `shared/updater-keyring.json`.

## 3. Pipeline comercial automatizado

`.github/workflows/dashboard-release.yml` é disparado por **tag `v*`** e é
fail-closed:

1. **preflight:** tag = versão do `Cargo.toml`; tag != `v1.0.0`/`1.0.0`;
   `v1.0.0` confere SHA-256; todos os segredos de build/assinatura/lojas/updater
   presentes (sem imprimir valores).
2. **builds assinados:** Linux x64/ARM64 (deb/rpm/AppImage), Windows x64
   (NSIS/MSI) e ARM64 (NSIS) com Authenticode, macOS Intel/Apple Silicon
   (codesign+hardened runtime+notarytool+staple), Android (APK universal/por ABI +
   AAB assinados), iOS (IPA App Store Connect).
3. **assemble-release:** SBOM CycloneDX, `THIRD_PARTY_NOTICES.md` versionado, notas
   de `docs/desktop-mobile/RELEASE-NOTES-0.4.0.md` (tabela de hashes anexada ao
   final), venv com `cryptography`, `build_update_manifest_payload.py` +
   `sign_update_manifest.py` (chave do atualizador), `SHA256SUMS.txt` e
   `verify_release_artifacts.py` (rejeita nomes `unsigned`/`debug`, exige todos os
   formatos/plataformas, confere hashes e verifica Ed25519 do manifesto contra o
   keyring público).
4. **publish-github-release:** roda no ambiente protegido `release` (criado em 30/12/2026 com revisor obrigatório `JonaDeBritoLabs`, `prevent_self_review=false` e política de deployment apenas para tags `v*`) e cria a GitHub Release oficial com todos os artefatos (sem reutilizar tag).
5. **publish-google-play / publish-app-store:** envia AAB à track de produção e
   IPA ao App Store Connect/TestFlight (publicação final na App Store depende da
   aprovação da Apple).

Scripts de apoio em `apps/korvetlia-suite-dashboard/scripts/`:
`check_release_readiness.py` (nomes de secrets presentes/ausentes),
`verify_release_artifacts.py`, `build_update_manifest_payload.py`,
`sign_update_manifest.py`.

## 4. Checklist antes de criar a tag `v0.4.0`

1. **Código:** `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`,
   `cargo test --locked`, `pnpm build`, `scripts/smoke.sh`, auditorias
   (`cargo audit`, `pnpm audit --prod`) e testes nativos de host aprovados.
2. **Segredos:** `check_release_readiness.py` retorna 0 para todas as áreas
   (Android e assinatura do atualizador prontos desde 31/12/2026; Windows, Apple e lojas ainda ausentes).
3. **Homologação real:** instalação limpa, ativação por serial, CRUD, financeiro/
   DRE, relatórios, importação/exportação XLSX/ODS/PDF, backup/restauração
   (inclusive backup criptografado), atualização/migração/rollback,
   desinstalação/reinstalação, offline e recuperação em cada SO/arquitetura,
   incluindo dispositivos físicos Android/iOS e distribuições Linux.
4. **Assinaturas:** verificar Authenticode, codesign/notarização/stapler, APK/AAB
   (`apksigner`/`jarsigner`), IPA e manifesto do atualizador.
5. **Tag e publicação:** criar tag anotada `v0.4.0` no commit validado e fazer push
   (sem force); o workflow executa o restante. Acompanhar todos os jobs e verificar
   os artefatos publicados/hashes/links.
6. **Pasta comercial:** após o sucesso, copiar `dist-release` (ou artefatos
   publicados) para `05_VERSOES_COMERCIAIS/v0.4.0/` com `MANIFESTO.json` e
   `SHA256SUMS.txt`; nunca modificar `v1.0.0`.
7. **Website/documentação:** atualizar Downloads com links/hashes reais da release
   publicada, executar `scripts/check_site.py`, push na `main` do site e confirmar
   deploy/HTTP 200 no GitHub Pages.

## 5. Matriz de suporte (estado real × expectativa)

| Plataforma | Estado real (30/12/2026) |
|---|---|
| Linux x86_64 | Runtime testado; `.deb` instalado/executado headless em CI; `.rpm`/`.AppImage` gerados (não executados/assinados); sem release |
| Linux ARM64 | Testes Rust nativos OK; pacotes gerados; execução em dispositivo/VM ARM64 não homologada |
| Windows x86_64 / 11 ARM64 | Compilados/empacotados (NSIS/MSI x64, NSIS ARM64) sem Authenticode; testes Rust x64 OK; instalação/execução GUI não homologada |
| macOS Intel / Apple Silicon | `.app`/`.dmg` compilados sem assinatura/notarização; testes Rust macOS em CI; Gatekeeper/instalação não homologados |
| Android ARM64/ARMv7/x86_64/x86 | APKs/AAB de release **assinados** pelo CI com keystore de release; emulador x86_64 API 35 executado; sem dispositivo físico/Play |
| iOS/iPadOS ARM64 | Build sem assinatura em CI; dispositivo físico/App Store bloqueados |
| Planilha XLSX/ODS/PDF | XLSX/ODS/PDF nativos no app (desktop/mobile, sem LibreOffice); XLSX/ODS homologados em LibreOffice Calc 26.2 (Linux) + `calamine`; Excel Desktop/OnlyOffice/WPS/mobile não homologados |
| Atualizador | Implementado/testado localmente; sem release/feed oficial assinado |
