//! Testes de paridade 0.3.0: novos módulos (cotações, depósitos, inventário,
//! produção, fiscal, pessoas, caixa/transferências/orçamento, apontamentos),
//! relatórios/PDF/modelos CSV e mapeamento de exportação.

mod common;
use calamine::{open_workbook_auto, Reader};
use common::*;
use korvetlia_dashboard::db::load_config;
use korvetlia_dashboard::demo;
use korvetlia_dashboard::domain::dashboard;
use korvetlia_dashboard::entities::ref_date_from_param;
use korvetlia_dashboard::meta::Meta;
use korvetlia_dashboard::reports;
use korvetlia_dashboard::workbook::{export_xlsx, DataMode, TEMPLATE_SHEETS};
use serde_json::json;

fn money_approx(v: &serde_json::Value, expected: f64) {
    let got = v.as_f64().unwrap_or(f64::NAN);
    assert!(
        (got - expected).abs() < 0.011,
        "esperado {expected}, obtido {got}"
    );
}

#[test]
fn new_entities_derive_totals_costs_and_statuses() {
    let conn = mem();
    let meta = meta();

    let sup = create(
        &conn,
        &meta,
        "suppliers",
        json!({"id": "FOR-0001", "razao_social": "Fornecedor Teste", "situacao": "Ativo"}),
    );
    assert_eq!(sup["id"], "FOR-0001");
    product(&conn, &meta, "PRD-COMP", "C1", 5.0, 10.0);
    product(&conn, &meta, "PRD-FIN", "F1", 10.0, 30.0);

    // Depósitos
    let wh = create(
        &conn,
        &meta,
        "warehouses",
        json!({"id": "DEP-0001", "nome": "Depósito Central", "tipo": "Depósito", "situacao": "Ativo"}),
    );
    assert_eq!(wh["nome"], "Depósito Central");

    // Cotação: total = qtd * preço; previsão = data + prazo
    let q = create(
        &conn,
        &meta,
        "quotes",
        json!({"id": "COT-0001", "data": "2026-01-01", "id_fornecedor": "FOR-0001", "id_produto": "PRD-COMP", "quantidade": 3, "preco_unitario": 10.0, "prazo_entrega_dias": 5, "status": "Em análise"}),
    );
    money_approx(&q["total"], 30.0);
    assert_eq!(q["data_prevista_entrega"], "2026-01-06");

    // Inventário: diferença e valor do ajuste
    let inv = create(
        &conn,
        &meta,
        "stock_counts",
        json!({"id": "INV-0001", "data": "2026-06-01", "id_deposito": "DEP-0001", "id_produto": "PRD-COMP", "qtd_sistema": 10, "qtd_contada": 7, "custo_unitario": 2.0, "status": "Pendente"}),
    );
    assert_eq!(inv["diferenca"], -3.0);
    money_approx(&inv["valor_ajuste"], -6.0);

    // Ficha técnica (BOM): custo = qtd * (1+perda) * custo do componente
    let bom = create(
        &conn,
        &meta,
        "bom_items",
        json!({"id": "FIC-0001", "id_produto": "PRD-FIN", "id_componente": "PRD-COMP", "quantidade_por_unidade": 2, "perda_percentual": 0.1, "unidade": "UN"}),
    );
    money_approx(&bom["custo_componente"], 11.0);

    // Produção: planejado (10 un * R$ 11) = 110; real (5 * R$ 5) = 25; total 25+10+5=40; unid. 40/8=5
    let op = create(
        &conn,
        &meta,
        "production_orders",
        json!({"id": "OP-0001", "data_abertura": "2026-06-01", "id_produto": "PRD-FIN", "quantidade_planejada": 10, "quantidade_produzida": 8, "perdas": 1, "status": "Em produção", "id_deposito": "DEP-0001", "custo_mao_obra": 10.0, "custo_outros": 5.0}),
    );
    money_approx(&op["custo_material_planejado"], 110.0);
    money_approx(&op["custo_material_real"], 0.0);
    let cons = create(
        &conn,
        &meta,
        "production_consumptions",
        json!({"id": "CON-0001", "data": "2026-06-02", "id_ordem": "OP-0001", "id_componente": "PRD-COMP", "quantidade": 5, "custo_unitario": 5.0}),
    );
    money_approx(&cons["custo_total"], 25.0);
    let op = get(&conn, &meta, "production_orders", "OP-0001");
    money_approx(&op["custo_material_real"], 25.0);
    money_approx(&op["custo_total"], 40.0);
    money_approx(&op["custo_por_unidade"], 5.0);
    assert!((op["rendimento"].as_f64().unwrap() - 0.8).abs() < 1e-9);
    money_approx(&op["variacao_material"], -85.0);

    // Fiscal: tributos e alíquota efetiva
    let doc = create(
        &conn,
        &meta,
        "fiscal_documents",
        json!({"id": "DOF-0001", "tipo": "NF-e", "numero": "100", "data_emissao": "2026-06-01", "id_fornecedor": "FOR-0001", "valor_total": 100.0, "base_calculo": 100.0, "icms": 10.0, "iss": 5.0, "pis": 2.0, "cofins": 1.0, "irrf": 0.5, "inss": 0.5, "outros_tributos": 1.0, "status": "Recebido"}),
    );
    money_approx(&doc["total_tributos"], 20.0);
    assert!((doc["aliquota_efetiva"].as_f64().unwrap() - 0.2).abs() < 1e-9);

    let obrig = create(
        &conn,
        &meta,
        "fiscal_obligations",
        json!({"id": "OBR-0001", "tipo": "DAS", "descricao": "DAS maio", "competencia": "2026-05", "vencimento": "2020-01-01", "valor_estimado": 150.0}),
    );
    assert_eq!(obrig["situacao"], "Atrasada");
    let paga = create(
        &conn,
        &meta,
        "fiscal_obligations",
        json!({"id": "OBR-0002", "tipo": "DAS", "descricao": "DAS abril", "competencia": "2026-04", "vencimento": "2020-01-01", "valor_estimado": 150.0, "data_pagamento": "2020-01-02", "valor_pago": 150.0}),
    );
    assert_eq!(paga["situacao"], "Paga");

    // Pessoas: horas, ausências, reembolsos
    let _emp = create(
        &conn,
        &meta,
        "employees",
        json!({"id": "COL-0001", "nome": "Ana Souza", "tipo": "Colaborador", "custo_mensal": 2200.0, "status": "Ativo"}),
    );
    let dias_uteis = *load_config(&conn)
        .unwrap()
        .get("CFG_DIAS_UTEIS_MES")
        .unwrap_or(&22.0);
    let custo_hora_esperado = 2200.0 / (dias_uteis * 8.0);
    let ts = create(
        &conn,
        &meta,
        "timesheets",
        json!({"id": "HOR-0001", "data": "2026-06-01", "id_colaborador": "COL-0001", "tipo": "Hora normal", "horas": 8}),
    );
    money_approx(&ts["custo_hora"], custo_hora_esperado);
    money_approx(&ts["custo_total"], custo_hora_esperado * 8.0);
    let aus = create(
        &conn,
        &meta,
        "absences",
        json!({"id": "AUS-0001", "id_colaborador": "COL-0001", "tipo": "Férias", "data_inicio": "2026-01-01", "data_fim": "2026-01-03"}),
    );
    assert_eq!(aus["dias"], 3);
    create(
        &conn,
        &meta,
        "reimbursements",
        json!({"id": "REE-0001", "data": "2026-06-01", "id_colaborador": "COL-0001", "tipo": "Reembolso", "descricao": "Transporte", "valor": 50.0, "status": "Pendente"}),
    );
    let emp = get(&conn, &meta, "employees", "COL-0001");
    assert_eq!(emp["horas_registradas"], 8.0);
    money_approx(&emp["custo_horas"], custo_hora_esperado * 8.0);
    assert_eq!(emp["ausencias_dias"], 3);
    money_approx(&emp["reembolsos_pendentes"], 50.0);

    // Apontamentos de serviço -> custo/resultado/margem da OS
    client(&conn, &meta, "CLI-0001", "Cliente Teste");
    create(
        &conn,
        &meta,
        "service_orders",
        json!({"id": "OS-0001", "data_abertura": "2026-06-01", "id_cliente": "CLI-0001", "descricao": "Serviço", "status": "Em execução", "valor_cobrado": 1000.0}),
    );
    let apt = create(
        &conn,
        &meta,
        "service_time_entries",
        json!({"id": "APT-0001", "data": "2026-06-02", "id_os": "OS-0001", "tipo": "Hora", "quantidade": 2, "custo_unitario": 50.0, "descricao": "Atendimento"}),
    );
    money_approx(&apt["custo_total"], 100.0);
    let os = get(&conn, &meta, "service_orders", "OS-0001");
    assert_eq!(os["horas_apontadas"], 2.0);
    money_approx(&os["custo_total"], 100.0);
    money_approx(&os["resultado"], 900.0);
    assert!((os["margem"].as_f64().unwrap() - 0.9).abs() < 1e-9);

    // Caixa: movimentos avulsos e transferências afetam saldo sem dupla contagem
    create(
        &conn,
        &meta,
        "finance_accounts",
        json!({"id": "CTA-0001", "nome": "Caixa", "tipo": "Caixa", "saldo_inicial": 1000.0, "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "finance_accounts",
        json!({"id": "CTA-0002", "nome": "Banco", "tipo": "Conta bancária", "saldo_inicial": 0.0, "situacao": "Ativo"}),
    );
    let cx = create(
        &conn,
        &meta,
        "cash_movements",
        json!({"id": "CX-0001", "data": "2026-06-01", "id_conta": "CTA-0001", "tipo": "Saída", "descricao": "Compra", "valor": 100.0}),
    );
    money_approx(&cx["efeito"], -100.0);
    let tr = create(
        &conn,
        &meta,
        "transfers",
        json!({"id": "TRF-0001", "data": "2026-06-02", "id_conta_origem": "CTA-0001", "id_conta_destino": "CTA-0002", "valor": 200.0, "descricao": "Aporte"}),
    );
    assert_eq!(tr["valida"], true);
    let tr_bad = create(
        &conn,
        &meta,
        "transfers",
        json!({"id": "TRF-0002", "data": "2026-06-02", "id_conta_origem": "CTA-0001", "id_conta_destino": "CTA-0001", "valor": 50.0}),
    );
    assert_eq!(tr_bad["valida"], false);
    let a1 = get(&conn, &meta, "finance_accounts", "CTA-0001");
    let a2 = get(&conn, &meta, "finance_accounts", "CTA-0002");
    money_approx(&a1["saldo_atual"], 700.0);
    money_approx(&a2["saldo_atual"], 200.0);

    // Orçamento: receita realizada no mês do pedido faturado
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0001", "data": "2026-06-10", "id_cliente": "CLI-0001", "status": "Faturado"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0001", "id_pedido": "PED-0001", "tipo_item": "Produto", "id_produto": "PRD-COMP", "quantidade": 2, "preco_unitario": 100.0, "custo_unitario": 10.0}),
    );
    let bgt = create(
        &conn,
        &meta,
        "budgets",
        json!({"id": "BGT-0001", "ano": 2026, "mes": 6, "tipo": "Receita", "descricao": "Receita junho", "valor_orcado": 400.0}),
    );
    money_approx(&bgt["valor_realizado"], 200.0);
    money_approx(&bgt["variacao"], -200.0);
    assert!((bgt["atingimento"].as_f64().unwrap() - 0.5).abs() < 1e-9);

    // Dashboard: seções de produção e administrativo presentes
    let dash = dashboard(&conn, ref_date_from_param(None).unwrap()).unwrap();
    assert_eq!(dash["producao"]["ordens"], 1);
    assert_eq!(dash["producao"]["boms"], 1);
    assert!(dash["producao"]["custo_total"].as_f64().unwrap() >= 40.0);
    assert_eq!(dash["administrativo"]["funcionarios_ativos"], 1);
    assert_eq!(dash["administrativo"]["obrigacoes_atrasadas"], 1);
    assert_eq!(dash["administrativo"]["documentos_fiscais"], 1);
}

