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
- **Bloqueio identificado e comprovado no runner** (`windows-11-arm`):
  o pip cai para o sdist do Kivy e falha em
  `kivy_deps.gstreamer_dev~=0.3.3` — **nenhuma distribuição para
  win_arm64** (a cadeia kivy-deps publica somente amd64). Compilar
  Kivy+SDL2+gstreamer da fonte para ARM64 é trabalho de pesquisa próprio
  (fora do escopo viável agora). O job ARM64 permanece na matriz como
  evidência contínua do bloqueio: passará automaticamente quando wheels
  win_arm64 existirem. Até lá, Windows ARM64 **não** é declarado
  suportado — o executável x64 roda sob emulação, o que não conta como
  build nativo.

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
