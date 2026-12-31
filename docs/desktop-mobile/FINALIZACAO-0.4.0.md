# Finalização comercial 0.4.0 — relatório técnico (30/12/2026)

> **Estado:** versão **0.4.0 candidata a release**, ainda **não publicada**. O
> pipeline comercial `dashboard-release.yml` foi implementado e é fail-closed;
> a publicação real depende de credenciais/contas externas listadas na seção 6 e
> de homologação em ambientes nativos/dispositivos físicos. Nenhuma tag, GitHub
> Release, loja ou pasta `v0.4.0` foi criada; `05_VERSOES_COMERCIAIS/v1.0.0/`
> permanece congelada e íntegra (`sha256sum -c` OK).

## 1. O que foi concluído nesta etapa

| Área | Entrega | Evidência principal |
|---|---|---|
| Núcleo/paridade | 58 entidades / 15 módulos / 6 migrações; `branches` (`00_FILIAIS`), `sales_goals` (`VEN_METAS`) com realizado/atingimento/falta por vendedor/ano/mês; `id_empresa`/`id_filial` em pedidos/compras | `shared/dashboard/entities.json`, `workbook_mapping.json`, `src-tauri/src/db.rs`, `domain.rs`; `tests/crud_domain.rs` |
| Validações | CPF/CNPJ com dígitos verificadores e CEP (8 dígitos, com/sem hífen) no backend, com erros 422 estruturados; demo ajustada | `entities.rs::{valid_cpf,valid_cnpj,valid_cep,validate_brazilian_field}`; `brazilian_documents_and_cep_are_validated_backend_side` |
| DRE | DRE mensal com **competência** (data do pedido/CMV e `data_emissao` de títulos a pagar) e **caixa** (liquidações/pagamentos), com resultado/margens | `reports.rs`; `dre_reports_competence_and_cash_with_consistent_totals` |
| Planilha | XLSX nativo + **ODS nativo** (template ODS embutido, injeção XML) + **PDF nativo do workbook (139 abas)** em desktop e mobile, **sem LibreOffice**; 58/58 entidades → 68 abas; 57 modelos CSV | `shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.ods`, `workbook.rs`, `tests/workbook.rs`; reabertura ODS no LibreOffice validada |
| Segurança | Rate limiting `/api/*` 300 req/10 s (HTTP 429 + `Retry-After`); backups criptografados opcionais Argon2id+XChaCha20-Poly1305 com detecção de senha errada/adulteração; limites anti-ZIP-bomba; temp files 0600/0700 | `server.rs`, `backup.rs`, `tests/http_api.rs`, `tests/backup.rs` |
| Dependências | `rusqlite` 0.44/`libsqlite3-sys` 0.41, `zip` 9.10.1, `echarts` 6.1.0, `react-router-dom` 7.18.8; `cargo audit` sem vulnerabilidades (aviso de manutenção do `chrono`), `pnpm audit --prod` 0 achados; job `security-audit` no CI | `Cargo.lock`, `pnpm-lock.yaml`, `dashboard-ci.yml` |
| Android | Release signing com `ANDROID_KEYSTORE_*` via secrets; `keystore.properties`/keystore temporários `0600` removidos em `always()`; APK universal/por ABI e AAB assinados e verificados (`apksigner`/`jarsigner`), fail-closed | `gen/android/app/build.gradle.kts`, `dashboard-mobile.yml`, `validation-builds-0.4.0.md` |
| Release | Workflow `dashboard-release.yml` fail-closed por tag `v*`: preflight de segredos/versão/`v1.0.0`, builds assinados, SBOM CycloneDX, hashes, notas oficiais em `RELEASE-NOTES-0.4.0.md`, manifesto do atualizador assinado e verificado por Ed25519, GitHub Release em ambiente protegido `release` (revisor obrigatório; tag policy `v*`), Google Play e upload App Store Connect; scripts de prontidão/verificação | `.github/workflows/dashboard-release.yml`, `docs/desktop-mobile/RELEASE-NOTES-0.4.0.md`, `scripts/{check_release_readiness,verify_release_artifacts,build_update_manifest_payload}.py`; corrigidos APK universal/coleta de layouts Android e instalação de `cryptography` no runner |
| UI/UX | Backup com senha opcional; ODS/PDF habilitados em mobile; textos de licença/identidade alinhados à licença única do titular; screenshots atualizados | `frontend/src/pages/{BackupPage,WorkbookExportPage,HelpPage}.tsx`, `fingerprint.rs`, `docs/desktop-mobile/screenshots/` |
| Documentação | Docs de homologação/segurança/paridade/compatibilidade/assinaturas/releases/atualizador/SBOM atualizados; 479 crates Rust únicos em `THIRD_PARTY_NOTICES.md` | `docs/desktop-mobile/`, `PROJECT_STATUS.md`, `CHANGELOG.md` |
| Website | Correções jurídicas multidispositivo (removidos “um dispositivo/Computador autorizado/perpétua/temporária”) e estado real 0.4.0 (ODS/PDF nativos, Android release assinado sem publicação); `check_site.py` 19 páginas/17.523 verificações/0 falhas; deploy GitHub Pages OK | `korvetlia-suite-website` commit `725a0be`, run `52809329261` success, site público HTTP 200 |

