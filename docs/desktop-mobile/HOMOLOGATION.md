# Homologação e evidências de execução — 30/12/2026

> **Escopo:** validação técnica em CI e ambiente local. Nenhum artefato abaixo é
> release comercial assinada/publicada. Onde não houve execução real, o estado é
> declarado como não homologado/bloqueado.

## 1. Identificação dos runs principais

| Run | Workflow | Conteúdo | Resultado |
|---|---|---|---|
| `52789077400` | Dashboard CI | frontend build + fmt/clippy + 69 testes + smoke 45/45 | **success** |
| `52782879311` | Desktop Build | 6 alvos de build + testes nativos Linux ARM64/Windows x64 + smoke `.deb`; testes macOS separados ficaram sem runner (cancelados) | builds Linux/Windows/macOS OK; macOS Apple e testes macOS cancelados por fila de runner |
| `52789146897` | Desktop Build | 6 alvos + testes macOS dentro dos builds; hashes no log; smoke `.deb` | Linux x64/ARM64, Windows x64/ARM64, macOS Intel e testes Linux ARM64/Windows x64/macOS Intel OK; macOS Apple reenfileirado após cancelamento de fila |
| `52782879653` | Mobile Build | 1º build Android 4 ABIs + APK/AAB; 1ª execução iOS simulador (detectou viewport desktop incorreto) | Android build OK; iOS simulador executou; emulador falhou por path do APK; iOS device bloqueado por assinatura |
| `52791724341` | Mobile Build | rebuild após correção de viewport e script; iOS simulador reexecutado | Android build e iOS OK; emulador falhou por falta de checkout do script |
| `52793867159` | Mobile Build | Android build+emulador **success** (checkout do script corrigido); iOS device bloqueado por assinatura | Android OK; iOS device bloqueado |
| `52799451030` | Mobile Build | run final após regra de licença única do titular: Android 4 ABIs + APK/AAB unsigned + emulador API 35 **success**; iOS ficou na fila e foi cancelado | Android OK; iOS usar evidência `52791724341` |
| `52801836316` / `52802101583` | Website deploy | validação + publicação GitHub Pages (pós-correção) | **success**; https://korvetlia-labs.github.io/korvetlia-suite-website/ |

## 2. Desktop — evidências reais

### 2.1 Builds de validação (não assinados) — run `52789146897`

Hashes SHA-256 extraídos dos logs dos jobs (artefatos completos ficam como
artifacts do workflow, retenção 14 dias; não são releases):

| Plataforma | Artefato | Tamanho aproximado | SHA-256 |
|---|---|---|---|
| Linux x86_64 | `Korvetlia Suite_0.3.0_amd64.deb` | 9,99 MB | `1ddaa1a9a72a28836066d82a2caad9d943b8ea4d043317f24c39b5fe9e705861` |
| Linux x86_64 | `Korvetlia Suite-0.3.0-1.x86_64.rpm` | 10,0 MB | `5480861033b51b13f44d5edbbce969fbeb3d70da5c149a30b2e2cb1e53f601a4` |
| Linux x86_64 | `Korvetlia Suite_0.3.0_amd64.AppImage` | 88,0 MB | `2e5f30d6fb30434a5e00e7153eb51c099835f2915dbb08cefad8aa10e769cbcd` |
| Linux ARM64 | `Korvetlia Suite_0.3.0_arm64.deb` | — | `6703a4ab8c787fbe27e152968508eecf74dfe97b3e9295949d0d1cf0daa208d2` |
| Linux ARM64 | `Korvetlia Suite-0.3.0-1.aarch64.rpm` | — | `84758f4e61c20d29a966758bf812b6f1778cbfc0718adec5abce78ae91a89a0e` |
| Linux ARM64 | `Korvetlia Suite_0.3.0_aarch64.AppImage` | — | `2ef152c9d47b0bc05c9b5648d2ca728f883f9ae1a869ecf0b5adfc8cf95a91e1` |
| Windows x86_64 | `Korvetlia Suite_0.3.0_x64-setup.exe` (NSIS) | 7,24 MB | `e88b01c016dfe3f38180b8efaaedb4721b55fe4f3ef98bbfce2e583e7819f47b` |
| Windows x86_64 | `Korvetlia Suite_0.3.0_x64_en-US.msi` | 10,22 MB | `299230ee5c5ce1e1124a8462692b6b10ad2579c44ecc6dfec56816539bcf11a7` |
| Windows ARM64 | `Korvetlia Suite_0.3.0_arm64-setup.exe` | — | `bcf338a384e13e95a998b018084c8eca29c5ea7514c8cf59fd1debc3a9800776` |
| macOS Intel x86_64 | `Korvetlia Suite_0.3.0_x64.dmg` | — | `e26387fe75b738d7d6dd2798b01fcb7878b215afc6bec2331fc11eb0c6eba6a6` |
| macOS Apple Silicon | `Korvetlia Suite_0.3.0_aarch64.dmg` | ~10,4 MB | build validado em `52782879311`; hash final no run `52789146897` (job reenfileirado) |

