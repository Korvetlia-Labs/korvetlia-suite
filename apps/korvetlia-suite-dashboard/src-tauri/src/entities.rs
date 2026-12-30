//! CRUD genérico dirigido por metadados (shared/dashboard/entities.json).
//! O backend é a fonte da verdade: valida tipos, obrigatoriedade, opções, FKs e
//! converte valores monetários (BRL decimal na API <-> centavos inteiros no SQLite).

use crate::db::{audit, parse_date, today_string, APP_VERSION};
use crate::domain;
use crate::error::{AppError, AppResult};
use crate::meta::{EntityDef, FieldDef, Meta};
use chrono::NaiveDate;
use rusqlite::types::Value as SqlValue;
use rusqlite::{params, params_from_iter, Connection, OptionalExtension};
use serde_json::{json, Map, Value};

pub const RESERVED_PARAMS: &[&str] = &[
    "search", "limit", "offset", "sort", "order", "date", "format",
];

pub fn ref_date_from_param(s: Option<&str>) -> AppResult<NaiveDate> {
    match s {
        Some(d) if !d.trim().is_empty() => parse_date(d)
            .ok_or_else(|| AppError::bad_request("Parâmetro 'date' inválido (use AAAA-MM-DD).")),
        _ => parse_date(&today_string()).ok_or_else(|| AppError::internal("data atual inválida")),
    }
}

pub fn json_to_sql(v: &Value) -> SqlValue {
    match v {
        Value::Null => SqlValue::Null,
        Value::Bool(b) => SqlValue::Integer(if *b { 1 } else { 0 }),
        Value::Number(n) => {
            if let Some(i) = n.as_i64() {
                SqlValue::Integer(i)
            } else {
                SqlValue::Real(n.as_f64().unwrap_or(0.0))
            }
        }
        Value::String(s) => SqlValue::Text(s.clone()),
        other => SqlValue::Text(other.to_string()),
    }
}

pub fn sql_to_json(v: rusqlite::types::ValueRef<'_>) -> Value {
    match v {
        rusqlite::types::ValueRef::Null => Value::Null,
        rusqlite::types::ValueRef::Integer(i) => json!(i),
        rusqlite::types::ValueRef::Real(f) => json!(f),
        rusqlite::types::ValueRef::Text(t) => json!(String::from_utf8_lossy(t).to_string()),
        rusqlite::types::ValueRef::Blob(_) => Value::Null,
    }
}

pub fn row_to_map(
    row: &rusqlite::Row<'_>,
    cols: &[String],
) -> rusqlite::Result<Map<String, Value>> {
    let mut m = Map::new();
    for (i, name) in cols.iter().enumerate() {
        m.insert(name.clone(), sql_to_json(row.get_ref(i)?));
    }
    Ok(m)
}

pub fn table_columns(conn: &Connection, table: &str) -> AppResult<Vec<String>> {
    let mut stmt = conn.prepare(&format!("PRAGMA table_info(\"{table}\")"))?;
    let cols = stmt
        .query_map([], |r| r.get::<_, String>(1))?
        .collect::<Result<Vec<_>, _>>()?;
    Ok(cols)
}

pub fn fetch_raw(
    conn: &Connection,
    table: &str,
    id: &str,
) -> AppResult<Option<Map<String, Value>>> {
    let mut stmt = conn.prepare(&format!("SELECT * FROM \"{table}\" WHERE id = ?1"))?;
    let cols: Vec<String> = stmt.column_names().map(|s| s.to_string()).collect();
    let mut rows = stmt.query(params![id])?;
    match rows.next()? {
        Some(row) => Ok(Some(row_to_map(row, &cols)?)),
        None => Ok(None),
    }
}

/// Lê o registro bruto (sem campos derivados) para reconciliação de efeitos antes/depois de editar/excluir.
pub fn get_raw_entity(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    id: &str,
) -> AppResult<Option<Map<String, Value>>> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    let Some(table) = def.table() else {
        return Ok(None);
    };
    fetch_raw(conn, table, id)
}

pub fn query_maps(
    conn: &Connection,
    sql: &str,
    params_v: &[SqlValue],
) -> AppResult<Vec<Map<String, Value>>> {
    let mut stmt = conn.prepare(sql)?;
    let cols: Vec<String> = stmt.column_names().map(|s| s.to_string()).collect();
    let mut rows = stmt.query(params_from_iter(params_v.iter()))?;
    let mut out = Vec::new();
    while let Some(row) = rows.next()? {
        out.push(row_to_map(row, &cols)?);
    }
    Ok(out)
}

