# Auditoria Windows ARM64 — Bloqueio e Alternativas

## Evidência (runner `windows-11-arm`, run real)

```
Collecting kivy==2.3.2
  Downloading kivy-2.3.2.tar.gz (sdist — sem wheel win_arm64)
ERROR: Could not find a version that satisfies the requirement
  kivy_deps.gstreamer_dev~=0.3.3 (from versions: none)
ERROR: No matching distribution found for kivy_deps.gstreamer_dev
```

## Diagnóstico preciso

- **Python**: setup-python tem ARM64 Windows ✓ · **cryptography**:
  wheel `win_arm64` existe ✓ · **openpyxl**: puro ✓.
- **Kivy 2.3.2**: publica wheels `win_amd64` (e macOS universal2, Linux
  x86_64/aarch64) — **nenhum `win_arm64`** (verificado no PyPI).
- O build-from-source do Kivy no Windows exige a cadeia `kivy_deps`
  pré-compilada (SDL2, GStreamer dev, etc.), publicada somente para
  amd64. É essa cadeia — não o Python — que bloqueia.

## Uso real na Korvetlia

O aplicativo é um CRUD empresarial (canvas 2D, texto, tabelas). Não usa
vídeo/áudio/GStreamer em nenhuma funcionalidade — mas o **build** do
Kivy no Windows exige os pacotes kivy_deps independentemente do uso.

## Alternativas avaliadas

| Alternativa | Avaliação |
|---|---|
| Aguardar wheel win_arm64 do Kivy/kivy-deps | Caminho limpo; job já está na matriz e passará sozinho quando existir |
| Compilar SDL2+GStreamer+Kivy ARM64 da fonte | ✅ Viável (2026-12-16): SDL2/GLEW via vcpkg, GStreamer 1.28 ARM64 oficial, wheel `win_arm64` do Kivy; empacotamento final pendente de billing (ver `WINDOWS_ARM64.md`) |
| Patch do setup do Kivy p/ pular gstreamer | Frágil: SDL2 continua necessário p/ janela/input; alto risco de regressão |
| Declarar x64 emulado como suporte | ❌ Explicitamente proibido pela especificação (não é build nativo) |

## Decisão registrada (atualizada em 2026-12-16)

A alternativa "compilar da fonte" foi executada com sucesso parcial no
runner nativo: SDL2/GLEW via vcpkg, GStreamer 1.28 ARM64 oficial e wheel
`Kivy-2.3.2-cp312-win_arm64` gerado/instalado, com testes executados.
Detalhes, evidências e critérios em `WINDOWS_ARM64.md`.

A perna `windows-11-arm` permanece na matriz. Windows ARM64 **não** é
declarado suportado até: empacotamento final verde + exe inspecionado
(PE/COFF ARM64) + smoke executado. O billing do Actions no repositório
privado é o bloqueio externo atual.
