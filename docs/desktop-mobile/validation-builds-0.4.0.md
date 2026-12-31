# Builds de validação e candidatos — Korvetlia Suite 0.4.0 (30/12/2026)

> **Importante:** nenhum artefato abaixo é release comercial publicada. Os pacotes
> desktop/macOS/iOS são **builds de validação não assinados**. No Android, os APK/AAB
> de **release são assinados no CI** com o keystore de release protegido por secrets
> e verificados com `apksigner`/`jarsigner`, mas **não foram publicados** no Google
> Play nem em GitHub Releases. `05_VERSOES_COMERCIAIS/v1.0.0/` permanece intacta.

## 1. CI final do branch `feat/commercial-finalization` (commit `9b1771b`)

| Run | Workflow | Resultado por job |
|---|---|---|
| `52815282481` | Dashboard CI | **success** — frontend build + fmt/clippy/test/smoke OK; `cargo audit` + `pnpm audit --prod` sem vulnerabilidades |
| `52815282483` | Dashboard Desktop Build | Linux x86_64, Linux ARM64, Windows x86_64, Windows ARM64, macOS Intel e testes nativos Linux ARM64/Windows x64 **success**; macOS Apple Silicon **cancelado na fila de runner macOS** (não é falha de código) |
| `52815282490` | Dashboard Mobile Build | **Android build success** (APK universal/por ABI e AAB release assinados, verificação `apksigner`/`jarsigner`); **Android emulator smoke** (x86_64 API 35) — ver `HOMOLOGATION.md`; iOS **cancelado na fila de runner macOS** |
| `52809329261` | Website validate-site (`main`, commit `725a0be`) | **success** — validar + publicar no GitHub Pages (https://korvetlia-labs.github.io/korvetlia-suite-website/) |

- **Main (commit `86227a8`, run `52818288527` CI / `52818288525` Desktop / `52818288604` Mobile):** CI success; Desktop todos os jobs executáveis success (macOS Apple cancelado na fila); Mobile Android build + emulador success (iOS cancelado na fila). Os runs gerais aparecem como failure somente pelos jobs cancelados sem execução.

## 2. Desktop — builds de validação (não assinados) — run `52815282483`

Hashes extraídos dos logs dos jobs (artifacts de retenção curta; não são releases):

| Plataforma | Artefato | SHA-256 |
|---|---|---|
| Linux x86_64 | `Korvetlia Suite_0.4.0_amd64.deb` | `7364daff7cf175b0559f9d8a57ca4da8c672c07f395e7d52f1e2983bf8c109f1` |
| Linux x86_64 | `Korvetlia Suite-0.4.0-1.x86_64.rpm` | `32d4b0f126acdcc7c24faf54a5d70587984eee4595b2da8622d31eabbbdd8b07` |
| Linux x86_64 | `Korvetlia Suite_0.4.0_amd64.AppImage` | `1a5488f79a57ffea2fdaf40356c85e8027dff0db2a4214f76520358ddadc2ac7` |
| Linux ARM64 | `Korvetlia Suite_0.4.0_arm64.deb` | `10ac046c15ba5a201de1b08cce4f26d5fb0d5ee5960941ca5a7d15e848bbfc7d` |
| Linux ARM64 | `Korvetlia Suite-0.4.0-1.aarch64.rpm` | `166773e2d6ee35ff315d4039559a3712af504e212c79c93d0f0b86079aaa1055` |
| Linux ARM64 | `Korvetlia Suite_0.4.0_aarch64.AppImage` | `19e9122b09137ddd4efb38da552c1974a3372868301c94d2b0a11ed7c2928f22` |
| Windows x86_64 | `Korvetlia Suite_0.4.0_x64-setup.exe` (NSIS) | `66657ab840440707d93b8ea5f7a2c27088ba8ef1c0cf7764076cb7223c70b479` |
| Windows x86_64 | `Korvetlia Suite_0.4.0_x64_en-US.msi` | `22c019880451cb7f07bb3742d5a00d51072437c84b4cf4a03320c9f8eb9ad923` |
| Windows ARM64 | `Korvetlia Suite_0.4.0_arm64-setup.exe` (NSIS) | `5c563717e57c1b97d5bcde3b80b2a32472c75fb77e9b8285d9a1e7e66672db9e` |
| macOS Intel x86_64 | `Korvetlia Suite_0.4.0_x64.dmg` | `ee507d6ad1018252137cf81bdd2f8fa0c2bd6adcb2056f1143d439741031a5ff` |
| macOS Apple Silicon | `Korvetlia Suite_0.4.0_aarch64.dmg` | job cancelado na fila do runner macOS neste run; build 0.3.0 anterior em `validation-builds-0.3.0.md` |

- **Assinatura:** nenhuma (Windows sem Authenticode; macOS sem codesign/notarização;
  Linux sem assinatura de pacote). O workflow comercial `dashboard-release.yml`
  contém os passos de assinatura, mas está bloqueado por segredos externos.
- **Testes nativos:** Linux ARM64, Windows x86_64 e macOS Intel **success**.
- **Smoke `.deb`:** instalado, executado 25 s sob Xvfb (`exit 124`), banco criado,
  removido (job Linux x86_64) — `success`.

## 3. Android — run final `52815282490` (commit `9b1771b`; job Android build = success)

`package com.korvetlia.suite`, `versionName 0.4.0`, `versionCode 4000`, minSdk 24,
target/compile SDK 37. Assinatura de release verificada (`apksigner verify` presente
em todos os APK release; `jarsigner -verify` presente no AAB), com keystore
materializado em arquivo temporário `0600` e removido em `always()`.

| Artefato | ABI(s) | SHA-256 | Assinatura |
|---|---|---|---|
| `release_app-universal-release.apk` | arm64-v8a, armeabi-v7a, x86, x86_64 | `22fc7712ffbb547130c2e94c27575cd19d57a514c9fa9c8e43aa9112a6526ef2` | **Release keystore (presente/verificada)** |
| `release_app-arm64-release.apk` | arm64-v8a | `6ce71ebe97aafb1147acec16bfe296f8521c1f78729093cd4f3ce9273ec5235a` | **Release keystore** |
| `release_app-arm-release.apk` | armeabi-v7a | `e665c5831e870ec4f0d06bfa5477d74bd735bf1fc6a488fb0fa0707aeceee8e2` | **Release keystore** |
| `release_app-x86_64-release.apk` | x86_64 | `bb4658c62832e01579e91c2d65376adf6a04f406d91614c47223ab28c3cde328` | **Release keystore** |
| `release_app-x86-release.apk` | x86 | `88f1f0855ee1360e30914a44d3ed5be1165b4b30a0856d36f0c84ba7374fab9a` | **Release keystore** |
| `universalRelease_app-universal-release.aab` | 4 ABIs | `2bd925cd6636fd0a40d4ef40b682d64642a931a3269e0fd77eee68859d883e16` | **Release keystore (AAB verificado)** |
| `debug_app-arm-debug.apk` | armeabi-v7a | `1a8abfdd94a99d514c1094f179e6c65c9182d4566e2336a6a5599e9d1d7ef3a2` | debug (validação) |
| `debug_app-arm64-debug.apk` | arm64-v8a | `d424469f176b7e55918b27346ff4fecba796911647ad21b6a5da12cad70f4eab` | debug (validação) |
| `debug_app-x86-debug.apk` | x86 | `19fcab5271c94da7f5cd2416fc0854dd1e3aed36c920bbe290b05d1912a600e1` | debug (validação) |
| `debug_app-x86_64-debug.apk` | x86_64 | `1f7a8a80d3f7aedc5a2f511e26ddd461d1bde1714dd7938725cb2a065699ac2c` | debug (validação) |

- Evidência anterior do mesmo pipeline de assinatura: run `52804455340` (commit
  `ca2f32c`) também teve Android build/emulator success com APK/AAB release
  assinados, confirmando que os secrets `ANDROID_KEYSTORE_*` são válidos; o run
  intermediário `52809504782` (commit `1e4c6a8`) também teve build+emulador success.
- **Não publicado:** sem upload ao Google Play (falta service account/conta Play) e
  sem anexar a GitHub Release (pipeline comercial bloqueado por outros segredos).
- **Emulador:** ver `HOMOLOGATION.md` para o resultado do job `Android emulator smoke`
  do run `52815282490`.

## 4. iOS/iPadOS — estado

- Build de simulador ARM64 + execução/screenshot: evidência real no run
  `52791724341` (mesmo shell/viewport mobile; posteriormente atualizado apenas em
  textos/regra de licença).
- Build de dispositivo/IPA assinado/TestFlight/App Store: **bloqueado externo**
  (conta Apple Developer, certificados, provisioning profiles, App Store Connect).
- No run final `52815282490`, o job iOS ficou na fila do runner macOS e foi
  cancelado antes de executar (sem passo executado).

## 5. Website — deploy

- Run `52809329261` (workflow `validate-site`, branch `main`) **success**:
  `Validar site estático` + `Publicar no GitHub Pages`.
- URL pública: <https://korvetlia-labs.github.io/korvetlia-suite-website/> —
  HTTP 200; `licenciamento.html` pública contém “todos os dispositivos do titular”,
  `uol-any-device-v1`, “0.4.0” e “APK/AAB de release assinados”.
- `check_site.py`: **19 páginas, 17.523 verificações, 0 falhas**.

## 6. Dry-run do pipeline de release independente — run `52999470960` (31/12/2026)

Commit `35b1498` (main), `workflow_dispatch`, **sem publicar** (publish-* skipped). Todos os jobs de build/smoke/assemble: **success**.

- **Linux x86_64 e ARM64:** `.deb`/`.rpm`/`.AppImage`; smoke `.deb` (instalar/executar headless/remover) e `.AppImage` (executar/banco) passaram nos dois runners.
- **Windows x86_64 e ARM64:** NSIS (+MSI x64) sem Authenticode (modo `none`), PE/OLE validados; integridade por SHA-256 + Ed25519 próprio.
- **macOS x86_64 e arm64:** DMG com assinatura ad-hoc validada (`codesign --verify --deep --strict`) e montagem/bundle conferidos; sem notarização (sem credenciais Apple).
- **Android:** APK universal/por ABI + AAB assinados e verificados; emulador x86_64 API 35 com instalação limpa, health 0.4.0/migrações 1–6, reinstalação `-r` preservando `firstInstallTime`, desinstalação completa, sem crash (detalhes em `HOMOLOGATION.md` §8).
- **iOS:** simulador ARM64 executado em `macos-26` (iOS 26.2, screenshot/log); sem IPA porque não há conta Apple/provisioning; `IOS-STATUS.txt` no pacote.
- **Assemble:** SBOM CycloneDX, `THIRD_PARTY_NOTICES.md`, notas com hashes, `update-manifest.json` assinado com `key_ef907f5edf4ed630` (6 artefatos desktop), `.sig` Ed25519 para todos os arquivos, `SHA256SUMS.txt` e `verify_release_artifacts.py` escopo `independent` **OK**.
- **Hashes do dry-run** (o run oficial da tag gera os hashes finais publicados; cópia em `/home/divertidamente/.cache/kv-homolog/release-dryrun-040/korvetlia-suite-commercial-release/SHA256SUMS.txt`), principais pacotes:
  - Linux x86_64 `.deb` `6be10480db9c7d80381466fed67c01879b470dc4b4d83d5e9f4da5ffd5d9e426`; `.AppImage` `71e71cd9aa60e12ab86743da992d2e0d11362d3fa76f2bde34e64779023780ff`
  - Linux ARM64 `.deb` `b30d6c59ce87dcff2bd37fe6de4d7261b184cb7dff6b27a86b9d5ba53d4ed77b`; `.AppImage` `5fcf1acb02ef35e65b47fbdab1ddf16398f8de3935fd58508ef2577873f78613`
  - Windows x86_64 `setup.exe` `7fceef44c07f76f25a40df36dd9b80a779d70101cf5f04ea60ae7ad125714fa6`; `.msi` `a3f99023f9b2cbb3a6b8c90d5dbbcb2b1e08af4273859038c19db14ecc18c5bf`
  - Windows ARM64 `setup.exe` `965db7ecfc213e82048d9ba2350c27bb70da82d717663cebbd151a07a1fb0f44`
  - macOS x86_64 `.dmg` `ef8970c460615ec45837afc6814ee5a7848fde1238f7394e279db2f0d2dc337a`; ARM64 `.dmg` `4205ed4915b381a93c8f38042035a04a7126cbdd8212218b42dbfac97ec0d4a9`
  - Android universal APK `792e60d0cce2f10144717352f2d807a71d52cc8615e9418d20962cdcb94f572d`; AAB `cae3755d3afbaa4bc2f9909f540997fa2d1f88459ac6f16615ac6bfe7a0a6a05`

## 7. Release 0.4.1 — run `53027907912` (31/12/2026)

- Tag `v0.4.1` commit `9866f6f35fa1634eee17468e585bb49e5e146771`; workflow `53027907912` **success**; 46 assets publicados; `verify_release_artifacts.py --scope independent` OK; `sha256sum -c` OK.
- **Novo artefato:** `korvetlia-suite-0.4.1-ios-arm64-unsigned.ipa` (11 MB; `Payload/Korvetlia Suite.app`, `CFBundleIdentifier=com.korvetlia.suite`, `CFBundleShortVersionString=0.4.1`, sem `_CodeSignature`), gerado com `tauri ios build --target aarch64 --no-sign` e acompanhado de `IOS-STATUS.txt`; não instalável diretamente sem assinatura Apple/Developer.
- **Ativação real:** runtime 0.4.1 ativou `LIC-57C263B8F02C` (`key_d5e54f40a3eafc6c`) e `LIC-33EE64AE1B77` (`key_3b2af21d4909fc85`) como `ACTIVE`/`TITULAR_MULTI_DEVICE`.
- **Verificações locais:** 82 testes Dashboard, 127 testes License Manager, fmt/clippy OK, `pnpm build` OK, smoke 45/45 API + 25/25 telas.
