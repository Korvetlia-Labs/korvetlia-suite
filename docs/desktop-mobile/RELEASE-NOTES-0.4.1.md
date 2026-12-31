# Korvetlia Suite 0.4.1 — release oficial de manutenção

> **Licença:** proprietária — `PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.`  
> **Modelo comercial:** uma compra = uma licença vitalícia = um único serial do titular, válido em todos os dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo. Pagamento único, sem mensalidade/anuidade, com atualizações vitalícias e gratuitas do mesmo produto. Licença individual, não compartilhável, revendável ou sublicenciável.

## Apresentação

O **Korvetlia Suite 0.4.1** é a atualização oficial de manutenção da primeira release do Dashboard desktop/mobile e do conjunto de planilhas completas. Esta versão consolida a gestão empresarial offline-first em 15 módulos, 58 entidades e 139 abas de planilha, com ativação por serial KVS1 Ed25519 totalmente offline, exportação nativa XLSX/ODS/PDF e atualizador desktop com manifesto assinado.

## Novidades e correções da 0.4.1

- **Ativação e License Manager sincronizados:** o keyring público embutido no Dashboard agora aceita a chave de produção (`key_3b2af21d4909fc85`) e a chave ativa do License Manager local do titular (`key_d5e54f40a3eafc6c`). O License Manager ganhou os botões **Serial KVS1** e **Copiar serial KVS1** (com janela do serial completo, cópia para a área de transferência e download `.txt`) e exibe o `key_id` usado na assinatura.
- **Mensagens de ativação precisas:** o Dashboard identifica `ACT-…` (ID de ativação), `LIC-…` (ID de licença), `REQ-…` (ID de solicitação), `KVS1.` incompleto e `UNKNOWN_KEY` com orientação clara; a página de Ajuda foi corrigida.
- **IPA iOS não assinado incluído:** esta release publica `korvetlia-suite-0.4.1-ios-arm64-unsigned.ipa`, gerado com `--no-sign`, claramente identificado como **não assinado** e **não instalável diretamente** em iPhone/iPad sem assinatura Apple válida. O app continua validado no simulador ARM64; IPA assinado/TestFlight/App Store dependem de conta Apple Developer, certificado e provisioning.
- **Demais plataformas:** mesmos formatos da 0.4.0 — Windows x64/ARM64 (NSIS/MSI), Linux x86_64/ARM64 (`.deb`, `.rpm`, `.AppImage`), macOS Intel/Apple Silicon (`.dmg`) e Android (APK universal/por ABI + AAB assinados), agora com assinaturas Ed25519 e hashes recalculados para a versão 0.4.1.
- **Verificação:** suíte de testes e smoke reexecutados; ativação real validada com serial KVS1 do License Manager local (chave `key_d5e54f40a3eafc6c`) e com serial da chave de produção (`key_3b2af21d4909fc85`).

## Principais novidades (base 0.4.0)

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
- **Integridade de release:** todo artefato desta release possui hash em `SHA256SUMS.txt` e assinatura Ed25519 destacada `<arquivo>.sig` (chave pública nos fontes e no `update-manifest.json`; chave privada nunca embarcada). O `update-manifest.json` é assinado com a mesma chave própria `key_ef907f5edf4ed630`, independente da chave de licenciamento UOL.

### Android
- Aplicativo Tauri 2 com o mesmo núcleo Rust/SQLite, identidade de instalação aleatória no sandbox (sem IMEI/MAC/Android ID/IDFA/IDFV), cleartext restrito a loopback e `allowBackup=false`.
- **APK universal, APKs por ABI (ARM64, ARMv7, x86_64, x86) e AAB assinados com a release keystore** e verificados com `apksigner`/`jarsigner`.
- O **AAB** é destinado ao Google Play Console (não é instalável diretamente pelo usuário); para instalação independente use os APKs assinados.
- Atualizações mobile pelas lojas oficiais (Google Play/App Store) quando publicadas; instalação independente de APK é manual.

### Atualizador desktop
- Feed HTTPS com manifesto Ed25519 assinado por chave **independente da UOL** (`key_ef907f5edf4ed630`), verificação de `key_id`, SHA-256 e tamanho, staging, confirmação explícita, backup de banco/binário/bundle, rollback e histórico.
- Aplicação por pacote: AppImage (substituição atômica no Linux), instalador NSIS silencioso no Windows (com backup do executável anterior) e DMG no macOS (montagem somente leitura, backup do bundle `.app` e troca atômica). Modos `assistida`, `manual` e `desativada` (padrão sem rede). Mobile não aplica atualização interna.

## Compatibilidade, assinatura e avisos

