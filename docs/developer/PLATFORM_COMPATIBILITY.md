# Compatibilidade de Plataformas (resumo)

Fonte da verdade executável: runs do GitHub Actions (artefatos + relatórios).
Este quadro resume; detalhes em `ARCHITECTURE_MATRIX.md`/`ARM64_SUPPORT.md`/
`CI_BUILD_MATRIX.md` e evidências em `docs/TEST_EVIDENCE.md`.

| Plataforma | Build | Testes nativos | Smoke | Assinatura |
|---|---|---|---|---|
| Linux x86_64 | ✅ DEB/RPM/AppImage validados em runs verdes | ✅ suíte completa | ✅ binário + AppImage `--check` | n/a (pacotes abertos) |
| Linux AArch64 | 🔨 matriz `ubuntu-24.04-arm` | 🔨 mesmo job | 🔨 smoke no runner ARM | n/a |
| Windows x86_64 | ✅ portátil + Inno validados | ✅ suíte no windows-latest | ✅ exe `--check` | opcional (Secrets) |
| Windows ARM64 | 🔨 tentativa nativa; bloqueio Kivy (sem wheel win_arm64) | conforme job | conforme job | opcional |
| macOS ARM64 | ✅ .app/DMG validados | ✅ suíte no macos-15 | ✅ binário do .app `--check` | opcional (Secrets) |
| macOS Intel | 🔨 matriz `macos-15-intel` | 🔨 mesmo job | 🔨 | opcional |
| Android | 🔨 APK/AAB em iteração (cadeia p4a) | host ✅; emulador: inicialização | emulador x86_64 (emulação) | efêmera CI / Secrets |
| iOS | 🔨 toolchain longa; simulador arm64 + IPA não-assinado | host ✅; simulador via simctl | simulador Apple Silicon | somente com certs+perfil |

Não declaramos suporte sem run verde correspondente naquela
plataforma/arquitetura.
