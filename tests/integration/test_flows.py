from decimal import Decimal

import pytest

from app.domain.errors import KorvetliaError


def _seed_basic(service):
    db = service.db
    cli = db.insert("CLIENTES", {"nome": "Cliente Fluxo", "tipo_pessoa": "FISICA",
                                 "email": "c@demo.example"})
    con = db.insert("CONTATOS", {"cliente_id": cli["id"], "nome": "Contato Fluxo"})
    eq = db.insert("EQUIPE", {"nome": "Vendedor Fluxo", "cargo": "Vendedor"})
    db.insert("REGRAS_COMISSAO", {"nome": "5%", "tipo": "PERCENTUAL_VENDA",
                                  "valor_pct": "5", "equipe_id": eq["id"]})
    pro = db.insert("PRODUTOS", {"nome": "Prod Fluxo", "preco_venda_cents": 5000,
                                 "custo_unitario_cents": 2000, "estoque_minimo": "1"})
    ser = db.insert("SERVICOS", {"nome": "Serv Fluxo", "preco_venda_cents": 10000})
    cta = db.insert("CONTAS_FINANCEIRAS", {"nome": "Conta Fluxo", "tipo": "CONTA_CORRENTE",
                                           "saldo_inicial_cents": 0})
    return cli, con, eq, pro, ser, cta


def test_commercial_flow_complete(service):
    """Secao 25.3: cliente -> lead -> oportunidade -> orcamento -> venda -> titulo -> baixa -> comissao -> dashboard."""
    db = service.db
    cli, con, eq, pro, ser, cta = _seed_basic(service)
    lead = db.insert("LEADS", {"nome": "Lead Fluxo", "email": "l@demo.example"})
    opp = db.insert("OPORTUNIDADES", {"titulo": "Opp", "cliente_id": cli["id"],
                                      "etapa": "NEGOCIACAO",
                                      "valor_estimado_cents": 100000,
                                      "probabilidade_pct": "50"})
    db.insert("INTERACOES", {"tipo": "REUNIAO", "cliente_id": cli["id"],
                             "oportunidade_id": opp["id"],
                             "data_hora": "2026-12-15T10:00:00",
                             "resumo": "Reuniao ok"})
    orc = db.insert("ORCAMENTOS", {"cliente_id": cli["id"], "vendedor_id": eq["id"],
                                   "data_emissao": "2026-12-15", "status": "APROVADO"})
    db.insert("ITENS_ORCAMENTO",
              {"orcamento_id": orc["id"], "produto_id": pro["id"],
               "descricao_snapshot": "Prod Fluxo", "quantidade": "2",
               "preco_unitario_cents": 5000, "custo_unitario_cents": 2000})
    service.register_stock_movement(pro["id"], "ENTRADA", "5",
                                    custo_unitario_cents=2000)
    ven = service.convert_quote_to_sale(orc["id"])
    assert ven["codigo"].startswith("VEN-")
    assert db.get("ORCAMENTOS", orc["id"])["status"] == "CONVERTIDO"
    fin = service.finalize_sale(ven["id"])
    assert fin["status"] == "FATURADA"
    assert service.stock_balance(pro["id"]) == Decimal(3)
    assert db.count("COMISSOES") == 1
    titles = service.create_receivable_for_sale(ven["id"], installments=2,
                                                due_date="2027-01-15")
    assert [t["valor_total_cents"] for t in titles] == [5000, 5000]
    service.settle_title(titles[0]["id"], 5000, account_id=cta["id"])
    assert db.get("TITULOS_FINANCEIROS", titles[0]["id"])["status"] == "QUITADO"
    dash = service.dashboard()
    assert dash["faturamento_cents"] == 10000
    assert dash["clientes_total"] >= 1


def test_partial_settlement_and_overpay_rejected(service):
    db = service.db
    cli, con, eq, pro, ser, cta = _seed_basic(service)
    t = db.insert("TITULOS_FINANCEIROS",
                  {"tipo": "RECEBER", "descricao": "Teste", "cliente_id": cli["id"],
                   "valor_total_cents": 10000, "valor_liquido_cents": 10000,
                   "data_vencimento": "2027-01-01", "status": "ABERTO"})
    service.settle_title(t["id"], 4000, account_id=cta["id"])
    assert db.get("TITULOS_FINANCEIROS", t["id"])["status"] == "PARCIAL"
    with pytest.raises(KorvetliaError) as exc:
        service.settle_title(t["id"], 7000, account_id=cta["id"])
    assert exc.value.code == "FIN-PAG-001"


def test_transfer_not_revenue_and_account_balance(service):
    db = service.db
    cli, con, eq, pro, ser, cta = _seed_basic(service)
    cta2 = db.insert("CONTAS_FINANCEIRAS", {"nome": "Caixa", "tipo": "CAIXA",
                                            "saldo_inicial_cents": 10000})
    tr = service.transfer_accounts(cta["id"], cta2["id"], 3000, "2026-12-15")
    assert tr["efeito_resultado"] is False
    assert service.account_balance_cents(cta2["id"]) == 13000
    with pytest.raises(KorvetliaError):
        service.transfer_accounts(cta["id"], cta["id"], 100, "2026-12-15")


