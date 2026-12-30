# Android, iOS e iPadOS — Korvetlia Suite Dashboard 0.3.0

Atualizado em 30/12/2026. O aplicativo mobile é um app **Tauri 2 nativo** que
reutiliza o mesmo núcleo Rust/SQLite e a mesma UI React do desktop, com adaptações
de ciclo de vida, armazenamento, seletores de arquivo e apresentação para toque.
Ele não é uma página desktop redimensionada nem um PWA.

## 1. Arquitetura mobile

- **Código compartilhado:** `desktop/src-tauri/src/lib.rs` compila a lib
  `korvetlia_suite_desktop_lib` como `cdylib` (Android), `staticlib` (iOS) e `rlib`;
  `#[cfg_attr(mobile, tauri::mobile_entry_point)]` usa a mesma função `run()` do
  desktop. O banco, regras de negócio, planilha, relatórios, licença e backup são
  exatamente os mesmos (`korvetlia-dashboard`).
- **Servidor local:** em mobile o servidor `tiny_http` sobe em `127.0.0.1:0`
  (porta efêmera) e a WebView carrega `http://127.0.0.1:<porta>`. O tráfego não
  sai do aparelho; o token de sessão é injetado no HTML e exigido em `/api`.
  - Android: `network_security_config.xml` permite cleartext somente para
    `127.0.0.1`/`localhost`; `allowBackup=false`; sem permissão de armazenamento
    externo; `INTERNET` é usada apenas para o socket loopback.
  - iOS: `NSAllowsArbitraryLoads=false`, `NSAllowsLocalNetworking=true`; orientações
    retrato/paisagem para iPhone e iPad.
- **Dados:** `app.path().app_data_dir()` (sandbox privado do app). SQLite em WAL,
  migrações automáticas na abertura, `0600` para banco/licença/identidade.
- **Ciclo de vida:** suspensão em segundo plano é tratada pelo SO; ao retomar, a
  WebView continua no mesmo servidor local; se o processo for encerrado, o próximo
  início recria servidor/token/janela e reabre o banco persistido. Não há serviço
  em segundo plano contínuo, sync automática ou telemetria.
- **Arquivos nativos:** `@tauri-apps/plugin-dialog` + `@tauri-apps/plugin-fs`
  (Rust `tauri-plugin-dialog`/`tauri-plugin-fs`). Exportações/backups/relatórios
  usam o diálogo "Salvar como" do sistema e escrevem no destino escolhido
  (content URI do Android SAF / `file://` do iOS). A importação de planilha usa o
  seletor nativo de documentos e lê os bytes pelo plugin FS.
- **Compartilhamento:** não há folha de compartilhamento (Share Sheet) dedicada;
  o arquivo é salvo no destino escolhido no seletor do sistema, de onde pode ser
  compartilhado pelos apps do aparelho. Limitação registrada em `PARITY_GAPS.md`.
- **Atualizações:** Android/iOS são atualizados exclusivamente pelas lojas
  oficiais (Google Play/App Store); o atualizador interno recusa aplicar
  atualização em mobile e não substitui APK/IPA. Dados e licença permanecem no
  sandbox durante atualizações da loja.

## 2. Licenciamento UOL em mobile

- O serial KVS1 é verificado offline com a chave pública Ed25519 de produção
  (`key_3b2af21d4909fc85`); nenhuma chave privada está no app. **Regra fundamental:**
  uma compra = uma licença = um único serial do titular, válido em todos os
  dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem
  limite quantitativo e sem serial/pagamento por plataforma ou dispositivo; a
  licença é individual e não pode ser compartilhada, revendida ou sublicenciada.
  Novas licenças usam `device_fingerprint="*"` e
  `fingerprint_algorithm="uol-any-device-v1"`; o Computer ID local não bloqueia a
  ativação.
- **Identidade do dispositivo:** `fingerprint::install_fingerprint_in` gera um
  identificador aleatório de 128 bits na primeira execução, persiste em
  `device_identity.json` (`0600`) no diretório privado do app (plataforma
  `android` ou `ios`) e aplica o algoritmo `uol-hw-v1`. Não usa IMEI, MAC,
  Android ID, IDFA ou IDFV.
- **Reinstalação/limpeza de dados:** gera novo dispositivo (novo código de 64
  hex); a recuperação/transferência é feita pelo suporte via License Manager
  privado, como no desktop.
