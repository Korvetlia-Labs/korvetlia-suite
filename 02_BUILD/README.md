# 02_BUILD — artefatos gerados (não editar manualmente)

- `excel/KORVETLIA-SUITE.xlsx` — produto oficial (Excel).
- `libreoffice/KORVETLIA-SUITE.ods` — produto oficial (LibreOffice), gerado do mesmo modelo lógico com recálculo real.
- `excel/KORVETLIA-SUITE-DEMONSTRACAO.xlsx` e `libreoffice/KORVETLIA-SUITE-DEMONSTRACAO.ods` — dados SINTÉTICOS/fictícios para treinamento e testes; não é o produto oficial.
- `excel/KORVETLIA-SUITE-DEMONSTRACAO-RECALC.xlsx` — demo recalculada com valores em cache.
- `mobile/` e `packages/` — instruções/artefatos de empacotamento.

Regenerar: `python3 01_PRODUCAO/KORVETLIA_SUITE/generators/build_all.py`.
Hashes do pacote comercial: `05_VERSOES_COMERCIAIS/v1.0.0/SHA256SUMS.txt`.