## 2. Verificação local e CI

- **Local:** `cargo fmt --check` OK; `cargo clippy --locked --all-targets -- -D warnings` OK; `cargo test --locked` **77/77** (9 unitários + 68 integração); `pnpm build` OK; `pnpm audit --prod` 0 achados; `cargo audit` (núcleo e shell) 0 vulnerabilidades (aviso `chrono`); `scripts/smoke.sh` **45/45 API + 25/25 telas** (Chrome headless, desktop 1440×1000 e mobile 390×844, sem erros/overflow); `check_release_readiness.py` executado; `verify_release_artifacts.py`/`build_update_manifest_payload.py` testados com fixture assinada localmente; `v1.0.0` SHA-256 OK.
- **CI final do branch:** ver `docs/desktop-mobile/validation-builds-0.4.0.md` (runs finais `52815282481`, `52815282483`, `52815282490` no commit `9b1771b`). Jobs de código Linux, auditoria, testes nativos Linux ARM64/Windows x64/macOS Intel, builds Linux x64/ARM64, Windows x64/ARM64, macOS Intel, Android build assinado e emulador x86_64 API 35 aprovados nos runs finais; macOS Apple Silicon e iOS ficaram cancelados na fila de runner macOS (não é falha de código).
- **Homologação Android final (emulador API 35, evidência real):** `version=0.4.0`, migrações 1–6, `/api/health` 200, `MainActivity` em primeiro plano, WebView `Korvetlia Suite Dashboard` em `http://127.0.0.1:<porta>/`, sem `FATAL EXCEPTION`, screenshot 1080×2400; evidências em `/home/divertidamente/.cache/kv-homolog/android-emulator-*` (fora do repositório).

## 3. Matriz de estados (não confundir)

| Plataforma/alvo | Implementado | Compilado/empacotado | Assinado | Instalado/executado | Homologado | Publicado |
|---|---|---|---|---|---|---|
| Linux x86_64 (deb/rpm/AppImage) | Sim | Sim (CI) | **Não** | `.deb` headless 25 s em CI | Parcial (headless) | **Não** |
| Linux ARM64 | Sim | Sim (CI) | **Não** | Não | Não | **Não** |
| Windows x64 (NSIS/MSI) | Sim | Sim (CI) | **Não** (Authenticode ausente) | Não | Não | **Não** |
| Windows 11 ARM64 (NSIS) | Sim | Sim (CI) | **Não** | Não | Não | **Não** |
| macOS Intel (DMG) | Sim | Sim (CI) | **Não** | Não | Não | **Não** |
| macOS Apple Silicon (DMG) | Sim | Sim (CI anterior; job final cancelado na fila) | **Não** | Não | Não | **Não** |
| Android 4 ABIs (APK universal/por ABI + AAB) | Sim | Sim (CI) | **Sim** (release keystore via secrets; verificado) | Emulador x86_64 API 35 | Parcial (emulador; sem físico/Play) | **Não** (sem Play/GitHub Release) |
| iOS/iPadOS ARM64 | Sim | Sim (simulador em CI) | **Não** (sem conta/provisioning) | Simulador | Parcial (simulador) | **Não** |
| Banco SQLite ativo | Sim | — | — | — | — | Criptografia em repouso **não** implementada (decisão documentada) |
| Backups | Sim | — | — | — | Criptografia opcional por senha testada | — |

