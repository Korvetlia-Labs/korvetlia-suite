//! Testes de CRUD genérico, validações, regras derivadas e dashboard.

mod common;
use common::*;
use korvetlia_dashboard::db::{applied_migrations, load_config};
use korvetlia_dashboard::domain::{self, dashboard};
use korvetlia_dashboard::entities::{
    create_entity, delete_entity, entity_options, get_entity, list_entity, update_entity,
};
use korvetlia_dashboard::error::AppError;
use serde_json::json;

fn d(s: &str) -> chrono::NaiveDate {
    chrono::NaiveDate::parse_from_str(s, "%Y-%m-%d").unwrap()
}

#[test]
fn migrations_are_versioned_and_seeded() {
    let conn = mem();
    let migs = applied_migrations(&conn).unwrap();
    let versions: Vec<i64> = migs
        .iter()
        .map(|m| m["version"].as_i64().unwrap())
        .collect();
    assert_eq!(versions, vec![1, 2, 3, 4, 5, 6]);
    let meta = meta();
    assert_eq!(meta.entity_names().len(), 58);
    assert_eq!(meta.modules.len(), 15);
    // Config e pipeline semeados
    let cfg = load_config(&conn).unwrap();
    assert!((cfg["CFG_ABC_A"] - 0.8).abs() < 1e-9);
    assert!((cfg["CFG_JUROS_MORA"] - 0.02).abs() < 1e-9);
    let stages = list_entity(
        &conn,
        &meta,
        "pipeline_stages",
        &[],
        d("2026-06-15"),
        None,
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(stages["total"], 6);
    // Reabrir migrações é idempotente
    let mut conn2 = mem();
    korvetlia_dashboard::db::migrate(&mut conn2, &meta).unwrap();
    assert_eq!(applied_migrations(&conn2).unwrap().len(), 6);
}

#[test]
fn crud_lifecycle_ids_and_validation() {
    let conn = mem();
    let meta = meta();
    // IDs automáticos sequenciais e estáveis
    let a = create(
        &conn,
        &meta,
        "clients",
        json!({"tipo_pessoa": "Pessoa Física", "nome": "Ana", "data_cadastro": "2026-01-01"}),
    );
    let b = create(
        &conn,
        &meta,
        "clients",
        json!({"tipo_pessoa": "Pessoa Física", "nome": "Beto", "data_cadastro": "2026-01-02"}),
    );
    assert_eq!(a["id"], "CLI-0001");
    assert_eq!(b["id"], "CLI-0002");
    assert_eq!(a["situacao"], "Ativo");

    // Obrigatório ausente
    let err = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa": "Pessoa Física"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    let details = err.details.unwrap();
    let fields: Vec<&str> = details
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|d| d["field"].as_str())
        .collect();
    assert!(fields.contains(&"nome") && fields.contains(&"data_cadastro"));

    // Tipo inválido
    let err = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa": "Pessoa Física", "nome": 123, "data_cadastro": "2026-01-01"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    // Data inválida
    let err = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa": "Pessoa Física", "nome": "X", "data_cadastro": "31/02/2026"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    // Opção fora da lista
    let err = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa": "ET", "nome": "X", "data_cadastro": "2026-01-01"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    // E-mail inválido
    let err = create_entity(&conn, &meta, "clients", &json!({"tipo_pessoa": "Pessoa Física", "nome": "X", "data_cadastro": "2026-01-01", "email": "invalido"}), "t").unwrap_err();
    assert_eq!(err.status, 422);
    // Campo desconhecido / derivado
    let err = create_entity(&conn, &meta, "clients", &json!({"tipo_pessoa": "Pessoa Física", "nome": "X", "data_cadastro": "2026-01-01", "receita_total": 10}), "t").unwrap_err();
    assert_eq!(err.status, 422);
    // FK inexistente
    let err = create_entity(
        &conn,
        &meta,
        "orders",
        &json!({"data": "2026-01-01", "id_cliente": "CLI-9999", "status": "Orçamento"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    assert!(err
        .details
        .unwrap()
        .to_string()
        .contains("Referência inexistente"));

    // ID duplicado
    let err = create_entity(&conn, &meta, "clients", &json!({"id": "CLI-0001", "tipo_pessoa": "Pessoa Física", "nome": "Dup", "data_cadastro": "2026-01-01"}), "t").unwrap_err();
    assert_eq!(err.status, 409);

    // Update parcial + campo obrigatório vazio
    let upd = update_entity(
        &conn,
        &meta,
        "clients",
        "CLI-0001",
        &json!({"cidade": "Recife", "uf": "PE"}),
        "t",
        d("2026-06-15"),
    )
    .unwrap();
    assert_eq!(upd["cidade"], "Recife");
    assert_eq!(upd["nome"], "Ana");
    let err = update_entity(
        &conn,
        &meta,
        "clients",
        "CLI-0001",
        &json!({"nome": ""}),
        "t",
        d("2026-06-15"),
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    let err = update_entity(
        &conn,
        &meta,
        "clients",
        "CLI-0001",
        &json!({"id": "CLI-9999"}),
        "t",
        d("2026-06-15"),
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    let err = update_entity(
        &conn,
        &meta,
        "clients",
        "CLI-9999",
        &json!({"nome": "Z"}),
        "t",
        d("2026-06-15"),
    )
    .unwrap_err();
    assert_eq!(err.status, 404);

    // Delete + auditoria
    delete_entity(&conn, &meta, "clients", "CLI-0002", "t").unwrap();
    assert_eq!(
        get_entity(&conn, &meta, "clients", "CLI-0002", d("2026-06-15"))
            .unwrap_err()
            .status,
        404
    );
    let audit_n: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM audit_log WHERE entidade = 'clients'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert!(audit_n >= 3);

    // Config CFG_* pode ser editada, mas não excluída
    let cfg = update_entity(
        &conn,
        &meta,
        "settings",
        "CFG_ABC_A",
        &json!({"valor": "0.75"}),
        "t",
        d("2026-06-15"),
    )
    .unwrap();
    assert_eq!(cfg["valor"], "0.75");
    let err = delete_entity(&conn, &meta, "settings", "CFG_ABC_A", "t").unwrap_err();
    assert_eq!(err.status, 409);

    // Listagem: busca, filtro, ordenação e paginação
    let _ = client(&conn, &meta, "CLI-0003", "Carlos Souza");
    let _ = client(&conn, &meta, "CLI-0004", "Carla Dias");
    let res = list_entity(
        &conn,
        &meta,
        "clients",
        &[],
        d("2026-06-15"),
        Some("carl"),
        Some("nome:desc"),
        1,
        0,
    )
    .unwrap();
    assert_eq!(res["total"], 2);
    assert_eq!(res["items"].as_array().unwrap().len(), 1);
    assert_eq!(res["items"][0]["nome"], "Carlos Souza");
    let res2 = list_entity(
        &conn,
        &meta,
        "clients",
        &[("uf".into(), "PE".into())],
        d("2026-06-15"),
        None,
        None,
        50,
        0,
    )
    .unwrap();
    assert_eq!(res2["total"], 1);
    assert_eq!(res2["items"][0]["id"], "CLI-0001");
    let err = list_entity(
        &conn,
        &meta,
        "clients",
        &[],
        d("2026-06-15"),
        None,
        Some("inexistente:asc"),
        10,
        0,
    )
    .unwrap_err();
    assert_eq!(err.status, 400);

    // Opções para selects de referência
    let opts = entity_options(&conn, &meta, "clients", 50).unwrap();
    assert_eq!(opts["items"].as_array().unwrap().len(), 3);

    // Entidade virtual é somente leitura
    let err = create_entity(&conn, &meta, "stock_balances", &json!({}), "t").unwrap_err();
    assert_eq!(err.status, 405);
    // Entidade inexistente
    assert_eq!(
        create_entity(&conn, &meta, "nao_existe", &json!({}), "t")
            .unwrap_err()
            .status,
        404
    );
}

#[test]
fn money_is_stored_in_integer_cents_and_rounds_half_away_from_zero() {
    let conn = mem();
    let meta = meta();
    let p = create(
        &conn,
        &meta,
        "products",
        json!({"id": "P1", "codigo": "A1", "descricao": "X", "unidade": "UN", "preco_custo": 45.555, "preco_venda": 89.995, "situacao": "Ativo"}),
    );
    assert_eq!(p["preco_custo"], 45.56);
    assert_eq!(p["preco_venda"], 90.0);
    let raw: i64 = conn
        .query_row(
            "SELECT preco_custo FROM products WHERE id = 'P1'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(raw, 4556);
    let raw2: i64 = conn
        .query_row(
            "SELECT preco_venda FROM products WHERE id = 'P1'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(raw2, 9000);
    // Aceita string pt-BR na importação/entrada
    let p2 = create(
        &conn,
        &meta,
        "products",
        json!({"id": "P2", "codigo": "A2", "descricao": "Y", "unidade": "UN", "preco_custo": "1.234,56", "preco_venda": "2,50", "situacao": "Ativo"}),
    );
    assert_eq!(p2["preco_custo"], 1234.56);
    assert_eq!(p2["preco_venda"], 2.5);
    // Margem e markup derivados
    assert!((p2["margem_bruta"].as_f64().unwrap() - (250.0 - 123456.0) / 250.0).abs() < 1e-6);
}

#[test]
fn order_totals_are_derived_from_items() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Cliente Teste");
    product(&conn, &meta, "P1", "SKU1", 40.0, 100.0);
    product(&conn, &meta, "P2", "SKU2", 20.0, 50.0);
    create(
        &conn,
        &meta,
        "services",
        json!({"id": "S1", "codigo": "S1", "descricao": "Serviço", "preco_base": 200, "custo_base": 80, "situacao": "Ativo"}),
    );

    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0001", "data": "2026-06-01", "id_cliente": "CLI-0001", "status": "Faturado", "desconto_extra": 10, "comissao_perc": 0.10}),
    );
    let empty = get(&conn, &meta, "orders", "PED-0001");
    assert_eq!(empty["receita_liquida"], 0.0);
    assert_eq!(empty["quantidade_itens"], 0);

    let i1 = create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0001", "id_pedido": "PED-0001", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 2, "preco_unitario": 100, "desconto_pct": 0.10}),
    );
    assert_eq!(i1["receita_bruta"], 200.0);
    assert_eq!(i1["desconto"], 20.0);
    assert_eq!(i1["receita_liquida"], 180.0);
    assert_eq!(i1["custo_total"], 80.0);
    assert_eq!(i1["lucro_bruto"], 100.0);
    assert!((i1["margem_bruta"].as_f64().unwrap() - 100.0 / 180.0).abs() < 1e-9);

    // custo_unitario vazio => usa custo do cadastro (P2 = 20); comissao vazia => 10% do pedido
    let i2 = create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0002", "id_pedido": "PED-0001", "tipo_item": "Produto", "id_produto": "P2", "quantidade": 3, "preco_unitario": 50, "desconto_valor": 5}),
    );
    assert_eq!(i2["receita_liquida"], 145.0);
    assert_eq!(i2["custo_total"], 60.0);
    assert_eq!(i2["lucro_bruto"], 85.0);

    // Serviço com custo explícito e comissão própria
    let i3 = create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0003", "id_pedido": "PED-0001", "tipo_item": "Serviço", "id_servico": "S1", "quantidade": 1, "preco_unitario": 200, "custo_unitario": 90, "comissao_pct": 0.05}),
    );
    assert_eq!(i3["custo_total"], 90.0);

    let o = get(&conn, &meta, "orders", "PED-0001");
    assert_eq!(o["quantidade_itens"], 3);
    assert_eq!(o["receita_bruta"], 550.0);
    assert_eq!(o["descontos"], 35.0); // 20 + 5 + 10 (extra)
    assert_eq!(o["receita_liquida"], 515.0);
    assert_eq!(o["custo_total"], 230.0);
    assert_eq!(o["lucro_bruto"], 285.0);
    assert!((o["margem_bruta"].as_f64().unwrap() - 285.0 / 515.0).abs() < 1e-9);
    assert_eq!(o["comissao_valor"], 42.5); // 18 + 14.5 + 10
                                           // Totais não são persistidos: não existem colunas para eles
    let cols = korvetlia_dashboard::entities::table_columns(&conn, "orders").unwrap();
    assert!(!cols.contains(&"receita_liquida".to_string()));

    // Cliente derivado (apenas pedidos Faturado/Entregue contam)
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0002", "data": "2026-06-02", "id_cliente": "CLI-0001", "status": "Orçamento"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0004", "id_pedido": "PED-0002", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 10, "preco_unitario": 100}),
    );
    let cli = get(&conn, &meta, "clients", "CLI-0001");
    assert_eq!(cli["total_pedidos"], 1);
    assert_eq!(cli["receita_total"], 515.0);
    assert_eq!(cli["ticket_medio"], 515.0);
    assert_eq!(cli["ultima_compra"], "2026-06-01");

    // Não é possível excluir cliente com pedidos (FK RESTRICT)
    let err = delete_entity(&conn, &meta, "clients", "CLI-0001", "t").unwrap_err();
    assert_eq!(err.status, 409);
}