#[test]
fn reports_csv_pdf_and_csv_models_are_valid() {
    let mut conn = mem();
    demo::seed_demo(&mut conn).unwrap();
    let meta = Meta::load();
    let ref_date = ref_date_from_param(None).unwrap();
    let list = reports::list_reports();
    assert_eq!(list["reports"].as_array().unwrap().len(), 5);
    for (code, title, _) in reports::REPORTS {
        let rep = reports::build_report(&conn, &meta, code, ref_date).unwrap();
        assert_eq!(rep["title"], *title);
        assert_eq!(rep["product_id"], "korvetlia-suite");
        assert!(rep["rows"].as_array().is_some());
        let csv = reports::report_csv(&rep);
        assert!(csv.starts_with('\u{FEFF}'), "CSV deve ter BOM UTF-8");
        assert!(csv.contains(';'));
        let pdf = reports::report_pdf(&rep).unwrap();
        assert!(pdf.starts_with(b"%PDF-1.4"));
        assert!(pdf.ends_with(b"%%EOF\n"), "PDF deve terminar com %%EOF");
        // Opcional: valida leitura pelo pdftotext quando instalado
        let tmp = tempfile::Builder::new().suffix(".pdf").tempfile().unwrap();
        std::fs::write(tmp.path(), &pdf).unwrap();
        if let Ok(out) = std::process::Command::new("pdftotext")
            .arg(tmp.path())
            .arg("-")
            .output()
        {
            if out.status.success() {
                let txt = String::from_utf8_lossy(&out.stdout);
                assert!(
                    txt.contains("KORVETLIA SUITE"),
                    "pdftotext sem título: {txt}"
                );
            }
        }
    }
    let models = reports::csv_models(&meta);
    assert_eq!(models["total"].as_u64().unwrap(), 57);
    let (fname, csv) = reports::csv_model(&meta, "clients").unwrap();
    assert_eq!(fname, "modelo-clients.csv");
    assert!(csv.starts_with('\u{FEFF}'));
    assert!(csv.contains("nome;"));
    assert_eq!(
        reports::csv_model(&meta, "stock_balances")
            .unwrap_err()
            .status,
        400
    );
}

