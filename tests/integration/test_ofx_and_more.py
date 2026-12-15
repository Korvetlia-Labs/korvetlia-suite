"""OFX/XML, emprestimos, deduplicacao, favoritos e migracao de schema."""

import sqlite3

import pytest

from app.domain.errors import KorvetliaError
from app.infrastructure.ofx import parse_ofx

OFX_OK = """OFXHEADER:100
DATA:OFXSGML
VERSION:102
SOURCE:TEST

<OFX><BANKMSGSRSV1><STMTRS><CURDEF>BRL
<BANKACCTFROM><ACCTID>12345<ACCTTYPE>CHECKING</BANKACCTFROM>
<BANKTRANLIST><DTSTART>20261201<DTEND>20261231
<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20261205<AMOUNT>-150.25<FITID>FT001<NAME>Fornecedor Demo</STMTTRN>
<STMTTRN><TRNTYPE>CREDIT<DTPOSTED>20261210<AMOUNT>1000.00<FITID>FT002<NAME>Cliente Demo</STMTTRN>
</BANKTRANLIST></STMTRS></BANKMSGSRSV1></OFX>
"""


def test_parse_ofx_valid(tmp_path):
    f = tmp_path / "extrato.ofx"
    f.write_text(OFX_OK, encoding="utf-8")
    txs = parse_ofx(f)
    assert len(txs) == 2
    assert txs[0]["valor_cents"] == -15025
    assert txs[0]["data"] == "2026-12-05"
    assert txs[1]["valor_cents"] == 100000


def test_parse_ofx_invalid(tmp_path):
    f = tmp_path / "ruim.ofx"
    f.write_text("isto nao eh ofx", encoding="utf-8")
    with pytest.raises(KorvetliaError) as exc:
        parse_ofx(f)
    assert exc.value.code == "IMP-OFX-001"


def test_import_ofx_preview_and_apply(service, tmp_path):
    db = service.db
    cta = db.insert("CONTAS_FINANCEIRAS", {"nome": "Conta OFX", "tipo": "CONTA_CORRENTE",
                                           "saldo_inicial_cents": 0})
    f = tmp_path / "extrato.ofx"
    f.write_text(OFX_OK, encoding="utf-8")
    prev = service.import_ofx(f, account_id=cta["id"])
    assert prev["lidos"] == 2 and prev["aplicados"] == 0
    assert db.count("TITULOS_FINANCEIROS") == 0  # previa nao grava
    rel = service.import_ofx(f, account_id=cta["id"], apply=True)
    assert rel["aplicados"] == 2
    assert db.count("TITULOS_FINANCEIROS") == 2
    assert db.count("LIQUIDACOES_FINANCEIRAS") == 2
    # credito 1000,00 - debito 150,25 = saldo 849,75
    assert service.account_balance_cents(cta["id"]) == 84975


def test_register_loan_parcels_sum(service):
    titulos = service.register_loan(
        principal_cents=10000, parcelas=3, primeira_data_vencimento="2027-01-10",
        descricao="Emprestimo teste")
    assert [t["valor_total_cents"] for t in titulos] == [3333, 3333, 3334]
    assert sum(t["valor_total_cents"] for t in titulos) == 10000
    assert all(t["tipo"] == "PAGAR" for t in titulos)


def test_find_duplicates_assisted(service):
    db = service.db
    db.insert("CLIENTES", {"nome": "Dup A", "tipo_pessoa": "FISICA",
                           "documento": "529.982.247-25", "email": "dup@demo.example"})
    db.insert("CLIENTES", {"nome": "Dup B", "tipo_pessoa": "FISICA",
                           "documento": "52998224725"})
    db.insert("CLIENTES", {"nome": "Unico", "tipo_pessoa": "FISICA",
                           "email": "unico@demo.example"})
    dup = service.find_duplicates()
    assert len(dup["documento"]) == 1
    assert len(dup["documento"][0]["clientes"]) == 2
    assert dup["email"] == []


def test_toggle_template_favorite(service):
    db = service.db
    tpl = db.insert("TEMPLATES", {"nome": "Tpl Fav", "categoria": "Geral"})
    assert tpl.get("favorito") in (False, None)
    ligado = service.toggle_template_favorite(tpl["id"])
    assert ligado["favorito"] is True
    assert service.toggle_template_favorite(tpl["id"])["favorito"] is False


def test_schema_migration_adds_columns_preserving_data(tmp_path):
    """Banco 'antigo' (subconjunto de colunas) abre na versao nova sem perder dados."""
    from app.infrastructure.database import Database
    path = tmp_path / "old.db"
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE _meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    conn.execute("INSERT INTO _meta VALUES ('schema_version', '0.9.0')")
    conn.execute("CREATE TABLE CLIENTES (id TEXT PRIMARY KEY, codigo TEXT UNIQUE, "
                 "nome TEXT NOT NULL, created_at TEXT, updated_at TEXT, arquivado INTEGER)")
    conn.execute("INSERT INTO CLIENTES VALUES ('id-antigo','CLI-000001','Cliente Antigo',"
                 "'2026-01-01T00:00:00','2026-01-01T00:00:00',0)")
    conn.commit(); conn.close()
    db = Database(path)
    cols = {r[1] for r in db.conn.execute("PRAGMA table_info(CLIENTES)")}
    assert {"email", "telefone", "documento"} <= cols  # colunas novas adicionadas
    antigo = db.get("CLIENTES", "id-antigo")
    assert antigo["nome"] == "Cliente Antigo"  # dado preservado
    assert db.schema_version() == "1.0.0"
    db.close()