#[test]
fn stock_balances_are_derived_from_movements_only() {
    let conn = mem();
    let meta = meta();
    product(&conn, &meta, "P1", "SKU1", 40.0, 100.0);
    let _ = update_entity(
        &conn,
        &meta,
        "products",
        "P1",
        &json!({"estoque_minimo": 15}),
        "t",
        d("2026-06-15"),
    )
    .unwrap();

    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M1", "data": "2026-06-01", "tipo": "Saldo inicial", "id_produto": "P1", "quantidade": 10, "custo_unitario": 40}),
    );
    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M2", "data": "2026-06-02", "tipo": "Entrada", "id_produto": "P1", "quantidade": 5, "custo_unitario": 46}),
    );
    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M3", "data": "2026-06-03", "tipo": "Saída", "id_produto": "P1", "quantidade": 3}),
    );
    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M4", "data": "2026-06-04", "tipo": "Perda", "id_produto": "P1", "quantidade": 1}),
    );
    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M5", "data": "2026-06-05", "tipo": "Ajuste positivo", "id_produto": "P1", "quantidade": 2}),
    );
    let tr = create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M6", "data": "2026-06-06", "tipo": "Transferência", "id_produto": "P1", "quantidade": 7}),
    );
    assert_eq!(tr["efeito_saldo"], 0.0);

    // saldo = 10 + 5 - 3 - 1 + 2 = 13; custo médio = (10*40 + 5*46) / 15 = 42
    let p = get(&conn, &meta, "products", "P1");
    assert_eq!(p["estoque_atual"], 13.0);
    assert_eq!(p["custo_medio"], 42.0);
    assert_eq!(p["valor_estoque"], 546.0);
    assert_eq!(p["status_estoque"], "Abaixo do mínimo");

    let balances = domain::all_stock_balances(&conn).unwrap();
    assert_eq!(balances.len(), 1);
    assert_eq!(balances[0]["saldo_atual"], 13.0);
    assert_eq!(balances[0]["valor_estoque"], 546.0);
    assert_eq!(balances[0]["total_entradas"], 17.0);
    assert_eq!(balances[0]["total_saidas"], 4.0);

    // Entidade virtual via API (somente leitura)
    let list = list_entity(
        &conn,
        &meta,
        "stock_balances",
        &[],
        d("2026-06-15"),
        Some("sku1"),
        None,
        10,
        0,
    )
    .unwrap();
    assert_eq!(list["total"], 1);
    let one = get_entity(&conn, &meta, "stock_balances", "P1", d("2026-06-15")).unwrap();
    assert_eq!(one["saldo_atual"], 13.0);

    // Se um movimento é removido, o saldo muda (não há saldo editável)
    delete_entity(&conn, &meta, "stock_movements", "M6", "t").unwrap();
    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M7", "data": "2026-06-07", "tipo": "Saída", "id_produto": "P1", "quantidade": 10}),
    );
    let p = get(&conn, &meta, "products", "P1");
    assert_eq!(p["estoque_atual"], 3.0);
    assert_eq!(p["status_estoque"], "Abaixo do mínimo");
    // Produto com movimentos não pode ser excluído
    assert_eq!(
        delete_entity(&conn, &meta, "products", "P1", "t")
            .unwrap_err()
            .status,
        409
    );
    // Excluir movimento que não existe
    assert_eq!(
        delete_entity(&conn, &meta, "stock_movements", "M9", "t")
            .unwrap_err()
            .status,
        404
    );
}