**Assinatura:** nenhuma. Windows sem Authenticode; macOS sem codesign/notarização;
Linux sem assinatura de pacote.

### 2.2 Testes nativos e execução

- **Linux x86_64 `.deb`:** instalado via `dpkg -i`; executado com
  `dbus-run-session -- xvfb-run -a /usr/bin/korvetlia-suite-desktop`; permaneceu
  ativo até `timeout 25s` (exit 124), criou `korvetlia.db` no diretório de dados
  (`KORVETLIA_DATA_DIR`), depois removido com `dpkg -r` e binário confirmado
  ausente (run `52789146897`). Avisos de portal GTK sem sessão desktop são
  esperados no ambiente headless.
- **Linux ARM64:** `cargo test --locked` OK (run `52782879311` e `52789146897`).
- **Windows x86_64:** `cargo test --locked` OK (runs `52782879311`/`52789146897`).
- **macOS Intel x86_64:** `cargo test --locked` OK dentro do job de build (run
  `52789146897`).
- **macOS Apple Silicon:** build e `.dmg` OK em `52782879311`; testes nativos
  adicionados dentro do job de build no run final (pode ficar pendente de runner
  macOS; não alegado como concluído se o job não finalizar).
- **Não executado:** instalação/execução/atualização/desinstalação GUI completa
  em Windows 10/11 e macOS; `.rpm`/`.AppImage` em Fedora/openSUSE/Arch/Mint;
  `spctl`/Gatekeeper (sem assinatura); Windows ARM64 em dispositivo.

## 3. Android — build e emulador

### 3.1 Artefatos (run final `52793867159`; hashes em `SHA256SUMS.txt` do artifact)

| Artefato | ABI(s) | Tamanho | Assinatura | Observação |
|---|---|---|---|---|
| `app-arm64-debug.apk` | arm64-v8a | ~202 MB | debug keystore do runner | validação/instalação de teste |
| `app-arm-debug.apk` | armeabi-v7a | ~177 MB | debug keystore | validação |
| `app-x86_64-debug.apk` | x86_64 | ~203 MB | debug keystore | usado no emulador |
| `app-x86-debug.apk` | x86 | ~190 MB | debug keystore | validação |
| `app-universal-release-unsigned.apk` | arm64-v8a, armeabi-v7a, x86, x86_64 | ~86 MB | **AUSENTE (não assinado)** | não instalável como release |
| `app-universal-release.aab` | 4 ABIs (libs nativas) | ~38 MB | **AUSENTE (não assinado)** | não enviado ao Google Play |

SHA-256 (run final `52799451030`; `SHA256SUMS.txt` do artifact):

| Arquivo | SHA-256 |
|---|---|
| `app-arm-debug.apk` | `ae6aff849b3184d6791d196d3bf7132fc84bde4f676d2e374c4aba567c2cdc01` |
| `app-arm64-debug.apk` | `e35fa5bbca5380daf1f3a4d35714c03a864c5362679ba01cf9c4b30656efb548` |
| `app-x86-debug.apk` | `a4b1b568756e55493f14055ad52d2091521eec617cd7e437893b28742fd5c868` |
| `app-x86_64-debug.apk` | `6ca2c3d7ff1ccb56b5c1921e5994505eb39890d98cabb6419448a0d0918905dc` |
| `app-universal-release-unsigned.apk` | `ece972f84b18f54d3b3bfa670287124dd6703d538b680b7a485cb8dec272098c` |
| `app-universal-release.aab` | `a8f1902e38ce75bb5c815c8d414bb9732498f115a764902d795d7126f5858b38` |

