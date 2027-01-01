# CHANGELOG — KORVETLIA SUITE

# CHANGELOG — Korvetlia Suite

## [0.6.0] — 2027-01-01 — keyring sincronizado, ativação guiada, ajuda integrada e ambiente operacional reinicializado

- **Keyring público 0.6.0** idêntico ao exportado pelo License Manager 1.2.0: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED e `key_0d4fd685edbeda4f` RETIRED (âncoras públicas históricas).
- **Ativação guiada** no Dashboard (boas-vindas → obter licença → KVR → KVA → conferir com `preview-kva` sem gravar → ativar → concluído), mensagens de erro explicativas e **Ajuda integrada** pesquisável com glossário.
- **License Manager 1.2.0**: reset operacional controlado/idempotente (`RESET-OPERATIONAL-DATA`), âncoras históricas `RETIRED` sem chave privada, guia rápido de primeiro uso e ajuda contextual.
- **Reinicialização operacional autorizada** sem a senha antiga: banco anterior arquivado com backup, novo administrador (credencial 0600 fora do Git), nova chave ACTIVE e chaves antigas preservadas como públicas históricas/revogada; reset oficial e backup/restauração validados.
- **Testes**: Dashboard 85/85 Rust, License Manager 148/148, smoke 69/69 API + 25/25 telas reais, E2E real com keyring embutido **20/20** (inclui preview e persistência após reinício).
- Release `v0.6.0` multiplataforma (IPA iOS não assinado rotulado), documentação, capturas reais e website atualizados. A release `v0.5.0` permanece preservada.

## [0.5.0] — 2027-01-01 — licenciamento offline KVS2/KVR/KVA e correção do seletor nativo

- Novo licenciamento offline por instalação: KVS2 (licença/cota finita configurável), KVR (solicitação exclusiva da instalação), KVA (autorização individual Ed25519) e KRL (revogação offline assinada/monotônica).
- Dashboard 0.5.0 rejeita KVS1 e chaves antigas; keyring público embutido contém somente `key_0d4fd685edbeda4f` (ACTIVE).
- License Manager 1.1.0: tela Autorizações KVA, importação KVR, emissão/revogação KVA, cota por licença, exportação KRL, migração SQLite v2, backup/restauração.
- Correção `plugin:dialog|save not allowed by ACL` (capability Tauri com origem remota local e permissões explícitas de diálogo/fs).
- Exportações reais XLSX/ODS/PDF/CSV/JSON e relatórios validadas; release `v0.5.0` multiplataforma com IPA iOS não assinado; documentação e website atualizados.


Formato baseado em Keep a Changelog (pt-BR). Datas no formato AAAA-MM-DD.
Versões comerciais congeladas em `05_VERSOES_COMERCIAIS/` não são alteradas.

## [Não lançado] — 2026-12-30 — Dashboard 0.4.0 (candidato a release comercial; não publicado)

