# KORVETLIA SUITE — Ambiente de produção da planilha

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

Esta pasta contém o modelo lógico e o gerador do produto. O produto final é
publicado em `02_BUILD/` (XLSX/ODS/demonstração) e congelado em
`05_VERSOES_COMERCIAIS/`.

| Subpasta | Conteúdo |
|---|---|
| `data_model/` | `schema.json` (modelo lógico exportado), `calculators_map.json` (mapa de células das calculadoras para testes) |
| `generators/` | Código Python do gerador (`kvgen/`), `build.py`, `build_all.py`, `seed_helper.py`, openpyxl vendorizado em `_vendor/` |
| `formulas/` | Documentação/índice de fórmulas e biblioteca de validadores (`kvgen/validators.py`); o catálogo completo é gerado em `04_DOCUMENTACAO/usuario/FORMULAS-E-CALCULADORAS.md` |
| `dashboards/` | Definições dos dashboards (`generators/kvgen/dashboards.py`) e README |
| `calculators/` | Definições das 45 calculadoras (`generators/kvgen/calculators.py`) e README |
| `interfaces/` | CLI `intercambio.py` e modelos CSV UTF-8 (`modelos/`) |
| `assets/` | Logotipos originais/otimizados e tokens de identidade |
| `configuration/` | Configuração do produto (parâmetros/atalhos de build) |
| `workbook/` | README apontando para os artefatos gerados em `02_BUILD/` |

## Comandos

```bash
python3 generators/build.py --out ../../02_BUILD/excel/KORVETLIA-SUITE.xlsx   # apenas XLSX + schema
python3 generators/build_all.py                                               # XLSX + ODS + demo + recálculos
python3 ../../03_TESTES/run_tests.py --report ../../03_TESTES/RELATORIO-TESTES.json
python3 ../../04_DOCUMENTACAO/engenharia/gerar_docs.py                        # regenera dicionário/fórmulas/manual
```

> Não edite manualmente `data_model/schema.json` nem os arquivos de `02_BUILD` como fonte: a fonte é o código em `generators/kvgen/`. O schema é exportado a cada build.
