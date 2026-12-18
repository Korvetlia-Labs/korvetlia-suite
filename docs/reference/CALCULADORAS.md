# Referência das calculadoras

Gerado de `app/domain/calculations.py` executando cada função com valores de exemplo.
Todos usam `Decimal`; resultados monetários são arredondados a 2 casas.

Total: **31 calculadoras**.

## preco_por_margem

`preco_por_margem(custo_total, margem_pct)`

Preco de venda a partir do custo e da margem desejada (sobre o preco).

- **Fórmula:** preco = custo / (1 - margem/100)
- **Premissas:** Margem aplicada sobre o preco de venda.
- **Exemplo** `(100, 20)` → `{"resultado": "125.00"}`

## preco_por_markup

`preco_por_markup(custo_total, markup_pct)`

- **Fórmula:** preco = custo * (1 + markup/100)
- **Premissas:** Markup aplicado sobre o custo.
- **Exemplo** `(100, 25)` → `{"resultado": "125.00"}`

## margem_lucro

`margem_lucro(preco_venda, custo_total)`

- **Fórmula:** margem% = (preco - custo) / preco * 100
- **Premissas:** Retorno em pontos percentuais (2 casas).
- **Exemplo** `(125, 100)` → `{"resultado": "20.00"}`

## markup

`markup(preco_venda, custo_total)`

- **Fórmula:** markup% = (preco - custo) / custo * 100
- **Premissas:** Markup eh diferente de margem.
- **Exemplo** `(125, 100)` → `{"resultado": "25.00"}`

## lucro_liquido_estimado

`lucro_liquido_estimado(receita_bruta, deducoes, custos_variaveis, despesas_operacionais, despesas_financeiras, impostos_estimados)`

- **Fórmula:** receita - deducoes - custos variaveis - despesas op. - despesas fin. - impostos
- **Premissas:** Impostos sao estimativas configuraveis, nao apuracao fiscal oficial.
- **Exemplo** `(1000, 100, 300, 200, 50, 80)` → `{"resultado": "270.00"}`

## margem_contribuicao_unitaria

`margem_contribuicao_unitaria(preco_venda, custos_variaveis_unitarios)`

- **Fórmula:** MC unitaria = preco - custos variaveis unitarios
- **Premissas:** Base para o ponto de equilibrio.
- **Exemplo** `(100, 60)` → `{"resultado": "40.00"}`

## ponto_equilibrio

`ponto_equilibrio(custos_fixos_totais, preco_venda, custos_variaveis_unitarios)`

- **Fórmula:** PE (unidades) = custos fixos / (preco - custo variavel unitario)
- **Premissas:** Unidades; resultado arredondado para 2 casas na exibicao.
- **Exemplo** `(1000, 50, 30)` → `{"resultado": "50.00"}`

## ponto_equilibrio_reais

`ponto_equilibrio_reais(custos_fixos_totais, margem_contribuicao_pct)`

- **Fórmula:** PE (R$) = custos fixos / (MC% / 100)
- **Premissas:** Em moeda corrente.
- **Exemplo** `(1000, 40)` → `{"resultado": "2500.00"}`

## capital_giro

`capital_giro(estoque, contas_receber, contas_pagar, caixa_minimo=0)`

- **Fórmula:** CG = estoque + contas a receber - contas a pagar + caixa minimo
- **Premissas:** Visao gerencial simplificada.
- **Exemplo** `(100, 50, 30, 10)` → `{"resultado": "130.00"}`

## impacto_desconto

`impacto_desconto(preco_original, custo, desconto_pct)`

- **Fórmula:** novo preco = preco * (1 - desconto/100); margem sobre o novo
- **Premissas:** Mostra efeito sobre preco e margem.
- **Exemplo** `(100, 60, 10)` → `{"resultado": "90.00", "nova_margem_pct": "33.33"}`

## comissao

`comissao(base_cents: int, regra_tipo: str, valor_pct=0, valor_fixo_cents=0, meta_cents=None, base_total_cents=None, bonus_cents=0)`

Comissao em centavos. Tipos: PERCENTUAL_VENDA, PERCENTUAL_MARGEM, VALOR_FIXO, META_BONUS.

- **Fórmula:** PERCENTUAL: base * pct/100 | FIXO: valor fixo | META_BONUS: bonus se total >= meta
- **Premissas:** Resultado em unidades monetarias; centavos via money.to_cents.
- **Exemplo** `(100000, 'PERCENTUAL_VENDA', 5)` → `{"resultado": "50.00"}`

## juros_simples

`juros_simples(capital, taxa_pct_periodo, periodos)`

- **Fórmula:** J = C * i * n
- **Exemplo** `(1000, 10, 2)` → `{"resultado": "200.00", "montante": "1200.00"}`

## juros_compostos

`juros_compostos(capital, taxa_pct_periodo, periodos)`

- **Fórmula:** M = C * (1+i)^n
- **Exemplo** `(1000, 10, 2)` → `{"resultado": "1210.00", "montante": "1210.00"}`

## valor_hora

`valor_hora(custo_mensal_profissional, horas_produtivas_mes)`

- **Fórmula:** valor/hora = custo mensal / horas produtivas
- **Exemplo** `(11000, 200)` → `{"resultado": "55.00"}`

## custo_servico

