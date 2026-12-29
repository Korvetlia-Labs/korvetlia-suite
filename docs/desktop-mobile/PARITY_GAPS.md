# Lacunas de paridade — o que ainda falta (Dashboard 0.3.0)

Esta é a lista explícita e honesta do que **não** está pronto em relação (a) à planilha Korvetlia Suite v1.0.0 (121 abas) e à planilha completa exportada (137 abas) e (b) ao escopo completo de um dashboard desktop/mobile de longo prazo. Nada aqui deve ser interpretado como implementado.

## 0. Atualização da continuação 0.3.0 (paridade ampliada)

- **Novos módulos/entidades implementados com tabela, CRUD, validações e derivações:** `quotes` (cotações), `warehouses` (depósitos), `stock_counts` (inventário), `bom_items` (fichas técnicas), `production_orders` (ordens de produção com custo planejado/real, custo unitário, rendimento e variação), `production_consumptions`, `fiscal_documents` (tributos/alíquota), `fiscal_obligations` (situação/atraso), `timesheets` (custo/hora e custo total), `absences` (dias), `reimbursements`, `cash_movements` (efeito no caixa), `transfers` (validação de contas diferentes e efeito líquido), `budgets` (realizado/variação/atingimento), `service_time_entries` (horas/custo/resultado/margem da OS). `stock_movements` ganhou depósito/origem/destino/descrição/responsável.
- **Efeitos automáticos idempotentes via API/UI:** pedido faturado/entregue gera parcelas em `finance_titles` (respeitando `parcelas`/`primeiro_vencimento`, distribuindo centavos) e saídas de estoque por item Produto; compra Aprovada/Enviada/Recebida gera títulos a pagar e compra Recebida gera entrada de estoque com custo final rateado (frete/outras despesas). Ações ficam auditadas e não duplicam em reexecuções.
- **Mapeamento:** 56/56 entidades exportam dados (68 abas); `settings` → `CFG_DASHBOARD`, `stock_balances` → `EST_SALDOS_DASHBOARD`, `settlements` → `FIN_RECEBIMENTOS`/`FIN_PAGAMENTOS`; novos módulos mapeados para suas abas oficiais. Template com **139 abas**.
- **Relatórios, PDF e modelos CSV:** `GET /api/reports`, `/api/reports/:code?format=json|csv|pdf` (4 relatórios, PDF 1.4 nativo) e `/api/models/csv[/:entity]` (55 modelos de entidades físicas). Página `/relatorios`.
- **Dashboards:** `/api/dashboard` ganhou seções `producao` (ordens, rendimento, custos, BOMs, status) e `administrativo` (pessoas/folha/ausências/reembolsos, obrigações/documentos fiscais, orçamento previsto × realizado), exibidas na página inicial.
- **Segurança:** API local exige token de sessão por processo (cookie HttpOnly/SameSite=Strict ou header `X-Korvetlia-Token`), valida Host/Origin locais (anti-DNS-rebinding/CSRF), banco/diretório/backups com permissões restritas (`0600`/`0700`).
- **Licenciamento:** chave pública de produção `key_3b2af21d4909fc85` embutida; chave privada somente em `.korvetlia-private/lm-prod/`; backup de produção restaurado e emissão/ativação testadas.
- **Desktop Tauri 2:** shell em `apps/korvetlia-suite-dashboard/desktop/` com runtime local embutido, ícones e workflow `.github/workflows/dashboard-desktop.yml` para Linux x86_64/ARM64, Windows x86_64/ARM64 e macOS Intel/Apple Silicon (builds de validação não assinados; ver seção de plataformas).

## 1. O que foi fechado na versão 0.3.0

