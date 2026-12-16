# Windows ARM64 — investigação de compatibilidade

Atualizado em 2026-12-16. Nada aqui declara suporte concluído: o estado do
requisito R67 continua **IP** (em progresso) até um build completo no runner
ARM64 ser validado.

## Situação upstream

| Componente | Estado | Fonte |
|---|---|---|
| Kivy 2.3.2 | **Sem wheels `win_arm64`** (PyPI publica apenas win_amd64) e sem suporte oficial a Windows ARM64 | PyPI JSON de `kivy`, `kivy_deps.*` |
| kivy_deps.sdl2/glew/gstreamer/angle | Somente wheels `win_amd64` | PyPI JSON |
| SDL2 2.32.10 (pacote VC oficial) | Contém apenas `lib/x64` e `lib/x86` | ZIP oficial de libsdl.org |
| GStreamer | **A partir do 1.28 (jan/2026) o Cerbero suporta Windows ARM64**; existe instalador MSVC ARM64 oficial | gstreamer.freedesktop.org/data/pkg/windows/1.28.0/msvc/ |
| PyInstaller 6.22.3 | Publica `py3-none-win_arm64` | PyPI JSON |
| Python 3.12 ARM64 | Disponível no runner `windows-11-arm` | actions/runner-images |

## Estratégia implementada

- `packaging/windows/setup_arm64.ps1`:
  - SDL2, SDL2_ttf, SDL2_image, SDL2_mixer e GLEW compilados para
    `arm64-windows` via vcpkg;
  - GStreamer MSVC ARM64 **oficial 1.28.0** instalado, com SHA256 conferido
    (`99c41b2a4db08730cf17d89f17fed8eddb81e5da569285c83e00266a1f1b9357`);
  - Kivy 2.3.2 compilado do sdist oficial (pyproject sem as linhas
    `kivy_deps`, pois as dependências nativas ARM64 são fornecidas pelo
    próprio script), gerando `Kivy-2.3.2-cp312-cp312-win_arm64.whl`;
  - instalação dos providers de texto/imagem/áudio do SDL2 e do GStreamer,
    sem remover funcionalidade de mídia.
- `packaging/pyinstaller_hooks_arm64/hook-kivy.py`: coleta os plugins
  `gst*.dll` (o hook oficial do Kivy procura `libgst*`, nome usado fora do
  Windows) e suas dependências para o PyInstaller.
- `.github/workflows/build-windows.yml`: job `Windows arm64` no runner
  `windows-11-arm`, com cache das dependências nativas; o x64 continua
  intacto no runner `windows-latest`.
- `packaging/windows/korvetlia.iss`: `ArchitecturesAllowed`/
  `ArchitecturesInstallIn64BitMode` parametrizados (`x64compatible` ou
  `arm64`) para o Inno Setup 6.7.

## Evidências já obtidas (run 49895839790 @2c512dd)

No runner `windows-11-arm` real:

- vcpkg compilou a pilha SDL2/GLEW para ARM64;
- GStreamer 1.28.0 ARM64 instalado; `GStreamer .pc disponivel: True`;
- wheel gerado: `Kivy-2.3.2-cp312-cp312-win_arm64.whl`;
- verificação: `kivy 2.3.2 python ARM64`;
- `ruff` limpo; testes executados no ARM64: **87 passed, 2 skipped,
  1 failed** (o teste exigia modo POSIX 0600; no Windows o `chmod` não
  altera `st_mode` — teste corrigido para checar isso só em POSIX).

O passo de PyInstaller falhou porque o hook do Kivy passava arquivos
`gst*.dll`/não-PE ao `pefile` ("DOS Header magic not found"); o hook
adicional acima corrige a coleta.

## Bloqueio atual (externo)

O GitHub Actions recusou novos jobs no repositório privado:

> "The job was not started because recent account payments have failed or
> your spending limit needs to be increased."

O site público continua publicando normalmente (minutos públicos são
gratuitos); o Suite é privado e consome minutos pagos. É uma ação do
proprietário (billing/limite de gastos), não um problema de código.

## Critérios para liberar o suporte

1. Billing do Actions ativo para o repositório privado.
2. Rodar `build-windows.yml` no runner ARM64 com o hook corrigido.
3. Validar: PyInstaller onedir, smoke do `.exe`, ZIP portátil e instalador
   Inno ARM64.
4. Só então atualizar R67 e a documentação pública de plataformas.

## Alternativas descartadas

- Wheels experimentais de terceiros (`cgohlke/win_arm64-wheels`): bundle
  único de 370 MB, sem garantia de procedência por wheel nem de licenças
  dos binários embutidos.
- Usar binários x64 como se fossem ARM64: proibido (e não funcionaria de
  forma nativa).
- Remover mídia/GStreamer para compilar: proibido; a cobertura de mídia é
  preservada.
