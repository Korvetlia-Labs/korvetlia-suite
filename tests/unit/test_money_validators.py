from decimal import Decimal

import pytest

from app.application.validators import (
    neutralize_formula_injection,
    validate_cnpj,
    validate_cpf,
    validate_email,
)
from app.domain.errors import KorvetliaError
from app.domain.money import from_cents, split_installments, to_cents


def test_to_cents_half_up():
    assert to_cents("10.005") == 1001  # HALF_UP
    assert to_cents(Decimal("0.01")) == 1
    assert to_cents("1.234,56".replace(".", "").replace(",", ".")) == 123456


def test_from_cents_roundtrip():
    assert from_cents(123456) == Decimal("1234.56")
    assert to_cents(from_cents(7)) == 7


def test_split_installments_remainder_last():
    parts = split_installments(10000, 3)
    assert parts == [3333, 3333, 3334]
    assert sum(parts) == 10000


def test_cpf_cnpj_valid_and_invalid():
    assert validate_cpf("529.982.247-25")
    assert not validate_cpf("529.982.247-24")
    assert validate_cnpj("11.222.333/0001-81")
    assert not validate_cnpj("11.222.333/0001-82")
    assert not validate_cpf("111.111.111-11")


def test_email():
    assert validate_email("a@b.com")
    assert not validate_email("a@b")


def test_formula_injection_neutralized():
    assert neutralize_formula_injection("=SUM(A1:A9)").startswith("'=")
    assert neutralize_formula_injection("@cmd").startswith("'@")
    assert neutralize_formula_injection("texto normal") == "texto normal"


def test_enum_enforced_by_database(db):
    with pytest.raises(KorvetliaError) as exc:
        db.insert("CLIENTES", {"nome": "X", "tipo_pessoa": "FISICA", "status": "INVALIDO"})
    assert exc.value.code == "VAL-FMT-001"


def test_required_field(db):
    with pytest.raises(KorvetliaError) as exc:
        db.insert("CLIENTES", {"tipo_pessoa": "FISICA"})
    assert exc.value.code == "VAL-REQ-001"


def test_fk_enforced(db):
    with pytest.raises(KorvetliaError) as exc:
        db.insert("CONTATOS", {"cliente_id": "nao-existe", "nome": "Y"})
    assert exc.value.code == "DB-REL-001"
