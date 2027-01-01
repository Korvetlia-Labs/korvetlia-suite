# Paridade e lacunas — Dashboard 0.4.0 × planilha v1.0.0 (121 abas) / planilha completa (139 abas)

Atualizado em 30/12/2026. Este documento lista o que está implementado e o que
permanece parcial ou pendente; nada aqui deve ser lido como paridade total ou
homologação comercial.

## 1. Implementado e verificado (código + testes)

### 1.1 Núcleo de dados e regras

- **58 entidades / 15 módulos / 6 migrações** com CRUD, validação, IDs estáveis,
  opções/FKs, auditoria e permissões `0600`/`0700`.
- **Módulos:** CRM (4), Vendas (5, inclui `sales_goals`), Compras (3), Estoque (4),
  Financeiro (5), Serviços (2), Produção (3), Fiscal gerencial (2), Projetos (2),
  Equipe (4), Marketing (1), Documentos (1), Templates (2), Kits e Operações (13),
  Configuração (7, inclui `branches`).
- **Efeitos automáticos reconciliados** via API/UI:
  - Pedido Faturado/Entregue gera/atualiza parcelas (`TIT-<pedido>-NN`) e saídas
    de estoque (`MOV-<pedido>-NN`); edição de pedido/item atualiza valores,
    quantidades e datas; parcelas excedentes não liquidadas são removidas;
    títulos já liquidados são preservados e marcados como cancelados; mudar para
    status sem receita remove os efeitos; excluir pedido/item limpa/reconcilia.
  - Compra Aprovada/Enviada/Recebida gera/atualiza títulos a pagar; Recebida gera
    entrada com custo final rateado; edição/cancelamento/exclusão reconcilia.
  - Inventário (`stock_counts`) com status `Ajustado` gera **movimento único** de
    ajuste positivo/negativo (`MOV-<id>-AJ`); reabrir/cancelar remove; reajustar
    recria sem duplicar.
  - Ordem de produção `Concluída` gera **entrada do produto acabado** (custo real
    por unidade) e **baixa dos componentes** (consumos reais registrados ou, sem
    eles, BOM × quantidade produzida com perdas); cancelar remove e reexecutar
    recria de forma idempotente; exclusão limpa.
- **Derivações:** totais de pedidos/itens, custo médio/estoque por movimentos,
  títulos/liquidações/aging, saldos por conta (liquidações + caixa +
  transferências), custo/hora, ausências, reembolsos, orçamento, tributos,
  obrigações fiscais, BOM, produção (custo planejado/real, rendimento, variação),
  OS/apontamentos, comissões, CRM, campanhas e **metas por vendedor/ano/mês**
  (`realizado`, `atingimento`, `falta`).
- **Validações brasileiras no backend:** CPF/CNPJ com dígitos verificadores
  (clientes, leads, fornecedores, empresas, filiais) e CEP (8 dígitos, com/sem
  hífen) em clientes; erros 422 estruturados.
- **Filiais:** entidade `branches` (`00_FILIAIS`) vinculada a `companies`; pedidos e
  compras possuem `id_empresa`/`id_filial` com FK validada e exportação para as
  colunas do template.

### 1.2 Planilha completa

- Template **139 abas** (121 oficiais + 18 biblioteca/operações + `CFG_DASHBOARD` +
  `EST_SALDOS_DASHBOARD`) e **25 gráficos**; templates XLSX e ODS embutidos.
- Mapeamento **58/58 entidades → 68 abas** (`settings`→`CFG_DASHBOARD`,
  `stock_balances`→`EST_SALDOS_DASHBOARD`, `settlements`→`FIN_RECEBIMENTOS` e
  `FIN_PAGAMENTOS`, `branches`→`00_FILIAIS`, `sales_goals`→`VEN_METAS`).
- Exportação **XLSX nativa**, **ODS nativo** (injeção no `content.xml` do template
  ODS, preservando fórmulas/gráficos/validações/estilos, **sem LibreOffice**) e
  **PDF nativo do workbook completo** (139 abas com rótulos/dados preenchidos,
  gerador PDF interno, **sem LibreOffice**); funciona em desktop e mobile.
- Importação controlada de XLSX/ODS com pré-visualização, validação, confirmação,
  backup automático, transação e idempotência.
