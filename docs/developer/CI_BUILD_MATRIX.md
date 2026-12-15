# Matriz de Builds CI/CD — Korvetlia Suite

Workflows em `.github/workflows/` (Actions fixadas por SHA, permissões
mínimas `contents: read`, sem releases automáticas):

| Workflow | Runner(s) | Gatilhos | Artefatos (privados, 30 dias) |
|---|---|---|---|
| `ci.yml` | ubuntu-24.04 | push/PR/dispatch | planilha XLSX/ODS, SBOM SPDX, checksums |
| `build-linux.yml` | ubuntu-24.04 + ubuntu-24.04-arm (matriz, fail-fast: false) | push (paths)/PR/dispatch/call | `korvetlia-suite-<v>-linux-<arch>.deb/.rpm/.AppImage`, SHA256SUMS, relatório (file do binário) |
| `build-windows.yml` | windows-latest + windows-11-arm (matriz) | idem | EXE onedir (ZIP portátil), instalador Inno (se ISCC presente), checksums, relatório |
| `build-macos.yml` | macos-15 + macos-15-intel (matriz) | idem | `.app` empacotado em DMG por arch, checksums, relatório |
| `build-android.yml` | ubuntu-24.04 + JDK17/SDK/NDK(p4a) | idem | APK debug (arm64-v8a+x86_64), AAB release (keystore efêmera de CI ou Secrets), relatório; smoke em emulador |
| `build-ios.yml` | macos-15 + Xcode + kivy-ios | idem | simulator `.app` (zip), IPA **não-assinado**, relatório; smoke via simctl |
| `build-matrix.yml` | — (orquestrador) | dispatch manual | chama os 5 reutilizáveis (`workflow_call`, secrets: inherit) |

Cada job roda: lint (ruff) quando aplicável → testes no runner nativo →
build → smoke (`--check`/emulador/simulador) → inspeção de arquitetura →
checksums SHA-256 + `build-report.txt` (runner, versões, assinatura) →
upload como **artifact privado** do workflow.

Falha em uma perna da matriz não cancela as demais (`fail-fast: false`
e jobs independentes). Nenhum `continue-on-error` genérico: falhas são
falhas, com log preservado.

## Execução manual

```bash
gh workflow run build-matrix.yml            # todas as plataformas
gh workflow run build-linux.yml             # uma específica
gh run list --workflow "Build Linux (AppImage/DEB/RPM)"
```

## Assinatura (opcional, separada do build)

Sem Secrets, os artefatos saem **não-assinados e rotulados**. Ver
`CI_SECRETS.md` para os nomes exatos e o procedimento por plataforma.