def test_stock_flow_and_negative_blocked(service):
    db = service.db
    cli, con, eq, pro, ser, cta = _seed_basic(service)
    service.register_stock_movement(pro["id"], "ENTRADA", "10", custo_unitario_cents=100)
    with pytest.raises(KorvetliaError) as exc:
        service.register_stock_movement(pro["id"], "SAIDA", "99")
    assert exc.value.code == "EST-SAL-001"
    assert service.stock_balance(pro["id"]) == Decimal(10)
    assert service.low_stock_products() == []  # saldo 10 > minimo 1
    service.register_stock_movement(pro["id"], "SAIDA", "10")
    assert len(service.low_stock_products()) == 1  # saldo 0 <= minimo 1


def test_purchase_partial_receipt(service):
    db = service.db
    cli, con, eq, pro, ser, cta = _seed_basic(service)
    forn = db.insert("FORNECEDORES", {"nome": "Forn Fluxo"})
    comp = db.insert("COMPRAS", {"fornecedor_id": forn["id"], "data": "2026-12-15",
                                 "status": "PEDIDO"})
    item = db.insert("ITENS_COMPRA", {"compra_id": comp["id"], "produto_id": pro["id"],
                                      "quantidade_pedida": "10",
                                      "quantidade_recebida": "0",
                                      "custo_unitario_cents": 2000})
    service.receive_purchase_item(item["id"], "4")
    assert db.get("COMPRAS", comp["id"])["status"] == "RECEBIDA_PARCIAL"
    service.receive_purchase_item(item["id"], "6")
    assert db.get("COMPRAS", comp["id"])["status"] == "RECEBIDA"
    assert service.stock_balance(pro["id"]) == Decimal(10)


def test_backup_restore_roundtrip(db, service, tmp_path):
    db.insert("CLIENTES", {"nome": "Backup Cliente", "tipo_pessoa": "FISICA"})
    zpath = tmp_path / "backup.zip"
    db.backup_zip(zpath)
    from app.infrastructure.database import Database
    restored = Database.restore_from_zip(zpath, tmp_path / "restored")
    assert restored.list("CLIENTES")[0]["nome"] == "Backup Cliente"
    assert restored.schema_version() == db.schema_version()
    restored.close()


def test_workbook_roundtrip(tmp_path, db, service):
    from app.infrastructure.workbook import build_workbook, import_workbook_xlsx
    _seed_basic(service)
    xlsx = tmp_path / "wb.xlsx"
    build_workbook(xlsx, rows_provider=lambda e: db.list(
        e, include_archived=True, limit=100000))
    data, report = import_workbook_xlsx(xlsx)
    assert report["erros"] == []
    assert len(data["CLIENTES"]) == 1
    assert data["CLIENTES"][0]["nome"] == "Cliente Fluxo"
    # escrita rejeita formula-injection (VAL-INJ-001)
    with pytest.raises(KorvetliaError) as exc:
        db.insert("CLIENTES", {"nome": "=HYPERLINK(\"x\")", "tipo_pessoa": "FISICA"})
    assert exc.value.code == "VAL-INJ-001"
    # leitura neutraliza injection vinda de arquivo externo nao confiavel
    from openpyxl import load_workbook
    wb = load_workbook(xlsx)
    ws = wb["CLIENTES"]
    ws.cell(row=2, column=3, value="=SUM(1+1)")
    wb.save(xlsx)
    data2, _ = import_workbook_xlsx(xlsx)
    nomes = [c["nome"] for c in data2["CLIENTES"] if c.get("nome")]
    assert any(n.startswith("'=SUM") for n in nomes)


def test_template_instance_and_kit_checklist(service):
    from app.infrastructure.catalogs import seed_catalogs
    db = service.db
    seed_catalogs(db)
    tpl = db.list("TEMPLATES", limit=1)[0]
    inst = service.instantiate_template(tpl["id"], "Inst teste")
    dados = db.list("TEMPLATE_INSTANCIA_DADOS",
                    filters={"instancia_id": inst["id"]})
    assert len(dados) >= 1
    chk = db.insert("CHECKLIST_MODELOS", {"nome": "Chk teste", "categoria": "SERVICOS"})
    db.insert("CHECKLIST_MODELO_ITENS", {"modelo_id": chk["id"], "titulo": "Item 1",
                                         "obrigatorio": True, "ordem": 1})
    exe = service.execute_checklist_model(chk["id"], "Exec teste")
    prog = service.checklist_progress(exe["id"])
    assert prog["total"] == 1 and prog["concluidos"] == 0
    item = db.list("CHECKLIST_EXECUCAO_ITENS",
                   filters={"execucao_id": exe["id"]})[0]
    db.update("CHECKLIST_EXECUCAO_ITENS", item["id"], {"status": "FEITO"})
    assert service.checklist_progress(exe["id"])["progresso_pct"] == "100"


def test_lead_conversion(service):
    db = service.db
    lead = db.insert("LEADS", {"nome": "Lead Conv", "email": "x@demo.example"})
    cli = service.convert_lead_to_client(lead["id"])
    assert cli["status"] == "NOVO"
    assert db.get("LEADS", lead["id"])["status"] == "CONVERTIDO"