- PDF nativo do workbook é uma visualização das células preenchidas; fórmulas,
  gráficos e recálculo permanecem no XLSX/ODS, e os relatórios PDF nativos (DRE
  competência+caixa, vendas, financeiro, estoque, clientes) trazem indicadores
  calculados.

### 1.3 Relatórios e backup

- **5 relatórios** (`vendas`, `financeiro`, `estoque`, `clientes`, `dre`) em JSON,
  CSV e PDF nativo; **57 modelos CSV**; página `/relatorios`.
- **DRE gerencial mensal** com regime de **competência** (data do pedido para
  receita/CMV; `data_emissao` de títulos a pagar para despesas) e regime de
  **caixa** (liquidações/pagamentos por data efetiva), com resultado e margens
  conferidos em teste.
- Backup SQLite (`VACUUM INTO` + ZIP + manifesto SHA-256), verificação,
  restauração com cópia pré-restauração e validação de integridade.
  **Criptografia opcional de backup** (Argon2id + XChaCha20-Poly1305) com
  detecção de senha errada/adulteração e compatibilidade v1; limites de tamanho
  contra ZIP bomba.
- Exportação/importação CSV/JSON por entidade.

### 1.4 Segurança, licença e atualizador

- API local em `127.0.0.1` com token por processo (header/cookie), validação
  Host/Origin, CSP, limites de corpo, **rate limiting** (300 req/10 s, HTTP 429 +
  `Retry-After`); download nativo via Tauri dialog/fs.
- Ativação offline KVS2 → KVR → KVA (Ed25519) com cota finita por licença, revogação por KRL e keyring público embutido (idêntico ao exportado pelo License Manager 1.2.0: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED histórica, `key_0d4fd685edbeda4f` RETIRED histórica), privada somente no banco operacional do LM.
- Identidade de dispositivo `uol-hw-v1`: desktop por IDs do SO; Android/iOS por
  identificador aleatório persistido no sandbox privado (sem IMEI/MAC/Android
  ID/IDFA/IDFV).
- Atualizador completo: feed assinado, keyring público próprio
  (`key_ef907f5edf4ed630`, privado fora do repositório), staging verificado,
  confirmação, backup, substituição atômica, rollback binário+banco, histórico e
  verificação no próximo início.
- Dependências auditadas: `cargo audit` sem vulnerabilidades (aviso de manutenção
  do `chrono`), `pnpm audit --prod` sem achados; `rusqlite` 0.44/`libsqlite3-sys`
  0.41 e `zip` 9.10.1.

### 1.5 Builds e automação comercial

- Desktop Tauri 2 (CI): Linux x86_64/ARM64 (`.deb`/`.rpm`/`.AppImage`), Windows
  x86_64 (NSIS/MSI), Windows ARM64 (NSIS), macOS Intel/Apple Silicon (`.dmg`).
- Mobile: Android APK debug por ABI, **APK universal/por ABI e AAB release
  assinados** quando os secrets `ANDROID_KEYSTORE_*` estão presentes (o pipeline
  falha se a assinatura estiver ausente); iOS simulador/dispositivo sem assinatura
  (sem conta Apple).
- Workflow `dashboard-release.yml` fail-closed por tag `v*`: preflight de todos os
  segredos, builds assinados por SO, SBOM, SHA-256, manifesto do atualizador
  assinado, GitHub Release, Google Play e upload App Store Connect; scripts de
  prontidão/verificação de artefatos. **Ainda não executado com sucesso porque
  faltam credenciais externas.**

## 2. Lacunas que permanecem (não implementado ou não homologado)

### 2.1 Planilha e paridade fina

- **Fórmulas linha a linha / rateios fiscais finos:** o Dashboard não replica
  todas as fórmulas auxiliares da planilha; não há rateio fiscal fino por item ou
  centro de custo nem homologação linha a linha contra o recálculo oficial em
  todos os cenários.
- **Orçamento como entidade própria:** pedidos usam status `Orçamento`; não há
  entidade separada de orçamento/proposta. Metas existem por vendedor/mês/ano; não
  há metas por filial ou por família de produto.
- **Validações brasileiras:** CPF/CNPJ/CEP implementados; validação completa de
  inscrição estadual, CNPJ alfanumérico (novo padrão) e endereço/UF não.