#[test]
fn crm_pipeline_probability_and_weighted_value() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Convertido");
    create(
        &conn,
        &meta,
        "leads",
        json!({"id": "L1", "data_entrada": "2026-06-01", "nome": "Lead Um", "origem": "Site", "estagio": "Proposta", "situacao": "Aberto", "valor_potencial": 1000}),
    );
    create(
        &conn,
        &meta,
        "leads",
        json!({"id": "L2", "data_entrada": "2026-06-05", "nome": "Lead Dois", "origem": "Site", "estagio": "Negociação", "situacao": "Qualificado", "valor_potencial": 2000}),
    );
    create(
        &conn,
        &meta,
        "leads",
        json!({"id": "L3", "data_entrada": "2026-05-01", "nome": "Lead Três", "origem": "Site", "estagio": "Diagnóstico", "situacao": "Em andamento", "valor_potencial": 500, "data_conversao": "2026-05-20"}),
    );
    create(
        &conn,
        &meta,
        "leads",
        json!({"id": "L4", "data_entrada": "2026-05-10", "nome": "Lead Quatro", "origem": "Site", "estagio": "Ganho", "situacao": "Convertido", "valor_potencial": 3000, "data_conversao": "2026-05-25", "id_cliente": "CLI-0001"}),
    );

    let l1 = get_entity(&conn, &meta, "leads", "L1", d("2026-06-15")).unwrap();
    assert_eq!(l1["probabilidade"], 0.5);
    assert_eq!(l1["valor_ponderado"], 500.0);
    assert_eq!(l1["dias_em_aberto"], 14);
    let l2 = get_entity(&conn, &meta, "leads", "L2", d("2026-06-15")).unwrap();
    assert_eq!(l2["valor_ponderado"], 1500.0);
    // Estágio fora do pipeline_stages usa o parâmetro CFG_PIPELINE_PROBABILIDADES (Diagnóstico = 0.40)
    let l3 = get_entity(&conn, &meta, "leads", "L3", d("2026-06-15")).unwrap();
    assert!((l3["probabilidade"].as_f64().unwrap() - 0.40).abs() < 1e-9);
    assert_eq!(l3["valor_ponderado"], 200.0);
    assert_eq!(l3["dias_em_aberto"], 45); // em andamento: conta até a data de referência
    let l4 = get_entity(&conn, &meta, "leads", "L4", d("2026-06-15")).unwrap();
    assert_eq!(l4["probabilidade"], 1.0);
    assert_eq!(l4["valor_ponderado"], 3000.0);
    assert_eq!(l4["dias_em_aberto"], 15); // convertido: usa data_conversao

    let stage = get_entity(&conn, &meta, "pipeline_stages", "PIPE-03", d("2026-06-15")).unwrap();
    assert_eq!(stage["estagio"], "Proposta");
    assert_eq!(stage["qtd_leads"], 1);
    assert_eq!(stage["valor_potencial"], 1000.0);
    assert_eq!(stage["valor_ponderado"], 500.0);

    // Alterar a probabilidade do estágio altera o valor ponderado do lead (derivado)
    update_entity(
        &conn,
        &meta,
        "pipeline_stages",
        "PIPE-03",
        &json!({"probabilidade": 0.6}),
        "t",
        d("2026-06-15"),
    )
    .unwrap();
    let l1b = get_entity(&conn, &meta, "leads", "L1", d("2026-06-15")).unwrap();
    assert_eq!(l1b["valor_ponderado"], 600.0);
}