| Plataforma | Requisitos | Artefatos desta release | Assinatura/aviso |
|---|---|---|---|
| Windows 10/11 x86_64 | WebView2 Evergreen | NSIS `.exe` e MSI | Authenticode quando o certificado estiver configurado no CI; sem certificado, o Windows SmartScreen pode exibir aviso de editor desconhecido — integridade garantida por SHA-256 + Ed25519 próprio |
| Windows 11 ARM64 | WebView2 ARM64 | NSIS `.exe` | idem |
| Linux x86_64 | WebKitGTK 4.1; Debian/Ubuntu/Fedora/openSUSE/Arch | `.deb`, `.rpm` e `.AppImage` | integridade por SHA-256 + Ed25519 próprio |
| Linux ARM64 | WebKitGTK 4.1 | `.deb`, `.rpm` e `.AppImage` | idem |
| macOS Intel x86_64 | macOS 11+ | `.dmg` | Developer ID + notarização quando as credenciais Apple estiverem no CI; caso contrário assinatura ad-hoc e Gatekeeper exibirá aviso (abrir com clique direito → Abrir ou remover quarentena com `xattr -d com.apple.quarantine`) — integridade por SHA-256 + Ed25519 próprio |
| macOS Apple Silicon arm64 | macOS 11+ | `.dmg` | idem |
| Android 7.0+ (API 24+) | Android ARM64/ARMv7/x86_64/x86 | APK universal, APKs por ABI (assinados com release keystore) e AAB | assinatura Android obrigatória verificada no CI; AAB somente para Google Play |
| iOS/iPadOS 15+ | iPhone/iPad ARM64 | **IPA ARM64 NÃO ASSINADO** (`korvetlia-suite-0.4.1-ios-arm64-unsigned.ipa`) + app validado no simulador ARM64; `IOS-STATUS.txt` | o IPA incluído **não instala diretamente** em dispositivo: requer assinatura com conta Apple Developer/certificado/provisioning por Xcode ou ferramenta de sideload; App Store/TestFlight dependem de conta Apple Developer e App Store Connect |

Requisitos gerais: espaço livre em disco para dados/backups; conexão com a internet apenas para consultar o feed de atualização (quando habilitado), baixar atualizações ou acessar as lojas. A ativação, o uso diário, as planilhas e o backup funcionam offline.

**Homologação:** os builds são gerados em CI e submetidos a verificações automatizadas (testes Rust, smoke API/UI, execução headless Linux, emulador Android, simulador iOS, validação de formatos/hashes/assinaturas). A homologação em dispositivos físicos e em GUIs Windows/macOS/distros Linux permanece documentada como pendente quando não executada; consulte `HOMOLOGATION.md`, `COMPATIBILITY.md` e `IOS-STATUS.txt`. O IPA iOS desta release é não assinado e serve para inspeção/assinatura posterior pelo titular; não é instalável diretamente sem assinatura Apple.

## Instalação e ativação

1. Baixe o pacote correspondente ao seu sistema/arquitetura na seção de assets desta release.
2. Verifique a integridade: `sha256sum -c SHA256SUMS.txt` (Linux/macOS) ou `Get-FileHash` (Windows) e a assinatura própria Ed25519 `<arquivo>.sig` contra a chave pública `key_ef907f5edf4ed630` do keyring público do projeto. Quando houver assinatura comercial configurada, confira também `Get-AuthenticodeSignature`/`codesign`/`spctl`; quando não houver, observe os avisos de SmartScreen/Gatekeeper descritos acima.
3. Instale/abra o aplicativo e cole o **serial KVS1 do titular** na tela de ativação; selecione **ATIVAR LICENÇA**. O mesmo serial funciona em todos os dispositivos do titular, sem novo pagamento e sem necessidade de internet. No License Manager, obtenha o serial em **Licenças → Detalhes da licença → Copiar serial KVS1** (ou `license serial LIC-...`); **não use** o ID de ativação `ACT-…` nem o ID de licença `LIC-…`.
4. **iOS/iPadOS:** o `.ipa` incluído nesta release é **não assinado**; para instalar em iPhone/iPad é necessário assiná-lo com conta Apple Developer/certificado/provisioning (Xcode ou ferramenta de sideload). O app foi compilado e validado no simulador ARM64.
4. Guarde o serial e a senha de backup em local seguro. A planilha completa é exportada pelo Dashboard e não exige segunda ativação.

## Atualização

- **Desktop:** use a página **Atualizações** com o feed HTTPS oficial e o manifesto `update-manifest.json` desta release. A atualização só ocorre após confirmação explícita e cria backup prévio; rollback está disponível em caso de falha.
- **Android/iOS:** atualize pelas lojas oficiais quando publicadas. No Android independente, instale manualmente o novo APK assinado.
- **Planilhas:** cada versão é congelada; exporte a nova versão e preserve seus dados e backups.

## Hashes e verificações

Os hashes SHA-256 de todos os artefatos publicados e documentos desta release são calculados no empacotamento e anexados em `SHA256SUMS.txt`; as assinaturas Ed25519 destacadas acompanham cada arquivo como `<nome>.sig`.
