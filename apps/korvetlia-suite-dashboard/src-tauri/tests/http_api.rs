//! Testes de roteamento da API (sem abrir socket): rota, status, JSON e downloads.

use korvetlia_dashboard::demo;
use korvetlia_dashboard::meta::Meta;
use korvetlia_dashboard::open_database;
use korvetlia_dashboard::server::{route, ApiResponse, AppState};
use serde_json::{json, Value};
use std::path::Path;
use std::sync::{Arc, Mutex};

fn make_state_with_limiter(
    dir: &Path,
    limiter: korvetlia_dashboard::server::RateLimiter,
) -> Arc<AppState> {
    let (conn, db_path) = open_database(dir).unwrap();
    Arc::new(AppState {
        meta: Meta::load(),
        db: Mutex::new(conn),
        db_path,
        data_dir: dir.to_path_buf(),
        started_at: "teste".into(),
        port: 0,
        api_token: "teste".into(),
        rate_limiter: limiter,
    })
}

fn make_state(dir: &Path) -> Arc<AppState> {
    let (conn, db_path) = open_database(dir).unwrap();
    Arc::new(AppState {
        meta: Meta::load(),
        db: Mutex::new(conn),
        db_path,
        data_dir: dir.to_path_buf(),
        started_at: "teste".into(),
        port: 0,
        api_token: "teste".into(),
        rate_limiter: korvetlia_dashboard::server::RateLimiter::default_local(),
    })
}

fn q(s: &str) -> Vec<(String, String)> {
    s.split('&')
        .filter(|p| !p.is_empty())
        .map(|p| match p.split_once('=') {
            Some((k, v)) => (k.to_string(), v.replace("%20", " ")),
            None => (p.to_string(), String::new()),
        })
        .collect()
}

fn call(
    state: &Arc<AppState>,
    method: &str,
    path: &str,
    query: &str,
    body: Option<Value>,
) -> ApiResponse {
    let bytes = body
        .map(|b| serde_json::to_vec(&b).unwrap())
        .unwrap_or_default();
    route(state, method, path, &q(query), &bytes).unwrap_or_else(ApiResponse::err)
}

#[test]
fn http_rate_limit_returns_429_and_retry_after() {
    use std::time::Duration;
    let dir = tempfile::tempdir().unwrap();
    let st = make_state_with_limiter(
        dir.path(),
        korvetlia_dashboard::server::RateLimiter::new(3, Duration::from_secs(30)),
    );
    let (port, _handle) = korvetlia_dashboard::server::spawn_server(st, "127.0.0.1:0").unwrap();
    let url = format!("http://127.0.0.1:{port}/api/health");
    for _ in 0..3 {
        let resp = ureq::get(&url).call().expect("3 primeiras devem passar");
        assert_eq!(resp.status(), 200);
    }
    let err = ureq::get(&url).call().expect_err("4ª deve ser limitada");
    match err {
        ureq::Error::Status(code, resp) => {
            assert_eq!(code, 429);
            let retry: u64 = resp
                .header("Retry-After")
                .expect("Retry-After presente")
                .parse()
                .unwrap();
            assert!((1..=30).contains(&retry));
            let body: Value = serde_json::from_str(&resp.into_string().unwrap()).unwrap();
            assert!(body["error"].as_str().unwrap().contains("Limite"));
        }
        other => panic!("esperado HTTP 429, obtido {other:?}"),
    }
}

fn json_of(resp: &ApiResponse) -> Value {
    serde_json::from_slice(&resp.body).unwrap_or_else(|_| {
        panic!(
            "resposta não é JSON: {}",
            String::from_utf8_lossy(&resp.body)
        )
    })
}

