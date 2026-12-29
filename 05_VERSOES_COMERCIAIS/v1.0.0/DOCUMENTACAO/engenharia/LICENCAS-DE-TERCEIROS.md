# LICENÇAS DE TERCEIROS (PRODUTO PLANILHA) — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Componentes de terceiros incluídos no repositório/pacote

| Componente | Versão | Licença | Onde é usado | Observações |
|---|---|---|---|---|
| openpyxl | 3.1.5 | MIT | Gerador do workbook e CLI `intercambio.py` (vendorizado em `generators/_vendor/openpyxl`) | Licença preservada em `_vendor/licenses/openpyxl-LICENCE.rst`; não é necessário para abrir os arquivos `.xlsx` gerados |
| et_xmlfile | 2.0.0 | MIT | Dependência do openpyxl (vendorizado) | Licença preservada em `_vendor/licenses/` |

Ambos são distribuídos "AS IS", sem garantia. A licença MIT exige a preservação do aviso de copyright e permissão, o que é feito nesta pasta `_vendor/licenses/`. Essas licenças aplicam-se apenas aos componentes, **não** ao Korvetlia Suite como um todo.

## 2. Ferramentas externas usadas no build/testes (não redistribuídas)

| Ferramenta | Uso | Licença/observação |
|---|---|---|
| LibreOffice Calc (`soffice`) | Conversão XLSX→ODS/PDF, recálculo real, geração de ODS/demonstração, testes | Software livre (MPL-2.0/LGPL); **não é redistribuído** pelo pacote; o usuário obtém por conta própria |
| Python 3 | Execução do gerador/CLI/testes | PSF License; não redistribuído |
| openpyxl/et_xmlfile | idem acima | MIT |

## 3. Ativos da marca

Os logotipos `logo com tipografia.png` e `logo sem tipografia.png` são ativos originais fornecidos pela Korvetlia; todos os direitos reservados. Não são de terceiros.

## 4. Licenciamento do produto

O Korvetlia Suite não incorpora bibliotecas GPL/AGPL/MPL/SSPL em seu código distribuído. O código proprietário do produto (gerador Python, workbook, docs, CLI) é de titularidade Korvetlia. Consulte `LICENSE-PROPRIETARIA.md` e `EULA.md`.

## 5. Revisão

Qualquer nova dependência deve ser avaliada quanto à compatibilidade com software proprietário antes de ser adicionada. Este documento deve ser atualizado a cada nova versão comercial. Última revisão: v1.0.0 (29/12/2026).
