# Compatibilidade — Planilha Universal (matriz real)

| Editor | Formato testado | Resultado real |
|---|---|---|
| LibreOffice Calc 24.2 | ODS (nativo) + XLSX | **Validado**: abre sem reparos, fórmulas recalculam (ex.: preço por margem 91,666…), validações presentes |
| Microsoft Excel | XLSX | **Pendente**: validação estrutural feita (openpyxl); ausência do Excel neste ambiente impede afirmar execução |
| Google Sheets | XLSX | **Pendente**: importar o XLSX e conferir fórmulas/validações |
| ONLYOFFICE | XLSX/ODS | **Pendente** |
| WPS Office | XLSX/ODS | **Pendente** |

Funções usadas (compatíveis amplas): SUM, IF, COUNTIF(S), SUMIF(S),
AVERAGE, INDEX, MATCH, ROUND, IFERROR, HYPERLINK. Sem funções exclusivas
(XLOOKUP/FILTER/LET/LAMBDA) como dependência essencial.

Não afirmamos "compatibilidade integral" em editores não executados.
Ao testar em novo editor, registre: versão, abre sem reparo (sim/não),
fórmulas recalculam (sim/não), validações/listas funcionam (sim/não),
impressão ok (sim/não) — e atualize esta matriz.