### Adicionado
- **Assinatura Android de release:** Gradle lê `keystore.properties` temporário (0600) materializado dos secrets `ANDROID_KEYSTORE_*`; APK universal/por ABI e AAB assinados e verificados com `apksigner`/`jarsigner` (fail-closed se os secrets existirem e a assinatura faltar). O keystore não é versionado e é removido do runner em `always()`.
- **Validações brasileiras no backend:** CPF/CNPJ com dígitos verificadores (clientes, leads, fornecedores, empresas e filiais) e CEP (8 dígitos, com/sem hífen); dados de demonstração ajustados para documentos válidos.
- **Rate limiting local:** API `/api/*` com janela deslizante (300 req/10 s), resposta `429` JSON + `Retry-After`, testado em unidade e via HTTP real.
- **Backups criptografados opcionais:** Argon2id + XChaCha20-Poly1305 com autenticação, salt/nonce aleatórios, verificação de senha/adulteração e retrocompatibilidade com backups v1; UI/API aceitam senha opcional. Temp de snapshot/restauração em diretório 0700 com arquivo 0600 e limites de tamanho contra ZIP bomba.
- **ODS e PDF nativos multiplataforma (desktop e mobile):** `shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.ods` embutido; exportação ODS injeta os dados no `content.xml` preservando 139 abas/fórmulas/gráficos/validações sem LibreOffice; PDF do workbook completo é gerado nativamente (139 abas com rótulos/dados; DRE/indicadores calculados ficam nos relatórios PDF nativos). UI mobile deixou de desabilitar ODS/PDF.
- **Paridade funcional:** entidade `branches` (`00_FILIAIS`) e `sales_goals` (`VEN_METAS`) com `id_empresa`/`id_filial` em pedidos e compras; metas calculam realizado por vendedor/ano/mês; DRE gerencial ganhou visão de **competência** (data do pedido e emissão do título) e **caixa** (liquidações/pagamentos), com colunas de resultado/margem.
- **Segurança de dependências:** `rusqlite` 0.44 (`libsqlite3-sys` 0.41), `zip` 9.10.1, `echarts` 6.1.0 e `react-router-dom` 7.18.8; `cargo audit` sem vulnerabilidades (apenas aviso de manutenção do `chrono`) e `pnpm audit --prod` sem achados; job de auditoria adicionado ao CI.
- **Automação de release comercial:** `.github/workflows/dashboard-release.yml` fail-closed por tag `v*` (preflight de todos os segredos, build/assinatura Linux/Windows/macOS/Android/iOS, SBOM, hashes, manifesto do atualizador assinado, GitHub Release, Google Play e upload App Store Connect); scripts `check_release_readiness.py`, `verify_release_artifacts.py`, `build_update_manifest_payload.py`.
- **Documentação e créditos:** 479 crates Rust únicos no `THIRD_PARTY_NOTICES.md`; documentos de homologação/segurança/paridade atualizados.

### Estado
- Versão 0.4.0 é **candidata a release**; nenhuma tag/GitHub Release/loja foi publicada e o website continua sem links fictícios.
- Bloqueios externos: certificados Authenticode, Apple Developer/provisioning/notarização, conta Google Play/service account, App Store Connect, segredo da chave privada do atualizador no CI e homologação física/GUI. O keystore Android de release está presente nos secrets do repositório.
- **Banco SQLite em repouso:** permanece sem criptografia de página (SQLCipher não adotado nesta rodada); backups podem ser criptografados com senha e todo o banco/dados seguem sob permissões 0600/0700/sandbox. Limitação declarada em `docs/desktop-mobile/SECURITY.md`.

## [Não lançado] — 2026-12-30 — Dashboard 0.3.0: compatibilidade multiplataforma, atualizador completo e builds mobile de validação

### Adicionado
- Reconciliação idempotente de efeitos de pedidos/compras, ajuste automático de inventário e baixa/entrada de produção.
- Atualizador com feed assinado, keyring próprio (`key_ef907f5edf4ed630`), staging verificado, confirmação, backup, rollback binário+banco e histórico.
- Shell Tauri 2 mobile (Android/iOS), plugins nativos de arquivo, identidade de instalação persistida, viewport/UX mobile, projeto Android versionado, Info.ios.plist.
- Workflows CI mobile e desktop ampliados: APKs debug por ABI, APK/AAB release não assinados, emulador Android, simulador iOS, testes nativos Linux ARM64/Windows x64/macOS, smoke `.deb`.
- Documentação de assinaturas/credenciais, SBOM atualizado (473 crates Rust únicos + npm + Gradle), website atualizado (139 abas/estado real).

### Pendente
- Assinaturas comerciais, homologação real em dispositivos físicos/GUI/distros, publicação de releases/deploy e feed HTTPS oficial do atualizador; nada não assinado foi publicado.

## [Não lançado] — 2026-12-29 — Dashboard 0.3.0 (continuação): paridade ampliada, UOL de produção, segurança e Tauri 2