- `package com.korvetlia.suite`, `versionName 0.3.0`, `versionCode 3000`,
  `minSdk 24`, `compileSdk/targetSdk 37`; permissões `INTERNET`,
  `ACCESS_LOCAL_NETWORK` (biblioteca Tauri/Android), `DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`.
- `allowBackup=false`; `network_security_config.xml` com cleartext bloqueado por
  padrão e liberado apenas para `127.0.0.1`/`localhost`.
- O projeto Android versionado (`gen/android`) e o Gradle compilam Rust via NDK
  29.0.14206865 e SDK 37/build-tools 37.0.0 em runner Ubuntu.

### 3.2 Execução em emulador x86_64 API 35 (CI)

- Emulador `google_apis` x86_64 API 35, profile `pixel_7`, KVM habilitado no
  runner; APK `app-x86_64-debug.apk` instalado com `adb install -r`; app iniciado
  com `adb shell am start -W -n com.korvetlia.suite/.MainActivity`; após 15 s são
  coletados PID, atividade em primeiro plano, screenshot, `logcat`, socket
  DevTools/URL local do backend, `/api/health` via loopback do emulador e dump de
  UI. Ver `android-emulator-evidence/` no artifact do run final.
- **Evidência real (runs `52793867159` e `52799451030`, job `Android emulator smoke` = success):**
  - `adb install -r app-x86_64-debug.apk` concluiu; `am start` abriu `com.korvetlia.suite/.MainActivity`.
  - PID capturado: `2522` (run final; `2276` no run anterior); `topResumedActivity=ActivityRecord{... com.korvetlia.suite/.MainActivity}`.
  - WebView DevTools: título `Korvetlia Suite Dashboard`, URL `http://127.0.0.1:45161/` (servidor local em loopback no emulador).
  - `GET /api/health` via loopback (`toybox nc`): HTTP 200 com corpo
    `{"status":"ok","version":"0.3.0","product_id":"korvetlia-suite","database":"sqlite","serial_activation_supported":true,"schema_migrations":[1..5],...}`
    e cabeçalhos de segurança (`X-Content-Type-Options: nosniff`,
    `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy`,
    `Cache-Control: no-store`).
  - `logcat` de 4,9 MB sem `FATAL EXCEPTION`.
  - Screenshot (1080×2400) mostra o gate de ativação ajustado à tela do celular,
    com `Computer ID` de instalação (`e7e989af...`), aviso de identidade por app e
    campo de serial — sem overflow horizontal.
  - Artefatos de evidência: `android-emulator-evidence/{screenshot.png,pid.txt,activity.txt,health.txt,devtools.json,logcat.txt,window.xml}`.

## 4. iOS/iPadOS — build e execução

- Projeto gerado por `tauri ios init --ci` em runner `macos-15` (Xcode 16.4,
  iPhoneOS/iPhoneSimulator 18.5).
- **Simulador ARM64:** `tauri ios build --target aarch64-sim --debug --ci` gerou
  `gen/apple/build/arm64-sim/Korvetlia Suite.app`; instalado e iniciado com
  `xcrun simctl launch` → `com.korvetlia.suite: <pid>`; screenshot e log
  coletados; `.app` empacotado em zip no artifact `korvetlia-suite-ios-validation-unsigned`.
  - A primeira execução (run `52782879653`) revelou viewport desktop incorreto
    (janela 1280×860 herdada); a correção `cfg(mobile)` em `lib.rs` foi validada
    na execução do run `52791724341`: screenshot mostra o gate de ativação
    ajustado à tela do iPhone (402×874 pt), sem overflow horizontal, com
    Computer ID `17fa7578…` e aviso de identidade de instalação.
- **Dispositivo ARM64 sem assinatura:** `tauri ios build --target aarch64` falha
  porque o Xcode exige Development Team/provisioning (`Signing for ... requires a
  development team`); não há conta Apple/certificado neste ambiente. O run final
  tenta repassar `CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO` ao
  `xcodebuild` via CLI; sem provisioning não há IPA/Archive instalável nem
  TestFlight/App Store. **Estado: bloqueado externo** (conta Apple Developer,
  certificados, provisioning profiles, App Store Connect).
- **Não executado:** dispositivo físico iPhone/iPad, orientação real, teclado
  virtual, backup/restauração no iCloud/Files, acessibilidade, App Store.

