"""Cobertura das 31 calculadoras do dominio com valores conhecidos."""

from decimal import Decimal

import pytest

from app.domain import calculations as C

CASOS = [
    ("preco_por_margem", C.preco_por_margem, (100, 20), {}, "125.00"),
    ("preco_por_markup", C.preco_por_markup, (100, 25), {}, "125.00"),
    ("margem_lucro", C.margem_lucro, (125, 100), {}, "20.00"),
    ("markup", C.markup, (125, 100), {}, "25.00"),
    ("lucro_liquido_estimado", C.lucro_liquido_estimado,
     (1000, 100, 300, 200, 50, 80), {}, "270.00"),
    ("margem_contribuicao_unitaria", C.margem_contribuicao_unitaria,
     (100, 60), {}, "40.00"),
    ("ponto_equilibrio", C.ponto_equilibrio, (1000, 50, 30), {}, "50.00"),
    ("ponto_equilibrio_reais", C.ponto_equilibrio_reais, (1000, 40), {}, "2500.00"),
    ("capital_giro", C.capital_giro, (100, 50, 30, 10), {}, "130.00"),
    ("impacto_desconto", C.impacto_desconto, (100, 60, 10), {}, "90.00"),
    ("comissao", C.comissao, (100000, "PERCENTUAL_VENDA", 5), {}, "50.00"),
    ("juros_simples", C.juros_simples, (1000, 10, 2), {}, "200.00"),
    ("juros_compostos", C.juros_compostos, (1000, 10, 2), {}, "1210.00"),
    ("valor_hora", C.valor_hora, (11000, 200), {}, "55.00"),
    ("custo_servico", C.custo_servico, (50, 30, 20), {}, "100.00"),
    ("simulacao_impostos", C.simulacao_impostos,
     (1000, {"ICMS": 18, "ISS": 5}), {}, "230.00"),
    ("ticket_medio", C.ticket_medio, (1000, 4), {}, "250.00"),
    ("cac", C.cac, (400, 4), {}, "100.00"),
    ("ltv", C.ltv, (100, 2, 5, 50), {}, "500.00"),
    ("conversao", C.conversao, (2, 10), {}, "20.00"),
    ("roi", C.roi, (100, 150), {}, "50.00"),
    ("roas", C.roas, (300, 100), {}, "3.00"),
    ("estoque_valor", C.estoque_valor, (10, 25), {}, "250.00"),
    ("quantidade_reposicao", C.quantidade_reposicao,
     (10, 20, 5, 2), {}, "20.00"),
    ("produtividade", C.produtividade, (6, 8), {}, "75.00"),
    ("rentabilidade", C.rentabilidade, (1000, 800), {}, "200.00"),
    ("meta_comercial", C.meta_comercial, (50, 100), {}, "50.00"),
]


@pytest.mark.parametrize("nome,fn,args,kwargs,esperado", CASOS,
                         ids=[c[0] for c in CASOS])
def test_calculadora_resultado_conhecido(nome, fn, args, kwargs, esperado):
    res = fn(*args, **kwargs)
    assert res["calculadora"] == nome
    assert res["formula"], f"{nome}: formula ausente"
    assert Decimal(str(res["resultado"])) == Decimal(esperado)


def test_parcelamento_sem_juros():
    res = C.parcelamento(300, 3, 0)
    assert res["parcelas"] == ["100.00", "100.00", "100.00"]
    assert res["total_pago_cents"] == 30000


def test_rateio_frete_proporcional():
    res = C.rateio_frete(100, [1, 3])
    assert res["partes"] == ["25.00", "75.00"]


def test_fluxo_caixa_projetado():
    res = C.fluxo_caixa_projetado(1000, [200, 300], [100, 150])
    assert res["saldo_por_periodo"] == ["1100.00", "1250.00"]


def test_projecao_vendas_composta():
    res = C.projecao_vendas(1000, 10, 3)
    assert res["projetado_por_periodo"] == ["1100.00", "1210.00", "1331.00"]


def test_todas_as_31_estao_mapeadas():
    expostas = {c[0] for c in CASOS} | {
        "parcelamento", "rateio_frete", "fluxo_caixa_projetado", "projecao_vendas"}
    publicas = {n for n in dir(C) if not n.startswith("_")
                and callable(getattr(C, n)) and getattr(C, n).__module__ == C.__name__}
    # Funcoes auxiliares importadas nao entram; todas as 31 do modulo entram.
    assert len(publicas) == 31, sorted(publicas)
    assert publicas == expostas, sorted(publicas - expostas)
