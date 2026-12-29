# FÓRMULAS E CALCULADORAS — KORVETLIA SUITE
> Gerado a partir do modelo lógico central. As fórmulas abaixo são as fórmulas reais gravadas nas células (com referências relativas convertidas em tokens `{r}`, `{c:CHAVE}`, `{rng:CHAVE}`).
## Convenções de fórmula
- `{r}` = linha atual; `{c:CHAVE}{r}` = célula da coluna CHAVE na linha atual; `{rng:CHAVE}` = intervalo absoluto da coluna CHAVE; `{rng:ABA.CHAVE}` = intervalo em outra aba.
- Funções usadas: IF, IFERROR, AND, OR, NOT, SUM, SUMIFS, COUNTIFS, COUNTIF, INDEX, MATCH, VLOOKUP (não usado), EDATE, EOMONTH, YEAR, MONTH, DATE, TEXT, ROUND, ROUNDUP, MAX, MIN, ABS, ISNUMBER, LEN, MID, LEFT, REPT, HYPERLINK, SUMPRODUCT, AVERAGEIFS, SQRT. Nenhuma função dinâmica moderna (FILTER/UNIQUE/SORT/XLOOKUP/LET) e nenhuma referência de coluna inteira.
- `DATA_REFERENCIA` centraliza HOJE() (padrão); parâmetros `CFG_*` ficam em 00_CONFIG e podem ser alterados sem editar fórmulas.
- Validações e formatação condicional são aplicadas por intervalo; não constituem criptografia.

## Fórmulas por planilha

### 00_EMPRESAS — EMPRESAS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| CNPJ válido? (`CNPJ_VALIDO`) | `=IF({c:CNPJ}{r}="","",IFERROR(IF(LEN({c:CNPJ}{r})=11,IF({c:CNPJ}{r}=REPT(LEFT({c:CNPJ}{r},1),11),"Inválido",IF(AND(IF(MOD(MID({c:CNPJ}{r},1,1)*10+MID({c:CNPJ}{r},2,1)*9+MID({c:CNPJ}{r},3,1)*8+MID({c:CNPJ}{r},4,1)*7+MID({c:CNPJ}{r},5,1)*6+MID({c:CNPJ}{r},6,1)*5+MID({c:CNPJ}{r},7,1)*4+MID({c:CNPJ}{r},8,1)*3+MID({c:CNPJ}{r},9,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*10+MID({c:CNPJ}{r},2,1)*9+MID({c:CNPJ}{r},3,1)*8+MID({c:CNPJ}{r},4,1)*7+MID({c:CNPJ}{r},5,1)*6+MID({c:CNPJ}{r},6,1)*5+MID({c:CNPJ}{r},7,1)*4+MID({c:CNPJ}{r},8,1)*3+MID({c:CNPJ}{r},9,1)*2,11))=MID({c:CNPJ}{r},10,1)*1,IF(MOD(MID({c:CNPJ}{r},1,1)*11+MID({c:CNPJ}{r},2,1)*10+MID({c:CNPJ}{r},3,1)*9+MID({c:CNPJ}{r},4,1)*8+MID({c:CNPJ}{r},5,1)*7+MID({c:CNPJ}{r},6,1)*6+MID({c:CNPJ}{r},7,1)*5+MID({c:CNPJ}{r},8,1)*4+MID({c:CNPJ}{r},9,1)*3+MID({c:CNPJ}{r},10,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*11+MID({c:CNPJ}{r},2,1)*10+MID({c:CNPJ}{r},3,1)*9+MID({c:CNPJ}{r},4,1)*8+MID({c:CNPJ}{r},5,1)*7+MID({c:CNPJ}{r},6,1)*6+MID({c:CNPJ}{r},7,1)*5+MID({c:CNPJ}{r},8,1)*4+MID({c:CNPJ}{r},9,1)*3+MID({c:CNPJ}{r},10,1)*2,11))=MID({c:CNPJ}{r},11,1)*1),"Válido","Inválido")),IF(LEN({c:CNPJ}{r})=14,IF({c:CNPJ}{r}=REPT(LEFT({c:CNPJ}{r},1),14),"Inválido",IF(AND(IF(MOD(MID({c:CNPJ}{r},1,1)*5+MID({c:CNPJ}{r},2,1)*4+MID({c:CNPJ}{r},3,1)*3+MID({c:CNPJ}{r},4,1)*2+MID({c:CNPJ}{r},5,1)*9+MID({c:CNPJ}{r},6,1)*8+MID({c:CNPJ}{r},7,1)*7+MID({c:CNPJ}{r},8,1)*6+MID({c:CNPJ}{r},9,1)*5+MID({c:CNPJ}{r},10,1)*4+MID({c:CNPJ}{r},11,1)*3+MID({c:CNPJ}{r},12,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*5+MID({c:CNPJ}{r},2,1)*4+MID({c:CNPJ}{r},3,1)*3+MID({c:CNPJ}{r},4,1)*2+MID({c:CNPJ}{r},5,1)*9+MID({c:CNPJ}{r},6,1)*8+MID({c:CNPJ}{r},7,1)*7+MID({c:CNPJ}{r},8,1)*6+MID({c:CNPJ}{r},9,1)*5+MID({c:CNPJ}{r},10,1)*4+MID({c:CNPJ}{r},11,1)*3+MID({c:CNPJ}{r},12,1)*2,11))=MID({c:CNPJ}{r},13,1)*1,IF(MOD(MID({c:CNPJ}{r},1,1)*6+MID({c:CNPJ}{r},2,1)*5+MID({c:CNPJ}{r},3,1)*4+MID({c:CNPJ}{r},4,1)*3+MID({c:CNPJ}{r},5,1)*2+MID({c:CNPJ}{r},6,1)*9+MID({c:CNPJ}{r},7,1)*8+MID({c:CNPJ}{r},8,1)*7+MID({c:CNPJ}{r},9,1)*6+MID({c:CNPJ}{r},10,1)*5+MID({c:CNPJ}{r},11,1)*4+MID({c:CNPJ}{r},12,1)*3+MID({c:CNPJ}{r},13,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*6+MID({c:CNPJ}{r},2,1)*5+MID({c:CNPJ}{r},3,1)*4+MID({c:CNPJ}{r},4,1)*3+MID({c:CNPJ}{r},5,1)*2+MID({c:CNPJ}{r},6,1)*9+MID({c:CNPJ}{r},7,1)*8+MID({c:CNPJ}{r},8,1)*7+MID({c:CNPJ}{r},9,1)*6+MID({c:CNPJ}{r},10,1)*5+MID({c:CNPJ}{r},11,1)*4+MID({c:CNPJ}{r},12,1)*3+MID({c:CNPJ}{r},13,1)*2,11))=MID({c:CNPJ}{r},14,1)*1),"Válido","Inválido")),"Inválido")),"Inválido"))` | Validação automática dos dígitos verificadores do CNPJ. |

### CRM_PIPELINE — PIPELINE COMERCIAL — ESTÁGIOS E FUNIL

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Leads no estágio (`QTD_LEADS`) | `=IF({c:ESTAGIO}{r}="","",COUNTIFS({rng:CRM_LEADS.ESTAGIO},{c:ESTAGIO}{r}))` | Quantidade de leads atualmente neste estágio. |
| Valor potencial (`VALOR_POTENCIAL`) | `=IF({c:ESTAGIO}{r}="","",SUMIFS({rng:CRM_LEADS.VALOR_POTENCIAL},{rng:CRM_LEADS.ESTAGIO},{c:ESTAGIO}{r}))` | Soma do valor potencial dos leads no estágio. |
| Valor ponderado (`VALOR_PONDERADO`) | `=IF({c:ESTAGIO}{r}="","",SUMIFS({rng:CRM_LEADS.VALOR_PONDERADO},{rng:CRM_LEADS.ESTAGIO},{c:ESTAGIO}{r}))` | Soma do valor ponderado pela probabilidade. |
| % do funil (`PERCENTUAL_FUNIL`) | `=IF({c:ESTAGIO}{r}="","",IFERROR({c:QTD_LEADS}{r}/SUM({rng:QTD_LEADS}),0))` | Participação do estágio no total de leads. |

### CRM_LEADS — CRM — LEADS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Documento válido? (`DOC_VALIDO`) | `=IF({c:DOCUMENTO}{r}="","",IFERROR(IF(LEN({c:DOCUMENTO}{r})=11,IF({c:DOCUMENTO}{r}=REPT(LEFT({c:DOCUMENTO}{r},1),11),"Inválido",IF(AND(IF(MOD(MID({c:DOCUMENTO}{r},1,1)*10+MID({c:DOCUMENTO}{r},2,1)*9+MID({c:DOCUMENTO}{r},3,1)*8+MID({c:DOCUMENTO}{r},4,1)*7+MID({c:DOCUMENTO}{r},5,1)*6+MID({c:DOCUMENTO}{r},6,1)*5+MID({c:DOCUMENTO}{r},7,1)*4+MID({c:DOCUMENTO}{r},8,1)*3+MID({c:DOCUMENTO}{r},9,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*10+MID({c:DOCUMENTO}{r},2,1)*9+MID({c:DOCUMENTO}{r},3,1)*8+MID({c:DOCUMENTO}{r},4,1)*7+MID({c:DOCUMENTO}{r},5,1)*6+MID({c:DOCUMENTO}{r},6,1)*5+MID({c:DOCUMENTO}{r},7,1)*4+MID({c:DOCUMENTO}{r},8,1)*3+MID({c:DOCUMENTO}{r},9,1)*2,11))=MID({c:DOCUMENTO}{r},10,1)*1,IF(MOD(MID({c:DOCUMENTO}{r},1,1)*11+MID({c:DOCUMENTO}{r},2,1)*10+MID({c:DOCUMENTO}{r},3,1)*9+MID({c:DOCUMENTO}{r},4,1)*8+MID({c:DOCUMENTO}{r},5,1)*7+MID({c:DOCUMENTO}{r},6,1)*6+MID({c:DOCUMENTO}{r},7,1)*5+MID({c:DOCUMENTO}{r},8,1)*4+MID({c:DOCUMENTO}{r},9,1)*3+MID({c:DOCUMENTO}{r},10,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*11+MID({c:DOCUMENTO}{r},2,1)*10+MID({c:DOCUMENTO}{r},3,1)*9+MID({c:DOCUMENTO}{r},4,1)*8+MID({c:DOCUMENTO}{r},5,1)*7+MID({c:DOCUMENTO}{r},6,1)*6+MID({c:DOCUMENTO}{r},7,1)*5+MID({c:DOCUMENTO}{r},8,1)*4+MID({c:DOCUMENTO}{r},9,1)*3+MID({c:DOCUMENTO}{r},10,1)*2,11))=MID({c:DOCUMENTO}{r},11,1)*1),"Válido","Inválido")),IF(LEN({c:DOCUMENTO}{r})=14,IF({c:DOCUMENTO}{r}=REPT(LEFT({c:DOCUMENTO}{r},1),14),"Inválido",IF(AND(IF(MOD(MID({c:DOCUMENTO}{r},1,1)*5+MID({c:DOCUMENTO}{r},2,1)*4+MID({c:DOCUMENTO}{r},3,1)*3+MID({c:DOCUMENTO}{r},4,1)*2+MID({c:DOCUMENTO}{r},5,1)*9+MID({c:DOCUMENTO}{r},6,1)*8+MID({c:DOCUMENTO}{r},7,1)*7+MID({c:DOCUMENTO}{r},8,1)*6+MID({c:DOCUMENTO}{r},9,1)*5+MID({c:DOCUMENTO}{r},10,1)*4+MID({c:DOCUMENTO}{r},11,1)*3+MID({c:DOCUMENTO}{r},12,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*5+MID({c:DOCUMENTO}{r},2,1)*4+MID({c:DOCUMENTO}{r},3,1)*3+MID({c:DOCUMENTO}{r},4,1)*2+MID({c:DOCUMENTO}{r},5,1)*9+MID({c:DOCUMENTO}{r},6,1)*8+MID({c:DOCUMENTO}{r},7,1)*7+MID({c:DOCUMENTO}{r},8,1)*6+MID({c:DOCUMENTO}{r},9,1)*5+MID({c:DOCUMENTO}{r},10,1)*4+MID({c:DOCUMENTO}{r},11,1)*3+MID({c:DOCUMENTO}{r},12,1)*2,11))=MID({c:DOCUMENTO}{r},13,1)*1,IF(MOD(MID({c:DOCUMENTO}{r},1,1)*6+MID({c:DOCUMENTO}{r},2,1)*5+MID({c:DOCUMENTO}{r},3,1)*4+MID({c:DOCUMENTO}{r},4,1)*3+MID({c:DOCUMENTO}{r},5,1)*2+MID({c:DOCUMENTO}{r},6,1)*9+MID({c:DOCUMENTO}{r},7,1)*8+MID({c:DOCUMENTO}{r},8,1)*7+MID({c:DOCUMENTO}{r},9,1)*6+MID({c:DOCUMENTO}{r},10,1)*5+MID({c:DOCUMENTO}{r},11,1)*4+MID({c:DOCUMENTO}{r},12,1)*3+MID({c:DOCUMENTO}{r},13,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*6+MID({c:DOCUMENTO}{r},2,1)*5+MID({c:DOCUMENTO}{r},3,1)*4+MID({c:DOCUMENTO}{r},4,1)*3+MID({c:DOCUMENTO}{r},5,1)*2+MID({c:DOCUMENTO}{r},6,1)*9+MID({c:DOCUMENTO}{r},7,1)*8+MID({c:DOCUMENTO}{r},8,1)*7+MID({c:DOCUMENTO}{r},9,1)*6+MID({c:DOCUMENTO}{r},10,1)*5+MID({c:DOCUMENTO}{r},11,1)*4+MID({c:DOCUMENTO}{r},12,1)*3+MID({c:DOCUMENTO}{r},13,1)*2,11))=MID({c:DOCUMENTO}{r},14,1)*1),"Válido","Inválido")),"Inválido")),"Inválido"))` | Validação automática de CPF/CNPJ. |
| Probabilidade (`PROBABILIDADE`) | `=IF({c:ID_LEAD}{r}="","",IFERROR(INDEX({rng:CRM_PIPELINE.PROBABILIDADE},MATCH({c:ESTAGIO}{r},{rng:CRM_PIPELINE.ESTAGIO},0)),0))` | Probabilidade do estágio (tabela CRM_PIPELINE). |
| Valor ponderado (R$) (`VALOR_PONDERADO`) | `=IF({c:ID_LEAD}{r}="","",IFERROR({c:VALOR_POTENCIAL}{r}*{c:PROBABILIDADE}{r},0))` | Valor potencial × probabilidade do estágio. |
| Dias em aberto (`DIAS_EM_ABERTO`) | `=IF(OR({c:ID_LEAD}{r}="",NOT(ISNUMBER({c:DATA_ENTRADA}{r}))),"",IF(ISNUMBER({c:DATA_CONVERSAO}{r}),{c:DATA_CONVERSAO}{r}-{c:DATA_ENTRADA}{r},DATA_REFERENCIA-{c:DATA_ENTRADA}{r}))` | Dias entre a entrada e a conversão (ou a data de referência). |

### CRM_CLIENTES — CRM — CLIENTES

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Documento válido? (`DOC_VALIDO`) | `=IF({c:DOCUMENTO}{r}="","",IFERROR(IF(LEN({c:DOCUMENTO}{r})=11,IF({c:DOCUMENTO}{r}=REPT(LEFT({c:DOCUMENTO}{r},1),11),"Inválido",IF(AND(IF(MOD(MID({c:DOCUMENTO}{r},1,1)*10+MID({c:DOCUMENTO}{r},2,1)*9+MID({c:DOCUMENTO}{r},3,1)*8+MID({c:DOCUMENTO}{r},4,1)*7+MID({c:DOCUMENTO}{r},5,1)*6+MID({c:DOCUMENTO}{r},6,1)*5+MID({c:DOCUMENTO}{r},7,1)*4+MID({c:DOCUMENTO}{r},8,1)*3+MID({c:DOCUMENTO}{r},9,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*10+MID({c:DOCUMENTO}{r},2,1)*9+MID({c:DOCUMENTO}{r},3,1)*8+MID({c:DOCUMENTO}{r},4,1)*7+MID({c:DOCUMENTO}{r},5,1)*6+MID({c:DOCUMENTO}{r},6,1)*5+MID({c:DOCUMENTO}{r},7,1)*4+MID({c:DOCUMENTO}{r},8,1)*3+MID({c:DOCUMENTO}{r},9,1)*2,11))=MID({c:DOCUMENTO}{r},10,1)*1,IF(MOD(MID({c:DOCUMENTO}{r},1,1)*11+MID({c:DOCUMENTO}{r},2,1)*10+MID({c:DOCUMENTO}{r},3,1)*9+MID({c:DOCUMENTO}{r},4,1)*8+MID({c:DOCUMENTO}{r},5,1)*7+MID({c:DOCUMENTO}{r},6,1)*6+MID({c:DOCUMENTO}{r},7,1)*5+MID({c:DOCUMENTO}{r},8,1)*4+MID({c:DOCUMENTO}{r},9,1)*3+MID({c:DOCUMENTO}{r},10,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*11+MID({c:DOCUMENTO}{r},2,1)*10+MID({c:DOCUMENTO}{r},3,1)*9+MID({c:DOCUMENTO}{r},4,1)*8+MID({c:DOCUMENTO}{r},5,1)*7+MID({c:DOCUMENTO}{r},6,1)*6+MID({c:DOCUMENTO}{r},7,1)*5+MID({c:DOCUMENTO}{r},8,1)*4+MID({c:DOCUMENTO}{r},9,1)*3+MID({c:DOCUMENTO}{r},10,1)*2,11))=MID({c:DOCUMENTO}{r},11,1)*1),"Válido","Inválido")),IF(LEN({c:DOCUMENTO}{r})=14,IF({c:DOCUMENTO}{r}=REPT(LEFT({c:DOCUMENTO}{r},1),14),"Inválido",IF(AND(IF(MOD(MID({c:DOCUMENTO}{r},1,1)*5+MID({c:DOCUMENTO}{r},2,1)*4+MID({c:DOCUMENTO}{r},3,1)*3+MID({c:DOCUMENTO}{r},4,1)*2+MID({c:DOCUMENTO}{r},5,1)*9+MID({c:DOCUMENTO}{r},6,1)*8+MID({c:DOCUMENTO}{r},7,1)*7+MID({c:DOCUMENTO}{r},8,1)*6+MID({c:DOCUMENTO}{r},9,1)*5+MID({c:DOCUMENTO}{r},10,1)*4+MID({c:DOCUMENTO}{r},11,1)*3+MID({c:DOCUMENTO}{r},12,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*5+MID({c:DOCUMENTO}{r},2,1)*4+MID({c:DOCUMENTO}{r},3,1)*3+MID({c:DOCUMENTO}{r},4,1)*2+MID({c:DOCUMENTO}{r},5,1)*9+MID({c:DOCUMENTO}{r},6,1)*8+MID({c:DOCUMENTO}{r},7,1)*7+MID({c:DOCUMENTO}{r},8,1)*6+MID({c:DOCUMENTO}{r},9,1)*5+MID({c:DOCUMENTO}{r},10,1)*4+MID({c:DOCUMENTO}{r},11,1)*3+MID({c:DOCUMENTO}{r},12,1)*2,11))=MID({c:DOCUMENTO}{r},13,1)*1,IF(MOD(MID({c:DOCUMENTO}{r},1,1)*6+MID({c:DOCUMENTO}{r},2,1)*5+MID({c:DOCUMENTO}{r},3,1)*4+MID({c:DOCUMENTO}{r},4,1)*3+MID({c:DOCUMENTO}{r},5,1)*2+MID({c:DOCUMENTO}{r},6,1)*9+MID({c:DOCUMENTO}{r},7,1)*8+MID({c:DOCUMENTO}{r},8,1)*7+MID({c:DOCUMENTO}{r},9,1)*6+MID({c:DOCUMENTO}{r},10,1)*5+MID({c:DOCUMENTO}{r},11,1)*4+MID({c:DOCUMENTO}{r},12,1)*3+MID({c:DOCUMENTO}{r},13,1)*2,11)<2,0,11-MOD(MID({c:DOCUMENTO}{r},1,1)*6+MID({c:DOCUMENTO}{r},2,1)*5+MID({c:DOCUMENTO}{r},3,1)*4+MID({c:DOCUMENTO}{r},4,1)*3+MID({c:DOCUMENTO}{r},5,1)*2+MID({c:DOCUMENTO}{r},6,1)*9+MID({c:DOCUMENTO}{r},7,1)*8+MID({c:DOCUMENTO}{r},8,1)*7+MID({c:DOCUMENTO}{r},9,1)*6+MID({c:DOCUMENTO}{r},10,1)*5+MID({c:DOCUMENTO}{r},11,1)*4+MID({c:DOCUMENTO}{r},12,1)*3+MID({c:DOCUMENTO}{r},13,1)*2,11))=MID({c:DOCUMENTO}{r},14,1)*1),"Válido","Inválido")),"Inválido")),"Inválido"))` | Validação automática dos dígitos verificadores. |
| Qtd. compras (`QTD_COMPRAS`) | `=IF({c:ID_CLIENTE}{r}="","",COUNTIFS({rng:VEN_PEDIDOS.ID_CLIENTE},{c:ID_CLIENTE}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))` | Quantidade de pedidos faturados/entregues do cliente. |
| Total comprado (R$) (`TOTAL_COMPRADO`) | `=IF({c:ID_CLIENTE}{r}="","",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.ID_CLIENTE},{c:ID_CLIENTE}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))` | Receita líquida acumulada do cliente em pedidos faturados/entregues. |
| Ticket médio (R$) (`TICKET_MEDIO`) | `=IF(OR({c:ID_CLIENTE}{r}="",{c:QTD_COMPRAS}{r}=0),"",{c:TOTAL_COMPRADO}{r}/{c:QTD_COMPRAS}{r})` | Total comprado dividido pela quantidade de compras. |
| Última compra (`ULTIMA_COMPRA`) | `=IF({c:ID_CLIENTE}{r}="","",IF(SUMPRODUCT(MAX(({rng:VEN_PEDIDOS.ID_CLIENTE}={c:ID_CLIENTE}{r})*({rng:VEN_PEDIDOS.FATURADO}="Sim")*({rng:VEN_PEDIDOS.DATA})))=0,"",SUMPRODUCT(MAX(({rng:VEN_PEDIDOS.ID_CLIENTE}={c:ID_CLIENTE}{r})*({rng:VEN_PEDIDOS.FATURADO}="Sim")*({rng:VEN_PEDIDOS.DATA})))))` | Data do último pedido faturado/entregue do cliente. |
| Dias sem comprar (`DIAS_SEM_COMPRAR`) | `=IF(OR({c:ID_CLIENTE}{r}="",NOT(ISNUMBER({c:ULTIMA_COMPRA}{r}))),"",DATA_REFERENCIA-{c:ULTIMA_COMPRA}{r})` | Dias desde a última compra até a data de referência. |
| Frequência média (dias) (`FREQUENCIA_MEDIA`) | `=IF(OR({c:ID_CLIENTE}{r}="",{c:QTD_COMPRAS}{r}=0,NOT(ISNUMBER({c:DATA_CADASTRO}{r}))),"",(DATA_REFERENCIA-{c:DATA_CADASTRO}{r})/{c:QTD_COMPRAS}{r})` | Intervalo médio aproximado entre compras (dias desde o cadastro ÷ quantidade de compras). |
| Relacionamento (`SITUACAO_RELACIONAMENTO`) | `=IF({c:ID_CLIENTE}{r}="","",IF({c:SITUACAO}{r}<>"Ativo",{c:SITUACAO}{r},IF(NOT(ISNUMBER({c:ULTIMA_COMPRA}{r})),"Sem compras",IF({c:DIAS_SEM_COMPRAR}{r}>180,"Inativo (>180 dias)","Ativo"))))` | Leitura gerencial do relacionamento: ativo, inativo (>180 dias) ou sem compras. |

### CRM_ATIVIDADES — CRM — ATIVIDADES E FOLLOW-UPS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Atrasada? (`ATRASADA`) | `=IF({c:ID_ATIVIDADE}{r}="","",IF(AND({c:STATUS}{r}<>"Concluída",{c:STATUS}{r}<>"Cancelada",ISNUMBER({c:PRAZO}{r}),{c:PRAZO}{r}<DATA_REFERENCIA),"Sim","Não"))` | Sim quando o prazo venceu e a atividade não foi concluída/cancelada. |
| Dias de atraso (`DIAS_ATRASO`) | `=IF({c:ATRASADA}{r}="Sim",DATA_REFERENCIA-{c:PRAZO}{r},0)` | Dias corridos de atraso. |