- **Ativação por serial textual** no Dashboard: gate de primeira execução, Computer ID copiável (`uol-hw-v1`), verificação Ed25519 offline, registro local `0600`, tela Minha Licença com modalidade vitalícia/sem expiração/pagamento único/atualizações vitalícias/componentes, recuperação de dispositivo via suporte.
- **Exportação da planilha completa** (`EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE`) em XLSX e ODS nativos, com dados ou vazia, 137 abas, fórmulas/gráficos/estilos preservados, sem segunda ativação.
- **Importação controlada** de XLSX/ODS com pré-visualização, validação, duplicidades/conflitos, confirmação, backup automático e aplicação transacional.
- **Páginas centrais**: Exportar planilha, Importar planilha, Minha Licença (substitui painel informativo), Documentos, Ajuda, Configurações, Backup, Atualizações, Auditoria.
- **License Manager administrativo**: serial KVS1 + CLI/API, auditoria própria de emissão de serial, permissão `0600` do backup externo, limpeza de temporários WAL/SHM na restauração.

## 2. Lacunas frente à planilha v1.0.0 (121 abas)

### 2.1 Entidades e automações ausentes
- **Automação venda → financeiro:** pedido faturado/entregue não gera parcelas em `finance_titles` automaticamente (o usuário lança títulos ou usa importação/CSV). O mesmo vale para compras recebidas → títulos a pagar.
- **Automação compra → estoque / venda → estoque:** compras recebidas e pedidos faturados não geram movimentos de estoque automaticamente.
- **Orçamentos (VEN_ORCAMENTOS) e metas por período/vendedor (VEN_METAS):** não há entidades próprias; orçamento = pedido com status "Orçamento"; metas = parâmetros anuais.
- **Cotações de compra, depósitos, inventário físico:** não modelados. Transferência de estoque é neutra no saldo consolidado.
- **Financeiro avançado:** sem movimentos avulsos de caixa, transferências entre contas, orçamento previsto × realizado, DRE completo por competência.
- **Serviços/Produção:** sem apontamentos de horas/materiais (SRV_APONTAMENTOS), fichas técnicas (BOM), ordens de produção e consumos.
- **Pessoas:** sem apontamento de horas, ausências e reembolsos.
- **Fiscal gerencial:** sem documentos/obrigações fiscais (FIS_DOCUMENTOS, FIS_OBRIGACOES); o Dashboard não substitui sistema fiscal oficial.
- **Validações brasileiras:** CPF/CNPJ, CEP, UF e máscaras não são validados integralmente no backend (há validação de e-mail e listas de opções).
- **Relatórios (REL_*):** não há os relatórios da planilha; existem exportações CSV/JSON, planilha completa e dashboard.

### 2.2 Dashboards
- DASH_PRODUCAO e DASH_ADMINISTRATIVO: pendentes.
- Os demais dashboards existem como recortes em `/api/dashboard` + página inicial; faltam filtros por empresa/filial/centro de custo/responsável/período, comparativos anuais e gráficos diários/semanais.

### 2.3 Intercâmbio
- **Exportação/importação da planilha completa:** implementada para todas as 56 entidades (68 abas). `settings` e `stock_balances` usam abas próprias; as automações detalhadas da planilha (fórmulas auxiliares, rateios específicos de tributos, inventário gerando ajuste automático, baixa de produção) ainda não são equivalentes linha a linha — permanecem parciais.
- **PDF:** implementado para os 4 relatórios gerenciais (`vendas`, `financeiro`, `estoque`, `clientes`); **não** há PDF do workbook completo de 139 abas. **Modelos CSV:** 55 modelos por entidade gerados dinamicamente (substituem os 14 modelos fixos com escopo maior).
- **Sem importação de fórmulas/gráficos/validações:** a importação lê apenas dados das abas mapeadas; fórmulas são recalculadas pelo aplicativo de planilha.
- **Sem exclusão/merge automático** na importação (decisão de segurança).
- **ODS depende de LibreOffice local** (`soffice`); sem LibreOffice o endpoint retorna 503 e a UI orienta usar XLSX.
- **Excel Desktop, OnlyOffice, WPS e apps móveis de planilha não foram homologados** nesta máquina; a homologação real foi LibreOffice Calc 26.2 (Linux) + leitura/escrita XLSX/ODS via `calamine`. Não há garantia de compatibilidade não testada.

