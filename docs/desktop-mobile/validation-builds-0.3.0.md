# Builds de validação Tauri 2 — 0.3.0 (não assinados, não publicados)

Run GitHub Actions: `52606315205` (workflow `dashboard-desktop.yml`, commit `27dc016`), artifacts de validação com retenção de 14 dias. **Não é uma release comercial**: nenhum artefato foi assinado (Authenticode/Apple/Android/updater), instalado em ambiente real homologado ou publicado no GitHub Releases. Os 6 jobs concluíram com sucesso, incluindo macOS Intel (`macos-15-intel`).

| Plataforma | Arquitetura | Pacotes gerados (bundle Tauri) | Tamanho aproximado | Estado |
|---|---|---|---|---|
| Linux | x86_64 | `.deb`, `.rpm`, `.AppImage` | 8,7 MB / 8,7 MB / 86,8 MB | Compilado e empacotado (não assinado; instalação/execução GUI não testadas nesta máquina sem WebKitGTK/display) |
| Linux | ARM64 | `.deb`, `.rpm`, `.AppImage` | 8,4 MB / 8,4 MB / 84,5 MB | Compilado e empacotado em runner ARM64 nativo (não assinado) |
| Windows | x86_64 | NSIS `.exe`, `.msi` | 6,3 MB / 8,9 MB | Compilado e empacotado em runner Windows (não assinado) |
| Windows | ARM64 | NSIS `.exe` | 5,8 MB | Compilado e empacotado em runner Windows ARM64 (não assinado) |
| macOS | Apple Silicon (arm64) | `.dmg` | 10,4 MB | Compilado e empacotado em runner macOS ARM64 (sem codesign/notarização) |
| macOS | Intel (x86_64) | `.dmg` | 10,6 MB | Compilado e empacotado em runner macOS Intel (sem codesign/notarização) |

## SHA-256 dos artefatos de validação (run 52606315205)

```text
a252a0177f34a0718edcdfd51b4085c2f704c00fb98832018f559e3e0432e7b7  Korvetlia Suite_0.3.0_aarch64.AppImage (Linux ARM64)
15eb21bdd4a8ff4cb38acfbc277653f47ddca0ccd7647a658c68fda2b4f905f2  Korvetlia Suite_0.3.0_arm64.deb (Linux ARM64)
b8d4945f79821a1ee48ba976e9bb6fc30b0399e99f72ae832dff3490b4ef2ac7  Korvetlia Suite-0.3.0-1.aarch64.rpm (Linux ARM64)
aafc57bed0dffef8b2663aec3f8c1f473d4259d7c5fc940cb8c78b41dae41505  Korvetlia Suite_0.3.0_amd64.AppImage (Linux x86_64)
390686a5ae4d263e27e6a1d11c262a8c238bfc9417dabb940f268b6a81d72074  Korvetlia Suite_0.3.0_amd64.deb (Linux x86_64)
1b36520e1af7efe5151d04ce3568ec5d1e0d48f94821f0613b35e91ea6a47077  Korvetlia Suite-0.3.0-1.x86_64.rpm (Linux x86_64)
d282dbb8564246ea73e9f543074771dc5b92aef0adae72c79eafba4c22882ebb  Korvetlia Suite_0.3.0_aarch64.dmg (macOS ARM64)
a50ff1713ac151c928b9af352f5f130cdf5cc40ffac209532d2cd363dca9f882  Korvetlia Suite_0.3.0_x64.dmg (macOS Intel)
8fde21d57bd1be46f37bc766989c3fafa2cba119b9393366267fb263925057fb  Korvetlia Suite_0.3.0_arm64-setup.exe (Windows ARM64)
f39adb807b1bdd2a83582a58280dbb6422e68f38652fb5cc29eef3c14b9bdaf1  Korvetlia Suite_0.3.0_x64_en-US.msi (Windows x86_64)
16fa74f1c82657fd1b88a442e2582935be7a42d27a242ca65d88a0cfa7179752  Korvetlia Suite_0.3.0_x64-setup.exe (Windows x86_64)
```

## Verificações realizadas nos artefatos
- `dpkg-deb -I` no `.deb` x86_64: pacote `korvetlia-suite` 0.3.0, arquitetura `amd64`, dependências `libwebkit2gtk-4.1-0`, `libgtk-3-0`, descrição e binário `/usr/bin/korvetlia-suite-desktop` (ELF 64-bit x86-64, stripped); extração `dpkg-deb -x` validada.
- `file`: NSIS `.exe` reconhecido como instalador PE32/Nullsoft; `.dmg` reconhecido como imagem comprimida; `.deb` como pacote Debian 2.0.
- Testes Rust do runtime local executados no job Linux x86_64 antes do bundle (`cargo test --locked` nas suítes selecionadas).

## Pendências para release comercial
- Assinatura Authenticode (Windows), codesign + notarização Apple (macOS), keystore própria Android, chave Ed25519 do updater e manifesto assinado.
- Teste real de instalação/execução/atualização/desinstalação em cada SO/arquitetura (homologação); os builds aqui são **pacotes de validação não assinados**.
- Android (APK/AAB ARM64/ARMv7/x86_64) e iOS/iPadOS ARM64.
- Nova versão comercial em `05_VERSOES_COMERCIAIS/` + tag + GitHub Release somente após assinatura/homologação e autorização expressa.
