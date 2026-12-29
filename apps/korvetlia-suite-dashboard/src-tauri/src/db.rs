//! Banco SQLite local: PRAGMAs, migrações versionadas e seed do catálogo embutido.

use crate::error::{AppError, AppResult};
use crate::meta::{Meta, LIBRARY_JSON};
use chrono::{Local, NaiveDate, Utc};
use rusqlite::{params, Connection, OptionalExtension};
use serde_json::Value;
use std::collections::HashMap;
use std::path::Path;

pub const APP_VERSION: &str = env!("CARGO_PKG_VERSION");
pub const PRODUCT_ID: &str = "korvetlia-suite";
pub const PRODUCT_NAME: &str = "KORVETLIA SUITE";

/// Data/hora local atual no formato "YYYY-MM-DD HH:MM:SS".
pub fn now_string() -> String {
    Local::now().format("%Y-%m-%d %H:%M:%S").to_string()
}

pub fn now_rfc3339() -> String {
    Utc::now().format("%Y-%m-%dT%H:%M:%SZ").to_string()
}

pub fn today_string() -> String {
    Local::now().format("%Y-%m-%d").to_string()
}

pub fn parse_date(s: &str) -> Option<NaiveDate> {
    NaiveDate::parse_from_str(s.trim(), "%Y-%m-%d").ok()
}

pub fn configure_connection(conn: &Connection) -> AppResult<()> {
    conn.busy_timeout(std::time::Duration::from_millis(5000))?;
    conn.pragma_update(None, "foreign_keys", "ON")?;
    // Em bancos em memória (testes) o journal_mode WAL não se aplica; ignora o retorno.
    let _: String = conn.query_row("PRAGMA journal_mode = WAL", [], |r| r.get(0))?;
    conn.pragma_update(None, "synchronous", "NORMAL")?;
    Ok(())
}

fn restrict_permissions(path: &Path, mode: u32) {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = std::fs::set_permissions(path, std::fs::Permissions::from_mode(mode));
    }
    #[cfg(not(unix))]
    let _ = (path, mode);
}

pub fn open(path: &Path) -> AppResult<Connection> {
    if let Some(parent) = path.parent() {
        std::fs::create_dir_all(parent).map_err(|e| {
            AppError::internal(format!("Não foi possível criar o diretório de dados: {e}"))
        })?;
        // Diretório de dados do usuário: somente o dono acessa.
        restrict_permissions(parent, 0o700);
    }
    let mut conn = Connection::open(path)?;
    restrict_permissions(path, 0o600);
    configure_connection(&conn)?;
    let meta = Meta::load();
    migrate(&mut conn, &meta)?;
    restrict_permissions(path, 0o600);
    Ok(conn)
}

pub fn open_in_memory() -> AppResult<Connection> {
    let mut conn = Connection::open_in_memory()?;
    configure_connection(&conn)?;
    let meta = Meta::load();
    migrate(&mut conn, &meta)?;
    Ok(conn)
}

// ------------------------------------------------------------------ migrations

const MIGRATIONS: &[(i64, &str)] = &[
    (1, "core"),
    (2, "entities"),
    (3, "library_execution"),
    (4, "seed_catalog"),
    (5, "parity_modules"),
];

fn sql_type(typ: &str) -> &'static str {
    match typ {
        "integer" | "boolean" | "money" => "INTEGER",
        "number" | "percent" => "REAL",
        _ => "TEXT",
    }
}

fn ddl_for_entity(name: &str, def: &crate::meta::EntityDef, meta: &Meta) -> Option<String> {
    let table = def.table()?;
    let mut cols: Vec<String> = vec!["\"id\" TEXT PRIMARY KEY NOT NULL".to_string()];
    for f in &def.fields {
        // Campos computados e somente-leitura não viram coluna; exceto os automáticos
        // (created_at/updated_at), que são preenchidos pelo backend.
        if f.typ == "id" || f.computed || (f.readonly && !f.auto) {
            continue;
        }
        let mut c = format!("\"{}\" {}", f.key, sql_type(&f.typ));
        if f.required && f.default.is_none() && f.typ != "boolean" {
            c.push_str(" NOT NULL");
        }
        if f.unique {
            c.push_str(" UNIQUE");
        }
        if let Some(r) = &f.reference {
            if let Some(rt) = meta.table(r) {
                c.push_str(&format!(" REFERENCES \"{rt}\"(\"id\") ON DELETE RESTRICT"));
            } else {
                panic!("entidade {name}: referência inválida {r}");
            }
        }
        cols.push(c);
    }
    Some(format!(
        "CREATE TABLE IF NOT EXISTS \"{table}\" (\n  {}\n)",
        cols.join(",\n  ")
    ))
}

