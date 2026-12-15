# Builds e Plataformas — Matriz Real (2026-12-15)

> Compilar ≠ comprovar funcionamento. Só marcamos o que foi executado.

| Plataforma | Artefato alvo | Estado real nesta etapa |
|---|---|---|
| Linux (desktop) | Pacote/`python -m app.main` | **Validado**: app sobe, telas navegam, `--check` íntegro (SQLite ok, 78 entidades) |
| Windows | Instalador/portátil | Pendente: requer runner Windows + empacotamento (PyInstaller) e teste real |
| macOS | APP/DMG assinado/notarizado | Pendente: requer runner macOS, certificado Apple e notarização |
| Android | APK/AAB | Pendente: requer SDK/NDK + buildozer/p4a e teste em dispositivo/emulador |
| iOS | IPA | Pendente: requer Xcode, certificado/conta Apple e teste real |

## O que já está pronto para os builds

- Código-fonte único Kivy; domínio/serviços/persistência independentes da UI.
- `requirements.txt` fixando dependências (Kivy 2.3.2, openpyxl 3.1.5,
  cryptography 51.x).
- CI (`.github/workflows/ci.yml`): testes + geração de schema/planilha
  em runner Linux; jobs multiplataforma devem ser adicionados com
  runners/credenciais reais — não simulamos sucesso sem eles.

## Bloqueios externos necessários

- Windows/macOS: runners dedicados (ou máquinas próprias) + certificados.
- Android: SDK/NDK instalados no runner + dispositivo/emulador de teste.
- iOS: Mac com Xcode + conta/certificado Apple Developer.
- Assinatura/notarização exigem credenciais em **GitHub Secrets**
  (nunca no repositório nem embutidas em binários).

## Distribuição futura (pós-aprovação)

Binários aprovados poderão ser transferidos para releases do repositório
público do site por workflow com credencial de escopo mínimo (GitHub App
ou token de Secrets), **sem** publicar código-fonte privado e sem enviar
dados pessoais. O cliente nunca precisará de PAT do GitHub.