#[test]
fn finance_partial_settlements_status_aging_and_accounts() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Cliente");
    create(
        &conn,
        &meta,
        "finance_categories",
        json!({"id": "CAT1", "nome": "Serviços", "grupo": "Receita", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "finance_accounts",
        json!({"id": "CTA1", "nome": "Caixa", "tipo": "Caixa", "saldo_inicial": 1000, "situacao": "Ativo"}),
    );
    let refd = d("2026-06-15");

    // Título vencido há 10 dias, com liquidação parcial
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "T1", "tipo": "Receber", "descricao": "Serviço", "id_cliente": "CLI-0001", "id_categoria": "CAT1", "data_emissao": "2026-05-25", "vencimento": "2026-06-05", "valor_original": 1000}),
    );
    let t1 = get_entity(&conn, &meta, "finance_titles", "T1", refd).unwrap();
    assert_eq!(t1["situacao"], "Vencido");
    assert_eq!(t1["dias_atraso"], 10);
    assert_eq!(t1["faixa_aging"], "1 a 30 dias");
    assert_eq!(t1["saldo"], 1000.0);
    assert_eq!(t1["juros_multa_est"], 26.67); // 1000 * (2% multa + 2%*10/30 mora)
    assert_eq!(t1["grupo_categoria"], "Receita");
    assert_eq!(t1["contraparte"], "Cliente");

    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "S1", "id_titulo": "T1", "data": "2026-06-10", "valor": 400, "id_conta": "CTA1", "forma_pagamento": "Pix"}),
    );
    let t1b = get_entity(&conn, &meta, "finance_titles", "T1", refd).unwrap();
    assert_eq!(t1b["valor_liquidado"], 400.0);
    assert_eq!(t1b["saldo"], 600.0);
    assert_eq!(t1b["situacao"], "Vencido"); // parcial e vencido => Vencido
    let s1 = get_entity(&conn, &meta, "settlements", "S1", refd).unwrap();
    assert_eq!(s1["tipo_titulo"], "Receber");

    // Título futuro: Em aberto -> Parcial -> Recebido; depois consultado como Vencido em data futura
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "T2", "tipo": "Receber", "descricao": "Futuro", "id_categoria": "CAT1", "data_emissao": "2026-06-10", "vencimento": "2026-06-30", "valor_original": 500}),
    );
    let t2 = get_entity(&conn, &meta, "finance_titles", "T2", refd).unwrap();
    assert_eq!(t2["situacao"], "Em aberto");
    assert_eq!(t2["faixa_aging"], "A vencer");
    assert_eq!(t2["dias_atraso"], 0);
    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "S2", "id_titulo": "T2", "data": "2026-06-12", "valor": 200, "id_conta": "CTA1"}),
    );
    assert_eq!(
        get_entity(&conn, &meta, "finance_titles", "T2", refd).unwrap()["situacao"],
        "Parcial"
    );
    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "S3", "id_titulo": "T2", "data": "2026-06-13", "valor": 300, "id_conta": "CTA1"}),
    );
    let t2p = get_entity(&conn, &meta, "finance_titles", "T2", refd).unwrap();
    assert_eq!(t2p["situacao"], "Recebido");
    assert_eq!(t2p["saldo"], 0.0);
    assert_eq!(t2p["faixa_aging"], "Liquidado");
    // Em 2026-07-05 o título pago continua Recebido
    assert_eq!(
        get_entity(&conn, &meta, "finance_titles", "T2", d("2026-07-05")).unwrap()["situacao"],
        "Recebido"
    );
    // Sem liquidação, em 2026-07-05 estaria vencido (31 a 60 dias)
    let t2_future = get_entity(&conn, &meta, "finance_titles", "T2", d("2026-07-05")).unwrap();
    assert_eq!(t2_future["situacao"], "Recebido");
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "T3", "tipo": "Pagar", "descricao": "Despesa", "id_categoria": "CAT1", "data_emissao": "2026-05-01", "vencimento": "2026-05-15", "valor_original": 300}),
    );
    let t3 = get_entity(&conn, &meta, "finance_titles", "T3", refd).unwrap();
    assert_eq!(t3["situacao"], "Vencido");
    assert_eq!(t3["dias_atraso"], 31);
    assert_eq!(t3["faixa_aging"], "31 a 60 dias");
    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "S4", "id_titulo": "T3", "data": "2026-06-14", "valor": 300, "id_conta": "CTA1"}),
    );
    assert_eq!(
        get_entity(&conn, &meta, "finance_titles", "T3", refd).unwrap()["situacao"],
        "Pago"
    );

    // Cancelado
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "T4", "tipo": "Receber", "descricao": "Cancelado", "data_emissao": "2026-06-01", "vencimento": "2026-06-01", "valor_original": 100, "cancelado": true}),
    );
    let t4 = get_entity(&conn, &meta, "finance_titles", "T4", refd).unwrap();
    assert_eq!(t4["situacao"], "Cancelado");
    assert_eq!(t4["dias_atraso"], 0);

    // Desconto/juros/multa compõem o valor atual
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "T5", "tipo": "Receber", "descricao": "Com encargos", "data_emissao": "2026-06-01", "vencimento": "2026-07-01", "valor_original": 100, "desconto": 10, "juros": 5, "multa": 2}),
    );
    assert_eq!(
        get_entity(&conn, &meta, "finance_titles", "T5", refd).unwrap()["valor_atual"],
        97.0
    );

    // Saldo da conta: 1000 + 400 (T1) + 200 + 300 (T2) - 300 (T3 pagto) = 1600
    let acc = get_entity(&conn, &meta, "finance_accounts", "CTA1", refd).unwrap();
    assert_eq!(acc["saldo_atual"], 1600.0);
    // Excluir título com liquidações é bloqueado
    assert_eq!(
        delete_entity(&conn, &meta, "finance_titles", "T1", "t")
            .unwrap_err()
            .status,
        409
    );
}