fn apply_migration(conn: &mut Connection, meta: &Meta, version: i64, name: &str) -> AppResult<()> {
    let tx = conn.transaction()?;
    match version {
        1 => {
            tx.execute_batch(
                "CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    applied_at TEXT NOT NULL
                 );
                 CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    ator TEXT NOT NULL,
                    acao TEXT NOT NULL,
                    entidade TEXT,
                    registro_id TEXT,
                    detalhes TEXT
                 );
                 CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_log(ts);",
            )?;
        }
        2 => {
            for (ename, def) in &meta.defs {
                if def.is_virtual {
                    continue;
                }
                if let Some(ddl) = ddl_for_entity(ename, def, meta) {
                    tx.execute_batch(&ddl)?;
                }
            }
            // Índices em chaves estrangeiras e colunas de busca/ordenação frequentes.
            for def in meta.defs.values() {
                let table = match def.table() {
                    Some(t) => t,
                    None => continue,
                };
                for f in def.writable_fields() {
                    if f.reference.is_some() || f.unique {
                        let stmt = format!(
                            "CREATE INDEX IF NOT EXISTS \"idx_{table}_{col}\" ON \"{table}\"(\"{col}\")",
                            col = f.key
                        );
                        tx.execute_batch(&stmt)?;
                    }
                }
            }
            tx.execute_batch(
                "CREATE INDEX IF NOT EXISTS idx_orders_data ON orders(data);
                 CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
                 CREATE INDEX IF NOT EXISTS idx_order_items_pedido ON order_items(id_pedido);
                 CREATE INDEX IF NOT EXISTS idx_stock_mov_produto ON stock_movements(id_produto);
                 CREATE INDEX IF NOT EXISTS idx_stock_mov_data ON stock_movements(data);
                 CREATE INDEX IF NOT EXISTS idx_fin_titulos_venc ON finance_titles(vencimento);
                 CREATE INDEX IF NOT EXISTS idx_fin_titulos_tipo ON finance_titles(tipo);
                 CREATE INDEX IF NOT EXISTS idx_settlements_titulo ON settlements(id_titulo);
                 CREATE INDEX IF NOT EXISTS idx_settlements_data ON settlements(data);
                 CREATE INDEX IF NOT EXISTS idx_tasks_projeto ON tasks(id_projeto);
                 CREATE INDEX IF NOT EXISTS idx_leads_estagio ON leads(estagio);
                 CREATE INDEX IF NOT EXISTS idx_purchases_status ON purchases(status);",
            )?;
        }
        3 => {
            tx.execute_batch(
                "CREATE TABLE IF NOT EXISTS kit_execution_items (
                    id TEXT PRIMARY KEY NOT NULL,
                    id_execution TEXT NOT NULL REFERENCES kit_executions(id) ON DELETE CASCADE,
                    id_kit_component TEXT,
                    ordem INTEGER NOT NULL DEFAULT 0,
                    tipo TEXT NOT NULL,
                    id_componente TEXT,
                    titulo TEXT NOT NULL,
                    instrucoes TEXT,
                    snapshot_json TEXT,
                    obrigatorio INTEGER NOT NULL DEFAULT 1,
                    prazo_dias INTEGER,
                    prazo_data TEXT,
                    status TEXT NOT NULL DEFAULT 'Pendente',
                    data_conclusao TEXT,
                    evidencia TEXT,
                    observacao TEXT,
                    id_form_response TEXT
                 );
                 CREATE TABLE IF NOT EXISTS kit_execution_checks (
                    id TEXT PRIMARY KEY NOT NULL,
                    id_execution_item TEXT NOT NULL REFERENCES kit_execution_items(id) ON DELETE CASCADE,
                    id_checklist_item TEXT NOT NULL,
                    ordem INTEGER NOT NULL DEFAULT 0,
                    titulo TEXT NOT NULL,
                    descricao TEXT,
                    obrigatorio INTEGER NOT NULL DEFAULT 1,
                    concluido INTEGER NOT NULL DEFAULT 0,
                    evidencia TEXT,
                    data_conclusao TEXT
                 );
                 CREATE INDEX IF NOT EXISTS idx_kit_exec_items_exec ON kit_execution_items(id_execution);
                 CREATE INDEX IF NOT EXISTS idx_kit_exec_checks_item ON kit_execution_checks(id_execution_item);
                 CREATE INDEX IF NOT EXISTS idx_kit_components_kit ON kit_components(id_kit);
                 CREATE INDEX IF NOT EXISTS idx_form_responses_form ON form_responses(id_form);
                 CREATE INDEX IF NOT EXISTS idx_template_instances_tpl ON template_instances(id_template);
                 CREATE INDEX IF NOT EXISTS idx_templates_cat ON templates(categoria, segmento);",
            )?;
        }
        4 => {
            seed_config(&tx, meta)?;
            seed_pipeline(&tx)?;
            seed_library(&tx)?;
        }
        5 => {
            // Paridade 0.3.0: cria tabelas das novas entidades e adiciona colunas
            // opcionais em tabelas existentes (ex.: depósitos em stock_movements).
            // Idempotente para bancos novos (migração 2 já criou tudo) e antigos.
            for (ename, def) in &meta.defs {
                if def.is_virtual {
                    continue;
                }
                if let Some(ddl) = ddl_for_entity(ename, def, meta) {
                    tx.execute_batch(&ddl)?;
                }
            }
            for (ename, def) in &meta.defs {
                let Some(table) = def.table() else { continue };
                let mut cols: std::collections::HashSet<String> = std::collections::HashSet::new();
                {
                    let mut stmt = tx.prepare(&format!("PRAGMA table_info(\"{table}\")"))?;
                    let rows = stmt.query_map([], |r| r.get::<_, String>(1))?;
                    for r in rows {
                        cols.insert(r?);
                    }
                }
                for f in &def.fields {
                    if f.typ == "id" || f.computed || (f.readonly && !f.auto) {
                        continue;
                    }
                    if cols.contains(&f.key) {
                        continue;
                    }
                    let mut col = format!("\"{}\" {}", f.key, sql_type(&f.typ));
                    if f.required && f.default.is_none() {
                        col.push_str(match f.typ.as_str() {
                            "integer" | "boolean" | "money" | "number" | "percent" => {
                                " NOT NULL DEFAULT 0"
                            }
                            _ => " NOT NULL DEFAULT ''",
                        });
                    }
                    if let Some(r) = &f.reference {
                        if let Some(rt) = meta.table(r) {
                            col.push_str(&format!(
                                " REFERENCES \"{rt}\"(\"id\") ON DELETE RESTRICT"
                            ));
                        }
                    }
                    tx.execute_batch(&format!("ALTER TABLE \"{table}\" ADD COLUMN {col}"))?;
                    cols.insert(f.key.clone());
                }
                let _ = ename;
            }
            for def in meta.defs.values() {
                let table = match def.table() {
                    Some(t) => t,
                    None => continue,
                };
                for f in def.writable_fields() {
                    if f.reference.is_some() || f.unique {
                        tx.execute_batch(&format!(
                            "CREATE INDEX IF NOT EXISTS \"idx_{table}_{col}\" ON \"{table}\"(\"{col}\")",
                            col = f.key
                        ))?;
                    }
                }
            }
        }
        _ => {
            return Err(AppError::internal(format!(
                "Migração desconhecida: {version}"
            )))
        }
    }
    tx.execute(
        "INSERT INTO schema_migrations (version, name, applied_at) VALUES (?1, ?2, ?3)",
        params![version, name, now_string()],
    )?;
    tx.commit()?;
    Ok(())
}

