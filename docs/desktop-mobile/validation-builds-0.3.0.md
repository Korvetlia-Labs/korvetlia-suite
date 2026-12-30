# Builds de validação 0.3.0 — artefatos, hashes e limitações (30/12/2026)

> **Importante:** todos os artefatos abaixo são **builds de validação/CI artifacts**
> (retenção curta), **NÃO releases comerciais**. Nenhum foi assinado
> comercialmente, homologado em dispositivo físico ou publicado em GitHub
> Releases/lojas. `05_VERSOES_COMERCIAIS/v1.0.0/` permanece intacta. Onde há
> assinatura, é apenas a **debug keystore efêmera do runner Android**.

## 1. Desktop Tauri 2 — run `52789146897` (workflow `dashboard-desktop.yml`)

Fontes: logs dos jobs "Listar artefatos gerados" + `SHA-256 dos artefatos` (o
artifact completo tem retenção 14 dias). Builds sem assinatura.

| SO / arquitetura | Artefato | Tamanho | SHA-256 | Estado |
|---|---|---|---|---|
| Linux x86_64 | `Korvetlia Suite_0.3.0_amd64.deb` | 9.992.604 B | `1ddaa1a9a72a28836066d82a2caad9d943b8ea4d043317f24c39b5fe9e705861` | Compilado/empacotado; instalado/executado headless/removido em CI |
| Linux x86_64 | `Korvetlia Suite-0.3.0-1.x86_64.rpm` | 9.999.311 B | `5480861033b51b13f44d5edbbce969fbeb3d70da5c149a30b2e2cb1e53f601a4` | Compilado/empacotado; não instalado |
| Linux x86_64 | `Korvetlia Suite_0.3.0_amd64.AppImage` | 88.001.016 B | `2e5f30d6fb30434a5e00e7153eb51c099835f2915dbb08cefad8aa10e769cbcd` | Compilado/empacotado; não executado em desktop real |
| Linux ARM64 | `Korvetlia Suite_0.3.0_arm64.deb` | — | `6703a4ab8c787fbe27e152968508eecf74dfe97b3e9295949d0d1cf0daa208d2` | Compilado/empacotado; testes Rust ARM64 OK |
| Linux ARM64 | `Korvetlia Suite-0.3.0-1.aarch64.rpm` | — | `84758f4e61c20d29a966758bf812b6f1778cbfc0718adec5abce78ae91a89a0e` | Compilado/empacotado |
| Linux ARM64 | `Korvetlia Suite_0.3.0_aarch64.AppImage` | — | `2ef152c9d47b0bc05c9b5648d2ca728f883f9ae1a869ecf0b5adfc8cf95a91e1` | Compilado/empacotado |
| Windows x86_64 | `Korvetlia Suite_0.3.0_x64-setup.exe` (NSIS) | 7.239.422 B | `e88b01c016dfe3f38180b8efaaedb4721b55fe4f3ef98bbfce2e583e7819f47b` | Compilado/empacotado; sem Authenticode |
| Windows x86_64 | `Korvetlia Suite_0.3.0_x64_en-US.msi` | 10.215.424 B | `299230ee5c5ce1e1124a8462692b6b10ad2579c44ecc6dfec56816539bcf11a7` | Compilado/empacotado; sem Authenticode |
| Windows ARM64 | `Korvetlia Suite_0.3.0_arm64-setup.exe` (NSIS) | — | `bcf338a384e13e95a998b018084c8eca29c5ea7514c8cf59fd1debc3a9800776` | Compilado/empacotado; sem Authenticode |
| macOS Intel x86_64 | `Korvetlia Suite_0.3.0_x64.dmg` | — | `e26387fe75b738d7d6dd2798b01fcb7878b215afc6bec2331fc11eb0c6eba6a6` | Compilado/empacotado; testes Rust macOS OK; sem codesign/notarização |
| macOS Apple Silicon | `Korvetlia Suite_0.3.0_aarch64.dmg` | ~10,4 MB | build validado em `52782879311`; hash do run final no log do job reenfileirado | Compilado/empacotado; sem codesign/notarização |

- **Smoke `.deb` Linux x86_64 (CI):** `dpkg -i` OK, binário iniciado sob
  `dbus-run-session -- xvfb-run`, permaneceu vivo 25 s (exit 124), criou
  `korvetlia.db`, `dpkg -r` removeu `/usr/bin/korvetlia-suite-desktop`.
- **Testes nativos Rust:** Linux ARM64 OK, Windows x86_64 OK, macOS Intel OK
  (dentro do build); macOS Apple Silicon job de teste na fila de runner (build
  validado em run anterior). 69 testes no total no runtime local.
- **Limitações:** instalação/execução GUI real em Windows 10/11, macOS Intel/Apple
  Silicon, Fedora/openSUSE/Arch/Mint e Windows ARM64 não homologadas; nenhum
  pacote assinado.

## 2. Android — run final `52799451030` (workflow `dashboard-mobile.yml`)

> O run `52793867159` (antes da atualização da licença única do titular) teve build+emulador aprovados com os mesmos 4 ABIs; os hashes abaixo são do run final com a política de licença única do titular.

- Build: 4 ABIs (`arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64`), SDK 37/build-tools
  37.0.0, NDK 29.0.14206865, Rust 1.101.0, Tauri CLI 2.13.1, `minSdk 24`,
  `targetSdk 37`.
- **Debug APKs (assinados apenas com debug keystore do runner):**