pub fn query_one(
    conn: &Connection,
    sql: &str,
    params_v: &[SqlValue],
) -> AppResult<Option<Map<String, Value>>> {
    Ok(query_maps(conn, sql, params_v)?.into_iter().next())
}

pub fn parse_pt_number_str(s: &str) -> Option<f64> {
    let t = s.trim();
    if t.is_empty() {
        return None;
    }
    let norm = if t.contains(',') && t.contains('.') {
        t.replace('.', "").replace(',', ".")
    } else if t.contains(',') {
        t.replace(',', ".")
    } else {
        t.to_string()
    };
    norm.parse::<f64>().ok().filter(|f| f.is_finite())
}

pub fn number_from_json(v: &Value) -> Option<f64> {
    match v {
        Value::Number(n) => n.as_f64().filter(|f| f.is_finite()),
        Value::String(s) => parse_pt_number_str(s),
        _ => None,
    }
}

pub fn cents_from_f64(v: f64) -> i64 {
    (v * 100.0).round() as i64
}

pub fn cents_to_f64(c: i64) -> f64 {
    (c as f64) / 100.0
}

fn valid_id(s: &str) -> bool {
    !s.is_empty()
        && s.len() <= 64
        && s.chars()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, '_' | '-' | '.' | ':'))
}

fn only_digits(s: &str) -> String {
    s.chars().filter(|c| c.is_ascii_digit()).collect()
}

/// CPF: 11 dígitos, não repetidos, com os dois dígitos verificadores módulo 11.
pub fn valid_cpf(raw: &str) -> bool {
    let d = only_digits(raw);
    if d.len() != 11 || d.chars().all(|c| c == d.as_bytes()[0] as char) {
        return false;
    }
    let digits: Vec<u32> = d.chars().filter_map(|c| c.to_digit(10)).collect();
    for n in [9usize, 10] {
        let sum: u32 = (0..n).map(|i| digits[i] * (n as u32 + 1 - i as u32)).sum();
        let rem = sum % 11;
        let expected = if rem < 2 { 0 } else { 11 - rem };
        if digits[n] != expected {
            return false;
        }
    }
    true
}