#[test]
fn export_xlsx_injects_new_parity_sheets() {
    let conn = mem();
    let meta = Meta::load();
    create(
        &conn,
        &meta,
        "suppliers",
        json!({"id": "FOR-0001", "razao_social": "Fornecedor X", "situacao": "Ativo"}),
    );
    product(&conn, &meta, "PRD-0001", "P1", 5.0, 10.0);
    create(
        &conn,
        &meta,
        "warehouses",
        json!({"id": "DEP-0001", "nome": "Depósito Central", "tipo": "Depósito", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "quotes",
        json!({"id": "COT-0001", "data": "2026-01-01", "id_fornecedor": "FOR-0001", "id_produto": "PRD-0001", "quantidade": 2, "preco_unitario": 15.0, "status": "Em análise"}),
    );
    let bytes = export_xlsx(&conn, &meta, DataMode::WithData).unwrap();
    let tmp = tempfile::Builder::new().suffix(".xlsx").tempfile().unwrap();
    std::fs::write(tmp.path(), &bytes).unwrap();
    let mut wb = open_workbook_auto(tmp.path()).unwrap();
    assert_eq!(wb.sheet_names().len(), TEMPLATE_SHEETS);
    let quotes = wb.worksheet_range("COM_COTACOES").unwrap();
    let row = quotes
        .rows()
        .skip(4)
        .find(|r| format!("{}", r[0]) == "COT-0001");
    assert!(row.is_some(), "cotação exportada em COM_COTACOES");
    let wh = wb.worksheet_range("EST_DEPOSITOS").unwrap();
    assert!(wh.rows().skip(4).any(|r| format!("{}", r[0]) == "DEP-0001"));
    let cfg = wb.worksheet_range("CFG_DASHBOARD").unwrap();
    assert!(cfg
        .rows()
        .skip(4)
        .any(|r| format!("{}", r[0]) == "CFG_MOEDA"));
    let saldos = wb.worksheet_range("EST_SALDOS_DASHBOARD").unwrap();
    assert!(saldos
        .rows()
        .skip(4)
        .any(|r| format!("{}", r[0]) == "PRD-0001"));
}

#[test]
fn order_and_purchase_sync_generate_installments_and_stock_idempotently() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Cliente Sync");
    product(&conn, &meta, "PRD-0001", "S1", 10.0, 30.0);
    create(
        &conn,
        &meta,
        "suppliers",
        json!({"id": "FOR-0001", "razao_social": "Fornecedor Sync", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0100", "data": "2026-06-10", "id_cliente": "CLI-0001", "status": "Faturado", "parcelas": 3, "primeiro_vencimento": "2026-07-10"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0100", "id_pedido": "PED-0100", "tipo_item": "Produto", "id_produto": "PRD-0001", "quantidade": 10, "preco_unitario": 30.0, "custo_unitario": 10.0}),
    );
    let out = korvetlia_dashboard::domain::sync_order_effects(&conn, "PED-0100", "teste").unwrap();
    assert_eq!(out["titles_created"], 3);
    assert_eq!(out["movements_created"], 1);
    let titles: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM finance_titles WHERE origem = 'Venda' AND id_origem = 'PED-0100'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(titles, 3);
    let sum: i64 = conn
        .query_row(
            "SELECT SUM(valor_original) FROM finance_titles WHERE origem = 'Venda' AND id_origem = 'PED-0100'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(sum, 30000, "soma das parcelas = R$ 300,00 em centavos");
    let movs: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM stock_movements WHERE origem = 'Venda' AND id_origem = 'PED-0100' AND tipo = 'Saída'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(movs, 1);
    // Idempotente
    let again =
        korvetlia_dashboard::domain::sync_order_effects(&conn, "PED-0100", "teste").unwrap();
    assert_eq!(again["titles_created"], 0);
    assert_eq!(again["movements_created"], 0);

    // Compra aprovada gera títulos a pagar; recebida gera entrada de estoque
    create(
        &conn,
        &meta,
        "purchases",
        json!({"id": "CMP-0100", "data_pedido": "2026-06-01", "id_fornecedor": "FOR-0001", "id_produto": "PRD-0001", "quantidade": 20, "preco_unitario": 15.0, "frete": 50.0, "parcelas": 2, "primeiro_vencimento": "2026-07-01", "status": "Recebida", "data_recebimento": "2026-06-05"}),
    );
    let pout =
        korvetlia_dashboard::domain::sync_purchase_effects(&conn, "CMP-0100", "teste").unwrap();
    assert_eq!(pout["titles_created"], 2);
    assert_eq!(pout["movements_created"], 1);
    let psum: i64 = conn
        .query_row(
            "SELECT SUM(valor_original) FROM finance_titles WHERE origem = 'Compra' AND id_origem = 'CMP-0100'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(psum, 35000, "20*15 + 50 = R$ 350,00");
    let p2 =
        korvetlia_dashboard::domain::sync_purchase_effects(&conn, "CMP-0100", "teste").unwrap();
    assert_eq!(p2["titles_created"], 0);
    assert_eq!(p2["movements_created"], 0);
}

#[test]
fn order_effects_reconcile_edits_reversals_and_settled_titles() {
    use korvetlia_dashboard::domain::{clear_order_effects, sync_order_effects};
    use korvetlia_dashboard::entities::{create_entity, update_entity};

    let conn = mem();
    let meta = meta();
    let today = ref_date_from_param(None).unwrap();
    client(&conn, &meta, "CLI-0201", "Cliente Recon");
    product(&conn, &meta, "PRD-0201", "R1", 10.0, 30.0);
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0201", "data": "2026-06-10", "id_cliente": "CLI-0201", "status": "Faturado", "parcelas": 3, "primeiro_vencimento": "2026-07-10"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0201", "id_pedido": "PED-0201", "tipo_item": "Produto", "id_produto": "PRD-0201", "quantidade": 10, "preco_unitario": 30.0, "custo_unitario": 10.0}),
    );
    let first = sync_order_effects(&conn, "PED-0201", "teste").unwrap();
    assert_eq!(first["titles_created"], 3);
    assert_eq!(first["movements_created"], 1);

    // Edição do pedido e do item reconcilia valores e remove parcelas excedentes.
    update_entity(
        &conn,
        &meta,
        "orders",
        "PED-0201",
        &json!({"parcelas": 2}),
        "teste",
        today,
    )
    .unwrap();
    update_entity(
        &conn,
        &meta,
        "order_items",
        "IT-0201",
        &json!({"quantidade": 5}),
        "teste",
        today,
    )
    .unwrap();
    let second = sync_order_effects(&conn, "PED-0201", "teste").unwrap();
    assert_eq!(second["titles_created"], 0);
    assert_eq!(second["titles_updated"], 2);
    assert_eq!(second["titles_deleted"], 1);
    assert_eq!(second["movements_updated"], 1);
    let titles: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM finance_titles WHERE origem = 'Venda' AND id_origem = 'PED-0201'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(titles, 2);
    let sum: i64 = conn
        .query_row(
            "SELECT SUM(valor_original) FROM finance_titles WHERE origem = 'Venda' AND id_origem = 'PED-0201'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(sum, 15000);
    let qty: f64 = conn
        .query_row(
            "SELECT quantidade FROM stock_movements WHERE origem = 'Venda' AND id_origem = 'PED-0201'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert!((qty - 5.0).abs() < 1e-9);

    // Reexecução é idempotente.
    let again = sync_order_effects(&conn, "PED-0201", "teste").unwrap();
    assert_eq!(again["titles_created"], 0);
    assert_eq!(again["titles_updated"], 0);
    assert_eq!(again["titles_deleted"], 0);
    assert_eq!(again["movements_updated"], 0);
    assert_eq!(again["idempotent"], true);

    // Cancelamento remove efeitos não liquidados.
    update_entity(
        &conn,
        &meta,
        "orders",
        "PED-0201",
        &json!({"status": "Cancelado"}),
        "teste",
        today,
    )
    .unwrap();
    let cancelled = sync_order_effects(&conn, "PED-0201", "teste").unwrap();
    assert_eq!(cancelled["titles_deleted"], 2);
    assert_eq!(cancelled["movements_deleted"], 1);
    let left: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM finance_titles WHERE origem = 'Venda' AND id_origem = 'PED-0201'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(left, 0);

    // Título já liquidado não é apagado: é cancelado para preservar histórico.
    let _ = update_entity(
        &conn,
        &meta,
        "orders",
        "PED-0201",
        &json!({"status": "Faturado", "parcelas": 1}),
        "teste",
        today,
    )
    .unwrap();
    sync_order_effects(&conn, "PED-0201", "teste").unwrap();
    let title_id = "TIT-PED-0201-01";
    create_entity(
        &conn,
        &meta,
        "settlements",
        &json!({"id": "LIQ-0201", "id_titulo": title_id, "data": "2026-07-01", "valor": 150.0}),
        "teste",
    )
    .unwrap();
    let _ = update_entity(
        &conn,
        &meta,
        "orders",
        "PED-0201",
        &json!({"status": "Cancelado"}),
        "teste",
        today,
    )
    .unwrap();
    let settled = sync_order_effects(&conn, "PED-0201", "teste").unwrap();
    assert_eq!(settled["titles_cancelled"], 1);
    let cancelled_flag: i64 = conn
        .query_row(
            "SELECT cancelado FROM finance_titles WHERE id = ?1",
            [title_id],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(cancelled_flag, 1);

    // Limpeza explícita (usada ao excluir o pedido) remove o restante.
    conn.execute("DELETE FROM order_items WHERE id_pedido = 'PED-0201'", [])
        .unwrap();
    conn.execute("DELETE FROM orders WHERE id = 'PED-0201'", [])
        .unwrap();
    let cleared = clear_order_effects(&conn, "PED-0201", "teste").unwrap();
    assert_eq!(cleared["movements_deleted"], 0);
    let movs: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM stock_movements WHERE origem = 'Venda' AND id_origem = 'PED-0201'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(movs, 0);
}

#[test]
fn purchase_effects_reconcile_edits_reversals_and_deletion() {
    use korvetlia_dashboard::domain::{clear_purchase_effects, sync_purchase_effects};
    use korvetlia_dashboard::entities::update_entity;

    let conn = mem();
    let meta = meta();
    let today = ref_date_from_param(None).unwrap();
    product(&conn, &meta, "PRD-0202", "R2", 15.0, 30.0);
    create(
        &conn,
        &meta,
        "suppliers",
        json!({"id": "FOR-0202", "razao_social": "Fornecedor Recon", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "purchases",
        json!({"id": "CMP-0202", "data_pedido": "2026-06-01", "id_fornecedor": "FOR-0202", "id_produto": "PRD-0202", "quantidade": 20, "preco_unitario": 15.0, "frete": 50.0, "parcelas": 2, "primeiro_vencimento": "2026-07-01", "status": "Recebida", "data_recebimento": "2026-06-05"}),
    );
    let first = sync_purchase_effects(&conn, "CMP-0202", "teste").unwrap();
    assert_eq!(first["titles_created"], 2);
    assert_eq!(first["movements_created"], 1);

    update_entity(
        &conn,
        &meta,
        "purchases",
        "CMP-0202",
        &json!({"quantidade": 10, "frete": 0, "parcelas": 1}),
        "teste",
        today,
    )
    .unwrap();
    let second = sync_purchase_effects(&conn, "CMP-0202", "teste").unwrap();
    assert_eq!(second["titles_created"], 0);
    assert_eq!(second["titles_updated"], 1);
    assert_eq!(second["titles_deleted"], 1);
    assert_eq!(second["movements_updated"], 1);
    let sum: i64 = conn
        .query_row(
            "SELECT SUM(valor_original) FROM finance_titles WHERE origem = 'Compra' AND id_origem = 'CMP-0202'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(sum, 15000);
    let (qty, cost): (f64, i64) = conn
        .query_row(
            "SELECT quantidade, custo_unitario FROM stock_movements WHERE origem = 'Compra' AND id_origem = 'CMP-0202'",
            [],
            |r| Ok((r.get(0)?, r.get(1)?)),
        )
        .unwrap();
    assert!((qty - 10.0).abs() < 1e-9);
    assert_eq!(cost, 1500);

    let again = sync_purchase_effects(&conn, "CMP-0202", "teste").unwrap();
    assert_eq!(again["idempotent"], true);

    // Cancelar compra remove efeitos não liquidados.
    update_entity(
        &conn,
        &meta,
        "purchases",
        "CMP-0202",
        &json!({"status": "Cancelada"}),
        "teste",
        today,
    )
    .unwrap();
    let cancelled = sync_purchase_effects(&conn, "CMP-0202", "teste").unwrap();
    assert_eq!(cancelled["titles_deleted"], 1);
    assert_eq!(cancelled["movements_deleted"], 1);
    let remaining: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM stock_movements WHERE origem = 'Compra' AND id_origem = 'CMP-0202'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(remaining, 0);

    // Limpeza usada ao excluir a compra.
    conn.execute("DELETE FROM purchases WHERE id = 'CMP-0202'", [])
        .unwrap();
    let cleared = clear_purchase_effects(&conn, "CMP-0202", "teste").unwrap();
    assert_eq!(cleared["titles_deleted"], 0);
    let titles: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM finance_titles WHERE origem = 'Compra' AND id_origem = 'CMP-0202'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(titles, 0);
}

#[test]
fn stock_count_adjustment_is_idempotent_and_reversible() {
    use korvetlia_dashboard::domain::{clear_stock_count_effect, sync_stock_count_effect};
    use korvetlia_dashboard::entities::update_entity;

    let conn = mem();
    let meta = meta();
    let today = ref_date_from_param(None).unwrap();
    product(&conn, &meta, "PRD-0203", "R3", 2.0, 5.0);
    create(
        &conn,
        &meta,
        "warehouses",
        json!({"id": "DEP-0203", "nome": "Depósito Recon", "tipo": "Depósito", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "stock_counts",
        json!({"id": "INV-0203", "data": "2026-06-01", "id_deposito": "DEP-0203", "id_produto": "PRD-0203", "qtd_sistema": 10, "qtd_contada": 7, "custo_unitario": 2.0, "status": "Pendente"}),
    );
    let pending = sync_stock_count_effect(&conn, "INV-0203", "teste").unwrap();
    assert_eq!(pending["movements_created"], 0);

    update_entity(
        &conn,
        &meta,
        "stock_counts",
        "INV-0203",
        &json!({"status": "Ajustado"}),
        "teste",
        today,
    )
    .unwrap();
    let adjusted = sync_stock_count_effect(&conn, "INV-0203", "teste").unwrap();
    assert_eq!(adjusted["movements_created"], 1);
    let (tipo, qty, dep): (String, f64, String) = conn
        .query_row(
            "SELECT tipo, quantidade, id_deposito FROM stock_movements WHERE id = 'MOV-INV-0203-AJ'",
            [],
            |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)),
        )
        .unwrap();
    assert_eq!(tipo, "Ajuste negativo");
    assert!((qty - 3.0).abs() < 1e-9);
    assert_eq!(dep, "DEP-0203");

    let again = sync_stock_count_effect(&conn, "INV-0203", "teste").unwrap();
    assert_eq!(again["movements_created"], 0);
    assert_eq!(again["movements_updated"], 0);
    assert_eq!(again["idempotent"], true);

    // Reabrir/cancelar remove o ajuste; reajustar recria sem duplicar.
    update_entity(
        &conn,
        &meta,
        "stock_counts",
        "INV-0203",
        &json!({"status": "Cancelado"}),
        "teste",
        today,
    )
    .unwrap();
    let cancelled = sync_stock_count_effect(&conn, "INV-0203", "teste").unwrap();
    assert_eq!(cancelled["movements_deleted"], 1);
    update_entity(
        &conn,
        &meta,
        "stock_counts",
        "INV-0203",
        &json!({"status": "Ajustado", "qtd_contada": 12}),
        "teste",
        today,
    )
    .unwrap();
    let readjusted = sync_stock_count_effect(&conn, "INV-0203", "teste").unwrap();
    assert_eq!(readjusted["movements_created"], 1);
    let (tipo2, qty2): (String, f64) = conn
        .query_row(
            "SELECT tipo, quantidade FROM stock_movements WHERE id = 'MOV-INV-0203-AJ'",
            [],
            |r| Ok((r.get(0)?, r.get(1)?)),
        )
        .unwrap();
    assert_eq!(tipo2, "Ajuste positivo");
    assert!((qty2 - 2.0).abs() < 1e-9);

    let cleared = clear_stock_count_effect(&conn, "INV-0203", "teste").unwrap();
    assert_eq!(cleared["movements_deleted"], 1);
    let left: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM stock_movements WHERE id = 'MOV-INV-0203-AJ'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(left, 0);
}

#[test]
fn production_completion_generates_consumption_and_output_movements() {
    use korvetlia_dashboard::domain::{clear_production_effects, sync_production_effects};
    use korvetlia_dashboard::entities::update_entity;

    let conn = mem();
    let meta = meta();
    let today = ref_date_from_param(None).unwrap();
    product(&conn, &meta, "PRD-0204", "MP", 5.0, 10.0);
    product(&conn, &meta, "PRD-0205", "PA", 1.0, 20.0);
    create(
        &conn,
        &meta,
        "warehouses",
        json!({"id": "DEP-0204", "nome": "Fábrica", "tipo": "Fábrica", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "bom_items",
        json!({"id": "FIC-0204", "id_produto": "PRD-0205", "id_componente": "PRD-0204", "quantidade_por_unidade": 2, "perda_percentual": 0.1, "unidade": "UN"}),
    );
    create(
        &conn,
        &meta,
        "production_orders",
        json!({"id": "OP-0204", "data_abertura": "2026-06-01", "id_produto": "PRD-0205", "quantidade_planejada": 10, "quantidade_produzida": 5, "status": "Em produção", "id_deposito": "DEP-0204", "custo_mao_obra": 10.0, "custo_outros": 5.0}),
    );
    let before = sync_production_effects(&conn, "OP-0204", "teste").unwrap();
    assert_eq!(before["movements_created"], 0);

    update_entity(
        &conn,
        &meta,
        "production_orders",
        "OP-0204",
        &json!({"status": "Concluída", "data_conclusao": "2026-06-10"}),
        "teste",
        today,
    )
    .unwrap();
    let first = sync_production_effects(&conn, "OP-0204", "teste").unwrap();
    assert_eq!(first["movements_created"], 2);
    let pf: (String, f64, i64, String) = conn
        .query_row(
            "SELECT tipo, quantidade, custo_unitario, id_produto FROM stock_movements WHERE id = 'MOV-OP-0204-PF'",
            [],
            |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?, r.get(3)?)),
        )
        .unwrap();
    assert_eq!(pf.0, "Entrada");
    assert!((pf.1 - 5.0).abs() < 1e-9);
    assert_eq!(pf.2, 300, "custo total 15,00 / 5 unidades = 3,00");
    assert_eq!(pf.3, "PRD-0205");
    let mp: (String, f64, String) = conn
        .query_row(
            "SELECT tipo, quantidade, id_produto FROM stock_movements WHERE id = 'MOV-OP-0204-MP-01'",
            [],
            |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)),
        )
        .unwrap();
    assert_eq!(mp.0, "Saída");
    assert!((mp.1 - 11.0).abs() < 1e-9, "BOM 2 * 1,1 * 5 = 11");
    assert_eq!(mp.2, "PRD-0204");

    let again = sync_production_effects(&conn, "OP-0204", "teste").unwrap();
    assert_eq!(again["movements_created"], 0);
    assert_eq!(again["movements_updated"], 0);
    assert_eq!(again["idempotent"], true);

    // Consumo real registrado passa a determinar a baixa e o custo do acabado.
    create(
        &conn,
        &meta,
        "production_consumptions",
        json!({"id": "CON-0204", "data": "2026-06-09", "id_ordem": "OP-0204", "id_componente": "PRD-0204", "quantidade": 8, "custo_unitario": 5.0}),
    );
    let with_consumption = sync_production_effects(&conn, "OP-0204", "teste").unwrap();
    assert_eq!(with_consumption["movements_updated"], 2);
    let mp_qty: f64 = conn
        .query_row(
            "SELECT quantidade FROM stock_movements WHERE id = 'MOV-OP-0204-MP-01'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert!((mp_qty - 8.0).abs() < 1e-9);
    let pf_cost: i64 = conn
        .query_row(
            "SELECT custo_unitario FROM stock_movements WHERE id = 'MOV-OP-0204-PF'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(pf_cost, 1100, "(8*5 + 15) / 5 = 11,00");

    // Cancelar/concluir novamente recreia sem duplicar.
    update_entity(
        &conn,
        &meta,
        "production_orders",
        "OP-0204",
        &json!({"status": "Cancelada"}),
        "teste",
        today,
    )
    .unwrap();
    let cancelled = sync_production_effects(&conn, "OP-0204", "teste").unwrap();
    assert_eq!(cancelled["movements_deleted"], 2);
    update_entity(
        &conn,
        &meta,
        "production_orders",
        "OP-0204",
        &json!({"status": "Concluída"}),
        "teste",
        today,
    )
    .unwrap();
    let redo = sync_production_effects(&conn, "OP-0204", "teste").unwrap();
    assert_eq!(redo["movements_created"], 2);
    let cleared = clear_production_effects(&conn, "OP-0204", "teste").unwrap();
    assert_eq!(cleared["movements_deleted"], 2);
}
