"""Validações brasileiras (CPF, CNPJ, CEP, telefone, e-mail) e gerador de fórmulas.

As fórmulas de planilha aceitam apenas dígitos (11 para CPF, 14 para CNPJ) para
máxima compatibilidade entre Excel e LibreOffice, sem macros. O importador
Python normaliza documentos formatados antes da validação.
"""
from __future__ import annotations

import re


def only_digits(value: str | None) -> str:
    return re.sub(r"\D", "", value or "")


def cpf_valido(value: str) -> bool:
    d = only_digits(value)
    if len(d) != 11 or len(set(d)) == 1:
        return False
    for pos in (9, 10):
        soma = sum(int(d[i]) * (pos + 1 - i) for i in range(pos))
        dv = (soma * 10) % 11
        if dv == 10:
            dv = 0
        if dv != int(d[pos]):
            return False
    return True


def cnpj_valido(value: str) -> bool:
    d = only_digits(value)
    if len(d) != 14 or len(set(d)) == 1:
        return False
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos2 = [6] + pesos1
    for pesos, pos in ((pesos1, 12), (pesos2, 13)):
        soma = sum(int(d[i]) * pesos[i] for i in range(pos))
        resto = soma % 11
        dv = 0 if resto < 2 else 11 - resto
        if dv != int(d[pos]):
            return False
    return True


def documento_valido(value: str) -> bool:
    d = only_digits(value)
    if len(d) == 11:
        return cpf_valido(d)
    if len(d) == 14:
        return cnpj_valido(d)
    return False


def formatar_documento(value: str) -> str:
    d = only_digits(value)
    if len(d) == 11:
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"
    if len(d) == 14:
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"
    return value or ""


def cep_valido(value: str) -> bool:
    d = only_digits(value)
    return len(d) == 8


def formatar_cep(value: str) -> str:
    d = only_digits(value)
    return f"{d[:5]}-{d[5:]}" if len(d) == 8 else (value or "")


def telefone_valido(value: str) -> bool:
    d = only_digits(value)
    return len(d) in (10, 11)


def email_valido(value: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value or ""))


# ---------------------------------------------------------------------------
# Fórmulas Excel/LibreOffice (sem macros) para CPF/CNPJ
# ---------------------------------------------------------------------------
def _cpf_formula(doc_ref: str) -> str:
    d = doc_ref
    s1 = "+".join(f"MID({d},{i},1)*{11 - i}" for i in range(1, 10))
    s2 = "+".join(f"MID({d},{i},1)*{12 - i}" for i in range(1, 11))
    inner = (
        f'IF({d}=REPT(LEFT({d},1),11),"Inválido",'
        f'IF(AND(IF(MOD({s1},11)<2,0,11-MOD({s1},11))=MID({d},10,1)*1,'
        f'IF(MOD({s2},11)<2,0,11-MOD({s2},11))=MID({d},11,1)*1),"Válido","Inválido"))'
    )
    return inner


def _cnpj_formula(doc_ref: str) -> str:
    d = doc_ref
    w1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    w2 = [6] + w1
    s1 = "+".join(f"MID({d},{i + 1},1)*{w}" for i, w in enumerate(w1))
    s2 = "+".join(f"MID({d},{i + 1},1)*{w}" for i, w in enumerate(w2))
    inner = (
        f'IF({d}=REPT(LEFT({d},1),14),"Inválido",'
        f'IF(AND(IF(MOD({s1},11)<2,0,11-MOD({s1},11))=MID({d},13,1)*1,'
        f'IF(MOD({s2},11)<2,0,11-MOD({s2},11))=MID({d},14,1)*1),"Válido","Inválido"))'
    )
    return inner


def doc_valido_formula(doc_ref: str) -> str:
    """Fórmula que retorna Válido / Inválido / vazio.

    ``doc_ref`` é a referência da célula do documento na mesma linha, por
    exemplo ``{c:DOCUMENTO}{r}`` (resolvido pelo Layout antes de chamar).
    """
    cpf = _cpf_formula(doc_ref)
    cnpj = _cnpj_formula(doc_ref)
    return (
        f'=IF({doc_ref}="","",IFERROR(IF(LEN({doc_ref})=11,{cpf},'
        f'IF(LEN({doc_ref})=14,{cnpj},"Inválido")),"Inválido"))'
    )


def cep_valido_formula(cep_ref: str) -> str:
    d = cep_ref
    return (
        f'=IF({d}="","",IF(AND(ISNUMBER({d}*1),OR(LEN({d})=8,LEN({d})=9)),'
        f'IF(LEN(SUBSTITUTE({d},"-",""))=8,"Válido","Inválido"),"Inválido"))'
    )


def doc_ok_cf() -> str:
    """Condição CF para célula de documento/validação com valor 'Inválido'."""
    return '{v}="Inválido"'