## 5. Matriz de homologação (estado individual)

| Item | Estado |
|---|---|
| Código/tests locais + CI Linux x86_64 | Testado e aprovado |
| Testes nativos Linux ARM64 / Windows x86_64 / macOS Intel | Testado e aprovado em CI |
| Builds desktop 6 alvos (não assinados) | Compilado e empacotado |
| Instalação/execução `.deb` Linux x64 headless | Instalado, executado 25 s, banco criado, removido (CI) |
| Instalação/execução GUI Windows/macOS/outras distros | Não homologado |
| Build Android 4 ABIs + AAB/APK release unsigned | Compilado e empacotado (não assinado) |
| Execução Android emulador x86_64 API 35 | **Executado/testado em emulador** (PID, atividade em primeiro plano, WebView local, `/api/health`, sem crash, screenshot) |
| Android dispositivo físico/tablet/Play Store | Não homologado / bloqueado externo |
| Build iOS simulador ARM64 + execução/screenshot | Testado (simulador, CI) |
| Build iOS dispositivo/IPA/Archive assinado/TestFlight | Bloqueado externo (conta/certificados/provisioning) |
| Feed HTTPS/updater em pacote empacotado | Implementado/testado localmente; não homologado em release |
| Assinaturas comerciais e publicação | Bloqueado externo / não iniciado |

## 5.1 Licença única do titular (regra de 30/12/2026)

- Protocolo/License Manager/Dashboard adaptados: novas licenças usam
  `device_fingerprint="*"` + `fingerprint_algorithm="uol-any-device-v1"`; o mesmo
  serial é aceito em qualquer dispositivo/plataforma do titular (testes
  `serial_activation` no Dashboard e `uol-protocol`/`uol-core`/`uol-storage`/
  `uol-agent`/CLI/API no License Manager, 127 testes). Licenças legadas
  `uol-hw-v1` continuam válidas e não bloqueiam outros dispositivos; o Computer ID
  local é apenas informativo/suporte. A licença é individual e não sublicenciável.

## 6. Conclusão honesta

O projeto tem builds reais de validação em todas as plataformas da matriz, testes
automatizados e execução real em Linux (pacote `.deb` headless), Android (a
confirmar no run final) e iOS (simulador). **Não está pronto para distribuição
comercial**: faltam assinaturas comerciais, homologação GUI/dispositivos físicos,
distribuição em lojas, feed oficial do atualizador e autorização expressa de
publicação. Nada não assinado foi publicado como release estável.

## 7. Atualização 0.4.0 — evidências finais (30/12/2026)

