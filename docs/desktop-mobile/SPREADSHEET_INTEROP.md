# Intercâmbio com planilhas e arquivos — estado real (Dashboard 0.3.0)

## 1. O que existe

| Recurso | Estado | Onde |
|---|---|---|
| **Exportar planilha completa Korvetlia Suite** em XLSX (OOXML nativo) com dados ou vazia | **Implementado** | `POST /api/export/workbook` `{format:"xlsx", data_mode:"with_data"|"empty"}`; página `/planilha/exportar` |
| **Exportar planilha completa** em ODS (OpenDocument nativo via LibreOffice) com dados ou vazia | **Implementado** (requer `soffice` local; retorna 503 se ausente) | `POST /api/export/workbook` `{format:"ods", ...}`; mesma página |
| Template completo com **139 abas** (121 oficiais + 18 abas de biblioteca/operações/parâmetros/saldos exportados) | Implementado | `shared/dashboard/templates/KORVETLIA-SUITE-COMPLETO.xlsx` (gerado por `apps/korvetlia-suite-dashboard/scripts/build_export_template.py`) |
| Preservação de fórmulas, gráficos (25), validações, estilos e formatação condicional | Implementado (injeção de células apenas nas colunas de entrada mapeadas) | `src-tauri/src/workbook.rs`; `tests/workbook.rs` |
| **Importação controlada** de XLSX/ODS da planilha completa | Implementado | `POST /api/workbook/import/preview` e `POST /api/workbook/import/apply`; página `/planilha/importar` |
| Gate de licença para exportar/importar | Implementado | exige `valid == true` no status de licença (ativação por serial local ou status ACTIVE legado); retorna 403 `LICENSE_REQUIRED` |
| Mapeamento canônico Dashboard → planilha | Implementado | `shared/dashboard/workbook_mapping.json` (38 entidades, 66 abas mapeadas, colunas em letras) |
| Exportação CSV por entidade | Implementado | `GET /api/entities/:entity/export?format=csv` + botão CSV em Dados |
| Exportação JSON por entidade / total | Implementado | `GET /api/entities/:entity/export?format=json`, `GET /api/export/all` |
| Importação CSV/JSON por entidade | Implementado | `POST /api/entities/:entity/import` (simulação + confirmação + backup) |
| Exportação PDF | **Pendente** | — |

## 2. Planilha completa exportada

- **Estrutura:** 137 abas no arquivo final; inclui todos os módulos da planilha oficial (CRM, ERP, financeiro, comercial, estoque, dashboards, calculadoras, biblioteca) e os módulos de operações/biblioteca do Dashboard: `BIBLIOTECA`, `TPL_MODELOS`, `TPL_INSTANCIAS`, `KIT_BIBLIOTECA`, `KIT_COMPONENTES`, `KIT_EXECUCOES`, `OPS_FORMULARIOS`, `OPS_FORM_RESPOSTAS`, `OPS_CHECKLISTS`, `OPS_CHECKLIST_ITENS`, `OPS_POPS`, `OPS_BRIEFINGS`, `OPS_ROTEIROS`, `OPS_JORNADAS`, `OPS_PLANOS_ACAO`, `OPS_MANUAIS`.
- **XLSX nativo:** o template OOXML é aberto como ZIP; somente células de dados nas linhas a partir da linha 5 das abas mapeadas são substituídas, preservando fórmulas, gráficos, estilos, validações e o restante do XML. Células de data recebem número de série Excel e mantêm o estilo `DD/MM/AAAA` do template.
- **ODS nativo:** o XLSX preenchido é convertido por `soffice --headless --convert-to ods` (LibreOffice). Não é renomeação de extensão. O teste `ods_export_is_native_odf_when_libreoffice_available` verifica `mimetype` ODF, conteúdo em `content.xml` e reabertura/conversão de volta pelo LibreOffice.
- **Modos:** `with_data` injeta os registros reais das 38 entidades mapeadas (respeitando capacidades das abas e filtros); `empty` mantém a mesma estrutura funcional sem registros de negócio.
- **Independência:** a planilha exportada funciona offline, sem o Dashboard aberto, sem servidor, sem serial próprio, sem segunda ativação e sem expiração. Ela não é sincronizada automaticamente: alterações na planilha exigem importação controlada ou nova exportação.
- **Licenciamento:** componente incluído gratuitamente na licença comercial do Korvetlia Suite (`product_id korvetlia-suite`), pagamento único, licença vitalícia, atualizações gratuitas do mesmo produto. O painel `LICENCA` da planilha é apenas informativo; a verificação criptográfica do serial ocorre no Dashboard. A planilha não contém chave privada.