#[test]
fn api_routes_end_to_end() {
    let dir = tempfile::tempdir().unwrap();
    let st = make_state(dir.path());

    // Health e meta
    let h = call(&st, "GET", "/api/health", "", None);
    assert_eq!(h.status, 200);
    let hv = json_of(&h);
    assert_eq!(hv["status"], "ok");
    assert_eq!(hv["product_id"], "korvetlia-suite");
    assert_eq!(hv["schema_migrations"].as_array().unwrap().len(), 6);
    let m = json_of(&call(&st, "GET", "/api/meta", "", None));
    assert_eq!(m["entities"].as_object().unwrap().len(), 58);
    assert_eq!(m["modules"].as_array().unwrap().len(), 15);
    assert_eq!(m["supported_calculators"], 45);

    // CRUD via /api/entities
    let created = call(
        &st,
        "POST",
        "/api/entities/clients",
        "",
        Some(
            json!({"tipo_pessoa": "Pessoa Física", "nome": "Cliente HTTP", "data_cadastro": "2026-05-01", "situacao": "Ativo"}),
        ),
    );
    assert_eq!(created.status, 201);
    let c = json_of(&created);
    assert_eq!(c["id"], "CLI-0001");
    let list = json_of(&call(
        &st,
        "GET",
        "/api/entities/clients",
        "search=http",
        None,
    ));
    assert_eq!(list["total"], 1);
    let one = json_of(&call(
        &st,
        "GET",
        "/api/entities/clients/CLI-0001",
        "",
        None,
    ));
    assert_eq!(one["nome"], "Cliente HTTP");
    let put = call(
        &st,
        "PUT",
        "/api/entities/clients/CLI-0001",
        "",
        Some(json!({"cidade": "Natal"})),
    );
    assert_eq!(put.status, 200);
    assert_eq!(json_of(&put)["cidade"], "Natal");
    let bad = call(
        &st,
        "POST",
        "/api/entities/clients",
        "",
        Some(json!({"tipo_pessoa": "Pessoa Física"})),
    );
    assert_eq!(bad.status, 422);
    assert!(json_of(&bad)["details"].is_array());
    let missing = call(&st, "GET", "/api/entities/clients/CLI-9999", "", None);
    assert_eq!(missing.status, 404);
    let deleted = call(&st, "DELETE", "/api/entities/clients/CLI-0001", "", None);
    assert_eq!(deleted.status, 200);
    assert_eq!(
        json_of(&call(&st, "GET", "/api/entities/clients", "", None))["total"],
        0
    );
    // Entidade virtual
    let virtual_create = call(
        &st,
        "POST",
        "/api/entities/stock_balances",
        "",
        Some(json!({})),
    );
    assert_eq!(virtual_create.status, 405);
    assert_eq!(
        call(&st, "GET", "/api/stock/balances", "", None).status,
        200
    );
    // Opções
    let opts = json_of(&call(&st, "GET", "/api/options/suppliers", "", None));
    assert!(opts["items"].is_array());

    // Dashboard
    let dash = call(&st, "GET", "/api/dashboard", "date=2026-06-15", None);
    assert_eq!(dash.status, 200);
    let dv = json_of(&dash);
    assert_eq!(dv["data_referencia"], "2026-06-15");
    assert!(dv["kpis"]["vendas"].is_object());
    assert!(dv["series"]["vendas_mensais"].as_array().unwrap().len() == 6);
    assert_eq!(
        call(&st, "GET", "/api/dashboard", "date=invalida", None).status,
        400
    );

    // Calculadoras
    let calcs = json_of(&call(&st, "GET", "/api/calculators", "", None));
    assert_eq!(calcs["total"], 45);
    let ev = call(
        &st,
        "POST",
        "/api/calculators/C01/evaluate",
        "",
        Some(json!({"custo": 100, "markup": 0.4})),
    );
    assert_eq!(ev.status, 200);
    let evv = json_of(&ev);
    assert_eq!(evv["outputs"][0]["value"], 140.0);
    assert!(evv["interpretation"].as_str().unwrap().contains("28.57"));
    assert_eq!(
        call(
            &st,
            "POST",
            "/api/calculators/ZZ99/evaluate",
            "",
            Some(json!({}))
        )
        .status,
        404
    );
    // E09 usa o total de estoque real do banco (__total_estoque = 0 em banco vazio => participação nula)
    let ev9 = json_of(&call(
        &st,
        "POST",
        "/api/calculators/E09/evaluate",
        "",
        Some(json!({"qtd": 10, "custo_unit": 5, "preco_venda": 9})),
    ));
    assert_eq!(ev9["outputs"][0]["value"], 50.0);

    // Templates e kits
    let tpls = json_of(&call(&st, "GET", "/api/templates", "segmento=MEI", None));
    assert_eq!(tpls["total"], 2);
    let inst = call(
        &st,
        "POST",
        "/api/templates/TPL-MEI-ABERTURA/install",
        "",
        Some(json!({"nome_personalizado": "MEI do João"})),
    );
    assert_eq!(inst.status, 201);
    let inst_v = json_of(&inst);
    let inst_id = inst_v["id"].as_str().unwrap().to_string();
    let upd = call(
        &st,
        "PUT",
        &format!("/api/template-instances/{inst_id}"),
        "",
        Some(json!({"personalizacoes_json": {"secoes": {"organizacao": "Texto"}}})),
    );
    assert_eq!(json_of(&upd)["total_personalizacoes"], 1);
    let dup = call(
        &st,
        "POST",
        &format!("/api/template-instances/{inst_id}/duplicate"),
        "",
        Some(json!({})),
    );
    assert_eq!(dup.status, 201);
    let reb = json_of(&call(
        &st,
        "POST",
        &format!("/api/template-instances/{inst_id}/rebase"),
        "",
        Some(json!({})),
    ));
    assert_eq!(reb["updated"], false);

    let kits = json_of(&call(&st, "GET", "/api/kits", "", None));
    assert!(kits["total"].as_i64().unwrap() >= 8);
    let kit = json_of(&call(&st, "GET", "/api/kits/KIT-POS-VENDA", "", None));
    assert_eq!(kit["componentes"].as_array().unwrap().len(), 8);
    let new_kit = call(
        &st,
        "POST",
        "/api/kits",
        "",
        Some(json!({"derivar_de": "KIT-POS-VENDA", "nome": "Pós-venda custom"})),
    );
    assert_eq!(new_kit.status, 201);
    let nk = json_of(&new_kit);
    assert_eq!(nk["componentes"].as_array().unwrap().len(), 8);
    let nk_id = nk["id"].as_str().unwrap().to_string();
    let comps = nk["componentes"].as_array().unwrap();
    let first_id = comps[0]["id"].as_str().unwrap().to_string();
    let reordered: Vec<String> = comps
        .iter()
        .rev()
        .map(|c| c["id"].as_str().unwrap().to_string())
        .collect();
    let ro = call(
        &st,
        "PUT",
        &format!("/api/kits/{nk_id}/components/order"),
        "",
        Some(json!({"ids": reordered})),
    );
    assert_eq!(ro.status, 200);
    assert_eq!(json_of(&ro)["componentes"][0]["id"], comps[7]["id"]);
    let removed = call(
        &st,
        "DELETE",
        &format!("/api/kits/{nk_id}/components/{first_id}"),
        "",
        None,
    );
    assert_eq!(removed.status, 200);
    assert_eq!(
        json_of(&removed)["componentes"].as_array().unwrap().len(),
        7
    );

    // Execução de kit via API
    let started = call(
        &st,
        "POST",
        "/api/kit-executions",
        "",
        Some(
            json!({"id_kit": "KIT-EQUIPE-ROTINAS", "nome": "Rotina da equipe", "data_inicio": "2026-06-01", "prazo": "2026-06-30"}),
        ),
    );
    assert_eq!(started.status, 201);
    let ex = json_of(&started);
    let ex_id = ex["id"].as_str().unwrap().to_string();
    assert_eq!(ex["total_itens"], 6);
    let item = ex["itens"][0].clone();
    let item_id = item["id"].as_str().unwrap().to_string();
    if item["tipo"] == "Formulário" {
        let ans = call(
            &st,
            "POST",
            &format!("/api/kit-executions/{ex_id}/items/{item_id}/form"),
            "",
            Some(json!({"respostas": {"mes": "Junho", "meta_leads": 30, "canais": "Instagram"}})),
        );
        assert_eq!(ans.status, 200, "{}", String::from_utf8_lossy(&ans.body));
        assert_eq!(json_of(&ans)["itens"][0]["status"], "Concluído");
    }
    let report = call(
        &st,
        "GET",
        &format!("/api/kit-executions/{ex_id}/report"),
        "",
        None,
    );
    assert_eq!(report.status, 200);
    assert!(report.content_type.starts_with("text/markdown"));
    assert!(String::from_utf8_lossy(&report.body).contains("Relatório de execução"));
    let fin = call(
        &st,
        "POST",
        &format!("/api/kit-executions/{ex_id}/finish"),
        "",
        Some(json!({})),
    );
    assert_eq!(fin.status, 422); // ainda há obrigatórios pendentes
    let list_ex = json_of(&call(
        &st,
        "GET",
        "/api/kit-executions",
        "status=Em andamento",
        None,
    ));
    assert_eq!(list_ex["total"], 1);

    // Licença KVA (sem ativação local no ambiente de teste: NOT_ACTIVATED, nunca legado)
    let lic = json_of(&call(&st, "GET", "/api/license/status", "", None));
    assert_eq!(lic["product_id"], "korvetlia-suite");
    assert_eq!(lic["mode"], "kva");
    assert_eq!(lic["state"], "NOT_ACTIVATED");
    assert_eq!(lic["serial_activation_supported"], false);
    assert_eq!(lic["kva_activation_supported"], true);

    // Updates
    let up = json_of(&call(&st, "GET", "/api/updates/status", "", None));
    assert_eq!(up["network_enabled"], false);
    assert_eq!(up["product_id"], "korvetlia-suite");
    let ver = json_of(&call(
        &st,
        "POST",
        "/api/updates/verify",
        "",
        Some(json!({"manifest": {"format": "x"}})),
    ));
    assert_eq!(ver["valid"], false);

    // Export / import / backups / auditoria
    let exp = call(
        &st,
        "GET",
        "/api/entities/clients/export",
        "format=csv",
        None,
    );
    assert_eq!(exp.status, 200);
    assert!(exp.content_type.starts_with("text/csv"));
    assert!(exp
        .headers
        .iter()
        .any(|(k, v)| k == "Content-Disposition" && v.contains("clients.csv")));
    let imp = json_of(&call(
        &st,
        "POST",
        "/api/entities/clients/import",
        "",
        Some(
            json!({"format": "csv", "data": "tipo_pessoa;nome;data_cadastro;situacao\r\nPessoa Física;Importado;2026-06-01;Ativo\r\n"}),
        ),
    ));
    assert_eq!(imp["valid_rows"], 1);
    assert_eq!(imp["applied"], false);
    let b = call(
        &st,
        "POST",
        "/api/backups",
        "",
        Some(json!({"label": "via api"})),
    );
    assert_eq!(b.status, 201);
    let bv = json_of(&b);
    let bid = bv["id"].as_str().unwrap().to_string();
    let blist = json_of(&call(&st, "GET", "/api/backups", "", None));
    assert_eq!(blist["total"], 1);
    let bverify = json_of(&call(
        &st,
        "POST",
        &format!("/api/backups/{bid}/verify"),
        "",
        Some(json!({})),
    ));
    assert_eq!(bverify["valid"], true);
    let restore_no_confirm = call(
        &st,
        "POST",
        &format!("/api/backups/{bid}/restore"),
        "",
        Some(json!({})),
    );
    assert_eq!(restore_no_confirm.status, 422);
    let download = call(
        &st,
        "GET",
        &format!("/api/backups/{bid}/download"),
        "",
        None,
    );
    assert_eq!(download.status, 200);
    assert_eq!(download.content_type, "application/zip");
    assert!(!download.body.is_empty());
    let all = call(&st, "GET", "/api/export/all", "", None);
    assert_eq!(all.status, 200);
    let allv = json_of(&all);
    assert_eq!(allv["format"], "korvetlia-export");
    let audit = json_of(&call(&st, "GET", "/api/audit", "limit=10", None));
    assert!(!audit["items"].as_array().unwrap().is_empty());
    let migs = json_of(&call(&st, "GET", "/api/migrations", "", None));
    assert_eq!(migs["migrations"].as_array().unwrap().len(), 6);

    // Rota inexistente
    let nf = call(&st, "GET", "/api/nao-existe", "", None);
    assert_eq!(nf.status, 404);
    let nf2 = call(&st, "GET", "/api/templates/TPL-NAO-EXISTE", "", None);
    assert_eq!(nf2.status, 404);
}

