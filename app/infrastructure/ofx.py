"""Importacao de extratos OFX (secao 14.1) — parser tolerante OFX 1.x (SGML).

OFX 1.x nao eh XML estrito (tags sem fechamento); usamos extracao por regex
robusta. OFX 2.x (XML) tambem eh aceito porque as mesmas tags aparecem.
Valores monetarios em centavos via Decimal. Arquivo tratado como nao
confiavel: limites de tamanho e erros catalogados.
"""

import re
import zipfile
from decimal import Decimal
from pathlib import Path

from app.domain.errors import KorvetliaError
from app.domain.money import to_cents

MAX_OFX_BYTES = 20 * 1024 * 1024  # 20 MiB


def _decode(data: bytes) -> str:
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1", errors="replace")


def _tag(block: str, name: str) -> str:
    m = re.search(rf"<{name}>([^<\n\r]*)", block, re.IGNORECASE)
    return m.group(1).strip() if m else ""


def _parse_date(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) < 8:
        raise KorvetliaError("IMP-OFX-001", f"Data OFX invalida: {raw!r}")
    return f"{digits[0:4]}-{digits[4:6]}-{digits[6:8]}"


def parse_ofx(path: str | Path) -> list[dict]:
    """Retorna transacoes: {data, valor_cents, descricao, fitid, tipo}."""
    p = Path(path)
    if not p.exists():
        raise KorvetliaError("IMP-OFX-001", f"Arquivo OFX nao encontrado: {p}")
    if p.stat().st_size > MAX_OFX_BYTES:
        raise KorvetliaError("IMP-OFX-001", "Arquivo OFX maior que o limite (20 MiB).")
    text = _decode(p.read_bytes())
    upper = text.upper()
    if "<OFX" not in upper and "OFXHEADER" not in upper:
        raise KorvetliaError("IMP-OFX-001", "Arquivo nao parece OFX (cabecalho ausente).")
    blocks = re.split(r"<STMTTRN>", text, flags=re.IGNORECASE)[1:]
    out = []
    for block in blocks:
        amount_raw = _tag(block, "AMOUNT")
        if not amount_raw:
            continue
        amount = Decimal(amount_raw.replace(",", "."))
        name = _tag(block, "NAME") or _tag(block, "PAYEE")
        memo = _tag(block, "MEMO")
        fitid = _tag(block, "FITID")
        descricao = " ".join(x for x in (name, memo) if x).strip() or "Lancamento OFX"
        out.append({
            "data": _parse_date(_tag(block, "DTPOSTED")),
            "valor_cents": to_cents(str(amount)),
            "descricao": descricao[:200],
            "fitid": fitid,
            "tipo": _tag(block, "TRNTYPE").upper() or "OUTRO",
        })
    if not blocks and "STMTTRN" not in text.upper():
        # OFX valido sem lancamentos: lista vazia honesta (nao eh erro)
        return []
    return out


def parse_ofx_zip(path: str | Path) -> list[dict]:
    """Aceita .ofx.zip opcional contendo um unico extrato."""
    p = Path(path)
    if p.suffix.lower() != ".zip":
        return parse_ofx(p)
    with zipfile.ZipFile(p) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".ofx")]
        if len(names) != 1:
            raise KorvetliaError("IMP-OFX-001",
                                 "ZIP OFX deve conter exatamente um arquivo .ofx.")
        data = z.read(names[0])
    if len(data) > MAX_OFX_BYTES:
        raise KorvetliaError("IMP-OFX-001", "OFX dentro do ZIP excede 20 MiB.")
    tmp = p.with_suffix(".tmp.ofx")
    tmp.write_bytes(data)
    try:
        return parse_ofx(tmp)
    finally:
        tmp.unlink(missing_ok=True)
