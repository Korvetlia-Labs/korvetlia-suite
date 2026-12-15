# Indicadores (definições, fórmulas e limitações)

Todo indicador exibe: definição, período, origem, fórmula e limitações.
Implementação: `KorvetliaService.dashboard()` + aba DASHBOARD da planilha.

| Indicador | Definição / fórmula | Origem | Limitação |
|---|---|---|---|
| Faturamento (R$) | Σ itens de vendas (qtd×preço−desc/item) + acréscimos + frete − desconto do cabeçalho | ITENS_VENDA/VENDAS (exclui CANCELADA/DEVOLVIDA) | Gerencial; não é receita fiscal |
| Ticket médio | faturamento_cents / nº de vendas do período | VENDAS | — |
| Pipeline ponderado | Σ valor×probabilidade% (oportunidades abertas) | OPORTUNIDADES | Probabilidade é estimativa do usuário |
| A receber | Σ (líquido − pago) de títulos RECEBER ABERTO/PARCIAL | TITULOS/LIQUIDACOES | Competência (título), não caixa |
| A pagar | idem para PAGAR | TITULOS/LIQUIDACOES | — |
| Estoque baixo | produtos com saldo ≤ mínimo | MOVIMENTACOES (entradas−saídas; AJUSTE/INVENTÁRIO definem saldo) | Saldo derivado das movimentações |
| Tarefas vencidas | PENDENTE/EM_ANDAMENTO com vencimento < hoje | TAREFAS | — |
| Conversão | ganhas/total×100 | OPORTUNIDADES | Calculadora; ver `calculations.conversao` |

## Separações obrigatórias

- **Competência × caixa**: títulos têm `data_competencia`; liquidações têm
  `data_caixa`. Não misturar os dois regimes no mesmo indicador.
- **Transferências** entre contas **não** são receita/despesa
  (`TRANSFERENCIAS.efeito_resultado` é sempre falso por regra).
- **Retirada/pró-labore** não são despesas operacionais
  (`APORTES_RETIRADAS.eh_despesa_operacional=false`).
- **Margem × markup**: margem sobre o preço; markup sobre o custo
  (calculadoras separadas, ambas testadas).

Filtros por período estão disponíveis no serviço (`date_from/date_to`) e,
na planilha, por filtros das tabelas técnicas. Filtros por vendedor/
produto/canal são feitos nas respectivas tabelas (sem dashboard gráfico
pesado nesta etapa — limitação registrada).
