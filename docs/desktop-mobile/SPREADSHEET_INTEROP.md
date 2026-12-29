# Intercâmbio com planilhas e arquivos — estado real (0.1.0)

## 1. O que existe

| Recurso | Estado | Onde |
|---|---|---|
| Exportação **CSV** por entidade | Implementado | `GET /api/entities/:entity/export?format=csv` + botão "CSV" em Dados |
| Exportação **JSON** por entidade | Implementado | `GET /api/entities/:entity/export?format=json` |
| Exportação total **JSON** | Implementado | `GET /api/export/all` + botão "Exportar tudo (JSON)" em Backup |
| Importação **CSV/JSON** por entidade com validação, simulação, confirmação e backup automático | Implementado | `POST /api/entities/:entity/import` + botão "Importar" em Dados |
| XLSX / ODS / PDF | **Pendente** | — |
| Importar diretamente `.xlsx`/`.ods` oficiais | **Pendente** | — |
| Modelos CSV pré-formatados (14) | **Pendente** | a exportação JSON de cada entidade serve de modelo de colunas |

Os artefatos oficiais `.xlsx/.ods` em `02_BUILD/` e `05_VERSOES_COMERCIAIS/` **não foram alterados** por este app.

## 2. CSV — formato e compatibilidade pt-BR

- Codificação **UTF-8 com BOM** (`\uFEFF`) para abrir corretamente no Excel pt-BR/LibreOffice.
- Separador **`;`** na exportação. Na importação o delimitador é detectado automaticamente (`;` ou `,`) pela primeira linha.
- Cabeçalho = **chaves dos campos** (ex.: `id;tipo_pessoa;nome;...`), na ordem do metadado. Colunas desconhecidas na importação geram erro 422 com a lista de colunas aceitas.
- Datas em `AAAA-MM-DD`; datas/hora `AAAA-MM-DD HH:MM:SS`; booleanos `Sim`/`Não` na exportação (importação aceita `Sim/Não/true/false/1/0`).
- Valores monetários: exportados com ponto decimal e 2 casas (`1234.56`); na importação aceitam `1234.56`, `1.234,56` ou `1234,56`.
- Percentuais: fração decimal (`0.15` = 15%) — mesma semântica do schema/banco.
- Campos JSON (ex.: `conteudo_json`, `schema_json`) são exportados como texto JSON compacto entre aspas.
- Aspas, `;`, quebras de linha e acentos são escapados segundo RFC 4180 (aspas duplicadas). Campos derivados **não** são exportados (não são colunas); são recalculados após a importação.
- Linhas totalmente vazias são ignoradas; linhas com mais colunas que o cabeçalho são rejeitadas.

## 3. JSON — formato

- Exportação por entidade: lista de objetos com os campos persistidos em formato de API (dinheiro como número decimal, booleanos como `true/false`, JSONs como objetos/arrays).
- Exportação total: `{ "format": "korvetlia-export", "version": 1, "product_id": "korvetlia-suite", "app_version", "exported_at", "entities": { "<entidade>": [ ... ] } }`.
- Importação aceita lista `[...]` ou `{ "items": [...] }` (ou string com esse JSON). Campos derivados/somente-leitura na carga são rejeitados com erro por linha.

## 4. Fluxo de importação (seguro por padrão)

1. **Simulação** (`dry_run: true` ou ausência de `confirm: true`): o backend executa tudo em uma transação e faz **rollback**; retorna por linha os erros (campo, tipo, obrigatório, opção, FK inexistente, unicidade, ID duplicado no modo `insert`).
2. **Confirmação explícita** (`confirm: true`, `dry_run: false`) com zero linhas inválidas:
   - cria um **backup automático** do banco (`pre-import:<entidade>`) antes de gravar;
   - aplica todas as linhas em uma única transação; qualquer falha faz rollback total (nada é gravado);
   - registra no `audit_log` (`importar`).
3. Modos: `insert` (ID existente = erro) e `upsert` (ID existente = atualização parcial; sem ID = novo registro com ID gerado).
4. A UI (`Dados → Importar`) mostra o relatório da simulação (linhas, válidas, inválidas, criaria/atualizaria, erros) e só habilita "Importar e gravar" após marcar a confirmação.

## 5. Mapeamento com a planilha (para migração manual/script)

| Planilha (aba) | App (entidade) | Observação |
|---|---|---|
| `00_CONFIG` | `settings` | `id` = nome do parâmetro (`CFG_*`), `valor` como texto |
| `CRM_CLIENTES` | `clients` | `ID_CLIENTE` → `id`; demais colunas de entrada em minúsculas |
| `VEN_PEDIDOS` + `VEN_ITENS` | `orders` + `order_items` | `id_cliente` referencia `clients.id`; itens por `id_pedido` |
| `FIN_RECEBER_AVULSO` / `FIN_PAGAR_AVULSO` | `finance_titles` | `tipo` = `Receber`/`Pagar`; `origem` = `Avulso` |
| `FIN_RECEBIMENTOS` / `FIN_PAGAMENTOS` | `settlements` | `id_titulo` referencia `finance_titles.id` |
| `EST_MOVIMENTOS` | `stock_movements` | `id_produto` referencia `products.id` |
| `DOC_DOCUMENTOS` | `documents` | — |

Ao migrar dados da planilha, exporte primeiro o JSON do app de uma entidade vazia para ver as chaves exatas aceitas (`GET /api/entities/<entidade>/export?format=json`). Os nomes diferem das células em maiúsculas da planilha (ex.: `NOME` → `nome`, `ID_CLIENTE` → `id_cliente`).

## 6. Limitações declaradas
- Sem exportação XLSX/ODS/PDF nesta versão (não é possível afirmar compatibilidade de layout com as 121 abas).
- Sem importação de fórmulas/validações da planilha: o app tem seu próprio motor de regras (ver `DATA_MODEL.md`).
- Valores monetários são gravados em centavos; a importação arredonda para o centavo mais próximo (meio para longe do zero).
