//! Testes de exportação/importação JSON e CSV, validação, confirmação e backup.

mod common;
use common::*;
use korvetlia_dashboard::entities::{list_entity, ref_date_from_param};
use korvetlia_dashboard::interchange::{export_all, export_entity, import_entity, parse_csv};
use korvetlia_dashboard::open_database;
use serde_json::{json, Value};

fn today() -> chrono::NaiveDate {
    ref_date_from_param(None).unwrap()
}

#[test]
fn csv_parser_handles_quotes_delimiters_newlines_and_bom() {
    let text = "\u{feff}codigo;descricao;preco\r\nA1;\"Café; açúcar \"\"especial\"\"\";10,50\r\nA2;\"Linha 1\nLinha 2\";20\r\n\r\n";
    let rows = parse_csv(text);
    assert_eq!(rows.len(), 3);
    assert_eq!(rows[0], vec!["codigo", "descricao", "preco"]);
    assert_eq!(rows[1], vec!["A1", "Café; açúcar \"especial\"", "10,50"]);
    assert_eq!(rows[2], vec!["A2", "Linha 1\nLinha 2", "20"]);
    // Detecção de vírgula como delimitador
    let rows2 = parse_csv("a,b\n1,\"x,y\"\n");
    assert_eq!(rows2[1], vec!["1", "x,y"]);
}

