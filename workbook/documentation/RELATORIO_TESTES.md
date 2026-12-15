# Relatório de Testes — Planilha Universal (2026-12-15)

## Ambiente

LibreOffice Calc 24.2.7.2 (Linux), Python 3.12 + openpyxl 3.1.5.
Artefatos: `workbook/xlsx/korvetlia-suite.xlsx` (122.829 bytes) e
`workbook/ods/korvetlia-suite.ods` (56.319 bytes).

## Verificações executadas (resultados reais)

- [x] XLSX abre via openpyxl: **106 abas** (28 visíveis na ordem exata +
      78 técnicas).
- [x] ODS gerado por conversão LibreOffice headless sem erro; fórmulas
      **recalculam** (CALCULADORAS: 55/(1−0,40) = 91,666… presente no ODS).
- [x] Tabelas técnicas conferem cabeçalhos com o contrato canônico
      (importação lê as 78 abas sem erros de cabeçalho).
- [x] IDs UUID + códigos legíveis únicos nos dados DEMO coerentes
      (cliente→contato→oportunidade→orçamento→venda→título→liquidação;
      fornecedor→compra→movimentação).
- [x] Fórmulas da aba DASHBOARD presentes (COUNTIF/SUMIF/SUMIFS sobre
      tabelas técnicas; `/100` para centavos→R$).
- [x] Round-trip XLSX: construir → importar devolve os mesmos registros
      (teste automatizado `test_workbook_roundtrip`), incluindo
      neutralização de formula injection na leitura.
- [x] Sem macros/VBA (workbook gerado por openpyxl; nenhuma macro anexada).

## Pendências (não executadas aqui)

- Abertura em Microsoft Excel / Google Sheets / ONLYOFFICE / WPS
  (ver `COMPATIBILIDADE.md`).
- Impressão visual em papel/PDF revisada por humano.
- Volumes grandes (milhares de linhas) sobem apenas pelas fórmulas
  comuns; benchmark de desempenho registrado como pendência.
