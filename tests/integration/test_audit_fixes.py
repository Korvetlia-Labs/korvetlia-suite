"""Testes da auditoria de aceite 0.1.0 (lacunas corrigidas nesta etapa)."""

import json
import threading
import urllib.error
import urllib.request
import zipfile

import pytest

from app.domain.errors import KorvetliaError


def _basic(service):
    db = service.db
    cli = db.insert("CLIENTES", {"nome": "Cliente Auditoria", "tipo_pessoa": "FISICA"})
    cta = db.insert("CONTAS_FINANCEIRAS", {"nome": "Conta Aud", "tipo": "CONTA_CORRENTE",
                                           "saldo_inicial_cents": 0})
    cat_r = db.insert("CATEGORIAS_FINANCEIRAS", {"nome": "Receitas Aud", "tipo": "RECEITA"})
    cat_d = db.insert("CATEGORIAS_FINANCEIRAS", {"nome": "Despesas Aud", "tipo": "DESPESA"})
    return cli, cta, cat_r, cat_d


def test_bool_string_normalized(db):
    """Regressao: 'NAO' importado da planilha nao pode virar verdadeiro."""
    rec = db.insert("PRODUTOS", {"nome": "P bool", "numero_serie_aplicavel": "NAO"})
    assert rec["numero_serie_aplicavel"] is False
    rec2 = db.insert("PRODUTOS", {"nome": "P bool2", "numero_serie_aplicavel": "SIM"})
    assert rec2["numero_serie_aplicavel"] is True


def test_dre_competencia_separada_caixa(service):
    db = service.db
    cli, cta, cat_r, cat_d = _basic(service)
    db.insert("TITULOS_FINANCEIROS",
              {"tipo": "RECEBER", "descricao": "R1", "cliente_id": cli["id"],
               "categoria_id": cat_r["id"], "valor_total_cents": 100000,
               "valor_liquido_cents": 100000, "data_vencimento": "2027-02-01",
               "data_competencia": "2026-12-10", "data_emissao": "2026-12-10",
               "status": "ABERTO"})
    db.insert("TITULOS_FINANCEIROS",
              {"tipo": "PAGAR", "descricao": "D1", "categoria_id": cat_d["id"],
               "valor_total_cents": 40000, "valor_liquido_cents": 40000,
               "data_vencimento": "2027-01-15", "data_competencia": "2026-12-12",
               "data_emissao": "2026-11-30", "status": "ABERTO"})
    dre = service.dre_gerencial("2026-12-01", "2026-12-31")
    assert dre["receita_cents"] == 100000
    assert dre["despesas_cents"] == 40000  # por competencia (12-12), nao emissao (11-30)
    assert dre["resultado_cents"] == 60000
    assert dre["margem_pct"] == "60.00"


def test_inadimplencia(service):
    db = service.db
    cli, cta, cat_r, cat_d = _basic(service)
    db.insert("TITULOS_FINANCEIROS",
              {"tipo": "RECEBER", "descricao": "Vencido", "cliente_id": cli["id"],
               "valor_total_cents": 50000, "valor_liquido_cents": 50000,
               "data_vencimento": "2026-11-01", "data_emissao": "2026-10-01",
               "status": "ABERTO"})
    db.insert("TITULOS_FINANCEIROS",
              {"tipo": "RECEBER", "descricao": "Em dia", "cliente_id": cli["id"],
               "valor_total_cents": 50000, "valor_liquido_cents": 50000,
               "data_vencimento": "2027-06-01", "data_emissao": "2026-12-01",
               "status": "ABERTO"})
    inad = service.inadimplencia("2026-12-15")
    assert inad["a_receber_vencido_cents"] == 50000
    assert inad["titulos_receber_vencidos"] == 1
    assert inad["taxa_inadimplencia_pct"] == "50.00"


def test_orcamento_vs_realizado(service):
    db = service.db
    cli, cta, cat_r, cat_d = _basic(service)
    db.insert("ORCAMENTO_FINANCEIRO",
              {"categoria_id": cat_d["id"], "ano": 2026, "mes": 12,
               "valor_planejado_cents": 10000})
    db.insert("TITULOS_FINANCEIROS",
              {"tipo": "PAGAR", "descricao": "Real", "categoria_id": cat_d["id"],
               "valor_total_cents": 7000, "valor_liquido_cents": 7000,
               "data_vencimento": "2026-12-20", "data_competencia": "2026-12-05",
               "status": "ABERTO"})
    out = service.orcamento_vs_realizado(2026, 12)
    assert out[0]["planejado_cents"] == 10000
    assert out[0]["realizado_cents"] == 7000
    assert out[0]["desvio_cents"] == -3000


