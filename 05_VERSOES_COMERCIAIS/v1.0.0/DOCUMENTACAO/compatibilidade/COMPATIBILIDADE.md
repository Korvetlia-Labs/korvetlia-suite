# COMPATIBILIDADE — KORVETLIA SUITE v1.0.0

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## 1. Resumo executivo

- **Validado com recálculo real:** LibreOffice Calc 26.2 (Linux) sobre os arquivos `.xlsx` e `.ods` oficiais, incluindo abertura, cálculo, salvamento, reabertura, conversão, fórmulas, validações, formatação condicional, hyperlinks internos, gráficos e equivalência de valores entre formatos.
- **Não executado neste ambiente:** Microsoft Excel Desktop (Windows/macOS), OnlyOffice, WPS Office e aplicativos móveis. Para esses ambientes, a compatibilidade é **projetada por escolhas técnicas**, não comprovada por teste prático. A matriz em `MATRIZ-COMPATIBILIDADE.md` registra essa distinção.
- **Escolhas de compatibilidade:** nenhuma macro obrigatória; nenhuma função dinâmica moderna (`FILTER`, `UNIQUE`, `SORT`, `XLOOKUP`, `LET`, `LAMBDA`, `IFS`); nenhuma referência de coluna inteira; `TODAY()` centralizado em uma única célula; funções consolidadas (`IF`, `IFERROR`, `SUMIFS`, `COUNTIFS`, `INDEX/MATCH`, `SUMPRODUCT`, `EDATE`, `EOMONTH`, `AVERAGEIFS`, `ROUND`, `MID`, `REPT` etc.); hyperlinks internos nativos; validações por intervalo em `00_TABELAS`.
- **ODS:** gerado pelo LibreOffice a partir do XLSX produzido pelo mesmo modelo lógico (não é renomeação); mantém 121 planilhas, ~300 mil fórmulas nativas, 25 gráficos, validações, formatação condicional e hyperlinks internos.
- **XLSX:** produzido pelo gerador openpyxl com fórmulas sem valores em cache; o Excel recalcula ao abrir. O ODS oficial e a demonstração recalculada possuem valores em cache.

## 2. O que foi efetivamente testado

| Teste | Ferramenta | Resultado |
|---|---|---|
| Integridade ZIP e abertura do XLSX | openpyxl 3.1.5 | Aprovado |
| Integridade ZIP e estrutura do ODS (121 tabelas, fórmulas, validações, CF, gráficos, imagens, sem macros) | inspeção ODF/XML | Aprovado |
| Recálculo real de todas as fórmulas da demonstração sintética (sem erros) | LibreOffice Calc 26.2 headless | Aprovado (0 erros em ~300 mil fórmulas; valores conferidos contra referência independente) |
| Template oficial vazio ODS→XLSX (sem erros de fórmula) | LibreOffice Calc 26.2 headless | Aprovado |
| Equivalência ODS↔XLSX (valores calculados) | LibreOffice + openpyxl | Aprovado |
| Valores de referência de 45 calculadoras + casos-limite | LibreOffice + referência Python | Aprovado |
| PDF via LibreOffice (mecanismo da CLI) | LibreOffice | Aprovado |
| Importação/exportação/backup/restauração | CLI Python + openpyxl | Aprovado |
| Licenciamento criptográfico (Core/Agent/Storage) | Rust `cargo test` (repo separado) | Aprovado (124 testes) |
| Macros adaptadoras em Excel/LibreOffice | inspeção sintática | **Não executado em runtime** |
| Excel Desktop, OnlyOffice, WPS, apps móveis | — | **Não executado neste ambiente** |

Consulte `04_DOCUMENTACAO/arquitetura/TESTES.md` e `RELATORIO-TESTES.json` para números e saída da execução.

## 3. Microsoft Excel Desktop (Windows) — prioridade 1

