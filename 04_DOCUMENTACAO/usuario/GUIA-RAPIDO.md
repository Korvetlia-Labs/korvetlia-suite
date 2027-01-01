# GUIA RÁPIDO — KORVETLIA SUITE v1.0.0

> **Atualização do fluxo de licenciamento (Dashboard 0.3.0):** a ativação oficial do Korvetlia Suite é feita **exclusivamente no Dashboard**, digitando um **serial textual** recebido do suporte — sem importar `.uolreq`/`.uollic`. A planilha completa ODS/XLSX é incluída gratuitamente na mesma licença, funciona offline e **não exige segunda ativação**. As menções a `uol-agent`/`.uolreq`/`.uollic` nestes guias referem-se ao fluxo histórico/legado de administração; consulte `04_DOCUMENTACAO/licenciamento/ATIVACAO-PASSO-A-PASSO.md` e `docs/desktop-mobile/LICENSING.md`.

**KORVETLIA SUITE** · Gestão Empresarial Integrada · jonathandebritolabs@gmail.com · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.

## 1. Abrir
- Excel: `02_BUILD/excel/KORVETLIA-SUITE.xlsx`
- LibreOffice Calc: `02_BUILD/libreoffice/KORVETLIA-SUITE.ods`
- Para treinar sem dados reais, use `KORVETLIA-SUITE-DEMONSTRACAO.xlsx` (dados fictícios).

## 2. Configurar (15 minutos)
1. `00_CONFIG` → ajuste `DATA_REFERENCIA` (padrão =HOJE()), juros de mora, multa, comissão padrão, taxas de cartão/Pix/boleto, limites ABC, alertas e alíquotas estimadas.
2. `00_EMPRESAS`, `00_FILIAIS`, `00_CENTROS_CUSTO`, `00_CATEGORIAS`, `00_CONTAS`, `00_FORMAS_PAGTO` → cadastros básicos. Use IDs únicos (EMP-001, CC-001, CAT-REC...).
3. `VEN_PRODUTOS` e `VEN_SERVICOS` → catálogo (custo, preço, estoque mínimo/segurança).
4. `COM_FORNECEDORES` → fornecedores.
5. `CRM_LEADS` / `CRM_CLIENTES` → clientes e oportunidades.

## 3. Operar
- **Venda:** cabeçalho em `VEN_PEDIDOS` (data, cliente, parcelas, 1º vencimento, status) + itens em `VEN_ITENS` com o mesmo `ID_PEDIDO`. Status **Faturado** ou **Entregue** gera receita, parcelas em `FIN_RECEBER` e baixa de estoque dos produtos.
- **Recebimento:** `FIN_RECEBIMENTOS` com `ID_TITULO` (ex.: `PED-0001-01`), conta e valor. Pode ser parcial.
- **Compra:** uma linha por produto em `COM_COMPRAS`. Status **Recebida** dá entrada no estoque e no custo médio; **Aprovada/Enviada/Recebida** geram parcelas em `FIN_PAGAR`.
- **Pagamento:** `FIN_PAGAMENTOS` com `ID_TITULO` (ex.: `CMP-0001-01` ou `PAG-001`).
- **Despesas/receitas avulsas:** `FIN_PAGAR_AVULSO` / `FIN_RECEBER_AVULSO` (categoria financeira é obrigatória; o grupo da categoria define o DRE).
- **Caixa:** `FIN_MOV_CAIXA` (entradas/saídas avulsas), `FIN_TRANSFERENCIAS` (entre contas) e saldos iniciais em `00_CONTAS`.
- **Serviços:** `SRV_ORDENS` + `SRV_APONTAMENTOS`. **Projetos:** `PRJ_PROJETOS` + `PRJ_TAREFAS`.
- **Produção:** `PRO_FICHAS` + `PRO_ORDENS` + `PRO_CONSUMOS`.
- **Marketing:** `MKT_CAMPANHAS`; informe o ID da campanha em leads e pedidos.
- **Pessoas:** `PES_COLABORADORES`, `PES_HORAS`, `PES_AUSENCIAS`, `PES_REEMBOLSOS`.
- **Documentos/Fiscal:** `DOC_DOCUMENTOS`, `FIS_DOCUMENTOS`, `FIS_OBRIGACOES`.

## 4. Analisar
- `DASH_EXECUTIVO` e dashboards especializados (`DASH_*`): ajuste período e filtros na **linha 4**. Em branco = todos.
- `REL_VENDAS`, `REL_CLIENTES`, `REL_ESTOQUE`, `REL_FINANCEIRO`: rankings, aging, séries mensais (cada um tem período próprio).
- `FIN_DRE`, `FIN_FLUXO`, `FIN_FLUXO_DIARIO`, `FIN_ORCAMENTO`: demonstrativos gerenciais.
- `CALCULADORAS`: 45 calculadoras com memória de cálculo, exemplo e avisos. Edite apenas células brancas.

## 5. Cores e preenchimento
- **Branco** = entrada manual · **Cinza-prata** = fórmula (protegida) · **Destaque** = resultado · **Amarelo** = atenção/campo obrigatório vazio · **Vermelho** = erro/vencido/vínculo inexistente.
- IDs são únicos; nunca use o número da linha. Preencha a partir da primeira linha vazia. Não insira colunas no meio das tabelas.

## 6. Backup e importação
```bash
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py backup --planilha 02_BUILD/excel/KORVETLIA-SUITE.xlsx --destino 06_BACKUPS/
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py importar --planilha arquivo.xlsx --modelo clientes --arquivo clientes.csv --validar
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py importar --planilha arquivo.xlsx --modelo clientes --arquivo clientes.csv --aplicar --backup-dir 06_BACKUPS/
```
A importação valida antes, detecta duplicidades, preserva os dados existentes e nunca exclui registros automaticamente. Modelos em `01_PRODUCAO/KORVETLIA_SUITE/interfaces/modelos/`.

## 7. Licença
- `LICENCA` mostra estado, produto, ID, titular, validade, chave, dispositivo e mensagem.
- Ativação oficial no Dashboard 0.6.0 (offline, Ed25519), com assistente guiado: informe o serial comercial **KVS2** obtido no License Manager e clique em **GERAR SOLICITAÇÃO KVR**; envie o `.kvr` ao administrador, receba a autorização **KVA** individual (`.kva`), importe-a, confira os dados na revisão (pré-visualização sem gravar) e clique em **ATIVAR LICENÇA**. A Ajuda integrada traz busca, solução de problemas e glossário. A planilha completa não exige segunda ativação. O fluxo histórico `uol-agent`/`.uolreq`/`.uollic`/KVS1 não ativa as versões 0.5.0+.
- Sem agente/adaptador (inclusive mobile): painel apenas informativo, sem verificação criptográfica. Detalhes em `04_DOCUMENTACAO/licenciamento/LICENCIAMENTO.md`.

## 8. Onde buscar ajuda
- `00_AJUDA` (no arquivo) · `MANUAL-COMPLETO.md` · `SOLUCAO-DE-PROBLEMAS.md` · `COMPATIBILIDADE.md`.
- Suporte oficial: **jonathandebritolabs@gmail.com**.
