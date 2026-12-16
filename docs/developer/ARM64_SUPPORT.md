# Suporte ARM64 — Estado por Plataforma

## Linux ARM64 (AArch64)
- Runner nativo `ubuntu-24.04-arm`; Kivy 2.3.2 tem wheel
  `manylinux2014_aarch64` (PyPI, verificado); cryptography idem.
- Pacotes: DEB (`Architecture: arm64`), RPM (nfpm `arch: aarch64`),
  AppImage (linuxdeploy-aarch64). Testes + smoke `--check` no runner ARM.
- Raspberry Pi (SO 64-bit): mesmo artefato aarch64; validação em hardware
  físico não executada nesta etapa (runner nativo é a evidência).

## Windows ARM64
- Runner `windows-11-arm`; Python ARM64 (setup-python); PyInstaller tem
  wheel `win_arm64`; cryptography também.
- **Atualização 2026-12-16** (detalhes em `WINDOWS_ARM64.md`): o binário
  oficial do GStreamer 1.28 passou a existir para ARM64; SDL2/SDL2_ttf/
  SDL2_image/SDL2_mixer/GLEW foram compilados para `arm64-windows` via
  vcpkg; o Kivy 2.3.2 compilou do sdist oficial gerando
  `Kivy-2.3.2-cp312-win_arm64.whl`. No runner nativo, os testes de domínio
  executaram (`87 passed, 2 skipped, 1 failed`; a falha era um assert
  POSIX 0600 e foi corrigida).
- **Pendente**: empacotamento final (PyInstaller, smoke do executável,
  ZIP portátil, instalador Inno ARM64), bloqueado pelo billing do Actions
  no repositório privado.
- Windows ARM64 **não** é declarado suportado até essa validação completa.
  O executável x64 sob emulação não conta como build nativo.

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