## 4. Licenciamento e atualizador

- **Licença única do titular** preservada em protocolo/LM/Dashboard: um serial KVS1
  vitalício (pagamento único, sem expiração, atualizações gratuitas) vale para
  todos os dispositivos/plataformas do titular, sem limite quantitativo; escopo
  `*`/`uol-any-device-v1` e legado `uol-hw-v1` aceitos; Computer ID local apenas
  informativo/suporte; uso individual, vedados compartilhamento/revenda/
  sublicenciamento.
- **Atualizador:** feed assinado Ed25519 com chave independente da UOL
  (`key_ef907f5edf4ed630`), staging/SHA-256, confirmação, backup, rollback,
  histórico; manifesto de release preparado por script (payload + assinatura).
  Feed HTTPS oficial e aplicação de instaladores empacotados do SO continuam
  pendentes de publicação/homologação; mobile usa somente lojas oficiais.

## 5. Documentação jurídica/comercial

- Documentos do produto e do site alinhados à regra de licença única do titular
  (sem “Dispositivo licenciado”, “limite de dispositivos”, “Computador
  autorizado”, “perpétua/temporária”); permanecem **minutas para revisão
  jurídica profissional**.
- Dados cadastrais, CNPJ/CPF do licenciante, endereço, foro, encarregado/DPO,
  prazos de retenção e valores de propostas **não foram inventados**; seguem
  listados como pendências externas em
  `04_DOCUMENTACAO/governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`.

## 6. Bloqueios externos e o que falta para publicar