### VEN_PRODUTOS — PRODUTOS E SKUs

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Custo médio (R$) (`CUSTO_MEDIO`) | `=IF({c:CODIGO}{r}="","",IFERROR(IF(SUMIFS({rng:COM_COMPRAS.QUANTIDADE},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida")>0,SUMIFS({rng:COM_COMPRAS.CUSTO_TOTAL},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida")/SUMIFS({rng:COM_COMPRAS.QUANTIDADE},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida"),{c:PRECO_CUSTO}{r}),{c:PRECO_CUSTO}{r}))` | Custo médio ponderado das compras recebidas; usa o custo unitário cadastrado quando não há compras recebidas. |
| Margem bruta (`MARGEM_BRUTA`) | `=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:PRECO_VENDA}{r})),{c:PRECO_VENDA}{r}<=0),"",({c:PRECO_VENDA}{r}-{c:PRECO_CUSTO}{r})/{c:PRECO_VENDA}{r})` | (Preço de venda − custo unitário) ÷ preço de venda. |
| Markup (`MARKUP`) | `=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:PRECO_CUSTO}{r})),{c:PRECO_CUSTO}{r}<=0),"",({c:PRECO_VENDA}{r}-{c:PRECO_CUSTO}{r})/{c:PRECO_CUSTO}{r})` | (Preço de venda − custo unitário) ÷ custo unitário. |
| Estoque atual (`ESTOQUE_ATUAL`) | `=IF({c:CODIGO}{r}="","",IFERROR(INDEX({rng:EST_SALDOS.SALDO_ATUAL},MATCH({c:CODIGO}{r},{rng:EST_SALDOS.CODIGO},0)),0))` | Saldo consolidado calculado em EST_SALDOS (compras recebidas − vendas faturadas ± movimentos ± produção ± inventário). |

### VEN_SERVICOS — SERVIÇOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Margem bruta (`MARGEM_BRUTA`) | `=IF(OR({c:CODIGO_SERVICO}{r}="",NOT(ISNUMBER({c:PRECO_BASE}{r})),{c:PRECO_BASE}{r}<=0),"",({c:PRECO_BASE}{r}-{c:CUSTO_BASE}{r})/{c:PRECO_BASE}{r})` | (Preço base − custo base) ÷ preço base. |
| Markup (`MARKUP`) | `=IF(OR({c:CODIGO_SERVICO}{r}="",NOT(ISNUMBER({c:CUSTO_BASE}{r})),{c:CUSTO_BASE}{r}<=0),"",({c:PRECO_BASE}{r}-{c:CUSTO_BASE}{r})/{c:CUSTO_BASE}{r})` | (Preço base − custo base) ÷ custo base. |

### VEN_ORCAMENTOS — ORÇAMENTOS E PROPOSTAS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Margem estimada (`MARGEM_ESTIMADA`) | `=IF(OR({c:ID_ORCAMENTO}{r}="",NOT(ISNUMBER({c:VALOR_PROPOSTO}{r})),{c:VALOR_PROPOSTO}{r}<=0),"",({c:VALOR_PROPOSTO}{r}-{c:CUSTO_ESTIMADO}{r})/{c:VALOR_PROPOSTO}{r})` | (Valor proposto − custo estimado) ÷ valor proposto. |
| Probabilidade (`PROBABILIDADE`) | `=IF({c:ID_ORCAMENTO}{r}="","",IF({c:STATUS}{r}="Aprovado",1,IF({c:STATUS}{r}="Enviado",0.5,IF({c:STATUS}{r}="Rascunho",0.1,0))))` | Peso gerencial por situação: Aprovado 100%, Enviado 50%, Rascunho 10%, demais 0%. |
| Valor ponderado (R$) (`VALOR_PONDERADO`) | `=IF({c:ID_ORCAMENTO}{r}="","",IFERROR({c:VALOR_PROPOSTO}{r}*{c:PROBABILIDADE}{r},0))` | Valor proposto × probabilidade. |
| Dias até a validade (`DIAS_VALIDADE`) | `=IF(OR({c:ID_ORCAMENTO}{r}="",NOT(ISNUMBER({c:VALIDADE}{r}))),"",{c:VALIDADE}{r}-DATA_REFERENCIA)` | Validade − data de referência (negativo se vencido). |
| Situação da validade (`SITUACAO_VALIDADE`) | `=IF({c:ID_ORCAMENTO}{r}="","",IF(OR({c:STATUS}{r}="Aprovado"),"Aprovado",IF(OR({c:STATUS}{r}="Recusado",{c:STATUS}{r}="Cancelado"),{c:STATUS}{r},IF(AND(ISNUMBER({c:VALIDADE}{r}),{c:VALIDADE}{r}<DATA_REFERENCIA),"Expirado",IF({c:STATUS}{r}="Enviado","Vigente","Rascunho")))))` | Leitura da validade considerando a situação do orçamento. |

### VEN_PEDIDOS — PEDIDOS DE VENDA — CABEÇALHO

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Faturado? (`FATURADO`) | `=IF({c:ID_PEDIDO}{r}="","",IF(OR({c:STATUS}{r}="Faturado",{c:STATUS}{r}="Entregue"),"Sim","Não"))` | Sim para pedidos com situação Faturado ou Entregue (reconhecimento gerencial de receita). |
| Ano (`ANO`) | `=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",YEAR({c:DATA}{r}))` | Ano do pedido. |
| Mês (`MES`) | `=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",MONTH({c:DATA}{r}))` | Mês do pedido (1 a 12). |
| Qtd. itens (`QTD_ITENS`) | `=IF({c:ID_PEDIDO}{r}="","",COUNTIFS({rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))` | Quantidade de linhas de item vinculadas ao pedido. |
| Valor bruto (R$) (`VALOR_BRUTO`) | `=IF({c:ID_PEDIDO}{r}="","",SUMIFS({rng:VEN_ITENS.BRUTO},{rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))` | Soma de quantidade × preço unitário dos itens, antes de descontos. |
| Descontos itens (R$) (`DESCONTOS_ITENS`) | `=IF({c:ID_PEDIDO}{r}="","",SUMIFS({rng:VEN_ITENS.DESCONTO},{rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))` | Soma dos descontos informados nos itens. |
| Receita líquida (R$) (`RECEITA_LIQUIDA`) | `=IF({c:ID_PEDIDO}{r}="","",MAX(0,{c:VALOR_BRUTO}{r}-{c:DESCONTOS_ITENS}{r}-IF(ISNUMBER({c:DESCONTO_EXTRA}{r}),{c:DESCONTO_EXTRA}{r},0)))` | Valor bruto − descontos dos itens − desconto extra do pedido. |
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_PEDIDO}{r}="","",SUMIFS({rng:VEN_ITENS.CUSTO_TOTAL},{rng:VEN_ITENS.ID_PEDIDO},{c:ID_PEDIDO}{r}))` | Soma do custo dos itens (produto: custo médio; serviço: custo base). |
| Lucro bruto (R$) (`LUCRO_BRUTO`) | `=IF({c:ID_PEDIDO}{r}="","",{c:RECEITA_LIQUIDA}{r}-{c:CUSTO_TOTAL}{r})` | Receita líquida − custo total. |
| Margem bruta (`MARGEM_BRUTA`) | `=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:RECEITA_LIQUIDA}{r})),{c:RECEITA_LIQUIDA}{r}<=0),"",{c:LUCRO_BRUTO}{r}/{c:RECEITA_LIQUIDA}{r})` | Lucro bruto ÷ receita líquida. |
| Comissão (R$) (`COMISSAO_VALOR`) | `=IF({c:ID_PEDIDO}{r}="","",{c:RECEITA_LIQUIDA}{r}*IF(ISNUMBER({c:COMISSAO_PERC}{r}),{c:COMISSAO_PERC}{r},CFG_COMISSAO))` | Receita líquida × comissão do pedido (ou CFG_COMISSAO). |
| Resultado após comissão (R$) (`RESULTADO_APOS_COMISSAO`) | `=IF({c:ID_PEDIDO}{r}="","",{c:LUCRO_BRUTO}{r}-{c:COMISSAO_VALOR}{r})` | Lucro bruto − comissão. |
| Dias p/ 1º vencimento (`DIAS_PARA_VENCER`) | `=IF(OR({c:ID_PEDIDO}{r}="",NOT(ISNUMBER({c:PRIMEIRO_VENCIMENTO}{r}))),"",{c:PRIMEIRO_VENCIMENTO}{r}-DATA_REFERENCIA)` | Primeiro vencimento − data de referência. |

### VEN_ITENS — PEDIDOS DE VENDA — ITENS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Descrição (`DESCRICAO`) | `=IF({c:ID_ITEM}{r}="","",IF({c:TIPO_ITEM}{r}="Produto",IFERROR(INDEX({rng:VEN_PRODUTOS.DESCRICAO},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_PRODUTOS.CODIGO},0)),"PRODUTO NÃO ENCONTRADO"),IF({c:TIPO_ITEM}{r}="Serviço",IFERROR(INDEX({rng:VEN_SERVICOS.DESCRICAO},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_SERVICOS.CODIGO_SERVICO},0)),"SERVIÇO NÃO ENCONTRADO"),"")))` | Descrição obtida automaticamente do cadastro de produto ou serviço. |
| Bruto (R$) (`BRUTO`) | `=IF({c:ID_ITEM}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:PRECO_UNITARIO}{r},0))` | Quantidade × preço unitário. |
| Subtotal (R$) (`SUBTOTAL`) | `=IF({c:ID_ITEM}{r}="","",MAX(0,{c:BRUTO}{r}-IF(ISNUMBER({c:DESCONTO}{r}),{c:DESCONTO}{r},0)))` | Bruto − desconto do item. |
| Custo unitário (R$) (`CUSTO_UNITARIO`) | `=IF({c:ID_ITEM}{r}="","",IF({c:TIPO_ITEM}{r}="Produto",IFERROR(INDEX({rng:VEN_PRODUTOS.CUSTO_MEDIO},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_PRODUTOS.CODIGO},0)),0),IF({c:TIPO_ITEM}{r}="Serviço",IFERROR(INDEX({rng:VEN_SERVICOS.CUSTO_BASE},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_SERVICOS.CODIGO_SERVICO},0)),0),0)))` | Custo unitário do produto (custo médio) ou do serviço (custo base). |
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_ITEM}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:CUSTO_UNITARIO}{r},0))` | Quantidade × custo unitário. |
| Lucro (R$) (`LUCRO`) | `=IF({c:ID_ITEM}{r}="","",{c:SUBTOTAL}{r}-{c:CUSTO_TOTAL}{r})` | Subtotal − custo total. |
| Margem (`MARGEM`) | `=IF(OR({c:ID_ITEM}{r}="",NOT(ISNUMBER({c:SUBTOTAL}{r})),{c:SUBTOTAL}{r}<=0),"",{c:LUCRO}{r}/{c:SUBTOTAL}{r})` | Lucro ÷ subtotal. |
| Categoria do item (`CATEGORIA_ITEM`) | `=IF({c:ID_ITEM}{r}="","",IF({c:TIPO_ITEM}{r}="Produto",IFERROR(INDEX({rng:VEN_PRODUTOS.CATEGORIA},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_PRODUTOS.CODIGO},0)),""),IF({c:TIPO_ITEM}{r}="Serviço",IFERROR(INDEX({rng:VEN_SERVICOS.CATEGORIA},MATCH({c:CODIGO_ITEM}{r},{rng:VEN_SERVICOS.CODIGO_SERVICO},0)),""),"")))` | Categoria do produto/serviço obtida do cadastro. |
| Data do pedido (`DATA_PEDIDO`) | `=IF({c:ID_PEDIDO}{r}="","",IFERROR(IF(INDEX({rng:VEN_PEDIDOS.DATA},MATCH({c:ID_PEDIDO}{r},{rng:VEN_PEDIDOS.ID_PEDIDO},0))="","",INDEX({rng:VEN_PEDIDOS.DATA},MATCH({c:ID_PEDIDO}{r},{rng:VEN_PEDIDOS.ID_PEDIDO},0))),""))` | Data do pedido (lookup em VEN_PEDIDOS) usada nos relatórios por período. |
| Situação do pedido (`STATUS_PEDIDO`) | `=IF({c:ID_PEDIDO}{r}="","",IFERROR(INDEX({rng:VEN_PEDIDOS.STATUS},MATCH({c:ID_PEDIDO}{r},{rng:VEN_PEDIDOS.ID_PEDIDO},0)),""))` | Situação do pedido (lookup). |
| Faturado? (`FATURADO`) | `=IF({c:STATUS_PEDIDO}{r}="","",IF(OR({c:STATUS_PEDIDO}{r}="Faturado",{c:STATUS_PEDIDO}{r}="Entregue"),"Sim","Não"))` | Sim quando o pedido está Faturado ou Entregue. |

### VEN_METAS — METAS COMERCIAIS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Realizado (R$) (`REALIZADO`) | `=IF({c:ID_META}{r}="","",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.ANO},{c:ANO}{r},{rng:VEN_PEDIDOS.MES},{c:MES}{r},{rng:VEN_PEDIDOS.VENDEDOR},{c:VENDEDOR}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))` | Receita líquida realizada pelo vendedor no ano/mês. |
| Atingimento (`ATINGIMENTO`) | `=IF(OR({c:ID_META}{r}="",NOT(ISNUMBER({c:META_FATURAMENTO}{r})),{c:META_FATURAMENTO}{r}<=0),"",{c:REALIZADO}{r}/{c:META_FATURAMENTO}{r})` | Realizado ÷ meta. |
| Falta para a meta (R$) (`FALTA`) | `=IF({c:ID_META}{r}="","",IFERROR({c:META_FATURAMENTO}{r}-{c:REALIZADO}{r},0))` | Meta − realizado (negativo quando superada). |

### COM_FORNECEDORES — FORNECEDORES

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Documento válido? (`DOC_VALIDO`) | `=IF({c:CNPJ}{r}="","",IFERROR(IF(LEN({c:CNPJ}{r})=11,IF({c:CNPJ}{r}=REPT(LEFT({c:CNPJ}{r},1),11),"Inválido",IF(AND(IF(MOD(MID({c:CNPJ}{r},1,1)*10+MID({c:CNPJ}{r},2,1)*9+MID({c:CNPJ}{r},3,1)*8+MID({c:CNPJ}{r},4,1)*7+MID({c:CNPJ}{r},5,1)*6+MID({c:CNPJ}{r},6,1)*5+MID({c:CNPJ}{r},7,1)*4+MID({c:CNPJ}{r},8,1)*3+MID({c:CNPJ}{r},9,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*10+MID({c:CNPJ}{r},2,1)*9+MID({c:CNPJ}{r},3,1)*8+MID({c:CNPJ}{r},4,1)*7+MID({c:CNPJ}{r},5,1)*6+MID({c:CNPJ}{r},6,1)*5+MID({c:CNPJ}{r},7,1)*4+MID({c:CNPJ}{r},8,1)*3+MID({c:CNPJ}{r},9,1)*2,11))=MID({c:CNPJ}{r},10,1)*1,IF(MOD(MID({c:CNPJ}{r},1,1)*11+MID({c:CNPJ}{r},2,1)*10+MID({c:CNPJ}{r},3,1)*9+MID({c:CNPJ}{r},4,1)*8+MID({c:CNPJ}{r},5,1)*7+MID({c:CNPJ}{r},6,1)*6+MID({c:CNPJ}{r},7,1)*5+MID({c:CNPJ}{r},8,1)*4+MID({c:CNPJ}{r},9,1)*3+MID({c:CNPJ}{r},10,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*11+MID({c:CNPJ}{r},2,1)*10+MID({c:CNPJ}{r},3,1)*9+MID({c:CNPJ}{r},4,1)*8+MID({c:CNPJ}{r},5,1)*7+MID({c:CNPJ}{r},6,1)*6+MID({c:CNPJ}{r},7,1)*5+MID({c:CNPJ}{r},8,1)*4+MID({c:CNPJ}{r},9,1)*3+MID({c:CNPJ}{r},10,1)*2,11))=MID({c:CNPJ}{r},11,1)*1),"Válido","Inválido")),IF(LEN({c:CNPJ}{r})=14,IF({c:CNPJ}{r}=REPT(LEFT({c:CNPJ}{r},1),14),"Inválido",IF(AND(IF(MOD(MID({c:CNPJ}{r},1,1)*5+MID({c:CNPJ}{r},2,1)*4+MID({c:CNPJ}{r},3,1)*3+MID({c:CNPJ}{r},4,1)*2+MID({c:CNPJ}{r},5,1)*9+MID({c:CNPJ}{r},6,1)*8+MID({c:CNPJ}{r},7,1)*7+MID({c:CNPJ}{r},8,1)*6+MID({c:CNPJ}{r},9,1)*5+MID({c:CNPJ}{r},10,1)*4+MID({c:CNPJ}{r},11,1)*3+MID({c:CNPJ}{r},12,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*5+MID({c:CNPJ}{r},2,1)*4+MID({c:CNPJ}{r},3,1)*3+MID({c:CNPJ}{r},4,1)*2+MID({c:CNPJ}{r},5,1)*9+MID({c:CNPJ}{r},6,1)*8+MID({c:CNPJ}{r},7,1)*7+MID({c:CNPJ}{r},8,1)*6+MID({c:CNPJ}{r},9,1)*5+MID({c:CNPJ}{r},10,1)*4+MID({c:CNPJ}{r},11,1)*3+MID({c:CNPJ}{r},12,1)*2,11))=MID({c:CNPJ}{r},13,1)*1,IF(MOD(MID({c:CNPJ}{r},1,1)*6+MID({c:CNPJ}{r},2,1)*5+MID({c:CNPJ}{r},3,1)*4+MID({c:CNPJ}{r},4,1)*3+MID({c:CNPJ}{r},5,1)*2+MID({c:CNPJ}{r},6,1)*9+MID({c:CNPJ}{r},7,1)*8+MID({c:CNPJ}{r},8,1)*7+MID({c:CNPJ}{r},9,1)*6+MID({c:CNPJ}{r},10,1)*5+MID({c:CNPJ}{r},11,1)*4+MID({c:CNPJ}{r},12,1)*3+MID({c:CNPJ}{r},13,1)*2,11)<2,0,11-MOD(MID({c:CNPJ}{r},1,1)*6+MID({c:CNPJ}{r},2,1)*5+MID({c:CNPJ}{r},3,1)*4+MID({c:CNPJ}{r},4,1)*3+MID({c:CNPJ}{r},5,1)*2+MID({c:CNPJ}{r},6,1)*9+MID({c:CNPJ}{r},7,1)*8+MID({c:CNPJ}{r},8,1)*7+MID({c:CNPJ}{r},9,1)*6+MID({c:CNPJ}{r},10,1)*5+MID({c:CNPJ}{r},11,1)*4+MID({c:CNPJ}{r},12,1)*3+MID({c:CNPJ}{r},13,1)*2,11))=MID({c:CNPJ}{r},14,1)*1),"Válido","Inválido")),"Inválido")),"Inválido"))` | Validação automática de CPF/CNPJ. |
| Qtd. compras (`QTD_COMPRAS`) | `=IF({c:ID_FORNECEDOR}{r}="","",COUNTIFS({rng:COM_COMPRAS.ID_FORNECEDOR},{c:ID_FORNECEDOR}{r},{rng:COM_COMPRAS.STATUS},"Recebida"))` | Quantidade de compras recebidas do fornecedor. |
| Total comprado (R$) (`TOTAL_COMPRADO`) | `=IF({c:ID_FORNECEDOR}{r}="","",SUMIFS({rng:COM_COMPRAS.CUSTO_TOTAL},{rng:COM_COMPRAS.ID_FORNECEDOR},{c:ID_FORNECEDOR}{r},{rng:COM_COMPRAS.STATUS},"Recebida"))` | Custo total das compras recebidas do fornecedor. |
| Última compra (`ULTIMA_COMPRA`) | `=IF({c:ID_FORNECEDOR}{r}="","",IF(SUMPRODUCT(MAX(({rng:COM_COMPRAS.ID_FORNECEDOR}={c:ID_FORNECEDOR}{r})*({rng:COM_COMPRAS.STATUS}="Recebida")*({rng:COM_COMPRAS.DATA_PEDIDO})))=0,"",SUMPRODUCT(MAX(({rng:COM_COMPRAS.ID_FORNECEDOR}={c:ID_FORNECEDOR}{r})*({rng:COM_COMPRAS.STATUS}="Recebida")*({rng:COM_COMPRAS.DATA_PEDIDO})))))` | Data da última compra recebida. |
| Prazo médio de entrega (dias) (`PRAZO_MEDIO_ENTREGA`) | `=IF({c:ID_FORNECEDOR}{r}="","",IFERROR(AVERAGEIFS({rng:COM_COMPRAS.DIAS_ENTREGA},{rng:COM_COMPRAS.ID_FORNECEDOR},{c:ID_FORNECEDOR}{r},{rng:COM_COMPRAS.STATUS},"Recebida"),""))` | Média de dias entre o pedido e o recebimento das compras recebidas. |

### COM_COTACOES — COTAÇÕES DE COMPRA

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Descrição (`DESCRICAO`) | `=IF({c:ID_COTACAO}{r}="","",IFERROR(INDEX({rng:VEN_PRODUTOS.DESCRICAO},MATCH({c:CODIGO_PRODUTO}{r},{rng:VEN_PRODUTOS.CODIGO},0)),"PRODUTO NÃO ENCONTRADO"))` | Descrição do produto (lookup). |
| Total (R$) (`TOTAL`) | `=IF({c:ID_COTACAO}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:PRECO_UNITARIO}{r},0))` | Quantidade × preço unitário. |
| Previsão de entrega (`DATA_PREVISTA_ENTREGA`) | `=IF(OR({c:ID_COTACAO}{r}="",NOT(ISNUMBER({c:DATA}{r})),NOT(ISNUMBER({c:PRAZO_ENTREGA_DIAS}{r}))),"",{c:DATA}{r}+{c:PRAZO_ENTREGA_DIAS}{r})` | Data da cotação + prazo de entrega. |