## 3. Importação controlada

1. **Seleção e formato:** a página `/planilha/importar` aceita `.xlsx` ou `.ods` e envia `file_base64`.
2. **Pré-visualização** (`POST /api/workbook/import/preview`): lê o arquivo com `calamine` 0.41, identifica as abas/colunas mapeadas, valida produto esqueleto/IDs/valores e executa a lógica de criação/atualização dentro de uma transação com **rollback** — nada é gravado. Retorna totais (criações, atualizações, sem alteração, erros), relatório por entidade, erros por linha/ID e avisos.
3. **Bloqueios:** IDs duplicados na planilha, valores inválidos, referências obrigatórias ausentes e campos derivados/somente-leitura geram erro e impedem a aplicação (`ok=false`, HTTP 422 no apply).
4. **Confirmação:** `POST /api/workbook/import/apply` exige `confirm: true` (sem confirmação → 422) e `preview.ok == true`.
5. **Backup automático:** antes de qualquer gravação é criado um backup local (`pre-import-planilha`) e retornado `backup_id`.
6. **Transação:** as criações/atualizações são aplicadas em uma única transação; qualquer falha faz rollback. Atualizações são somente nos campos alterados; nenhum registro é excluído silenciosamente.
7. **Auditoria/relatório:** registra `importar_planilha_completa` no `audit_log` e devolve relatório por entidade.
8. **Gate:** ambos os endpoints exigem licença ativa (`valid == true`); sem licença retornam 403 `LICENSE_REQUIRED`.

### 3.1 Limitações da importação

- Somente abas/colunas mapeadas em `workbook_mapping.json` (38 entidades). Registros em abas não mapeadas são ignorados na importação (permanecem na planilha).
- Não importa fórmulas, gráficos, validações ou macros: o Dashboard mantém seu próprio motor de regras; fórmulas da planilha são recalculadas pelo aplicativo de planilha.
- A importação não exclui registros (sem delete em massa) e não mescla históricos; conflitos são apresentados antes da confirmação.
- Valores monetários são convertidos para centavos; percentuais como fração decimal; datas Excel/ISO são normalizadas.
- ODS é lido via LibreOffice/calamine; formatos muito divergentes do template podem ser rejeitados com mensagem clara.

## 4. Mapeamento com a planilha

`shared/dashboard/workbook_mapping.json` contém:
- `sheets`: letras de coluna e capacidade de cada aba;
- `entities`: 38 entidades do Dashboard com suas abas-alvo, colunas (em letras), `first_row: 5`, filtros e campos booleanos.

Exemplos: `CRM_CLIENTES` ← `clients`; `VEN_PEDIDOS`+`VEN_ITENS` ← `orders`+`order_items` (com `__codigo_item` derivado de `id_produto`/`id_servico` e `__desconto_valor`); `FIN_RECEBER_AVULSO`/`FIN_PAGAR_AVULSO` ← `finance_titles`; `EST_MOVIMENTOS` ← `stock_movements`; `DOC_DOCUMENTOS` ← `documents`; `TPL_MODELOS`/`TPL_INSTANCIAS`/`KIT_*`/`OPS_*` ← biblioteca/operações.

## 5. Limitações e paridade

- Paridade **não é total**: 56 de 56 entidades exportam dados; 3 entidades do app não têm alvo de planilha (ver `PARITY_GAPS.md`). Dashboards do app não são escritos de volta na planilha (a planilha tem suas próprias fórmulas/dashboards).
- Recursos exclusivos do Dashboard (ativação criptográfica por serial, atualização automática assinada, biblioteca interativa de execução) não são módulos da planilha; estão documentados como funções da aplicação.
- A planilha oficial congelada `05_VERSOES_COMERCIAIS/v1.0.0/` não foi alterada; o template de exportação é derivado em `shared/dashboard/templates/` com 16 abas adicionais e painel `LICENCA` atualizado para o fluxo de serial.
- `Excel Desktop`, `OnlyOffice`, `WPS` e aplicativos móveis **não foram homologados** nesta máquina; a homologação real foi feita com LibreOffice Calc 26.2 (Linux) e leitura/escrita via `calamine` (XLSX/ODS).
- **Relatórios/PDF/modelos CSV:** relatórios gerenciais (`vendas`, `financeiro`, `estoque`, `clientes`) em JSON/CSV/PDF nativo e modelos CSV por entidade (`GET /api/models/csv`); não há PDF do workbook inteiro de 139 abas.
- PDF e os 14 modelos CSV continuam pendentes.
