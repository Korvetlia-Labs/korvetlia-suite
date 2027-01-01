# CHANGELOG — Dashboard Korvetlia Suite

# CHANGELOG — Dashboard Korvetlia Suite

## [0.6.0] — 2027-01-01 — keyring sincronizado, ativação guiada, ajuda e preparação para reset operacional

### Adicionado
- Ativação guiada em etapas no Dashboard (boas-vindas, obtenção, KVR, importação KVA, conferência via `preview-kva`, ativação, conclusão) com navegação e mensagens orientadas.
- `POST /api/license/preview-kva` e `preview_kva_in` (valida e exibe resumo sem gravar ativação).
- Ajuda integrada pesquisável com solução de problemas de ativação e glossário; Minha Licença com detalhes técnicos recolhíveis e guia de uso.
- Testes criptográficos adicionais de status ACTIVE/RETIRED/REVOKED, parser de keyring, preview e política do keyring embutido.
- Compatibilidade com License Manager 1.2.0 (reset operacional e âncoras históricas RETIRED).

### Alterado
- Keyring embutido `shared/dashboard/kva-keyring.json`: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED e `key_0d4fd685edbeda4f` RETIRED (idêntico ao exportado pelo LM operacional reinicializado).
- Mensagens `UNKNOWN_KEY`/`REVOKED_KEY` em português simples com orientação; código técnico preservado.

### Segurança
- Nenhuma chave privada no Dashboard; somente chaves públicas. Chaves REVOKED rejeitadas; RETIRED aceitas apenas para verificação histórica.
- Versão `0.6.0` (Android versionCode 6000); release multiplataforma com IPA iOS não assinado rotulado.


## [0.5.0] — 2027-01-01 — licenciamento offline KVS2/KVR/KVA, ACL do seletor nativo e release comercial

### Adicionado
- Licenciamento offline v2: KVS2 (licença/cota), KVR (solicitação exclusiva da instalação), KVA (autorização individual Ed25519), KRL (revogação offline assinada e monotônica).
- Novo módulo `kva.rs` no Dashboard (canonicalização, keyring público embutido, identidade Ed25519 da instalação, hardware com tolerância controlada, validação de KVA/KRL, ativação local 0600 sem serial).
- Tela de ativação em 3 etapas (KVS2 → KVR → KVA), importação de `.kva`/KRL e Minha Licença com autorização, instalação, cota e status de revogação.
- Testes `tests/kva_activation.rs` (7) e unitários `kva.rs` (4), `scripts/e2e_lm_dashboard.py` (18/18 com keyring embutido), `scripts/verify_acl.py`.
- Release `v0.5.0` publicada com Windows/Linux/macOS/Android (APK/AAB) e IPA iOS não assinado.

### Corrigido
- `plugin:dialog|save not allowed by ACL`: capability Tauri declara origem remota local (`127.0.0.1`/`localhost`) e permissões explícitas `dialog:allow-save`, `dialog:allow-open`, `fs:allow-read-file`, `fs:allow-write-file`; exportações XLSX/ODS/PDF/CSV/JSON validadas.

### Segurança
- KVS1/chaves antigas rejeitados; keyring embutido contém somente `key_0d4fd685edbeda4f` (ACTIVE). Migração SQLite v2 preserva licenças com `max_installations=1` (finito, editável). Backup/restauração cobre as novas tabelas.

## [0.4.0] — 2026-12-30 — candidato a release comercial (NÃO PUBLICADO)

