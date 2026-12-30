# Paridade e lacunas — Dashboard 0.3.0 × planilha v1.0.0 (121 abas) / planilha completa (139 abas)

Atualizado em 30/12/2026. Este documento lista o que está implementado e o que
permanece parcial ou pendente; nada aqui deve ser lido como paridade total ou
homologação comercial.

## 1. Implementado e verificado (código + testes)

### 1.1 Núcleo de dados e regras

- **56 entidades / 15 módulos / 5 migrações** com CRUD, validação, IDs estáveis,
  opções/FKs, auditoria e permissões `0600`/`0700`.
- **Módulos:** CRM (4), Vendas (4), Compras (3), Estoque (4), Financeiro (5),
  Serviços (2), Produção (3), Fiscal gerencial (2), Projetos (2), Equipe (4),
  Marketing (1), Documentos (1), Templates (2), Kits e Operações (13),
  Configuração (6).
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
  OS/apontamentos, comissões, CRM e campanhas.

### 1.2 Planilha completa

- Template **139 abas** (121 oficiais + 18 biblioteca/operações + `CFG_DASHBOARD` +
  `EST_SALDOS_DASHBOARD`) e **25 gráficos**.
- Mapeamento **56/56 entidades → 68 abas** (`settings`→`CFG_DASHBOARD`,
  `stock_balances`→`EST_SALDOS_DASHBOARD`, `settlements`→`FIN_RECEBIMENTOS` e
  `FIN_PAGAMENTOS`).
- Exportação **XLSX nativo** (com dados/vazia), **ODS** e **PDF do workbook
  completo** (139 abas) via LibreOffice local em desktop; importação controlada de
  XLSX/ODS com pré-visualização, validação, confirmação, backup automático,
  transação e idempotência.
- Em **Android/iOS** o XLSX nativo é o formato completo (fórmulas/gráficos/139
  abas); ODS e PDF do workbook ficam indisponíveis no aparelho (sem LibreOffice) e
  a UI desabilita essas opções; relatórios PDF/CSV nativos funcionam.

### 1.3 Relatórios e backup

- **5 relatórios** (`vendas`, `financeiro`, `estoque`, `clientes`, `dre`) em JSON,
  CSV e PDF nativo; **55 modelos CSV**; página `/relatorios`.
- Backup SQLite (`VACUUM INTO` + ZIP + manifesto SHA-256), verificação,
  restauração com cópia pré-restauração e validação de integridade.
- Exportação/importação CSV/JSON por entidade.

### 1.4 Segurança, licença e atualizador

- API local em `127.0.0.1` com token por processo (header/cookie), validação
  Host/Origin, CSP, limites de corpo; download nativo via Tauri dialog/fs.
- Ativação por serial KVS1 Ed25519 offline, keyring público UOL de produção
  (`key_3b2af21d4909fc85`), privada somente em `.korvetlia-private/lm-prod/`.
- Identidade de dispositivo `uol-hw-v1`: desktop por IDs do SO; Android/iOS por
  identificador aleatório persistido no sandbox privado (sem IMEI/MAC/Android
  ID/IDFA/IDFV).
- Atualizador completo: feed assinado, keyring público próprio
  (`key_ef907f5edf4ed630`, privado fora do repositório), staging verificado,
  confirmação, backup, substituição atômica, rollback binário+banco, histórico e
  verificação no próximo início.

### 1.5 Builds de validação (não assinados)

- Desktop Tauri 2 (CI): Linux x86_64/ARM64 (`.deb`/`.rpm`/`.AppImage`), Windows
  x86_64 (NSIS/MSI), Windows ARM64 (NSIS), macOS Intel/Apple Silicon (`.dmg`).
- Mobile (CI): Android APK debug por ABI (debug keystore), APK/AAB release
  **não assinados**, smoke em emulador; iOS build de simulador/dispositivo **sem
  assinatura**.
- Evidências, hashes e limitações em `validation-builds-0.3.0.md` e
  `HOMOLOGATION.md`.

## 2. Lacunas que permanecem (não implementado ou não homologado)

### 2.1 Planilha e paridade fina

