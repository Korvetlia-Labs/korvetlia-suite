"""Precisao monetaria obrigatoria (secao 9.7).

Politica adotada:
  - Em Python: somente `decimal.Decimal` para calculos monetarios.
  - No SQLite/banco: inteiro em centavos (`*_cents`) — nunca float.
  - Na planilha ODS/XLSX: celulas numericas em unidades monetarias com 2 casas;
    a conversao unidades<->centavos usa Decimal e ROUND_HALF_UP.
  - Formatação visual nunca altera o valor armazenado.
"""

from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
ZERO = Decimal("0")


def to_decimal(value) -> Decimal:
    """Converte int/str/Decimal para Decimal sem passar por float."""
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool):
        raise TypeError("bool nao eh valor monetario")
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, str):
        return Decimal(value.strip().replace(".", "").replace(",", ".")
                        if "," in value and "." in value else value.strip().replace(",", "."))
    raise TypeError(f"Tipo monetario nao suportado: {type(value).__name__}")


def from_cents(cents: int) -> Decimal:
    return (Decimal(int(cents)) / Decimal(100)).quantize(CENT)


def to_cents(amount) -> int:
    d = to_decimal(amount)
    return int((d * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def q2(value) -> Decimal:
    """Quantiza para 2 casas (unidade monetaria)."""
    return to_decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def pct_of(amount_cents: int, pct) -> int:
    """Percentual de um valor em centavos, arredondado HALF_UP para centavos."""
    result = (Decimal(int(amount_cents)) * to_decimal(pct) / Decimal(100))
    return int(result.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def split_installments(total_cents: int, n: int) -> list[int]:
    """Divide em n parcelas; o resto vai para a ultima parcela."""
    if n < 1:
        raise ValueError("numero de parcelas deve ser >= 1")
    base = int(total_cents) // n
    parts = [base] * n
    parts[-1] = int(total_cents) - base * (n - 1)
    return parts