### Adicionado
- **Assinatura Android de release** via `ANDROID_KEYSTORE_*` (Gradle `signingConfigs.release` + `keystore.properties` temporário `0600`), APK universal/por ABI e AAB verificados com `apksigner`/`jarsigner` (fail-closed).
- **Validações CPF/CNPJ/CEP** no backend; **rate limiting** 300 req/10 s (HTTP 429 + `Retry-After`); **backups criptografados opcionais** (Argon2id + XChaCha20-Poly1305) e limites anti-ZIP-bomba.
- **ODS e PDF nativos do workbook (139 abas) em desktop e mobile, sem LibreOffice**; template ODS embutido; PDF nativo com rótulos/dados por aba (relatórios PDF continuam calculados).
- **Paridade:** 58 entidades / 15 módulos / 6 migrações; `branches` (`00_FILIAIS`), `sales_goals` (`VEN_METAS`) com realizado/atingimento/falta por vendedor/mês/ano; `id_empresa`/`id_filial` em pedidos/compras; DRE com competência e caixa.
- **Segurança de dependências:** rusqlite 0.44/libsqlite3-sys 0.41, zip 9.10.1, echarts 6.1.0, react-router-dom 7.18.8; `cargo audit`/`pnpm audit --prod` sem vulnerabilidades (aviso de manutenção do chrono); job `security-audit` no CI.
- **Automação de release:** `.github/workflows/dashboard-release.yml` fail-closed por tag `v*` + scripts `check_release_readiness.py`, `verify_release_artifacts.py`, `build_update_manifest_payload.py`.
- **Documentação:** 479 crates Rust únicos no `THIRD_PARTY_NOTICES.md`; docs de segurança/paridade/compatibilidade/assinaturas/releases atualizados.

### Pendente / bloqueado externo
- Segredos ausentes: Windows Authenticode, Apple (certificado/time/provisioning/notarização), `UPDATER_PRIVATE_KEY_PEM` no CI, Google Play service account, App Store Connect API. O keystore Android está presente.
- Homologação real em dispositivos físicos/GUI/distros completas, banco SQLite criptografado em repouso (decisão documentada), pentest/fuzzing externo, feed HTTPS oficial e publicação de release/tag/loja.

## [Não lançado] — 2026-12-30 — Compatibilidade multiplataforma, atualizador completo e homologação em CI

### Adicionado
- **Reconciliação de efeitos**: edição/exclusão/status de pedidos, itens e compras atualiza/remove títulos e movimentos sem duplicar; títulos liquidados são preservados e cancelados; inventário `Ajustado` gera ajuste único (`MOV-<id>-AJ`) reversível; OP `Concluída` gera entrada do produto acabado e baixa de componentes (consumos reais ou BOM×produzida+perdas) de forma idempotente.
- **Atualizador completo**: `POST /api/updates/check|download|apply|rollback`, `GET /api/updates/history`; feed HTTPS/HTTP assinado, keyring público próprio (`key_ef907f5edf4ed630`, privado fora do repositório e independente da UOL), staging com verificação de tamanho/SHA-256, confirmação explícita, backup de banco+binário, substituição atômica, rollback binário+banco, verificação pós-reinício e histórico; `desativada` sem rede; `manual` sem download automático; mobile orienta lojas oficiais.
- **Android Tauri 2**: projeto `desktop/src-tauri/gen/android`, ABI ARM64/ARMv7/x86_64/x86, `allowBackup=false`, cleartext permitido só para loopback, plugins nativos `dialog`/`fs` (content URI/SAF), APKs debug por ABI, APK/AAB release **não assinados**, workflow `dashboard-mobile.yml` + smoke em emulador x86_64 API 35 + evidências.
- **iOS/iPadOS Tauri 2**: `Info.ios.plist` (`NSAllowsLocalNetworking`, sem arbitrary loads, orientações iPhone/iPad), build de simulador ARM64 executado em simulador no CI com screenshot/log, tentativa de build de dispositivo sem assinatura via `xcodebuild CODE_SIGNING_ALLOWED=NO`; sem IPA/TestFlight/App Store.
- **Identidade móvel `uol-hw-v1`**: ID aleatório de 128 bits persistido em `device_identity.json` `0600` no sandbox (sem IMEI/MAC/Android ID/IDFA/IDFV); ativação por serial KVS1 continua offline com chave pública UOL de produção.
- **UX mobile**: viewport real (sem `inner_size` desktop em Android/iOS), alvos de toque 44 px, inputs 16 px, safe areas, paisagem, rolagem de tabelas, seletor nativo de planilha e salvamento nativo (Android SAF/iOS Files); XLSX completo no aparelho; ODS/PDF do workbook desabilitados em mobile (usar XLSX ou desktop), relatórios PDF/CSV nativos funcionam.
- **CI/homologação**: testes nativos Rust em Linux ARM64, Windows x64 e macOS (dentro dos builds Intel/Apple Silicon); smoke de instalação/execução/remoção do `.deb` Linux x64; hashes dos artefatos desktop no log; workflow mobile Android/iOS.
- **Segurança/documentação**: `SIGNING.md` (checklist de credenciais e assinaturas sem fabricar certificados), script `sign_update_manifest.py`, `generate_third_party_notices.py`, SBOM/THIRD_PARTY com 473 crates Rust únicos + npm + Gradle, docs de arquitetura/paridade/segurança/atualizador/releases/testes atualizados.
- **Website** (repo separado): compatibilidade e licenciamento atualizados para 139 abas, XLSX/ODS/PDF/DRE, builds de validação desktop/mobile, atualizador e ausência de releases/assinaturas; `check_site.py` 19 páginas/17.530 verificações/0 falhas.

