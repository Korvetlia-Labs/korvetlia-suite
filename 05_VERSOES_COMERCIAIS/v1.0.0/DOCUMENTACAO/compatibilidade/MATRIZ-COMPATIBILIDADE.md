# MATRIZ DE COMPATIBILIDADE — KORVETLIA SUITE v1.0.0

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

> Legenda de testes: **Executado** = teste prático com recálculo real neste ambiente (LibreOffice 26.2 Linux); **Não executado** = avaliação apenas por projeção técnica/inspeção.

| Aplicativo | Sistema operacional | Formato | Recursos disponíveis (projetado/verificado) | Recursos limitados | Recursos não suportados | Resultado dos testes |
|---|---|---|---|---|---|---|
| **LibreOffice Calc 26.2** | Linux (testado) | `.xlsx` e `.ods` | Abertura, recálculo, salvamento, reabertura, fórmulas, validações, formatação condicional, 25 gráficos, hyperlinks internos, imagem, proteção, importação/exportação via CLI | Macro Basic de licença não executada; layout/impressão depende do driver/fonte | — | **Executado e aprovado** (0 erros de fórmula na demo; equivalência ODS↔XLSX; 121 abas) |
| **LibreOffice Calc** | Windows | `.xlsx` e `.ods` | Esperado equivalente ao Linux (fórmulas/validações/gráficos) | Macro Basic não testada | — | **Não executado** (ambiente Linux) |
| **Microsoft Excel Desktop** | Windows (prioridade 1) | `.xlsx` | Recálculo ao abrir, fórmulas consolidadas, validações de lista entre abas, formatação condicional, gráficos nativos, hyperlinks internos, proteção sem senha | Possíveis diferenças de renderização; macro VBA exige `.xlsm` e macros habilitadas | — | **Não executado** (sem Excel neste ambiente); recomendada validação em cópia |
| **Microsoft Excel Desktop** | macOS | `.xlsx` | Esperado equivalente ao Windows para fórmulas/gráficos; WScript.Shell/macros VBA Windows não se aplicam | Macro de licença adaptada necessária | Macro VBA original (WScript.Shell) | **Não executado** |
| **OnlyOffice** | Windows/Linux/Web | `.xlsx`/`.ods` | Esperado abrir e calcular fórmulas básicas | Validações entre abas, CF por fórmula, gráficos, hyperlinks, proteção e `SUMPRODUCT` com matrizes podem variar | Macros/Agent; painel de licença apenas informativo | **Não executado** |
| **WPS Office** | Windows/Linux/mobile | `.xlsx`/`.ods` | Esperado abrir e calcular fórmulas básicas | Sem garantia para gráficos/validações/hyperlinks/proteção | Macros/Agent; painel de licença apenas informativo | **Não executado** |
| **Excel Mobile** | Android/iOS | `.xlsx` | Visualização/edição leve das abas `MOB_*`/dashboards (projetado) | Alto volume de fórmulas/abas, gráficos, validações, protéção e recálculo completo | Macros/VBA, UOL Agent, verificação criptográfica de licença | **Não executado** |
| **Google Sheets** | Web | `.xlsx` (importação) | Importação parcial | Funções/validações/CF/proteção/gráficos podem não converter; limites de células | Macros/Agent; links locais; hiperlinks internos com acentos | **Não executado** |
| **Visualizador de PDF** | Qualquer | `.pdf` | Leitura/impressão de relatórios/dashboards exportados | Sem edição/fórmulas | Edição, macros, validação | **Parcialmente executado** (mecanismo de exportação PDF validado) |
| **CLI `intercambio.py`** | Linux (testado), Windows/macOS (Python 3) | CSV/XLSX/ODS/JSON/PDF | Importação validada, exportação, backup/restauração, JSON | PDF/ODS dependem de LibreOffice instalado | — | **Executado e aprovado** no Linux |
| **UOL Agent (desktop)** | Linux (testado), Windows/macOS | formatos UOL | Geração de solicitação, ativação, status JSON/KV/texto, fingerprint | Windows/macOS: parsers testados por amostra; execução real só Linux | — | **Executado** (124 testes Rust no repo do License Manager; smoke em Linux) |
| **License Manager (localhost)** | Linux (testado) | UI web local | Gestão completa offline em `127.0.0.1` | Tauri não compilado (sem Node/WebKitGTK); Windows/macOS não testados | Distribuição ao cliente final | **Executado** (testes Rust + smoke HTTP/UI em Chrome) |

## Recursos transversais por formato

| Recurso | `.xlsx` (oficial) | `.ods` (oficial) | Observação |
|---|---|---|---|
| Fórmulas nativas | Sim (~300 mil) | Sim (~300 mil, mesmas fórmulas) | Equivalência de valores testada ODS↔XLSX |
| Validações de dados | Sim (389 listas/regras) | Sim (389) | Testadas na conversão |
| Formatação condicional | Sim (317 regras) | Sim (317) | LO armazena em `calcext` (suportado pelo LO) |
| Gráficos | 25 | 25 | LO converte em objetos nativos |
| Hyperlinks internos | Sim | Sim | ODS usa `#'Aba'.A1` |
| Logotipo/capa | 1 imagem PNG | 1 imagem PNG | Original preservado em 00_REFERENCIAS |
| Macros embutidas | Não | Não | Adaptador instalado pelo usuário (opcional) |
| Valores em cache | Não no oficial (Excel recalcula); sim na demo recalculada | Sim | Recomenda-se F9 no Excel/LO ao abrir |
| Proteção de planilha | Sim (sem senha) | Sim | Não é criptografia |

## Limitações declaradas

1. Não há teste prático de Excel Desktop, OnlyOffice, WPS ou mobile neste ambiente; nenhuma afirmação de compatibilidade universal é feita.
2. Macros adaptadoras e o fluxo Agent→planilha não foram executados em Excel/LibreOffice neste ambiente; foram revisados por inspeção sintática e o CLI do Agent foi testado no repositório do License Manager.
3. A especificação UOL externa não estava disponível; ver `PENDENCIAS-REFERENCIA.md`.
4. Arquivos enormes em aplicativos móveis podem falhar por memória; use os painéis `MOB_*` e/ou um arquivo reduzido.