pub fn migrate(conn: &mut Connection, meta: &Meta) -> AppResult<()> {
    // Necessário antes da primeira migração para registrar versões.
    conn.execute_batch(
        "CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            applied_at TEXT NOT NULL
         );",
    )?;
    let mut applied: Vec<i64> = Vec::new();
    {
        let mut stmt = conn.prepare("SELECT version FROM schema_migrations")?;
        let rows = stmt.query_map([], |r| r.get::<_, i64>(0))?;
        for r in rows {
            applied.push(r?);
        }
    }
    for (version, name) in MIGRATIONS {
        if !applied.contains(version) {
            apply_migration(conn, meta, *version, name)?;
        }
    }
    Ok(())
}

pub fn applied_migrations(conn: &Connection) -> AppResult<Vec<Value>> {
    let mut stmt =
        conn.prepare("SELECT version, name, applied_at FROM schema_migrations ORDER BY version")?;
    let rows = stmt.query_map([], |r| {
        Ok(serde_json::json!({
            "version": r.get::<_, i64>(0)?,
            "name": r.get::<_, String>(1)?,
            "applied_at": r.get::<_, String>(2)?,
        }))
    })?;
    let mut out = Vec::new();
    for r in rows {
        out.push(r?);
    }
    Ok(out)
}