### COM_COMPRAS — COMPRAS E ORDENS DE COMPRA

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Descrição (`DESCRICAO`) | `=IF({c:ID_COMPRA}{r}="","",IFERROR(INDEX({rng:VEN_PRODUTOS.DESCRICAO},MATCH({c:CODIGO_PRODUTO}{r},{rng:VEN_PRODUTOS.CODIGO},0)),"PRODUTO NÃO ENCONTRADO"))` | Descrição do produto (lookup). |
| Total produtos (R$) (`TOTAL`) | `=IF({c:ID_COMPRA}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:PRECO_UNITARIO}{r},0))` | Quantidade × preço unitário. |
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_COMPRA}{r}="","",{c:TOTAL}{r}+IF(ISNUMBER({c:FRETE}{r}),{c:FRETE}{r},0)+IF(ISNUMBER({c:OUTRAS_DESPESAS}{r}),{c:OUTRAS_DESPESAS}{r},0))` | Total dos produtos + frete + outras despesas (base do custo médio e das parcelas). |
| Dias de entrega (`DIAS_ENTREGA`) | `=IF(OR({c:ID_COMPRA}{r}="",NOT(ISNUMBER({c:DATA_PEDIDO}{r})),NOT(ISNUMBER({c:DATA_RECEBIMENTO}{r}))),"",{c:DATA_RECEBIMENTO}{r}-{c:DATA_PEDIDO}{r})` | Data de recebimento − data do pedido. |
| Entrega atrasada? (`ENTREGA_ATRASADA`) | `=IF({c:ID_COMPRA}{r}="","",IF(AND({c:STATUS}{r}<>"Recebida",{c:STATUS}{r}<>"Cancelada",ISNUMBER({c:DATA_PREVISTA}{r}),{c:DATA_PREVISTA}{r}<DATA_REFERENCIA),"Sim","Não"))` | Sim quando a previsão venceu e a compra ainda não foi recebida/cancelada. |

### EST_MOVIMENTOS — MOVIMENTOS MANUAIS DE ESTOQUE

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Valor total (R$) (`VALOR_TOTAL`) | `=IF({c:ID_MOVIMENTO}{r}="","",IFERROR({c:QUANTIDADE}{r}*IF(ISNUMBER({c:CUSTO_UNITARIO}{r}),{c:CUSTO_UNITARIO}{r},0),0))` | Quantidade × custo unitário. |
| Efeito no estoque (`EFEITO_ESTOQUE`) | `=IF({c:ID_MOVIMENTO}{r}="","",IF(OR({c:TIPO}{r}="Saldo inicial",{c:TIPO}{r}="Entrada",{c:TIPO}{r}="Ajuste positivo",{c:TIPO}{r}="Devolução"),IFERROR({c:QUANTIDADE}{r},0),IF(OR({c:TIPO}{r}="Saída",{c:TIPO}{r}="Ajuste negativo",{c:TIPO}{r}="Perda"),-IFERROR({c:QUANTIDADE}{r},0),0)))` | Quantidade com sinal: entradas positivas, saídas negativas; Transferência não altera o saldo consolidado. |

### EST_INVENTARIO — INVENTÁRIO FÍSICO

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Qtd. no sistema (`QTD_SISTEMA`) | `=IF({c:ID_INVENTARIO}{r}="","",IFERROR(INDEX({rng:EST_SALDOS.SALDO_ATUAL},MATCH({c:CODIGO_PRODUTO}{r},{rng:EST_SALDOS.CODIGO},0)),""))` | Saldo atual do produto em EST_SALDOS no momento do cálculo. |
| Diferença (`DIFERENCA`) | `=IF(OR({c:ID_INVENTARIO}{r}="",NOT(ISNUMBER({c:QTD_SISTEMA}{r}))),"",IFERROR({c:QTD_CONTADA}{r}-{c:QTD_SISTEMA}{r},0))` | Quantidade contada − quantidade no sistema (positiva = sobra; negativa = falta). |
| Custo unitário (R$) (`CUSTO_UNITARIO`) | `=IF({c:ID_INVENTARIO}{r}="","",IFERROR(INDEX({rng:EST_SALDOS.CUSTO_MEDIO_EFETIVO},MATCH({c:CODIGO_PRODUTO}{r},{rng:EST_SALDOS.CODIGO},0)),0))` | Custo médio efetivo do produto (lookup em EST_SALDOS). |
| Valor do ajuste (R$) (`VALOR_AJUSTE`) | `=IF(OR({c:ID_INVENTARIO}{r}="",NOT(ISNUMBER({c:DIFERENCA}{r}))),"",{c:DIFERENCA}{r}*{c:CUSTO_UNITARIO}{r})` | Diferença × custo unitário. |

### EST_SALDOS — SALDOS E CLASSIFICAÇÃO ABC DO ESTOQUE

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Código do produto (`CODIGO`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",{cell:VEN_PRODUTOS.CODIGO})` | Espelho do código em VEN_PRODUTOS (mesma linha). |
| Descrição (`DESCRICAO`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",{cell:VEN_PRODUTOS.DESCRICAO})` | Espelho da descrição. |
| Unidade (`UNIDADE`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",{cell:VEN_PRODUTOS.UNIDADE})` | Espelho da unidade. |
| Categoria (`CATEGORIA`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",{cell:VEN_PRODUTOS.CATEGORIA})` | Espelho da categoria do produto. |
| Estoque mínimo (`ESTOQUE_MINIMO`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",IF(ISNUMBER({cell:VEN_PRODUTOS.ESTOQUE_MINIMO}),{cell:VEN_PRODUTOS.ESTOQUE_MINIMO},CFG_ESTOQUE_MIN))` | Mínimo do produto ou CFG_ESTOQUE_MIN. |
| Estoque máximo (`ESTOQUE_MAXIMO`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",IF(ISNUMBER({cell:VEN_PRODUTOS.ESTOQUE_MAXIMO}),{cell:VEN_PRODUTOS.ESTOQUE_MAXIMO},CFG_ESTOQUE_MAX))` | Máximo do produto ou CFG_ESTOQUE_MAX. |
| Estoque de segurança (`ESTOQUE_SEGURANCA`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",IF(ISNUMBER({cell:VEN_PRODUTOS.ESTOQUE_SEGURANCA}),{cell:VEN_PRODUTOS.ESTOQUE_SEGURANCA},0))` | Estoque de segurança do produto. |
| Custo unitário (R$) (`CUSTO_UNITARIO`) | `=IF({cell:VEN_PRODUTOS.CODIGO}="","",IF(ISNUMBER({cell:VEN_PRODUTOS.PRECO_CUSTO}),{cell:VEN_PRODUTOS.PRECO_CUSTO},0))` | Custo cadastrado no produto. |
| Compras recebidas (qtd) (`COMPRAS_QTD`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:COM_COMPRAS.QUANTIDADE},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida"))` | Soma das quantidades de compras com situação Recebida. |
| Compras recebidas (R$) (`COMPRAS_VALOR`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:COM_COMPRAS.CUSTO_TOTAL},{rng:COM_COMPRAS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:COM_COMPRAS.STATUS},"Recebida"))` | Custo total das compras recebidas (inclui frete e outras despesas). |
| Custo médio das compras (R$) (`CUSTO_MEDIO_COMPRAS`) | `=IF(OR({c:CODIGO}{r}="",{c:COMPRAS_QTD}{r}<=0),"",{c:COMPRAS_VALOR}{r}/{c:COMPRAS_QTD}{r})` | Compras recebidas (R$) ÷ compras recebidas (qtd). |
| Custo médio efetivo (R$) (`CUSTO_MEDIO_EFETIVO`) | `=IF({c:CODIGO}{r}="","",IF(ISNUMBER({c:CUSTO_MEDIO_COMPRAS}{r}),{c:CUSTO_MEDIO_COMPRAS}{r},{c:CUSTO_UNITARIO}{r}))` | Custo médio das compras ou, na ausência, custo cadastrado. |
| Movimentos manuais (qtd) (`MOVIMENTOS`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:EST_MOVIMENTOS.EFEITO_ESTOQUE},{rng:EST_MOVIMENTOS.CODIGO_PRODUTO},{c:CODIGO}{r}))` | Efeito líquido dos movimentos manuais (saldo inicial, entradas, saídas, ajustes etc.). |
| Produção concluída (qtd) (`PRODUCAO_ENTRADA`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:PRO_ORDENS.QUANTIDADE_PRODUZIDA},{rng:PRO_ORDENS.CODIGO_PRODUTO},{c:CODIGO}{r},{rng:PRO_ORDENS.STATUS},"Concluída"))` | Quantidade produzida em ordens de produção concluídas. |
| Vendas faturadas (qtd) (`SAIDAS_VENDAS`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:VEN_ITENS.QUANTIDADE},{rng:VEN_ITENS.CODIGO_ITEM},{c:CODIGO}{r},{rng:VEN_ITENS.TIPO_ITEM},"Produto",{rng:VEN_ITENS.FATURADO},"Sim"))` | Quantidade vendida em pedidos faturados/entregues (somente itens do tipo Produto). |
| Consumo em produção (qtd) (`CONSUMO_PRODUCAO`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:PRO_CONSUMOS.QUANTIDADE},{rng:PRO_CONSUMOS.CODIGO_COMPONENTE},{c:CODIGO}{r}))` | Quantidade consumida como componente em ordens de produção. |
| Saldo atual (`SALDO_ATUAL`) | `=IF({c:CODIGO}{r}="","",{c:COMPRAS_QTD}{r}+{c:MOVIMENTOS}{r}+{c:PRODUCAO_ENTRADA}{r}-{c:SAIDAS_VENDAS}{r}-{c:CONSUMO_PRODUCAO}{r})` | Compras recebidas + movimentos + produção − vendas faturadas − consumo em produção. |
| Valor imobilizado (R$) (`VALOR_ESTOQUE`) | `=IF({c:CODIGO}{r}="","",{c:SALDO_ATUAL}{r}*{c:CUSTO_MEDIO_EFETIVO}{r})` | Saldo atual × custo médio efetivo. Pode ficar negativo se houver saída sem entrada. |
| Status do estoque (`STATUS_ESTOQUE`) | `=IF({c:CODIGO}{r}="","",IF({c:SALDO_ATUAL}{r}<=0,"Ruptura",IF({c:SALDO_ATUAL}{r}<={c:ESTOQUE_MINIMO}{r},"Crítico",IF({c:SALDO_ATUAL}{r}<={c:ESTOQUE_SEGURANCA}{r},"Atenção","Normal"))))` | Ruptura (≤0), Crítico (≤ mínimo), Atenção (≤ segurança) ou Normal. |
| Vendas 90 dias (qtd) (`VENDAS_90D`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:VEN_ITENS.QUANTIDADE},{rng:VEN_ITENS.CODIGO_ITEM},{c:CODIGO}{r},{rng:VEN_ITENS.TIPO_ITEM},"Produto",{rng:VEN_ITENS.FATURADO},"Sim",{rng:VEN_ITENS.DATA_PEDIDO},">="&(DATA_REFERENCIA-90)))` | Quantidade vendida (produto) nos 90 dias anteriores à data de referência. |
| Média de vendas/dia (`MEDIA_VENDAS_DIA`) | `=IF({c:CODIGO}{r}="","",{c:VENDAS_90D}{r}/90)` | Vendas dos últimos 90 dias ÷ 90. |
| Ponto de reposição (`PONTO_REPOSICAO`) | `=IF({c:CODIGO}{r}="","",IF({c:MEDIA_VENDAS_DIA}{r}>0,ROUNDUP({c:MEDIA_VENDAS_DIA}{r}*CFG_PRAZO_SEG+{c:ESTOQUE_SEGURANCA}{r},0),{c:ESTOQUE_MINIMO}{r}))` | Média de vendas/dia × prazo de segurança + estoque de segurança; se sem vendas, usa o estoque mínimo. |
| Alerta de reposição (`ALERTA_REPOSICAO`) | `=IF(AND({c:CODIGO}{r}<>"",{c:SALDO_ATUAL}{r}<={c:PONTO_REPOSICAO}{r}),"Repor","")` | 'Repor' quando o saldo atual está igual ou abaixo do ponto de reposição. |
| Cobertura (dias) (`DIAS_COBERTURA`) | `=IF(OR({c:CODIGO}{r}="",{c:MEDIA_VENDAS_DIA}{r}<=0),"",{c:SALDO_ATUAL}{r}/{c:MEDIA_VENDAS_DIA}{r})` | Saldo atual ÷ média de vendas/dia. |
| Custo vendas 90d (R$) (`CUSTO_VENDAS_90D`) | `=IF({c:CODIGO}{r}="","",SUMIFS({rng:VEN_ITENS.CUSTO_TOTAL},{rng:VEN_ITENS.CODIGO_ITEM},{c:CODIGO}{r},{rng:VEN_ITENS.TIPO_ITEM},"Produto",{rng:VEN_ITENS.FATURADO},"Sim",{rng:VEN_ITENS.DATA_PEDIDO},">="&(DATA_REFERENCIA-90)))` | Custo dos produtos vendidos nos últimos 90 dias. |
| Giro (90 dias) (`GIRO_90D`) | `=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:VALOR_ESTOQUE}{r})),{c:VALOR_ESTOQUE}{r}<=0),"",{c:CUSTO_VENDAS_90D}{r}/{c:VALOR_ESTOQUE}{r})` | Custo das vendas de 90 dias ÷ valor do estoque (giro do período de 90 dias). |
| Ranking por valor (`RANK_VALOR`) | `=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:VALOR_ESTOQUE}{r})),{c:VALOR_ESTOQUE}{r}<=0),"",COUNTIFS({rng:VALOR_ESTOQUE},">"&{c:VALOR_ESTOQUE}{r})+COUNTIFS({rng:VALOR_ESTOQUE},{c:VALOR_ESTOQUE}{r},{rng:CODIGO},"<="&{c:CODIGO}{r}))` | Posição do produto por valor imobilizado (1 = maior), com desempate pelo código. |
| Valor acumulado (R$) (`VALOR_ACUMULADO`) | `=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:RANK_VALOR}{r}))),"",SUMIFS({rng:VALOR_ESTOQUE},{rng:RANK_VALOR},"<="&{c:RANK_VALOR}{r}))` | Soma do valor dos produtos com ranking menor ou igual ao do produto. |
| % acumulado (`PERCENTUAL_ACUMULADO`) | `=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:VALOR_ACUMULADO}{r})),SUM({rng:VALOR_ESTOQUE})<=0),"",{c:VALOR_ACUMULADO}{r}/SUM({rng:VALOR_ESTOQUE}))` | Valor acumulado ÷ valor total do estoque. |
| Classe ABC (`CLASSE_ABC`) | `=IF(OR({c:CODIGO}{r}="",NOT(ISNUMBER({c:PERCENTUAL_ACUMULADO}{r})),SUM({rng:VALOR_ESTOQUE})<=0),"",IF(({c:VALOR_ACUMULADO}{r}-{c:VALOR_ESTOQUE}{r})/SUM({rng:VALOR_ESTOQUE})<CFG_ABC_A,"A",IF(({c:VALOR_ACUMULADO}{r}-{c:VALOR_ESTOQUE}{r})/SUM({rng:VALOR_ESTOQUE})<CFG_ABC_B,"B","C")))` | Classe definida pelo valor acumulado anterior: A enquanto o acumulado anterior for menor que CFG_ABC_A; B enquanto menor que CFG_ABC_B; C nos demais. O item que cruza o limite pertence à classe que está sendo encerrada. |

### FIN_RECEBER — CONTAS A RECEBER — PARCELAS DE VENDAS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| ID Título (`ID_TITULO`) | `=IF(AND(INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),0),INDEX({rng:VEN_PEDIDOS.FATURADO},{slot12})="Sim",ISNUMBER(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})>0),INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})&"-"&TEXT({parcela12},"00"),"")` | Identificador da parcela (ID_PEDIDO-PARCELA). |
| ID Pedido (`ID_PEDIDO`) | `=IF(AND(INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),0),INDEX({rng:VEN_PEDIDOS.FATURADO},{slot12})="Sim",ISNUMBER(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})>0),INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12}),"")` | Pedido de origem. |
| Parcela (`PARCELA`) | `=IF(AND(INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),0),INDEX({rng:VEN_PEDIDOS.FATURADO},{slot12})="Sim",ISNUMBER(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})>0),{parcela12},"")` | Número da parcela (1 a 12). |
| ID Cliente (`ID_CLIENTE`) | `=IF(AND(INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),0),INDEX({rng:VEN_PEDIDOS.FATURADO},{slot12})="Sim",ISNUMBER(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})>0),INDEX({rng:VEN_PEDIDOS.ID_CLIENTE},{slot12}),"")` | Cliente do pedido. |
| Cliente (`CLIENTE`) | `=IF(AND(INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),0),INDEX({rng:VEN_PEDIDOS.FATURADO},{slot12})="Sim",ISNUMBER(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})>0),IFERROR(INDEX({rng:CRM_CLIENTES.NOME},MATCH(INDEX({rng:VEN_PEDIDOS.ID_CLIENTE},{slot12}),{rng:CRM_CLIENTES.ID_CLIENTE},0)),""),"")` | Nome do cliente. |
| Vencimento (`VENCIMENTO`) | `=IF(AND(INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),0),INDEX({rng:VEN_PEDIDOS.FATURADO},{slot12})="Sim",ISNUMBER(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})>0),EDATE(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12}),{parcela12}-1),"")` | Vencimento da parcela (1º vencimento + (parcela-1) meses). |
| Valor (R$) (`VALOR`) | `=IF(AND(INDEX({rng:VEN_PEDIDOS.ID_PEDIDO},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),0),INDEX({rng:VEN_PEDIDOS.FATURADO},{slot12})="Sim",ISNUMBER(INDEX({rng:VEN_PEDIDOS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})>0),IF({parcela12}=INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),ROUND(INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12}),2)-ROUND(INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})/INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),2)*(INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12})-1),ROUND(INDEX({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{slot12})/INDEX({rng:VEN_PEDIDOS.PARCELAS},{slot12}),2)),"")` | Valor da parcela; a última absorve o arredondamento para fechar o total. |
| Recebido (R$) (`VALOR_RECEBIDO`) | `=IF({c:ID_TITULO}{r}="","",SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.ID_TITULO},{c:ID_TITULO}{r}))` | Soma dos recebimentos vinculados ao ID_TITULO em FIN_RECEBIMENTOS. |
| Saldo (R$) (`SALDO`) | `=IF({c:ID_TITULO}{r}="","",MAX(0,ROUND({c:VALOR}{r}-{c:VALOR_RECEBIDO}{r},2)))` | Valor − recebido (mínimo zero). |
| Situação (`SITUACAO`) | `=IF({c:ID_TITULO}{r}="","",IF({c:SALDO}{r}<=0.005,"Recebido",IF(AND(ISNUMBER({c:VENCIMENTO}{r}),{c:VENCIMENTO}{r}<DATA_REFERENCIA),"Vencido",IF({c:VALOR_RECEBIDO}{r}>0,"Parcial","Em aberto"))))` | Recebido, Vencido, Parcial ou Em aberto. |
| Dias de atraso (`DIAS_ATRASO`) | `=IF(AND({c:SITUACAO}{r}="Vencido",ISNUMBER({c:VENCIMENTO}{r})),DATA_REFERENCIA-{c:VENCIMENTO}{r},0)` | Dias corridos desde o vencimento quando vencido. |
| Juros/multa estimados (R$) (`JUROS_MULTA`) | `=IF({c:SITUACAO}{r}="Vencido",ROUND({c:SALDO}{r}*(CFG_MULTA+CFG_JUROS_MORA*({c:DIAS_ATRASO}{r}/30)),2),0)` | Estimativa configurável (CFG_MULTA + CFG_JUROS_MORA) — não substitui contrato. |
| Origem (`ORIGEM`) | `=IF({c:ID_TITULO}{r}="","","Venda")` | Origem do título (Venda). |

### FIN_RECEBER_AVULSO — CONTAS A RECEBER — TÍTULOS AVULSOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Valor atual (R$) (`VALOR_ATUAL`) | `=IF({c:ID_TITULO}{r}="","",MAX(0,IFERROR({c:VALOR_ORIGINAL}{r},0)-IFERROR({c:DESCONTO}{r},0)+IFERROR({c:JUROS}{r},0)+IFERROR({c:MULTA}{r},0)))` | Valor original − desconto + juros + multa. |
| Recebido (R$) (`VALOR_RECEBIDO`) | `=IF({c:ID_TITULO}{r}="","",SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.ID_TITULO},{c:ID_TITULO}{r}))` | Soma dos recebimentos vinculados ao título. |
| Saldo (R$) (`SALDO`) | `=IF({c:ID_TITULO}{r}="","",MAX(0,ROUND({c:VALOR_ATUAL}{r}-{c:VALOR_RECEBIDO}{r},2)))` | Valor atual − recebido. |
| Situação (`SITUACAO`) | `=IF({c:ID_TITULO}{r}="","",IF({c:CANCELADO}{r}="Sim","Cancelado",IF({c:SALDO}{r}<=0.005,"Recebido",IF(AND(ISNUMBER({c:VENCIMENTO}{r}),{c:VENCIMENTO}{r}<DATA_REFERENCIA),"Vencido",IF({c:VALOR_RECEBIDO}{r}>0,"Parcial","Em aberto")))))` | Recebido, Vencido, Parcial, Em aberto ou Cancelado. |
| Dias de atraso (`DIAS_ATRASO`) | `=IF(AND({c:SITUACAO}{r}="Vencido",ISNUMBER({c:VENCIMENTO}{r})),DATA_REFERENCIA-{c:VENCIMENTO}{r},0)` | Dias corridos de atraso. |
| Juros/multa estimados (R$) (`JUROS_MULTA_EST`) | `=IF({c:SITUACAO}{r}="Vencido",ROUND({c:SALDO}{r}*(CFG_MULTA+CFG_JUROS_MORA*({c:DIAS_ATRASO}{r}/30)),2),0)` | Encargos estimados conforme parâmetros configuráveis. |
| Grupo da categoria (`GRUPO_CATEGORIA`) | `=IF({c:ID_TITULO}{r}="","",IFERROR(INDEX({rng:00_CATEGORIAS.GRUPO},MATCH({c:ID_CATEGORIA}{r},{rng:00_CATEGORIAS.ID_CATEGORIA},0)),""))` | Grupo financeiro da categoria (lookup). |
| Ano (`ANO`) | `=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",YEAR({c:DATA_EMISSAO}{r}))` | Ano da emissão. |
| Mês (`MES`) | `=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",MONTH({c:DATA_EMISSAO}{r}))` | Mês da emissão. |

### FIN_RECEBIMENTOS — RECEBIMENTOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Título válido? (`TITULO_VALIDO`) | `=IF({c:ID_TITULO}{r}="","",IF(OR(COUNTIF({rng:FIN_RECEBER.ID_TITULO},{c:ID_TITULO}{r})>0,COUNTIF({rng:FIN_RECEBER_AVULSO.ID_TITULO},{c:ID_TITULO}{r})>0),"Sim","Não"))` | Confere se o título existe em FIN_RECEBER ou FIN_RECEBER_AVULSO. |