- **CI principal final (run `52815282481`, commit `9b1771b`):** **success** — `cargo fmt --check`, `clippy -D warnings`, **77 testes Rust (9 unitários + 68 integração)**, `pnpm build`, smoke 45/45 API, job `security-audit` com `cargo audit` + `pnpm audit --prod` sem vulnerabilidades (somente aviso de manutenção do `chrono`). Run anterior `52809504601` (commit `1e4c6a8`) confirmou o mesmo resultado.
- **Desktop (run `52815282483`, commit `9b1771b`):** Linux x86_64, Linux ARM64, Windows x86_64, Windows ARM64, macOS Intel e testes nativos Linux ARM64/Windows x64 **success**; smoke `.deb` OK (instalado, executado 25 s, banco criado, removido). macOS Apple Silicon ficou cancelado na fila do runner macOS (não é falha de código). Hashes 0.4.0 em `validation-builds-0.4.0.md`.
- **Android (run `52815282490`, commit `9b1771b`):** **Android build success** — APK universal/por ABI e AAB de release **assinados** com keystore de release (secrets), `versionName=0.4.0`, `versionCode=4000`, verificação `apksigner`/`jarsigner` presente; **Android emulator smoke success** (x86_64 API 35): PID `2554`, `topResumedActivity=com.korvetlia.suite/.MainActivity`, WebView título `Korvetlia Suite Dashboard` em `http://127.0.0.1:41103/`, `/api/health` HTTP 200 com `version=0.4.0` e migrações `1..6`, `logcat` sem `FATAL EXCEPTION`, screenshot 1080×2400 (`sha256=6357e8211bce74625aec20173e48a15158e2cf42c40149262175905d35cc7ca1`). Evidências em `/home/divertidamente/.cache/kv-homolog/android-emulator-040-final/` (fora do repositório). O job iOS foi cancelado na fila do runner macOS antes de executar; a evidência iOS de simulador permanece o run `52791724341`.
- **Main (commit `86227a8`, pós-merge):** CI `52818288527` **success**; Desktop `52818288525` com todos os jobs executáveis **success** (Linux x86_64/ARM64, Windows x86_64/ARM64, macOS Intel, testes nativos Linux ARM64/Windows x64) e macOS Apple Silicon cancelado na fila; Mobile `52818288604` com Android build (APK/AAB assinados) e emulador x86_64 **success**, iOS cancelado na fila. Os workflows gerais aparecem como `failure` apenas porque jobs macOS/iOS foram cancelados pelo runner sem executar; não houve falha de teste/build nos jobs concluídos.
- **Runs anteriores equivalentes:** `52809504782` (commit `1e4c6a8`) teve Android build+emulador success (PID 2758, `/api/health` 0.4.0, migrações 1–6, screenshot hash `f3af4957…`); `52804455340` (commit `ca2f32c`, 0.3.0) validou o mesmo pipeline de assinatura Android (APK/AAB assinados).
- **Website (run `52809329261`, commit `725a0be`):** **success** — validação + deploy GitHub Pages; URL pública HTTP 200; `check_site.py` 19 páginas/17.523 verificações/0 falhas. O site público contém “todos os dispositivos do titular”, `uol-any-device-v1`, “0.4.0” e “APK/AAB de release assinados”.
- **Release comercial:** nenhuma tag/GitHub Release/loja/pasta `v0.4.0` criada; `v1.0.0` verificada por `sha256sum -c`; Android é o único alvo com assinatura de release configurada/validada — Windows/macOS/iOS/lojas/updater seguem bloqueados por credenciais externas (ver `FINALIZACAO-0.4.0.md` e `SIGNING.md`).

## 8. Atualização 31/12/2026 — pipeline de distribuição independente (dry-run completo)

**Run de validação `52999470960`** (`workflow_dispatch`, `branch main`, commit `35b1498`, sem publicar release): **todos os jobs executáveis concluíram com `success`** — preflight, build-linux x86_64/ARM64, build-windows x86_64/ARM64, build-macos x86_64, build-android, android-emulator, build-ios (+ macOS ARM64 no mesmo runner), assemble-release. `publish-*` ficaram corretamente `skipped` por ser dry-run. O `verify_release_artifacts.py` (escopo `independent`) aprovou o pacote com assinaturas Ed25519 destacadas e hashes.

### 8.1 Evidências por plataforma