### Corrigido
- Caminho absoluto do CLI Tauri no Gradle Android removido (resolução via `TAURI_CLI`/PATH).
- Viewport mobile: janela Tauri deixa de usar 1280×860 em Android/iOS.
- Smoke do emulador em script único (runner executa cada linha em shell separado).

### Pendente / bloqueado externo
- Assinaturas comerciais (Authenticode, Apple codesign/notarização, Android release keystore/Play, iOS provisioning/App Store) e autorização de publicação.
- Homologação real em dispositivos físicos, GUI completa por SO, distros Linux (Fedora/openSUSE/Arch/Mint), Gatekeeper, Play/App Store, instalação/atualização/rollback de pacotes empacotados, feed HTTPS oficial.
- Criptografia em repouso, rate limit, pentest/fuzzing, `cargo audit`/`pnpm audit`, Excel/OnlyOffice/WPS/mobile, paridade fina de fórmulas/rateios, share sheet dedicada.

# Changelog — Korvetlia Suite Dashboard

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versionamento semântico do app (não confundir com a versão 1.0.0 da planilha).

## [0.3.0-continuacao] — 2026-12-29 — paridade ampliada, chave de produção, segurança local e shell Tauri 2

### Adicionado
- **Paridade funcional ampliada:** 15 novas entidades/tabelas em 2 novos módulos (`produção`, `fiscal`): `quotes`, `warehouses`, `stock_counts`, `bom_items`, `production_orders`, `production_consumptions`, `fiscal_documents`, `fiscal_obligations`, `timesheets`, `absences`, `reimbursements`, `cash_movements`, `transfers`, `budgets`, `service_time_entries`; `stock_movements` ganhou depósito/destino/descrição/responsável. Total: **56 entidades / 15 módulos / 5 migrações**.
- **Cálculos derivados:** totais/perda de cotações; diferença/valor de inventário; custo de BOM; custo planejado/real, custo unitário, rendimento e variação de OP; tributos/alíquota fiscal; situação de obrigações; custo/hora, ausências e reembolsos de pessoas; efeito de caixa; validação de transferências; realizado/variação/atingimento de orçamento; horas/custo/resultado/margem de OS; saldo de contas incluindo movimentos de caixa e transferências válidas (sem dupla contagem).
- **Efeitos automáticos idempotentes** via API/UI: pedidos faturados/entregues geram parcelas (`finance_titles`) e saídas de estoque; compras Aprovada/Enviada/Recebida geram títulos a pagar e compras Recebidas geram entrada de estoque (com frete/outras despesas rateados), com auditoria.
- **Planilha completa:** template com **139 abas** (18 de biblioteca/operações/parâmetros/saldos); mapeamento 56/56 entidades (68 abas); `settings`→`CFG_DASHBOARD`, `stock_balances`→`EST_SALDOS_DASHBOARD`, `settlements`→`FIN_RECEBIMENTOS`/`FIN_PAGAMENTOS`; novos módulos mapeados para suas abas oficiais.
- **Relatórios e PDF:** `reports.rs` com 4 relatórios (vendas, financeiro, estoque, clientes) em JSON/CSV/PDF 1.4 nativo; `GET /api/reports`, `/api/reports/:code`, `GET /api/models/csv[/:entity]` (55 modelos); página `/relatorios`; seções `producao` e `administrativo` no `/api/dashboard` e na página inicial.
- **Licenciamento de produção:** chave pública Ed25519 `key_0d4fd685edbeda4f` gerada no License Manager privado (`.korvetlia-private/lm-prod/`, credenciais/backup `0600` fora dos repositórios) e embutida em `shared/dashboard/kva-keyring.json`; chave dev removida do build. Backup de produção restaurado em instalação limpa, licença emitida, serial KVS1 gerado e ativado no Dashboard com a chave de produção (auditoria `license.serial_issued`).
- **Segurança local:** token de sessão por processo (`/dev/urandom`/getrandom) exigido em `/api` (exceto `/api/health`), via cookie `HttpOnly; SameSite=Strict` ou header `X-Korvetlia-Token`; validação de `Host`/`Origin` locais (anti-DNS-rebinding/CSRF); permissões `0600` para banco/backups e `0700` para diretórios; 2 testes unitários de segurança.
- **Tauri 2:** shell desktop em `apps/korvetlia-suite-dashboard/desktop/src-tauri/` (runtime local em thread + WebviewWindow apontando para `127.0.0.1:<porta>`), ícones gerados (inclui Android/iOS), `Cargo.lock` próprio e workflow `.github/workflows/dashboard-desktop.yml` para Linux x86_64/ARM64, Windows x86_64/ARM64 e macOS Intel/Apple Silicon (artefatos de validação não assinados; sem publicação).