- **Importação:** não exclui nem faz merge automático; lê apenas abas mapeadas;
  não importa fórmulas/gráficos/validações (recalculados pelo app de planilha).
- **Compatibilidade de arquivos:** homologação real apenas em LibreOffice Calc
  26.2 (Linux) + `calamine`; **Excel Desktop, OnlyOffice, WPS e apps móveis de
  planilha não foram homologados**. Arquivos grandes (139 abas, PDF nativo) não
  foram testados em celulares de baixa memória.
- **PDF do workbook:** nativo e offline, mas não é renderização visual idêntica ao
  LibreOffice/Excel; fórmulas/gráficos não são recalculados dentro do PDF (use
  XLSX/ODS para isso ou os relatórios PDF calculados).

### 2.2 Desktop e mobile

- **Assinaturas comerciais ausentes:** Authenticode Windows, Apple
  codesign/notarização/provisioning, Android Play publishing (keystore de release
  presente nos secrets), chave privada do atualizador no CI e contas Google
  Play/App Store Connect. Nenhum artefato desktop/IOS atual é distribuível
  comercialmente; o workflow de release permanece bloqueado no preflight.
- **Homologação real:** nenhum instalador Windows/macOS/Linux foi testado em GUI
  interativa completa em todos os sistemas/arquiteturas; Fedora, openSUSE, Arch e
  Linux Mint não foram testados em pacote; Windows 10 x64 e Windows 11 x64/ARM64
  não tiveram instalação/execução/atualização/desinstalação completas; macOS Intel
  e Apple Silicon não tiveram Gatekeeper/notarização/instalação completas.
- **Flatpak:** não implementado; MSIX não gerado; macOS universal não gerado.
- **Android:** keystore de release configurado; sem conta Google Play/service
  account; testes em dispositivo físico, tablet, dobra/rotação, teclado virtual,
  acessibilidade e baixa memória não executados; sem folha Share dedicada.
- **iOS/iPadOS:** sem assinatura/provisioning/TestFlight/App Store; sem teste em
  dispositivo físico; build de simulador/dispositivo sem assinatura é validação
  técnica, não distribuível.
- **Atualizador:** o fluxo testado substitui um binário alvo e restaura banco;
  execução de instaladores empacotados do SO (MSI/NSIS/DMG/DEB) e elevação de
  privilégio não foram integradas/homologadas; feed HTTPS oficial não existe.
- **UX/acessibilidade:** auditoria WCAG completa, leitor de tela, navegação por
  teclado em todos os fluxos, testes de orientação/teclado em aparelhos reais não
  concluídos.

### 2.3 Segurança e operação

- **Banco SQLite ativo sem criptografia de página** (texto claro sob permissões/
  sandbox do SO); backups só são criptografados se o usuário informar senha.
- Sem autenticação multiusuário (single-user local; `ator` sempre `local`).
- Sem pentest ou campanha externa de fuzzing; há testes de limites/entradas
  malformadas e auditoria de dependências. Sem timeout configurável no legado
  `uol-agent`.
- Atualizador sem teste com feed HTTPS público/redirect malicioso em produção.
- Auditoria do License Manager ainda pendente em cenários não relacionados
  (múltiplos administradores/troca de senha, tabelas `activation_requests`/
  `support_cases` em backup, banco ~512 MiB, restauração Windows).

### 2.4 Publicação

- **Nenhuma tag nova, GitHub Release, pasta comercial nova ou release em loja foi
  publicada.** A versão 0.4.0 está preparada como candidata; o website continua sem
  links de artefatos não assinados. A publicação depende das credenciais externas
  listadas em `SIGNING.md` e da homologação real.

## 3. Itens já entregues (contraste)

Banco SQLite/migrações (6); 58 entidades; 45 calculadoras; 16 templates; 11 kits
(72 componentes) e execuções; dashboards executivo/produção/administrativo;
exportação XLSX/ODS/PDF nativos do workbook em desktop e mobile; importação
controlada; 5 relatórios + DRE competência/caixa + 57 modelos CSV;
backup/restauração (com senha opcional); ativação por serial; atualizador com
rede/staging/rollback; rate limiting; validações CPF/CNPJ/CEP; filiais e metas;
segurança local; builds desktop/mobile de validação; pipeline de release
fail-closed; CI com testes nativos em Linux ARM64/Windows x64/macOS e smoke `.deb`.