| Plataforma | Evidência real deste run |
|---|---|
| **Linux x86_64** | Build `success`; `.deb`/`.rpm`/`.AppImage` gerados; validação de formato/listagem; **smoke `.deb`**: instalado via `dpkg -i`, executado headless sob `xvfb`/`dbus` por 22 s (encerrado por timeout), banco SQLite criado em `KORVETLIA_DATA_DIR`, removido com `dpkg -r` e binário ausente; **smoke AppImage** executado (criou banco) |
| **Linux ARM64** | Build `success` em runner nativo `ubuntu-24.04-arm`; `.deb`/`.rpm`/`.AppImage`; mesmos smokes de instalação/execução do `.deb` e execução do AppImage |
| **Windows x86_64** | Build `success`; NSIS `.exe` + MSI; cabeçalhos PE/OLE validados; **sem Authenticode** (`WINDOWS_SIGN_MODE=none`; certificado comercial não configurado) — aviso SmartScreen documentado; integridade por SHA-256 + Ed25519 próprio |
| **Windows 11 ARM64** | Build `success`; NSIS `.exe`; cabeçalho PE validado; sem Authenticode; integridade própria |
| **macOS Intel x86_64** | Build `success`; binário `x86_64` confirmado por `lipo`; assinatura **ad-hoc** (`codesign --verify --deep --strict` OK); DMG criado, montado em somente leitura, bundle `.app` encontrado e desmontado |
| **macOS Apple Silicon arm64** | Build `success` no runner nativo `macos-26` (consolidado no job iOS para evitar cancelamento de fila do runner arm64); binário `arm64` confirmado por `lipo`; assinatura **ad-hoc** validada; DMG criado e montado/verificado |
| **Android** | APK universal + por ABI (ARM64/ARMv7/x86_64/x86) + AAB assinados com release keystore; `apksigner`/`jarsigner` OK; `aapt` confirmou `com.korvetlia.suite`, `versionName=0.4.0`, `versionCode=4000` |
| **Android emulador (x86_64 API 35)** | APK de **release** `korvetlia-suite-0.4.0-android-x86_64.apk`: instalação limpa OK; launch `com.korvetlia.suite/.MainActivity` (PID `2754`), `topResumedActivity` confirmado; health HTTP 200 `{"status":"ok","version":"0.4.0",...}` com migrações 1–6 pelo loopback (`porta 45737`); **reinstalação `adb install -r`** OK (PID novo `3813`, porta `40927`, health 0.4.0 novamente), `firstInstallTime` preservado (`2026-12-31 16:47:36` antes e depois; `lastUpdateTime` mudou de `16:47:36` para `16:48:00`); **desinstalação** OK e pacote ausente; `logcat` sem `FATAL EXCEPTION`; screenshot inicial `sha256=bc6a2c2fe33bb7753379c24dd41a793c89520f6ad2b6576c6ffa6350e44cf729` e pós-reinstalação `beeb60724101e1e725e10d94677771095f1c1d0106f958103448c4735803b8bb` |
| **iOS/iPadOS** | Build `success` no runner `macos-26` (Xcode/iOS 26.2); app compilado para simulador ARM64, instalado e iniciado (`com.korvetlia.suite: 31489`), screenshot 1206×2622 coletado (`sha256=963d5cd47520815a339513dbcd4cd80286a9a80368090bb6c834a87f7e06439c`) e logs do simulador; **sem conta Apple/provisioning** não há IPA instalável — `IOS-STATUS.txt` incluído no pacote e IPA não assinado não é ofertado |
| **Assemble/verify** | SBOM CycloneDX, `THIRD_PARTY_NOTICES.md`, notas com hashes, `SHA256SUMS.txt`, `update-manifest.json` assinado Ed25519 (`key_ef907f5edf4ed630`) com 6 artefatos desktop (Linux AppImage x64/ARM64, Windows NSIS x64/ARM64, macOS DMG x86_64/ARM64), assinaturas `.sig` para todos os arquivos; `sha256sum -c` local no pacote baixado: OK |

### 8.2 Evidências preservadas

Cópia do artifact `korvetlia-suite-commercial-release`, `android-emulator-release-evidence` e `ios-validation-evidence` salva fora dos repositórios em `/home/divertidamente/.cache/kv-homolog/release-dryrun-040/`. O run de tag oficial `v0.4.0` gera novos artefatos/hashes que serão registrados no fechamento da release.

### 8.3 Limites que permanecem (não confundir com falha)

- **Homologação física/GUI:** Windows 10/11 x64/ARM64 com WebView2/SmartScreen, macOS Intel/Apple Silicon com Gatekeeper, distros Linux além de Ubuntu 24.04 e dispositivos físicos Android/iOS não foram executados neste ambiente; permanecem documentados como pendência de homologação real.
- **Assinatura comercial:** Authenticode/Developer ID/notarização e lojas Google Play/App Store Connect continuam opcionais e não configurados; a distribuição independente usa SHA-256 + Ed25519 próprio e assinatura ad-hoc no macOS.
- **iOS:** IPA/TestFlight/App Store dependem de conta Apple Developer, certificado e provisioning profile; sem eles a release valida o simulador e documenta a ausência de IPA.

## 9. Publicação oficial `v0.4.0` (31/12/2026)

