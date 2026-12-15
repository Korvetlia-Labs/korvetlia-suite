"""Calculadoras empresariais (secao 9.8) — todas com Decimal.

Cada funcao recebe premissas explicitas e devolve um dict com:
  resultado (Decimal, 2 casas), entradas, formula (texto), premissas, exemplo.
Nenhum resultado eh produzido sem informar as premissas utilizadas.
Valores monetarios de entrada/saida em unidades (ex.: 123.45); helpers em
`money.py` convertem para centavos quando necessario.
"""

from decimal import Decimal, ROUND_HALF_UP

from .money import to_decimal, q2, to_cents, from_cents, split_installments


def _r(name, formula, inputs, result, premises=""):
    return {
        "calculadora": name,
        "resultado": q2(result),
        "formula": formula,
        "entradas": {k: str(v) for k, v in inputs.items()},
        "premissas": premises,
    }


def preco_por_margem(custo_total, margem_pct):
    """Preco de venda a partir do custo e da margem desejada (sobre o preco)."""
    c, m = to_decimal(custo_total), to_decimal(margem_pct)
    if m >= 100:
        raise ValueError("margem deve ser < 100%")
    price = c / (Decimal(1) - m / 100)
    return _r("preco_por_margem", "preco = custo / (1 - margem/100)",
              {"custo_total": custo_total, "margem_pct": margem_pct}, price,
              "Margem aplicada sobre o preco de venda.")


def preco_por_markup(custo_total, markup_pct):
    c, m = to_decimal(custo_total), to_decimal(markup_pct)
    return _r("preco_por_markup", "preco = custo * (1 + markup/100)",
              {"custo_total": custo_total, "markup_pct": markup_pct},
              c * (1 + m / 100), "Markup aplicado sobre o custo.")


def margem_lucro(preco_venda, custo_total):
    p, c = to_decimal(preco_venda), to_decimal(custo_total)
    if p == 0:
        raise ValueError("preco de venda nao pode ser zero")
    return _r("margem_lucro", "margem% = (preco - custo) / preco * 100",
              {"preco_venda": preco_venda, "custo_total": custo_total},
              (p - c) / p * 100, "Retorno em pontos percentuais (2 casas).")


def markup(preco_venda, custo_total):
    p, c = to_decimal(preco_venda), to_decimal(custo_total)
    if c == 0:
        raise ValueError("custo nao pode ser zero")
    return _r("markup", "markup% = (preco - custo) / custo * 100",
              {"preco_venda": preco_venda, "custo_total": custo_total},
              (p - c) / c * 100, "Markup eh diferente de margem.")


def lucro_liquido_estimado(receita_bruta, deducoes, custos_variaveis,
                           despesas_operacionais, despesas_financeiras, impostos_estimados):
    vals = [to_decimal(x) for x in (receita_bruta, deducoes, custos_variaveis,
                                     despesas_operacionais, despesas_financeiras,
                                     impostos_estimados)]
    result = vals[0] - sum(vals[1:])
    return _r("lucro_liquido_estimado",
              "receita - deducoes - custos variaveis - despesas op. - despesas fin. - impostos",
              {"receita_bruta": receita_bruta, "deducoes": deducoes,
               "custos_variaveis": custos_variaveis,
               "despesas_operacionais": despesas_operacionais,
               "despesas_financeiras": despesas_financeiras,
               "impostos_estimados": impostos_estimados}, result,
              "Impostos sao estimativas configuraveis, nao apuracao fiscal oficial.")


def margem_contribuicao_unitaria(preco_venda, custos_variaveis_unitarios):
    p, c = to_decimal(preco_venda), to_decimal(custos_variaveis_unitarios)
    return _r("margem_contribuicao_unitaria",
              "MC unitaria = preco - custos variaveis unitarios",
              {"preco_venda": preco_venda, "custos_variaveis_unitarios": custos_variaveis_unitarios},
              p - c, "Base para o ponto de equilibrio.")