### Complemento (30/12/2026)
- **PDF do workbook completo:** `POST /api/export/workbook {format:"pdf"}` converte as 139 abas via LibreOffice; validado localmente (HTTP 200, `%PDF-1.7`, 17.322.007 bytes em 72,2 s para modo vazio). UI oferece XLSX/ODS/PDF.
- **DRE gerencial mensal:** 5º relatório (`GET /api/reports/dre`, JSON/CSV/PDF) com receita líquida, CMV, lucro bruto, despesas e resultado dos últimos 6 meses.
- **macOS Intel:** build Tauri `.dmg` x64 concluído com sucesso (6/6 alvos desktop compilados/empacotados como validação não assinada; hash em `validation-builds-0.3.0.md`).

### Verificação
- Local: `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test` (**8 unitários + 49 integração**, 11 suítes, todos aprovados; ODS nativo reaberto no LibreOffice), `pnpm build`, smoke **45/45 API** e **24/24 telas** (25ª tela `/relatorios` adicionada ao smoke).
- Testes novos em `tests/parity.rs` (4) e `server::security_tests` (2).
- CI remoto: Dashboard CI e builds Tauri em execução/validação (resultado registrado no relatório final).

### Pendente
- Assinatura comercial (Authenticode/Apple/Android/updater) e publicação de releases; empacotamento mobile Android/iOS e testes em dispositivo real.
- Atualizador com cliente de rede/download/instalação/rollback; homologação Excel Desktop/OnlyOffice/WPS/mobile.
- Paridade de detalhes de fórmulas da planilha (inventário gerando ajuste automático, baixa de produção, rateios fiscais finos).

## [0.3.0] — em desenvolvimento (não publicado como release) — 2026-12-29

> Versão do app atualizada para `0.3.0` (Cargo.toml/package.json). **Nenhuma tag, release ou instalador oficial foi publicado** — o número 0.3.0 evita reutilizar as tags históricas v0.1.0/v0.2.0/v1.0.0. A planilha comercial `v1.0.0` permanece congelada e intocada.

