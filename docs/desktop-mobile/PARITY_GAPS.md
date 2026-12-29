# Lacunas de paridade — o que ainda falta (versão 0.1.0)

Esta é a lista explícita e honesta do que **não** está pronto em relação (a) à planilha Korvetlia Suite v1.0.0 (121 abas) e (b) ao escopo completo de um dashboard desktop/mobile de longo prazo ("Prompt 2"). Nada aqui deve ser interpretado como implementado.

## 1. Lacunas frente à planilha v1.0.0

### 1.1 Entidades e automações ausentes
- **Automação venda → financeiro:** pedido faturado/entregue não gera parcelas em `finance_titles` automaticamente (o usuário lança os títulos ou usa a importação/CSV). O mesmo vale para compras recebidas → títulos a pagar.
- **Automação compra → estoque / venda → estoque:** compras recebidas e pedidos faturados não geram movimentos de estoque automaticamente; os movimentos são lançados manualmente (origem/ID de origem são apenas referências textuais).
- **Orçamentos (VEN_ORCAMENTOS) e metas por período/vendedor (VEN_METAS):** não há entidades próprias; orçamento = pedido com status "Orçamento"; metas = parâmetros anuais `CFG_META_FAT` / `CFG_META_MARGEM`.
- **Cotações de compra (COM_COTACOES), depósitos (EST_DEPOSITOS), inventário físico (EST_INVENTARIO):** não modelados. Transferência de estoque é neutra no saldo consolidado.
- **Financeiro avançado:** sem movimentos avulsos de caixa, transferências entre contas, orçamento empresarial previsto × realizado, DRE completo por competência.
- **Serviços:** sem apontamentos de horas/materiais (SRV_APONTAMENTOS) nem custo total/margem da OS.
- **Produção:** fichas técnicas (BOM), ordens de produção e consumos não existem.
- **Pessoas:** sem apontamento de horas, ausências e reembolsos; colaborador tem apenas custo mensal e contagem de tarefas.
- **Fiscal gerencial:** documentos fiscais e obrigações (FIS_DOCUMENTOS, FIS_OBRIGACOES) não existem.
- **Validações brasileiras:** CPF/CNPJ (dígitos verificadores), CEP, UF e máscaras não são validados no backend; há apenas validação de formato de e-mail e listas de opções.
- **Relatórios (REL_*):** não há os 4 relatórios da planilha; existem exportações CSV/JSON por entidade e o dashboard.
- **Marcadores de linha (`#` ranking, status calculados como colunas de planilha):** não aplicável; equivalentes derivados existem só para os campos listados em `DATA_MODEL.md`.

### 1.2 Dashboards
- DASH_PRODUCAO e DASH_ADMINISTRATIVO: **pendentes**.
- Os demais dashboards existem apenas como **recortes** dentro de `/api/dashboard` + página inicial (KPIs, séries de 6 meses, funil, top produtos, despesas por grupo, contas, últimos pedidos). Faltam filtros por empresa/filial/centro de custo/responsável/período, comparativos anuais e gráficos diários/semanais.

### 1.3 Intercâmbio
- **Sem XLSX/ODS/PDF.** Apenas CSV (UTF-8 com BOM, `;`) e JSON.
- Sem os 14 modelos CSV pré-formatados da planilha; a exportação JSON de cada entidade serve de modelo de colunas.
- Sem importação de dados diretamente dos arquivos `.xlsx/.ods` oficiais (os artefatos originais não foram alterados).

## 2. Lacunas de plataforma / produto

### 2.1 Desktop e mobile nativos
- **Sem shell Tauri compilado e sem instaladores** (Linux `.deb`/AppImage, Windows `.msi`/`.exe`, macOS `.dmg`). Este ambiente não tem WebKitGTK/GTK dev; a UI foi validada em Chrome headless e o runtime entregue é o servidor local Rust.
- **Sem app Android/iOS** (nem PWA instalável com service worker/offline cache — a UI é servida localmente pelo binário).
- Sem bandeja do sistema, auto-start, assinatura de código ou empacotamento.

### 2.2 Licenciamento UOL
- O app **não ativa** licença (não gera `.uolreq`, não importa `.uollic`), **não valida assinaturas** e **não bloqueia funcionalidades** por licença. Apenas consulta `uol-agent status` quando disponível e exibe o resultado; sem agente, mostra modo compatibilidade.
- Sem keyring público de produção embutido (não há chaves públicas/privadas no repositório).

### 2.3 Atualizador
- Sem cliente HTTP / chamadas a GitHub Releases; sem download, verificação de assinatura de artefato baixado, instalação ou rollback automático de binário.
- A chave pública embutida para `/api/updates/verify` é **de desenvolvimento** (seed fixa de teste). Não valida releases reais. O modo `desativada` não faz nenhuma chamada; `assistida`/`manual` apenas reportam que a verificação remota não está habilitada.

### 2.4 Segurança e operação
- **Sem autenticação/autorização**: qualquer processo local que alcance `127.0.0.1` pode chamar a API; `ator` no audit_log é sempre `local`. Adequado a uso single-user local, insuficiente para multiusuário.
- Sem criptografia do banco/backups em repouso (backups são ZIP com manifesto SHA-256, não criptografados).
- Sem limite de requisições, timeout de execução do `uol-agent` (um agente travado bloquearia a thread da requisição) ou log rotativo.
- CSP usa `style-src 'unsafe-inline'` (necessário a atributos de estilo dinâmicos do ECharts/React); scripts são sempre `'self'`.
- Sem testes de penetração/fuzzing; cobertura de testes concentrada nas regras de negócio e contratos de API.

### 2.5 Qualidade / i18n
- Textos apenas em pt-BR; moeda fixa BRL; sem suporte a outros idiomas/moedas.
- Frontend sem testes unitários de componentes (a verificação é typecheck + build + smoke visual CDP). Sem testes E2E de interação (clicar, preencher formulários) automatizados nesta passada.
- Acessibilidade básica (labels, foco visível, ARIA em diálogos/alertas), sem auditoria WCAG completa.

## 3. Itens do escopo original já entregues (para contraste)
Banco SQLite com migrações e seed; 41 entidades com CRUD/validação/FK; regras derivadas de pedidos, estoque, financeiro, CRM, compras, projetos, campanhas e documentos; dashboard com KPIs e gráficos reais; 45/45 calculadoras testadas por referência; 16 templates com instalação/personalização/rebase; 11 kits (72 componentes) com builder e execução ponta a ponta com checklist, formulário e relatório; backup/restore com SHA-256 e pré-restauração; export/import CSV/JSON com simulação, confirmação e backup automático; licença UOL via agente (com testes de agente falso); fundação do atualizador com Ed25519/SHA-256 e modos; CI; smoke de API 38/38 e visual 16/16.
