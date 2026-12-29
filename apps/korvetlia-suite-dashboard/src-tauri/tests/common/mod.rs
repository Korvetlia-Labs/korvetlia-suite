#![allow(dead_code)]

use korvetlia_dashboard::db::open_in_memory;
use korvetlia_dashboard::entities::{create_entity, get_entity, ref_date_from_param};
use korvetlia_dashboard::meta::Meta;
use rusqlite::Connection;
use serde_json::{json, Map, Value};

pub fn mem() -> Connection {
    open_in_memory().expect("banco em memória")
}

pub fn meta() -> Meta {
    Meta::load()
}

pub fn create(conn: &Connection, meta: &Meta, entity: &str, payload: Value) -> Map<String, Value> {
    let _ = meta;
    create_entity(conn, meta, entity, &payload, "teste")
        .unwrap_or_else(|e| panic!("falha ao criar {entity}: {} {:?}", e.message, e.details))
}

pub fn get(conn: &Connection, meta: &Meta, entity: &str, id: &str) -> Value {
    get_entity(conn, meta, entity, id, ref_date_from_param(None).unwrap()).unwrap()
}

pub fn client(conn: &Connection, meta: &Meta, id: &str, nome: &str) -> Map<String, Value> {
    create(
        conn,
        meta,
        "clients",
        json!({"id": id, "tipo_pessoa": "Pessoa Física", "nome": nome, "data_cadastro": "2026-01-10", "situacao": "Ativo"}),
    )
}

pub fn product(
    conn: &Connection,
    meta: &Meta,
    id: &str,
    codigo: &str,
    custo: f64,
    venda: f64,
) -> Map<String, Value> {
    create(
        conn,
        meta,
        "products",
        json!({"id": id, "codigo": codigo, "descricao": format!("Produto {codigo}"), "unidade": "UN", "preco_custo": custo, "preco_venda": venda, "situacao": "Ativo"}),
    )
}