#[test]
fn dashboard_aggregates_real_data() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Cliente A");
    product(&conn, &meta, "P1", "SKU1", 40.0, 100.0);
    product(&conn, &meta, "P2", "SKU2", 10.0, 30.0);
    create(
        &conn,
        &meta,
        "finance_categories",
        json!({"id": "CR", "nome": "Receitas", "grupo": "Receita", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "finance_categories",
        json!({"id": "CD", "nome": "Despesas", "grupo": "Despesa", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "finance_accounts",
        json!({"id": "CTA1", "nome": "Caixa", "tipo": "Caixa", "saldo_inicial": 500, "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "campaigns",
        json!({"id": "MKT1", "nome": "Campanha", "canal": "Instagram", "investimento": 200, "orcamento": 500, "status": "Ativa"}),
    );
    create(
        &conn,
        &meta,
        "leads",
        json!({"id": "L1", "data_entrada": "2026-05-01", "nome": "Lead", "origem": "Instagram", "id_campanha": "MKT1", "estagio": "Proposta", "situacao": "Aberto", "valor_potencial": 1000}),
    );
    create(
        &conn,
        &meta,
        "leads",
        json!({"id": "L2", "data_entrada": "2026-05-02", "nome": "Lead 2", "origem": "Instagram", "id_campanha": "MKT1", "estagio": "Ganho", "situacao": "Convertido", "valor_potencial": 500}),
    );

    // Vendas: dois pedidos entregues/faturados em meses diferentes + um orçamento (ignorado)
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0001", "data": "2026-05-10", "id_cliente": "CLI-0001", "id_campanha": "MKT1", "status": "Entregue", "comissao_perc": 0.1}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "I1", "id_pedido": "PED-0001", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 2, "preco_unitario": 100}),
    );
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0002", "data": "2026-06-05", "id_cliente": "CLI-0001", "status": "Faturado"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "I2", "id_pedido": "PED-0002", "tipo_item": "Produto", "id_produto": "P2", "quantidade": 10, "preco_unitario": 30, "desconto_valor": 50}),
    );
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0003", "data": "2026-06-06", "id_cliente": "CLI-0001", "status": "Orçamento"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "I3", "id_pedido": "PED-0003", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 100, "preco_unitario": 100}),
    );

    // Estoque
    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M1", "data": "2026-06-01", "tipo": "Entrada", "id_produto": "P1", "quantidade": 10, "custo_unitario": 40}),
    );
    create(
        &conn,
        &meta,
        "stock_movements",
        json!({"id": "M2", "data": "2026-06-01", "tipo": "Entrada", "id_produto": "P2", "quantidade": 100, "custo_unitario": 10}),
    );

    // Financeiro: títulos e liquidações
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "TR1", "tipo": "Receber", "descricao": "Receber vencido", "id_categoria": "CR", "data_emissao": "2026-05-01", "vencimento": "2026-06-01", "valor_original": 300, "id_conta": "CTA1"}),
    );
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "TR2", "tipo": "Receber", "descricao": "Receber futuro", "id_categoria": "CR", "data_emissao": "2026-06-01", "vencimento": "2026-07-01", "valor_original": 700, "id_conta": "CTA1"}),
    );
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "TP1", "tipo": "Pagar", "descricao": "Pagar", "id_categoria": "CD", "data_emissao": "2026-06-01", "vencimento": "2026-06-20", "valor_original": 400, "id_conta": "CTA1"}),
    );
    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "S1", "id_titulo": "TR1", "data": "2026-06-10", "valor": 100, "id_conta": "CTA1"}),
    );
    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "S2", "id_titulo": "TR2", "data": "2026-06-11", "valor": 700, "id_conta": "CTA1"}),
    );

    // Compras
    create(
        &conn,
        &meta,
        "suppliers",
        json!({"id": "F1", "razao_social": "Fornecedor", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "purchases",
        json!({"id": "C1", "data_pedido": "2026-06-01", "id_fornecedor": "F1", "id_produto": "P1", "quantidade": 10, "preco_unitario": 30, "frete": 20, "status": "Recebida", "data_recebimento": "2026-06-05"}),
    );
    let c1 = get(&conn, &meta, "purchases", "C1");
    assert_eq!(c1["total"], 300.0);
    assert_eq!(c1["custo_total"], 320.0);
    assert_eq!(c1["custo_unitario_final"], 32.0);
    assert_eq!(c1["dias_entrega"], 4);
    let sup = get(&conn, &meta, "suppliers", "F1");
    assert_eq!(sup["qtd_compras"], 1);
    assert_eq!(sup["total_comprado"], 320.0);

    // Serviços / projetos / tarefas / documentos
    create(
        &conn,
        &meta,
        "service_orders",
        json!({"id": "OS1", "data_abertura": "2026-06-01", "id_cliente": "CLI-0001", "descricao": "Serviço", "status": "Em execução", "data_previsao": "2026-06-10", "valor_cobrado": 500}),
    );
    create(
        &conn,
        &meta,
        "projects",
        json!({"id": "PRJ1", "nome": "Projeto", "status": "Em andamento", "orcamento": 1000, "data_fim_prevista": "2026-06-30"}),
    );
    create(
        &conn,
        &meta,
        "tasks",
        json!({"id": "T1", "id_projeto": "PRJ1", "titulo": "Tarefa atrasada", "status": "Pendente", "prazo": "2026-06-01", "custo_realizado": 100}),
    );
    create(
        &conn,
        &meta,
        "documents",
        json!({"id": "D1", "categoria": "Licença", "titulo": "Doc vencido", "data_validade": "2026-06-01"}),
    );
    let os = get(&conn, &meta, "service_orders", "OS1");
    assert_eq!(os["situacao_prazo"], "Atrasada");
    let prj = get(&conn, &meta, "projects", "PRJ1");
    assert_eq!(prj["tarefas_atrasadas"], 1);
    assert_eq!(prj["resultado_estimado"], 900.0);
    let doc = get(&conn, &meta, "documents", "D1");
    assert_eq!(doc["situacao_doc"], "Vencido");
    let doc_upd = update_entity(
        &conn,
        &meta,
        "documents",
        "D1",
        &json!({"arquivado": true}),
        "t",
        d("2026-06-15"),
    )
    .unwrap();
    assert_eq!(doc_upd["situacao_doc"], "Arquivado");

    let dash = dashboard(&conn, d("2026-06-15")).unwrap();
    assert_eq!(dash["data_referencia"], "2026-06-15");
    // Vendas: PED-0001 (200 líquido, custo 80, lucro 120) + PED-0002 (250 líquido, custo 100, lucro 150)
    assert_eq!(dash["kpis"]["vendas"]["pedidos"], 2);
    assert_eq!(dash["kpis"]["vendas"]["receita_liquida"], 450.0); // PED-0003 (orçamento) ignorado
    assert_eq!(dash["kpis"]["vendas"]["custo_total"], 180.0);
    assert_eq!(dash["kpis"]["vendas"]["lucro_bruto"], 270.0);
    assert_eq!(dash["kpis"]["vendas"]["descontos"], 50.0);
    assert_eq!(dash["kpis"]["vendas"]["ticket_medio"], 225.0);

    // Receber: total 1000, liquidado 800, em aberto 200, vencido 200, inadimplência 100%
    assert_eq!(dash["kpis"]["receber"]["total"], 1000.0);
    assert_eq!(dash["kpis"]["receber"]["liquidado"], 800.0);
    assert_eq!(dash["kpis"]["receber"]["em_aberto"], 200.0);
    assert_eq!(dash["kpis"]["receber"]["vencido"], 200.0);
    assert_eq!(dash["kpis"]["receber"]["inadimplencia_pct"], 1.0);
    // Pagar: total 400, em aberto 400, vencido 0 (vence em 20/06)
    assert_eq!(dash["kpis"]["pagar"]["em_aberto"], 400.0);
    assert_eq!(dash["kpis"]["pagar"]["vencido"], 0.0);
    // Caixa: 500 + 100 + 700 - 0 = 1300
    assert_eq!(dash["kpis"]["caixa"]["saldo_atual"], 1300.0);
    assert_eq!(dash["contas"][0]["saldo_atual"], 1300.0);
    // Estoque: P1 10*40 = 400; P2 100*10 = 1000 => 1400
    assert_eq!(dash["kpis"]["estoque"]["valor_custo"], 1400.0);
    // CRM
    assert_eq!(dash["kpis"]["crm"]["total_leads"], 2);
    assert_eq!(dash["kpis"]["crm"]["leads_abertos"], 1);
    assert_eq!(dash["kpis"]["crm"]["pipeline_potencial"], 1000.0);
    assert_eq!(dash["kpis"]["crm"]["pipeline_ponderado"], 500.0);
    assert_eq!(dash["kpis"]["crm"]["taxa_conversao"], 0.5);
    // Compras / operações / alertas
    assert_eq!(dash["kpis"]["compras"]["recebidas"], 1);
    assert_eq!(dash["kpis"]["compras"]["valor_recebido"], 320.0);
    assert_eq!(dash["kpis"]["operacoes"]["os_abertas"], 1);
    assert_eq!(dash["kpis"]["operacoes"]["os_atrasadas"], 1);
    assert_eq!(dash["kpis"]["operacoes"]["tarefas_atrasadas"], 1);
    assert_eq!(dash["alertas"]["titulos_vencidos"], 1);
    assert_eq!(dash["alertas"]["titulos_vencidos_valor"], 200.0);
    assert_eq!(dash["alertas"]["estoque_baixo"], 0);
    assert_eq!(dash["kpis"]["marketing"]["investimento"], 200.0);
    assert_eq!(dash["kpis"]["marketing"]["receita_atribuida"], 200.0);
    assert_eq!(dash["kpis"]["marketing"]["roi"], 0.0);

    // Séries
    let vendas = dash["series"]["vendas_mensais"].as_array().unwrap();
    assert_eq!(vendas.len(), 6);
    let jun = vendas.iter().find(|v| v["mes"] == "2026-06").unwrap();
    assert_eq!(jun["receita"], 250.0);
    let mai = vendas.iter().find(|v| v["mes"] == "2026-05").unwrap();
    assert_eq!(mai["receita"], 200.0);
    let fin = dash["series"]["financeiro_mensal"].as_array().unwrap();
    let jun_f = fin.iter().find(|v| v["mes"] == "2026-06").unwrap();
    assert_eq!(jun_f["receber_realizado"], 800.0);
    assert_eq!(jun_f["pagar_previsto"], 400.0);
    let funil = dash["series"]["funil_crm"].as_array().unwrap();
    assert_eq!(funil.len(), 6);
    let proposta = funil.iter().find(|f| f["estagio"] == "Proposta").unwrap();
    assert_eq!(proposta["qtd"], 1);
    assert_eq!(proposta["valor_ponderado"], 500.0);
    assert_eq!(
        dash["series"]["top_produtos"][0]["descricao"],
        "Produto SKU2"
    );
    assert_eq!(dash["series"]["top_produtos"][0]["receita"], 250.0);
    let desp = dash["series"]["despesas_categoria"].as_array().unwrap();
    assert!(desp
        .iter()
        .any(|d| d["grupo"] == "Despesa" && d["valor"] == 400.0));
    assert_eq!(dash["ultimos_pedidos"].as_array().unwrap().len(), 3);

    // Campanha derivada
    let mkt = get_entity(&conn, &meta, "campaigns", "MKT1", d("2026-06-15")).unwrap();
    assert_eq!(mkt["leads_gerados"], 2);
    assert_eq!(mkt["conversoes"], 1);
    assert_eq!(mkt["receita_atribuida"], 200.0);
    assert_eq!(mkt["custo_por_lead"], 100.0);
    assert_eq!(mkt["cac"], 200.0);
    assert_eq!(mkt["roi"], 0.0);
    assert_eq!(mkt["status_orcamento"], "Dentro do orçamento");

    // Datas de referência diferentes mudam o vencido
    let dash2 = dashboard(&conn, d("2026-06-25")).unwrap();
    assert_eq!(dash2["kpis"]["pagar"]["vencido"], 400.0);
    assert_eq!(dash2["kpis"]["receber"]["vencido"], 200.0);
    assert!(
        dash2["kpis"]["receber"]["inadimplencia_pct"]
            .as_f64()
            .unwrap()
            > 0.0
    );
}

#[test]
fn invalid_order_inputs_surface_structured_errors() {
    let conn = mem();
    let meta = meta();
    let err: AppError = create_entity(&conn, &meta, "products", &json!({"codigo": "X", "descricao": "Y", "unidade": "UN", "preco_custo": "abc", "preco_venda": 10}), "t").unwrap_err();
    assert_eq!(err.status, 422);
    let err: AppError = create_entity(
        &conn,
        &meta,
        "tasks",
        &json!({"id_projeto": "PRJ-999", "titulo": "x", "status": "Pendente", "percentual": 1.5}),
        "t",
    )
    .unwrap_err();
    let fields: Vec<String> = err
        .details
        .unwrap()
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|d| d["field"].as_str().map(|s| s.to_string()))
        .collect();
    assert!(
        fields.contains(&"id_projeto".to_string())
            || err.message.contains("Referência inexistente")
    );
}