| Arquivo | SHA-256 |
|---|---|
| `app-arm-debug.apk` (armeabi-v7a, ~177 MB) | `ae6aff849b3184d6791d196d3bf7132fc84bde4f676d2e374c4aba567c2cdc01` |
| `app-arm64-debug.apk` (arm64-v8a, ~202 MB) | `e35fa5bbca5380daf1f3a4d35714c03a864c5362679ba01cf9c4b30656efb548` |
| `app-x86-debug.apk` (x86, ~190 MB) | `a4b1b568756e55493f14055ad52d2091521eec617cd7e437893b28742fd5c868` |
| `app-x86_64-debug.apk` (x86_64, ~203 MB) | `6ca2c3d7ff1ccb56b5c1921e5994505eb39890d98cabb6419448a0d0918905dc` |

- **Release NÃO ASSINADOS:**

| Arquivo | SHA-256 |
|---|---|
| `app-universal-release-unsigned.apk` (~86 MB, 4 ABIs, assinatura ausente) | `9c1c22f3b18b39f3b9e1ae02d302c6164b15634c3415759294ebae0ed8fa755a` |
| `app-universal-release.aab` (~38 MB, 4 ABIs, assinatura ausente) | `a8f1902e38ce75bb5c815c8d414bb9732498f115a764902d795d7126f5858b38` |

- **Emulador x86_64 API 35 (job success):** APK x86_64 instalado; app em primeiro
  plano (`topResumedActivity com.korvetlia.suite/.MainActivity`, PID 2276), URL
  local `http://127.0.0.1:45161/` via WebView DevTools, `/api/health` retornou
  `status=ok`/migrações 1–5, `logcat` sem `FATAL EXCEPTION`, screenshot do gate de
  ativação em layout mobile correto (1080×2400). Evidências: artifact
  `korvetlia-suite-android-emulator-evidence`.
- **Limitações:** sem keystore de release/Google Play; sem teste em ARM64/ARMv7
  físicos, tablet, rotação/teclado/acessibilidade/baixa memória; share sheet
  dedicada não implementada; APK/AAB release não são instaláveis/publicáveis.

## 3. iOS/iPadOS — run `52791724341` (workflow `dashboard-mobile.yml`)

> No run final `52799451030` o job iOS ficou na fila de runner macOS e foi cancelado antes de iniciar (sem passo executado); a evidência real de build+execução em simulador permanece o run `52791724341`, com o mesmo shell/viewport mobile corrigido. A atualização posterior de licença única alterou apenas textos/regra de ativação (validada em Rust/CI).

- Runner `macos-15` (Xcode 16.4; iPhoneOS/iPhoneSimulator 18.5).
- **Simulador ARM64:** `tauri ios build --target aarch64-sim --debug --ci` gerou
  `gen/apple/build/arm64-sim/Korvetlia Suite.app`; `xcrun simctl install/launch`
  executou `com.korvetlia.suite` (PID 13103); screenshot/log coletados; layout
  mobile corrigido (gate de ativação ajustado a 402×874 pt).
  - `ios-simulator.png` (1,1 MB): SHA-256 `17c4d5806fa3336a142d589585bb818c59c2c859056c6055e1a1436407ba30f4`
  - `Korvetlia Suite-..._arm64-sim.zip` (29 MB, app de simulador): SHA-256 `f6e5f3fa1b60771c01fefde8f0aa2559d34ad2b62ee75af372b5b101a048f10d`
  - `ios-sim.log`: `076fc67a4e165888a108f5c250b455cc01fb0d193fc4fbab5f6248d7990992ab`
  - `launch.txt` (`com.korvetlia.suite: 13103`): `27b48463d7cdaf903e36cbe1dc2e9cf10f5cf617256f7a15c7a0f14fc12a7733`
- **Dispositivo ARM64:** bloqueado por conta Apple/provisioning. `tauri ios build
  --target aarch64 --ci` falhou com `Signing for "korvetlia-suite-desktop_iOS"
  requires a development team`; a tentativa direta de `xcodebuild` falhou na fase
  `Build Rust Code` (depende do servidor de opções do CLI Tauri). O run final
  tenta `CODE_SIGNING_ALLOWED=NO` via argumentos do CLI; sem provisioning não há
  IPA/Archive instalável, TestFlight ou App Store. **Estado: bloqueado externo.**
- **Limitações:** sem dispositivo físico iPhone/iPad, TestFlight, App Store,
  orientação/teclado/acessibilidade reais.

## 4. Resumo do estado

| Alvo | Compilado | Empacotado | Assinado | Instalado/executado | Homologado |
|---|---|---|---|---|---|
| Linux x86_64 | Sim | Sim | Não | `.deb` headless em CI | Parcial |
| Linux ARM64 | Sim | Sim | Não | Não | Não |
| Windows x86_64 | Sim | Sim | Não (sem Authenticode) | Não (GUI) | Não |
| Windows ARM64 | Sim | Sim | Não | Não | Não |
| macOS Intel | Sim | Sim | Não | Não | Não |
| macOS Apple Silicon | Sim | Sim | Não | Não | Não |
| Android (4 ABIs) | Sim | APK debug/APK+AAB unsigned | Debug de validação; release não | Emulador x86_64 API 35 | Parcial (emulador) |
| iOS/iPadOS ARM64 | Sim (simulador; device bloqueado) | `.app` simulador zip | Não | Simulador | Parcial (simulador) |

**Nenhuma release comercial, tag, GitHub Release, deploy ou envio a lojas foi
realizado.** Assinaturas/credenciais: ver `SIGNING.md`.