### FIN_PAGAR — CONTAS A PAGAR — PARCELAS DE COMPRAS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| ID Título (`ID_TITULO`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})&"-"&TEXT({parcela12},"00"),"")` | Identificador da parcela (ID_COMPRA-PARCELA). |
| ID Compra (`ID_COMPRA`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12}),"")` | Compra de origem. |
| Parcela (`PARCELA`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),{parcela12},"")` | Número da parcela (1 a 12). |
| ID Fornecedor (`ID_FORNECEDOR`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),INDEX({rng:COM_COMPRAS.ID_FORNECEDOR},{slot12}),"")` | Fornecedor da compra. |
| Fornecedor (`FORNECEDOR`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),IFERROR(INDEX({rng:COM_FORNECEDORES.RAZAO_SOCIAL},MATCH(INDEX({rng:COM_COMPRAS.ID_FORNECEDOR},{slot12}),{rng:COM_FORNECEDORES.ID_FORNECEDOR},0)),""),"")` | Razão social do fornecedor. |
| ID Categoria (`ID_CATEGORIA`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),INDEX({rng:COM_COMPRAS.ID_CATEGORIA},{slot12}),"")` | Categoria financeira da compra. |
| ID Centro de custo (`ID_CENTRO_CUSTO`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),INDEX({rng:COM_COMPRAS.ID_CENTRO_CUSTO},{slot12}),"")` | Centro de custo da compra. |
| Vencimento (`VENCIMENTO`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),EDATE(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12}),{parcela12}-1),"")` | Vencimento da parcela. |
| Valor (R$) (`VALOR`) | `=IF(AND(INDEX({rng:COM_COMPRAS.ID_COMPRA},{slot12})<>"",{parcela12}<=IFERROR(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),0),OR(INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Aprovada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Enviada",INDEX({rng:COM_COMPRAS.STATUS},{slot12})="Recebida"),ISNUMBER(INDEX({rng:COM_COMPRAS.PRIMEIRO_VENCIMENTO},{slot12})),INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})>0),IF({parcela12}=INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),ROUND(INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12}),2)-ROUND(INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})/INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),2)*(INDEX({rng:COM_COMPRAS.PARCELAS},{slot12})-1),ROUND(INDEX({rng:COM_COMPRAS.CUSTO_TOTAL},{slot12})/INDEX({rng:COM_COMPRAS.PARCELAS},{slot12}),2)),"")` | Valor da parcela (custo total da compra ÷ parcelas; a última ajusta o arredondamento). |
| Pago (R$) (`VALOR_PAGO`) | `=IF({c:ID_TITULO}{r}="","",SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.ID_TITULO},{c:ID_TITULO}{r}))` | Soma dos pagamentos vinculados ao ID_TITULO em FIN_PAGAMENTOS. |
| Saldo (R$) (`SALDO`) | `=IF({c:ID_TITULO}{r}="","",MAX(0,ROUND({c:VALOR}{r}-{c:VALOR_PAGO}{r},2)))` | Valor − pago (mínimo zero). |
| Situação (`SITUACAO`) | `=IF({c:ID_TITULO}{r}="","",IF({c:SALDO}{r}<=0.005,"Pago",IF(AND(ISNUMBER({c:VENCIMENTO}{r}),{c:VENCIMENTO}{r}<DATA_REFERENCIA),"Vencido",IF({c:VALOR_PAGO}{r}>0,"Parcial","Em aberto"))))` | Pago, Vencido, Parcial ou Em aberto. |
| Dias de atraso (`DIAS_ATRASO`) | `=IF(AND({c:SITUACAO}{r}="Vencido",ISNUMBER({c:VENCIMENTO}{r})),DATA_REFERENCIA-{c:VENCIMENTO}{r},0)` | Dias corridos desde o vencimento quando vencido. |
| Juros/multa estimados (R$) (`JUROS_MULTA`) | `=IF({c:SITUACAO}{r}="Vencido",ROUND({c:SALDO}{r}*(CFG_MULTA+CFG_JUROS_MORA*({c:DIAS_ATRASO}{r}/30)),2),0)` | Estimativa configurável. |
| Origem (`ORIGEM`) | `=IF({c:ID_TITULO}{r}="","","Compra")` | Origem do título (Compra). |

### FIN_PAGAR_AVULSO — CONTAS A PAGAR — TÍTULOS AVULSOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Fornecedor (`FORNECEDOR`) | `=IF({c:ID_TITULO}{r}="","",IFERROR(IF({c:ID_FORNECEDOR}{r}="","",INDEX({rng:COM_FORNECEDORES.RAZAO_SOCIAL},MATCH({c:ID_FORNECEDOR}{r},{rng:COM_FORNECEDORES.ID_FORNECEDOR},0))),""))` | Razão social do fornecedor (lookup). |
| Valor atual (R$) (`VALOR_ATUAL`) | `=IF({c:ID_TITULO}{r}="","",MAX(0,IFERROR({c:VALOR_ORIGINAL}{r},0)-IFERROR({c:DESCONTO}{r},0)+IFERROR({c:JUROS}{r},0)+IFERROR({c:MULTA}{r},0)))` | Valor original − desconto + juros + multa. |
| Pago (R$) (`VALOR_PAGO`) | `=IF({c:ID_TITULO}{r}="","",SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.ID_TITULO},{c:ID_TITULO}{r}))` | Soma dos pagamentos vinculados ao título. |
| Saldo (R$) (`SALDO`) | `=IF({c:ID_TITULO}{r}="","",MAX(0,ROUND({c:VALOR_ATUAL}{r}-{c:VALOR_PAGO}{r},2)))` | Valor atual − pago. |
| Situação (`SITUACAO`) | `=IF({c:ID_TITULO}{r}="","",IF({c:CANCELADO}{r}="Sim","Cancelado",IF({c:SALDO}{r}<=0.005,"Pago",IF(AND(ISNUMBER({c:VENCIMENTO}{r}),{c:VENCIMENTO}{r}<DATA_REFERENCIA),"Vencido",IF({c:VALOR_PAGO}{r}>0,"Parcial","Em aberto")))))` | Pago, Vencido, Parcial, Em aberto ou Cancelado. |
| Dias de atraso (`DIAS_ATRASO`) | `=IF(AND({c:SITUACAO}{r}="Vencido",ISNUMBER({c:VENCIMENTO}{r})),DATA_REFERENCIA-{c:VENCIMENTO}{r},0)` | Dias corridos de atraso. |
| Juros/multa estimados (R$) (`JUROS_MULTA_EST`) | `=IF({c:SITUACAO}{r}="Vencido",ROUND({c:SALDO}{r}*(CFG_MULTA+CFG_JUROS_MORA*({c:DIAS_ATRASO}{r}/30)),2),0)` | Encargos estimados conforme parâmetros configuráveis. |
| Grupo da categoria (`GRUPO_CATEGORIA`) | `=IF({c:ID_TITULO}{r}="","",IFERROR(INDEX({rng:00_CATEGORIAS.GRUPO},MATCH({c:ID_CATEGORIA}{r},{rng:00_CATEGORIAS.ID_CATEGORIA},0)),""))` | Grupo financeiro da categoria (lookup). |
| Ano (`ANO`) | `=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",YEAR({c:DATA_EMISSAO}{r}))` | Ano da emissão. |
| Mês (`MES`) | `=IF(OR({c:ID_TITULO}{r}="",NOT(ISNUMBER({c:DATA_EMISSAO}{r}))),"",MONTH({c:DATA_EMISSAO}{r}))` | Mês da emissão. |

### FIN_PAGAMENTOS — PAGAMENTOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Título válido? (`TITULO_VALIDO`) | `=IF({c:ID_TITULO}{r}="","",IF(OR(COUNTIF({rng:FIN_PAGAR.ID_TITULO},{c:ID_TITULO}{r})>0,COUNTIF({rng:FIN_PAGAR_AVULSO.ID_TITULO},{c:ID_TITULO}{r})>0),"Sim","Não"))` | Confere se o título existe em FIN_PAGAR ou FIN_PAGAR_AVULSO. |

### FIN_MOV_CAIXA — MOVIMENTOS DE CAIXA AVULSOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Efeito no caixa (R$) (`EFEITO`) | `=IF({c:ID_MOVIMENTO}{r}="","",IF({c:TIPO}{r}="Entrada",{c:VALOR}{r},IF({c:TIPO}{r}="Saída",-{c:VALOR}{r},0)))` | Entrada positiva; Saída negativa. |
| Ano (`ANO`) | `=IF(OR({c:ID_MOVIMENTO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",YEAR({c:DATA}{r}))` | Ano do movimento. |
| Mês (`MES`) | `=IF(OR({c:ID_MOVIMENTO}{r}="",NOT(ISNUMBER({c:DATA}{r}))),"",MONTH({c:DATA}{r}))` | Mês do movimento. |

### FIN_TRANSFERENCIAS — TRANSFERÊNCIAS ENTRE CONTAS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Contas diferentes? (`VALIDA`) | `=IF({c:ID_TRANSFERENCIA}{r}="","",IF({c:ID_CONTA_ORIGEM}{r}={c:ID_CONTA_DESTINO}{r},"Não","Sim"))` | Alerta quando origem e destino são a mesma conta. |

### FIN_SALDOS_CONTAS — SALDOS POR CONTA

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| ID Conta (`ID_CONTA`) | `=IF({cell:00_CONTAS.ID_CONTA}="","",{cell:00_CONTAS.ID_CONTA})` | Espelho do ID em 00_CONTAS. |
| Nome da conta (`NOME`) | `=IF({cell:00_CONTAS.ID_CONTA}="","",{cell:00_CONTAS.NOME})` | Espelho do nome da conta. |
| Tipo (`TIPO`) | `=IF({cell:00_CONTAS.ID_CONTA}="","",{cell:00_CONTAS.TIPO})` | Espelho do tipo. |
| Saldo inicial (R$) (`SALDO_INICIAL`) | `=IF({cell:00_CONTAS.ID_CONTA}="","",IF(ISNUMBER({cell:00_CONTAS.SALDO_INICIAL}),{cell:00_CONTAS.SALDO_INICIAL},0))` | Saldo inicial informado em 00_CONTAS. |
| Entradas (R$) (`ENTRADAS`) | `=IF({c:ID_CONTA}{r}="","",SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.ID_CONTA},{c:ID_CONTA}{r})+SUMIFS({rng:FIN_MOV_CAIXA.EFEITO},{rng:FIN_MOV_CAIXA.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_MOV_CAIXA.EFEITO},">0")+SUMIFS({rng:FIN_TRANSFERENCIAS.VALOR},{rng:FIN_TRANSFERENCIAS.ID_CONTA_DESTINO},{c:ID_CONTA}{r}))` | Recebimentos + entradas manuais de caixa + transferências recebidas. |
| Saídas (R$) (`SAIDAS`) | `=IF({c:ID_CONTA}{r}="","",SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.ID_CONTA},{c:ID_CONTA}{r})-SUMIFS({rng:FIN_MOV_CAIXA.EFEITO},{rng:FIN_MOV_CAIXA.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_MOV_CAIXA.EFEITO},"<0")+SUMIFS({rng:FIN_TRANSFERENCIAS.VALOR},{rng:FIN_TRANSFERENCIAS.ID_CONTA_ORIGEM},{c:ID_CONTA}{r}))` | Pagamentos + saídas manuais de caixa + transferências enviadas. |
| Saldo calculado (R$) (`SALDO_CALCULADO`) | `=IF({c:ID_CONTA}{r}="","",{c:SALDO_INICIAL}{r}+{c:ENTRADAS}{r}-{c:SAIDAS}{r})` | Saldo inicial + entradas − saídas. |
| Pendente de conciliação (R$) (`PENDENTE_CONCILIACAO`) | `=IF({c:ID_CONTA}{r}="","",SUMIFS({rng:FIN_RECEBIMENTOS.VALOR},{rng:FIN_RECEBIMENTOS.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_RECEBIMENTOS.CONCILIADO},"<>Sim")+SUMIFS({rng:FIN_PAGAMENTOS.VALOR},{rng:FIN_PAGAMENTOS.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_PAGAMENTOS.CONCILIADO},"<>Sim")+SUMIFS({rng:FIN_MOV_CAIXA.VALOR},{rng:FIN_MOV_CAIXA.ID_CONTA},{c:ID_CONTA}{r},{rng:FIN_MOV_CAIXA.CONCILIADO},"<>Sim"))` | Soma de recebimentos, pagamentos e movimentos de caixa ainda não marcados como conciliados. |

### FIN_ORCAMENTO — ORÇAMENTO EMPRESARIAL — PREVISTO X REALIZADO

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Realizado (R$) (`VALOR_REALIZADO`) | `=IF({c:ID_ORCAMENTO}{r}="","",IF({c:TIPO}{r}="Receita",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.ANO},{c:ANO}{r},{rng:VEN_PEDIDOS.MES},{c:MES}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim")+SUMIFS({rng:FIN_RECEBER_AVULSO.VALOR_ATUAL},{rng:FIN_RECEBER_AVULSO.ANO},{c:ANO}{r},{rng:FIN_RECEBER_AVULSO.MES},{c:MES}{r},{rng:FIN_RECEBER_AVULSO.SITUACAO},"<>Cancelado"),IF({c:TIPO}{r}="Despesa",SUMIFS({rng:FIN_PAGAR_AVULSO.VALOR_ATUAL},{rng:FIN_PAGAR_AVULSO.ANO},{c:ANO}{r},{rng:FIN_PAGAR_AVULSO.MES},{c:MES}{r},{rng:FIN_PAGAR_AVULSO.GRUPO_CATEGORIA},"Despesa",{rng:FIN_PAGAR_AVULSO.SITUACAO},"<>Cancelado",{rng:FIN_PAGAR_AVULSO.ID_CATEGORIA},{c:ID_CATEGORIA}{r}),0)))` | Realizado conforme o tipo: Receita = pedidos faturados + receitas avulsas (emitidas no mês); Despesa = títulos avulsos do grupo Despesa da categoria informada. |
| Variação (R$) (`VARIACAO`) | `=IF({c:ID_ORCAMENTO}{r}="","",{c:VALOR_REALIZADO}{r}-{c:VALOR_ORCADO}{r})` | Realizado − orçado. Para despesa, positivo significa gasto acima do orçado. |
| Atingimento (`ATINGIMENTO`) | `=IF(OR({c:ID_ORCAMENTO}{r}="",NOT(ISNUMBER({c:VALOR_ORCADO}{r})),{c:VALOR_ORCADO}{r}<=0),"",{c:VALOR_REALIZADO}{r}/{c:VALOR_ORCADO}{r})` | Realizado ÷ orçado. |

### SRV_ORDENS — ORDENS DE SERVIÇO

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Horas apontadas (`HORAS_APONTADAS`) | `=IF({c:ID_OS}{r}="","",SUMIFS({rng:SRV_APONTAMENTOS.QUANTIDADE},{rng:SRV_APONTAMENTOS.ID_OS},{c:ID_OS}{r},{rng:SRV_APONTAMENTOS.TIPO},"Hora"))` | Soma das horas apontadas (tipo Hora) em SRV_APONTAMENTOS. |
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_OS}{r}="","",SUMIFS({rng:SRV_APONTAMENTOS.CUSTO_TOTAL},{rng:SRV_APONTAMENTOS.ID_OS},{c:ID_OS}{r}))` | Custo de horas e materiais apontados. |
| Resultado (R$) (`RESULTADO`) | `=IF({c:ID_OS}{r}="","",IFERROR({c:VALOR_COBRADO}{r}-{c:CUSTO_TOTAL}{r},0))` | Valor cobrado − custo total. |
| Margem (`MARGEM`) | `=IF(OR({c:ID_OS}{r}="",NOT(ISNUMBER({c:VALOR_COBRADO}{r})),{c:VALOR_COBRADO}{r}<=0),"",{c:RESULTADO}{r}/{c:VALOR_COBRADO}{r})` | Resultado ÷ valor cobrado. |
| Dias de execução (`DIAS_EXECUCAO`) | `=IF({c:ID_OS}{r}="","",IF(NOT(ISNUMBER({c:DATA_ABERTURA}{r})),"",IF(ISNUMBER({c:DATA_CONCLUSAO}{r}),{c:DATA_CONCLUSAO}{r}-{c:DATA_ABERTURA}{r},IF(OR({c:STATUS}{r}="Cancelada"),"",DATA_REFERENCIA-{c:DATA_ABERTURA}{r}))))` | Dias entre a abertura e a conclusão (ou a data de referência). |
| Situação do prazo (`SITUACAO_PRAZO`) | `=IF({c:ID_OS}{r}="","",IF({c:STATUS}{r}="Cancelada","Cancelada",IF(OR({c:STATUS}{r}="Concluída"),IF(AND(ISNUMBER({c:DATA_PREVISAO}{r}),ISNUMBER({c:DATA_CONCLUSAO}{r})),IF({c:DATA_CONCLUSAO}{r}<={c:DATA_PREVISAO}{r},"No prazo","Concluída com atraso"),"Concluída"),IF(AND(ISNUMBER({c:DATA_PREVISAO}{r}),{c:DATA_PREVISAO}{r}<DATA_REFERENCIA),"Atrasada","No prazo"))))` | No prazo, Atrasada, Concluída com atraso ou Cancelada. |

### SRV_APONTAMENTOS — APONTAMENTOS DE SERVIÇOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_APONTAMENTO}{r}="","",IFERROR({c:QUANTIDADE}{r}*IF(ISNUMBER({c:CUSTO_UNITARIO}{r}),{c:CUSTO_UNITARIO}{r},0),0))` | Quantidade × custo unitário. |

### PRJ_PROJETOS — PROJETOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Horas realizadas (`HORAS_TAREFAS`) | `=IF({c:ID_PROJETO}{r}="","",SUMIFS({rng:PRJ_TAREFAS.HORAS_REALIZADAS},{rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r}))` | Soma das horas realizadas nas tarefas do projeto. |
| Custo das tarefas (R$) (`CUSTO_TAREFAS`) | `=IF({c:ID_PROJETO}{r}="","",SUMIFS({rng:PRJ_TAREFAS.CUSTO_REALIZADO},{rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r}))` | Soma dos custos realizados das tarefas. |
| Concluído (`PERCENTUAL_CONCLUIDO`) | `=IF({c:ID_PROJETO}{r}="","",IF(COUNTIFS({rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r})=0,0,AVERAGEIFS({rng:PRJ_TAREFAS.PERCENTUAL},{rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r})))` | Média do percentual de conclusão das tarefas do projeto. |
| Resultado estimado (R$) (`RESULTADO_ESTIMADO`) | `=IF({c:ID_PROJETO}{r}="","",IFERROR({c:ORCAMENTO}{r}-{c:CUSTO_TAREFAS}{r},0))` | Orçamento − custo das tarefas. |
| Tarefas atrasadas (`TAREFAS_ATRASADAS`) | `=IF({c:ID_PROJETO}{r}="","",COUNTIFS({rng:PRJ_TAREFAS.ID_PROJETO},{c:ID_PROJETO}{r},{rng:PRJ_TAREFAS.ATRASADA},"Sim"))` | Quantidade de tarefas atrasadas do projeto. |
| Dias restantes (`DIAS_RESTANTES`) | `=IF(OR({c:ID_PROJETO}{r}="",NOT(ISNUMBER({c:DATA_FIM_PREVISTA}{r})),{c:STATUS}{r}="Concluído",{c:STATUS}{r}="Cancelado"),"",{c:DATA_FIM_PREVISTA}{r}-DATA_REFERENCIA)` | Fim previsto − data de referência (para projetos abertos). |

### PRJ_TAREFAS — TAREFAS DE PROJETOS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Atrasada? (`ATRASADA`) | `=IF({c:ID_TAREFA}{r}="","",IF(AND({c:STATUS}{r}<>"Concluída",{c:STATUS}{r}<>"Cancelada",ISNUMBER({c:PRAZO}{r}),{c:PRAZO}{r}<DATA_REFERENCIA),"Sim","Não"))` | Sim quando o prazo venceu e a tarefa não foi concluída/cancelada. |
| Dias de atraso (`DIAS_ATRASO`) | `=IF({c:ATRASADA}{r}="Sim",DATA_REFERENCIA-{c:PRAZO}{r},0)` | Dias corridos de atraso. |

### PRO_FICHAS — FICHAS TÉCNICAS (BOM)

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Custo unitário (R$) (`CUSTO_UNITARIO`) | `=IF({c:ID_FICHA}{r}="","",IFERROR(INDEX({rng:VEN_PRODUTOS.CUSTO_MEDIO},MATCH({c:CODIGO_COMPONENTE}{r},{rng:VEN_PRODUTOS.CODIGO},0)),0))` | Custo médio do componente (ou custo cadastrado). |
| Custo do componente (R$) (`CUSTO_COMPONENTE`) | `=IF({c:ID_FICHA}{r}="","",IFERROR({c:QUANTIDADE_POR_UNIDADE}{r}*(1+IF(ISNUMBER({c:PERDA_PERCENTUAL}{r}),{c:PERDA_PERCENTUAL}{r},0))*{c:CUSTO_UNITARIO}{r},0))` | Quantidade × (1 + perda) × custo unitário. |

### PRO_ORDENS — ORDENS DE PRODUÇÃO

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Custo material planejado (R$) (`CUSTO_MATERIAL_PLANEJADO`) | `=IF({c:ID_OP}{r}="","",IFERROR({c:QUANTIDADE_PLANEJADA}{r}*SUMIFS({rng:PRO_FICHAS.CUSTO_COMPONENTE},{rng:PRO_FICHAS.CODIGO_PRODUTO},{c:CODIGO_PRODUTO}{r}),0))` | Quantidade planejada × custo da ficha técnica por unidade. |
| Custo material real (R$) (`CUSTO_MATERIAL_REAL`) | `=IF({c:ID_OP}{r}="","",SUMIFS({rng:PRO_CONSUMOS.CUSTO_TOTAL},{rng:PRO_CONSUMOS.ID_OP},{c:ID_OP}{r}))` | Soma dos consumos reais registrados em PRO_CONSUMOS. |
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_OP}{r}="","",{c:CUSTO_MATERIAL_REAL}{r}+IF(ISNUMBER({c:CUSTO_MAO_OBRA}{r}),{c:CUSTO_MAO_OBRA}{r},0)+IF(ISNUMBER({c:CUSTO_OUTROS}{r}),{c:CUSTO_OUTROS}{r},0))` | Material real + mão de obra + outros custos. |
| Custo por unidade (R$) (`CUSTO_POR_UNIDADE`) | `=IF(OR({c:ID_OP}{r}="",NOT(ISNUMBER({c:QUANTIDADE_PRODUZIDA}{r})),{c:QUANTIDADE_PRODUZIDA}{r}<=0),"",{c:CUSTO_TOTAL}{r}/{c:QUANTIDADE_PRODUZIDA}{r})` | Custo total ÷ quantidade produzida. |
| Rendimento (`RENDIMENTO`) | `=IF(OR({c:ID_OP}{r}="",NOT(ISNUMBER({c:QUANTIDADE_PLANEJADA}{r})),{c:QUANTIDADE_PLANEJADA}{r}<=0),"",{c:QUANTIDADE_PRODUZIDA}{r}/{c:QUANTIDADE_PLANEJADA}{r})` | Quantidade produzida ÷ quantidade planejada. |
| Variação de material (R$) (`VARIACAO_MATERIAL`) | `=IF({c:ID_OP}{r}="","",{c:CUSTO_MATERIAL_REAL}{r}-{c:CUSTO_MATERIAL_PLANEJADO}{r})` | Custo real − custo planejado de material (positivo = custo acima do previsto). |

### PRO_CONSUMOS — CONSUMOS DE PRODUÇÃO

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_CONSUMO}{r}="","",IFERROR({c:QUANTIDADE}{r}*{c:CUSTO_UNITARIO}{r},0))` | Quantidade × custo unitário. |

### MKT_CAMPANHAS — CAMPANHAS DE MARKETING

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Leads gerados (`LEADS_GERADOS`) | `=IF({c:ID_CAMPANHA}{r}="","",COUNTIFS({rng:CRM_LEADS.CAMPANHA},{c:ID_CAMPANHA}{r}))` | Leads do CRM atribuídos à campanha. |
| Conversões (`CONVERSOES`) | `=IF({c:ID_CAMPANHA}{r}="","",COUNTIFS({rng:CRM_LEADS.CAMPANHA},{c:ID_CAMPANHA}{r},{rng:CRM_LEADS.SITUACAO},"Convertido"))` | Leads da campanha com situação Convertido. |
| Taxa de conversão (`TAXA_CONVERSAO`) | `=IF(OR({c:ID_CAMPANHA}{r}="",{c:LEADS_GERADOS}{r}=0),"",{c:CONVERSOES}{r}/{c:LEADS_GERADOS}{r})` | Conversões ÷ leads gerados. |
| Receita atribuída (R$) (`RECEITA_ATRIBUIDA`) | `=IF({c:ID_CAMPANHA}{r}="","",SUMIFS({rng:VEN_PEDIDOS.RECEITA_LIQUIDA},{rng:VEN_PEDIDOS.CAMPANHA},{c:ID_CAMPANHA}{r},{rng:VEN_PEDIDOS.FATURADO},"Sim"))` | Receita líquida de pedidos faturados/entregues vinculados à campanha. |
| Custo por lead (R$) (`CUSTO_POR_LEAD`) | `=IF(OR({c:ID_CAMPANHA}{r}="",{c:LEADS_GERADOS}{r}=0),"",{c:INVESTIMENTO}{r}/{c:LEADS_GERADOS}{r})` | Investimento ÷ leads gerados. |
| CAC (R$) (`CAC`) | `=IF(OR({c:ID_CAMPANHA}{r}="",{c:CONVERSOES}{r}=0),"",{c:INVESTIMENTO}{r}/{c:CONVERSOES}{r})` | Investimento ÷ conversões (custo de aquisição). |
| ROI (`ROI`) | `=IF(OR({c:ID_CAMPANHA}{r}="",NOT(ISNUMBER({c:INVESTIMENTO}{r})),{c:INVESTIMENTO}{r}<=0),"",({c:RECEITA_ATRIBUIDA}{r}-{c:INVESTIMENTO}{r})/{c:INVESTIMENTO}{r})` | (Receita atribuída − investimento) ÷ investimento (receita antes de custos). |
| ROAS (`ROAS`) | `=IF(OR({c:ID_CAMPANHA}{r}="",NOT(ISNUMBER({c:INVESTIMENTO}{r})),{c:INVESTIMENTO}{r}<=0),"",{c:RECEITA_ATRIBUIDA}{r}/{c:INVESTIMENTO}{r})` | Receita atribuída ÷ investimento (retorno por real investido). |
| Orçamento (`STATUS_ORCAMENTO`) | `=IF({c:ID_CAMPANHA}{r}="","",IF(NOT(ISNUMBER({c:ORCAMENTO}{r})),"Sem orçamento",IF({c:INVESTIMENTO}{r}<={c:ORCAMENTO}{r},"Dentro do orçamento","Acima do orçamento")))` | Compara investimento realizado com o orçamento. |

### PES_COLABORADORES — COLABORADORES E PRESTADORES

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Horas registradas (`HORAS_REGISTRADAS`) | `=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_HORAS.HORAS},{rng:PES_HORAS.ID_COLABORADOR},{c:ID_COLABORADOR}{r}))` | Soma das horas em PES_HORAS. |
| Custo das horas (R$) (`CUSTO_HORAS`) | `=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_HORAS.CUSTO_TOTAL},{rng:PES_HORAS.ID_COLABORADOR},{c:ID_COLABORADOR}{r}))` | Custo estimado das horas registradas. |
| Tarefas abertas (`TAREFAS_ABERTAS`) | `=IF({c:ID_COLABORADOR}{r}="","",COUNTIFS({rng:PRJ_TAREFAS.RESPONSAVEL},{c:NOME}{r},{rng:PRJ_TAREFAS.STATUS},"Pendente")+COUNTIFS({rng:PRJ_TAREFAS.RESPONSAVEL},{c:NOME}{r},{rng:PRJ_TAREFAS.STATUS},"Em andamento"))` | Tarefas pendentes/em andamento atribuídas ao nome do colaborador. |
| Tarefas concluídas (`TAREFAS_CONCLUIDAS`) | `=IF({c:ID_COLABORADOR}{r}="","",COUNTIFS({rng:PRJ_TAREFAS.RESPONSAVEL},{c:NOME}{r},{rng:PRJ_TAREFAS.STATUS},"Concluída"))` | Tarefas concluídas atribuídas ao nome do colaborador. |
| Taxa de conclusão (`TAXA_CONCLUSAO`) | `=IF({c:ID_COLABORADOR}{r}="","",IF(NOT(ISNUMBER({c:TAREFAS_ABERTAS}{r})),"",IF(NOT(ISNUMBER({c:TAREFAS_CONCLUIDAS}{r})),"",IF(({c:TAREFAS_ABERTAS}{r}+{c:TAREFAS_CONCLUIDAS}{r})=0,"",{c:TAREFAS_CONCLUIDAS}{r}/({c:TAREFAS_ABERTAS}{r}+{c:TAREFAS_CONCLUIDAS}{r})))))` | Tarefas concluídas ÷ (abertas + concluídas). |
| Dias de ausência (`AUSENCIAS_DIAS`) | `=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_AUSENCIAS.DIAS},{rng:PES_AUSENCIAS.ID_COLABORADOR},{c:ID_COLABORADOR}{r}))` | Soma dos dias de ausência registrados. |
| Reembolsos pendentes (R$) (`REEMBOLSOS_PENDENTES`) | `=IF({c:ID_COLABORADOR}{r}="","",SUMIFS({rng:PES_REEMBOLSOS.VALOR},{rng:PES_REEMBOLSOS.ID_COLABORADOR},{c:ID_COLABORADOR}{r},{rng:PES_REEMBOLSOS.STATUS},"Pendente"))` | Valor de reembolsos/adiantamentos com situação Pendente. |

### PES_HORAS — APONTAMENTO DE HORAS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Custo/hora (R$) (`CUSTO_HORA`) | `=IF({c:ID_HORA}{r}="","",IFERROR(INDEX({rng:PES_COLABORADORES.CUSTO_MENSAL},MATCH({c:ID_COLABORADOR}{r},{rng:PES_COLABORADORES.ID_COLABORADOR},0))/(CFG_DIAS_UTEIS*8),0))` | Custo mensal ÷ (CFG_DIAS_UTEIS × 8 horas). |
| Custo total (R$) (`CUSTO_TOTAL`) | `=IF({c:ID_HORA}{r}="","",IFERROR({c:HORAS}{r}*{c:CUSTO_HORA}{r},0))` | Horas × custo/hora. |

### PES_AUSENCIAS — AUSÊNCIAS

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Dias (`DIAS`) | `=IF({c:ID_AUSENCIA}{r}="","",IF(AND(ISNUMBER({c:DATA_INICIO}{r}),ISNUMBER({c:DATA_FIM}{r}),{c:DATA_FIM}{r}>={c:DATA_INICIO}{r}),{c:DATA_FIM}{r}-{c:DATA_INICIO}{r}+1,""))` | Dias corridos inclusivos entre início e fim. |

### DOC_DOCUMENTOS — GESTÃO DOCUMENTAL

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Dias para vencer (`DIAS_PARA_VENCER`) | `=IF(OR({c:ID_DOCUMENTO}{r}="",NOT(ISNUMBER({c:DATA_VALIDADE}{r}))),"",{c:DATA_VALIDADE}{r}-DATA_REFERENCIA)` | Validade − data de referência. |
| Situação (`SITUACAO_DOC`) | `=IF({c:ID_DOCUMENTO}{r}="","",IF({c:ARQUIVADO}{r}="Sim","Arquivado",IF(NOT(ISNUMBER({c:DATA_VALIDADE}{r})),"Sem validade",IF({c:DATA_VALIDADE}{r}<DATA_REFERENCIA,"Vencido",IF({c:DATA_VALIDADE}{r}<=DATA_REFERENCIA+CFG_ALERTA_DOC,"A vencer","Vigente")))))` | Vigente, A vencer, Vencido, Sem validade ou Arquivado. |
| Abrir arquivo (`LINK`) | `=IF({c:ID_DOCUMENTO}{r}="","",IF({c:ARQUIVO_LOCAL}{r}="","",HYPERLINK({c:ARQUIVO_LOCAL}{r},"Abrir")))` | Link local para o arquivo informado em ARQUIVO_LOCAL (quando preenchido). |