#[test]
fn csv_export_dry_run_confirm_backup_and_upsert() {
    let dir = tempfile::tempdir().unwrap();
    let (mut conn, _) = open_database(dir.path()).unwrap();
    let meta = meta();

    let csv = "codigo;descricao;unidade;preco_custo;preco_venda;situacao\r\nSKU-1;\"Caneca; porcelana\";UN;18,50;39,90;Ativo\r\nSKU-2;\"Café \"\"especial\"\"\";PCT;12,00;25,00;Ativo\r\n";
    // 1) Simulação (dry-run): nada é gravado, sem backup
    let dry = import_entity(
        &mut conn,
        &meta,
        "products",
        &json!({"format": "csv", "data": csv, "dry_run": true}),
        dir.path(),
        "t",
    )
    .unwrap();
    assert_eq!(dry["total_rows"], 2);
    assert_eq!(dry["valid_rows"], 2);
    assert_eq!(dry["invalid_rows"], 0);
    assert_eq!(dry["dry_run"], true);
    assert_eq!(dry["applied"], false);
    assert_eq!(dry["would_create"], 2);
    assert_eq!(
        list_entity(&conn, &meta, "products", &[], today(), None, None, 50, 0).unwrap()["total"],
        0
    );

    // 2) Sem confirmação explícita continua sendo simulação
    let no_confirm = import_entity(
        &mut conn,
        &meta,
        "products",
        &json!({"format": "csv", "data": csv}),
        dir.path(),
        "t",
    )
    .unwrap();
    assert_eq!(no_confirm["applied"], false);
    assert_eq!(
        list_entity(&conn, &meta, "products", &[], today(), None, None, 50, 0).unwrap()["total"],
        0
    );

    // 3) Confirmado: grava, cria backup automático e respeita pt-BR
    let applied = import_entity(
        &mut conn,
        &meta,
        "products",
        &json!({"format": "csv", "data": csv, "confirm": true}),
        dir.path(),
        "t",
    )
    .unwrap();
    assert_eq!(applied["applied"], true, "{}", applied);
    assert_eq!(applied["created"], 2);
    assert_eq!(applied["updated"], 0);
    assert_eq!(applied["dry_run"], false);
    let backup_file = applied["backup"]["file"].as_str().unwrap().to_string();
    assert!(dir.path().join("backups").join(&backup_file).exists());
    let list = list_entity(
        &conn,
        &meta,
        "products",
        &[],
        today(),
        Some("SKU-1"),
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(list["total"], 1);
    let p1 = &list["items"][0];
    assert_eq!(p1["id"], "PRD-0001");
    assert_eq!(p1["descricao"], "Caneca; porcelana");
    assert_eq!(p1["preco_custo"], 18.5);
    assert_eq!(p1["preco_venda"], 39.9);
    let p2 = list_entity(
        &conn,
        &meta,
        "products",
        &[],
        today(),
        Some("SKU-2"),
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(p2["items"][0]["descricao"], "Café \"especial\"");
    assert_eq!(p2["items"][0]["preco_venda"], 25.0);

    // 4) Reimportar sem upsert acusa ids duplicados
    let dup = import_entity(
        &mut conn,
        &meta,
        "products",
        &json!({"format": "csv", "data": csv, "confirm": true}),
        dir.path(),
        "t",
    )
    .unwrap();
    assert_eq!(dup["applied"], false);
    assert_eq!(dup["invalid_rows"], 2);
    assert!(
        dup["errors"][0]["errors"][0]
            .as_str()
            .unwrap()
            .to_lowercase()
            .contains("já existe"),
        "{}",
        dup["errors"]
    );
    // Nenhum backup extra criado para importação inválida
    let backup_count = std::fs::read_dir(dir.path().join("backups"))
        .unwrap()
        .count();
    assert_eq!(backup_count, 1);

    // 5) Upsert atualiza registros existentes
    let csv_up = "id;codigo;descricao;unidade;preco_custo;preco_venda;situacao\r\nPRD-0001;SKU-1;Caneca de porcelana (revisada);UN;20,00;45,00;Ativo\r\n";
    let up = import_entity(
        &mut conn,
        &meta,
        "products",
        &json!({"format": "csv", "data": csv_up, "mode": "upsert", "confirm": true}),
        dir.path(),
        "t",
    )
    .unwrap();
    assert_eq!(up["applied"], true, "{}", up);
    assert_eq!(up["updated"], 1);
    assert_eq!(up["created"], 0);
    let p1b = list_entity(
        &conn,
        &meta,
        "products",
        &[],
        today(),
        Some("SKU-1"),
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(
        p1b["items"][0]["descricao"],
        "Caneca de porcelana (revisada)"
    );
    assert_eq!(p1b["items"][0]["preco_venda"], 45.0);

    // 6) CSV com coluna desconhecida / tipo inválido / FK inválida
    let bad_col = import_entity(
        &mut conn,
        &meta,
        "products",
        &json!({"format": "csv", "data": "codigo;coluna_x\nA;1\n"}),
        dir.path(),
        "t",
    );
    assert_eq!(bad_col.unwrap_err().status, 422);
    let bad_rows = import_entity(&mut conn, &meta, "products", &json!({"format": "csv", "data": "codigo;descricao;unidade;preco_custo;preco_venda;situacao\r\nX1;Sem preço;UN;abc;10;Ativo\r\n;Sem código;UN;1;2;Ativo\r\n", "confirm": true}), dir.path(), "t").unwrap();
    assert_eq!(bad_rows["applied"], false);
    assert_eq!(bad_rows["invalid_rows"], 2);
    assert_eq!(bad_rows["valid_rows"], 0);
    let bad_fk = import_entity(&mut conn, &meta, "orders", &json!({"format": "json", "data": [{"data": "2026-06-01", "id_cliente": "CLI-9999", "status": "Orçamento"}], "confirm": true}), dir.path(), "t").unwrap();
    assert_eq!(bad_fk["applied"], false);
    assert_eq!(bad_fk["invalid_rows"], 1);
    assert!(bad_fk["errors"][0]["errors"][0]
        .as_str()
        .unwrap()
        .contains("Referência inexistente"));
    assert_eq!(
        list_entity(&conn, &meta, "orders", &[], today(), None, None, 50, 0).unwrap()["total"],
        0
    );
}

#[test]
fn json_export_and_import_roundtrip_preserves_values() {
    let dir1 = tempfile::tempdir().unwrap();
    let (conn1, _) = open_database(dir1.path()).unwrap();
    let meta = meta();
    create(
        &conn1,
        &meta,
        "clients",
        json!({"id": "CLI-0001", "tipo_pessoa": "Pessoa Jurídica", "nome": "Açaí & Cia", "documento": "52998224725", "email": "a@b.com", "data_cadastro": "2026-01-15", "situacao": "Ativo"}),
    );
    create(
        &conn1,
        &meta,
        "products",
        json!({"id": "PRD-0001", "codigo": "P1", "descricao": "Produto \"A\"", "unidade": "UN", "preco_custo": 10.255, "preco_venda": 20.5, "situacao": "Ativo"}),
    );

    // Exportação JSON
    let (fname, ctype, bytes) = export_entity(&conn1, &meta, "products", "json").unwrap();
    assert_eq!(fname, "products.json");
    assert!(ctype.starts_with("application/json"));
    let exported: Value = serde_json::from_slice(&bytes).unwrap();
    let arr = exported.as_array().unwrap();
    assert_eq!(arr.len(), 1);
    assert_eq!(arr[0]["id"], "PRD-0001");
    assert_eq!(arr[0]["preco_custo"], 10.26); // centavos
    assert!(
        arr[0].get("estoque_atual").is_none(),
        "exportação não inclui campos derivados"
    );

    // Exportação CSV
    let (cname, _, cbytes) = export_entity(&conn1, &meta, "products", "csv").unwrap();
    assert_eq!(cname, "products.csv");
    let csv_text = String::from_utf8(cbytes).unwrap();
    assert!(csv_text.starts_with('\u{feff}'));
    let parsed = parse_csv(&csv_text);
    assert_eq!(parsed[0][0], "id");
    assert!(parsed[0].contains(&"preco_custo".to_string()));
    assert_eq!(
        parsed[1][parsed[0].iter().position(|h| h == "preco_custo").unwrap()],
        "10.26"
    );
    // Formato não suportado
    assert_eq!(
        export_entity(&conn1, &meta, "products", "xml")
            .unwrap_err()
            .status,
        400
    );
    assert_eq!(
        export_entity(&conn1, &meta, "stock_balances", "csv")
            .unwrap_err()
            .status,
        400
    );

    // Importação JSON em outro banco
    let dir2 = tempfile::tempdir().unwrap();
    let (mut conn2, _) = open_database(dir2.path()).unwrap();
    let report = import_entity(
        &mut conn2,
        &meta,
        "products",
        &json!({"format": "json", "data": exported, "confirm": true}),
        dir2.path(),
        "t",
    )
    .unwrap();
    assert_eq!(report["applied"], true, "{}", report);
    assert_eq!(report["created"], 1);
    let p =
        korvetlia_dashboard::entities::get_entity(&conn2, &meta, "products", "PRD-0001", today())
            .unwrap();
    assert_eq!(p["descricao"], "Produto \"A\"");
    assert_eq!(p["preco_custo"], 10.26);
    assert_eq!(p["preco_venda"], 20.5);

    // Importação de CSV exportado (roundtrip) em um terceiro banco
    let dir3 = tempfile::tempdir().unwrap();
    let (mut conn3, _) = open_database(dir3.path()).unwrap();
    let rep3 = import_entity(
        &mut conn3,
        &meta,
        "products",
        &json!({"format": "csv", "data": csv_text, "confirm": true}),
        dir3.path(),
        "t",
    )
    .unwrap();
    assert_eq!(rep3["applied"], true, "{}", rep3);
    let p3 =
        korvetlia_dashboard::entities::get_entity(&conn3, &meta, "products", "PRD-0001", today())
            .unwrap();
    assert_eq!(p3["descricao"], "Produto \"A\"");
    assert_eq!(p3["preco_custo"], 10.26);
    assert_eq!(p3["estoque_atual"], 0.0);

    // Exportação completa
    let all = export_all(&conn1, &meta).unwrap();
    assert_eq!(all["format"], "korvetlia-export");
    assert_eq!(all["product_id"], "korvetlia-suite");
    assert_eq!(all["entities"]["products"].as_array().unwrap().len(), 1);
    assert_eq!(all["entities"]["clients"][0]["nome"], "Açaí & Cia");
    assert!(all["entities"]["settings"].as_array().unwrap().len() >= 20);
    assert!(all["entities"].get("stock_balances").is_none());
    // Orçamento/confirm/format inválidos
    let err = import_entity(
        &mut conn2,
        &meta,
        "products",
        &json!({"format": "xml", "data": "x"}),
        dir2.path(),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    let err2 = import_entity(
        &mut conn2,
        &meta,
        "products",
        &json!({"format": "json", "data": "não é json"}),
        dir2.path(),
        "t",
    )
    .unwrap_err();
    assert_eq!(err2.status, 422);
    let err3 = import_entity(
        &mut conn2,
        &meta,
        "products",
        &json!({"format": "json", "data": [{"id": "X", "estoque_atual": 5}]}),
        dir2.path(),
        "t",
    )
    .unwrap();
    assert_eq!(err3["invalid_rows"], 1);
}
