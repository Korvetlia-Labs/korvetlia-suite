# Compatibilidade — o que foi verificado e o que permanece esperado (30/12/2026)

Este documento separa **evidência real** de **expectativa**. Nenhum item marcado
como não homologado deve ser anunciado como suportado comercialmente.

## 1. Ambientes de verificação efetivos

| Ambiente | O que foi realmente executado |
|---|---|
| Linux x86_64 (Ubuntu 24.04, CI e máquina local) | `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, suíte Rust completa, `pnpm build`, smoke API/UI em Chrome headless, exportação XLSX/ODS/PDF nativos (sem LibreOffice; ODS também reaberto no LibreOffice 26.2), backup criptografado, `cargo audit`/`pnpm audit`, `.deb` instalado/executado 25 s sob Xvfb com banco criado e removido (CI) |
| Linux ARM64 (runner `ubuntu-24.04-arm`) | Testes nativos Rust (`cargo test --locked`) aprovados em CI; build Tauri `.deb`/`.rpm`/`.AppImage` de validação (não assinado) |
| Windows x86_64 (runner `windows-2022`) | Testes nativos Rust (`cargo test --locked`) aprovados em CI; NSIS `.exe` e `.msi` compilados/empacotados (sem Authenticode); execução GUI real não homologada |
| Windows 11 ARM64 (runner `windows-11-arm`) | NSIS `.exe` compilado/empacotado (sem Authenticode); execução GUI real não homologada |
| macOS Apple Silicon (runner `macos-15`) | Build `.app`/`.dmg` de validação; testes nativos Rust em CI; codesign/notarização/Gatekeeper não executados |
| macOS Intel (runner `macos-15-intel`) | Build `.app`/`.dmg` de validação; testes nativos Rust em CI; codesign/notarização/Gatekeeper não executados |
| Android (Ubuntu + SDK 37/build-tools 37.0.0/NDK 29) | APK debug por ABI; **APK universal/por ABI e AAB de release assinados** com keystore de release via secrets e verificados por `apksigner`/`jarsigner`; execução em emulador x86_64 API 35 com evidências (ver `HOMOLOGATION.md`) |
| iOS/iPadOS (runner macOS + Xcode) | Build de simulador/dispositivo **sem assinatura** e execução em simulador quando disponível; dispositivo físico/TestFlight não executados |
| LibreOffice Calc 26.2 (Linux) + `calamine` | Homologação da planilha completa (139 abas) e do roundtrip de importação/exportação |
| Chrome/Chromium headless | Smoke visual desktop/mobile e fluxo de ativação/exportação em viewport 390×844 |

## 2. Sistemas e arquiteturas — estado individual

| Alvo | Versão mínima/referência | Estado | Observação |
|---|---|---|---|
| Windows 10 x86_64 | WebView2 Evergreen | Compilado/empacotado; testes Rust OK | Instalação, execução, atualização e desinstalação GUI não homologadas; sem Authenticode |
| Windows 11 x86_64 | WebView2 Evergreen | Compilado/empacotado; testes Rust OK | idem |
| Windows 11 ARM64 | WebView2 ARM64 | Compilado/empacotado | sem execução em dispositivo/VM; sem Authenticode |
| Linux x86_64 | Debian/Ubuntu/Mint/Fedora/openSUSE/Arch (WebKitGTK 4.1) | `.deb` instalado/executado headless em Ubuntu 24.04; `.rpm`/`.AppImage` gerados | outras distros não testadas; pacotes não assinados |
| Linux ARM64 | WebKitGTK 4.1 | Compilado/empacotado; testes Rust OK | não executado em VM/dispositivo ARM64 |
| macOS Intel x86_64 | macOS 11+ (referência runner macOS 15) | `.app`/`.dmg` compilados | sem codesign/notarização/Gatekeeper |
| macOS Apple Silicon | macOS 11+ | `.app`/`.dmg` compilados; testes Rust OK | sem codesign/notarização/Gatekeeper |
| Android | API 24+ (compilado/target 37) | APK universal/por ABI + AAB **assinados** quando secrets presentes; emulador API 35 executado | sem conta Google Play; ARMv7/ARM64 físicos não testados |
| iOS/iPadOS | iOS 15+ | build sem assinatura em CI | IPA/Archive assinado, dispositivo físico e App Store bloqueados |

## 3. Formatos e idioma

- Interface em **pt-BR**, moeda **BRL**, datas exibidas `DD/MM/AAAA` (entrada
  `AAAA-MM-DD`), armazenamento ISO.
- XLSX: OOXML nativo com 139 abas, fórmulas, gráficos, validações e estilos;
  desktop e mobile.
- ODS: OpenDocument nativo gerado no aparelho a partir do template embutido
  (injeção em `content.xml`), **sem LibreOffice**, desktop e mobile; preserva
  fórmulas/gráficos/validações do template.
- PDF do workbook completo: nativo em Rust (**sem LibreOffice**), desktop e
  mobile; contém rótulos/dados por aba; fórmulas/gráficos não são recalculados
  nele. Relatórios PDF (vendas, financeiro, estoque, clientes, DRE) trazem
  indicadores calculados.
- CSV: UTF-8 com BOM e separador `;`; 57 modelos por entidade. JSON para
  intercâmbio e exportação total.

## 4. Compatibilidade de planilha

- **Homologado:** LibreOffice Calc 26.2 (Linux) abrindo/convertendo o ODS e
  `calamine` lendo XLSX/ODS na importação; estrutura de 139 abas, 25 gráficos e
  mapeamento 58/58 entidades.
- **Não homologado:** Excel Desktop (Windows/macOS), OnlyOffice, WPS, Google
  Sheets, Excel Mobile, Numbers e visualizadores mobile; arquivos grandes em
  aparelhos de baixa memória; macros (o template não depende de macros).
- A planilha exportada é proprietária, funciona offline e não exige segunda
  ativação.

## 5. Dados, migrações e backup

- Banco SQLite criado/migrado automaticamente (**6 migrações**); restauração de
  backup aplica migrações pendentes e valida `integrity_check`.
- Backup formato `korvetlia-backup`: v1 sem senha (ZIP + manifesto/SHA-256) e
  v2 com criptografia opcional **Argon2id + XChaCha20-Poly1305** (senha não
  armazenada; perda da senha = backup irrecuperável).
- Manifesto de atualização `korvetlia-update-manifest` v1.
- **Criptografia em repouso do SQLite ativo:** não implementada (texto claro no
  sandbox/permissões do SO); decisão e riscos em `SECURITY.md`.

## 6. Limites conhecidos de mobile

- Servidor local em loopback (`127.0.0.1`), sem acesso pela rede local nem sync
  entre dispositivos.
- Sem folha de compartilhamento dedicada; salvar via seletor nativo do sistema.
- Atualizações somente pelas lojas oficiais; sem sideload automático.
- Identidade de dispositivo por instalação (reinstalação gera novo ID; o mesmo
  serial do titular continua válido sem novo pagamento).

## 7. Atualização 31/12/2026 — distribuição independente homologada até onde o CI permite

- **Política:** certificados comerciais pagos não são requisitos universais; a release oficial `v0.5.0` inclui assinatura Ed25519 própria (`<arquivo>.sig`) + `SHA256SUMS.txt` para todos os artefatos, além de APK/AAB Android assinados com release keystore. Authenticode, Developer ID/notarização, provisioning iOS e lojas Google Play/App Store Connect permanecem opcionais/comerciais.
- **Linux x86_64 e ARM64:** `.deb`, `.rpm` e `.AppImage` gerados em runs nativos; `.deb` instalado/executado headless/removido e `.AppImage` executado (criando banco SQLite) nos dois runners; `.rpm` validado por listagem. Outras distros/GUI completa não homologadas.
- **Windows x86_64 (NSIS/MSI) e ARM64 (NSIS):** compilados/validados PE/OLE sem Authenticode (SmartScreen pode alertar); instalação/execução GUI/desinstalação e teste de dispositivo físico não homologados.
- **macOS Intel e Apple Silicon:** DMG criados; binário `x86_64`/`arm64` conferido por `lipo`; assinatura ad-hoc validada com `codesign --verify --deep --strict`; DMG montado em somente leitura com bundle `.app` verificado. Gatekeeper/notarização/Developer ID e execução GUI em dispositivo real não homologados (Gatekeeper exibirá aviso e o usuário deve permitir a abertura).
- **Android API 24+ (4 ABIs):** APK universal, APKs por ABI e AAB assinados com release keystore e verificados; emulador x86_64 API 35 validou instalação limpa, launch, health/versão 0.4.0, migrações 1–6, reinstalação `adb install -r` preservando `firstInstallTime`, nova execução e desinstalação completa. Dispositivo físico/tablet, ARMv7/ARM64 físicos e Google Play não homologados.
- **iOS/iPadOS 15+:** app compilado e executado no simulador ARM64 (iPhone 17 Pro, iOS 26.2) com screenshot/log em CI; IPA instalável em dispositivo, provisioning, TestFlight e App Store dependem de conta Apple Developer externa e não existem nesta release (ver `IOS-STATUS.txt`).
- **Atualizador:** fluxo check/download/apply/rollback validado por testes locais; aplicação por AppImage, NSIS `/S` e DMG implementada; feed HTTPS aponta para o `update-manifest.json` assinado da GitHub Release; homologação em máquinas físicas Windows/macOS com instaladores reais permanece pendente.
- **Website:** atualizado somente com links/hashes reais da release publicada; `check_site.py` sem falhas.

## 8. Atualização 31/12/2026 — release 0.4.1 e IPA iOS não assinado

- **iOS/iPadOS 15+ (ARM64):** a release `v0.5.0` inclui `korvetlia-suite-0.4.1-ios-arm64-unsigned.ipa` (build `tauri ios build --target aarch64 --no-sign`), com bundle `com.korvetlia.suite` versão `0.4.1` e sem `_CodeSignature`. **Não instala diretamente** em iPhone/iPad: requer assinatura com conta Apple Developer/certificado/provisioning (Xcode ou ferramenta de sideload). App executado no simulador ARM64 (iOS 26.2) em CI; App Store/TestFlight dependem de conta Apple Developer e App Store Connect.
- **Ativação (0.6.0):** Dashboard aceita **KVS2/KVA/KRL** assinados pela chave `key_995abcc12b90699f` (ACTIVE), rejeita `key_e4b04fd4247805e9` (REVOKED) e aceita `key_3214d5173b4664b9` e `key_0d4fd685edbeda4f` (RETIRED) apenas para verificação histórica. KVS1 é rejeitado (`LEGACY_FORMAT`). O keyring embutido é idêntico ao exportado pelo License Manager 1.2.0; a privada fica somente no banco operacional do LM.
- **Demais plataformas:** mesmos formatos e evidências da 0.4.0, recompilados/verificados na versão 0.4.1 (Linux x64/ARM64, Windows x64/ARM64, macOS Intel/ARM64, Android APK/AAB assinados + emulador API 35).
- **Limites mantidos:** homologação em máquinas/dispositivos físicos, assinatura comercial Authenticode/notarização, IPA iOS assinado e lojas Google Play/App Store permanecem externos; IPA não assinado é ofertado com rotulagem explícita e não é instalável diretamente.