### FIS_DOCUMENTOS — DOCUMENTOS FISCAIS — CONTROLE GERENCIAL

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Total de tributos (R$) (`TOTAL_TRIBUTOS`) | `=IF({c:ID_DOC_FISCAL}{r}="","",IFERROR({c:ICMS}{r},0)+IFERROR({c:ISS}{r},0)+IFERROR({c:PIS}{r},0)+IFERROR({c:COFINS}{r},0)+IFERROR({c:IRRF}{r},0)+IFERROR({c:INSS}{r},0)+IFERROR({c:OUTROS_TRIBUTOS}{r},0))` | Soma dos tributos destacados no documento. |
| Alíquota efetiva (`ALIQUOTA_EFETIVA`) | `=IF(OR({c:ID_DOC_FISCAL}{r}="",NOT(ISNUMBER({c:VALOR_TOTAL}{r})),{c:VALOR_TOTAL}{r}<=0),"",{c:TOTAL_TRIBUTOS}{r}/{c:VALOR_TOTAL}{r})` | Total de tributos ÷ valor total. |

### FIS_OBRIGACOES — OBRIGAÇÕES FISCAIS E GUIA DE CONTROLE

| Coluna | Fórmula (modelo) | Descrição |
|---|---|---|
| Dias para vencer (`DIAS_PARA_VENCER`) | `=IF(OR({c:ID_OBRIGACAO}{r}="",NOT(ISNUMBER({c:VENCIMENTO}{r}))),"",{c:VENCIMENTO}{r}-DATA_REFERENCIA)` | Vencimento − data de referência. |
| Situação (`SITUACAO`) | `=IF({c:ID_OBRIGACAO}{r}="","",IF(ISNUMBER({c:DATA_PAGAMENTO}{r}),"Paga",IF(NOT(ISNUMBER({c:VENCIMENTO}{r})),"Pendente",IF({c:VENCIMENTO}{r}<DATA_REFERENCIA,"Atrasada",IF({c:VENCIMENTO}{r}<=DATA_REFERENCIA+CFG_ALERTA_OBRIG,"A vencer","Pendente")))))` | Paga, Atrasada, A vencer ou Pendente. |
| Abrir guia (`LINK_GUIA`) | `=IF({c:ID_OBRIGACAO}{r}="","",IF({c:GUIA_ARQUIVO}{r}="","",HYPERLINK({c:GUIA_ARQUIVO}{r},"Abrir")))` | Link local para a guia/comprovante. |

## Calculadoras — 45 calculadoras

### C01 — Markup (Comercial e precificação)

**Objetivo:** Calcula o preço de venda a partir do custo e do markup desejado, mostrando lucro e margem sobre a venda.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `custo` | Custo unitário | R$ | 100.0 | Custo de aquisição ou produção por unidade. |
| `markup` | Markup desejado | % | 0.4 | Percentual aplicado sobre o custo (não é margem sobre a venda). |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `preco` | Preço de venda sugerido | R$ | `={custo}*(1+{markup})` | Preço = Custo × (1 + Markup) |
| `lucro` | Lucro bruto por unidade | R$ | `={preco}-{custo}` | Lucro = Preço − Custo |
| `margem` | Margem sobre a venda | % | `=IF({preco}<=0,0,{lucro}/{preco})` | Margem = Lucro ÷ Preço |

**Memória de cálculo:** Custo informado = `={custo}`; Valor adicionado ao custo = `={custo}*{markup}`.

**Interpretação:** `=IF({markup}<0,"Markup negativo: o preço fica abaixo do custo.","Preço de venda de R$ "&ROUND({preco},2)&"; margem sobre a venda de "&ROUND({margem}*100,2)&"%.")`

**Exemplo:** Custo R$ 100,00 e markup de 40% resultam em preço de R$ 140,00; lucro de R$ 40,00 e margem sobre a venda de 28,57%.

**Avisos:** • Markup incide sobre o custo; margem incide sobre o preço. Não confunda os conceitos. • Tributos, comissões, fretes e despesas variáveis devem ser considerados na formação do preço (ver C05 e C06).

### C02 — Margem de contribuição (Comercial e precificação)

**Objetivo:** Apura a margem de contribuição unitária e total e estima o ponto de equilíbrio em unidades.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `preco` | Preço de venda unitário | R$ | 100.0 | Preço líquido de venda por unidade. |
| `custo_var` | Custo variável unitário | R$ | 60.0 | Custo que varia com a quantidade vendida. |
| `desp_var` | Despesas variáveis unitárias | R$ | 5.0 | Comissões, taxas e fretes por unidade. |
| `qtd` | Quantidade vendida | un | 100.0 | Quantidade no período. |
| `custos_fixos` | Custos e despesas fixos do período | R$ | 3500.0 | Aluguéis, folha, software etc. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `mc_unit` | Margem de contribuição unitária | R$ | `={preco}-{custo_var}-{desp_var}` | MC unit. = Preço − Custo variável − Despesas variáveis |
| `mc_total` | Margem de contribuição total | R$ | `={mc_unit}*{qtd}` | MC total = MC unit. × Quantidade |
| `mc_pct` | Margem de contribuição (%) | % | `=IF({preco}<=0,0,{mc_unit}/{preco})` | MC % = MC unit. ÷ Preço |
| `pe_un` | Ponto de equilíbrio (unidades) | un | `=IF({mc_unit}<=0,"",ROUNDUP({custos_fixos}/{mc_unit},0))` | PE (un.) = Custos fixos ÷ MC unit. |
| `pe_valor` | Ponto de equilíbrio (valor) | R$ | `=IF(ISNUMBER({pe_un}),{pe_un}*{preco},"")` | PE (R$) = PE (un.) × Preço |

**Memória de cálculo:** Custos e despesas variáveis totais = `=({custo_var}+{desp_var})*{qtd}`; Resultado antes dos custos fixos = `={preco}*{qtd}-{m_cv_total}`.

**Interpretação:** `=IF({mc_unit}<=0,"A margem de contribuição é nula ou negativa: cada venda não cobre os custos variáveis e o ponto de equilíbrio não é atingível.",IF(ISNUMBER({pe_un}),"Cada unidade contribui com R$ "&ROUND({mc_unit},2)&". São necessárias "&{pe_un}&" unidades para cobrir os custos fixos.","Vendas atuais geram contribuição total de R$ "&ROUND({mc_total},2)&"."))`

**Exemplo:** Preço R$ 100,00, custo variável R$ 60,00, despesas variáveis R$ 5,00 e custos fixos R$ 3.500,00: MC unitária R$ 35,00 (35%) e ponto de equilíbrio de 100 unidades.

**Avisos:** • Classifique corretamente custos fixos e variáveis; a precisão do ponto de equilíbrio depende disso. • O ponto de equilíbrio é arredondado para cima (unidades inteiras).

### C03 — Margem bruta (Comercial e precificação)

**Objetivo:** Calcula lucro bruto, margem bruta e markup a partir da receita líquida e do custo dos produtos/serviços vendidos.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `receita` | Receita líquida | R$ | 200000.0 | Receita após deduções e descontos. |
| `cmv` | Custo dos produtos/serviços vendidos | R$ | 120000.0 | CMV/CSV do período. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `lucro` | Lucro bruto | R$ | `={receita}-{cmv}` | Lucro bruto = Receita líquida − CMV |
| `margem` | Margem bruta | % | `=IF({receita}<=0,0,{lucro}/{receita})` | Margem bruta = Lucro bruto ÷ Receita líquida |
| `markup` | Markup sobre o custo | % | `=IF({cmv}<=0,0,{lucro}/{cmv})` | Markup = Lucro bruto ÷ CMV |

**Memória de cálculo:** Relação receita/custo = `=IF({cmv}>0,{receita}/{cmv},0)`.

**Interpretação:** `=IF({receita}<=0,"Receita líquida inválida ou zero.",IF({margem}>=0,"A operação retém "&ROUND({margem}*100,2)&"% da receita líquida após os custos diretos.","A operação vende abaixo do custo: margem bruta negativa de "&ROUND(ABS({margem})*100,2)&"%."))`

**Exemplo:** Receita líquida de R$ 200.000,00 e CMV de R$ 120.000,00 resultam em lucro bruto de R$ 80.000,00, margem bruta de 40% e markup de 66,67%.

**Avisos:** • Use receita líquida (após descontos, devoluções e tributos sobre venda) para comparar com o CMV. • A margem bruta não considera despesas operacionais, financeiras ou impostos sobre o lucro.

### C04 — Margem líquida estimada (Comercial e precificação)

**Objetivo:** Estima o lucro líquido e a margem líquida após custos, despesas e tributos sobre o lucro.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `receita` | Receita líquida | R$ | 200000.0 | Receita líquida do período. |
| `custos` | Custos totais | R$ | 120000.0 | Custos diretos (CMV/CSV). |
| `despesas` | Despesas operacionais e financeiras | R$ | 50000.0 | Despesas do período. |
| `tributos` | Tributos sobre o lucro (estimativa) | R$ | 6000.0 | IRPJ/CSLL ou estimativa configurável. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `lucro_bruto` | Lucro bruto | R$ | `={receita}-{custos}` | Lucro bruto = Receita − Custos |
| `lucro_liquido` | Lucro líquido estimado | R$ | `={receita}-{custos}-{despesas}-{tributos}` | Lucro líquido = Receita − Custos − Despesas − Tributos |
| `margem_bruta` | Margem bruta | % | `=IF({receita}<=0,0,{lucro_bruto}/{receita})` | Margem bruta = Lucro bruto ÷ Receita |
| `margem_liquida` | Margem líquida estimada | % | `=IF({receita}<=0,0,{lucro_liquido}/{receita})` | Margem líquida = Lucro líquido ÷ Receita |
| `despesas_pct` | Despesas + tributos sobre a receita | % | `=IF({receita}<=0,0,({despesas}+{tributos})/{receita})` | (Despesas + Tributos) ÷ Receita |

**Memória de cálculo:** Total de custos, despesas e tributos = `={custos}+{despesas}+{tributos}`.

**Interpretação:** `=IF({receita}<=0,"Receita inválida ou zero.",IF({lucro_liquido}>=0,"O lucro líquido estimado é R$ "&ROUND({lucro_liquido},2)&", equivalente a "&ROUND({margem_liquida}*100,2)&"% da receita líquida.","Prejuízo estimado de R$ "&ROUND(ABS({lucro_liquido}),2)&" no período."))`

**Exemplo:** Receita R$ 200.000,00, custos R$ 120.000,00, despesas R$ 50.000,00 e tributos R$ 6.000,00: lucro líquido R$ 24.000,00 e margem líquida de 12%.

**Avisos:** • Os tributos sobre o lucro são uma estimativa; confirme o cálculo com contador. • Não inclui depreciação, resultado financeiro ou itens não recorrentes.

### C05 — Formação de preço por dentro (Comercial e precificação)

**Objetivo:** Calcula o preço de venda necessário para cobrir custo, despesas, tributos, comissão e a margem desejada (% sobre o preço).

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `custo` | Custo unitário | R$ | 100.0 | Custo de aquisição/produção por unidade. |
| `despesas_pct` | Despesas operacionais (% do preço) | % | 0.1 | Peso das despesas sobre o preço de venda. |
| `tributos_pct` | Tributos sobre a venda (% do preço) | % | 0.08 | Alíquota estimada incidente sobre o preço. |
| `comissao_pct` | Comissão (% do preço) | % | 0.05 | Comissão de vendas. |
| `margem_pct` | Margem desejada (% do preço) | % | 0.2 | Lucro desejado como percentual do preço. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `deducoes` | Total de deduções (% do preço) | % | `={despesas_pct}+{tributos_pct}+{comissao_pct}+{margem_pct}` | Deduções % = Despesas + Tributos + Comissão + Margem |
| `preco` | Preço de venda sugerido | R$ | `=IF({deducoes}>=1,"",{custo}/(1-{deducoes}))` | Preço = Custo ÷ (1 − Deduções %) |
| `valor_deducoes` | Valor das deduções | R$ | `=IF(ISNUMBER({preco}),{preco}*{deducoes},"")` | Deduções (R$) = Preço × Deduções % |
| `lucro` | Lucro desejado por unidade | R$ | `=IF(ISNUMBER({preco}),{preco}*{margem_pct},"")` | Lucro = Preço × Margem % |
| `markup` | Markup implícito | % | `=IF(OR(NOT(ISNUMBER({preco})),{custo}<=0),"",({preco}-{custo})/{custo})` | Markup = (Preço − Custo) ÷ Custo |

**Memória de cálculo:** Soma dos percentuais sobre o preço = `={despesas_pct}+{tributos_pct}+{comissao_pct}+{margem_pct}`; Fator aplicável ao custo = `=IF({m_soma_pct}>=1,"",1/(1-{m_soma_pct}))`.

**Interpretação:** `=IF({deducoes}>=1,"A soma de despesas, tributos, comissão e margem é igual ou superior a 100% do preço: não existe preço de venda capaz de cobrir todos os percentuais.","Preço sugerido: R$ "&ROUND({preco},2)&" (markup de "&ROUND({markup}*100,2)&"%). O lucro desejado representa R$ "&ROUND({lucro},2)&" por unidade.")`

**Exemplo:** Custo R$ 100,00, despesas 10%, tributos 8%, comissão 5% e margem 20%: deduções 43% e preço de R$ 175,44.

**Avisos:** • Percentuais incidentes sobre o preço (por dentro) exigem divisão por (1 − soma). Não use markup simples nesse caso. • Alíquotas e despesas são premissas do usuário; valide a carga tributária com profissional habilitado.

### C06 — Preço mínimo (Comercial e precificação)

**Objetivo:** Determina o preço mínimo que cobre custo, despesas variáveis, tributos, comissão e a margem mínima aceitável.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `custo` | Custo unitário | R$ | 100.0 | Custo de aquisição/produção. |
| `desp_var` | Despesas variáveis unitárias | R$ | 5.0 | Frete, embalagem e outras despesas por unidade. |
| `tributos_pct` | Tributos sobre a venda | % | 0.08 | Percentual estimado sobre o preço. |
| `comissao_pct` | Comissão | % | 0.05 | Percentual sobre o preço. |
| `margem_min` | Margem mínima aceitável | % | 0.1 | Margem mínima sobre o preço. |
| `preco_tabela` | Preço de tabela praticado | R$ | 150.0 | Preço cheio de venda para calcular o desconto máximo. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `soma_pct` | Total de percentuais sobre o preço | % | `={tributos_pct}+{comissao_pct}+{margem_min}` | Soma % = Tributos + Comissão + Margem mínima |
| `preco_min` | Preço mínimo | R$ | `=IF({soma_pct}>=1,"",({custo}+{desp_var})/(1-{soma_pct}))` | Preço mínimo = (Custo + Desp. variáveis) ÷ (1 − Soma %) |
| `margem_valor` | Margem mínima em valor | R$ | `=IF(ISNUMBER({preco_min}),{preco_min}*{margem_min},"")` | Margem (R$) = Preço mínimo × Margem mínima |
| `desconto_max` | Desconto máximo sobre o preço de tabela | % | `=IF(OR(NOT(ISNUMBER({preco_min})),{preco_tabela}<=0),"",MAX(0,1-{preco_min}/{preco_tabela}))` | Desconto máx. = 1 − (Preço mínimo ÷ Preço de tabela) |

**Memória de cálculo:** Base de custo a cobrir = `={custo}+{desp_var}`; Fração do preço disponível = `=1-{soma_pct}`.

**Interpretação:** `=IF({soma_pct}>=1,"A soma de tributos, comissão e margem mínima atinge ou supera 100%: preço mínimo inviável.","O preço mínimo é R$ "&ROUND({preco_min},2)&". Abaixo disso a operação não cobre custos, despesas variáveis e a margem mínima. Sobre um preço de tabela de R$ "&ROUND({preco_tabela},2)&", o desconto máximo é de "&ROUND(IF(ISNUMBER({desconto_max}),{desconto_max}*100,0),2)&"%.")`

**Exemplo:** Custo R$ 100,00, despesas variáveis R$ 5,00, tributos 8%, comissão 5%, margem mínima 10% e preço de tabela R$ 150,00: preço mínimo de R$ 136,36 e desconto máximo de 9,09%.

**Avisos:** • O preço mínimo é um piso gerencial; descontos comerciais nunca devem levá-lo abaixo desse valor sem decisão explícita. • A margem mínima é premissa da empresa, não uma regra contábil.

### C07 — Preço de venda sugerido (com frete) (Comercial e precificação)

**Objetivo:** Sugere o preço de venda a partir do custo, frete unitário, percentuais incidentes sobre o preço e lucro desejado.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `custo` | Custo unitário | R$ | 80.0 | Custo do produto/serviço. |
| `frete` | Frete/despesa direta unitária | R$ | 5.0 | Frete ou despesa diretamente atribuível à unidade. |
| `despesas_pct` | Despesas (% do preço) | % | 0.08 | Despesas operacionais rateadas. |
| `tributos_pct` | Tributos (% do preço) | % | 0.08 | Tributos sobre a venda. |
| `comissao_pct` | Comissão (% do preço) | % | 0.05 | Comissão de vendas. |
| `lucro_pct` | Lucro desejado (% do preço) | % | 0.15 | Margem de lucro desejada. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `total_pct` | Total de percentuais | % | `={despesas_pct}+{tributos_pct}+{comissao_pct}+{lucro_pct}` | Total % = Despesas + Tributos + Comissão + Lucro |
| `preco` | Preço de venda sugerido | R$ | `=IF({total_pct}>=1,"",({custo}+{frete})/(1-{total_pct}))` | Preço = (Custo + Frete) ÷ (1 − Total %) |
| `lucro_valor` | Lucro por unidade | R$ | `=IF(ISNUMBER({preco}),{preco}*{lucro_pct},"")` | Lucro = Preço × Lucro % |
| `markup` | Markup sobre o custo | % | `=IF(OR(NOT(ISNUMBER({preco})),{custo}<=0),"",({preco}-{custo})/{custo})` | Markup = (Preço − Custo) ÷ Custo |

**Memória de cálculo:** Custo + frete = `={custo}+{frete}`; Fração do preço para cobrir custo e frete = `=1-{total_pct}`.

**Interpretação:** `=IF({total_pct}>=1,"Os percentuais somam 100% ou mais: preço inviável.","Preço sugerido: R$ "&ROUND({preco},2)&", com lucro de R$ "&ROUND({lucro_valor},2)&" por unidade ("&ROUND({lucro_pct}*100,2)&"% do preço).")`

**Exemplo:** Custo R$ 80,00, frete R$ 5,00, despesas 8%, tributos 8%, comissão 5% e lucro 15%: total 36% e preço de R$ 132,81.

**Avisos:** • Despesas e tributos percentuais são premissas; ajuste conforme o regime e o contrato. • Se o mercado não aceitar o preço sugerido, revise custos, despesas ou margem — não reduzir silenciosamente a premissa.

### C08 — Descontos e impacto no lucro (Comercial e precificação)

**Objetivo:** Calcula o valor do desconto, o preço final e o impacto no lucro em relação à venda sem desconto.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor` | Valor de venda sem desconto | R$ | 1000.0 | Preço de tabela total. |
| `desconto_pct` | Desconto concedido | % | 0.1 | Percentual de desconto sobre o valor. |
| `custo` | Custo total da venda | R$ | 600.0 | Custo dos itens vendidos. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `desconto_valor` | Valor do desconto | R$ | `={valor}*{desconto_pct}` | Desconto = Valor × Desconto % |
| `valor_final` | Valor final com desconto | R$ | `={valor}-{desconto_valor}` | Valor final = Valor − Desconto |
| `lucro_antes` | Lucro antes do desconto | R$ | `={valor}-{custo}` | Lucro antes = Valor − Custo |
| `lucro_depois` | Lucro após o desconto | R$ | `={valor_final}-{custo}` | Lucro depois = Valor final − Custo |
| `queda_lucro` | Queda no lucro | % | `=IF({lucro_antes}<=0,0,({lucro_antes}-{lucro_depois})/{lucro_antes})` | Queda = (Lucro antes − Lucro depois) ÷ Lucro antes |
| `margem_depois` | Margem após desconto | % | `=IF({valor_final}<=0,0,{lucro_depois}/{valor_final})` | Margem = Lucro depois ÷ Valor final |

**Memória de cálculo:** Receita sacrificada = `={desconto_valor}`.

**Interpretação:** `=IF({lucro_depois}<0,"O desconto torna a venda prejuízo: lucro de R$ "&ROUND({lucro_depois},2)&".","O desconto de "&ROUND({desconto_pct}*100,2)&"% reduz o lucro em "&ROUND({queda_lucro}*100,2)&"%. Lucro após o desconto: R$ "&ROUND({lucro_depois},2)&".")`

**Exemplo:** Venda de R$ 1.000,00 com custo de R$ 600,00 e desconto de 10%: valor final R$ 900,00 e lucro de R$ 300,00 (queda de 25% no lucro).

**Avisos:** • Descontos percentuais têm efeito ampliado sobre o lucro; avalie sempre o impacto em reais e a margem resultante. • Descontos acima de CFG_DESCONTO_MAXIMO (parâmetro gerencial) devem ter aprovação.

### C09 — Acréscimos e juros (Comercial e precificação)

**Objetivo:** Calcula acréscimos percentuais e fixos sobre um valor, valor final e percentual efetivo.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor` | Valor original | R$ | 500.0 | Valor base. |
| `acrescimo_pct` | Acréscimo percentual | % | 0.1 | Percentual de acréscimo. |
| `acrescimo_fixo` | Acréscimo fixo | R$ | 20.0 | Valor fixo adicionado (juros, multa, tarifa). |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `acrescimo_perc_valor` | Acréscimo percentual (R$) | R$ | `={valor}*{acrescimo_pct}` | Acréscimo % = Valor × Percentual |
| `acrescimo_total` | Acréscimo total (R$) | R$ | `={acrescimo_perc_valor}+{acrescimo_fixo}` | Acréscimo total = Acréscimo % + Fixo |
| `valor_final` | Valor final | R$ | `={valor}+{acrescimo_total}` | Valor final = Valor + Acréscimo total |
| `pct_efetivo` | Percentual efetivo de acréscimo | % | `=IF({valor}<=0,0,{acrescimo_total}/{valor})` | Percentual efetivo = Acréscimo total ÷ Valor |

**Memória de cálculo:** Valor base = `={valor}`.

**Interpretação:** `="O valor final é R$ "&ROUND({valor_final},2)&", equivalente a um acréscimo efetivo de "&ROUND({pct_efetivo}*100,2)&"% sobre o valor original."`

**Exemplo:** Valor R$ 500,00 com acréscimo de 10% e R$ 20,00 fixos: acréscimo total R$ 70,00, valor final R$ 570,00 (14% efetivos).

**Avisos:** • Encargos por atraso devem observar o contrato e a legislação aplicável; esta calculadora é apenas aritmética.

### C10 — Comissões (Comercial e precificação)

**Objetivo:** Calcula comissão sobre vendas, valor líquido para a empresa e participação percentual.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor` | Valor da venda | R$ | 10000.0 | Base de cálculo da comissão. |
| `comissao_pct` | Percentual de comissão | % | 0.05 | Percentual devido ao vendedor. |
| `vendas` | Quantidade de vendas | un | 1.0 | Número de vendas para totalizar. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `comissao_un` | Comissão por venda | R$ | `={valor}*{comissao_pct}` | Comissão = Valor × Percentual |
| `comissao_total` | Comissão total | R$ | `={comissao_un}*{vendas}` | Comissão total = Comissão × Vendas |
| `liquido` | Valor líquido para a empresa (por venda) | R$ | `={valor}-{comissao_un}` | Líquido = Venda − Comissão |

**Memória de cálculo:** Base total de vendas = `={valor}*{vendas}`; Percentual líquido = `=1-{comissao_pct}`.

**Interpretação:** `="Comissão de R$ "&ROUND({comissao_total},2)&" sobre "&{vendas}&" venda(s), representando "&ROUND({comissao_pct}*100,2)&"% da base. A empresa retém R$ "&ROUND({liquido},2)&" por venda antes de custos e tributos."`

**Exemplo:** Venda de R$ 10.000,00 com comissão de 5%: comissão de R$ 500,00 e líquido de R$ 9.500,00.

**Avisos:** • A base de comissão deve estar definida em contrato ou política comercial (venda bruta, receita líquida ou recebimento). • Comissão não é despesa dedutível automaticamente; trate os aspectos tributários com contador.

### C11 — Taxas de meios de pagamento (Comercial e precificação)

**Objetivo:** Apura a taxa total, o valor líquido recebido e o custo de antecipação de uma transação.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor` | Valor da transação | R$ | 1000.0 | Valor bruto cobrado do cliente. |
| `taxa_pct` | Taxa percentual | % | 0.03 | Taxa da adquirente/meio de pagamento. |
| `taxa_fixa` | Taxa fixa por transação | R$ | 1.0 | Tarifa fixa. |
| `prazo_dias` | Prazo de recebimento (dias) | dias | 30.0 | Prazo para liquidação. |
| `antecip_pct_mes` | Taxa de antecipação (% ao mês) | % | 0.015 | Taxa mensal para antecipar. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `taxa_total` | Taxa total (R$) | R$ | `={valor}*{taxa_pct}+{taxa_fixa}` | Taxa total = Valor × Taxa % + Fixa |
| `liquido` | Valor líquido sem antecipação | R$ | `={valor}-{taxa_total}` | Líquido = Valor − Taxa total |
| `taxa_efetiva` | Taxa efetiva | % | `=IF({valor}<=0,0,{taxa_total}/{valor})` | Taxa efetiva = Taxa total ÷ Valor |
| `custo_antecip` | Custo de antecipação (R$) | R$ | `={liquido}*{antecip_pct_mes}*({prazo_dias}/30)` | Custo antecip. = Líquido × Taxa mensal × (Dias ÷ 30) |
| `liquido_antecip` | Valor líquido com antecipação | R$ | `={liquido}-{custo_antecip}` | Líquido antecipado = Líquido − Custo antecip. |
| `taxa_total_antecip` | Custo total sobre a transação (com antecipação) | % | `=IF({valor}<=0,0,({valor}-{liquido_antecip})/{valor})` | (Valor − Líquido antecipado) ÷ Valor |