def test_custo_medio_e_curva_abc(service):
    db = service.db
    p1 = db.insert("PRODUTOS", {"nome": "ABC A", "preco_venda_cents": 10000})
    p2 = db.insert("PRODUTOS", {"nome": "ABC B", "preco_venda_cents": 1000})
    service.register_stock_movement(p1["id"], "ENTRADA", "10", custo_unitario_cents=1000)
    service.register_stock_movement(p1["id"], "ENTRADA", "10", custo_unitario_cents=2000)
    assert service.stock_average_cost_cents(p1["id"]) == 1500
    service.register_stock_movement(p1["id"], "SAIDA", "9", custo_unitario_cents=1500)
    service.register_stock_movement(p2["id"], "ENTRADA", "5", custo_unitario_cents=100)
    # p2 precisa de saldo p/ sair
    service.register_stock_movement(p2["id"], "SAIDA", "1", custo_unitario_cents=100)
    abc = service.abc_curve()
    assert abc[0]["produto"] == "ABC A" and abc[0]["classe"] == "A"
    assert abc[0]["valor_saida_cents"] == 9 * 1500


def test_generate_document_snapshot(service):
    db = service.db
    modelo = db.insert("DOCUMENTOS_MODELOS",
                       {"nome": "Proposta Aud", "tipo": "PROPOSTA", "categoria": "Comercial",
                        "corpo_template": "Ola {{cliente}}, valor {{valor}}"})
    cli, cta, cat_r, cat_d = _basic(service)
    doc = service.generate_document(modelo["id"], {"cliente": "Fulano", "valor": "R$ 100"},
                                    cliente_id=cli["id"], titulo="Proposta 1")
    assert doc["conteudo_snapshot"] == "Ola Fulano, valor R$ 100"
    assert doc["status"] == "FINALIZADO"
    # snapshot nao muda executando de novo com outras variaveis (novo registro)
    doc2 = service.generate_document(modelo["id"], {"cliente": "Outro", "valor": "R$ 200"})
    assert doc["conteudo_snapshot"] != doc2["conteudo_snapshot"]


def test_form_response_validation_and_review(service):
    db = service.db
    frm = db.insert("FORMULARIOS_MODELOS", {"nome": "Solicitacao Aud", "categoria": "COMERCIAL"})
    db.insert("FORMULARIOS_CAMPOS",
              {"formulario_id": frm["id"], "nome_campo": "nome", "rotulo": "Nome",
               "tipo": "TEXTO_CURTO", "obrigatorio": True})
    with pytest.raises(KorvetliaError) as exc:
        service.submit_form_response(frm["id"], {})
    assert exc.value.code == "VAL-REQ-001"
    resp = service.submit_form_response(frm["id"], {"nome": "Fulano"})
    assert resp["revisado"] is False
    assert service.review_form_response(resp["id"])["revisado"] is True


def test_kit_component_ops_and_template_duplicate(service):
    db = service.db
    kit = db.insert("KITS", {"nome": "Kit Aud", "categoria": "SERVICOS"})
    c1 = service.add_kit_component(kit["id"], "CHECKLIST", "Passo 1")
    c2 = service.add_kit_component(kit["id"], "PLANO_ACAO", "5W2H")
    assert c2["ordem"] == c1["ordem"] + 1
    service.reorder_kit_components(kit["id"], [c2["id"], c1["id"]])
    comps = db.list("KIT_COMPONENTES", filters={"kit_id": kit["id"]}, order_by="ordem")
    assert [c["id"] for c in comps] == [c2["id"], c1["id"]]
    service.remove_kit_component(c1["id"])
    assert db.get("KIT_COMPONENTES", c1["id"])["arquivado"] is True

    tpl = db.insert("TEMPLATES", {"nome": "Tpl Aud", "categoria": "Geral"})
    db.insert("TEMPLATE_CAMPOS",
              {"template_id": tpl["id"], "nome_campo": "x", "rotulo": "X",
               "tipo": "TEXTO_CURTO"})
    copia = service.duplicate_template(tpl["id"], "Tpl Aud Copia")
    assert copia["codigo"] != tpl["codigo"]
    assert db.count("TEMPLATE_CAMPOS") == 2
    versao = service.create_template_version(tpl["id"], "1.1.0", "ajuste")
    assert "Tpl Aud" in versao["snapshot_json"]


