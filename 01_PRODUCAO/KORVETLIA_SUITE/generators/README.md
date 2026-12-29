# generators/

- `build.py` — gera o XLSX oficial e exporta o modelo lógico.
- `build_all.py` — pipeline completo: XLSX oficial, ODS oficial, demonstração sintética (.xlsx/.ods/.recalc).
- `seed_helper.py` — adaptador do seed sintético (usa `03_TESTES/formulas/seed_dataset.py`).
- `kvgen/` — modelo lógico, estilos, layout, construtores, planilhas, dashboards, calculadoras, relatórios, validadores.
- `_vendor/` — openpyxl 3.1.5 e et_xmlfile 2.0.0 (MIT) com licenças preservadas.
Requer Python 3.10+; ODS/PDF/recálculo requerem LibreOffice (`soffice`) instalado localmente.