**Memória de cálculo:** Recebível líquido = `={liquido}`; Prazo em meses = `={prazo_dias}/30`.

**Interpretação:** `="Taxa total de R$ "&ROUND({taxa_total},2)&" ("&ROUND({taxa_efetiva}*100,2)&"%). O líquido é R$ "&ROUND({liquido},2)&"; com antecipação, R$ "&ROUND({liquido_antecip},2)&"."`

**Exemplo:** Transação de R$ 1.000,00, taxa de 3% + R$ 1,00, prazo de 30 dias e antecipação de 1,5% ao mês: taxa total R$ 31,00, líquido R$ 969,00 e líquido antecipado R$ 954,47.

**Avisos:** • Confirme as taxas reais no contrato da adquirente; valores aqui são configuráveis. • A antecipação é calculada de forma linear (taxa mensal × prazo/30); instituições podem usar outro critério.

### C12 — Comparação de preços de fornecedores (Comercial e precificação)

**Objetivo:** Compara duas propostas considerando preço, frete e prazo, trazendo os valores a valor presente.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `preco_a` | Preço unitário — Fornecedor A | R$ | 1000.0 | Preço do produto/serviço A. |
| `frete_a` | Frete — A | R$ | 50.0 | Frete/despesas A. |
| `prazo_a` | Prazo de entrega — A (dias) | dias | 30.0 | Prazo em dias. |
| `preco_b` | Preço unitário — Fornecedor B | R$ | 980.0 | Preço do produto/serviço B. |
| `frete_b` | Frete — B | R$ | 80.0 | Frete/despesas B. |
| `prazo_b` | Prazo de entrega — B (dias) | dias | 60.0 | Prazo em dias. |
| `taxa_vp` | Taxa de desconto mensal | % | 0.01 | Custo do dinheiro no tempo. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `total_a` | Custo total — A (R$) | R$ | `={preco_a}+{frete_a}` | Total = Preço + Frete |
| `total_b` | Custo total — B (R$) | R$ | `={preco_b}+{frete_b}` | Total = Preço + Frete |
| `vp_a` | Valor presente — A (R$) | R$ | `={total_a}/(1+{taxa_vp})^({prazo_a}/30)` | VP = Total ÷ (1 + Taxa)^(Prazo ÷ 30) |
| `vp_b` | Valor presente — B (R$) | R$ | `={total_b}/(1+{taxa_vp})^({prazo_b}/30)` | VP = Total ÷ (1 + Taxa)^(Prazo ÷ 30) |
| `melhor` | Melhor opção a valor presente | texto | `=IF({vp_a}<={vp_b},"Fornecedor A","Fornecedor B")` | Melhor = menor VP |
| `economia_vp` | Economia da melhor opção (R$) | R$ | `=ABS({vp_a}-{vp_b})` | Economia = \|VP A − VP B\| |

**Memória de cálculo:** Diferença nominal (A − B) = `={total_a}-{total_b}`; Diferença de prazo (dias) = `={prazo_b}-{prazo_a}`.

**Interpretação:** `="A melhor opção a valor presente é o "&{melhor}&", com economia estimada de R$ "&ROUND({economia_vp},2)&" em relação à outra proposta. Custo nominal: A R$ "&ROUND({total_a},2)&" e B R$ "&ROUND({total_b},2)&"."`

**Exemplo:** A: R$ 1.000,00 + R$ 50,00 em 30 dias; B: R$ 980,00 + R$ 80,00 em 60 dias; taxa 1% ao mês. VP A = R$ 1.039,60 e VP B = R$ 1.039,11 → B é ligeiramente melhor (economia de R$ 0,49).

**Avisos:** • A comparação usa taxa de desconto informada; mudanças na taxa podem inverter o resultado. • Não considera qualidade, risco de atraso, garantia ou condições de pagamento — avalie esses critérios qualitativamente.

### C13 — Rentabilidade por produto (Comercial e precificação)

**Objetivo:** Apura receita, custo, lucro, margem, lucro por unidade e ROI de um produto.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `preco` | Preço de venda unitário | R$ | 80.0 | Preço líquido por unidade. |
| `custo` | Custo unitário | R$ | 50.0 | Custo de aquisição/produção. |
| `qtd` | Quantidade vendida | un | 200.0 | Quantidade no período. |
| `despesas` | Despesas variáveis totais | R$ | 0.0 | Despesas adicionais do período (opcional). |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `receita` | Receita total | R$ | `={preco}*{qtd}` | Receita = Preço × Quantidade |
| `custo_total` | Custo total | R$ | `={custo}*{qtd}` | Custo total = Custo × Quantidade |
| `lucro` | Lucro total | R$ | `={receita}-{custo_total}-{despesas}` | Lucro = Receita − Custo total − Despesas |
| `margem` | Margem | % | `=IF({receita}<=0,0,{lucro}/{receita})` | Margem = Lucro ÷ Receita |
| `lucro_unit` | Lucro por unidade | R$ | `=IF({qtd}<=0,0,{lucro}/{qtd})` | Lucro unit. = Lucro ÷ Quantidade |
| `roi` | ROI sobre o custo | % | `=IF({custo_total}<=0,0,{lucro}/{custo_total})` | ROI = Lucro ÷ Custo total |

**Memória de cálculo:** Despesas por unidade = `=IF({qtd}>0,{despesas}/{qtd},0)`.

**Interpretação:** `=IF({lucro}>=0,"O produto gera lucro de R$ "&ROUND({lucro},2)&" no período ("&ROUND({margem}*100,2)&"% de margem e ROI de "&ROUND({roi}*100,2)&"% sobre o custo).","O produto gera prejuízo de R$ "&ROUND(ABS({lucro}),2)&" no período.")`

**Exemplo:** Preço R$ 80,00, custo R$ 50,00 e 200 unidades: receita R$ 16.000,00, custo R$ 10.000,00, lucro R$ 6.000,00, margem 37,5% e ROI 60%.

**Avisos:** • Despesas fixas rateadas devem ser informadas em 'despesas variáveis totais' se você quiser avaliar o lucro após rateio. • Preço e custo devem estar na mesma unidade (por unidade vendida).

### C14 — Rentabilidade por serviço (Comercial e precificação)

**Objetivo:** Calcula custo, lucro, margem e lucro por hora de um serviço, considerando horas, materiais e deslocamento.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `preco` | Preço cobrado do cliente | R$ | 5000.0 | Receita total do serviço. |
| `horas` | Horas trabalhadas | h | 40.0 | Horas dedicadas ao serviço. |
| `custo_hora` | Custo por hora | R$ | 60.0 | Custo hora da equipe. |
| `materiais` | Materiais | R$ | 800.0 | Custo de materiais. |
| `deslocamento` | Deslocamento e outros custos | R$ | 200.0 | Custos diretos adicionais. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `custo_total` | Custo total | R$ | `={horas}*{custo_hora}+{materiais}+{deslocamento}` | Custo total = Horas × Custo/hora + Materiais + Deslocamento |
| `lucro` | Lucro | R$ | `={preco}-{custo_total}` | Lucro = Preço − Custo total |
| `margem` | Margem | % | `=IF({preco}<=0,0,{lucro}/{preco})` | Margem = Lucro ÷ Preço |
| `lucro_hora` | Lucro por hora | R$ | `={lucro}/{horas}` | Lucro/hora = Lucro ÷ Horas |
| `preco_hora` | Preço por hora efetivo | R$ | `={preco}/{horas}` | Preço/hora = Preço ÷ Horas |
| `custo_hora_total` | Custo por hora total | R$ | `={custo_total}/{horas}` | Custo/hora total = Custo total ÷ Horas |

**Memória de cálculo:** Custo da mão de obra = `={horas}*{custo_hora}`.

**Interpretação:** `=IF({lucro}>=0,"O serviço gera lucro de R$ "&ROUND({lucro},2)&" (margem de "&ROUND({margem}*100,2)&"%) e lucro de R$ "&ROUND({lucro_hora},2)&" por hora trabalhada.","O serviço gera prejuízo de R$ "&ROUND(ABS({lucro}),2)&" — revise preço, horas ou custos.")`

**Exemplo:** Preço R$ 5.000,00, 40 horas, custo hora R$ 60,00, materiais R$ 800,00 e deslocamento R$ 200,00: custo total R$ 3.400,00, lucro R$ 1.600,00, margem 32% e lucro/hora R$ 40,00.

**Avisos:** • Se o serviço consumir mais horas do que o estimado, o lucro por hora cai rapidamente. • Materiais e deslocamento devem ser custos reais, sem impostos recuperáveis incluídos.

### F01 — Juros simples (Financeiras)

**Objetivo:** Calcula juros simples, montante e fator de juros para um capital, taxa mensal e prazo em meses.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `capital` | Capital inicial | R$ | 10000.0 | Valor principal. |
| `taxa` | Taxa de juros mensal | % | 0.015 | Taxa ao mês. |
| `prazo` | Prazo (meses) | meses | 12.0 | Prazo em meses. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `juros` | Juros | R$ | `={capital}*{taxa}*{prazo}` | Juros = Capital × Taxa × Prazo |
| `montante` | Montante final | R$ | `={capital}+{juros}` | Montante = Capital + Juros |
| `fator` | Fator de juros | x | `=IF({capital}<=0,0,{montante}/{capital})` | Fator = Montante ÷ Capital |
| `juros_mes` | Juros por mês | R$ | `={capital}*{taxa}` | Juros/mês = Capital × Taxa |

**Memória de cálculo:** Taxa total do período = `={taxa}*{prazo}`.

**Interpretação:** `="Juros simples de R$ "&ROUND({juros},2)&" em "&{prazo}&" meses, gerando montante de R$ "&ROUND({montante},2)&" (fator de "&ROUND({fator},4)&")."`

**Exemplo:** Capital R$ 10.000,00, taxa 1,5% ao mês e prazo de 12 meses: juros de R$ 1.800,00 e montante de R$ 11.800,00.

**Avisos:** • Juros simples incidem sempre sobre o capital inicial; não há capitalização. • A taxa e o prazo devem estar na mesma unidade (mensal).

### F02 — Juros compostos (Financeiras)

**Objetivo:** Calcula montante e juros compostos com capital inicial e aportes mensais opcionais.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `capital` | Capital inicial | R$ | 10000.0 | Valor aplicado no início. |
| `taxa` | Taxa de juros mensal | % | 0.01 | Taxa ao mês. |
| `prazo` | Prazo (meses) | meses | 12.0 | Número de meses. |
| `aporte` | Aporte mensal | R$ | 0.0 | Valor aplicado ao final de cada mês (opcional). |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `saldo_aporte` | Total de aportes | R$ | `={aporte}*{prazo}` | Aportes = Aporte × Prazo |
| `montante` | Montante final | R$ | `={capital}*(1+{taxa})^{prazo}+IF({taxa}=0,{aporte}*{prazo},{aporte}*(((1+{taxa})^{prazo}-1)/{taxa}))` | M = C×(1+i)^n + A×[((1+i)^n − 1) ÷ i] |
| `juros` | Juros ganhos | R$ | `={montante}-{capital}-{saldo_aporte}` | Juros = Montante − Capital − Aportes |
| `total_investido` | Total investido | R$ | `={capital}+{saldo_aporte}` | Total investido = Capital + Aportes |

**Memória de cálculo:** Fator de capitalização = `=(1+{taxa})^{prazo}`; Juros do capital inicial = `={capital}*((1+{taxa})^{prazo}-1)`.

**Interpretação:** `="Montante de R$ "&ROUND({montante},2)&" após "&{prazo}&" meses, sendo R$ "&ROUND({juros},2)&" de juros sobre R$ "&ROUND({total_investido},2)&" investidos."`

**Exemplo:** Capital R$ 10.000,00, 1% ao mês, 12 meses e sem aportes: montante de R$ 11.268,25 e juros de R$ 1.268,25.

**Avisos:** • A calculadora considera aportes ao final de cada mês e taxa constante. • Taxas variáveis ou aportes em datas diferentes exigem fluxo de caixa detalhado.

### F03 — Desconto simples (Financeiras)

**Objetivo:** Calcula desconto comercial simples ('por fora'), valor presente e taxa efetiva do período.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor` | Valor nominal (valor de face) | R$ | 10000.0 | Valor a receber no vencimento. |
| `taxa` | Taxa de desconto mensal | % | 0.02 | Taxa de desconto ao mês. |
| `prazo` | Prazo (meses) | meses | 3.0 | Antecedência do recebimento. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `desconto` | Desconto | R$ | `={valor}*{taxa}*{prazo}` | Desconto = Valor × Taxa × Prazo |
| `presente` | Valor presente (líquido) | R$ | `={valor}-{desconto}` | Valor presente = Valor nominal − Desconto |
| `taxa_efetiva` | Taxa efetiva do período | % | `=IF({presente}<=0,0,{desconto}/{presente})` | Taxa efetiva = Desconto ÷ Valor presente |
| `taxa_mensal_efetiva` | Taxa efetiva mensal | % | `=IF(OR({presente}<=0,{prazo}<=0),0,(1+{taxa_efetiva})^(1/{prazo})-1)` | (1 + Taxa efetiva)^(1/prazo) − 1 |

**Memória de cálculo:** Fator de desconto = `=1-{taxa}*{prazo}`.

**Interpretação:** `="Desconto de R$ "&ROUND({desconto},2)&"; valor presente de R$ "&ROUND({presente},2)&". A taxa efetiva do período é "&ROUND({taxa_efetiva}*100,2)&"%, equivalente a "&ROUND({taxa_mensal_efetiva}*100,2)&"% ao mês."`

**Exemplo:** Título de R$ 10.000,00 descontado 3 meses antes a 2% ao mês: desconto R$ 600,00, valor presente R$ 9.400,00 e taxa efetiva de 6,38% no período (2,09% ao mês).

**Avisos:** • Desconto comercial simples ('por fora') difere do desconto racional ('por dentro'); a taxa efetiva é maior que a taxa informada. • Bancos podem cobrar IOF e tarifas adicionais, não incluídos aqui.

### F04 — Parcelamentos (Financeiras)

**Objetivo:** Calcula parcelas de um parcelamento com entrada, juros compostos e sistema de prestações iguais (Tabela Price).

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor` | Valor total da compra | R$ | 10000.0 | Valor à vista. |
| `entrada` | Entrada | R$ | 1000.0 | Valor pago no ato. |
| `parcelas` | Número de parcelas | n | 12.0 | Quantidade de parcelas mensais. |
| `taxa` | Juros mensais | % | 0.015 | Taxa de juros ao mês. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `financiado` | Valor financiado | R$ | `=MAX(0,{valor}-{entrada})` | Financiado = Valor − Entrada |
| `parcela` | Valor da parcela | R$ | `=IF({parcelas}<=0,0,IF({taxa}=0,{financiado}/{parcelas},{financiado}*{taxa}/(1-(1+{taxa})^(-{parcelas}))))` | Parcela = Financiado × i ÷ [1 − (1+i)^−n] |
| `total_pago` | Total pago (entrada + parcelas) | R$ | `={entrada}+{parcela}*{parcelas}` | Total pago = Entrada + Parcela × n |
| `juros_total` | Juros totais | R$ | `={total_pago}-{valor}` | Juros = Total pago − Valor |
| `custo_total_pct` | Custo total sobre o valor | % | `=IF({valor}<=0,0,{juros_total}/{valor})` | Custo % = Juros ÷ Valor |

**Memória de cálculo:** Saldo financiado = `={financiado}`; Juros embutidos na 1ª parcela = `={financiado}*{taxa}`.

**Interpretação:** `=IF({parcela}<=0,"Verifique os dados: parcela inválida.","Parcela de R$ "&ROUND({parcela},2)&" em "&{parcelas}&" vezes, totalizando R$ "&ROUND({total_pago},2)&" (juros de R$ "&ROUND({juros_total},2)&").")`

**Exemplo:** Compra de R$ 10.000,00 com entrada de R$ 1.000,00 em 12 parcelas a 1,5% ao mês: parcela de R$ 824,93, total pago de R$ 10.899,17 e juros de R$ 899,17.

**Avisos:** • Prestações iguais com juros compostos (Price). O valor da última parcela pode variar centavos por arredondamento no contrato. • Não considera IOF, seguros, tarifas ou carência.

### F05 — Financiamentos (Financeiras)

