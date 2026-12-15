# Planilha Universal (ODS/XLSX)

Arquivos: `workbook/ods/korvetlia-suite.ods` (nativo) e
`workbook/xlsx/korvetlia-suite.xlsx` (interoperabilidade).
**Sem macros/VBA/scripts.** Funciona offline, sem servidor ou nuvem.

## Estrutura

- **28 abas visíveis** na ordem da especificação (INICIO → AJUDA), com
  navegação por links internos, cabeçalhos fixos e áreas imprimíveis.
- **78 tabelas técnicas** (uma por entidade canônica), com filtros,
  listas suspensas (validações nativas) e colunas de fórmula de apoio
  documentadas (`valor_item_cents` em ITENS_VENDA/ITENS_ORCAMENTO).

## Convenções (leia o INICIO)

- Células **amarelo-claro** = editáveis; **cinza-azuladas** = fórmulas.
- Valores monetários técnicos em **centavos inteiros** (`*_cents`),
  idênticos ao banco; as visões mostram R$ via `/100` nas fórmulas.
- IDs são UUIDs de texto; **nunca** use número de linha como identificador.
- Exclusão = preencher `arquivado=SIM` (preserva histórico/referências).

## Fórmulas utilizadas

Somente funções comuns: `SUM`, `IF`, `COUNTIF`, `SUMIF(S)`, `COUNTIFS`,
`AVERAGE`, `INDEX`, `MATCH`, `ROUND`, `IFERROR`, `HYPERLINK` (navegação).
Sem `XLOOKUP/FILTER/LET/LAMBDA`, sem referências externas, sem funções
voláteis como dependência essencial.

## Limites honestos

A planilha **não** envia mensagens, não notifica externamente, não assina
digitalmente, não sincroniza multiusuário e não rastreia visualizações.
Alertas são por fórmulas/filtros internos (CENTRAL_ALERTAS).

## Compatibilidade

Validada em LibreOffice Calc 24.2 (abre sem reparos; fórmulas recalculam).
Excel/Google Sheets/ONLYOFFICE/WPS: validação estrutural do XLSX feita;
teste manual nesses editores consta como pendência em
`workbook/documentation/COMPATIBILIDADE.md` — não afirmamos compatibilidade
integral sem execução real neles.