/// CNPJ: 14 dígitos, não repetidos, com os dois dígitos verificadores módulo 11.
pub fn valid_cnpj(raw: &str) -> bool {
    let d = only_digits(raw);
    if d.len() != 14 || d.chars().all(|c| c == d.as_bytes()[0] as char) {
        return false;
    }
    let digits: Vec<u32> = d.chars().filter_map(|c| c.to_digit(10)).collect();
    let calc = |len: usize| -> u32 {
        let weights: Vec<u32> = if len == 12 {
            vec![5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        } else {
            vec![6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        };
        let sum: u32 = (0..len).map(|i| digits[i] * weights[i]).sum();
        let rem = sum % 11;
        if rem < 2 {
            0
        } else {
            11 - rem
        }
    };
    digits[12] == calc(12) && digits[13] == calc(13)
}

pub fn valid_cep(raw: &str) -> bool {
    let s = raw.trim();
    let bytes = s.as_bytes();
    let shape_ok = match bytes.len() {
        8 => bytes.iter().all(|b| b.is_ascii_digit()),
        9 => {
            bytes[..5].iter().all(|b| b.is_ascii_digit())
                && bytes[5] == b'-'
                && bytes[6..].iter().all(|b| b.is_ascii_digit())
        }
        _ => false,
    };
    shape_ok && !only_digits(s).chars().all(|c| c == '0')
}

/// Validações brasileiras aplicadas no backend conforme o campo de cada entidade.
pub fn validate_brazilian_field(entity: &str, key: &str, value: &str) -> Result<(), String> {
    let v = value.trim();
    if v.is_empty() {
        return Ok(());
    }
    match (entity, key) {
        ("clients", "documento") | ("leads", "documento") => {
            if valid_cpf(v) || valid_cnpj(v) {
                Ok(())
            } else {
                Err("CPF/CNPJ inválido (verifique os dígitos verificadores)".to_string())
            }
        }
        ("suppliers", "cnpj") => {
            if valid_cpf(v) || valid_cnpj(v) {
                Ok(())
            } else {
                Err("CNPJ/CPF inválido (verifique os dígitos verificadores)".to_string())
            }
        }
        ("companies", "cnpj") | ("branches", "cnpj") => {
            if valid_cnpj(v) {
                Ok(())
            } else {
                Err("CNPJ inválido (verifique os dígitos verificadores)".to_string())
            }
        }
        ("clients", "cep") => {
            if valid_cep(v) {
                Ok(())
            } else {
                Err("CEP inválido (use 8 dígitos, com ou sem hífen)".to_string())
            }
        }
        _ => Ok(()),
    }
}

/// Coage e valida um valor de entrada para o valor que será persistido no SQLite.
pub fn coerce_value(field: &FieldDef, value: &Value) -> Result<Value, String> {
    let required = field.required && field.typ != "boolean";
    if value.is_null() {
        if required {
            return Err("campo obrigatório".to_string());
        }
        return Ok(Value::Null);
    }
    // Strings vazias em campos não textuais (ex.: CSV) equivalem a "não informado".
    if let Value::String(s) = value {
        if s.trim().is_empty()
            && !matches!(field.typ.as_str(), "text" | "textarea" | "select" | "json")
        {
            if required {
                return Err("campo obrigatório".to_string());
            }
            return Ok(Value::Null);
        }
    }
    match field.typ.as_str() {
        "id" => {
            let s = value
                .as_str()
                .ok_or_else(|| "ID deve ser texto".to_string())?
                .trim();
            if !valid_id(s) {
                return Err("ID inválido (use letras, números, hífen, sublinhado, ponto ou dois-pontos; até 64 caracteres)".to_string());
            }
            Ok(json!(s))
        }
        "text" | "textarea" | "select" => {
            let s = match value {
                Value::String(s) => s.trim().to_string(),
                _ => return Err("deve ser texto".to_string()),
            };
            if s.is_empty() {
                if required {
                    return Err("campo obrigatório".to_string());
                }
                return Ok(Value::Null);
            }
            if field.typ == "select" {
                if let Some(opts) = &field.options {
                    if !opts.iter().any(|o| o == &s) {
                        return Err(format!(
                            "valor '{s}' não permitido (opções: {})",
                            opts.join(", ")
                        ));
                    }
                }
            }
            if field.format.as_deref() == Some("email") && !s.contains('@') {
                return Err("e-mail inválido".to_string());
            }
            Ok(json!(s))
        }
        "ref" => {
            let s = value
                .as_str()
                .ok_or_else(|| "referência deve ser texto (ID)".to_string())?
                .trim()
                .to_string();
            if s.is_empty() {
                if required {
                    return Err("campo obrigatório".to_string());
                }
                return Ok(Value::Null);
            }
            Ok(json!(s))
        }
        "date" => {
            let s = value
                .as_str()
                .ok_or_else(|| "data deve ser texto AAAA-MM-DD".to_string())?
                .trim();
            if s.is_empty() {
                if required {
                    return Err("campo obrigatório".to_string());
                }
                return Ok(Value::Null);
            }
            let d = parse_date(s).ok_or_else(|| "data inválida (use AAAA-MM-DD)".to_string())?;
            Ok(json!(d.format("%Y-%m-%d").to_string()))
        }
        "datetime" => {
            let s = match value {
                Value::String(s) => s.trim().to_string(),
                _ => return Err("data/hora deve ser texto".to_string()),
            };
            if s.is_empty() {
                return Ok(Value::Null);
            }
            let normalized =
                normalize_datetime(&s).ok_or_else(|| "data/hora inválida".to_string())?;
            Ok(json!(normalized))
        }
        "boolean" => match value {
            Value::Bool(b) => Ok(json!(if *b { 1 } else { 0 })),
            Value::Number(n) => match n.as_i64() {
                Some(0) => Ok(json!(0)),
                Some(1) => Ok(json!(1)),
                _ => Err("booleano inválido (use true/false)".to_string()),
            },
            Value::String(s) => match s.trim().to_lowercase().as_str() {
                "true" | "1" | "sim" | "s" | "yes" => Ok(json!(1)),
                "false" | "0" | "nao" | "não" | "n" | "no" | "" => Ok(json!(0)),
                _ => Err("booleano inválido (use true/false)".to_string()),
            },
            _ => Err("booleano inválido".to_string()),
        },
        "integer" => {
            let n = number_from_json(value).ok_or_else(|| "número inteiro esperado".to_string())?;
            if (n.fract()).abs() > 1e-9 {
                return Err("número inteiro esperado".to_string());
            }
            check_range(field, n)?;
            let r = n.round() as i64;
            Ok(json!(r))
        }
        "number" | "percent" => {
            let n = number_from_json(value).ok_or_else(|| "número esperado".to_string())?;
            check_range(field, n)?;
            Ok(json!(n))
        }
        "money" => {
            let n =
                number_from_json(value).ok_or_else(|| "valor monetário esperado".to_string())?;
            if n.abs() > 1e12 {
                return Err("valor monetário fora do limite".to_string());
            }
            Ok(json!(cents_from_f64(n)))
        }
        "json" => {
            let parsed: Value = match value {
                Value::String(s) => {
                    let t = s.trim();
                    if t.is_empty() {
                        if required {
                            return Err("campo obrigatório".to_string());
                        }
                        return Ok(Value::Null);
                    }
                    serde_json::from_str(t).map_err(|e| format!("JSON inválido: {e}"))?
                }
                other => other.clone(),
            };
            let s = serde_json::to_string(&parsed).map_err(|e| format!("JSON inválido: {e}"))?;
            Ok(json!(s))
        }
        other => Err(format!("tipo de campo não suportado: {other}")),
    }
}

fn check_range(field: &FieldDef, n: f64) -> Result<(), String> {
    if let Some(min) = field.min {
        if n < min - 1e-9 {
            return Err(format!("valor abaixo do mínimo ({min})"));
        }
    }
    if let Some(max) = field.max {
        if n > max + 1e-9 {
            return Err(format!("valor acima do máximo ({max})"));
        }
    }
    Ok(())
}

pub fn normalize_datetime(s: &str) -> Option<String> {
    if let Ok(dt) = chrono::DateTime::parse_from_rfc3339(s) {
        return Some(
            dt.with_timezone(&chrono::Local)
                .format("%Y-%m-%d %H:%M:%S")
                .to_string(),
        );
    }
    if chrono::NaiveDateTime::parse_from_str(s, "%Y-%m-%d %H:%M:%S").is_ok() {
        return Some(s.to_string());
    }
    if chrono::NaiveDateTime::parse_from_str(s, "%Y-%m-%dT%H:%M:%S").is_ok() {
        return Some(s.replace('T', " "));
    }
    None
}

pub fn check_ref_exists(
    conn: &Connection,
    meta: &Meta,
    field: &FieldDef,
    db_value: &Value,
) -> AppResult<()> {
    if field.typ != "ref" || db_value.is_null() {
        return Ok(());
    }
    let target = field
        .reference
        .as_deref()
        .ok_or_else(|| AppError::internal("campo ref sem destino"))?;
    let table = meta
        .table(target)
        .ok_or_else(|| AppError::internal(format!("referência inválida: {target}")))?;
    let id = db_value.as_str().unwrap_or_default();
    let exists: Option<i64> = conn
        .query_row(
            &format!("SELECT 1 FROM \"{table}\" WHERE id = ?1"),
            params![id],
            |r| r.get(0),
        )
        .optional()?;
    if exists.is_none() {
        return Err(AppError::validation(format!(
            "Referência inexistente em '{}' (campo '{}': {})",
            field.label, field.key, id
        )));
    }
    Ok(())
}

pub fn next_id(conn: &Connection, table: &str, prefix: &str) -> AppResult<String> {
    let like = format!("{prefix}-%");
    let mut stmt = conn.prepare(&format!("SELECT id FROM \"{table}\" WHERE id LIKE ?1"))?;
    let ids: Vec<String> = stmt
        .query_map(params![like], |r| r.get(0))?
        .collect::<Result<Vec<_>, _>>()?;
    let mut max = 0i64;
    for id in ids {
        if let Some(suffix) = id.strip_prefix(&format!("{prefix}-")) {
            if let Ok(n) = suffix.parse::<i64>() {
                if n > max {
                    max = n;
                }
            }
        }
    }
    Ok(format!("{prefix}-{:04}", max + 1))
}

fn now_auto(entity: &EntityDef) -> Vec<(String, Value)> {
    let now = crate::db::now_string();
    entity
        .auto_fields()
        .iter()
        .map(|f| (f.key.clone(), json!(now)))
        .collect()
}

pub fn create_entity_err(e: rusqlite::Error, entity_label: &str) -> AppError {
    sql_err(e, entity_label)
}

fn sql_err(e: rusqlite::Error, entity_label: &str) -> AppError {
    if let rusqlite::Error::SqliteFailure(err, msg) = &e {
        let text = msg.clone().unwrap_or_default();
        if text.contains("UNIQUE") {
            return AppError::conflict(format!(
                "Já existe {entity_label} com valor duplicado em campo único ({text})."
            ));
        }
        if text.contains("FOREIGN KEY") {
            return AppError::conflict(format!(
                "Operação bloqueada em {entity_label}: registro referenciado por outros cadastros."
            ));
        }
        if text.contains("NOT NULL") {
            return AppError::validation(format!(
                "Campo obrigatório não informado em {entity_label}."
            ));
        }
        let _ = err;
    }
    e.into()
}

pub fn apply_defaults(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    payload: &Map<String, Value>,
    require_all_required: bool,
) -> AppResult<Vec<(String, SqlValue)>> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual {
        return Err(AppError::bad_request(format!(
            "Entidade '{entity}' é somente leitura (derivada)."
        )));
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
    let fields = def.writable_fields();
    let _ = table;
    let mut errors: Vec<Value> = Vec::new();
    let mut out: Vec<(String, SqlValue)> = Vec::new();
    for key in payload.keys() {
        let allowed = key == "id"
            || fields.iter().any(|f| &f.key == key)
            || def.auto_fields().iter().any(|f| &f.key == key);
        if !allowed {
            errors.push(json!({"field": key, "error": "campo desconhecido ou somente leitura"}));
        }
    }
    for f in fields {
        let raw = match payload.get(&f.key) {
            Some(v) => v.clone(),
            None => match &f.default {
                Some(d) => d.clone(),
                None => {
                    if require_all_required && f.required && f.typ != "boolean" {
                        errors.push(json!({"field": f.key, "error": "campo obrigatório"}));
                    }
                    continue;
                }
            },
        };
        match coerce_value(f, &raw) {
            Ok(dbv) => {
                if let Err(e) = check_ref_exists(conn, meta, f, &dbv) {
                    errors.push(json!({"field": f.key, "error": e.message}));
                    continue;
                }
                if let Value::String(s) = &dbv {
                    if let Err(e) = validate_brazilian_field(entity, &f.key, s) {
                        errors.push(json!({"field": f.key, "error": e}));
                        continue;
                    }
                }
                out.push((f.key.clone(), json_to_sql(&dbv)));
            }
            Err(e) => errors.push(json!({"field": f.key, "error": e})),
        }
    }
    if !errors.is_empty() {
        return Err(AppError::validation("Dados inválidos.").with_details(json!(errors)));
    }
    Ok(out)
}

pub fn create_entity(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Map<String, Value>> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual || def.readonly {
        return Err(AppError::new(
            405,
            format!("Entidade '{entity}' é somente leitura."),
        ));
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?
        .to_string();
    let obj = payload
        .as_object()
        .ok_or_else(|| AppError::bad_request("Corpo deve ser um objeto JSON."))?;

    let id_value: String = match obj.get("id") {
        Some(Value::String(s)) if !s.trim().is_empty() => {
            let s = s.trim().to_string();
            if !valid_id(&s) {
                return Err(AppError::validation("ID inválido.")
                    .with_details(json!([{"field": "id", "error": "formato inválido"}])));
            }
            s
        }
        Some(Value::Null) | None => match &def.prefix {
            Some(p) => next_id(conn, &table, p)?,
            None => {
                return Err(
                    AppError::validation("ID (chave) é obrigatório para esta entidade.")
                        .with_details(json!([{"field": "id", "error": "campo obrigatório"}])),
                );
            }
        },
        _ => return Err(AppError::validation("ID deve ser texto.")),
    };

    let mut cols_vals = apply_defaults(conn, meta, entity, obj, true)?;
    // Garante que um ID informado manualmente não sobrescreva um registro existente.
    if obj
        .get("id")
        .and_then(|v| v.as_str())
        .map(|s| !s.trim().is_empty())
        .unwrap_or(false)
        && fetch_raw(conn, &table, &id_value)?.is_some()
    {
        return Err(AppError::conflict(format!(
            "Já existe registro com id '{id_value}' em {}.",
            def.label
        )));
    }
    for (k, v) in now_auto(def) {
        cols_vals.retain(|(ck, _)| ck != &k);
        cols_vals.push((k, json_to_sql(&v)));
    }

    let mut cols: Vec<String> = vec!["\"id\"".to_string()];
    let mut vals: Vec<SqlValue> = vec![SqlValue::Text(id_value.clone())];
    for (k, v) in &cols_vals {
        cols.push(format!("\"{k}\""));
        vals.push(v.clone());
    }
    let placeholders: Vec<String> = (1..=cols.len()).map(|i| format!("?{i}")).collect();
    let sql = format!(
        "INSERT INTO \"{table}\" ({}) VALUES ({})",
        cols.join(", "),
        placeholders.join(", ")
    );
    conn.execute(&sql, params_from_iter(vals.iter()))
        .map_err(|e| sql_err(e, &def.label))?;
    audit(conn, ator, "criar", Some(entity), Some(&id_value), None);

    let raw = fetch_raw(conn, &table, &id_value)?
        .ok_or_else(|| AppError::internal("registro não encontrado após inserção"))?;
    let today = ref_date_from_param(None)?;
    to_api_record(conn, entity, def, &raw, today)
}

pub fn update_entity(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    id: &str,
    payload: &Value,
    ator: &str,
    ref_date: NaiveDate,
) -> AppResult<Map<String, Value>> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual || def.readonly {
        return Err(AppError::new(
            405,
            format!("Entidade '{entity}' é somente leitura."),
        ));
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?
        .to_string();
    let obj = payload
        .as_object()
        .ok_or_else(|| AppError::bad_request("Corpo deve ser um objeto JSON."))?;
    if fetch_raw(conn, &table, id)?.is_none() {
        return Err(AppError::not_found(format!(
            "Registro '{id}' não encontrado em {}.",
            def.label
        )));
    }
    let fields = def.writable_fields();
    let mut errors: Vec<Value> = Vec::new();
    let mut updates: Vec<(String, SqlValue)> = Vec::new();
    for (key, raw) in obj {
        if key == "id" {
            if raw.as_str() != Some(id) {
                errors.push(json!({"field": "id", "error": "o ID não pode ser alterado"}));
            }
            continue;
        }
        let f = match fields.iter().find(|f| &f.key == key) {
            Some(f) => *f,
            None => {
                errors
                    .push(json!({"field": key, "error": "campo desconhecido ou somente leitura"}));
                continue;
            }
        };
        if f.required
            && f.typ != "boolean"
            && (raw.is_null() || raw.as_str().map(|s| s.trim().is_empty()).unwrap_or(false))
        {
            errors.push(json!({"field": key, "error": "campo obrigatório não pode ficar vazio"}));
            continue;
        }
        match coerce_value(f, raw) {
            Ok(dbv) => {
                if let Err(e) = check_ref_exists(conn, meta, f, &dbv) {
                    errors.push(json!({"field": key, "error": e.message}));
                    continue;
                }
                if let Value::String(s) = &dbv {
                    if let Err(e) = validate_brazilian_field(entity, &f.key, s) {
                        errors.push(json!({"field": key, "error": e}));
                        continue;
                    }
                }
                updates.push((key.clone(), json_to_sql(&dbv)));
            }
            Err(e) => errors.push(json!({"field": key, "error": e})),
        }
    }
    if !errors.is_empty() {
        return Err(AppError::validation("Dados inválidos.").with_details(json!(errors)));
    }
    for (k, v) in now_auto(def) {
        updates.retain(|(ck, _)| ck != &k);
        updates.push((k, json_to_sql(&v)));
    }
    if !updates.is_empty() {
        let sets: Vec<String> = updates
            .iter()
            .enumerate()
            .map(|(i, (k, _))| format!("\"{k}\" = ?{}", i + 1))
            .collect();
        let sql = format!(
            "UPDATE \"{table}\" SET {} WHERE id = ?{}",
            sets.join(", "),
            updates.len() + 1
        );
        let mut vals: Vec<SqlValue> = updates.into_iter().map(|(_, v)| v).collect();
        vals.push(SqlValue::Text(id.to_string()));
        conn.execute(&sql, params_from_iter(vals.iter()))
            .map_err(|e| sql_err(e, &def.label))?;
        audit(conn, ator, "atualizar", Some(entity), Some(id), None);
    }
    let raw = fetch_raw(conn, &table, id)?
        .ok_or_else(|| AppError::not_found(format!("Registro '{id}' não encontrado.")))?;
    to_api_record(conn, entity, def, &raw, ref_date)
}

pub fn delete_entity(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    id: &str,
    ator: &str,
) -> AppResult<()> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual || def.readonly {
        return Err(AppError::new(
            405,
            format!("Entidade '{entity}' é somente leitura."),
        ));
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
    let raw = fetch_raw(conn, table, id)?.ok_or_else(|| {
        AppError::not_found(format!("Registro '{id}' não encontrado em {}.", def.label))
    })?;
    if matches!(entity, "templates" | "kits")
        && raw.get("builtin").and_then(|v| v.as_i64()).unwrap_or(0) == 1
    {
        let what = if entity == "templates" {
            "Modelo integrado"
        } else {
            "Kit integrado"
        };
        return Err(AppError::conflict(format!(
            "{what} não pode ser excluído. Duplique-o para criar uma versão personalizada."
        )));
    }
    if entity == "settings" && id.starts_with("CFG_") {
        return Err(AppError::conflict(
            "Parâmetros CFG_* podem ser editados, mas não excluídos.",
        ));
    }
    let res = conn.execute(
        &format!("DELETE FROM \"{table}\" WHERE id = ?1"),
        params![id],
    );
    match res {
        Ok(0) => Err(AppError::not_found(format!(
            "Registro '{id}' não encontrado."
        ))),
        Ok(_) => {
            audit(conn, ator, "excluir", Some(entity), Some(id), None);
            Ok(())
        }
        Err(e) => Err(sql_err(e, &def.label)),
    }
}

// ------------------------------------------------------------------ API conversion

pub fn db_to_api(field: &FieldDef, v: Value) -> Value {
    match field.typ.as_str() {
        "money" => match v.as_i64() {
            Some(c) => json!(cents_to_f64(c)),
            None => Value::Null,
        },
        "boolean" => json!(v.as_i64().map(|n| n != 0).unwrap_or(false)),
        "json" => match &v {
            Value::String(s) if !s.is_empty() => {
                serde_json::from_str::<Value>(s).unwrap_or(Value::Null)
            }
            Value::Null => Value::Null,
            other => other.clone(),
        },
        _ => v,
    }
}

pub fn to_api_record(
    conn: &Connection,
    entity: &str,
    def: &EntityDef,
    raw: &Map<String, Value>,
    ref_date: NaiveDate,
) -> AppResult<Map<String, Value>> {
    let _ = conn;
    let mut out = Map::new();
    out.insert(
        "id".to_string(),
        raw.get("id").cloned().unwrap_or(Value::Null),
    );
    for f in &def.fields {
        if f.typ == "id" {
            continue;
        }
        let v = raw.get(&f.key).cloned().unwrap_or(Value::Null);
        out.insert(f.key.clone(), db_to_api(f, v));
    }
    for c in def.computed_fields() {
        out.entry(c.key.clone()).or_insert(Value::Null);
    }
    domain::enrich_record(conn, entity, def, &mut out, ref_date)?;
    Ok(out)
}

#[allow(clippy::too_many_arguments)]
pub fn list_entity(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    filters: &[(String, String)],
    ref_date: NaiveDate,
    search: Option<&str>,
    sort: Option<&str>,
    limit: i64,
    offset: i64,
) -> AppResult<Value> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual {
        return domain::list_virtual(conn, meta, entity, ref_date, search, filters, limit, offset);
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
    let cols = table_columns(conn, table)?;
    let mut wheres: Vec<String> = Vec::new();
    let mut params_v: Vec<SqlValue> = Vec::new();
    for (k, v) in filters {
        if !cols.contains(k) {
            return Err(AppError::bad_request(format!(
                "Filtro inválido: coluna '{k}' não existe em {entity}."
            )));
        }
        wheres.push(format!("\"{k}\" = ?{}", params_v.len() + 1));
        params_v.push(SqlValue::Text(v.clone()));
    }
    if let Some(term) = search.map(|s| s.trim()).filter(|s| !s.is_empty()) {
        let escaped = term
            .replace('\\', "\\\\")
            .replace('%', "\\%")
            .replace('_', "\\_");
        let like = format!("%{escaped}%");
        let searchable: Vec<&FieldDef> = def
            .fields
            .iter()
            .filter(|f| {
                !f.computed
                    && matches!(
                        f.typ.as_str(),
                        "text" | "textarea" | "select" | "ref" | "id"
                    )
            })
            .collect();
        let mut ors: Vec<String> = Vec::new();
        for f in searchable {
            if f.typ == "id" {
                ors.push("CAST(\"id\" AS TEXT) LIKE ? ESCAPE '\\'".to_string());
            } else {
                ors.push(format!(
                    "COALESCE(CAST(\"{k}\" AS TEXT), '') LIKE ? ESCAPE '\\'",
                    k = f.key
                ));
            }
            params_v.push(SqlValue::Text(like.clone()));
        }
        if !ors.is_empty() {
            wheres.push(format!("({})", ors.join(" OR ")));
        }
    }
    let where_sql = if wheres.is_empty() {
        String::new()
    } else {
        format!(" WHERE {}", wheres.join(" AND "))
    };

    // ORDER BY validado contra as colunas reais da tabela.
    let order_sql = match sort.map(|s| s.trim()).filter(|s| !s.is_empty()) {
        Some(s) => {
            let (col, dir) = match s.split_once(':') {
                Some((c, d)) => (c.trim(), d.trim().to_ascii_lowercase()),
                None => (s, "asc".to_string()),
            };
            if !cols.contains(&col.to_string()) {
                return Err(AppError::bad_request(format!(
                    "Ordenação inválida: coluna '{col}'."
                )));
            }
            format!("\"{col}\" {}", if dir == "desc" { "DESC" } else { "ASC" })
        }
        None => match &def.default_order {
            Some(o) => {
                // default_order é estático e confiável (metadados), mas validamos os identificadores.
                o.split(',')
                    .filter_map(|part| {
                        let mut it = part.split_whitespace();
                        let col = it.next()?;
                        if !cols.contains(&col.to_string()) {
                            return None;
                        }
                        let dir = it.next().unwrap_or("ASC").to_ascii_uppercase();
                        Some(format!(
                            "\"{col}\" {}",
                            if dir == "DESC" { "DESC" } else { "ASC" }
                        ))
                    })
                    .collect::<Vec<_>>()
                    .join(", ")
            }
            None => "\"id\" ASC".to_string(),
        },
    };
    let order_sql = if order_sql.is_empty() {
        "\"id\" ASC".to_string()
    } else {
        order_sql
    };

    let total: i64 = conn.query_row(
        &format!("SELECT COUNT(*) FROM \"{table}\"{where_sql}"),
        params_from_iter(params_v.iter()),
        |r| r.get(0),
    )?;
    let limit = limit.clamp(1, 1000);
    let offset = offset.max(0);
    let sql = format!(
        "SELECT * FROM \"{table}\"{where_sql} ORDER BY {order_sql} LIMIT {limit} OFFSET {offset}"
    );
    let raws = query_maps(conn, &sql, &params_v)?;
    let mut items = Vec::with_capacity(raws.len());
    for raw in &raws {
        items.push(Value::Object(to_api_record(
            conn, entity, def, raw, ref_date,
        )?));
    }
    Ok(json!({"items": items, "total": total, "limit": limit, "offset": offset}))
}

pub fn get_entity(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    id: &str,
    ref_date: NaiveDate,
) -> AppResult<Value> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual {
        let all = domain::list_virtual(
            conn,
            meta,
            entity,
            ref_date,
            None,
            &[("id".to_string(), id.to_string())],
            1,
            0,
        )?;
        let first = all
            .get("items")
            .and_then(|v| v.as_array())
            .and_then(|a| a.first())
            .cloned();
        return first.ok_or_else(|| {
            AppError::not_found(format!("Registro '{id}' não encontrado em {entity}."))
        });
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
    let raw = fetch_raw(conn, table, id)?.ok_or_else(|| {
        AppError::not_found(format!("Registro '{id}' não encontrado em {}.", def.label))
    })?;
    Ok(Value::Object(to_api_record(
        conn, entity, def, &raw, ref_date,
    )?))
}

/// Opções leves (id + rótulo) para selects de referência.
pub fn entity_options(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    limit: i64,
) -> AppResult<Value> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual {
        return Err(AppError::bad_request(
            "Entidade derivada não possui opções.",
        ));
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
    let label = def.display_field();
    let label_expr = if label == "id" {
        "\"id\"".to_string()
    } else {
        format!("\"{label}\"")
    };
    let limit = limit.clamp(1, 2000);
    let sql = format!("SELECT \"id\" AS id, {label_expr} AS label FROM \"{table}\" ORDER BY {label_expr} LIMIT {limit}");
    let raws = query_maps(conn, &sql, &[])?;
    let mut out = Vec::new();
    for r in raws {
        let id = r.get("id").cloned().unwrap_or(Value::Null);
        let lbl = r.get("label").cloned().unwrap_or(Value::Null);
        let text = match &lbl {
            Value::String(s) if !s.is_empty() => format!("{s} ({})", id.as_str().unwrap_or("")),
            _ => id.as_str().unwrap_or("").to_string(),
        };
        out.push(json!({"id": id, "label": text}));
    }
    Ok(json!({"items": out}))
}

pub fn app_info() -> Value {
    json!({
        "version": APP_VERSION,
        "product_id": crate::db::PRODUCT_ID,
        "product": crate::db::PRODUCT_NAME,
    })
}
