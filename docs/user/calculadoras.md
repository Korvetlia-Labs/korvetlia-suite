# Calculadoras

Implementação: `app/domain/calculations.py` (todas com `Decimal`;
resultados com fórmula, entradas, premissas e exemplo).
Na planilha: aba **CALCULADORAS** (células amarelas editáveis, linhas 12+).

| Calculadora | Fórmula | Observação |
|---|---|---|
| Preço por margem | custo/(1−margem/100) | Margem sobre o preço |
| Preço por markup | custo×(1+markup/100) | Markup sobre o custo |
| Margem de lucro | (preço−custo)/preço×100 | ≠ markup |
| Markup | (preço−custo)/custo×100 | ≠ margem |
| Lucro líquido estimado | receita − deduções − custos/despesas variables | Impostos = estimativa |
| Margem de contribuição | preço − custo variável unit. | Base do PE |
| Ponto de equilíbrio | fixos/(preço−custo var.) em unidades; ou fixos/MC% em R$ | MC deve ser positiva |
| Capital de giro | estoque + receber − pagar + caixa mínimo | Gerencial |
| Impacto de desconto | novo preço e nova margem | Mostra os dois efeitos |
| Comissão | % sobre venda/margem, fixo, ou bônus por meta | Retorna centavos via `money.to_cents` |
| Parcelamento | divisão simples ou Price (juros compostos) | Resto de centavos na última parcela |
| Juros simples/compostos | J=C·i·n · M=C(1+i)^n | — |
| Valor/hora · Custo de serviço | custo/horas · soma de componentes | — |
| Rateio de frete | proporcional aos pesos | — |
| Simulação de impostos | Σ receita×alíquota_i | **Não** é apuração fiscal |
| Projeção de vendas | V₀(1+g)^k por período | Simulação com premissas do usuário |
| Ticket médio · CAC · LTV · Conversão · ROI · ROAS | fórmulas clássicas | Sempre com entradas explícitas |
| Estoque: valor · reposição | saldo×custo médio · mín+consumo×lead−atual | Mínimo 0 |
| Fluxo de caixa projetado | saldo acumulado por período | Não é projeção bancária |
| Produtividade · Rentabilidade · Meta comercial | proporções/resultados | — |

Nenhum resultado é exibido sem entradas, unidades, fórmula e premissas.
Arredondamento monetário: `ROUND_HALF_UP` para centavos (ver `money.py`).
Testes: `tests/calculations/` (valores exatos conferidos).
