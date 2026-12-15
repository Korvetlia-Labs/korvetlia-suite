# Matriz de Arquiteturas — Korvetlia Suite (x86_64 + ARM64)

Suporte a `x86_64` e `ARM64` é requisito de distribuição. Compilação
cruzada ou emulação **não** contam como suporte nativo.

| Plataforma | x86_64 | ARM64 | Runner nativo | Artefato por arch |
|---|---|---|---|---|
| Linux | ✅ validado (Ubuntu, testes+smoke) | 🔨 nativo `ubuntu-24.04-arm` (matriz) | ubuntu-24.04 / ubuntu-24.04-arm | `.deb`, `.rpm`, AppImage por arch |
| Windows | ✅ validado (EXE/portátil/Inno + smoke) | 🔨 `windows-11-arm` (bloqueio provável: Kivy sem wheel win_arm64 — ver ARM64_SUPPORT) | windows-latest / windows-11-arm | EXE, ZIP portátil, instalador por arch |
| macOS | 🔨 `macos-15-intel` (matriz); universal2 = lipo dos dois | ✅ validado (macos-15 arm64, .app/DMG) | macos-15 / macos-15-intel | .app/.dmg por arch; universal2 quando ambos verdes |
| Android | ✅ x86_64 no APK (emulador) | ✅ arm64-v8a obrigatório no APK (verificação de ABIs no CI) | Ubuntu + SDK/NDK | APK (fat arm64+x86_64), AAB |
| iOS | simulador x86_64 somente em runner Intel | ✅ device arm64 + simulador arm64 (Apple Silicon) | macOS + Xcode | `.app` simulador, IPA não-assinado (sem certs) |

Legenda: ✅ evidência em run verde · 🔨 matriz implementada, aguarda/
confirma run. Detalhes e bloqueios: `ARM64_SUPPORT.md`.

Verificação de artefato por arch: `file`/`readelf` (Linux), PE/COFF
(Windows, via relatório do job), `lipo -info` (macOS/iOS), ABIs no APK
(`unzip -l lib/<abi>/` + badging) no job Android.