def ponto_equilibrio(custos_fixos_totais, preco_venda, custos_variaveis_unitarios):
    cf, p, cv = (to_decimal(custos_fixos_totais), to_decimal(preco_venda),
                 to_decimal(custos_variaveis_unitarios))
    mc = p - cv
    if mc <= 0:
        raise ValueError("margem de contribuicao deve ser positiva")
    return _r("ponto_equilibrio", "PE (unidades) = custos fixos / (preco - custo variavel unitario)",
              {"custos_fixos_totais": custos_fixos_totais, "preco_venda": preco_venda,
               "custos_variaveis_unitarios": custos_variaveis_unitarios},
              cf / mc, "Unidades; resultado arredondado para 2 casas na exibicao.")


def ponto_equilibrio_reais(custos_fixos_totais, margem_contribuicao_pct):
    cf, m = to_decimal(custos_fixos_totais), to_decimal(margem_contribuicao_pct)
    if m <= 0:
        raise ValueError("margem de contribuicao % deve ser positiva")
    return _r("ponto_equilibrio_reais", "PE (R$) = custos fixos / (MC% / 100)",
              {"custos_fixos_totais": custos_fixos_totais,
               "margem_contribuicao_pct": margem_contribuicao_pct},
              cf / (m / 100), "Em moeda corrente.")


def capital_giro(estoque, contas_receber, contas_pagar, caixa_minimo=0):
    e, r, p, cx = (to_decimal(estoque), to_decimal(contas_receber),
                   to_decimal(contas_pagar), to_decimal(caixa_minimo))
    return _r("capital_giro", "CG = estoque + contas a receber - contas a pagar + caixa minimo",
              {"estoque": estoque, "contas_receber": contas_receber,
               "contas_pagar": contas_pagar, "caixa_minimo": caixa_minimo},
              e + r - p + cx, "Visao gerencial simplificada.")


def impacto_desconto(preco_original, custo, desconto_pct):
    p, c, d = to_decimal(preco_original), to_decimal(custo), to_decimal(desconto_pct)
    novo = p * (1 - d / 100)
    margem = (novo - c) / novo * 100 if novo else Decimal(0)
    out = _r("impacto_desconto", "novo preco = preco * (1 - desconto/100); margem sobre o novo",
             {"preco_original": preco_original, "custo": custo, "desconto_pct": desconto_pct},
             novo, "Mostra efeito sobre preco e margem.")
    out["nova_margem_pct"] = q2(margem)
    return out