// ------------------------------------------------------------------ seed

fn seed_config(tx: &Connection, meta: &Meta) -> AppResult<()> {
    let mut stmt = tx.prepare(
        "INSERT OR IGNORE INTO settings (id, valor, descricao, grupo) VALUES (?1, ?2, ?3, ?4)",
    )?;
    for item in &meta.config_defaults {
        let key = item.get("key").and_then(|v| v.as_str()).unwrap_or_default();
        if key.is_empty() {
            continue;
        }
        let valor = match item.get("valor") {
            Some(Value::String(s)) => s.clone(),
            Some(other) => other.to_string(),
            None => String::new(),
        };
        stmt.execute(params![
            key,
            valor,
            item.get("descricao")
                .and_then(|v| v.as_str())
                .unwrap_or_default(),
            item.get("grupo")
                .and_then(|v| v.as_str())
                .unwrap_or_default()
        ])?;
    }
    Ok(())
}

fn seed_pipeline(tx: &Connection) -> AppResult<()> {
    let stages = [
        ("PIPE-01", "Novo lead", 0.10, 1),
        ("PIPE-02", "Qualificação", 0.25, 2),
        ("PIPE-03", "Proposta", 0.50, 3),
        ("PIPE-04", "Negociação", 0.75, 4),
        ("PIPE-05", "Ganho", 1.00, 5),
        ("PIPE-06", "Perdido", 0.00, 6),
    ];
    let mut stmt = tx.prepare(
        "INSERT OR IGNORE INTO pipeline_stages (id, estagio, probabilidade, ordem, ativo) VALUES (?1, ?2, ?3, ?4, 1)",
    )?;
    for (id, estagio, prob, ordem) in stages {
        stmt.execute(params![id, estagio, prob, ordem])?;
    }
    Ok(())
}