#[test]
fn demo_seed_populates_a_consistent_dashboard() {
    let mut conn = common_mem();
    let seeded = demo::seed_demo(&mut conn).unwrap();
    assert_eq!(seeded["seeded"], true);
    // Segunda execução é bloqueada (não sobrescreve dados)
    assert_eq!(demo::seed_demo(&mut conn).unwrap_err().status, 409);

    let meta = Meta::load();
    let today = korvetlia_dashboard::entities::ref_date_from_param(None).unwrap();
    let dash = korvetlia_dashboard::domain::dashboard(&conn, today).unwrap();
    assert_eq!(dash["kpis"]["vendas"]["pedidos"], 4);
    assert!(dash["kpis"]["vendas"]["receita_liquida"].as_f64().unwrap() > 5000.0);
    assert!(dash["kpis"]["vendas"]["lucro_bruto"].as_f64().unwrap() > 0.0);
    assert!(dash["kpis"]["receber"]["vencido"].as_f64().unwrap() > 0.0);
    assert!(
        dash["kpis"]["receber"]["inadimplencia_pct"]
            .as_f64()
            .unwrap()
            > 0.0
    );
    assert!(dash["kpis"]["pagar"]["em_aberto"].as_f64().unwrap() > 0.0);
    assert!(dash["kpis"]["estoque"]["valor_custo"].as_f64().unwrap() > 0.0);
    assert!(dash["alertas"]["estoque_baixo"].as_i64().unwrap() >= 1);
    assert!(dash["alertas"]["titulos_vencidos"].as_i64().unwrap() >= 2);
    assert_eq!(dash["alertas"]["documentos_vencidos"], 1);
    assert_eq!(dash["kpis"]["operacoes"]["tarefas_atrasadas"], 1);
    assert_eq!(dash["kpis"]["crm"]["leads_abertos"], 4);
    assert!(dash["series"]["top_produtos"].as_array().unwrap().len() >= 3);
    assert!(dash["series"]["funil_crm"]
        .as_array()
        .unwrap()
        .iter()
        .any(|f| f["qtd"].as_i64().unwrap() > 0));

    // Registros derivados conferem
    let leads = korvetlia_dashboard::entities::list_entity(
        &conn,
        &meta,
        "leads",
        &[],
        today,
        None,
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(leads["total"], 6);
    let titles = korvetlia_dashboard::entities::list_entity(
        &conn,
        &meta,
        "finance_titles",
        &[],
        today,
        None,
        None,
        50,
        0,
    )
    .unwrap();
    let situacoes: Vec<String> = titles["items"]
        .as_array()
        .unwrap()
        .iter()
        .map(|t| t["situacao"].as_str().unwrap().to_string())
        .collect();
    for expected in ["Vencido", "Parcial", "Em aberto", "Recebido", "Pago"] {
        assert!(
            situacoes.iter().any(|s| s == expected),
            "situação ausente nos dados demo: {expected} ({situacoes:?})"
        );
    }
    let balances = korvetlia_dashboard::entities::list_entity(
        &conn,
        &meta,
        "stock_balances",
        &[],
        today,
        None,
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(balances["total"], 4);
    let p1 = balances["items"]
        .as_array()
        .unwrap()
        .iter()
        .find(|b| b["id"] == "PRD-001")
        .unwrap();
    assert_eq!(p1["saldo_atual"], 10.0); // 10 + 40 - 30 - 10
    assert_eq!(p1["custo_medio"], 45.8); // (10*45 + 40*46)/50
    assert_eq!(p1["valor_estoque"], 458.0);
    // Tarefas e projetos
    let prj = korvetlia_dashboard::entities::get_entity(&conn, &meta, "projects", "PRJ-001", today)
        .unwrap();
    assert_eq!(prj["total_tarefas"], 4);
    assert_eq!(prj["tarefas_concluidas"], 1);
    assert_eq!(prj["tarefas_atrasadas"], 1);
    // Templates e kits intactos
    assert_eq!(
        korvetlia_dashboard::library::list_templates(&conn, &meta, None, None, None).unwrap()
            ["total"],
        16
    );
    assert_eq!(
        korvetlia_dashboard::library::list_kits(&conn, &meta, None, None, None).unwrap()["total"],
        11
    );
}

fn common_mem() -> rusqlite::Connection {
    korvetlia_dashboard::db::open_in_memory().unwrap()
}

#[test]
fn entity_side_effects_reconcile_and_cleanup_via_api() {
    let dir = tempfile::tempdir().unwrap();
    let st = make_state(dir.path());
    let c = call(
        &st,
        "POST",
        "/api/entities/clients",
        "",
        Some(
            json!({"tipo_pessoa": "Pessoa Física", "nome": "Cliente API Sync", "data_cadastro": "2026-05-01", "situacao": "Ativo"}),
        ),
    );
    assert_eq!(c.status, 201);
    let p = call(
        &st,
        "POST",
        "/api/entities/products",
        "",
        Some(
            json!({"codigo": "PS1", "descricao": "Produto API Sync", "unidade": "UN", "preco_custo": 10.0, "preco_venda": 30.0, "situacao": "Ativo"}),
        ),
    );
    assert_eq!(p.status, 201);
    let pid = json_of(&p)["id"].as_str().unwrap().to_string();
    let o = call(
        &st,
        "POST",
        "/api/entities/orders",
        "",
        Some(
            json!({"data": "2026-06-10", "id_cliente": "CLI-0001", "status": "Faturado", "parcelas": 1, "primeiro_vencimento": "2026-07-10"}),
        ),
    );
    assert_eq!(o.status, 201);
    let oid = json_of(&o)["id"].as_str().unwrap().to_string();
    let it = call(
        &st,
        "POST",
        "/api/entities/order_items",
        "",
        Some(
            json!({"id_pedido": oid, "tipo_item": "Produto", "id_produto": pid, "quantidade": 2, "preco_unitario": 30.0, "custo_unitario": 10.0}),
        ),
    );
    assert_eq!(it.status, 201);
    let iid = json_of(&it)["id"].as_str().unwrap().to_string();
    {
        let conn = st.db.lock().unwrap();
        let titles: i64 = conn
            .query_row(
                "SELECT COUNT(*) FROM finance_titles WHERE origem = 'Venda' AND id_origem = ?1",
                [&oid],
                |r| r.get(0),
            )
            .unwrap();
        let movs: i64 = conn
            .query_row(
                "SELECT COUNT(*) FROM stock_movements WHERE origem = 'Venda' AND id_origem = ?1",
                [&oid],
                |r| r.get(0),
            )
            .unwrap();
        assert_eq!(titles, 1);
        assert_eq!(movs, 1);
    }
    // Excluir o item reconcilia o pedido e remove os efeitos automáticos.
    let del = call(
        &st,
        "DELETE",
        &format!("/api/entities/order_items/{iid}"),
        "",
        None,
    );
    assert_eq!(del.status, 200);
    {
        let conn = st.db.lock().unwrap();
        let titles: i64 = conn
            .query_row(
                "SELECT COUNT(*) FROM finance_titles WHERE origem = 'Venda' AND id_origem = ?1",
                [&oid],
                |r| r.get(0),
            )
            .unwrap();
        let movs: i64 = conn
            .query_row(
                "SELECT COUNT(*) FROM stock_movements WHERE origem = 'Venda' AND id_origem = ?1",
                [&oid],
                |r| r.get(0),
            )
            .unwrap();
        assert_eq!(titles, 0);
        assert_eq!(movs, 0);
    }
    // Excluir o pedido também limpa efeitos sem erro de FK/órfãos.
    let del_order = call(
        &st,
        "DELETE",
        &format!("/api/entities/orders/{oid}"),
        "",
        None,
    );
    assert_eq!(del_order.status, 200);
    // Inventário via API: status Ajustado cria ajuste; excluir remove.
    let inv = call(
        &st,
        "POST",
        "/api/entities/stock_counts",
        "",
        Some(
            json!({"data": "2026-06-01", "id_produto": pid, "qtd_sistema": 10, "qtd_contada": 8, "custo_unitario": 2.0, "status": "Ajustado"}),
        ),
    );
    assert_eq!(inv.status, 201);
    let iid2 = json_of(&inv)["id"].as_str().unwrap().to_string();
    {
        let conn = st.db.lock().unwrap();
        let n: i64 = conn
            .query_row(
                "SELECT COUNT(*) FROM stock_movements WHERE id = ?1",
                [format!("MOV-{iid2}-AJ")],
                |r| r.get(0),
            )
            .unwrap();
        assert_eq!(n, 1);
    }
    let del_inv = call(
        &st,
        "DELETE",
        &format!("/api/entities/stock_counts/{iid2}"),
        "",
        None,
    );
    assert_eq!(del_inv.status, 200);
    {
        let conn = st.db.lock().unwrap();
        let n: i64 = conn
            .query_row(
                "SELECT COUNT(*) FROM stock_movements WHERE id = ?1",
                [format!("MOV-{iid2}-AJ")],
                |r| r.get(0),
            )
            .unwrap();
        assert_eq!(n, 0);
    }
}

#[test]
fn updater_routes_report_disabled_and_require_confirmation() {
    let dir = tempfile::tempdir().unwrap();
    let st = make_state(dir.path());
    // Sem variáveis de ambiente o modo padrão é desativado.
    let status = call(&st, "GET", "/api/updates/status", "", None);
    assert_eq!(status.status, 200);
    let sv = json_of(&status);
    assert_eq!(sv["mode"], "desativada");
    assert_eq!(sv["network_enabled"], false);
    assert!(sv["verification"]["public_key_id"]
        .as_str()
        .unwrap()
        .starts_with("key_"));
    let check = call(&st, "POST", "/api/updates/check", "", None);
    assert_eq!(check.status, 200);
    assert_eq!(json_of(&check)["result"], "desativada");
    let dl = call(&st, "POST", "/api/updates/download", "", Some(json!({})));
    assert!(
        dl.status >= 400,
        "download deveria ser recusado: {}",
        dl.status
    );
    let apply = call(&st, "POST", "/api/updates/apply", "", Some(json!({})));
    assert!(apply.status >= 400);
    let rb = call(&st, "POST", "/api/updates/rollback", "", Some(json!({})));
    assert!(rb.status >= 400);
    let hist = call(&st, "GET", "/api/updates/history", "", None);
    assert_eq!(hist.status, 200);
    assert!(json_of(&hist)["items"].is_array());
}
