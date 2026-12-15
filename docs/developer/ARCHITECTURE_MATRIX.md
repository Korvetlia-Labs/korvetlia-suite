# Matriz de Arquiteturas — Korvetlia Suite (x86_64 + ARM64)

Suporte a `x86_64` e `ARM64` é requisito de distribuição. Compilação
cruzada ou emulação **não** contam como suporte nativo.

| Plataforma | x86_64 | ARM64 | Runner nativo | Artefato por arch |
|---|---|---|---|---|
| Linux | ✅ validado (Ubuntu, testes+smoke) | ✅ validado nativo `ubuntu-24.04-arm` (run verde) | ubuntu-24.04 / ubuntu-24.04-arm | `.deb`, `.rpm`, AppImage por arch |
| Windows | ✅ validado (EXE/portátil/Inno + smoke) | ❌ bloqueio comprovado: sem wheel Kivy win_arm64 (`kivy_deps.gstreamer_dev`) | windows-latest / windows-11-arm | EXE, ZIP portátil, instalador por arch |
| macOS | ✅ validado (`macos-15-intel`) | ✅ validado (macos-15 arm64, .app/DMG) | macos-15 / macos-15-intel | .app/.dmg por arch + **Universal2** (lipo verificado) |
| Android | ✅ x86_64 no APK (emulador) | 🔨 arm64-v8a no APK (build em conclusão; ABIs verificadas no CI) | Ubuntu + SDK/NDK | APK (fat arm64+x86_64), AAB |
| iOS | simulador x86_64 somente em runner Intel | 🔨 device+simulador arm64 (toolchain/build OK; conclusão bloqueada por billing) | macOS + Xcode | `.app` simulador, IPA não-assinado (sem certs) |

Legenda: ✅ evidência em run verde · 🔨 matriz implementada, aguarda/
confirma run. Detalhes e bloqueios: `ARM64_SUPPORT.md`.

Verificação de artefato por arch: `file`/`readelf` (Linux), PE/COFF
(Windows, via relatório do job), `lipo -info` (macOS/iOS), ABIs no APK
(`unzip -l lib/<abi>/` + badging) no job Android.