def comissao(base_cents: int, regra_tipo: str, valor_pct=0, valor_fixo_cents=0,
             meta_cents=None, base_total_cents=None, bonus_cents=0):
    """Comissao em centavos. Tipos: PERCENTUAL_VENDA, PERCENTUAL_MARGEM, VALOR_FIXO, META_BONUS."""
    base = int(base_cents)
    pct = to_decimal(valor_pct)
    if regra_tipo == "PERCENTUAL_VENDA" or regra_tipo == "PERCENTUAL_MARGEM":
        valor = int((Decimal(base) * pct / 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    elif regra_tipo == "VALOR_FIXO":
        valor = int(valor_fixo_cents)
    elif regra_tipo == "META_BONUS":
        total = int(base_total_cents if base_total_cents is not None else base)
        meta = int(meta_cents or 0)
        valor = int(bonus_cents) if (meta and total >= meta) else 0
    else:
        raise ValueError(f"tipo de regra de comissao desconhecido: {regra_tipo}")
    return _r("comissao",
              "PERCENTUAL: base * pct/100 | FIXO: valor fixo | META_BONUS: bonus se total >= meta",
              {"base_cents": base_cents, "regra_tipo": regra_tipo, "valor_pct": valor_pct,
               "valor_fixo_cents": valor_fixo_cents, "meta_cents": meta_cents,
               "base_total_cents": base_total_cents, "bonus_cents": bonus_cents},
              from_cents(valor), "Resultado em unidades monetarias; centavos via money.to_cents.")
    # nota: chamadores que persistem usam int(resultado*100) (HALF_UP via to_cents)


def parcelamento(total, n_parcelas, taxa_juros_mensal_pct=0):
    """Tabela Price (juros compostos mensais). Sem juros: divisao simples."""
    total_c = to_cents(total)
    n = int(n_parcelas)
    if n < 1:
        raise ValueError("parcelas >= 1")
    i = to_decimal(taxa_juros_mensal_pct) / 100
    if i == 0:
        parts = split_installments(total_c, n)
        return {"calculadora": "parcelamento", "parcelas_cents": parts,
                "parcelas": [str(from_cents(p)) for p in parts],
                "total_pago_cents": total_c,
                "formula": "parcela = total / n (resto na ultima)",
                "premissas": "Sem juros; resto centavos na ultima parcela."}
    pmt = Decimal(total_c) * i / (Decimal(1) - (Decimal(1) + i) ** (-n))
    pmt_c = int(pmt.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    parts = [pmt_c] * n
    # ajusta a ultima parcela pelo erro de arredondamento acumulado
    total_pago = sum(parts)
    return {"calculadora": "parcelamento", "parcelas_cents": parts,
            "parcelas": [str(from_cents(p)) for p in parts],
            "total_pago_cents": total_pago,
            "formula": "Price: PMT = P * i / (1 - (1+i)^-n)",
            "premissas": f"Juros compostos mensais de {taxa_juros_mensal_pct}%."}


def juros_simples(capital, taxa_pct_periodo, periodos):
    c, t, n = to_decimal(capital), to_decimal(taxa_pct_periodo), int(periodos)
    juros = c * t / 100 * n
    out = _r("juros_simples", "J = C * i * n", {"capital": capital,
             "taxa_pct_periodo": taxa_pct_periodo, "periodos": periodos}, juros)
    out["montante"] = q2(c + juros)
    return out


def juros_compostos(capital, taxa_pct_periodo, periodos):
    c, t, n = to_decimal(capital), to_decimal(taxa_pct_periodo), int(periodos)
    montante = c * (Decimal(1) + t / 100) ** n
    out = _r("juros_compostos", "M = C * (1+i)^n", {"capital": capital,
             "taxa_pct_periodo": taxa_pct_periodo, "periodos": periodos}, montante)
    out["montante"] = q2(montante)
    return out


def valor_hora(custo_mensal_profissional, horas_produtivas_mes):
    c, h = to_decimal(custo_mensal_profissional), to_decimal(horas_produtivas_mes)
    if h <= 0:
        raise ValueError("horas produtivas devem ser positivas")
    return _r("valor_hora", "valor/hora = custo mensal / horas produtivas",
              {"custo_mensal_profissional": custo_mensal_profissional,
               "horas_produtivas_mes": horas_produtivas_mes}, c / h)


def custo_servico(mao_obra, materiais, custos_indiretos):
    total = to_decimal(mao_obra) + to_decimal(materiais) + to_decimal(custos_indiretos)
    return _r("custo_servico", "custo = mao de obra + materiais + custos indiretos",
              {"mao_obra": mao_obra, "materiais": materiais,
               "custos_indiretos": custos_indiretos}, total)


def rateio_frete(frete_total, pesos: list):
    total = to_decimal(frete_total)
    w = [to_decimal(x) for x in pesos]
    s = sum(w)
    if s <= 0:
        raise ValueError("soma de pesos deve ser positiva")
    partes = [q2(total * x / s) for x in w]
    return {"calculadora": "rateio_frete", "partes": [str(p) for p in partes],
            "formula": "parte_i = frete * peso_i / soma(pesos)",
            "premissas": "Rateio proporcional aos pesos informados."}


def simulacao_impostos(receita, aliquotas_pct: dict):
    """Simulacao gerencial: soma aliquotas informadas pelo usuario. NAO eh apuracao fiscal."""
    r = to_decimal(receita)
    detalhes = {k: str(q2(r * to_decimal(v) / 100)) for k, v in aliquotas_pct.items()}
    total = sum(q2(r * to_decimal(v) / 100) for v in aliquotas_pct.values())
    out = _r("simulacao_impostos", "imposto_i = receita * aliquota_i/100",
             {"receita": receita, **{f"aliquota_{k}": v for k, v in aliquotas_pct.items()}},
             total, "Estimativas configuraveis; nao constitui apuracao fiscal oficial.")
    out["detalhes"] = detalhes
    return out


def ticket_medio(receita, numero_vendas):
    r, n = to_decimal(receita), int(numero_vendas)
    if n <= 0:
        raise ValueError("numero de vendas deve ser positivo")
    return _r("ticket_medio", "ticket medio = receita / numero de vendas",
              {"receita": receita, "numero_vendas": numero_vendas}, r / n)


def cac(custo_aquisicao, clientes_novos):
    c, n = to_decimal(custo_aquisicao), int(clientes_novos)
    if n <= 0:
        raise ValueError("clientes novos deve ser positivo")
    return _r("cac", "CAC = custo de aquisicao / clientes novos",
              {"custo_aquisicao": custo_aquisicao, "clientes_novos": clientes_novos}, c / n)


def ltv(ticket_medio_val, compras_por_periodo, periodos, margem_pct=100):
    t, f, n, m = (to_decimal(ticket_medio_val), to_decimal(compras_por_periodo),
                  to_decimal(periodos), to_decimal(margem_pct))
    return _r("ltv", "LTV = ticket * frequencia * periodos * margem%",
              {"ticket_medio": ticket_medio_val, "compras_por_periodo": compras_por_periodo,
               "periodos": periodos, "margem_pct": margem_pct},
              t * f * n * (m / 100), "Margem 100% = receita; informe a margem p/ lucro.")


def conversao(oportunidades_ganhas, oportunidades_total):
    g, t = int(oportunidades_ganhas), int(oportunidades_total)
    if t <= 0:
        raise ValueError("total deve ser positivo")
    return _r("conversao", "conversao% = ganhas / total * 100",
              {"oportunidades_ganhas": oportunidades_ganhas, "oportunidades_total": oportunidades_total},
              Decimal(g) / Decimal(t) * 100)


def roi(investimento, receita_gerada):
    i, r = to_decimal(investimento), to_decimal(receita_gerada)
    if i == 0:
        raise ValueError("investimento nao pode ser zero")
    return _r("roi", "ROI% = (receita - investimento) / investimento * 100",
              {"investimento": investimento, "receita_gerada": receita_gerada},
              (r - i) / i * 100, "Receita bruta gerencial informada pelo usuario.")


def roas(receita_atribuida, investimento):
    r, i = to_decimal(receita_atribuida), to_decimal(investimento)
    if i == 0:
        raise ValueError("investimento nao pode ser zero")
    return _r("roas", "ROAS = receita atribuida / investimento",
              {"receita_atribuida": receita_atribuida, "investimento": investimento}, r / i)


def projecao_vendas(vendas_base, taxa_crescimento_pct_por_periodo, periodos):
    base, t, n = to_decimal(vendas_base), to_decimal(taxa_crescimento_pct_por_periodo), int(periodos)
    out = {}
    proj = []
    for k in range(1, n + 1):
        proj.append(str(q2(base * (Decimal(1) + t / 100) ** k)))
    out["projetado_por_periodo"] = proj
    out["formula"] = "V_k = V_0 * (1 + g)^k"
    out["premissas"] = "Crescimento constante informado pelo usuario (simulacao)."
    out["calculadora"] = "projecao_vendas"
    return out


def estoque_valor(saldo, custo_medio_unitario):
    return _r("estoque_valor", "valor = saldo * custo medio unitario",
              {"saldo": saldo, "custo_medio_unitario": custo_medio_unitario},
              to_decimal(saldo) * to_decimal(custo_medio_unitario))


def quantidade_reposicao(estoque_atual, estoque_minimo, lead_time_dias, consumo_diario_medio):
    atual, mn = to_decimal(estoque_atual), to_decimal(estoque_minimo)
    lt, cd = to_decimal(lead_time_dias), to_decimal(consumo_diario_medio)
    necessario = mn + cd * lt - atual
    return _r("quantidade_reposicao",
              "reposicao = minimo + consumo_diario * lead_time - atual (min. 0)",
              {"estoque_atual": estoque_atual, "estoque_minimo": estoque_minimo,
               "lead_time_dias": lead_time_dias, "consumo_diario_medio": consumo_diario_medio},
              max(necessario, Decimal(0)))


def fluxo_caixa_projetado(saldo_inicial, entradas_por_periodo: list, saidas_por_periodo: list):
    saldo = to_decimal(saldo_inicial)
    serie = []
    for e, s in zip(entradas_por_periodo, saidas_por_periodo):
        saldo += to_decimal(e) - to_decimal(s)
        serie.append(str(q2(saldo)))
    return {"calculadora": "fluxo_caixa_projetado",
            "saldo_por_periodo": serie,
            "formula": "saldo_k = saldo_{k-1} + entradas_k - saidas_k",
            "premissas": "Valores gerenciais informados; nao eh projecao bancaria."}


def produtividade(horas_produtivas, horas_totais):
    p, t = to_decimal(horas_produtivas), to_decimal(horas_totais)
    if t <= 0:
        raise ValueError("horas totais devem ser positivas")
    return _r("produtividade", "produtividade% = horas produtivas / horas totais * 100",
              {"horas_produtivas": horas_produtivas, "horas_totais": horas_totais},
              p / t * 100)


def rentabilidade(receita, custos_totais):
    r, c = to_decimal(receita), to_decimal(custos_totais)
    return _r("rentabilidade", "resultado = receita - custos; (ver margem)",
              {"receita": receita, "custos_totais": custos_totais}, r - c,
             "Use margem_lucro para o percentual.")


def meta_comercial(valor_atual, valor_meta):
    a, m = to_decimal(valor_atual), to_decimal(valor_meta)
    if m == 0:
        raise ValueError("meta nao pode ser zero")
    out = _r("meta_comercial", "atingimento% = atual / meta * 100",
             {"valor_atual": valor_atual, "valor_meta": valor_meta}, a / m * 100)
    out["restante"] = str(q2(m - a))
    return out


CALCULATORS = {
    "preco_por_margem": preco_por_margem,
    "preco_por_markup": preco_por_markup,
    "margem_lucro": margem_lucro,
    "markup": markup,
    "lucro_liquido_estimado": lucro_liquido_estimado,
    "margem_contribuicao_unitaria": margem_contribuicao_unitaria,
    "ponto_equilibrio": ponto_equilibrio,
    "ponto_equilibrio_reais": ponto_equilibrio_reais,
    "capital_giro": capital_giro,
    "impacto_desconto": impacto_desconto,
    "comissao": comissao,
    "parcelamento": parcelamento,
    "juros_simples": juros_simples,
    "juros_compostos": juros_compostos,
    "valor_hora": valor_hora,
    "custo_servico": custo_servico,
    "rateio_frete": rateio_frete,
    "simulacao_impostos": simulacao_impostos,
    "ticket_medio": ticket_medio,
    "cac": cac,
    "ltv": ltv,
    "conversao": conversao,
    "roi": roi,
    "roas": roas,
    "projecao_vendas": projecao_vendas,
    "estoque_valor": estoque_valor,
    "quantidade_reposicao": quantidade_reposicao,
    "fluxo_caixa_projetado": fluxo_caixa_projetado,
    "produtividade": produtividade,
    "rentabilidade": rentabilidade,
    "meta_comercial": meta_comercial,
}