#[test]
fn brazilian_documents_and_cep_are_validated_backend_side() {
    let conn = mem();
    let meta = meta();
    // CPF e CNPJ válidos, com e sem pontuação, são aceitos em clientes.
    let cpf = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa":"Pessoa Física","nome":"CPF Válido","documento":"529.982.247-25","cep":"01310-100","data_cadastro":"2026-01-01"}),
        "t",
    )
    .expect("CPF válido com máscara deve ser aceito");
    assert_eq!(cpf["documento"], "529.982.247-25");
    let cnpj = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa":"Pessoa Jurídica","nome":"CNPJ Válido","documento":"11.222.333/0001-81","cep":"01310100","data_cadastro":"2026-01-01"}),
        "t",
    )
    .expect("CNPJ válido com máscara deve ser aceito");
    assert_eq!(cnpj["documento"], "11.222.333/0001-81");

    // Documento inválido/repetido é rejeitado com erro estruturado no campo.
    for bad in [
        "123.456.789-00",
        "111.111.111-11",
        "11.222.333/0001-82",
        "123",
    ] {
        let err = create_entity(
            &conn,
            &meta,
            "clients",
            &json!({"tipo_pessoa":"Pessoa Física","nome":"Inválido","documento": bad,"data_cadastro":"2026-01-01"}),
            "t",
        )
        .unwrap_err();
        assert_eq!(err.status, 422, "documento {bad} deveria falhar");
        assert!(err.details.unwrap().to_string().contains("documento"));
    }
    // CEP inválido é rejeitado; vazio continua opcional.
    let err = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa":"Pessoa Física","nome":"CEP ruim","cep":"0131-10","data_cadastro":"2026-01-01"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    assert!(err.details.unwrap().to_string().contains("cep"));
    let no_doc = create_entity(
        &conn,
        &meta,
        "clients",
        &json!({"tipo_pessoa":"Pessoa Física","nome":"Sem documento","data_cadastro":"2026-01-01"}),
        "t",
    )
    .unwrap();
    assert!(no_doc["documento"].is_null());

    // Empresas exigem CNPJ válido quando informado; fornecedores aceitam CNPJ ou CPF.
    let err = create_entity(
        &conn,
        &meta,
        "companies",
        &json!({"razao_social":"Empresa Inválida","cnpj":"12.345.678/0001-99","situacao":"Ativo"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    let company = create_entity(
        &conn,
        &meta,
        "companies",
        &json!({"razao_social":"Empresa Válida","cnpj":"12.345.678/0001-95","situacao":"Ativo"}),
        "t",
    )
    .unwrap();
    assert_eq!(company["cnpj"], "12.345.678/0001-95");
    let supplier_cpf = create_entity(
        &conn,
        &meta,
        "suppliers",
        &json!({"razao_social":"Fornecedor PF","cnpj":"52998224725","situacao":"Ativo"}),
        "t",
    )
    .unwrap();
    assert_eq!(supplier_cpf["cnpj"], "52998224725");
    // Update parcial valida o campo alterado e aceita limpar documento opcional.
    let err = update_entity(
        &conn,
        &meta,
        "clients",
        "CLI-0001",
        &json!({"documento":"111.111.111-11"}),
        "t",
        d("2026-06-15"),
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    let cleared = update_entity(
        &conn,
        &meta,
        "clients",
        "CLI-0001",
        &json!({"documento": null, "cep": null}),
        "t",
        d("2026-06-15"),
    )
    .unwrap();
    assert!(cleared["documento"].is_null());
    assert!(cleared["cep"].is_null());
}

#[test]
fn branches_goals_and_goal_attainment_by_seller_and_month() {
    let conn = mem();
    let meta = meta();
    // Filial vinculada à empresa, com CNPJ validado no backend.
    create(
        &conn,
        &meta,
        "companies",
        json!({"id": "EMP-1", "razao_social": "Matriz Válida", "cnpj": "12.345.678/0001-95", "situacao": "Ativo"}),
    );
    let err = create_entity(
        &conn,
        &meta,
        "branches",
        &json!({"id": "FIL-0", "id_empresa": "EMP-1", "nome": "Filial inválida", "cnpj": "11.111.111/1111-11", "situacao": "Ativo"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    let fil = create(
        &conn,
        &meta,
        "branches",
        json!({"id": "FIL-1", "id_empresa": "EMP-1", "nome": "Filial Recife", "cnpj": "22.333.444/0001-81", "municipio": "Recife", "uf": "PE", "responsavel": "Ana", "situacao": "Ativo"}),
    );
    assert_eq!(fil["id"], "FIL-1");
    assert_eq!(fil["nome"], "Filial Recife");

    client(&conn, &meta, "CLI-0001", "Cliente Meta");
    product(&conn, &meta, "P1", "SKU1", 40.0, 100.0);
    let order = create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0001", "data": "2026-06-10", "id_cliente": "CLI-0001", "id_empresa": "EMP-1", "id_filial": "FIL-1", "vendedor": "Ana", "status": "Faturado"}),
    );
    assert_eq!(order["id_filial"], "FIL-1");
    // FK inválida para filial é rejeitada.
    let err = create_entity(
        &conn,
        &meta,
        "orders",
        &json!({"id": "PED-0002", "data": "2026-06-11", "id_cliente": "CLI-0001", "id_filial": "FIL-999", "status": "Orçamento"}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0001", "id_pedido": "PED-0001", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 2, "preco_unitario": 100}),
    );
    // Pedido em outro mês/vendedor não entra na meta.
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0003", "data": "2026-07-10", "id_cliente": "CLI-0001", "vendedor": "Ana", "status": "Faturado"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0003", "id_pedido": "PED-0003", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 1, "preco_unitario": 100}),
    );
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0004", "data": "2026-06-12", "id_cliente": "CLI-0001", "vendedor": "Bruno", "status": "Faturado"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0004", "id_pedido": "PED-0004", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 1, "preco_unitario": 100}),
    );

    create(
        &conn,
        &meta,
        "sales_goals",
        json!({"id": "META-1", "ano": 2026, "mes": 6, "vendedor": "Ana", "meta_faturamento": 500}),
    );
    let goal = get(&conn, &meta, "sales_goals", "META-1");
    assert_eq!(goal["realizado"], 200.0);
    assert_eq!(goal["atingimento"], 0.4);
    assert_eq!(goal["falta"], 300.0);
    // Mês/ano fora do intervalo e vendedor obrigatório são rejeitados.
    let err = create_entity(
        &conn,
        &meta,
        "sales_goals",
        &json!({"ano": 2026, "mes": 13, "vendedor": "Ana", "meta_faturamento": 100}),
        "t",
    )
    .unwrap_err();
    assert_eq!(err.status, 422);
    // Meta atingida zera a falta.
    create(
        &conn,
        &meta,
        "sales_goals",
        json!({"id": "META-2", "ano": 2026, "mes": 6, "vendedor": "Bruno", "meta_faturamento": 50}),
    );
    let goal2 = get(&conn, &meta, "sales_goals", "META-2");
    assert_eq!(goal2["realizado"], 100.0);
    assert_eq!(goal2["falta"], 0.0);
    assert_eq!(goal2["atingimento"], 2.0);
}