**Objetivo:** Simula financiamento sem entrada, com prestação fixa, total pago, juros e composição da primeira parcela.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor` | Valor financiado | R$ | 50000.0 | Valor liberado/financiado. |
| `taxa` | Juros mensais | % | 0.01 | Taxa ao mês. |
| `prazo` | Prazo (meses) | meses | 60.0 | Número de prestações. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `parcela` | Prestação mensal | R$ | `=IF({taxa}=0,{valor}/{prazo},{valor}*{taxa}/(1-(1+{taxa})^(-{prazo})))` | Prestação = VF × i ÷ [1 − (1+i)^−n] |
| `total_pago` | Total pago | R$ | `={parcela}*{prazo}` | Total pago = Prestação × Prazo |
| `juros_total` | Juros totais | R$ | `={total_pago}-{valor}` | Juros = Total pago − Valor financiado |
| `juros_1a` | Juros na 1ª parcela | R$ | `={valor}*{taxa}` | Juros 1ª = Valor × Taxa |
| `amort_1a` | Amortização na 1ª parcela | R$ | `={parcela}-{juros_1a}` | Amortização 1ª = Prestação − Juros |

**Memória de cálculo:** Juros por real financiado = `=IF({valor}>0,{juros_total}/{valor},0)`.

**Interpretação:** `="Prestação de R$ "&ROUND({parcela},2)&" em "&{prazo}&" meses. Total pago de R$ "&ROUND({total_pago},2)&", com juros de R$ "&ROUND({juros_total},2)&" ("&ROUND(IF({valor}>0,{juros_total}/{valor},0)*100,2)&"% do valor financiado."`

**Exemplo:** Financiamento de R$ 50.000,00 em 60 meses a 1% ao mês: prestação de R$ 1.112,22, total pago de R$ 66.733,34 e juros de R$ 16.733,34.

**Avisos:** • Sistema Price (prestações iguais). Sistemas SAC/SAM exigem cálculo próprio. • Custos acessórios (seguro, tarifa de cadastro, IOF) não estão incluídos.

### F06 — Valor presente (Financeiras)

**Objetivo:** Traz um valor futuro a valor presente usando uma taxa de desconto mensal e um prazo.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `vf` | Valor futuro | R$ | 10000.0 | Valor a receber no futuro. |
| `taxa` | Taxa de desconto mensal | % | 0.01 | Custo de oportunidade ao mês. |
| `prazo` | Prazo (meses) | meses | 12.0 | Tempo até o recebimento. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `vp` | Valor presente | R$ | `={vf}/(1+{taxa})^{prazo}` | VP = VF ÷ (1 + i)^n |
| `desconto` | Desconto (valor do dinheiro no tempo) | R$ | `={vf}-{vp}` | Desconto = VF − VP |
| `desconto_pct` | Desconto percentual | % | `=IF({vf}<=0,0,{desconto}/{vf})` | Desconto % = Desconto ÷ VF |

**Memória de cálculo:** Fator de desconto = `=1/(1+{taxa})^{prazo}`.

**Interpretação:** `="R$ "&ROUND({vf},2)&" daqui a "&{prazo}&" meses equivalem a R$ "&ROUND({vp},2)&" hoje, considerando "&ROUND({taxa}*100,2)&"% ao mês (desconto de R$ "&ROUND({desconto},2)&")."`

**Exemplo:** Valor futuro de R$ 10.000,00 em 12 meses, taxa de 1% ao mês: valor presente de R$ 8.874,49 e desconto de R$ 1.125,51.

**Avisos:** • A taxa de desconto deve refletir o custo de oportunidade ou o custo de captação da empresa. • Não considera risco de crédito ou inflação específica.

### F07 — Valor futuro (Financeiras)

**Objetivo:** Projeta o valor futuro de um capital aplicado a juros compostos por um prazo em meses.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `vp` | Valor presente (capital) | R$ | 10000.0 | Valor aplicado hoje. |
| `taxa` | Taxa mensal | % | 0.01 | Rendimento mensal. |
| `prazo` | Prazo (meses) | meses | 12.0 | Tempo da aplicação. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `vf` | Valor futuro | R$ | `={vp}*(1+{taxa})^{prazo}` | VF = VP × (1 + i)^n |
| `juros` | Juros acumulados | R$ | `={vf}-{vp}` | Juros = VF − VP |
| `rentab_pct` | Rentabilidade total | % | `=IF({vp}<=0,0,{juros}/{vp})` | Rentabilidade = Juros ÷ VP |
| `rentab_mes` | Rentabilidade mensal | % | `={taxa}` | Rentabilidade mensal = Taxa |

**Memória de cálculo:** Fator de capitalização = `=(1+{taxa})^{prazo}`.

**Interpretação:** `="R$ "&ROUND({vp},2)&" a "&ROUND({taxa}*100,2)&"% ao mês por "&{prazo}&" meses resultam em R$ "&ROUND({vf},2)&" (juros de R$ "&ROUND({juros},2)&")."`

**Exemplo:** R$ 10.000,00 a 1% ao mês por 12 meses: valor futuro de R$ 11.268,25 e juros de R$ 1.268,25.

**Avisos:** • Considera taxa constante e capitalização mensal, sem impostos ou taxas de administração.

### F08 — Rentabilidade (Financeiras)

**Objetivo:** Calcula o lucro, a rentabilidade total e a rentabilidade mensal equivalente de um investimento ou projeto.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `investimento` | Investimento inicial | R$ | 50000.0 | Capital investido. |
| `receitas` | Receitas totais | R$ | 80000.0 | Entradas geradas no período. |
| `custos` | Custos totais | R$ | 60000.0 | Custos e despesas do projeto. |
| `prazo` | Prazo (meses) | meses | 12.0 | Duração do investimento. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `lucro` | Lucro líquido | R$ | `={receitas}-{custos}` | Lucro = Receitas − Custos |
| `rent_total` | Rentabilidade total sobre o investimento | % | `=IF({investimento}<=0,0,{lucro}/{investimento})` | Rentabilidade = Lucro ÷ Investimento |
| `rent_mensal` | Rentabilidade mensal equivalente | % | `=IF(OR({investimento}<=0,{prazo}<=0,1+{rent_total}<=0),0,(1+{rent_total})^(1/{prazo})-1)` | (1 + Rentabilidade total)^(1/prazo) − 1 |
| `margem` | Margem sobre receitas | % | `=IF({receitas}<=0,0,{lucro}/{receitas})` | Margem = Lucro ÷ Receitas |

**Memória de cálculo:** Retorno sobre o investimento (ROI) = `={rent_total}`.

**Interpretação:** `=IF({lucro}>=0,"Rentabilidade total de "&ROUND({rent_total}*100,2)&"% no período ("&ROUND({rent_mensal}*100,2)&"% ao mês) e margem de "&ROUND({margem}*100,2)&"% sobre as receitas.","O projeto apresenta prejuízo de R$ "&ROUND(ABS({lucro}),2)&" no período.")`

**Exemplo:** Investimento R$ 50.000,00, receitas R$ 80.000,00, custos R$ 60.000,00 e 12 meses: lucro R$ 20.000,00, rentabilidade total 40% e mensal 2,84%.

**Avisos:** • A rentabilidade mensal é a taxa composta equivalente; não é simples divisão por meses. • Fluxos de caixa intermediários não são considerados; para projetos com entradas ao longo do tempo use VPL/TIR.

### F09 — ROI — Retorno sobre investimento (Financeiras)

**Objetivo:** Calcula o ROI, o lucro e o múltiplo de retorno de um investimento.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `investimento` | Valor investido | R$ | 20000.0 | Capital aplicado. |
| `retorno` | Retorno total obtido | R$ | 27500.0 | Valor recebido (inclui capital e ganho). |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `lucro` | Ganho líquido | R$ | `={retorno}-{investimento}` | Ganho = Retorno − Investimento |
| `roi` | ROI | % | `=IF({investimento}<=0,0,{lucro}/{investimento})` | ROI = Ganho ÷ Investimento |
| `multiplo` | Múltiplo de retorno | x | `=IF({investimento}<=0,0,{retorno}/{investimento})` | Múltiplo = Retorno ÷ Investimento |

**Memória de cálculo:** Ganho percentual = `={roi}`.

**Interpretação:** `="ROI de "&ROUND({roi}*100,2)&"%: cada R$ 1,00 investido retornou R$ "&ROUND({multiplo},2)&" (ganho líquido de R$ "&ROUND({lucro},2)&")."`

**Exemplo:** Investimento de R$ 20.000,00 e retorno de R$ 27.500,00: ganho de R$ 7.500,00, ROI de 37,5% e múltiplo de 1,375.

**Avisos:** • ROI simples não considera o prazo. Para comparação temporal, use F10 (payback), F08 (rentabilidade mensal) ou VPL/TIR. • Defina claramente se o retorno inclui a recuperação do capital investido.

### F10 — Payback (Financeiras)

**Objetivo:** Calcula o tempo de retorno do investimento (payback simples) a partir do investimento e do fluxo de caixa mensal.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `investimento` | Investimento inicial | R$ | 60000.0 | Valor investido. |
| `fluxo` | Fluxo de caixa líquido mensal | R$ | 5000.0 | Entradas − saídas por mês. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `payback_meses` | Payback (meses) | meses | `=IF({fluxo}<=0,"",{investimento}/{fluxo})` | Payback (meses) = Investimento ÷ Fluxo mensal |
| `payback_anos` | Payback (anos) | anos | `=IF(ISNUMBER({payback_meses}),{payback_meses}/12,"")` | Payback (anos) = Payback (meses) ÷ 12 |
| `retorno_12m` | Retorno em 12 meses | % | `=IF({investimento}<=0,0,{fluxo}*12/{investimento})` | Retorno 12m = Fluxo × 12 ÷ Investimento |

**Memória de cálculo:** Fluxo de caixa anual = `={fluxo}*12`.

**Interpretação:** `=IF({fluxo}<=0,"O fluxo de caixa mensal é zero ou negativo: o investimento não se paga com esse fluxo.","O investimento se paga em aproximadamente "&ROUND({payback_meses},1)&" meses ("&ROUND({payback_anos},2)&" anos), mantendo-se o fluxo mensal constante.")`

**Exemplo:** Investimento de R$ 60.000,00 e fluxo mensal de R$ 5.000,00: payback de 12 meses (1 ano) e retorno de 100% em 12 meses.

**Avisos:** • Payback simples ignora o valor do dinheiro no tempo e fluxos após o período de retorno. • Para análise mais rigorosa, desconte os fluxos de caixa a valor presente (payback descontado).

### F11 — Fluxo de caixa projetado (Financeiras)

**Objetivo:** Projeta o saldo final de caixa a partir do saldo inicial, do resultado mensal e de uma taxa de rendimento sobre o saldo.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `saldo_inicial` | Saldo inicial | R$ | 10000.0 | Caixa disponível no início. |
| `entradas` | Entradas mensais | R$ | 8000.0 | Recebimentos previstos por mês. |
| `saidas` | Saídas mensais | R$ | 6000.0 | Pagamentos previstos por mês. |
| `meses` | Horizonte (meses) | meses | 12.0 | Número de meses projetados. |
| `taxa` | Rendimento mensal do saldo | % | 0.005 | Rendimento sobre o saldo (0 se não houver). |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `resultado_mes` | Resultado mensal (entradas − saídas) | R$ | `={entradas}-{saidas}` | Resultado mensal = Entradas − Saídas |
| `saldo_final` | Saldo final projetado | R$ | `={saldo_inicial}*(1+{taxa})^{meses}+IF({taxa}=0,({entradas}-{saidas})*{meses},({entradas}-{saidas})*(((1+{taxa})^{meses}-1)/{taxa}))` | VF = Saldo inicial × (1+i)^n + Resultado × [((1+i)^n − 1) ÷ i] |
| `total_entradas` | Total de entradas | R$ | `={entradas}*{meses}` | Total entradas = Entradas × Meses |
| `total_saidas` | Total de saídas | R$ | `={saidas}*{meses}` | Total saídas = Saídas × Meses |
| `juros_estimados` | Rendimento estimado | R$ | `={saldo_final}-{saldo_inicial}-({entradas}-{saidas})*{meses}` | Rendimento = Saldo final − Saldo inicial − Resultado × Meses |

**Memória de cálculo:** Resultado acumulado sem rendimento = `=({entradas}-{saidas})*{meses}`; Fator de capitalização = `=(1+{taxa})^{meses}`.

**Interpretação:** `="Saldo final projetado de R$ "&ROUND({saldo_final},2)&" em "&{meses}&" meses, com resultado mensal de R$ "&ROUND({resultado_mes},2)&" e rendimento estimado de R$ "&ROUND({juros_estimados},2)&"."`

**Exemplo:** Saldo inicial R$ 10.000,00, entradas R$ 8.000,00/mês, saídas R$ 6.000,00/mês, 12 meses e rendimento de 0,5% ao mês: saldo final projetado de R$ 35.287,90 (rendimento estimado de R$ 1.287,90).

**Avisos:** • Entradas e saídas são consideradas constantes e ocorrem ao final de cada mês; o rendimento incide sobre o saldo acumulado. • Projeção gerencial: choques de caixa, sazonalidade e atrasos não estão modelados.

### F12 — Capital de giro (Financeiras)

**Objetivo:** Calcula o capital de giro líquido e o índice de liquidez corrente a partir do ativo e passivo circulantes.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `ativo_circ` | Ativo circulante | R$ | 150000.0 | Caixa, recebíveis, estoques etc. |
| `passivo_circ` | Passivo circulante | R$ | 90000.0 | Fornecedores, empréstimos e obrigações de curto prazo. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `cgl` | Capital de giro líquido | R$ | `={ativo_circ}-{passivo_circ}` | CGL = Ativo circulante − Passivo circulante |
| `liquidez` | Índice de liquidez corrente | x | `=IF({passivo_circ}<=0,0,{ativo_circ}/{passivo_circ})` | Liquidez corrente = Ativo circulante ÷ Passivo circulante |
| `folga_pct` | Folga sobre o passivo circulante | % | `=IF({passivo_circ}<=0,0,{cgl}/{passivo_circ})` | Folga % = CGL ÷ Passivo circulante |

**Memória de cálculo:** Capital de giro líquido absoluto = `={cgl}`.

**Interpretação:** `=IF({cgl}>=0,"Capital de giro líquido positivo de R$ "&ROUND({cgl},2)&" e liquidez corrente de "&ROUND({liquidez},2)&". A empresa tem folga para honrar o passivo circulante.","Capital de giro líquido negativo de R$ "&ROUND(ABS({cgl}),2)&" e liquidez corrente de "&ROUND({liquidez},2)&": atenção à capacidade de pagamento de curto prazo.")`

**Exemplo:** Ativo circulante R$ 150.000,00 e passivo circulante R$ 90.000,00: capital de giro líquido de R$ 60.000,00 e liquidez corrente de 1,67.

**Avisos:** • Índices devem ser interpretados no contexto do setor e da sazonalidade. • Ativos de baixa liquidez (estoques obsoletos, recebíveis vencidos) podem superestimar a liquidez.

### F13 — Necessidade de capital de giro (Financeiras)

**Objetivo:** Estima a necessidade líquida de capital de giro e a folga ou déficit em relação ao caixa disponível.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `receber` | Contas a receber | R$ | 80000.0 | Valores a receber de clientes. |
| `estoque` | Estoques | R$ | 60000.0 | Estoque avaliado. |
| `caixa_min` | Caixa mínimo operacional | R$ | 15000.0 | Reserva mínima desejada. |
| `fornecedores` | Fornecedores a pagar | R$ | 40000.0 | Obrigações com fornecedores. |
| `obrigacoes` | Obrigações trabalhistas e tributárias | R$ | 25000.0 | Obrigações de curto prazo. |
| `outras` | Outras contas a pagar | R$ | 10000.0 | Demais obrigações. |
| `disponivel` | Caixa e equivalentes disponíveis | R$ | 20000.0 | Disponível hoje. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `aplicacoes` | Necessidade operacional de recursos | R$ | `={receber}+{estoque}+{caixa_min}` | Necessidade bruta = Receber + Estoque + Caixa mínimo |
| `fontes` | Fontes operacionais (prazos de pagamento) | R$ | `={fornecedores}+{obrigacoes}+{outras}` | Fontes = Fornecedores + Obrigações + Outras |
| `necessidade` | Necessidade líquida de capital de giro | R$ | `={aplicacoes}-{fontes}` | Necessidade = Necessidade bruta − Fontes |
| `folga` | Folga / (déficit) de caixa | R$ | `={disponivel}-{necessidade}` | Folga = Disponível − Necessidade |
| `cobertura` | Disponível cobre a necessidade? | texto | `=IF({folga}>=0,"Sim","Não")` | Cobertura = Disponível ≥ Necessidade |

**Memória de cálculo:** Necessidade sobre as aplicações = `=IF({aplicacoes}<=0,0,{necessidade}/{aplicacoes})`.

**Interpretação:** `=IF({folga}>=0,"A necessidade líquida de capital de giro é R$ "&ROUND({necessidade},2)&" e o caixa disponível de R$ "&ROUND({disponivel},2)&" cobre essa necessidade, com folga de R$ "&ROUND({folga},2)&".","A necessidade líquida é R$ "&ROUND({necessidade},2)&", mas o disponível é R$ "&ROUND({disponivel},2)&": déficit de R$ "&ROUND(ABS({folga}),2)&" a financiar.")`

**Exemplo:** Recebíveis R$ 80.000, estoque R$ 60.000, caixa mínimo R$ 15.000, fornecedores R$ 40.000, obrigações R$ 25.000, outras R$ 10.000 e disponível R$ 20.000: necessidade R$ 80.000 e déficit de R$ 60.000.

**Avisos:** • O caixa mínimo operacional é uma decisão de política financeira da empresa. • Necessidade de capital de giro não é o mesmo que capital de giro líquido contábil.

### F14 — Ponto de equilíbrio (Financeiras)

**Objetivo:** Calcula o ponto de equilíbrio em unidades e em valor, além da margem de segurança em relação às vendas atuais.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `custos_fixos` | Custos e despesas fixos | R$ | 30000.0 | Custos fixos do período. |
| `preco` | Preço de venda unitário | R$ | 50.0 | Preço por unidade. |
| `custo_var` | Custo e despesa variáveis unitários | R$ | 30.0 | Custo variável por unidade. |
| `vendas_atuais` | Vendas atuais (unidades) | un | 2000.0 | Volume atual de vendas. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `mc_unit` | Margem de contribuição unitária | R$ | `={preco}-{custo_var}` | MC unit. = Preço − Custo variável |
| `pe_un` | Ponto de equilíbrio (unidades) | un | `=IF({mc_unit}<=0,"",ROUNDUP({custos_fixos}/{mc_unit},0))` | PE (un.) = Custos fixos ÷ MC unit. |
| `pe_valor` | Ponto de equilíbrio (R$) | R$ | `=IF(ISNUMBER({pe_un}),{pe_un}*{preco},"")` | PE (R$) = PE (un.) × Preço |
| `margem_seguranca` | Margem de segurança | % | `=IF(OR({vendas_atuais}<=0,NOT(ISNUMBER({pe_un}))),"",({vendas_atuais}-{pe_un})/{vendas_atuais})` | Margem de segurança = (Vendas − PE) ÷ Vendas |
| `resultado_atual` | Resultado atual estimado | R$ | `=({preco}-{custo_var})*{vendas_atuais}-{custos_fixos}` | Resultado = MC unit. × Vendas − Custos fixos |

**Memória de cálculo:** Receita atual = `={preco}*{vendas_atuais}`; Margem de contribuição total atual = `={mc_unit}*{vendas_atuais}`.

**Interpretação:** `=IF({mc_unit}<=0,"A margem de contribuição é negativa ou nula: o ponto de equilíbrio não é alcançável.",IF(ISNUMBER({pe_un}),"Ponto de equilíbrio de "&{pe_un}&" unidades (R$ "&ROUND({pe_valor},2)&"). As vendas atuais superam o ponto de equilíbrio em "&ROUND(IF(ISNUMBER({margem_seguranca}),{margem_seguranca}*100,0),2)&"% (margem de segurança).",""))`

**Exemplo:** Custos fixos R$ 30.000,00, preço R$ 50,00, custo variável R$ 30,00 e vendas atuais de 2.000 unidades: ponto de equilíbrio de 1.500 unidades (R$ 75.000,00) e margem de segurança de 25%.

**Avisos:** • O ponto de equilíbrio considera mix constante e custos fixos/unitários inalterados. • Se houver mais de um produto, use margem de contribuição média ponderada.

### F15 — Acompanhamento orçamentário (Financeiras)

**Objetivo:** Compara o orçamento anual com o realizado até o mês, calcula o orçamento proporcional, a execução e a projeção anual.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `orcamento` | Orçamento anual | R$ | 1200000.0 | Valor previsto para o ano. |
| `realizado` | Realizado até o mês | R$ | 620000.0 | Valor efetivamente realizado no período. |
| `meses` | Meses decorridos | meses | 6.0 | Quantidade de meses já transcorridos. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `orc_prop` | Orçamento proporcional ao período | R$ | `={orcamento}*{meses}/12` | Orçamento proporcional = Orçamento anual × Meses ÷ 12 |
| `variacao` | Variação (realizado − proporcional) | R$ | `={realizado}-{orc_prop}` | Variação = Realizado − Orçamento proporcional |
| `execucao` | Execução do orçamento proporcional | % | `=IF({orc_prop}<=0,0,{realizado}/{orc_prop})` | Execução = Realizado ÷ Orçamento proporcional |
| `restante` | Saldo do orçamento anual | R$ | `={orcamento}-{realizado}` | Restante = Orçamento anual − Realizado |
| `projecao` | Projeção anual (linear) | R$ | `=IF({meses}<=0,0,{realizado}/{meses}*12)` | Projeção = Realizado ÷ Meses × 12 |
| `status` | Situação | texto | `=IF({realizado}<={orc_prop},"Dentro do orçamento proporcional","Acima do orçamento proporcional")` | Status = Realizado ≤ Orçamento proporcional |

**Memória de cálculo:** Meses restantes = `=12-{meses}`; Realizado médio mensal necessário = `=IF({meses}>=12,0,({orcamento}-{realizado})/(12-{meses}))`.

**Interpretação:** `="Execução de "&ROUND({execucao}*100,2)&"% do orçamento proporcional ("&{status}&"). Projeção anual linear: R$ "&ROUND({projecao},2)&"."`

**Exemplo:** Orçamento anual R$ 1.200.000,00, realizado R$ 620.000,00 em 6 meses: orçamento proporcional R$ 600.000,00, variação +R$ 20.000,00, execução 103,33% e projeção anual R$ 1.240.000,00.

**Avisos:** • A projeção linear ignora sazonalidade; substitua por projeção mensal quando houver dados suficientes. • O orçamento proporcional divide o ano em 12 partes iguais; orçamentos sazonais exigem comparação mensal detalhada (FIN_ORCAMENTO).

### F16 — Comparação de cenários (Financeiras)

**Objetivo:** Simula cenários pessimista, base e otimista variando receita e custo em sentidos opostos.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `receita` | Receita do cenário base | R$ | 100000.0 | Receita esperada no cenário base. |
| `custo` | Custo do cenário base | R$ | 70000.0 | Custo esperado no cenário base. |
| `sens_receita` | Sensibilidade da receita | % | 0.1 | Variação da receita: − no pessimista, + no otimista. |
| `sens_custo` | Sensibilidade do custo | % | 0.05 | Variação do custo: + no pessimista, − no otimista. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `rec_pess` | Receita — pessimista | R$ | `={receita}*(1-{sens_receita})` | Receita pessimista = Receita × (1 − Sens. receita) |
| `custo_pess` | Custo — pessimista | R$ | `={custo}*(1+{sens_custo})` | Custo pessimista = Custo × (1 + Sens. custo) |
| `lucro_pess` | Lucro — pessimista | R$ | `={rec_pess}-{custo_pess}` | Lucro pessimista = Receita − Custo |
| `lucro_base` | Lucro — base | R$ | `={receita}-{custo}` | Lucro base = Receita − Custo |
| `rec_otim` | Receita — otimista | R$ | `={receita}*(1+{sens_receita})` | Receita otimista = Receita × (1 + Sens. receita) |
| `custo_otim` | Custo — otimista | R$ | `={custo}*(1-{sens_custo})` | Custo otimista = Custo × (1 − Sens. custo) |
| `lucro_otim` | Lucro — otimista | R$ | `={rec_otim}-{custo_otim}` | Lucro otimista = Receita − Custo |
| `amplitude` | Amplitude do lucro (otimista − pessimista) | R$ | `={lucro_otim}-{lucro_pess}` | Amplitude = Lucro otimista − Lucro pessimista |

**Memória de cálculo:** Margem pessimista = `=IF({rec_pess}<=0,0,{lucro_pess}/{rec_pess})`; Margem otimista = `=IF({rec_otim}<=0,0,{lucro_otim}/{rec_otim})`.

**Interpretação:** `="Lucro varia de R$ "&ROUND({lucro_pess},2)&" (pessimista) a R$ "&ROUND({lucro_otim},2)&" (otimista), contra R$ "&ROUND({lucro_base},2)&" no cenário base. Amplitude de R$ "&ROUND({amplitude},2)&"."`

**Exemplo:** Receita R$ 100.000,00, custo R$ 70.000,00, sensibilidade de receita 10% e de custo 5%: lucro pessimista R$ 16.500,00, base R$ 30.000,00 e otimista R$ 43.500,00.

**Avisos:** • Cenários são exercícios de sensibilidade, não previsões. • Ajuste as sensibilidades conforme histórico e riscos específicos do negócio.

### E01 — Custo médio ponderado (Estoque)

**Objetivo:** Calcula o custo médio ponderado unitário após a entrada de compras, a partir do saldo inicial e das compras.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `qtd_ini` | Quantidade inicial em estoque | un | 100.0 | Saldo inicial em unidades. |
| `valor_ini` | Valor do estoque inicial | R$ | 1000.0 | Custo total do saldo inicial. |
| `qtd_compra` | Quantidade comprada | un | 50.0 | Quantidade adquirida. |
| `valor_compra` | Valor total da compra | R$ | 600.0 | Custo total da compra, incluindo frete e despesas. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `qtd_total` | Quantidade total | un | `={qtd_ini}+{qtd_compra}` | Qtd total = Qtd inicial + Qtd comprada |
| `valor_total` | Valor total do estoque | R$ | `={valor_ini}+{valor_compra}` | Valor total = Valor inicial + Valor da compra |
| `custo_medio` | Custo médio ponderado unitário | R$ | `=IF({qtd_total}<=0,"",{valor_total}/{qtd_total})` | Custo médio = Valor total ÷ Qtd total |
| `valor_compra_unit` | Custo unitário da compra | R$ | `=IF({qtd_compra}<=0,"",{valor_compra}/{qtd_compra})` | Custo unit. compra = Valor compra ÷ Qtd comprada |

**Memória de cálculo:** Variação do custo unitário da compra vs. médio anterior = `=IF(OR({qtd_ini}<=0,{qtd_compra}<=0),"",(({valor_compra}/{qtd_compra})-({valor_ini}/{qtd_ini}))/({valor_ini}/{qtd_ini}))`.

**Interpretação:** `=IF(NOT(ISNUMBER({custo_medio})),"Quantidade total zero: não é possível calcular o custo médio.","O custo médio ponderado é R$ "&ROUND({custo_medio},4)&" por unidade, para "&ROUND({qtd_total},2)&" unidades e valor total de R$ "&ROUND({valor_total},2)&".")`

**Exemplo:** Saldo inicial de 100 unidades por R$ 1.000,00 e compra de 50 unidades por R$ 600,00: custo médio ponderado de R$ 10,6667 por unidade.

**Avisos:** • Inclua frete e despesas acessórias no valor da compra, conforme critério contábil adotado. • O custo médio é recalculado a cada entrada; saídas não alteram o custo médio unitário.

### E02 — Giro de estoque (Estoque)

**Objetivo:** Calcula o giro de estoque do período e os dias de estoque disponíveis (cobertura).

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `cmv` | Custo das vendas do período (CMV) | R$ | 600000.0 | Custo dos produtos vendidos no período. |
| `estoque_medio` | Estoque médio do período | R$ | 100000.0 | Média do valor do estoque. |
| `dias` | Dias do período | dias | 365.0 | Dias considerados (365 para ano). |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `giro` | Giro de estoque | vezes | `=IF({estoque_medio}<=0,"",{cmv}/{estoque_medio})` | Giro = CMV ÷ Estoque médio |
| `dias_estoque` | Dias de estoque (cobertura) | dias | `=IF(OR(NOT(ISNUMBER({giro})),{giro}<=0),"",{dias}/{giro})` | Dias de estoque = Dias do período ÷ Giro |
| `giro_mes` | Giro médio mensal | vezes | `=IF({dias}<=0,0,{giro}/({dias}/30))` | Giro mensal = Giro ÷ (Dias ÷ 30) |

**Memória de cálculo:** Custo das vendas por dia = `=IF({dias}>0,{cmv}/{dias},0)`.

**Interpretação:** `=IF(NOT(ISNUMBER({giro})),"Estoque médio inválido.","O estoque gira "&ROUND({giro},2)&" vezes no período, o que corresponde a "&ROUND({dias_estoque},1)&" dias de cobertura.")`

**Exemplo:** CMV de R$ 600.000,00, estoque médio de R$ 100.000,00 e 365 dias: giro de 6,0 vezes e cobertura de 60,8 dias.

**Avisos:** • Giro alto nem sempre é melhor: pode indicar falta de estoque; giro baixo pode indicar excesso ou obsolescência. • Use o custo das vendas (não a receita) para manter consistência com o estoque avaliado a custo.

### E03 — Estoque mínimo (Estoque)

**Objetivo:** Calcula o estoque mínimo para cobrir a demanda média durante o prazo de reposição, mais o estoque de segurança.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `venda_dia` | Venda média diária | un/dia | 20.0 | Média de unidades vendidas por dia. |
| `prazo` | Prazo de reposição (dias) | dias | 7.0 | Tempo entre o pedido e a entrega. |
| `seguranca` | Estoque de segurança | un | 50.0 | Reserva mínima adicional. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `consumo_prazo` | Consumo durante o prazo de reposição | un | `={venda_dia}*{prazo}` | Consumo no prazo = Venda diária × Prazo |
| `estoque_min` | Estoque mínimo | un | `={consumo_prazo}+{seguranca}` | Estoque mínimo = Consumo no prazo + Segurança |
| `dias_cobertura_min` | Cobertura do estoque mínimo | dias | `=IF({venda_dia}<=0,"",{estoque_min}/{venda_dia})` | Cobertura = Estoque mínimo ÷ Venda diária |

**Memória de cálculo:** Consumo no lead time = `={consumo_prazo}`.

**Interpretação:** `="Estoque mínimo de "&ROUND({estoque_min},0)&" unidades, cobrindo "&ROUND({dias_cobertura_min},1)&" dias de venda média."`

**Exemplo:** Venda média de 20 unidades/dia, prazo de reposição de 7 dias e estoque de segurança de 50 unidades: estoque mínimo de 190 unidades.

**Avisos:** • O estoque mínimo não considera variação da demanda; para isso use também o estoque de segurança estatístico (E06). • Arredonde para cima na operação quando as unidades forem indivisíveis.

### E04 — Estoque máximo (Estoque)

**Objetivo:** Calcula o estoque máximo considerando intervalo entre pedidos, prazo de entrega e estoque de segurança.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `venda_dia` | Venda média diária | un/dia | 20.0 | Média de vendas por dia. |
| `intervalo` | Intervalo entre pedidos (dias) | dias | 15.0 | Frequência de reposição. |
| `prazo` | Prazo de entrega (dias) | dias | 7.0 | Lead time do fornecedor. |
| `seguranca` | Estoque de segurança | un | 50.0 | Reserva mínima. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `estoque_max` | Estoque máximo | un | `={venda_dia}*({intervalo}+{prazo})+{seguranca}` | Máximo = Venda diária × (Intervalo + Prazo) + Segurança |
| `ponto_pedido` | Ponto de pedido | un | `={venda_dia}*{prazo}+{seguranca}` | Ponto de pedido = Venda diária × Prazo + Segurança |
| `lote_compra` | Lote de compra sugerido | un | `={estoque_max}-{ponto_pedido}` | Lote sugerido = Máximo − Ponto de pedido |
| `cobertura_max` | Cobertura do estoque máximo | dias | `=IF({venda_dia}<=0,"",{estoque_max}/{venda_dia})` | Cobertura = Máximo ÷ Venda diária |

**Memória de cálculo:** Ciclo de reposição = `={intervalo}+{prazo}`.

**Interpretação:** `="Estoque máximo de "&ROUND({estoque_max},0)&" unidades, ponto de pedido de "&ROUND({ponto_pedido},0)&" e lote sugerido de "&ROUND({lote_compra},0)&" unidades."`

**Exemplo:** Venda diária de 20 unidades, intervalo de 15 dias, prazo de 7 dias e segurança de 50 unidades: estoque máximo de 490 unidades, ponto de pedido de 190 e lote de 300.

**Avisos:** • O estoque máximo é referência de política de compras; capacidade física do armazém e lote mínimo do fornecedor devem ser considerados. • Produtos perecíveis ou com validade curta podem exigir máximos menores.

### E05 — Ponto de reposição (Estoque)

**Objetivo:** Calcula o ponto de reposição e verifica se o estoque atual já acionou o alerta de compra.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `venda_dia` | Venda média diária | un/dia | 20.0 | Média de vendas por dia. |
| `prazo` | Prazo de entrega (dias) | dias | 7.0 | Tempo até o recebimento. |
| `seguranca` | Estoque de segurança | un | 50.0 | Reserva mínima. |
| `estoque_atual` | Estoque atual | un | 150.0 | Saldo disponível hoje. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `ponto` | Ponto de reposição | un | `={venda_dia}*{prazo}+{seguranca}` | Ponto de reposição = Venda diária × Prazo + Segurança |
| `dias_ate_ponto` | Dias até atingir o ponto | dias | `=IF({venda_dia}<=0,"",({estoque_atual}-{ponto})/{venda_dia})` | (Estoque atual − Ponto) ÷ Venda diária |
| `dias_cobertura` | Dias de cobertura atuais | dias | `=IF({venda_dia}<=0,"",{estoque_atual}/{venda_dia})` | Cobertura = Estoque atual ÷ Venda diária |
| `alerta` | Alerta de reposição | texto | `=IF({estoque_atual}<={ponto},"REPOR AGORA","Monitorar")` | Alerta = Estoque atual ≤ Ponto de reposição |

**Memória de cálculo:** Demanda durante o prazo = `={venda_dia}*{prazo}`.

**Interpretação:** `=IF({estoque_atual}<={ponto},"Estoque atual ("&ROUND({estoque_atual},0)&") está no ponto de reposição ou abaixo dele ("&ROUND({ponto},0)&"): REPOR AGORA.","Estoque atual de "&ROUND({estoque_atual},0)&" unidades acima do ponto de reposição ("&ROUND({ponto},0)&"): restam aproximadamente "&ROUND({dias_ate_ponto},1)&" dias de venda até o ponto.")`

**Exemplo:** Venda diária de 20, prazo de 7 dias, segurança de 50 e estoque atual de 150: ponto de reposição de 190 unidades → alerta REPOR AGORA.

**Avisos:** • Ponto de reposição é o gatilho de compra; não confunda com estoque mínimo operacional. • Se o prazo de entrega variar, use o maior prazo provável.

### E06 — Estoque de segurança (Estoque)

**Objetivo:** Estima o estoque de segurança com base na variabilidade da demanda, no prazo de entrega e no nível de serviço desejado.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `demanda_dia` | Demanda média diária | un/dia | 20.0 | Média de vendas por dia. |
| `desvio` | Desvio-padrão da demanda diária | un/dia | 5.0 | Medida de variabilidade da demanda. |
| `prazo` | Prazo de entrega (dias) | dias | 7.0 | Lead time do fornecedor. |
| `z` | Fator de nível de serviço (z) | x | 1.65 | 1,28 ≈ 90%; 1,65 ≈ 95%; 2,33 ≈ 99%. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `demanda_prazo` | Demanda média no prazo de entrega | un | `={demanda_dia}*{prazo}` | Demanda no prazo = Demanda diária × Prazo |
| `seguranca_un` | Estoque de segurança | un | `=ROUNDUP({z}*{desvio}*SQRT({prazo}),0)` | Segurança = z × Desvio × √Prazo |
| `ponto` | Ponto de reposição resultante | un | `={demanda_prazo}+{seguranca_un}` | Ponto = Demanda no prazo + Segurança |
| `cobertura_seg` | Cobertura adicional de segurança | dias | `=IF({demanda_dia}<=0,"",{seguranca_un}/{demanda_dia})` | Cobertura = Segurança ÷ Demanda diária |

**Memória de cálculo:** Raiz do prazo = `=SQRT({prazo})`; Desvio-padrão no prazo = `={desvio}*SQRT({prazo})`.

**Interpretação:** `="Estoque de segurança de "&{seguranca_un}&" unidades ("&ROUND({cobertura_seg},1)&" dias de demanda média), resultando em ponto de reposição de "&{ponto}&" unidades."`

**Exemplo:** Demanda média de 20/dia, desvio-padrão de 5, prazo de 7 dias e z = 1,65: estoque de segurança de 22 unidades e ponto de reposição de 162 unidades.

**Avisos:** • Fórmula simplificada: assume demanda normalmente distribuída e prazo constante. Se o prazo também variar, o cálculo deve incluir a variabilidade do lead time. • O fator z corresponde ao nível de serviço desejado; valores maiores aumentam o estoque e reduzem rupturas.

### E07 — Classificação ABC (item) (Estoque)

**Objetivo:** Classifica um item em A, B ou C conforme sua participação e o percentual acumulado do valor do estoque.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `valor_total` | Valor total do estoque | R$ | 100000.0 | Soma do valor de todos os itens. |
| `valor_item` | Valor do item analisado | R$ | 15000.0 | Valor imobilizado do item. |
| `acumulado_ant` | Valor acumulado anterior (itens maiores) | R$ | 60000.0 | Soma dos itens com valor maior, já ordenados. |
| `lim_a` | Limite da classe A | % | 0.8 | Percentual acumulado até o qual o item é A. |
| `lim_b` | Limite da classe B | % | 0.95 | Percentual acumulado até o qual o item é B. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `participacao` | Participação do item | % | `=IF({valor_total}<=0,0,{valor_item}/{valor_total})` | Participação = Valor do item ÷ Valor total |
| `acumulado` | Percentual acumulado | % | `=IF({valor_total}<=0,0,({acumulado_ant}+{valor_item})/{valor_total})` | Acumulado = (Anterior + Item) ÷ Total |
| `classe` | Classe ABC | texto | `=IF({valor_total}<=0,"",IF({acumulado_ant}/{valor_total}<CFG_ABC_A,"A",IF({acumulado_ant}/{valor_total}<CFG_ABC_B,"B","C")))` | Classe = A se Acumulado anterior < Limite A; B se < Limite B; senão C |

**Memória de cálculo:** Limite A vigente (config) = `=CFG_ABC_A`; Limite B vigente (config) = `=CFG_ABC_B`; Distância até o próximo limite = `=IF({acumulado}<=CFG_ABC_A,CFG_ABC_A-{acumulado},IF({acumulado}<=CFG_ABC_B,CFG_ABC_B-{acumulado},0))`.

**Interpretação:** `="O item representa "&ROUND({participacao}*100,2)&"% do estoque e, acumulado, "&ROUND({acumulado}*100,2)&"%. Classe "&{classe}&" (limites vigentes: A até "&ROUND(CFG_ABC_A*100,0)&"%, B até "&ROUND(CFG_ABC_B*100,0)&"%)."`

**Exemplo:** Valor total R$ 100.000,00, item R$ 15.000,00 e acumulado anterior R$ 60.000,00: participação 15%, acumulado 75% → classe A (limite A 80%).

**Avisos:** • A classificação pressupõe que os itens estejam ordenados do maior para o menor valor; informe corretamente o acumulado anterior. • A classe ABC orienta prioridade de gestão, não é uma regra contábil.

### E08 — Cobertura de estoque (Estoque)

**Objetivo:** Calcula quantos dias e meses o estoque atual cobre, considerando a demanda média diária, e classifica a cobertura.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `estoque` | Estoque atual | un | 600.0 | Saldo disponível. |
| `venda_dia` | Venda média diária | un/dia | 20.0 | Média de vendas por dia. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `dias` | Dias de cobertura | dias | `=IF({venda_dia}<=0,"",{estoque}/{venda_dia})` | Cobertura (dias) = Estoque ÷ Venda diária |
| `meses` | Meses de cobertura | meses | `=IF(ISNUMBER({dias}),{dias}/30,"")` | Cobertura (meses) = Dias ÷ 30 |
| `status` | Status da cobertura | texto | `=IF(NOT(ISNUMBER({dias})),"",IF({dias}<15,"Baixa (risco de ruptura)",IF({dias}>60,"Alta (risco de excesso)","Adequada")))` | Status = Baixa se <15; Alta se >60; senão Adequada |

**Memória de cálculo:** Consumo mensal estimado = `={venda_dia}*30`.

**Interpretação:** `=IF(NOT(ISNUMBER({dias})),"Venda média diária inválida.","O estoque cobre "&ROUND({dias},1)&" dias ("&ROUND({meses},1)&" meses). Status: "&{status}&".")`

**Exemplo:** Estoque de 600 unidades e venda média de 20/dia: 30 dias de cobertura (1 mês), status Adequada.

**Avisos:** • A cobertura usa a demanda média histórica; picos sazonais podem reduzir a cobertura real. • Os limites de 15 e 60 dias são referências; ajuste à realidade do negócio.

### E09 — Valor imobilizado em estoque (Estoque)

**Objetivo:** Calcula o valor do estoque a custo, o valor potencial de venda e a margem potencial.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `qtd` | Quantidade em estoque | un | 500.0 | Unidades disponíveis. |
| `custo_unit` | Custo médio unitário | R$ | 12.0 | Custo médio por unidade. |
| `preco_venda` | Preço de venda unitário | R$ | 20.0 | Preço de venda previsto. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `valor_custo` | Valor imobilizado a custo | R$ | `={qtd}*{custo_unit}` | Valor a custo = Quantidade × Custo médio |
| `valor_venda` | Valor potencial de venda | R$ | `={qtd}*{preco_venda}` | Valor de venda = Quantidade × Preço |
| `margem_potencial` | Margem potencial bruta | R$ | `={valor_venda}-{valor_custo}` | Margem potencial = Valor de venda − Valor a custo |
| `margem_pct` | Margem potencial | % | `=IF({valor_venda}<=0,0,{margem_potencial}/{valor_venda})` | Margem % = Margem potencial ÷ Valor de venda |
| `participacao` | Participação do item no estoque | % | `=IF(SUM({rng:EST_SALDOS.VALOR_ESTOQUE})<=0,"",{valor_custo}/SUM({rng:EST_SALDOS.VALOR_ESTOQUE}))` | Participação = Valor do item ÷ Valor total do estoque |

**Memória de cálculo:** Margem potencial por unidade = `={preco_venda}-{custo_unit}`.

**Interpretação:** `="O estoque de "&ROUND({qtd},0)&" unidades está imobilizado em R$ "&ROUND({valor_custo},2)&" e pode gerar R$ "&ROUND({valor_venda},2)&" em vendas, com margem potencial de R$ "&ROUND({margem_potencial},2)&" ("&ROUND({margem_pct}*100,2)&"%)."`

**Exemplo:** 500 unidades, custo médio de R$ 12,00 e preço de venda de R$ 20,00: valor imobilizado de R$ 6.000,00, valor potencial de R$ 10.000,00 e margem potencial de R$ 4.000,00 (40%).

**Avisos:** • O valor potencial de venda não é garantia de realização; considere perdas, obsolescência e descontos. • A participação usa o total de valor imobilizado calculado em EST_SALDOS.

### E10 — Rentabilidade do estoque (Estoque)

**Objetivo:** Relaciona lucro bruto, custo das vendas e estoque médio para apurar giro, margem e retorno sobre o estoque.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `lucro_bruto` | Lucro bruto do período | R$ | 120000.0 | Receita − custo das vendas. |
| `custo_vendas` | Custo das vendas do período | R$ | 600000.0 | CMV do período. |
| `estoque_medio` | Estoque médio | R$ | 100000.0 | Média do valor do estoque. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `giro` | Giro do estoque | vezes | `=IF({estoque_medio}<=0,"",{custo_vendas}/{estoque_medio})` | Giro = Custo das vendas ÷ Estoque médio |
| `margem` | Margem sobre o custo das vendas | % | `=IF({custo_vendas}<=0,0,{lucro_bruto}/{custo_vendas})` | Margem = Lucro bruto ÷ Custo das vendas |
| `rent_estoque` | Rentabilidade sobre o estoque médio | % | `=IF({estoque_medio}<=0,0,{lucro_bruto}/{estoque_medio})` | Rentabilidade = Lucro bruto ÷ Estoque médio |
| `retorno_anual` | Retorno anualizado estimado | % | `=IF({estoque_medio}<=0,0,({rent_estoque})*(365/365))` | Retorno anualizado = Rentabilidade × (365 ÷ dias do período) |

**Memória de cálculo:** Margem × giro = `={margem}*{giro}`.

**Interpretação:** `="O estoque gira "&ROUND({giro},2)&" vezes no período e gera rentabilidade de "&ROUND({rent_estoque}*100,2)&"% sobre o estoque médio (margem de "&ROUND({margem}*100,2)&"% sobre o custo das vendas)."`

**Exemplo:** Lucro bruto R$ 120.000,00, custo das vendas R$ 600.000,00 e estoque médio R$ 100.000,00: giro de 6,0, margem de 20% e rentabilidade de 120% sobre o estoque médio.

**Avisos:** • O período de referência deve ser consistente (mês, trimestre ou ano); o retorno anualizado só é válido se o lucro e o custo forem do mesmo período. • Estoque médio deve considerar sazonalidade para não distorcer o indicador.

### T01 — Simulação de tributos configuráveis (Tributárias e empresariais)

**Objetivo:** Estima a carga tributária sobre o faturamento com alíquotas configuráveis e apura o lucro após tributos.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `faturamento` | Faturamento mensal | R$ | 100000.0 | Receita bruta mensal. |
| `aliquota_principal` | Alíquota principal estimada | % | 0.06 | Alíquota configurável (ex.: Simples Nacional). Não é alíquota legal universal. |
| `outras_aliquotas` | Outras alíquotas estimadas | % | 0.0 | Tributos adicionais incidentes sobre o faturamento. |
| `margem_operacional` | Margem operacional antes de tributos | % | 0.2 | Lucro antes dos tributos sobre o faturamento. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `trib_principal` | Tributo principal estimado | R$ | `={faturamento}*{aliquota_principal}` | Tributo principal = Faturamento × Alíquota principal |
| `outros_trib` | Outros tributos estimados | R$ | `={faturamento}*{outras_aliquotas}` | Outros tributos = Faturamento × Outras alíquotas |
| `total_trib` | Total de tributos estimados | R$ | `={trib_principal}+{outros_trib}` | Total = Principal + Outros |
| `carga_pct` | Carga tributária efetiva | % | `=IF({faturamento}<=0,0,{total_trib}/{faturamento})` | Carga efetiva = Total ÷ Faturamento |
| `lucro_antes` | Lucro antes dos tributos | R$ | `={faturamento}*{margem_operacional}` | Lucro antes = Faturamento × Margem |
| `lucro_depois` | Lucro após tributos estimados | R$ | `={lucro_antes}-{total_trib}` | Lucro depois = Lucro antes − Tributos |

**Memória de cálculo:** Carga sobre o lucro antes de tributos = `=IF({lucro_antes}<=0,"",{total_trib}/{lucro_antes})`.

**Interpretação:** `="Carga tributária estimada de R$ "&ROUND({total_trib},2)&" ("&ROUND({carga_pct}*100,2)&"% do faturamento). O lucro após tributos é R$ "&ROUND({lucro_depois},2)&" (margem de "&ROUND(IF({faturamento}>0,{lucro_depois}/{faturamento},0)*100,2)&"%)."`

**Exemplo:** Faturamento R$ 100.000,00, alíquota principal 6%, outras 0% e margem operacional 20%: tributos R$ 6.000,00, lucro antes R$ 20.000,00 e lucro após R$ 14.000,00.

**Avisos:** • Simulação gerencial com alíquotas configuráveis. Não constitui cálculo fiscal oficial nem dispensa contador. • Regimes como Simples Nacional possuem faixas, anexos e fatores R; Lucro Presumido/Real têm bases próprias. Valide sempre com profissional habilitado.

### T02 — Comparação de cenários tributários (Tributárias e empresariais)

**Objetivo:** Compara três regimes tributários simplificados a partir de alíquotas efetivas configuráveis e aponta o de menor custo estimado.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `faturamento` | Faturamento anual | R$ | 1200000.0 | Receita bruta anual. |
| `aliquota_simples` | Alíquota efetiva — Simples Nacional | % | 0.06 | Alíquota efetiva estimada configurável. |
| `aliquota_presumido` | Alíquota efetiva — Lucro Presumido | % | 0.133 | Alíquota efetiva estimada configurável. |
| `aliquota_real` | Alíquota efetiva — Lucro Real | % | 0.24 | Alíquota efetiva estimada configurável. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `trib_simples` | Tributos estimados — Simples Nacional | R$ | `={faturamento}*{aliquota_simples}` | Simples = Faturamento × Alíquota Simples |
| `trib_presumido` | Tributos estimados — Lucro Presumido | R$ | `={faturamento}*{aliquota_presumido}` | Presumido = Faturamento × Alíquota Presumido |
| `trib_real` | Tributos estimados — Lucro Real | R$ | `={faturamento}*{aliquota_real}` | Real = Faturamento × Alíquota Real |
| `menor` | Menor custo tributário estimado | R$ | `=MIN({trib_simples},{trib_presumido},{trib_real})` | Menor = MÍNIMO(Simples; Presumido; Real) |
| `melhor` | Regime com menor custo estimado | texto | `=IF({trib_simples}={menor},"Simples Nacional",IF({trib_presumido}={menor},"Lucro Presumido","Lucro Real"))` | Melhor = regime associado ao menor valor |
| `economia` | Economia vs. maior custo estimado | R$ | `=MAX({trib_simples},{trib_presumido},{trib_real})-{menor}` | Economia = MÁXIMO − MÍNIMO |

**Memória de cálculo:** Diferença Simples x Presumido = `={trib_simples}-{trib_presumido}`; Diferença Presumido x Real = `={trib_presumido}-{trib_real}`.

**Interpretação:** `="Pelo critério de menor custo estimado, o regime indicado é "&{melhor}&" (R$ "&ROUND({menor},2)&" de tributos anuais). A diferença para o regime mais caro é de R$ "&ROUND({economia},2)&" por ano."`

**Exemplo:** Faturamento R$ 1.200.000,00 e alíquotas efetivas de 6% (Simples), 13,3% (Presumido) e 24% (Real): tributos de R$ 72.000,00, R$ 159.600,00 e R$ 288.000,00 → Simples Nacional.

**Avisos:** • Comparação simplificada por alíquota efetiva única: não considera faixas, créditos, substituição tributária, distribuição de lucros, folha ou obrigações acessórias. • As alíquotas são premissas do usuário. Decisão de regime tributário exige análise de contador.

### T03 — Simulação de custos (Tributárias e empresariais)

**Objetivo:** Apura custo total, custo unitário e a composição entre custos fixos e variáveis.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `custo_fixo` | Custo fixo mensal | R$ | 20000.0 | Custos que não variam com a produção. |
| `custo_var_unit` | Custo variável unitário | R$ | 15.0 | Custo por unidade produzida. |
| `quantidade` | Quantidade produzida | un | 2000.0 | Volume produzido no período. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `custo_var_total` | Custo variável total | R$ | `={custo_var_unit}*{quantidade}` | Custo variável total = Custo variável unit. × Quantidade |
| `custo_total` | Custo total | R$ | `={custo_fixo}+{custo_var_total}` | Custo total = Custo fixo + Custo variável total |
| `custo_unit_total` | Custo unitário total | R$ | `={custo_total}/{quantidade}` | Custo unit. total = Custo total ÷ Quantidade |
| `custo_fixo_unit` | Custo fixo por unidade | R$ | `={custo_fixo}/{quantidade}` | Custo fixo unit. = Custo fixo ÷ Quantidade |
| `participacao_fixo` | Participação do custo fixo | % | `=IF({custo_total}<=0,0,{custo_fixo}/{custo_total})` | Participação = Custo fixo ÷ Custo total |
| `custo_marginal` | Custo marginal por unidade adicional | R$ | `={custo_var_unit}` | Custo marginal = Custo variável unitário |

**Memória de cálculo:** Custo fixo absorvido por unidade = `={custo_fixo_unit}`; Efeito de escala: +10% na quantidade = `=({custo_fixo}+{custo_var_unit}*{quantidade}*1.1)/({quantidade}*1.1)`.

**Interpretação:** `="Custo total de R$ "&ROUND({custo_total},2)&" para "&ROUND({quantidade},0)&" unidades (custo unitário de R$ "&ROUND({custo_unit_total},2)&"). Os custos fixos representam "&ROUND({participacao_fixo}*100,2)&"% do total."`

**Exemplo:** Custo fixo R$ 20.000,00, custo variável unitário R$ 15,00 e 2.000 unidades: custo total R$ 50.000,00, custo unitário R$ 25,00 e custo fixo unitário R$ 10,00.

**Avisos:** • Custo fixo unitário cai com o aumento de volume; o custo variável unitário é tratado como constante. • Simulação gerencial de curto prazo; não inclui depreciação, impostos ou custos financeiros se não informados.

### T04 — Simulação de despesas (Tributárias e empresariais)

**Objetivo:** Projeta despesas fixas e variáveis sobre o faturamento e o resultado após despesas a partir do lucro bruto.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `despesas_fixas` | Despesas fixas mensais | R$ | 30000.0 | Despesas que não variam com o faturamento. |
| `despesas_var_pct` | Despesas variáveis | % | 0.05 | Percentual sobre o faturamento. |
| `faturamento` | Faturamento previsto | R$ | 200000.0 | Receita mensal prevista. |
| `lucro_bruto` | Lucro bruto previsto | R$ | 80000.0 | Receita líquida − custos. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `desp_var_valor` | Despesas variáveis (R$) | R$ | `={faturamento}*{despesas_var_pct}` | Despesas variáveis = Faturamento × % |
| `despesas_total` | Despesas totais | R$ | `={despesas_fixas}+{desp_var_valor}` | Despesas totais = Fixas + Variáveis |
| `desp_pct` | Despesas totais sobre o faturamento | % | `=IF({faturamento}<=0,0,{despesas_total}/{faturamento})` | Despesas % = Despesas totais ÷ Faturamento |
| `resultado` | Resultado antes de tributos sobre o lucro | R$ | `={lucro_bruto}-{despesas_total}` | Resultado = Lucro bruto − Despesas totais |
| `margem_resultado` | Margem do resultado | % | `=IF({faturamento}<=0,0,{resultado}/{faturamento})` | Margem = Resultado ÷ Faturamento |

**Memória de cálculo:** Faturamento de cobertura das despesas fixas = `=IF({despesas_var_pct}>=1,"",{despesas_fixas}/(1-{despesas_var_pct}))`.

**Interpretação:** `=IF({resultado}>=0,"As despesas totais somam R$ "&ROUND({despesas_total},2)&" ("&ROUND({desp_pct}*100,2)&"% do faturamento) e o resultado antes de tributos sobre o lucro é R$ "&ROUND({resultado},2)&".","As despesas totais de R$ "&ROUND({despesas_total},2)&" superam o lucro bruto: prejuízo de R$ "&ROUND(ABS({resultado}),2)&".")`

**Exemplo:** Despesas fixas R$ 30.000, variáveis 5%, faturamento R$ 200.000 e lucro bruto R$ 80.000: despesas totais R$ 40.000, 20% do faturamento, resultado R$ 40.000 (20%).

**Avisos:** • Resultado antes de tributos sobre o lucro; não inclui IRPJ/CSLL, depreciação ou resultado financeiro. • O lucro bruto deve ser coerente com o faturamento informado.

### T05 — Formação de orçamento empresarial (Tributárias e empresariais)

**Objetivo:** Monta um orçamento anual simplificado com receita, custos variáveis, despesas fixas, tributos e investimentos, apurando resultado e fluxo após investimentos.

**Entradas:**

| Chave | Parâmetro | Unidade | Padrão | Explicação |
|---|---|---|---|---|
| `receita` | Receita anual prevista | R$ | 1200000.0 | Faturamento anual previsto. |
| `custos_var_pct` | Custos variáveis (% da receita) | % | 0.4 | CMV e custos variáveis. |
| `despesas_fixas_mes` | Despesas fixas mensais | R$ | 25000.0 | Despesas fixas por mês. |
| `tributos_pct` | Tributos sobre a receita | % | 0.08 | Alíquota estimada configurável. |
| `investimentos` | Investimentos no ano | R$ | 60000.0 | Aquisições de ativos e projetos. |

**Resultados e fórmulas:**

| Chave | Indicador | Unidade | Fórmula (modelo) | Fórmula documentada |
|---|---|---|---|---|
| `custos_var` | Custos variáveis anuais | R$ | `={receita}*{custos_var_pct}` | Custos variáveis = Receita × % |
| `despesas_fixas_ano` | Despesas fixas anuais | R$ | `={despesas_fixas_mes}*12` | Despesas fixas anuais = Mensal × 12 |
| `tributos` | Tributos estimados | R$ | `={receita}*{tributos_pct}` | Tributos = Receita × % |
| `resultado` | Resultado operacional projetado | R$ | `={receita}-{custos_var}-{despesas_fixas_ano}-{tributos}` | Resultado = Receita − Custos variáveis − Despesas fixas − Tributos |
| `margem` | Margem operacional projetada | % | `=IF({receita}<=0,0,{resultado}/{receita})` | Margem = Resultado ÷ Receita |
| `fluxo_pos_invest` | Fluxo após investimentos | R$ | `={resultado}-{investimentos}` | Fluxo após investimentos = Resultado − Investimentos |

**Memória de cálculo:** Total de custos, despesas e tributos = `={custos_var}+{despesas_fixas_ano}+{tributos}`; Receita de equilíbrio = `=IF((1-{custos_var_pct}-{tributos_pct})<=0,"",{despesas_fixas_ano}/(1-{custos_var_pct}-{tributos_pct}))`.

**Interpretação:** `="Resultado operacional projetado de R$ "&ROUND({resultado},2)&" (margem de "&ROUND({margem}*100,2)&"%). Após R$ "&ROUND({investimentos},2)&" em investimentos, o fluxo projetado é R$ "&ROUND({fluxo_pos_invest},2)&"."`

**Exemplo:** Receita R$ 1.200.000,00, custos variáveis 40%, despesas fixas R$ 25.000,00/mês, tributos 8% e investimentos R$ 60.000,00: resultado operacional R$ 324.000,00 (27%) e fluxo após investimentos R$ 264.000,00.

**Avisos:** • Orçamento gerencial simplificado; não substitui o orçamento contábil-financeiro completo nem o planejamento tributário. • Tributos são estimativa configurável; valide com contador. Investimentos não são despesa operacional, por isso aparecem após o resultado.