1. **Credenciais de assinatura/publicação (GitHub Actions secrets):**
   - **Android — PRONTO:** `ANDROID_KEYSTORE_BASE64`,
     `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`
     (validados no CI; APK/AAB assinados).
   - **Windows:** `WINDOWS_CERT_PFX_BASE64`, `WINDOWS_CERT_PASSWORD`
     (Authenticode SHA-256 válido + timestamp).
   - **Apple macOS/iOS:** `APPLE_CERTIFICATE_P12_BASE64`,
     `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, `APPLE_TEAM_ID`,
     `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`,
     `IOS_PROVISIONING_PROFILE_BASE64`, `IOS_PROVISIONING_PROFILE_SPECIFIER`.
   - **Atualizador — PRONTO (31/12/2026):** `UPDATER_PRIVATE_KEY_PEM` cadastrado
     no repositório (chave privada independente da UOL; a pública de produção já
     está no keyring; valor nunca exibido).
   - **Lojas:** `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON`,
     `APP_STORE_CONNECT_API_KEY_P8`, `APP_STORE_CONNECT_KEY_ID`,
     `APP_STORE_CONNECT_ISSUER_ID`.
2. **Contas/credenciais externas:** Apple Developer Program, Google Play Console
   com app `com.korvetlia.suite`, App Store Connect; nenhuma foi criada/inventada.
3. **Homologação real:** instalação/execução/atualização/desinstalação GUI em
   Windows 10/11 x64/ARM64, macOS Intel/Apple Silicon (Gatekeeper/notarização),
   Fedora/openSUSE/Arch/Mint, dispositivos físicos Android (ARM64/ARMv7/x86_64) e
   iPhone/iPad; testes de acessibilidade, baixa memória, rotação e atualização
   pelas lojas. Emulador/simulador não substituem dispositivo físico.
4. **Atualizador:** feed HTTPS oficial e aplicação/rollback de instaladores
   empacotados (MSI/NSIS/DMG/DEB) ainda não homologados.
5. **Segurança:** banco SQLite ativo sem criptografia de página (decisão
   documentada; backups têm senha opcional); sem pentest/fuzzing externo; `chrono`
   não mantido (aviso RustSec, sem vulnerabilidade conhecida no uso atual).
6. **Paridade fina:** rateios fiscais finos por item/centro, inscrição
   estadual/CNPJ alfanumérico, orçamento como entidade própria, homologação
   Excel Desktop/OnlyOffice/WPS/apps móveis de planilha.

## 7. Sequência para concluir o lançamento

1. Cadastrar os segredos acima no repositório `Korvetlia-Labs/korvetlia-suite`
   (os jobs de build leem secrets do repositório; o ambiente protegido `release`,
   com revisor obrigatório e tag policy `v*`, controla a publicação) e confirmar
   `python3 apps/korvetlia-suite-dashboard/scripts/check_release_readiness.py` = 0.
2. Homologar builds reais em cada SO/arquitetura/dispositivo físico; corrigir
   defeitos impeditivos e registrar evidências.
3. Criar a tag anotada **`v0.4.0`** no commit validado (sem force; sem reutilizar
   tags) e fazer push — o workflow `dashboard-release.yml` executará preflight,
   builds assinados, SBOM/hashes/manifesto, GitHub Release e envio às lojas.
4. Verificar todos os downloads/hashes/assinaturas, a publicação no Google Play e
   o envio/approval do App Store Connect/App Store.
5. Copiar os artefatos publicados para `05_VERSOES_COMERCIAIS/v0.4.0/` com
   `MANIFESTO.json`/`SHA256SUMS.txt` sem tocar `v1.0.0`.
6. Atualizar o website (`Downloads` com links/hashes reais da release publicada),
   rodar `check_site.py`, push na `main` e confirmar deploy/HTTP 200.

## 8. Atualização final 31/12/2026 — distribuição independente e release oficial

A política de bloqueio por certificados comerciais foi revista (ver `RELEASE-SCOPE-0.4.0.md` §7 e `SIGNING.md`): a release `v0.4.0` é distribuída de forma independente em Windows x64/ARM64 (NSIS/MSI), Linux x86_64/ARM64 (deb/rpm/AppImage), macOS Intel/Apple Silicon (DMG) e Android (APK universal/por ABI + AAB assinados), com **SHA-256 + assinatura Ed25519 própria** (`key_ef907f5edf4ed630`) em cada artefato e manifesto do atualizador assinado. iOS/iPadOS é compilado e validado no simulador ARM64; IPA/App Store permanecem dependentes de conta Apple Developer/provisioning (documentado em `IOS-STATUS.txt`), sem ofertar IPA não assinado.

- **Dry-run completo aprovado:** run `52999470960` (commit `35b1498`) com todos os builds/smokes/emulator/assemble `success`; `verify_release_artifacts.py` escopo `independent` OK; detalhes e hashes em `HOMOLOGATION.md` §8 e `validation-builds-0.4.0.md` §6.
- **Licenciamento revalidado:** License Manager **127 testes** OK; Dashboard **81 testes Rust** OK (inclui keyring `key_id` derivado da chave pública, estados ACTIVE/RETIRED, erro explícito e recuperação de ativação corrompida, mesmo serial em múltiplos dispositivos); smoke 45/45 API + 25/25 telas.
- **Segurança/qualidade:** `cargo fmt --check`, `cargo clippy -D warnings`, `cargo audit` (0 vulnerabilidades; aviso de manutenção do `chrono`), `pnpm build`, `pnpm audit --prod` (0), `check_site.py` 19 páginas/0 falhas, `v1.0.0` SHA-256 OK.
- **Pendências externas restantes:** assinatura comercial Windows Authenticode e Apple Developer ID/notarização (opcionais; avisos SmartScreen/Gatekeeper documentados), conta Apple Developer/provisioning/App Store Connect para IPA/TestFlight/App Store, conta Google Play/service account para envio do AAB, homologação física/GUI em dispositivos e distribuições Linux além do CI, e revisão jurídica profissional das minutas.
- **Publicação:** tag anotada `v0.4.0` e GitHub Release publicados via workflow fail-closed com aprovação do environment `release`; artefatos publicados copiados para `05_VERSOES_COMERCIAIS/v0.4.0/` sem tocar `v1.0.0`; website atualizado com links/hashes reais somente após a publicação.

## 9. Fechamento da publicação (31/12/2026)

- Tag `v0.4.0` em `53bf3279065cd0249c1e29368ec053cc24c64b61`; workflow run `53003811649` (attempt 2) **success**; environment `release` aprovado por `JonaDeBritoLabs`; GitHub Release publicada em `2026-12-31T17:38:50Z` com 44 assets e URL <https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.4.0> (HTTP 200).
- Pacote comercial local `05_VERSOES_COMERCIAIS/v0.4.0/` com os 44 arquivos publicados, `MANIFESTO.json`, `SHA256SUMS.txt`, `LEIA-ME.md`; `sha256sum -c` e `verify_release_artifacts.py` OK; binários grandes ignorados pelo Git (limite de 100 MiB/arquivo do GitHub) e hospedados na release. `05_VERSOES_COMERCIAIS/v1.0.0/` revalidada por `sha256sum -c` sem alterações.
- `publish-google-play` e `publish-app-store` ficaram `skipped` (contas/credenciais externas ausentes); iOS permanece sem IPA público (conta Apple Developer/provisioning).

## 10. Release 0.4.1 (31/12/2026)

- Tag `v0.4.1` no commit `9866f6f35fa1634eee17468e585bb49e5e146771`; workflow `53027907912` **success**; environment `release` aprovado por `JonaDeBritoLabs`; GitHub Release <https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.4.1> publicada em `2026-12-31T20:07:32Z` com **46 assets** (HTTP 200).
- **IPA iOS ARM64 não assinado incluído:** `korvetlia-suite-0.4.1-ios-arm64-unsigned.ipa` (11 MB, `Payload/Korvetlia Suite.app`, bundle `com.korvetlia.suite`, versão `0.4.1`, sem `_CodeSignature`), acompanhado de `IOS-STATUS.txt`. Não instala diretamente sem assinatura Apple Developer/certificado/provisioning; App Store/TestFlight dependem de conta Apple. App validado no simulador ARM64.
- **Keyring sincronizado:** `shared/dashboard/uol-keyring.json` aceita `key_3b2af21d4909fc85` (produção) e `key_d5e54f40a3eafc6c` (License Manager local do titular). Seriais reais de ambas as chaves foram ativados com sucesso no runtime 0.4.1 (`LIC-57C263B8F02C` e `LIC-33EE64AE1B77`).
- **Testes:** Dashboard **82 testes Rust OK**, clippy/fmt OK, smoke **45/45 API + 25/25 telas**, `verify_release_artifacts.py` **OK (46 arquivos)**, `sha256sum -c` OK; License Manager **127 testes OK**; `05_VERSOES_COMERCIAIS/v0.4.1/` criado com os 46 assets + `MANIFESTO.json`/`SHA256SUMS.txt`/`LEIA-ME.md`; `v1.0.0` revalidada OK.
- **Pendências externas mantidas:** conta Apple Developer/provisioning/App Store Connect (IPA assinado/loja), conta Google Play/service account (AAB), Authenticode/Developer ID/notarização (opcionais; avisos documentados), homologação física/GUI e revisão jurídica profissional.