- **Tag anotada `v0.4.0`** criada no commit `53bf3279065cd0249c1e29368ec053cc24c64b61` e enviada sem force; reexecução do workflow de release `53003811649` (attempt 2) concluída com **`success`**.
- **Retentativas transparentes:** na 1ª tentativa o `build-android` falhou por erro transitório HTTP 429 do repositório Maven Central (`kotlin-gradle-plugin 2.4.21`) e o `build-ios` foi cancelado na fila do runner `macos-26` após 15 min; `gh run rerun --failed` reexecutou ambos com sucesso sem alterar artefatos/tag. Os demais jobs (Linux x64/ARM64, Windows x64/ARM64, macOS Intel, preflight) já haviam concluído com sucesso.
- **Aprovação protegida:** job `publish-github-release` aguardou o environment `release`; deployment aprovado pelo revisor `JonaDeBritoLabs` (`current_user_can_approve=true`), então a GitHub Release oficial foi criada.
- **Release publicada:** <https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.4.0> — `isDraft=false`, `isPrerelease=false`, publicada em `2026-12-31T17:38:50Z`, **44 assets** (workers `.deb`/`.rpm`/`.AppImage`/NSIS/MSI/`.dmg`/APK/AAB, `.sig` Ed25519 de cada arquivo, `SHA256SUMS.txt`, `update-manifest.json` assinado, SBOM, notas, `THIRD_PARTY_NOTICES.md`, `IOS-STATUS.txt`).
- **Verificação pós-publicação:** assets baixados da GitHub Release para `05_VERSOES_COMERCIAIS/v0.4.0/`; `sha256sum -c SHA256SUMS.txt` **OK** (todos os arquivos listados) e `verify_release_artifacts.py --scope independent` **OK (44 arquivos)**; HTTP 200 na página da release.
- **Canais não executados:** Google Play e App Store Connect ficaram `skipped` por ausência de credenciais/contas (opcionais comerciais); iOS sem IPA assinado (conta Apple/provisioning pendentes), com `IOS-STATUS.txt` publicado explicitamente.
- **Website:** atualizado após a publicação com links/hashes reais da release, aviso SmartScreen/Gatekeeper e dependência Apple para iOS; validação/deploy registrados no repositório do site.

## 10. Release oficial `v0.4.1` — 31/12/2026

- **Objetivo:** manutenção da 0.4.0 com keyring sincronizado ao License Manager local, mensagens de ativação precisas e inclusão explícita do IPA iOS ARM64 **não assinado** (`korvetlia-suite-0.4.1-ios-arm64-unsigned.ipa`).
- **Tag anotada:** `v0.4.1` → commit `9866f6f35fa1634eee17468e585bb49e5e146771`.
- **Dry-run:** workflow `53023535902` (`workflow_dispatch`) — todos os jobs de build/smoke/emulador/simulador/assemble `success`; `verify_release_artifacts.py --scope independent` **OK (46 arquivos)**, incluindo o IPA não assinado.
- **Publicação:** workflow `53027907912` — todos os builds (Linux x64/ARM64, Windows x64/ARM64, macOS Intel/ARM64, Android, iOS simulador + IPA não assinado), emulador Android API 35 e assemble `success`; `publish-github-release` aprovado no environment `release` por `JonaDeBritoLabs`. GitHub Release publicada em `2026-12-31T20:07:32Z` com **46 assets** em <https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.4.1>.
- **iOS não assinado:** `tauri ios build --target aarch64 --no-sign --ci` gerou `Payload/Korvetlia Suite.app` (`CFBundleIdentifier=com.korvetlia.suite`, `CFBundleShortVersionString=0.4.1`, sem `_CodeSignature`); o IPA foi validado por `verify_ios_ipa` e incluído com `IOS-STATUS.txt` e aviso explícito de que não instala diretamente sem assinatura Apple Developer/certificado/provisioning. O app foi validado no simulador ARM64 (iOS 26.2) em CI.
- **Ativação real testada:** o runtime 0.4.1 com keyring embutido ativou com sucesso:
  - serial do License Manager local `LIC-57C263B8F02C` (`key_d5e54f40a3eafc6c`) → `ACTIVE`, `TITULAR_MULTI_DEVICE`;
  - serial de produção `LIC-33EE64AE1B77` (`key_3b2af21d4909fc85`) → `ACTIVE`, `TITULAR_MULTI_DEVICE`.
- **Pacote comercial:** `05_VERSOES_COMERCIAIS/v0.4.1/` com 46 assets, `MANIFESTO.json`, `SHA256SUMS.txt` e `LEIA-ME.md`; `sha256sum -c` **OK** e `verify_release_artifacts.py --scope independent` **OK (46 arquivos)**. `05_VERSOES_COMERCIAIS/v1.0.0/` permanece intacta.
- **Lojas/assinaturas comerciais:** Google Play e App Store Connect continuam `skipped` por ausência de credenciais/contas; Authenticode/Developer ID/notarização não configurados. IPA iOS assinado permanece dependente de conta Apple Developer/provisioning.
