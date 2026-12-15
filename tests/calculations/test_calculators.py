from decimal import Decimal

import pytest

from app.domain.calculations import (
    CALCULATORS,
    cac,
    comissao,
    conversao,
    juros_compostos,
    juros_simples,
    ltv,
    margem_lucro,
    markup,
    parcelamento,
    ponto_equilibrio,
    preco_por_margem,
    preco_por_markup,
    simulacao_impostos,
    ticket_medio,
)


def test_preco_por_margem():
    r = preco_por_margem("55.00", "40")
    assert r["resultado"] == Decimal("91.67")
    assert "1 - margem" in r["formula"]


def test_preco_por_markup():
    assert preco_por_markup("100", "50")["resultado"] == Decimal("150.00")


def test_margem_vs_markup_differ():
    assert margem_lucro("150", "100")["resultado"] == Decimal("33.33")
    assert markup("150", "100")["resultado"] == Decimal("50.00")


def test_ponto_equilibrio():
    assert ponto_equilibrio("10000", "99", "55")["resultado"] == Decimal("227.27")


def test_parcelamento_sem_juros():
    r = parcelamento("100.00", 3)
    assert r["parcelas_cents"] == [3333, 3333, 3334]
    assert sum(r["parcelas_cents"]) == 10000


def test_parcelamento_price():
    r = parcelamento("1000.00", 12, taxa_juros_mensal_pct="1")
    assert len(r["parcelas_cents"]) == 12
    assert r["parcelas_cents"][0] == r["parcelas_cents"][1]
    assert r["total_pago_cents"] > 100000


def test_juros():
    assert juros_simples("1000", "10", 3)["resultado"] == Decimal("300.00")
    assert juros_compostos("1000", "10", 2)["montante"] == Decimal("1210.00")


def test_comissao():
    r = comissao(100000, "PERCENTUAL_VENDA", valor_pct="5")
    assert r["resultado"] == Decimal("50.00")
    r2 = comissao(100000, "META_BONUS", valor_pct=0, meta_cents=50000,
                 base_total_cents=60000, bonus_cents=25000)
    assert r2["resultado"] == Decimal("250.00")


def test_ticket_cac_ltv_conversao():
    assert ticket_medio("50000", "120")["resultado"] == Decimal("416.67")
    assert cac("10000", "50")["resultado"] == Decimal("200.00")
    assert ltv("100", "4", "12", "50")["resultado"] == Decimal("2400.00")
    assert conversao(18, 40)["resultado"] == Decimal("45.00")


def test_simulacao_impostos_nao_oficial():
    r = simulacao_impostos("100000", {"DAS": "6"})
    assert r["resultado"] == Decimal("6000.00")
    assert "nao constitui" in r["premissas"] or "nao eh apuracao" in r["premissas"] \
        or "Estimativas" in r["premissas"]


def test_calculators_registered():
    expected = {"preco_por_margem", "preco_por_markup", "margem_lucro", "markup",
                "ponto_equilibrio", "parcelamento", "comissao", "juros_simples",
                "juros_compostos", "ticket_medio", "cac", "ltv", "conversao"}
    assert expected.issubset(set(CALCULATORS))
    with pytest.raises(ValueError):
        preco_por_margem("10", "100")
    with pytest.raises(ValueError):
        ticket_medio("100", "0")
