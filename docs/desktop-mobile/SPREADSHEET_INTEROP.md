# Intercâmbio com planilhas e arquivos — estado real (Dashboard 0.4.0)

## 1. O que existe

| Recurso | Estado | Onde |
|---|---|---|
| **Exportar planilha completa** em XLSX (OOXML nativo) com dados ou vazia | **Implementado** | `POST /api/export/workbook` `{format:"xlsx", data_mode:"with_data"|"empty"}`; página `/planilha/exportar` |
| **Exportar planilha completa** em ODS (OpenDocument nativo) com dados ou vazia | **Implementado em desktop e mobile, sem LibreOffice** | Template ODS embutido (`shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.ods`); injeção em `content.xml` preservando fórmulas/gráficos/validações/estilos |
| **Exportar PDF do workbook completo** (139 abas) | **Implementado em desktop e mobile, sem LibreOffice** | PDF nativo (`reports::render_text_pdf`) com rótulos/dados por aba; fórmulas/gráficos ficam no XLSX/ODS; relatórios PDF nativos trazem indicadores calculados |
| Template completo com **139 abas** (121 oficiais + 18 de biblioteca/operações/parâmetros/saldos) | Implementado | `KORVETLIA-SUITE-COMPLETO.xlsx` e `KORVETLIA-SUITE-COMPLETO.ods` em `shared/dashboard/templates/` |
| Preservação de fórmulas, gráficos (25), validações, estilos e formatação condicional | Implementado (injeção apenas nas células de entrada mapeadas) | `src-tauri/src/workbook.rs`; `tests/workbook.rs` |
| **Importação controlada** de XLSX/ODS da planilha completa | Implementado | `POST /api/workbook/import/preview` e `/apply`; página `/planilha/importar` |
| Gate de licença para exportar/importar | Implementado | exige licença ativa; retorna 403 `LICENSE_REQUIRED` |
| Mapeamento canônico Dashboard → planilha | Implementado | `shared/dashboard/workbook_mapping.json` (**58 entidades, 68 abas mapeadas**) |
| Exportação/importação CSV/JSON por entidade | Implementado | rotas `/api/entities/:entity/export|import`, `/api/export/all` |
| Relatórios JSON/CSV/PDF + 57 modelos CSV | Implementado | `reports.rs`; `GET /api/reports`, `/api/models/csv` |

## 2. Planilha completa exportada

- **Estrutura:** 139 abas no arquivo final (inclui `BIBLIOTECA`, `CFG_DASHBOARD`,
  `EST_SALDOS_DASHBOARD`, `00_FILIAIS`, `VEN_METAS`, biblioteca/operações etc.).
- **XLSX nativo:** o template OOXML é aberto como ZIP; somente células de dados
  mapeadas (linha 5+) são substituídas, preservando fórmulas, gráficos, estilos,
  validações e o restante do XML.
- **ODS nativo:** o template ODS é aberto como ZIP; `content.xml` é reescrito
  apenas nas células mapeadas, respeitando repetições de linhas/colunas, com
  preservação de fórmulas, objetos/gráficos, validações e `mimetype` ODF (primeira
  entrada, sem compressão). Não é renomeação de extensão e não usa LibreOffice.
- **PDF nativo:** gera um PDF 1.4 paginado com as 139 abas (título, rótulos e
  dados preenchidos por linha); não recalcula fórmulas/gráficos, que permanecem
  no XLSX/ODS. Para DRE/indicadores calculados, usar os relatórios PDF.
- **Modos:** `with_data` injeta os registros reais das 58 entidades mapeadas;
  `empty` mantém a estrutura sem registros de negócio.
- **Independência:** a planilha exportada funciona offline, sem o Dashboard, sem
  servidor, sem serial próprio, sem segunda ativação e sem expiração. Alterações
  exigem importação controlada ou nova exportação.
- **Licenciamento:** incluída gratuitamente na licença comercial (`product_id
  korvetlia-suite`), pagamento único, vitalícia, atualizações gratuitas do mesmo
  produto. O painel `LICENCA` da planilha é informativo; a verificação
  criptográfica do serial ocorre no Dashboard.

## 3. Importação controlada

1. A página `/planilha/importar` aceita `.xlsx` ou `.ods` e envia `file_base64`.
2. **Pré-visualização:** lê com `calamine`, valida abas/colunas/IDs/valores em
   transação com rollback e retorna totais/erros por linha/entidade.
3. **Bloqueios:** IDs duplicados, valores inválidos, FKs ausentes e campos
   derivados geram erro e impedem a aplicação.
4. **Confirmação:** `confirm: true` obrigatório; backup automático
   (`pre-import-planilha`) antes de gravar; aplicação em transação única.
5. **Auditoria:** registra `importar_planilha_completa` e relatório por entidade.
6. **Gate de licença:** ambos os endpoints exigem licença ativa.

### 3.1 Limitações da importação

- Somente abas/colunas mapeadas (58 entidades); abas não mapeadas são ignoradas.
- Não importa fórmulas, gráficos, validações ou macros; o Dashboard mantém seu
  próprio motor de regras.
- Não exclui registros nem mescla históricos; conflitos são mostrados antes.
- Valores monetários convertidos para centavos; percentuais como fração; datas
  Excel/ISO normalizadas; ODS lido via `calamine` (sem LibreOffice).

## 4. Mapeamento com a planilha

`workbook_mapping.json` contém `sheets` (colunas/capacidade) e `entities` (58
entidades com abas-alvo, colunas, `first_row: 5`, filtros e booleanos). Exemplos:
`CRM_CLIENTES` ← `clients`; `VEN_PEDIDOS`/`VEN_ITENS` ← `orders`/`order_items`;
`VEN_METAS` ← `sales_goals`; `00_FILIAIS` ← `branches`;
`FIN_RECEBER_AVULSO`/`FIN_PAGAR_AVULSO` ← `finance_titles`;
`EST_MOVIMENTOS` ← `stock_movements`; `DOC_DOCUMENTOS` ← `documents`;
`TPL_*`/`KIT_*`/`OPS_*` ← biblioteca/operações.

## 5. Limitações e paridade

- Paridade **não é total** em fórmulas finas/rateios fiscais; 58/58 entidades
  exportam dados (algumas entidades podem ter múltiplos alvos/filtros ou colunas
  derivadas não importáveis). Detalhes em `PARITY_GAPS.md`.
- Recursos exclusivos do Dashboard (ativação criptográfica, atualizador, execução
  interativa de kits) não são módulos da planilha.
- `05_VERSOES_COMERCIAIS/v1.0.0/` permanece congelada e intocada.
- `Excel Desktop`, `OnlyOffice`, `WPS` e apps móveis de planilha **não foram
  homologados**; a homologação de arquivo foi feita com LibreOffice Calc 26.2
  (Linux) + `calamine`.
