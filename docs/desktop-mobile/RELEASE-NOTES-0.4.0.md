# Korvetlia Suite 0.4.0 — primeira release oficial

> **Licença:** proprietária — `PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.`  
> **Modelo comercial:** uma compra = uma licença vitalícia = um único serial do titular, válido em todos os dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo. Pagamento único, sem mensalidade/anuidade, com atualizações vitalícias e gratuitas do mesmo produto. Licença individual, não compartilhável, revendável ou sublicenciável.

## Apresentação

O **Korvetlia Suite 0.4.0** é a primeira release oficial do Dashboard desktop/mobile e do conjunto de planilhas completas. Esta versão consolida a gestão empresarial offline-first em 15 módulos, 58 entidades e 139 abas de planilha, com ativação por serial KVS1 Ed25519 totalmente offline, exportação nativa XLSX/ODS/PDF e atualizador desktop com manifesto assinado.

## Principais novidades

### Dashboard e gestão
- **58 entidades / 15 módulos / 6 migrações** com CRUD, validações, auditoria e IDs estáveis.
- **Filiais:** cadastro de filiais vinculadas às empresas (`00_FILIAIS`) e vínculo `id_empresa`/`id_filial` em pedidos e compras.
- **Metas comerciais:** metas por vendedor, ano e mês (`VEN_METAS`), com realizado, atingimento e falta calculados a partir dos pedidos faturados/entregues.
- **DRE gerencial por competência e caixa:** receita/CMV pela data do pedido, despesas pela emissão dos títulos a pagar e visão de caixa pelas liquidações/pagamentos, com resultado e margens.
- **Validações brasileiras no backend:** CPF/CNPJ com dígitos verificadores e CEP com 8 dígitos (com/sem hífen), com erros estruturados por campo.
- **57 modelos CSV**, 5 relatórios (vendas, financeiro, estoque, clientes e DRE) em JSON/CSV/PDF nativo, 45 calculadoras, templates e kits operacionais.
- Reconciliação idempotente de pedidos, compras, títulos, estoque, inventário e produção.

### Planilhas e exportação
- **XLSX nativo** com 139 abas, fórmulas, gráficos e validações preservados.
- **ODS nativo** gerado a partir de template ODS embutido, com injeção direta no `content.xml` — **sem necessidade de LibreOffice**.
- **PDF do workbook completo (139 abas)** gerado nativamente em Rust, também sem LibreOffice, com rótulos/dados preenchidos por aba. Fórmulas e gráficos são recalculados ao abrir o XLSX/ODS no aplicativo de planilha; para indicadores calculados, use os relatórios PDF nativos.
- Exportação e importação disponíveis em desktop e mobile; a planilha é incluída gratuitamente na licença e não exige segunda ativação.

### Segurança e backup
- **Backups criptografados opcionais** com Argon2id + XChaCha20-Poly1305 (senha não armazenada; perda da senha torna o backup irrecuperável).
- **Rate limiting** na API local: 300 requisições/10 s, resposta HTTP 429 com `Retry-After`.
- Token de sessão de 256 bits por processo, validação de `Host`/`Origin`, CSP e cabeçalhos de segurança.
- Correções de dependências: `rusqlite` 0.44/`libsqlite3-sys` 0.41, `zip` 9.10.1, `echarts` 6.1.0 e `react-router-dom` 7.18.8; auditorias `cargo audit` e `pnpm audit --prod` sem vulnerabilidades conhecidas (apenas aviso de manutenção do `chrono`).
- Limites contra ZIP bomba e permissões `0600`/`0700` para dados, backups e temporários.

### Android
- Aplicativo Tauri 2 com o mesmo núcleo Rust/SQLite, identidade de instalação aleatória no sandbox (sem IMEI/MAC/Android ID/IDFA/IDFV), cleartext restrito a loopback e `allowBackup=false`.
- **APK universal, APKs por ABI (ARM64, ARMv7, x86_64, x86) e AAB assinados com a release keystore** e verificados com `apksigner`/`jarsigner`.
- Atualizações mobile exclusivamente pelas lojas oficiais (Google Play/App Store).

### Atualizador desktop
- Feed HTTPS com manifesto Ed25519 assinado por chave **independente da UOL** (`key_ef907f5edf4ed630`), verificação de `key_id`, SHA-256 e tamanho, staging, confirmação explícita, backup de banco/binário, rollback e histórico.
- Modos `assistida`, `manual` e `desativada` (padrão sem rede). Mobile não aplica atualização interna.

## Compatibilidade e requisitos

| Plataforma | Requisitos | Artefatos desta release |
|---|---|---|
| Windows 10/11 x86_64 | WebView2 Evergreen | NSIS `.exe` e MSI (assinados com Authenticode) |
| Windows 11 ARM64 | WebView2 ARM64 | NSIS `.exe` (assinado com Authenticode) |
| Linux x86_64 | WebKitGTK 4.1; Debian/Ubuntu/Fedora/openSUSE/Arch | `.deb`, `.rpm` e `.AppImage` |
| Linux ARM64 | WebKitGTK 4.1 | `.deb`, `.rpm` e `.AppImage` |
| macOS Intel x86_64 | macOS 11+ | `.dmg` (codesign + notarização + stapler) |
| macOS Apple Silicon arm64 | macOS 11+ | `.dmg` (codesign + notarização + stapler) |
| Android 7.0+ (API 24+) | Android ARM64/ARMv7/x86_64/x86 | APK universal, APKs por ABI e AAB assinados |
| iOS/iPadOS 15+ | iPhone/iPad ARM64 | IPA assinado (App Store Connect/TestFlight, sujeito à aprovação Apple) |

Requisitos gerais: espaço livre em disco para dados/backups; conexão com a internet apenas para consultar o feed de atualização (quando habilitado), baixar atualizações ou acessar as lojas. A ativação, o uso diário, as planilhas e o backup funcionam offline.

## Instalação e ativação

1. Baixe o pacote correspondente ao seu sistema/arquitetura na seção de assets desta release.
2. Verifique o SHA-256 com `SHA256SUMS.txt` e a assinatura do pacote:
   - Windows: `Get-AuthenticodeSignature` deve retornar `Valid`;
   - macOS: `codesign --verify --deep --strict` e `spctl -a -vv` devem aprovar o app/DMG;
   - Android: confira a assinatura com `apksigner verify --print-certs`;
   - Linux: instale `.deb`/`.rpm` ou execute o `.AppImage`.
3. Abra o Dashboard, cole o **serial KVS1 do titular** e selecione **ATIVAR LICENÇA**. O mesmo serial funciona em todos os dispositivos do titular, sem novo pagamento.
4. Guarde o serial e a senha de backup em local seguro. A planilha completa é exportada pelo Dashboard e não exige segunda ativação.

## Atualização

- **Desktop:** use a página **Atualizações** com o feed HTTPS oficial e o manifesto `update-manifest.json` desta release. A atualização só ocorre após confirmação explícita e cria backup prévio; rollback está disponível em caso de falha.
- **Android/iOS:** atualize exclusivamente pela Google Play/App Store. O aplicativo não instala APK/IPA por conta própria.
- **Planilhas:** cada versão é congelada; baixe/exporte a nova versão e preserve seus dados e backups.

## Hashes e verificações

Os hashes SHA-256 de todos os artefatos publicados e documentos desta release são calculados no empacotamento e anexados em `SHA256SUMS.txt`.