### Adicionado
- **Ativação por serial textual KVS1** direto no Dashboard (regra do Prompt Mestre): gate de primeira execução `Ativar Korvetlia Suite`, Computer ID copiável (`uol-hw-v1`, sem IP/MAC), campo de serial, botão `ATIVAR LICENÇA`, instruções e contato oficial. Sem importação de `.uollic`/`.uolreq` no fluxo do cliente.
- **Verificação criptográfica local:** payload canônico `uol-canon-v1` + assinatura Ed25519 + `key_id` + produto `korvetlia-suite` + dispositivo + modalidade `PERPETUAL` + `status ACTIVE` + `expires_at` nulo + features. Keyring público dev embutido (`key_f63ccea8790f87c6`, explicitamente de desenvolvimento).
- **Registro local de ativação** em `<data-dir>/license/activation.json` (diretório 0700 / arquivo 0600), revalidado offline a cada consulta; fallback legado via `uol-agent` mantido.
- **Tela Minha Licença** (`/licenca`) com Produto, Status, Titular, Número, Modalidade Vitalícia, Expiração sem expiração, Pagamento único, Atualizações vitalícias gratuitas, Componentes, Computador autorizado, Data de ativação, Versão instalada, Versão disponível (honesta), `key_id` e ID de ativação; sem avisos de renovação.
- **EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE** em XLSX (OOXML nativo) ou ODS (conversão nativa LibreOffice), com dados ou vazia, 137 abas (121 oficiais + 16 de biblioteca/operações + BIBLIOTECA), preservando fórmulas, 25 gráficos, validações e estilos; template em `shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx` e mapeamento em `shared/dashboard/workbook_mapping.json` (38 entidades / 66 abas).
- **Importação controlada** de XLSX/ODS: leitura `calamine` 0.41, pré-visualização sem gravação, bloqueio de IDs duplicados/valores inválidos, confirmação explícita, backup automático, aplicação transacional e relatório por entidade; gate de licença ativa.
- **Páginas** `/planilha/exportar`, `/planilha/importar`, `/documentos`, `/ajuda`, `/configuracoes` e navegação reorganizada; novo CSS responsivo.
- **Painel `LICENCA` da planilha** atualizado no template de exportação (e orientações em `00_INICIO`/`00_AJUDA`) para o fluxo de serial no Dashboard, licença vitalícia e ausência de segunda ativação.
- **License Manager (privado):** emissão de serial KVS1 via CLI/API com **auditoria própria** (`license.serial_issued`, sem gravar o serial completo), permissão `0600` no backup externo (`--out`), limpeza de temporários `.restore-candidate-*.tmp-shm/.tmp-wal` na restauração e testes ampliados.

### Verificação
- Dashboard: `cargo fmt --check` OK; `cargo clippy --all-targets -- -D warnings` OK; **45 testes de integração aprovados** (inclui `serial_activation` 3 e `workbook` 5, com ODS nativo reaberto no LibreOffice) + unitários; `pnpm build` OK; `scripts/smoke.sh` **44/44 API** e **24/24 telas** (desktop+mobile, sem overflow); fluxo CDP real gate→serial→dashboard→Minha Licença→exportação XLSX validado.
- License Manager: `cargo clippy --workspace --all-targets -- -D warnings` OK; `cargo test --workspace` OK (inclui `cli_e2e` e `http_api` com serial/auditoria/permissão/limpeza); build release OK; commit `87e3250` no remoto privado.

### Pendente
- Chave/keyring UOL de produção; builds Tauri/instaladores Windows/Linux/macOS e apps Android/iOS (ARM64/ARMv7/x86_64) com assinatura; atualizador com rede/download/instalação/rollback; publicação de releases e site com downloads reais.
- Paridade total Dashboard × planilha (ver `PARITY_GAPS.md`); `settlements`/`settings` sem mapeamento de dados; PDF; homologação Excel/OnlyOffice/WPS/mobile.

## [0.1.0] — 2026-12-29

> **Alinhamento de política comercial (29/12/2026):** documentação ajustada à condição oficial de **pagamento único + licença vitalícia (sem prazo de expiração)** e **atualizações vitalícias e gratuitas do mesmo produto** (correções/segurança, melhorias, novas funcionalidades, novas releases/versões principais, ODS/XLSX, Dashboard desktop/mobile e demais componentes oficiais, quando efetivamente desenvolvidos e oficialmente disponibilizados, sem pagamento adicional). O Dashboard é cliente do mesmo produto (`korvetlia-suite`) e compartilha a mesma licença/ativação; `expires_at`/`EXPIRED` permanecem por compatibilidade/legado/testes. Suporte técnico personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos.

Primeira versão funcional (runtime desktop local: binário Rust + SQLite + UI React embutida; sem shell Tauri compilado, sem builds Windows/macOS/mobile).

