# Build e execução — Korvetlia Suite Dashboard 0.4.0 (30/12/2026)

## 1. Pré-requisitos por alvo

| Alvo | Requisitos |
|---|---|
| Núcleo/runtime local (qualquer SO) | Rust estável (testado 1.101.0) + Cargo; Node.js 22 + pnpm 9 para o frontend; SQLite é compilado junto (`rusqlite` bundled) |
| Desktop Tauri 2 Linux | Rust, Node 22/pnpm, `@tauri-apps/cli@^2`, `libwebkit2gtk-4.1-dev`, `libappindicator3-dev`, `librsvg2-dev`, `patchelf`, `libssl-dev`, `rpm`, `desktop-file-utils` |
| Desktop Windows | Rust MSVC, WebView2, Node/pnpm, Tauri CLI; NSIS/WiX baixados pelo Tauri CLI |
| Desktop macOS | Xcode Command Line Tools/macOS, Rust (targets Intel e/ou Apple Silicon), Node/pnpm, Tauri CLI; `.app`/`.dmg` |
| Android | JDK 17, Android SDK (`platforms;android-37.0`, `build-tools;37.0.0`, `platform-tools`), NDK `29.0.14206865`, Rust targets `aarch64-linux-android`, `armv7-linux-androideabi`, `x86_64-linux-android`, `i686-linux-android`, Node/pnpm/Tauri CLI |
| iOS/iPadOS | macOS + Xcode, Rust targets `aarch64-apple-ios`, `aarch64-apple-ios-sim` (e `x86_64-apple-ios` se necessário), Node/pnpm/Tauri CLI; assinatura exige conta Apple/provisioning (não disponível) |
| Exportação ODS/PDF | Nativa em Rust (template ODS embutido + gerador PDF), sem LibreOffice em desktop/mobile; o teste de reabertura do ODS no LibreOffice é executado quando `soffice` está presente |

## 2. Ordem de build (importante)

O backend Rust embute `frontend/dist` em tempo de compilação (`include_dir!`). Compile o
frontend antes do Rust:

```bash
cd apps/korvetlia-suite-dashboard/frontend
pnpm install --frozen-lockfile
pnpm build

cd ../src-tauri
cargo build --locked --release        # runtime local standalone
```

Execução standalone:

```bash
./target/release/korvetlia-suite-dashboard --no-open --port 7878 --data-dir /tmp/kv-dados
# abra http://127.0.0.1:7878 (token de sessão é injetado no HTML)
./target/release/korvetlia-suite-dashboard demo-data --data-dir /tmp/kv-demo
```

## 3. Desktop Tauri 2

```bash
cd apps/korvetlia-suite-dashboard/desktop
tauri build --target x86_64-unknown-linux-gnu --bundles deb,rpm,appimage   # Linux x64 (análogo ARM64)
tauri build --target x86_64-pc-windows-msvc --bundles nsis,msi             # Windows x64
tauri build --target aarch64-pc-windows-msvc --bundles nsis                # Windows ARM64
tauri build --target x86_64-apple-darwin --bundles app,dmg                 # macOS Intel
tauri build --target aarch64-apple-darwin --bundles app,dmg                # macOS Apple Silicon
```

Sem certificados, os pacotes saem **não assinados** (validação); assinatura em `SIGNING.md`.

## 4. Android (Tauri 2)

```bash
export JAVA_HOME=/caminho/jdk17
export ANDROID_HOME=/caminho/android-sdk
export NDK_HOME=$ANDROID_HOME/ndk/29.0.14206865
export PATH="$JAVA_HOME/bin:$PATH:$HOME/.npm-global/bin"  # tauri no PATH ou TAURI_CLI=/caminho/tauri.js

cd apps/korvetlia-suite-dashboard/desktop
tauri android build --debug --apk --split-per-abi --ci   # APKs debug por ABI (debug keystore)
tauri android build --apk --ci                            # APK universal release (assinado se gen/android/keystore.properties existir)
tauri android build --apk --split-per-abi --ci           # APKs release por ABI
tauri android build --aab --ci                            # AAB release (assinado se keystore.properties existir)
```

- O projeto Android versionado fica em `desktop/src-tauri/gen/android`.
- `android:allowBackup="false"`; `network_security_config.xml` permite cleartext apenas
  para `127.0.0.1`/`localhost`.
- Assinatura de release: no CI, secrets `ANDROID_KEYSTORE_*` materializam
  `keystore.properties` temporário (`0600`); o workflow verifica `apksigner` e
  `jarsigner`. Localmente, crie o arquivo manualmente fora do Git. Ver `SIGNING.md`.

## 5. iOS/iPadOS (em macOS)

```bash
cd apps/korvetlia-suite-dashboard/desktop
tauri ios init --ci --skip-targets-install        # gera gen/apple (não versionado; CI recria)
tauri ios build --target aarch64-sim --debug --ci # simulador ARM64 (sem codesign de distribuição)
tauri ios build --target aarch64 --ci             # dispositivo: exige conta/time de assinatura
```

O `Info.ios.plist` em `desktop/src-tauri/` adiciona `NSAllowsLocalNetworking=true`,
mantém `NSAllowsArbitraryLoads=false` e define orientações iPhone/iPad. O workflow
mobile compila o dispositivo sem assinatura com `xcodebuild
CODE_SIGNING_ALLOWED=NO` e executa o app de simulador com `xcrun simctl` para
capturar screenshot/log. IPA/TestFlight/App Store exigem credenciais Apple.

## 6. Testes e CI

```bash
cd apps/korvetlia-suite-dashboard/src-tauri
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked                     # suíte completa (unitários + integração; ver TESTING.md)
cd .. && bash scripts/smoke.sh          # 45 verificações API + smoke visual opcional
```

- `.github/workflows/dashboard-ci.yml`: frontend + Rust (fmt/clippy/test) + smoke +
  auditoria de dependências (`cargo audit`, `pnpm audit --prod`).
- `.github/workflows/dashboard-desktop.yml`: 6 alvos desktop de validação,
  testes nativos Linux ARM64/Windows x64/macOS, smoke `.deb` Linux.
- `.github/workflows/dashboard-mobile.yml`: Android debug + APK/AAB release
  assinados (fail-closed) + emulador x86_64 API 35; iOS simulador/dispositivo sem
  assinatura.
- `.github/workflows/dashboard-release.yml`: pipeline comercial fail-closed por
  tag `v*` (assinatura Windows/macOS/Android/iOS, SBOM, manifesto do atualizador,
  GitHub Release e lojas); bloqueado enquanto faltarem segredos externos. Nenhum
  workflow comum publica release/tag/deploy; permissões `contents: read`.

## 7. Limpeza

Não versionar: `frontend/node_modules`, `frontend/dist`, `src-tauri/target`,
`desktop/src-tauri/target`, `desktop/src-tauri/gen/schemas`, `gen/android/app/build`,
`.gradle`, `.so` em `jniLibs`, bancos/backups/segredos. Versionar: `Cargo.lock` do
núcleo e do shell, `pnpm-lock.yaml`, `shared/*.json`, `gen/android` (sem build),
`Info.ios.plist`, workflows e documentação.