- **Fórmulas linha a linha:** o Dashboard não replica todas as fórmulas auxiliares
  da planilha; os dados exportados alimentam as fórmulas do template, mas
  divergências de arredondamento/rateios finos de tributos e DRE por competência
  ainda não foram homologadas linha a linha contra o recálculo oficial em todos os
  cenários.
- **Metas por período/vendedor:** usam parâmetros/ano, sem tabela dedicada.
- **Filiais e tabelas auxiliares:** não há entidade de filial nem edição completa
  de todas as listas auxiliares.
- **Validações brasileiras:** CPF/CNPJ/CEP/UF não têm validação completa de
  dígitos no backend.
- **Importação:** não exclui nem faz merge automático; lê apenas abas mapeadas;
  não importa fórmulas/gráficos/validações (recalculados pelo app de planilha).
- **Compatibilidade de arquivos:** homologação real apenas em LibreOffice Calc
  26.2 (Linux) + `calamine`; **Excel Desktop, OnlyOffice, WPS e apps móveis de
  planilha não foram homologados**. Arquivos grandes (139 abas, PDF ~17 MB) não
  foram testados em celulares de baixa memória.
- **ODS/PDF do workbook em mobile:** indisponíveis (exigem LibreOffice em
  desktop); alternativa é XLSX nativo/relatórios PDF nativos.

### 2.2 Desktop e mobile

- **Assinaturas comerciais ausentes:** Authenticode, Apple codesign/notarização,
  Android release keystore, provisioning profiles iOS e chave de release do
  updater no CI. Nenhum artefato atual é distribuível comercialmente.
- **Homologação real:** nenhum instalador Windows/macOS/Linux foi testado em GUI
  interativa completa em todos os sistemas/arquiteturas; Fedora, openSUSE, Arch e
  Linux Mint não foram testados em pacote; Windows 10 x64 e Windows 11 x64/ARM64
  não tiveram instalação/execução/atualização/desinstalação completas; macOS Intel
  e Apple Silicon não tiveram Gatekeeper/notarização/instalação completas.
- **Flatpak:** não implementado; avaliado como não sustentável neste ciclo
  (empacotamento de Node/pnpm/Rust/WebKit e runtime sem validação reproduzível);
  `.deb`/`.rpm`/`.AppImage` cobrem Linux por enquanto.
- **MSIX:** não gerado; NSIS + MSI cobrem Windows x64 e NSIS cobre ARM64.
- **macOS universal:** binários separados Intel/Apple Silicon; `.dmg` universal
  não gerado/testado.
- **Android:** sem keystore de release; sem publicação no Google Play; testes em
  dispositivo físico, tablet, dobra/rotação, teclado virtual, acessibilidade e
  baixa memória não executados; compartilhamento direto por folha Share não
  implementado (salvar via seletor nativo do sistema); sem teste de atualização
  pela Play Store.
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

- **Sem criptografia em repouso do SQLite** (texto claro sob permissões/sandbox do
  SO); backups ZIP não são criptografados.
- Sem limite de taxa/rate limit na API local; sem timeout configurável do legado
  `uol-agent`; sem testes de penetração/fuzzing externos.
- Sem autenticação multiusuário (single-user local; `ator` sempre `local`).
- Atualizador sem teste com feed HTTPS público/redirect malicioso em produção.
- Auditoria do License Manager ainda pendente em cenários não relacionados
  (múltiplos administradores/troca de senha, tabelas `activation_requests`/
  `support_cases` em backup, banco ~512 MiB, restauração Windows).

### 2.4 Publicação

- **Nenhuma tag nova, GitHub Release, pasta comercial nova ou deploy do site.**
- Website público continua sem links de download de artefatos não assinados;
  atualizar Downloads somente após assinatura + homologação + autorização.

## 3. Itens já entregues (contraste)

Banco SQLite/migrações; 56 entidades; 45 calculadoras; 16 templates; 11 kits (72
componentes) e execuções; dashboards executivo/produção/administrativo; exportação
XLSX/ODS/PDF do workbook; importação controlada; 5 relatórios + DRE + 55 modelos
CSV; backup/restauração; ativação por serial; atualizador com rede/staging/rollback;
segurança local; builds desktop/mobile de validação; CI com testes nativos em
Linux ARM64, Windows x64, macOS e smoke de pacote `.deb`.