fn seed_library(tx: &Connection) -> AppResult<()> {
    let lib: Value = serde_json::from_str(LIBRARY_JSON)
        .map_err(|e| AppError::internal(format!("library.json inválido: {e}")))?;
    let now = now_string();
    let s = |v: &Value, k: &str| -> Option<String> {
        v.get(k).and_then(|x| x.as_str()).map(|x| x.to_string())
    };
    let arr = |k: &str| -> Vec<Value> {
        lib.get(k)
            .and_then(|x| x.as_array())
            .cloned()
            .unwrap_or_default()
    };

    for f in arr("forms") {
        tx.execute(
            "INSERT OR IGNORE INTO forms (id, codigo, titulo, descricao, categoria, schema_json, ativo) VALUES (?1,?2,?3,?4,?5,?6,?7)",
            params![
                s(&f, "id"), s(&f, "codigo"), s(&f, "titulo"), s(&f, "descricao"), s(&f, "categoria"),
                f.get("schema_json").map(|v| v.to_string()), f.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)
            ],
        )?;
    }
    for c in arr("checklists") {
        tx.execute(
            "INSERT OR IGNORE INTO checklists (id, codigo, titulo, descricao, categoria, ativo) VALUES (?1,?2,?3,?4,?5,?6)",
            params![s(&c, "id"), s(&c, "codigo"), s(&c, "titulo"), s(&c, "descricao"), s(&c, "categoria"), c.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)],
        )?;
        for it in c
            .get("itens")
            .and_then(|v| v.as_array())
            .cloned()
            .unwrap_or_default()
        {
            tx.execute(
                "INSERT OR IGNORE INTO checklist_items (id, id_checklist, ordem, titulo, descricao, obrigatorio, prazo_dias) VALUES (?1,?2,?3,?4,?5,?6,?7)",
                params![
                    s(&it, "id"), s(&c, "id"), it.get("ordem").and_then(|v| v.as_i64()).unwrap_or(1),
                    s(&it, "titulo"), s(&it, "descricao"), it.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1),
                    it.get("prazo_dias").and_then(|v| v.as_i64())
                ],
            )?;
        }
    }
    for (key, table) in [
        ("procedures", "procedures"),
        ("briefings", "briefings"),
        ("messages", "messages"),
        ("journeys", "journeys"),
        ("action_plans", "action_plans"),
        ("manuals", "manuals"),
    ] {
        for it in arr(key) {
            match table {
                "procedures" => {
                    tx.execute(
                        "INSERT OR IGNORE INTO procedures (id, codigo, titulo, objetivo, conteudo, categoria, versao, ativo) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)",
                        params![s(&it, "id"), s(&it, "codigo"), s(&it, "titulo"), s(&it, "objetivo"), s(&it, "conteudo"), s(&it, "categoria"), s(&it, "versao"), it.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)],
                    )?;
                }
                "briefings" => {
                    tx.execute(
                        "INSERT OR IGNORE INTO briefings (id, codigo, titulo, publico, objetivo, conteudo, categoria, ativo) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)",
                        params![s(&it, "id"), s(&it, "codigo"), s(&it, "titulo"), s(&it, "publico"), s(&it, "objetivo"), s(&it, "conteudo"), s(&it, "categoria"), it.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)],
                    )?;
                }
                "messages" => {
                    tx.execute(
                        "INSERT OR IGNORE INTO messages (id, codigo, titulo, canal, assunto, corpo, categoria, ativo) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)",
                        params![s(&it, "id"), s(&it, "codigo"), s(&it, "titulo"), s(&it, "canal"), s(&it, "assunto"), s(&it, "corpo"), s(&it, "categoria"), it.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)],
                    )?;
                }
                "journeys" => {
                    tx.execute(
                        "INSERT OR IGNORE INTO journeys (id, codigo, nome, descricao, objetivo, etapas_json, categoria, ativo) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)",
                        params![s(&it, "id"), s(&it, "codigo"), s(&it, "nome"), s(&it, "descricao"), s(&it, "objetivo"), it.get("etapas_json").map(|v| v.to_string()), s(&it, "categoria"), it.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)],
                    )?;
                }
                "action_plans" => {
                    tx.execute(
                        "INSERT OR IGNORE INTO action_plans (id, codigo, nome, descricao, objetivo, horizonte, itens_json, categoria, ativo) VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9)",
                        params![s(&it, "id"), s(&it, "codigo"), s(&it, "nome"), s(&it, "descricao"), s(&it, "objetivo"), s(&it, "horizonte"), it.get("itens_json").map(|v| v.to_string()), s(&it, "categoria"), it.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)],
                    )?;
                }
                _ => {
                    tx.execute(
                        "INSERT OR IGNORE INTO manuals (id, codigo, titulo, descricao, conteudo, categoria, versao, ativo) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)",
                        params![s(&it, "id"), s(&it, "codigo"), s(&it, "titulo"), s(&it, "descricao"), s(&it, "conteudo"), s(&it, "categoria"), s(&it, "versao"), it.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1)],
                    )?;
                }
            }
        }
    }
    for t in arr("templates") {
        tx.execute(
            "INSERT OR IGNORE INTO templates (id, codigo, nome, categoria, segmento, descricao, conteudo_json, instrucoes, versao, changelog, dependencias_json, builtin, ativo, created_at, updated_at)
             VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,?11,1,1,?12,?12)",
            params![
                s(&t, "id"), s(&t, "codigo"), s(&t, "nome"), s(&t, "categoria"), s(&t, "segmento"), s(&t, "descricao"),
                t.get("conteudo_json").map(|v| v.to_string()), s(&t, "instrucoes"), s(&t, "versao"), s(&t, "changelog"),
                t.get("dependencias_json").map(|v| v.to_string()), now
            ],
        )?;
    }
    for k in arr("kits") {
        tx.execute(
            "INSERT OR IGNORE INTO kits (id, codigo, nome, categoria, segmento, descricao, objetivo, versao, status, builtin, changelog, created_at, updated_at)
             VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9,1,?10,?11,?11)",
            params![
                s(&k, "id"), s(&k, "codigo"), s(&k, "nome"), s(&k, "categoria"), s(&k, "segmento"), s(&k, "descricao"),
                s(&k, "objetivo"), s(&k, "versao"), s(&k, "status"), s(&k, "changelog"), now
            ],
        )?;
        for c in k
            .get("componentes")
            .and_then(|v| v.as_array())
            .cloned()
            .unwrap_or_default()
        {
            tx.execute(
                "INSERT OR IGNORE INTO kit_components (id, id_kit, ordem, tipo, id_componente, titulo, obrigatorio, prazo_dias, instrucoes)
                 VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9)",
                params![
                    s(&c, "id"), s(&k, "id"), c.get("ordem").and_then(|v| v.as_i64()).unwrap_or(1), s(&c, "tipo"),
                    s(&c, "id_componente"), s(&c, "titulo"), c.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1),
                    c.get("prazo_dias").and_then(|v| v.as_i64()), s(&c, "instrucoes")
                ],
            )?;
        }
    }
    Ok(())
}