#[test]
fn dre_reports_competence_and_cash_with_consistent_totals() {
    let conn = mem();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Cliente DRE");
    product(&conn, &meta, "P1", "SKU1", 60.0, 100.0);
    create(
        &conn,
        &meta,
        "finance_categories",
        json!({"id": "CAT-1", "nome": "Despesa operacional", "grupo": "Despesa", "situacao": "Ativo"}),
    );
    create(
        &conn,
        &meta,
        "orders",
        json!({"id": "PED-0001", "data": "2026-06-15", "id_cliente": "CLI-0001", "status": "Faturado", "parcelas": 1, "primeiro_vencimento": "2026-07-15"}),
    );
    create(
        &conn,
        &meta,
        "order_items",
        json!({"id": "IT-0001", "id_pedido": "PED-0001", "tipo_item": "Produto", "id_produto": "P1", "quantidade": 2, "preco_unitario": 100}),
    );
    // Título a receber gerado na competência junho, vencimento julho; liquidação em julho (caixa).
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "TIT-R1", "tipo": "Receber", "descricao": "Venda", "id_cliente": "CLI-0001", "id_categoria": "CAT-1", "data_emissao": "2026-06-15", "vencimento": "2026-07-15", "valor_original": 200}),
    );
    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "LIQ-R1", "id_titulo": "TIT-R1", "data": "2026-07-16", "valor": 200}),
    );
    // Despesa operacional de competência junho paga em julho.
    create(
        &conn,
        &meta,
        "finance_titles",
        json!({"id": "TIT-P1", "tipo": "Pagar", "descricao": "Aluguel", "id_categoria": "CAT-1", "data_emissao": "2026-06-20", "vencimento": "2026-07-10", "valor_original": 50}),
    );
    create(
        &conn,
        &meta,
        "settlements",
        json!({"id": "LIQ-P1", "id_titulo": "TIT-P1", "data": "2026-07-11", "valor": 50}),
    );
    let report =
        korvetlia_dashboard::reports::build_report(&conn, &meta, "dre", d("2026-07-20")).unwrap();
    let rows = report["rows"].as_array().unwrap();
    let jun = rows
        .iter()
        .find(|r| r["mes"] == "2026-06")
        .expect("linha junho");
    // Competência: receita 200, custo 120, lucro bruto 80, despesa 50, resultado 30.
    assert_eq!(jun["receita_liquida"], 200.0);
    assert_eq!(jun["custos"], 120.0);
    assert_eq!(jun["lucro_bruto"], 80.0);
    assert_eq!(jun["despesas"], 50.0);
    assert_eq!(jun["resultado"], 30.0);
    // Caixa: em junho nada foi liquidado; em julho entrou 200 e saiu 50.
    assert_eq!(jun["receita_caixa"], 0.0);
    assert_eq!(jun["despesas_caixa"], 0.0);
    let jul = rows
        .iter()
        .find(|r| r["mes"] == "2026-07")
        .expect("linha julho");
    assert_eq!(jul["receita_caixa"], 200.0);
    assert_eq!(jul["despesas_caixa"], 50.0);
    assert_eq!(jul["resultado_caixa"], 150.0);
    // Consistência aritmética das margens.
    assert!((jun["margem_bruta"].as_f64().unwrap() - 0.4).abs() < 1e-9);
    assert!((jun["margem_liquida"].as_f64().unwrap() - 0.15).abs() < 1e-9);
    // Colunas documentam os dois regimes.
    let labels: Vec<String> = report["columns"]
        .as_array()
        .unwrap()
        .iter()
        .map(|c| c["label"].as_str().unwrap_or("").to_string())
        .collect();
    assert!(labels.iter().any(|l| l.contains("Caixa")));
    assert!(labels.iter().any(|l| l.contains("Competência")) || labels.iter().any(|l| l == "Mês"));
}
