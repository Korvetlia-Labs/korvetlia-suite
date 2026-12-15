# Suporte ARM64 — Estado por Plataforma

## Linux ARM64 (AArch64)
- Runner nativo `ubuntu-24.04-arm`; Kivy 2.3.2 tem wheel
  `manylinux2014_aarch64` (PyPI, verificado); cryptography idem.
- Pacotes: DEB (`Architecture: arm64`), RPM (nfpm `arch: aarch64`),
  AppImage (linuxdeploy-aarch64). Testes + smoke `--check` no runner ARM.
- Raspberry Pi (SO 64-bit): mesmo artefato aarch64; validação em hardware
  físico não executada nesta etapa (runner nativo é a evidência).

## Windows ARM64
- Runner `windows-11-arm`; Python ARM64 (setup-python), cryptography tem
  wheel `win_arm64` (verificado no PyPI).
- **Bloqueio identificado**: Kivy 2.3.2 **não publica wheel `win_arm64`**
  no PyPI (somente `win_amd64`, `macosx universal2`, linux x86_64/aarch64 —
  verificado na lista de arquivos da versão). Build nativo dependeria de
  compilar Kivy+SDL2 da fonte para ARM64 (cadeia kivy-deps/SDL2 também
  sem binários ARM64 oficiais equivalentes). O job ARM64 do CI registra
  o resultado real; enquanto não houver wheel/compilação viável, o
  artefato ARM64 Windows **não** é declarado suportado — x64 roda sob
  emulação no Windows ARM, mas isso não conta como build nativo.

## macOS
- Apple Silicon (arm64): validado (`.app`/DMG em `macos-15`).
- Intel (x86_64): matriz com `macos-15-intel`; se o label não estiver
  disponível na conta, fica registrado como bloqueio de runner.
- Universal2: desejado via `lipo` dos dois `.app` quando ambas as pernas
  estiverem verdes; até lá, artefatos separados por arquitetura.

## Android
- `arm64-v8a` obrigatório presente no APK (verificação automática de
  ABIs no CI); `x86_64` incluído para o emulador. `armeabi-v7a` não
  incluído (custo/benefício; adicionar ao spec se houver demanda).
- Emulador x86_64 = **emulação**, não execução nativa ARM; a evidência
  ARM é o artefato + bibliotecas por ABI inspecionadas.

## iOS
- Device **arm64** + simulador **arm64** (runner Apple Silicon).
- Simulador x86_64 requer runner Intel (mesma ressalva do macOS).
- IPA assinado somente com certificados/provisioning (Secrets); sem
  eles, IPA **não-assinado** rotulado como tal.