// ------------------------------------------------------------------ helpers

/// Carrega os parâmetros numéricos de `settings` (chaves CFG_*).
pub fn load_config(conn: &Connection) -> AppResult<HashMap<String, f64>> {
    let mut out = HashMap::new();
    let mut stmt = conn.prepare("SELECT id, valor FROM settings")?;
    let rows = stmt.query_map([], |r| {
        Ok((r.get::<_, String>(0)?, r.get::<_, Option<String>>(1)?))
    })?;
    for row in rows {
        let (k, v) = row?;
        if let Some(v) = v {
            if let Ok(n) = v.trim().parse::<f64>() {
                out.insert(k, n);
            }
        }
    }
    Ok(out)
}

pub fn config_value(conn: &Connection, key: &str) -> AppResult<Option<String>> {
    let v = conn
        .query_row(
            "SELECT valor FROM settings WHERE id = ?1",
            params![key],
            |r| r.get::<_, Option<String>>(0),
        )
        .optional()?;
    Ok(v.flatten())
}

/// Registra uma ação no audit_log (não falha a operação principal em caso de erro).
pub fn audit(
    conn: &Connection,
    ator: &str,
    acao: &str,
    entidade: Option<&str>,
    registro_id: Option<&str>,
    detalhes: Option<&str>,
) {
    let _ = conn.execute(
        "INSERT INTO audit_log (ts, ator, acao, entidade, registro_id, detalhes) VALUES (?1, ?2, ?3, ?4, ?5, ?6)",
        params![now_string(), ator, acao, entidade, registro_id, detalhes],
    );
}

pub fn table_exists(conn: &Connection, table: &str) -> AppResult<bool> {
    let n: i64 = conn.query_row(
        "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = ?1",
        params![table],
        |r| r.get(0),
    )?;
    Ok(n > 0)
}
