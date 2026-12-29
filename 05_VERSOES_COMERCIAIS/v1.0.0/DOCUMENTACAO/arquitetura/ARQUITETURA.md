# ARQUITETURA — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Visão geral

O Korvetlia Suite é um **software de gestão baseado em planilhas**, gerado a partir de um
**modelo lógico central** em Python. O produto final não depende do Python para
funcionar: os arquivos `.xlsx` e `.ods` contêm fórmulas nativas, validações, formatação
condicional, gráficos e navegação. O Python atua na **fabricação** do produto, na
documentação e na CLI opcional de intercâmbio.

```text
data_model/schema.json  ← exportado do modelo lógico (fonte: generators/kvgen/)
        │
        ├── geradores Python (kvgen) ──► KORVETLIA-SUITE.xlsx (openpyxl)
        │                                     │
        │                                     ├─► LibreOffice headless ──► KORVETLIA-SUITE.ods (recálculo real)
        │                                     └─► seed sintético + LO ──► DEMONSTRACAO (.xlsx/.ods recalculados)
        │
        ├── documentação gerada (dicionário, fórmulas, manual)
        └── testes (estruturais, fórmulas com recálculo real, ODS↔XLSX, edge cases, CLI)
```

## 2. Modelo lógico central (`01_PRODUCAO/KORVETLIA_SUITE/`)

| Componente | Responsabilidade |
|---|---|
| `generators/kvgen/model.py` | `Column`, `SheetDef`, `Validation`, `CF`, fábricas de regras condicionais (ID único, obrigatório, FK, status etc.) |
| `generators/kvgen/styles.py` | Design system: paleta grafite/prata/cromado, fontes, preenchimentos, bordas, formatos pt-BR, proteção sem senha |
| `generators/kvgen/layout.py` | Layout de colunas, tokens `{c:CHAVE}`, `{r}`, `{rng:ABA.CHAVE}`, `{cell:ABA.CHAVE}`, `{slot12}`, `{parcela12}` e resolução de fórmulas |
| `generators/kvgen/builder.py` | Escrita das planilhas de tabela: cabeçalho institucional, navegação, validações, CF, filtros, proteção, configuração de impressão/nomes definidos |
| `sheets_config.py`, `sheets_crm.py`, `sheets_sales.py`, `sheets_stock.py`, `sheets_fin.py`, `sheets_ops.py` | Definição declarativa das 68 tabelas (colunas, fórmulas, validações, capacidades, relações) |
| `sheets_fin_custom.py` | DRE, Fluxo mensal, Fluxo diário/semanal (matrizes e gráficos) |
| `reports.py` | REL_VENDAS, REL_CLIENTES, REL_ESTOQUE, REL_FINANCEIRO (rankings com helper `SMALL/MATCH`, aging, séries) |
| `calculators.py` | Definição das 45 calculadoras + construtor padrão (entradas/resultados/memória/interpretação/exemplo/avisos/fórmulas) + hub |
| `dashboards.py` | 11 dashboards com cartões de KPI, filtros opcionais via `SUMPRODUCT`, alertas, séries mensais e gráficos |
| `sheets_misc.py` | Capa, guia, licença, intercâmbio, painéis mobile |
| `generators/kvgen/build.py` e `generators/build_all.py` | Orquestração, exportação do schema/calculators_map, pipeline XLSX→ODS/demo |
| `generators/_vendor/` | openpyxl 3.1.5 + et_xmlfile 2.0.0 (MIT), com licenças preservadas |
| `interfaces/intercambio.py` + `interfaces/modelos/` | CLI de importação/exportação/backup/restauração e 14 modelos CSV |
| `configuration/`, `assets/branding/`, `data_model/calculators_map.json` | Configuração, logos originais/otimizados, mapa de células das calculadoras |

O `schema.json` (exportado a cada build) documenta planilhas, colunas, fórmulas,
validações, listas, parâmetros, calculadoras e dashboards. A documentação
`DICIONARIO-DE-DADOS.md`, `FORMULAS-E-CALCULADORAS.md`, `MODULOS-E-FUNCIONALIDADES.md` e
`MANUAL-COMPLETO.md` é gerada a partir dele, garantindo correspondência com a implementação.

## 3. Convenções do workbook

