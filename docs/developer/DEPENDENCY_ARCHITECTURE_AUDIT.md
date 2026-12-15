# Auditoria de Dependências por Arquitetura (PyPI, verificado)

Método: lista de arquivos (wheels) das versões fixadas em
`requirements.txt` consultada no PyPI em 2026-12-15.

| Dependência (versão) | Linux x86_64 | Linux AArch64 | Windows x86_64 | Windows ARM64 | macOS (universal/arm64) | Android | iOS |
|---|---|---|---|---|---|---|---|
| Python 3.12 (setup-python/runners) | ✅ | ✅ | ✅ | ✅ (setup-python arm64) | ✅ universal2 wheels do CPython | via p4a recipe (3.14 default atual) | via kivy-ios recipe |
| Kivy 2.3.2 | ✅ wheel | ✅ wheel aarch64 | ✅ wheel win_amd64 | ❌ **sem wheel win_arm64** | ✅ universal2 | recipe p4a | recipe kivy-ios |
| cryptography 51.0.1 | ✅ | ✅ | ✅ | ✅ win_arm64 | ✅ arm64 (sem x86_64 listado p/ macOS nesta versão*) | recipe p4a | recipe kivy-ios |
| openpyxl 3.1.5 | ✅ puro | ✅ puro | ✅ puro | ✅ puro | ✅ puro | ✅ puro | ✅ puro |
| PyInstaller 6.22.3 (build tool) | ✅ | ✅ | ✅ | ⚠️ bootloader ARM64 Windows (a confirmar no runner) | ✅ | n/a (buildozer) | n/a (kivy-ios) |
| SQLite | sistema/stdlib | sistema/stdlib | stdlib | stdlib | stdlib | via p4a (extensão) | via kivy-ios |
| SDL2 (via Kivy) | wheel Kivy | wheel Kivy | wheel Kivy | ❌ (cadeia Kivy-deps amd64) | universal2 no wheel | recipe p4a | recipe kivy-ios |

\* cryptography macOS x86_64: wheels recentes publicam `macosx_TELEMETRY`...
verificar na versão exata ao ativar a perna Intel; se ausente, compilar
da fonte no runner Intel ou usar abi3 wheel universal correspondente.

## Decisões

- Linux/macOS/Android/iOS: wheels/receitas nativas existentes — matriz ativa.
- Windows ARM64: bloqueado por Kivy/SDL2 (não por Python/cryptography).
  Alternativas investigadas: sdist do Kivy no runner ARM64 (exige
  SDL2/deps ARM64 Windows — não disponíveis oficialmente na cadeia
  atual). Registrar aqui se/quando wheel win_arm64 surgir.
- Nenhuma dependência de arquitetura errada é instalada: pip resolve
  pela plataforma do runner; artefatos são inspecionados (`file`,
  badging/ABIs, `lipo`) antes de subir.
