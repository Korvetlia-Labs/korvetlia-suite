# Arquitetura desktop e mobile — Korvetlia Suite Dashboard 0.4.0

Atualizado em 30/12/2026 após integração do shell Tauri 2 desktop/mobile, identidade
móvel, plugins nativos de arquivo, atualizador completo e workflows multiplataforma.

## 1. Visão geral

O Korvetlia Suite Dashboard é um aplicativo **local-first** com um único núcleo de
negócio em Rust (`apps/korvetlia-suite-dashboard/src-tauri/`, crate
`korvetlia-suite-dashboard` / lib `korvetlia_dashboard`) usado por todas as
plataformas. Não há servidor remoto, telemetria, conta em nuvem ou sincronização
automática.

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  Shell Tauri 2 (desktop e mobile) — desktop/src-tauri/                       │
│  ┌──────────────────────────────┐      ┌──────────────────────────────────┐  │
│  │ WebView nativa               │      │ janela "main"                    │  │
│  │  React 18/TS/Vite (dist      │◀────▶│ WebviewUrl::External(            │  │
│  │  embutido no binário Rust)   │ HTTP │  http://127.0.0.1:<porta>)       │  │
│  │  + plugins Tauri dialog/fs   │      │  (porta efêmera, só loopback)    │  │
│  └──────────────┬───────────────┘      └──────────────┬───────────────────┘  │
│                 │ IPC seguro (salvar/abrir arquivo)   │                      │
│                 ▼                                     ▼                      │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │ Servidor HTTP local (tiny_http, 127.0.0.1:0) + token de sessão          │  │
│  │  server::route (API JSON, CSP, limites de corpo, Host/Origin locais)    │  │
│  │  static_assets (UI embutida via include_dir!)                           │  │
│  └───────────────────────────────┬────────────────────────────────────────┘  │
│                                  ▼                                           │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │ Núcleo Rust compartilhado (src-tauri/)                                  │  │
│  │  SQLite (rusqlite bundled, WAL, migrations) · entities/domain           │  │
│  │  workbook (XLSX/ODS/PDF + import) · reports (JSON/CSV/PDF/DRE)          │  │
│  │  backup (VACUUM INTO + ZIP + SHA-256 + criptografia opcional) · serial/UOL Ed25519              │  │
│  │  fingerprint uol-hw-v1 · updater Ed25519/keyring próprio · calc/library  │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 1.1 Desktop

- O shell `desktop/src-tauri` (Tauri 2.13) abre o banco no diretório de dados do
  aplicativo (`app_data_dir` ou `XDG_DATA_HOME`/`HOME` no Linux; `KORVETLIA_DATA_DIR`
  para testes/homologação), sobe o servidor em `127.0.0.1:0`, gera token de sessão
  por processo e abre a janela `main` em `http://127.0.0.1:<porta>`.
- O frontend usa a mesma origem para `/api`; o token é injetado no HTML
  (`<meta name="korvetlia-token">`) e também aceito por cookie `kv_session`
  (`HttpOnly`, `SameSite=Strict`). Requisições sem token retornam 401; `Host` e
  `Origin` não locais retornam 403.
- Downloads/exportações usam os plugins oficiais `tauri-plugin-dialog` +
  `tauri-plugin-fs` quando há runtime Tauri (diálogo "Salvar como" nativo); no
  navegador (runtime local standalone) usam download padrão via Blob.
- O runtime standalone `korvetlia-suite-dashboard` continua existindo (CLI com
  `--port`, `--data-dir`, `--no-open`, `demo-data`) e compartilha 100% do núcleo.

### 1.2 Mobile (Android/iOS)

- O mesmo crate `korvetlia_suite_desktop_lib` é compilado como `cdylib` (Android) e
  `staticlib` (iOS) além de `rlib`; `#[cfg_attr(mobile, tauri::mobile_entry_point)]`
  usa a mesma função `run()`.
- Em mobile, `resolve_data_dir` usa `app.path().app_data_dir()` (sandbox privado do
  app: `/data/data/com.korvetlia.suite/...` no Android, container do app no iOS).
- O servidor local continua escutando **apenas** `127.0.0.1`, em porta efêmera; o
  WebView carrega `http://127.0.0.1:<porta>` como URL externa.
  - **Android:** `AndroidManifest.xml` tem `allowBackup=false` e
    `network_security_config.xml` com `cleartextTrafficPermitted=false` por padrão,
    permitindo cleartext **somente** para `127.0.0.1` e `localhost` (API 24+).
    Permissão `INTERNET` é necessária para o socket loopback; não há
    `0.0.0.0`, rede local ou permissão de armazenamento externo.
  - **iOS:** `Info.ios.plist` mantém `NSAllowsArbitraryLoads=false` e habilita
    `NSAllowsLocalNetworking=true`; orientações retrato/paisagem para iPhone e iPad.
- **Ciclo de vida:** ao entrar em segundo plano o processo/WebView é suspenso pelo
  SO; o SQLite em WAL preserva dados/transações. Quando o processo é encerrado, o
  próximo início recria o servidor/token e a janela carrega a mesma base local; a
  sessão é apenas do processo (não há sessão de rede persistida). O servidor roda em
  thread destacada enquanto o app estiver vivo; não há serviço em segundo plano
  contínuo, evitando consumo de bateria e respeitando as políticas das lojas.
- **Arquivos nativos:** em Android/iOS o frontend detecta o runtime Tauri e usa
  `plugin-dialog` (`save`/`open`) + `plugin-fs` (`writeFile`/`readFile`), que
  aceitam content URIs do Android SAF e `file://` do iOS; o seletor de planilha
  nativo substitui o `<input type=file>` no app mobile. O compartilhamento direto
  por folha de compartilhamento não foi implementado: o arquivo é salvo no destino
  escolhido no seletor do sistema (Downloads/Drive/Arquivos), de onde pode ser
  compartilhado pelos apps do aparelho.
- **Identidade e licença:** `fingerprint::current_fingerprint_in` em mobile cria um
  `device_identity.json` aleatório de 128 bits (não usa IMEI, MAC, Android ID,
  IDFA ou IDFV) no diretório privado do app com permissão `0600`, e aplica o mesmo
  algoritmo `uol-hw-v1` (SHA-256 do canonical `platform/machine_id/product_uuid`).
  A ativação usa KVS2 → KVR → KVA verificado offline com o keyring público embutido; a chave pública UOL ativa
  produção; o `activation.json` fica no sandbox privado do app (`0600`). O mesmo
  licença do titular com autorizações KVA individuais por instalação é válido nos dispositivos do titular autorizados por KVA individual (até o limite da licença), sem limite
  quantitativo; reinstalar ou limpar dados exige apenas reativar o mesmo serial
  (o identificador local é apenas informativo/suporte).
- **Atualizações mobile:** não há substituição de APK/IPA pelo app. Em Android/iOS
  `apply_update_in` retorna conflito explícito; atualizações são distribuídas pelas
  lojas oficiais (Google Play / App Store), preservando dados/licença locais.
- **Planilhas/PDF em mobile:** XLSX é gerado nativamente em Rust (OOXML, 139 abas,
  fórmulas/gráficos) e é o formato completo no celular/tablet. ODS e PDF do
  workbook completo usam LibreOffice (`soffice`) e ficam indisponíveis em
  Android/iOS (a UI desabilita as opções e orienta usar XLSX); relatórios
  gerenciais em PDF/CSV são nativos em Rust e funcionam no aparelho. Backup,
  restauração, importação XLSX e modelos CSV também funcionam offline.

## 2. Módulos do núcleo (`src-tauri/src/`)

| Módulo | Responsabilidade |
|---|---|
| `main.rs` / `lib.rs` | CLI local, `open_database` (migrações + verificação de atualização), exporta módulos |
| `server.rs` | `AppState`, roteamento `/api/*`, segurança (token/cookie, Host/Origin, limites), efeitos automáticos e limpeza em exclusão, estáticos/CSP |
| `db.rs` | WAL, foreign keys, migrações versionadas, seed, auditoria, config |
| `entities.rs` / `meta.rs` | CRUD genérico schema-driven, validação, IDs estáveis, metadados |
| `domain.rs` | Regras derivadas, efeitos reconciliados de pedidos/compras, ajuste de inventário e produção |
| `calc.rs` / `library.rs` | 45 calculadoras e templates/kits/execuções |
| `workbook.rs` | Exportação XLSX/ODS/PDF nativos (139 abas, sem LibreOffice) e importação controlada (preview/apply/backup) |
| `reports.rs` | 5 relatórios (vendas, financeiro, estoque, clientes, DRE competência+caixa) em JSON/CSV/PDF + 57 modelos CSV + `render_text_pdf` |
| `backup.rs` | Snapshot `VACUUM INTO`, ZIP com manifesto/SHA-256, criptografia opcional Argon2id+XChaCha20-Poly1305, limites anti-ZIP-bomba, verificação, restauração com cópia prévia e integridade |
| `kva.rs` / `license.rs` | KVS2/KVR/KVA/KRL Ed25519, keyring público embutido (`kva-keyring.json`), identidade da instalação, hardware com tolerância controlada, ativação offline `activation.json` `0600` |
| `fingerprint.rs` | `uol-hw-v1` desktop (machine-id/registry/ioreg) e identidade persistida Android/iOS |
| `updater.rs` | Manifesto assinado, keyring próprio, feed, staging verificado, apply/backup/rollback/histórico |
| `interchange.rs` / `demo.rs` / `error.rs` | CSV/JSON, dados fictícios CLI, erros HTTP pt-BR |

## 3. Segurança e limites

- **API local:** `127.0.0.1` apenas; token de 256 bits por processo; rate limit 300/10s; `Host`/`Origin`
  locais; CSP sem scripts remotos; corpo JSON limitado a 2 MiB (32 MiB importação).
- **Banco/backups:** diretório `0700`, banco/backups/ativação `0600`; backups com
  SHA-256; restauração valida integridade e cria cópia pré-restauração.
- **Sem criptografia em repouso do SQLite:** decisão documentada em `SECURITY.md`
  (SQLite em texto claro dentro do sandbox/permissões do SO); não há SQLCipher.
- **Segredos:** nenhuma chave privada UOL ou do atualizador no repositório; keyrings
  públicos em `shared/dashboard/kva-keyring.json` e `shared/updater-keyring.json`;
  chaves privadas apenas em `.korvetlia-private/` (fora dos repositórios).
- **Atualizador:** conteúdo só é aceito após assinatura Ed25519 + SHA-256; aplicação
  exige confirmação + backup; rollback restaura binário/banco; modo padrão desliga
  qualquer rede.

## 4. O que ainda não está homologado

- Instalação/execução GUI real dos pacotes desktop em Windows 10/11, macOS Intel e
  ARM64, Fedora/openSUSE/Arch/Mint, e testes em dispositivos físicos Android/iOS.
- Assinaturas comerciais (Authenticode, Apple codesign/notarização, Android release
  keystore, chave de release do updater no CI) e publicação oficial.
- Testes de longa duração, pouca memória/espaço, interrupção de energia e
  acessibilidade WCAG completa.
- Ver `PARITY_GAPS.md`, `COMPATIBILITY.md`, `RELEASES.md` e `HOMOLOGATION.md`.