### Adicionado
- **Banco local SQLite** com WAL, `foreign_keys=ON`, `busy_timeout`, 4 migrações versionadas e seed idempotente (44 tabelas, 71 índices).
- **41 entidades** em 13 módulos (CRM, Vendas, Compras, Estoque, Financeiro, Serviços, Projetos, Equipe, Marketing, Documentos, Templates, Kits e Operações, Configuração) com CRUD genérico dirigido por metadados, validação de tipos/obrigatórios/opções/FKs, IDs TEXT estáveis e dinheiro em centavos.
- **Regras derivadas em Rust**: totais de pedidos/itens (bruto, descontos, líquido, custo, lucro, margem, comissão), compras/fornecedores, saldo e custo médio de estoque a partir de movimentos, títulos financeiros com liquidações parciais/aging/inadimplência, saldo de contas, pipeline CRM ponderado, clientes, projetos/tarefas, campanhas (CPL/CAC/ROI/ROAS), documentos, prazos de OS.
- **Dashboard** (`/api/dashboard` + página inicial) com KPIs, alertas, metas, séries de 6 meses, funil CRM, top produtos/serviços, despesas por grupo, contas e últimos pedidos; gráficos ECharts.
- **45/45 calculadoras** do schema com motor seguro (sem eval), memória de cálculo, interpretação, exemplo e avisos; 45/45 com testes de referência.
- **Biblioteca de templates**: 16 modelos integrados em 10+ segmentos, busca/filtros, preview, instalar, personalizar campos/seções, duplicar, atualizar versão preservando personalizações (rebase com relatório), ativar/desativar, desinstalar; modelos personalizados com CRUD e versionamento.
- **Biblioteca de kits**: 11 kits integrados (72 componentes) + 63 componentes de biblioteca (10 formulários, 9 checklists com 51 itens, 10 POPs, 6 briefings, 9 mensagens, 6 jornadas, 6 planos de ação, 7 manuais); builder (criar em branco, derivar, adicionar/editar/reordenar/remover componentes, publicar nova versão).
- **Execução de kits**: iniciar com snapshot, checklist subitem a subitem com evidência, formulário dinâmico validado, concluir/reabrir componentes, progresso, detecção de atraso por data de referência, conclusão bloqueada por obrigatórios e geração de relatório markdown.
- **Backup/restauração**: snapshot `VACUUM INTO`, ZIP com manifesto e SHA-256, listagem/verificação, restauração com `integrity_check`, cópia `pre-restore-*.db` e confirmação explícita.
- **Exportação/importação** CSV (UTF-8 BOM, `;`) e JSON por entidade + exportação total JSON; importação com simulação, confirmação e backup automático.
- **Licença UOL**: `GET /api/license/status` via `uol-agent status --product korvetlia-suite --json` (env/PATH), modo compatibilidade honesto, página `/licenca`; testes com agente falso.
- **Fundação do atualizador**: manifesto assinado Ed25519 + SHA-256, modos `assistida`/`manual`/`desativada`, `GET /api/updates/status`, `POST /api/updates/verify`, página `/atualizacoes`; sem rede.
- **UI responsiva** pt-BR com design system próprio (tokens oficiais grafite/prata/cromo), sidebar colapsável, drawer e bottom-nav no mobile, toasts, modais, importação/exportação, auditoria.
- **Segurança**: bind 127.0.0.1, CSP, cabeçalhos, limite de corpo, SQL parametrizado, sem shell, sem CORS, sem telemetria.
- **Testes e CI**: 37 testes Rust, smoke de API (38 verificações) e visual (16 telas), workflow `dashboard-ci.yml` somente leitura.
- **Documentação** em `docs/desktop-mobile/` e `README.md` do app, `THIRD_PARTY_NOTICES.md`, scripts de extração do schema/biblioteca.

### Pendente (ver `PARITY_GAPS.md`)
- Geração automática de parcelas/estoque a partir de pedidos/compras; cotações, depósitos, inventário, produção, fiscal, pessoas (horas/ausências/reembolsos), transferências/orçamento financeiro, DRE completo, relatórios.
- Dashboards DASH_PRODUCAO e DASH_ADMINISTRATIVO; filtros avançados nos demais.
- Exportação XLSX/ODS/PDF e modelos CSV da planilha.
- Ativação/validação criptográfica de licença no app (permanece no `uol-agent`).
- Atualizador com rede/download/instalação e chave de produção.
- Shell Tauri compilado, instaladores Windows/macOS/Linux e apps mobile nativos/PWA.
- Autenticação da API local, criptografia em repouso, testes E2E interativos de UI.