## 3. Lacunas de plataforma / produto

### 3.1 Desktop e mobile nativos
- **Sem shell Tauri compilado e sem instaladores** (Linux `.deb`/AppImage, Windows `.msi`/`.exe`, macOS `.dmg`). Este ambiente não tem WebKitGTK/GTK dev; a UI foi validada em Chrome headless e o runtime entregue é o servidor local Rust + UI embutida.
- **Sem builds Windows x64/ARM64, Linux ARM64, macOS Intel/Apple Silicon, Android (ARM64/ARMv7/x86_64), iOS/iPadOS ARM64.** Nenhum artefato ARM foi gerado; um build x86_64 não é considerado equivalente.
- Sem PWA instalável com service worker/offline cache; sem bandeja do sistema, auto-start, assinatura de código ou empacotamento.

### 3.2 Licenciamento UOL
- **Chave de produção gerada e embutida:** `key_3b2af21d4909fc85` (pública em `shared/dashboard/uol-keyring.json`); chave privada e credenciais somente em `.korvetlia-private/lm-prod/` (`0600`, fora dos repositórios).
- **Ativação por serial:** implementada e testada com a chave de produção em ambiente controlado (restauração de backup → emissão → serial → ativação no Dashboard).
- **Recuperação/troca de dispositivo:** processo administrativo existe no License Manager (substituição/support cases), mas o fluxo de UI do cliente é "copiar código e contatar suporte"; sem autoatendimento.
- **Limitação offline:** suspensão/revogação administrativa não chega automaticamente a dispositivo sem internet.
- **Modo legado via `uol-agent`:** aceito como compatibilidade; não há timeout configurável na consulta ao agente.

### 3.3 Atualizador
- Sem cliente HTTP/chamadas a GitHub Releases; sem download, verificação de assinatura de artefato baixado, instalação ou rollback automático de binário. Modos `assistida`/`manual` apenas reportam que a verificação remota não está habilitada; `desativada` não faz chamadas.
- A chave pública embutida para `/api/updates/verify` é **de desenvolvimento**; não valida releases reais.
- Não há manifesto de release assinado nem artefatos publicados.

### 3.4 Segurança e operação
- **Sem autenticação/autorização** na API local: qualquer processo local que alcance `127.0.0.1` pode chamar a API; `ator` no audit_log é sempre `local`. Adequado a uso single-user local, insuficiente para multiusuário.
- Sem criptografia do banco/backups do Dashboard em repouso (backups são ZIP com manifesto SHA-256, não criptografados).
- Sem limite de requisições, timeout de execução do `uol-agent` ou log rotativo. CSP usa `style-src 'unsafe-inline'` (exigido por estilos dinâmicos ECharts/React); scripts são `'self'`.
- Sem testes de penetração/fuzzing externos.

### 3.5 Qualidade / i18n
- Textos apenas em pt-BR; moeda fixa BRL; sem outros idiomas/moedas.
- Frontend sem testes unitários de componentes; verificação por TypeScript strict, build Vite, smoke visual CDP (24 telas) e um fluxo manual CDP de ativação por serial + exportação. Não há suíte E2E automatizada de todos os cliques.
- Acessibilidade básica (labels, foco visível, ARIA em diálogos/alertas), sem auditoria WCAG completa.

## 4. Itens do escopo já entregues (para contraste)
Banco SQLite com migrações e seed; 41 entidades com CRUD/validação/FK; regras derivadas; dashboard com KPIs e gráficos reais; 45/45 calculadoras; 16 templates; 11 kits (72 componentes) com execução ponta a ponta; backup/restore com SHA-256 e pré-restauração; export/import CSV/JSON; **exportação da planilha completa XLSX/ODS com/sem dados e importação controlada**; **ativação por serial textual com Ed25519/Computer ID/Minha Licença**; backup/restauração `.uolbackup` do License Manager auditados; fundação do atualizador; CI; smoke de API 44/44 e visual 24/24.
