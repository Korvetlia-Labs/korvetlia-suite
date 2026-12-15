"""Validadores (secao 21): documentos BR, formatos e anti formula-injection.

O pacote Brasil (secao 16) concentra CPF/CNPJ/CEP/telefone BR. Outros
`Country Packs` podem registrar validadores adicionais por pais.
"""

import re

from app.domain.errors import KorvetliaError

INJECTION_LEAD = ("=", "+", "-", "@", "\t", "\r")


def neutralize_formula_injection(value):
    """Neutraliza texto que, em CSV/planilha, seria interpretado como formula."""
    if isinstance(value, str) and value[:1] in INJECTION_LEAD:
        return "'" + value
    return value


def assert_no_injection(value, field=""):
    if isinstance(value, str) and value[:1] in INJECTION_LEAD:
        raise KorvetliaError("VAL-INJ-001", f"Campo '{field}' inicia com caractere de formula.",
                             {"campo": field})


def _digits(s):
    return re.sub(r"\D", "", s or "")


def validate_cpf(cpf: str) -> bool:
    d = _digits(cpf)
    if len(d) != 11 or len(set(d)) == 1:
        return False
    for pos in (9, 10):
        total = sum(int(d[i]) * (pos + 1 - i) for i in range(pos))
        dig = (total * 10) % 11
        if dig == 10:
            dig = 0
        if int(d[pos]) != dig:
            return False
    return True


def validate_cnpj(cnpj: str) -> bool:
    d = _digits(cnpj)
    if len(d) != 14 or len(set(d)) == 1:
        return False
    def check(nums, weights):
        total = sum(int(a) * b for a, b in zip(nums, weights)) % 11
        return 0 if total < 2 else 11 - total
    if int(d[12]) != check(d[:12], [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]):
        return False
    return int(d[13]) == check(d[:13], [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])


def validate_document_br(doc: str, tipo_pessoa: str = "") -> bool:
    if tipo_pessoa == "FISICA":
        return validate_cpf(doc)
    if tipo_pessoa == "JURIDICA":
        return validate_cnpj(doc)
    return validate_cpf(doc) or validate_cnpj(doc)


def validate_cep(cep: str) -> bool:
    return bool(re.fullmatch(r"\d{5}-?\d{3}", (cep or "").strip()))


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email or ""))


def validate_phone_br(phone: str) -> bool:
    d = _digits(phone)
    return len(d) in (10, 11) and d[:2].isdigit()


UF_BR = {"AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT",
         "PA", "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO"}


def validate_field(field_name: str, type_: str, value, record: dict | None = None):
    """Valida um campo conforme seu tipo canonico. Retorna valor normalizado."""
    if value is None or value == "":
        return value
    if type_ in ("text", "longtext", "code"):
        assert_no_injection(value, field_name)
        return value
    if type_ == "email":
        if not validate_email(str(value)):
            raise KorvetliaError("VAL-FMT-001", f"E-mail invalido: {value}", {"campo": field_name})
        return str(value).strip().lower()
    if type_ == "phone":
        if not validate_phone_br(str(value)):
            raise KorvetliaError("VAL-FMT-001", f"Telefone invalido: {value}", {"campo": field_name})
        return _digits(str(value))
    if type_ == "url":
        v = str(value).strip()
        if not re.match(r"^https?://", v):
            raise KorvetliaError("VAL-FMT-001", f"URL invalida: {value}", {"campo": field_name})
        return v
    if type_ == "bool":
        if isinstance(value, bool):
            return value
        if str(value).upper() in ("SIM", "TRUE", "1", "S"):
            return True
        if str(value).upper() in ("NAO", "NÃO", "FALSE", "0", "N"):
            return False
        raise KorvetliaError("VAL-FMT-001", f"Valor booleano invalido: {value}", {"campo": field_name})
    return value