- **Armazenamento:** `activation.json` fica no sandbox privado do app (`0600`) e
  contém o serial e os dados públicos da licença (não há segredo/chave privada).
  O armazenamento é protegido pelo sandbox do SO (Android app sandbox / iOS Data
  Protection); não foi integrado Android Keystore/Keychain dedicado nesta versão
  (decisão documentada em `SECURITY.md`; o serial é um documento assinado, não uma
  credencial secreta).

## 3. Funcionalidades e adaptação de UI

- **Paridade funcional:** todas as 56 entidades, 15 módulos, 45 calculadoras,
  templates/kits/execuções, dashboards, 5 relatórios/DRE, 55 modelos CSV, backup/
  restauração, importação/exportação XLSX, licença, auditoria e configurações usam
  o mesmo backend e estão disponíveis na UI responsiva.
- **Layout mobile:** em ≤900 px a sidebar vira drawer e há barra inferior fixa;
  em ≤640 px grids/formulários viram uma coluna, modais viram painéis inferiores e
  tabelas rolam dentro do card. Foram adicionados para toque: alvos mínimos de
  44 px, campos com 16 px (evita zoom no iOS), `safe-area-inset` no topo/base/
  laterais, rolagem inercial de tabelas e ajuste para paisagem com pouca altura.
- **Teclado virtual:** campos e modais rolam dentro da área visível
  (`max-height: 88dvh`); entradas usam tipos adequados (`inputMode`, `type=date`,
  `select`) do formulário schema-driven.
- **Planilhas/PDF no aparelho:** o XLSX nativo (139 abas, fórmulas/gráficos) é o
  formato completo em mobile e pode ser salvo/compartilhado pelo seletor do
  sistema. ODS e PDF do workbook completo dependem de LibreOffice (`soffice`) e
  ficam desabilitados na UI mobile com orientação para usar XLSX ou desktop;
  relatórios gerenciais em PDF/CSV são gerados nativamente em Rust e funcionam no
  aparelho. Importação XLSX/ODS lê o arquivo com `calamine` (não exige LibreOffice).
- **Acessibilidade:** labels/ARIA, foco visível, contraste e tamanhos de toque
  foram aplicados; auditoria WCAG completa com leitor de tela em dispositivo real
  permanece pendente.

## 4. Builds e validação

- **Android:** `apps/korvetlia-suite-dashboard/desktop/src-tauri/gen/android` é o
  projeto Android gerado por `tauri android init`; o build usa SDK 37/build-tools
  37.0.0, NDK 29.0.14206865 e Rust targets `aarch64-linux-android`,
  `armv7-linux-androideabi`, `x86_64-linux-android` e `i686-linux-android`.
  O workflow `.github/workflows/dashboard-mobile.yml` gera APKs debug por ABI
  (debug keystore do runner), APK universal release **não assinado** e AAB
  universal release **não assinado**, e executa smoke em emulador x86_64 API 35.
- **iOS/iPadOS:** o workflow gera o projeto com `tauri ios init --ci` em runner
  macOS, compila alvos ARM64 (simulador e dispositivo) e tenta executar no
  simulador com coleta de screenshot/log; saída sem codesign/provisioning.
- **Evidências reais, hashes e limitações:** ver `HOMOLOGATION.md` e
  `validation-builds-0.3.0.md`. **Nenhum APK/AAB/IPA assinado comercialmente ou
  publicado em loja**; testes em dispositivo físico, tablet, Play Store e App
  Store permanecem bloqueados por credenciais/contas e ambiente físico.

## 5. Como compilar localmente (Android)

```bash
# Requisitos: JDK 17, Android SDK (platforms;android-37.0, build-tools;37.0.0),
# NDK 29.0.14206865, Rust targets Android, Node 22 + pnpm 9 + @tauri-apps/cli@^2
export JAVA_HOME=/caminho/jdk17
export ANDROID_HOME=/caminho/android-sdk
export NDK_HOME=$ANDROID_HOME/ndk/29.0.14206865
cd apps/korvetlia-suite-dashboard
(cd frontend && pnpm install --frozen-lockfile && pnpm build)
cd desktop
tauri android build --debug --apk --target x86_64 --ci     # APK instalável de validação
tauri android build --apk --aab --ci                      # release NÃO ASSINADO
# assinatura comercial: ver docs/desktop-mobile/SIGNING.md
```