- **Linha 1:** faixa de título institucional (grafite, texto cromado).
- **Linha 2:** navegação (`◀ Início`) + descrição da planilha.
- **Linha 3:** espaçador; **linha 4:** cabeçalho das colunas; **dados a partir da linha 5**.
- **Colunas:** `input` (branco, editável), `config` (cinza claro, editável), `formula` (cinza-prata, bloqueada), `result` (destaque), `info` (informativa).
- **Proteção:** `SheetProtection` sem senha, com células de entrada desbloqueadas e fórmulas bloqueadas; permite autofiltro/ordenação. Não é criptografia.
- **IDs:** `ID_*`/`CODIGO` únicos; formatação condicional duplica em vermelho; FK inexistente em vermelho; obrigatório vazio em amarelo.
- **Datas:** `DATA_REFERENCIA` (nome definido) em `00_CONFIG!B5`, padrão `=TODAY()`, alterável. Nenhuma outra fórmula usa `TODAY()`.
- **Parâmetros:** nomes definidos `CFG_*` (juros, multa, comissão, taxas, limites ABC, alíquotas estimadas etc.).
- **Navegação:** hyperlinks internos nativos, sem links externos obrigatórios; 00_INICIO com 27 atalhos.
- **Impressão:** paisagem, ajustar à largura, títulos repetidos, rodapé Korvetlia.

## 4. Modelo de dados e fluxos de integração

```text
CRM_LEADS ──► CRM_CLIENTES ──► VEN_ORCAMENTOS ──► VEN_PEDIDOS (cabeçalho)
                                                   │                 │
                                                   ▼                 ▼
                                               VEN_ITENS ────► FIN_RECEBER (parcelas automáticas)
                                                   │                 │
                                                   ▼                 ▼
                                               EST_SALDOS ◄── FIN_RECEBIMENTOS ──► FIN_SALDOS_CONTAS
                                                   ▲                 │
COM_COMPRAS ──► FIN_PAGAR (parcelas) ──► FIN_PAGAMENTOS ─────────────┤
     │                                                               ▼
     └────► EST_SALDOS / custo médio                       FIN_FLUXO · FIN_DRE · Dashboards
PRO_FICHAS ──► PRO_ORDENS ──► PRO_CONSUMOS ──► EST_SALDOS
SRV_APONTAMENTOS ──► SRV_ORDENS ;  PRJ_TAREFAS ──► PRJ_PROJETOS / PES_COLABORADORES
CRM_LEADS.CAMPANHA + VEN_PEDIDOS.CAMPANHA ──► MKT_CAMPANHAS
```

- **Vendas:** `VEN_PEDIDOS` (cabeçalho, 500 linhas) + `VEN_ITENS` (1.500). Itens calculam descrição, custo (custo médio do produto / custo base do serviço), bruto, subtotal, lucro e margem; o cabeçalho agrega via `SUMIFS`. Status `Faturado`/`Entregue` gera `FATURADO="Sim"`, receita, parcelas e baixa de estoque.
- **Recebíveis automáticos:** `FIN_RECEBER` (6.000 linhas = 500 pedidos × 12 parcelas) usa `{slot12}`/`{parcela12}` e `INDEX(...,slot)` para derivar a parcela de cada pedido, com `EDATE` e arredondamento na última parcela. `FIN_RECEBER_AVULSO` cobre outras receitas. `FIN_RECEBIMENTOS` baixa títulos por `ID_TITULO`.
- **Compras/pagáveis:** `COM_COMPRAS` (500) recebidas entram no estoque e no custo médio; Aprovada/Enviada/Recebida geram `FIN_PAGAR` (6.000) por `EDATE`; `FIN_PAGAR_AVULSO` cobre despesas/custos/investimentos; `FIN_PAGAMENTOS` baixa títulos.
- **Estoque:** `EST_SALDOS` espelha `VEN_PRODUTOS` (600 linhas) e calcula compras recebidas + movimentos manuais + produção concluída − vendas faturadas − consumo em produção; custo médio ponderado das compras (fallback custo cadastrado); valor imobilizado; vendas 90 dias; cobertura; giro; ponto de reposição; alerta; ranking e ABC (classe pelo acumulado anterior: o item que cruza o limite fecha a classe). **Saldo consolidado por produto** (sem saldo segregado por depósito).
- **Inventário:** `EST_INVENTARIO` apura diferença contra `EST_SALDOS`, mas **não altera o saldo**; o ajuste é lançado em `EST_MOVIMENTOS` (Ajuste positivo/negativo) para trilha auditável.
- **Produção:** `PRO_FICHAS` (BOM) → custo planejado; `PRO_CONSUMOS` → custo real e baixa de componentes; `PRO_ORDENS` concluída → entrada de acabados.
- **Financeiro gerencial:** `FIN_DRE` (competência: pedidos faturados + despesas avulsas do grupo Despesa + tributos estimados por `CFG_ALIQ_SIMPLES`), `FIN_FLUXO` (mensal, realizado + saldo em aberto por vencimento), `FIN_FLUXO_DIARIO` (diário + resumo semanal), `FIN_ORCAMENTO` (previsto x realizado), `FIN_SALDOS_CONTAS` (por conta).
- **Dashboards:** usam `SUMPRODUCT` para filtros opcionais que tratam campos em branco como "todos" e evitam erros com células de fórmula vazias; séries mensais em blocos visíveis de base de cálculo; gráficos nativos.
- **Relatórios:** rankings com colunas de rank únicas (`COUNTIFS` + desempate por código) e `SMALL`/`MATCH`; aging por faixas de vencimento; séries mensais.