def test_search_global(service):
    db = service.db
    _basic(service)
    db.insert("PRODUTOS", {"nome": "Produto Buscavel XYZ"})
    res = service.search_global("buscavel")
    assert res and res[0]["entity"] == "PRODUTOS"
    assert service.search_global("") == []


def test_apply_import_conflicts_and_invalid(service):
    db = service.db
    cli, cta, cat_r, cat_d = _basic(service)
    data = {"CLIENTES": [
        {"id": cli["id"], "nome": "Duplicado", "tipo_pessoa": "FISICA"},  # duplicado
        {"nome": "Novo Importado", "tipo_pessoa": "FISICA"},               # ok
        {"tipo_pessoa": "FISICA"},                                          # sem nome -> rejeita
        {"nome": "FK Quebrada", "indicado_por_id": "nao-existe"},          # FK -> rejeita
    ]}
    # CLIENTES sem tipo_pessoa? tem; "FK quebrada" tem tipo ausente -> default nao cobre required
    data["CLIENTES"][3]["tipo_pessoa"] = "FISICA"
    rel = service.apply_import(data)
    assert rel["CLIENTES"]["inseridos"] == 1
    assert rel["CLIENTES"]["rejeitados"] == 3
    assert db.get("CLIENTES", cli["id"])["nome"] == "Cliente Auditoria"  # nao sobrescrito
    rel2 = service.apply_import({"CLIENTES": [
        {"id": cli["id"], "nome": "Atualizado", "tipo_pessoa": "FISICA"}]},
        update_existing=True)
    assert rel2["CLIENTES"]["atualizados"] == 1
    assert db.get("CLIENTES", cli["id"])["nome"] == "Atualizado"


def test_backup_tamper_detected(db, tmp_path):
    db.insert("CLIENTES", {"nome": "Tamper", "tipo_pessoa": "FISICA"})
    zpath = tmp_path / "b.zip"
    db.backup_zip(zpath)
    # corrompe o korvetlia.db dentro do ZIP
    raw = {}
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            raw[n] = z.read(n)
    raw["korvetlia.db"] = raw["korvetlia.db"][:100] + b"XXXX" + raw["korvetlia.db"][104:]
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad, "w") as z:
        for n, b in raw.items():
            z.writestr(n, b)
    from app.infrastructure.database import Database
    with pytest.raises(KorvetliaError) as exc:
        Database.restore_from_zip(bad, tmp_path / "r")
    assert exc.value.code == "IMP-XLSX-001"


def test_rest_token_and_loopback_only(service):
    from app.infrastructure.rest_local import serve_local
    srv = serve_local(service, port=18767, token="segredo-teste")
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen("http://127.0.0.1:18767/health", timeout=5)
        assert exc.value.code == 401
        req = urllib.request.Request("http://127.0.0.1:18767/health",
                                     headers={"X-Korvetlia-Token": "segredo-teste"})
        body = json.loads(urllib.request.urlopen(req, timeout=5).read().decode())
        assert body["status"] == "ok"
    finally:
        srv.shutdown()
    with pytest.raises(ValueError):
        serve_local(service, host="0.0.0.0", port=18768)
    # Sem token informado a API gera um token aleatorio e continua exigindo auth.
    srv2 = serve_local(service, port=18769)
    assert srv2.auth_token
    threading.Thread(target=srv2.serve_forever, daemon=True).start()
    try:
        with pytest.raises(urllib.error.HTTPError) as exc2:
            urllib.request.urlopen("http://127.0.0.1:18769/health", timeout=5)
        assert exc2.value.code == 401
    finally:
        srv2.shutdown()


def test_openapi_matches_rest_routes():
    from pathlib import Path
    spec = json.loads((Path(__file__).resolve().parents[2] / "docs" / "api"
                       / "openapi.json").read_text(encoding="utf-8"))
    assert set(spec["paths"]) == {"/health", "/dashboard", "/entities/{entity}"}
    assert spec["info"]["version"] == "0.2.0"


def test_catalogs_expanded_counts(db):
    from app.infrastructure.catalogs import seed_catalogs
    seed_catalogs(db)
    assert db.count("TEMPLATES") == 30
    assert db.count("KITS") == 12
    tipos = {c["tipo"] for c in db.list("KIT_COMPONENTES", limit=100000)}
    assert "PLANO_ACAO" in tipos
    segmentos = {t["segmento"] for t in db.list("TEMPLATES", limit=100000)}
    for seg in ("Beleza", "Oficinas", "Alimentacao", "E-commerce", "Educacao",
                "Eventos", "Transporte", "Locadoras", "Infoprodutores"):
        assert seg in segmentos, seg