**Projetado para funcionar** (não testado aqui):
- Abrir o `.xlsx`, recalcular ao abrir (cálculo automático) e salvar.
- Fórmulas: todas usam funções disponíveis no Excel 2010+ (a maioria desde 2007). `SUMIFS`, `COUNTIFS`, `AVERAGEIFS`, `IFERROR`, `EDATE`, `EOMONTH` são padrão desde o Excel 2007/2010. Recomenda-se Excel 2016/2019/365 (64 bits para arquivos grandes).
- `SUMPRODUCT(MAX(...))` funciona sem Ctrl+Shift+Enter (idiom conhecido) no Excel.
- Validações de lista referenciando outra planilha (`'00_TABELAS'!$A$5:$A$31`) são suportadas no Excel 2010+.
- Gráficos openpyxl (barras, linhas, pizza) são convertidos para gráficos nativos do Excel.
- Limitações potenciais: diferenças de renderização de fontes/colunas; o `#` como cabeçalho da coluna de ranking é literal; hyperlinks internos e caminhos locais Windows (`C:\...`) devem ser usados no formato correto; macros de licenciamento exigem `.xlsm` habilitado e política de macros permitida.
- **Ação recomendada antes de uso crítico:** abrir em cópia, conferir `DASH_EXECUTIVO`, `EST_SALDOS`, `FIN_DRE`, `FIN_FLUXO` e recálculo (F9). Relatar divergências ao suporte.

## 4. LibreOffice Calc (Windows/Linux) — prioridade 2

- **Testado no Linux (26.2)**: XLSX e ODS abrem, recalculam e salvam; fórmulas, validações, formatação condicional, 25 gráficos, hyperlinks internos e imagem da capa preservados.
- No Windows, espera-se comportamento equivalente na mesma versão de LibreOffice; **não testado neste ambiente**. Recomenda-se LibreOffice 7.6+/24.x/25.x/26.x (64 bits).
- Ao salvar um XLSX no LibreOffice, ele pode reescrever o arquivo no formato OOXML com pequenas diferenças de estilo; prefira editar o `.ods` oficial no LibreOffice para preservar a formatação nativa.
- Macros Basic: o adaptador `KORVETLIA_UOL.bas` requer habilitação de macros e não foi executado neste ambiente.
- `SUMPRODUCT` com texto em intervalos retorna zero para texto (testado no recálculo real das demonstrações).

## 5. OnlyOffice / WPS Office

- **Não testados.** Espera-se que abram `.xlsx` com recálculo de fórmulas padrão, mas podem haver diferenças em: validações de lista entre abas, formatação condicional com fórmulas, gráficos, hyperlinks internos, proteção de planilha e `SUMPRODUCT` com matrizes. Macros/Agent não são suportados. O painel `LICENCA` fica informativo.
- Para uso em OnlyOffice/WPS, valide os dashboards e relatórios no ambiente antes de decidir; mantenha o `.xlsx` original como referência.

## 6. Aplicativos móveis (Excel Mobile, Google Sheets, visualizadores)

- **Não testados.** Foram criadas abas específicas `MOB_PAINEL`, `MOB_FINANCEIRO` e `MOB_COMERCIAL` com largura reduzida e cartões empilhados para facilitar a leitura em telas pequenas.
- Limitações prováveis: alto consumo de memória/processamento com 121 abas e ~300 mil fórmulas; recálculo parcial; gráficos e validações podem não renderizar; macros/Agent não executam (modo compatibilidade; sem verificação criptográfica de licença); alguns apps podem bloquear colunas protegidas ou hyperlinks internos.
- Recomendação: use mobile apenas para consulta dos painéis `MOB_*`/dashboards; edição intensiva deve ser feita em desktop. Para edição confiável em telas pequenas, exporte um subconjunto de abas/painéis para um arquivo separado.

## 7. Matriz detalhada

Ver `MATRIZ-COMPATIBILIDADE.md`.