Capacidades e limites por planilha: ver `DICIONARIO-DE-DADOS.md`.

## 5. Por que XLSX + ODS a partir do mesmo modelo

- O gerador produz o **XLSX oficial** com openpyxl (controle fino de fórmulas, validações, CF, gráficos, hyperlinks, proteção, nomes definidos).
- O **ODS oficial** é obtido por conversão real no LibreOffice headless a partir do mesmo XLSX, preservando fórmulas nativas, validações, CF, gráficos e hyperlinks e calculando valores. Não é renomeação de extensão (`mimetype` OpenDocument, `content.xml` com 121 tabelas e ~300 mil `table:formula`).
- O pipeline `build_all.py` também gera a demonstração sintética e suas versões recalculadas (XLSX/ODS), usadas em testes e capturas.
- Limitação assumida: diferenças de renderização entre Excel e LibreOffice não são elimináveis; ver `COMPATIBILIDADE.md`.

## 6. Desempenho

- 121 planilhas, ~300 mil fórmulas, arquivo XLSX ~5,5 MB e ODS ~3,9 MB.
- Build completo (XLSX + ODS + demo + recálculos) ~4,6 min nesta máquina (LibreOffice 26.2, 8 GB RAM; pico ~1,7 GB no LibreOffice).
- Sem funções voláteis além de `TODAY()` central; sem referências de coluna inteira; intervalos pré-dimensionados; `SUMIFS`/`COUNTIFS` em vez de varreduras dinâmicas; `SUMPRODUCT` apenas em dashboards/relatórios (linhas de 500–1.500).
- Em computadores modestos: recomenda-se 64 bits e fechar outros arquivos pesados; a abertura inicial pode levar dezenas de segundos.

## 7. Licenciamento no produto

- `01_PRODUCAO/UOL_LICENSING/` contém apenas o lado cliente: adaptadores VBA/Basic, schemas, contrato, documentação e testes de fluxo; o License Manager permanece em repositório próprio e privado.
- `LICENCA` (células C6:C16 / nomes `LIC_*`) é o ponto de integração dos adaptadores; sem Agent/adaptador é modo compatibilidade informativo.
- A fronteira de segurança é explícita: nenhuma chave privada no produto; verificação criptográfica somente pelo Agent.

## 8. Decisões arquiteturais registradas (ADRs resumidas)

| ID | Decisão | Motivo | Consequência |
|---|---|---|---|
| ADR-01 | Planilha nativa sem macros obrigatórias | Offline First, compatibilidade, segurança | Automação limitada a fórmulas; algumas ações são manuais (ex.: lançar ajuste após inventário) |
| ADR-02 | Um arquivo único integrado (121 abas) | Evitar fragmentação; integração por fórmulas | Arquivo grande; mobile exige painéis específicos |
| ADR-03 | ODS via LibreOffice a partir do XLSX do mesmo modelo | Garantir ODS nativo com gráficos/fórmulas sem duplicar gerador | Dependência de LibreOffice no build; diferenças de renderização possíveis |
| ADR-04 | Parcelas automáticas derivadas (500×12) | Integrar pedidos/compras ao financeiro sem macros | Tabelas derivadas de 6.000 linhas cada; limites documentados |
| ADR-05 | `DATA_REFERENCIA` centralizada | Desempenho e testes determinísticos | Usuário deve atualizar/ajustar a data se quiser "hoje" |
| ADR-06 | Filtros opcionais via `SUMPRODUCT` | Tratar branco como "todos" e evitar erros com células vazias | Fórmulas mais longas; desempenho adequado para as linhas atuais |
| ADR-07 | Saldo consolidado por produto (sem saldo por depósito) | Simplificar modelo e manter desempenho | Depósitos são registrados em movimentos; transferências não alteram saldo total |
| ADR-08 | Inventário não altera saldo automaticamente | Evitar efeitos duplicados e manter trilha | Usuário lança ajuste em EST_MOVIMENTOS |
| ADR-09 | ABC pelo acumulado anterior | Evitar que o maior item (>80%) seja classificado como B | Classe A inclui o item que cruza o limite; documentado nas calculadoras e no dicionário |
| ADR-10 | Licença/SLA e docs legais como minutas | Não há revisão jurídica profissional no ambiente | Revisão profissional recomendada antes de contratar |
| ADR-11 | Especificação UOL externa ausente | Arquivo não fornecido | Implementação segue contrato técnico consolidado; pendência registrada |
