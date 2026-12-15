# Validação de Build iOS — Estado e Próximos Passos

Runner: macOS 15 (Apple Silicon) + Xcode 16.4 + kivy-ios 2025.5.17.
Toolchain: `toolchain build python3 kivy` (device arm64 + simulador arm64),
projeto via `toolchain create KorvetliaSuite <staging>`.

## Comprovado em runs reais

- Toolchain compilada (device + simulador) e cacheada entre runs.
- Projeto Xcode criado (`korvetliasuite-ios/`, nome em minúsculas).
- Build para simulador **succeeded** (produto gerado; falhas de smoke
  eram de localização/scheme, não de compilação).
- Correções aplicadas: scheme descoberto dinamicamente via
  `xcodebuild -list` (o scheme real é minúsculo), `pipefail` nos
  `xcodebuild` (o `tee` mascarava falhas), busca do `.app`
  case-insensitive em DerivedData.

## Pendente

1. Billing do Actions regularizado pelo proprietário
   (runs novos estão sendo recusados antes de iniciar).
2. Smoke completo no simulador Apple Silicon: boot, install, launch,
   processo vivo (script pronto no workflow).
3. Archive de dispositivo não-assinado → IPA unsigned; IPA assinado
   somente com `IOS_CERT_P12_BASE64` + `IOS_TEAM_ID` + provisioning
   (ver `CI_SECRETS.md`).
4. Keychain real (SecItem via ctypes): lógica testada com backend falso;
   exercício no simulador pela tela de licenciamento ainda não
   automatizado — não declarar validação completa até ocorrer.