### Adicionado
- **15 novas entidades/tabelas** (produção, fiscal gerencial, pessoas, cotações, depósitos, inventário, caixa/transferências/orçamento, apontamentos) totalizando **56 entidades/15 módulos/5 migrações**, com derivações de custo/rendimento/variação, tributos, situação fiscal, custo/hora, ausências, reembolsos, orçamento e efeitos de caixa/transferências.
- **Efeitos automáticos idempotentes** via API/UI: pedidos faturados/entregues → parcelas e saídas de estoque; compras Aprovada/Enviada/Recebida → títulos a pagar; compras Recebidas → entrada de estoque com custo final rateado.
- **Planilha completa 139 abas**, mapeamento 56/56 entidades (68 abas), `CFG_DASHBOARD`, `EST_SALDOS_DASHBOARD`, `settlements`→recebimentos/pagamentos.
- **Relatórios** JSON/CSV/**PDF nativo** (vendas, financeiro, estoque, clientes), **55 modelos CSV**, página `/relatorios`, dashboards de produção e administrativo.
- **Segurança local:** token de sessão por processo (cookie HttpOnly/SameSite=Strict ou header `X-Korvetlia-Token`), validação Host/Origin locais, permissões `0600`/`0700` em banco/backups.
- **UOL de produção:** chave pública `key_0d4fd685edbeda4f` embutida; privada apenas em `.korvetlia-private/lm-prod/`; backup restaurado e emissão/ativação validadas.
- **Tauri 2:** shell desktop + ícones + workflow multiplataforma de validação (Linux x86_64/ARM64, Windows x86_64/ARM64, macOS Intel/Apple Silicon), sem assinatura/publicação.

### Pendente
- Resultado/ajustes finais dos builds Tauri no CI; builds mobile Android/iOS; assinaturas; atualizador com rede/download/rollback; releases oficiais; homologação Excel/OnlyOffice/WPS/mobile; paridade fina de fórmulas.

## [Não lançado] — 2026-12-29 — Dashboard 0.3.0 (em desenvolvimento, não publicado): ativação por serial e planilha completa ODS/XLSX

> **Não é release oficial publicada.** Versão do app `0.3.0`; nenhuma tag/instalador/artefato foi publicado; `05_VERSOES_COMERCIAIS/v1.0.0/` permanece congelada e inalterada. Detalhes em `docs/desktop-mobile/CHANGELOG.md` e `docs/desktop-mobile/LICENSING.md`.

### Adicionado
- **Ativação por serial textual (KVS1)** no Dashboard: gate de primeira execução com Computer ID copiável (`uol-hw-v1`), campo de serial, `ATIVAR LICENÇA`, validação Ed25519 offline, registro local `0600` e tela **Minha Licença** (vitalícia, sem expiração, pagamento único, atualizações vitalícias gratuitas, componentes, computador autorizado, datas e versões). Cliente não importa `.uollic`/`.uolreq`.
- **Exportação da planilha completa Korvetlia Suite** em XLSX e ODS nativos, com dados ou vazia: 137 abas, fórmulas/gráficos/validações/estilos preservados, sem segunda ativação, funciona offline e de forma independente; planilha incluída gratuitamente na licença.
- **Importação controlada** de XLSX/ODS com pré-visualização, validação, detecção de duplicidade/conflito, confirmação, backup automático, transação e relatório por entidade.
- **Páginas** Exportar/Importar planilha, Documentos, Ajuda e Configurações; painel `LICENCA` do template atualizado para o fluxo vigente.
- **License Manager privado:** serial KVS1 + auditoria própria da emissão; backup externo 0600; limpeza de temporários WAL/SHM na restauração (commit `87e3250`).
- Verificação: **45 testes de integração** Rust no Dashboard + unitários; clippy/fmt OK; `pnpm build` OK; **44/44 smoke API**; **24/24 telas** smoke visual; fluxo CDP real de ativação por serial + exportação XLSX.

### Pendente
- Chave/keyring UOL de produção; builds Tauri/instaladores multiplataforma (Windows x64/ARM64, Linux x86_64/ARM64, macOS Intel/Apple Silicon, Android ARM64/ARMv7/x86_64, iOS/iPadOS ARM64) com assinatura e homologação; atualizador com rede/download/rollback; releases GitHub e downloads reais no site.
- Paridade total Dashboard × planilha (lacunas em `docs/desktop-mobile/PARITY_GAPS.md`), PDF, homologação Excel/OnlyOffice/WPS/mobile.

## [Não lançado] — 2026-12-29 — Dashboard 0.1.0: fundação local em Rust + SQLite + React (paridade parcial)

### Adicionado
- **Aplicativo Dashboard** em `apps/korvetlia-suite-dashboard/` (runtime local: servidor HTTP `127.0.0.1` em Rust + SQLite embutido + UI React/Vite embutida no binário; **sem shell Tauri compilado**, sem instaladores nativos e sem app mobile nesta build), metadados em `shared/dashboard/` e CI somente leitura em `.github/workflows/dashboard-ci.yml`.
- **Banco/migrações:** SQLite WAL, `foreign_keys=ON`, `busy_timeout`, 4 migrações versionadas, seed idempotente (44 tabelas, 71 índices), auditoria; 41 entidades em 13 módulos com CRUD genérico schema-driven, validação, IDs TEXT estáveis e dinheiro em centavos.
- **Regras derivadas em Rust:** pedidos/itens, compras/fornecedores, estoque a partir de movimentos, financeiro com liquidações parciais/aging/inadimplência, saldo de contas, pipeline CRM, clientes, projetos/tarefas, campanhas (CPL/CAC/ROI/ROAS), documentos, prazos de OS; dashboard executivo com KPIs reais e gráficos ECharts.
- **45/45 calculadoras** do `schema.json` com motor seguro, memória, interpretação e avisos; **16 templates** integrados com instalar/personalizar/duplicar/rebase/desinstalar; **11 kits** (72 componentes) + biblioteca de 63 componentes e execução ponta a ponta com checklist/evidências, formulários, progresso, atraso e relatório.
- **Backup/restauração** SQLite (`VACUUM INTO` + ZIP + manifesto SHA-256 + `pre-restore` + `integrity_check`), importação/exportação CSV/JSON com simulação/confirmação/backup, licença UOL informativa via `uol-agent` (mesmo `product_id: korvetlia-suite`), fundação do atualizador (manifesto Ed25519/SHA-256, modos assistida/manual/desativada, sem rede).
- **Documentação:** `docs/desktop-mobile/` (paridade, arquitetura, modelo de dados, interoperabilidade, mobile, licenciamento, atualizador, releases, rollback, backup, migrações, segurança, privacidade, compatibilidade, testes, build, troubleshooting, avisos de terceiros, changelog e lacunas) + 16 screenshots reais + `THIRD_PARTY_NOTICES.md` do app; SBOM consolidado em `04_DOCUMENTACAO/engenharia/SBOM-E-DEPENDENCIAS.md`.
- **Verificação independente:** `cargo fmt --check` OK; `cargo clippy --locked --all-targets -- -D warnings` OK; `cargo test --locked` **37/37**; `pnpm build` OK; `scripts/smoke.sh` **38/38 API** e **16/16 telas** sem erros de console/overflow.

### Pendente (não alegado como pronto — ver `docs/desktop-mobile/PARITY_GAPS.md`)
- Paridade total com as 121 abas (geração automática de parcelas/estoque, cotações, depósitos, inventário, produção, fiscal, pessoas, transferências/orçamento, DRE completo, relatórios, dashboards produção/admin), XLSX/ODS/PDF e modelos CSV.
- Shell Tauri compilado, instaladores Windows/macOS/Linux empacotados, apps Android/iOS, assinatura de código e releases oficiais.
- Atualizador com rede/download/instalação/rollback e chave de produção; ativação/validação criptográfica de licença no app (permanece no `uol-agent`); autenticação local, criptografia em repouso e testes E2E interativos de UI.
- Site ainda não anuncia o Dashboard como disponível; publicação/deploy depende de autorização expressa e builds oficiais.

## [Não lançado] — 2026-12-29 — Atualizações vitalícias e gratuitas do mesmo produto + Termo Particular (privado)

### Adicionado
- **Termo Particular de Licença de Uso Vitalícia do Korvetlia Suite** em `.docx` e `.pdf` na pasta privada local `.korvetlia-private/comercial/contratos/` (fora dos três repositórios Git; não versionar/publicar): campos editáveis para LICENCIANTE/LICENCIADO (PF/PJ), pagamento único, licença vitalícia sem prazo de expiração, preço negociado individualmente, direito vitalício e gratuito às atualizações e novas releases do mesmo produto, separação de suporte técnico personalizado/consultoria/treinamento/desenvolvimento sob encomenda, cláusulas de PI, ativação/reinstalação, dados/backup, responsabilidades, encerramento, assinaturas/testemunhas/aceite eletrônico e fundamentação na Lei nº 9.609/1998 (arts. 4º, 6º, 7º, 8º e 9º). Classificado como **MINUTA PARA REVISÃO JURÍDICA**.

### Alterado
- **Direito às atualizações:** toda licença passa a incluir **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas**, sem pagamento adicional — correções e atualizações de segurança, melhorias e novas funcionalidades, novas releases e versões principais, evoluções das planilhas ODS/XLSX, do Dashboard desktop/mobile e dos demais componentes oficiais. Mudança de numeração, arquitetura, interface ou tecnologia não é considerada automaticamente produto novo; produtos independentes não estão incluídos; não há obrigação de periodicidade/quantidade mínima nem de desenvolvimento; na ausência de novas atualizações, o cliente continua podendo usar a última versão licenciada, sem expiração da licença pelo decurso do tempo. O direito não pode ser reduzido, restringido ou retirado unilateralmente.
- **Serviços separados:** suporte técnico personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos e não decorrem do direito às atualizações; observa-se o art. 8º da Lei nº 9.609/1998 quanto aos serviços técnicos complementares na validade técnica da versão.
- Documentos atualizados: `EULA.md` (v0.4), `LICENSE-PROPRIETARIA.md` (v0.4), `juridico/LICENCA-VITALICIA-E-SERVICOS.md` (v1.1), `juridico/ATUALIZACOES-E-SUPORTE.md` (v1.2), `CONTRATO-BASE-DE-LICENCIAMENTO.md`, `ENCERRAMENTO-E-RECUPERACAO.md`; política comercial/condições gerais/suporte (v1.2), modelos de proposta/orçamento/pedido/aceite/termo de licenciamento (v1.2), procedimento de negociação, `SUPORTE.md`, `TERMOS-DE-USO.md`, `MATERIAIS-INSTITUCIONAIS.md`; governança, `README.md`, `PROJECT_STATUS.md`, índice e relatório final.
- **Website (repo separado):** `licenciamento.html` com seção de atualizações vitalícias e gratuitas e regras de mesmo produto/serviços separados; `faq.html`, `index.html`, `termos.html`, `sobre.html`, `documentacao.html` e CTAs atualizados; validador com seção 12 ampliada para 224 verificações (total **17.508 verificações, 0 falhas**).
- **PDV/License Manager (docs):** nota de política comercial atualizada (sem alteração de código).

### Não alterado
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece congelada e intacta (mantém redação histórica sobre modalidade temporária). Nenhum código de produto/License Manager foi alterado nesta atualização; suíte do produto reexecutada: **100/100 aprovados, 0 falhas (230,4 s)**.

## [Não lançado] — 2026-12-29 — Condição comercial oficial: pagamento único e licença vitalícia

### Adicionado
- `04_DOCUMENTACAO/juridico/LICENCA-VITALICIA-E-SERVICOS.md`: política específica de pagamento único, licença vitalícia sem prazo de expiração e documentação separada de nove itens (direito vitalício de utilização, atualizações do produto, correções de segurança, novas funcionalidades, grandes atualizações de versão, suporte técnico, manutenção, compatibilidade com novos sistemas operacionais e disponibilidade dos downloads/procedimentos de recuperação), com regra de não retirada unilateral de direitos incluídos e vedação de cobranças futuras/atualização paga não autorizada.

### Alterado
- **Condição comercial:** pagamento único + licença vitalícia; sem mensalidade, anuidade, renovação periódica obrigatória ou cobrança recorrente; sem planos/assinaturas. Preço definido individualmente, com valor total exato e condições de pagamento informados na proposta antes da aceitação e registrados no contrato; a ausência de tabela pública não significa ausência de preço.
- **Frase comercial padrão:** “Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.” substituída em documentos, modelos e site.
- `EULA.md` (v0.3), `LICENSE-PROPRIETARIA.md` (v0.3), `04_DOCUMENTACAO/juridico/CONTRATO-BASE-DE-LICENCIAMENTO.md`, `ATIVACAO-E-DISPOSITIVOS.md`, `ATUALIZACOES-E-SUPORTE.md` (v1.1), `ENCERRAMENTO-E-RECUPERACAO.md`, `USO-PERMITIDO.md`.
- **Pacote comercial:** `POLITICA-COMERCIAL.md` (v1.1), `CONDICOES-GERAIS.md` (v1.1), `POLITICA-DE-SUPORTE-E-ATUALIZACOES.md` (v1.1), `PROCEDIMENTO-DE-NEGOCIACAO.md` (v1.1), modelos de proposta, orçamento, pedido/contratação, aceite e termo de licenciamento atualizados para pagamento único, licença vitalícia, valor total exato e itens de serviços documentados separadamente; `SUPORTE.md`, `TERMOS-DE-USO.md` e `MATERIAIS-INSTITUCIONAIS.md` alinhados.
- **Licenciamento e protocolo (documentação):** `LICENCIAMENTO.md`, `UOL-PROTOCOLO.md`, `ATIVACAO-PASSO-A-PASSO.md`, `01_PRODUCAO/UOL_LICENSING/docs/`, `schemas/README.md`, `keys/README.md`, `00_REFERENCIAS/LICENCIAMENTO/UOL-CONTRATO-TECNICO.md` e docs do License Manager esclarecem licença comercial vitalícia sem expiração; `expires_at`/estado `EXPIRED` permanecem apenas por compatibilidade/legado/testes.
- **Privacidade:** retenção/ROPA ajustados para licença vitalícia (retenção não depende de expiração automática).
- **Governança:** auditoria, pendências, revisão jurídica, matriz de consistência, relatório final e índice atualizados; `PROJECT_STATUS.md` reflete a condição oficial e o resultado do site (**19 páginas, 17.490 verificações, 0 falhas**).
- **Website (repo separado):** nova frase comercial no rodapé das 19 páginas e CTAs; remoção de “perpétua/temporária”; nova seção de pagamento único/licença vitalícia e nove cards de direitos/serviços em `licenciamento.html`; FAQ, index, sobre, termos e documentação atualizados; validador com seção 12 (206 verificações).

### Não alterado
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece congelada e intacta; seus artefatos mantêm a redação histórica sobre modalidade temporária, identificada como legado. Nenhum código do License Manager foi alterado (o suporte técnico a `expires_at` permanece por compatibilidade/legado/testes).

## [Não lançado] — 2026-12-29 — Prompt Zero: governança, jurídico, LGPD, comercial, PI e segurança

### Adicionado
- **Governança:** `AUDITORIA-GERAL.md`, `PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`, `RELATORIO-DE-REVISAO-JURIDICA.md`, `MATRIZ-DE-CONSISTENCIA.md`, `RELATORIO-FINAL-PROMPT-ZERO.md`, `INDICE-DE-DOCUMENTOS.md`.
- **Fontes normativas:** `FONTES-CONSULTADAS.md` e `INVENTARIO-NORMATIVO.md` (Leis 9.609/1998, 9.610/1998, 13.709/2018 atualizada pela 15.352/2026, 8.078/1990, Decreto 7.962/2013, Código Civil, Marco Civil, ANPD/INPI; aplicabilidade B2B/B2C).
- **Jurídico:** contrato-base de licenciamento, uso permitido, redistribuição, engenharia reversa nos limites legais, cópias e instalação, ativação e dispositivos, atualizações e suporte, encerramento e recuperação (8 documentos).
- **Comercial:** condições gerais, política de suporte e atualizações, procedimento de negociação, modelos de proposta, orçamento, pedido/contratação, termo de aceite, termo de licenciamento e materiais institucionais.
- **Privacidade/LGPD (10 documentos):** política de privacidade, avisos do site e do licenciamento, inventário de dados pessoais, ROPA, política de cookies, retenção, procedimento de incidentes, atendimento a direitos dos titulares e modelo de DPA.
- **Segurança:** política de segurança da informação, política de chaves/credenciais, procedimento de resposta a incidentes e inventário de segredos/repositórios.
- **Propriedade intelectual e terceiros:** política de PI, relatório preliminar de pesquisa de marca (sem afirmação de registro; sem uso de ®) e SBOM consolidado (`SBOM-E-DEPENDENCIAS.md`).

### Alterado
- `LICENSE-PROPRIETARIA.md` e `EULA.md` revisados: licença compartilhada entre interfaces do mesmo produto (`korvetlia-suite`), sem nova compra por interface; estados de documento; limites legais do art. 6º/8º da Lei 9.609/1998; dados cadastrais como placeholder; frase comercial padronizada.
- `POLITICA-COMERCIAL.md` revisada com a frase obrigatória “Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.”, ausência de preço/plano público e remissão aos modelos.
- `README.md` e `PROJECT_STATUS.md` atualizados com o Prompt Zero, visibilidade oficial (produto e site públicos; License Manager privado) e nova validação do site.
- **Website (repo separado):** rodapé e páginas principais com a frase comercial obrigatória; licença compartilhada entre interfaces; privacidade/termos com controlador/DPO como `[PREENCHER — DADO NÃO INFORMADO]`, transferência internacional e retenção em definição; seção de documentos legais em `documentacao.html`; validador com seção 12 → 19 páginas, 17.378 verificações, 0 falhas.

### Não alterado
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece congelada e inalterada (`sha256sum -c SHA256SUMS.txt` OK).

## [1.0.0] — 2026-12-29

### Adicionado
- **Planilha integrada** com 121 abas: 68 tabelas de dados/configuração, 11 dashboards, 4 relatórios, 3 demonstrativos financeiros customizados, hub + 45 calculadoras e 7 abas institucionais/de interface.
- Módulos completos: CRM, Vendas/Comercial, Compras/Fornecedores, Estoque/Logística, Financeiro (receber, pagar, caixa/bancos, transferências, fluxo mensal/diário/semanal, DRE gerencial, orçamento), Serviços/Operações, Produção, Marketing, Pessoas, Documentos, Fiscal gerencial, Relatórios, Calculadoras, Intercâmbio/backup/mobile/licença.
- **45 calculadoras empresariais** independentes com entradas, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas documentadas.
- Modelo lógico central (`schema.json`), gerador Python, pipeline XLSX→ODS com recálculo real no LibreOffice, demonstração sintética recalculada.
- **Identidade visual Korvetlia** (logos originais, paleta grafite/prata/cromado, design system) aplicada ao workbook, ao License Manager e ao website.
- **CLI `intercambio.py`** com 14 modelos CSV UTF-8, validação prévia (tipos, listas, CPF/CNPJ, e-mail, obrigatórios, FKs, duplicidades), aplicação sem exclusão, backup automático, exportação CSV/XLSX/ODS/PDF/JSON, backup ZIP com manifesto/SHA-256 e restauração verificada.
- **UOL lado cliente**: painel `LICENCA`, adaptadores Excel VBA e LibreOffice Basic, schemas JSON, documentação e testes de fluxo; sem chaves privadas.
- Documentação completa (README, manual, guia rápido, dicionário de dados, fórmulas e calculadoras, módulos, arquitetura, compatibilidade, matriz de compatibilidade, segurança e privacidade, licenciamento, política comercial, termos de uso, EULA, suporte, instalação, solução de problemas, testes, histórico, roadmap, status, licenças de terceiros, pendências de referência).
- Licença proprietária e avisos: `PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.`; contato oficial jonathandebritolabs@gmail.com.
- Testes automatizados com recálculo real (LibreOffice 26.2), casos-limite de calculadoras, ODS↔XLSX, CLI/backup e validações de segurança estrutural.
- Versão comercial congelada `v1.0.0` com hashes SHA-256 e manifesto.

### Alterado (reestruturação do repositório)
- O conteúdo antigo do repositório `korvetlia-suite` (aplicativo Python/Kivy e artefatos móveis) foi removido da branch principal por meio de commit de substituição, preservando o histórico Git, tags antigas e backup espelho privado local. A documentação desta versão refere-se exclusivamente à nova realidade (software de gestão baseado em planilhas).
- Repositórios separados: `korvetlia-suite` (produto), `korvetlia-suite-license-manager` (administrativo/UOL) e `korvetlia-suite-website` (site institucional), cada um com Git próprio.

### Limitações conhecidas
- Excel Desktop, OnlyOffice, WPS Office e aplicativos móveis não testados neste ambiente (matriz de compatibilidade registra).
- Adaptadores de licenciamento revisados por inspeção, não executados em runtime neste ambiente.
- Especificação UOL externa não fornecida; implementação segue contrato técnico consolidado (registrado em `PENDENCIAS-REFERENCIA.md`).
- Saldo de estoque consolidado por produto (não por depósito); inventário não ajusta saldo automaticamente (ajuste via `EST_MOVIMENTOS`).
- Pendências do website: capturas reais de produto (a inserir nesta release), domínio oficial (sitemap/canonical) e revisão jurídica das minutas legais.
- Licença pública de produção do UOL: deve ser gerada em ambiente administrativo protegido (nenhuma chave privada foi embarcada).