`custo_servico(mao_obra, materiais, custos_indiretos)`

- **Fórmula:** custo = mao de obra + materiais + custos indiretos
- **Exemplo** `(50, 30, 20)` → `{"resultado": "100.00"}`

## simulacao_impostos

`simulacao_impostos(receita, aliquotas_pct: dict)`

Simulacao gerencial: soma aliquotas informadas pelo usuario. NAO eh apuracao fiscal.

- **Fórmula:** imposto_i = receita * aliquota_i/100
- **Premissas:** Estimativas configuraveis; nao constitui apuracao fiscal oficial.
- **Exemplo** `(1000, {'ICMS': 18, 'ISS': 5})` → `{"resultado": "230.00", "detalhes": {"ICMS": "180.00", "ISS": "50.00"}}`

## ticket_medio

`ticket_medio(receita, numero_vendas)`

- **Fórmula:** ticket medio = receita / numero de vendas
- **Exemplo** `(1000, 4)` → `{"resultado": "250.00"}`

## cac

`cac(custo_aquisicao, clientes_novos)`

- **Fórmula:** CAC = custo de aquisicao / clientes novos
- **Exemplo** `(400, 4)` → `{"resultado": "100.00"}`

## ltv

`ltv(ticket_medio_val, compras_por_periodo, periodos, margem_pct=100)`

- **Fórmula:** LTV = ticket * frequencia * periodos * margem%
- **Premissas:** Margem 100% = receita; informe a margem p/ lucro.
- **Exemplo** `(100, 2, 5, 50)` → `{"resultado": "500.00"}`

## conversao

`conversao(oportunidades_ganhas, oportunidades_total)`

- **Fórmula:** conversao% = ganhas / total * 100
- **Exemplo** `(2, 10)` → `{"resultado": "20.00"}`

## roi

`roi(investimento, receita_gerada)`

- **Fórmula:** ROI% = (receita - investimento) / investimento * 100
- **Premissas:** Receita bruta gerencial informada pelo usuario.
- **Exemplo** `(100, 150)` → `{"resultado": "50.00"}`

## roas

`roas(receita_atribuida, investimento)`

- **Fórmula:** ROAS = receita atribuida / investimento
- **Exemplo** `(300, 100)` → `{"resultado": "3.00"}`

## estoque_valor

`estoque_valor(saldo, custo_medio_unitario)`

- **Fórmula:** valor = saldo * custo medio unitario
- **Exemplo** `(10, 25)` → `{"resultado": "250.00"}`

## quantidade_reposicao

`quantidade_reposicao(estoque_atual, estoque_minimo, lead_time_dias, consumo_diario_medio)`

- **Fórmula:** reposicao = minimo + consumo_diario * lead_time - atual (min. 0)
- **Exemplo** `(10, 20, 5, 2)` → `{"resultado": "20.00"}`

## produtividade

`produtividade(horas_produtivas, horas_totais)`

- **Fórmula:** produtividade% = horas produtivas / horas totais * 100
- **Exemplo** `(6, 8)` → `{"resultado": "75.00"}`

## rentabilidade

`rentabilidade(receita, custos_totais)`

- **Fórmula:** resultado = receita - custos; (ver margem)
- **Premissas:** Use margem_lucro para o percentual.
- **Exemplo** `(1000, 800)` → `{"resultado": "200.00"}`

## meta_comercial

`meta_comercial(valor_atual, valor_meta)`

- **Fórmula:** atingimento% = atual / meta * 100
- **Exemplo** `(50, 100)` → `{"resultado": "50.00", "restante": "50.00"}`

## parcelamento

`parcelamento(total, n_parcelas, taxa_juros_mensal_pct=0)`

Tabela Price (juros compostos mensais). Sem juros: divisao simples.

- **Fórmula:** parcela = total / n (resto na ultima)
- **Premissas:** Sem juros; resto centavos na ultima parcela.
- **Exemplo** `(300, 3, 0)` → `{"parcelas_cents": [10000, 10000, 10000], "parcelas": ["100.00", "100.00", "100.00"], "total_pago_cents": 30000}`

## rateio_frete

`rateio_frete(frete_total, pesos: list)`

- **Fórmula:** parte_i = frete * peso_i / soma(pesos)
- **Premissas:** Rateio proporcional aos pesos informados.
- **Exemplo** `(100, [1, 3])` → `{"partes": ["25.00", "75.00"]}`

## fluxo_caixa_projetado

`fluxo_caixa_projetado(saldo_inicial, entradas_por_periodo: list, saidas_por_periodo: list)`

- **Fórmula:** saldo_k = saldo_{k-1} + entradas_k - saidas_k
- **Premissas:** Valores gerenciais informados; nao eh projecao bancaria.
- **Exemplo** `(1000, [200, 300], [100, 150])` → `{"saldo_por_periodo": ["1100.00", "1250.00"]}`

## projecao_vendas

`projecao_vendas(vendas_base, taxa_crescimento_pct_por_periodo, periodos)`

- **Fórmula:** V_k = V_0 * (1 + g)^k
- **Premissas:** Crescimento constante informado pelo usuario (simulacao).
- **Exemplo** `(1000, 10, 3)` → `{"projetado_por_periodo": ["1100.00", "1210.00", "1331.00"]}`
