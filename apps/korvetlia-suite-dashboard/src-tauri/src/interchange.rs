//! Exportação/importação JSON e CSV (UTF-8, PT-BR aware), com validação prévia,
//! confirmação explícita e backup automático antes de gravar.

use crate::backup;
use crate::db::{audit, now_rfc3339, APP_VERSION, PRODUCT_ID};
use crate::entities::{
    coerce_value, create_entity, db_to_api, fetch_raw, query_maps, ref_date_from_param,
    update_entity,
};
use crate::error::{AppError, AppResult};
use crate::meta::{EntityDef, Meta};
use rusqlite::Connection;
use serde_json::{json, Map, Value};
use std::path::Path;

// --------------------------------------------------------------------- CSV helpers

/// Detecta o delimitador (';' ou ',') a partir da primeira linha (fora de aspas).
fn detect_delimiter(text: &str) -> char {
    let first_line: String = text
        .lines()
        .next()
        .unwrap_or("")
        .chars()
        .take(4000)
        .collect();
    let mut in_quotes = false;
    let (mut semi, mut comma) = (0i32, 0i32);
    let mut chars = first_line.chars().peekable();
    while let Some(c) = chars.next() {
        match c {
            '"' => {
                if in_quotes && chars.peek() == Some(&'"') {
                    chars.next();
                } else {
                    in_quotes = !in_quotes;
                }
            }
            ';' if !in_quotes => semi += 1,
            ',' if !in_quotes => comma += 1,
            _ => {}
        }
    }
    if semi >= comma && semi > 0 {
        ';'
    } else {
        ','
    }
}

pub fn parse_csv(text: &str) -> Vec<Vec<String>> {
    let text = text.strip_prefix('\u{feff}').unwrap_or(text);
    let delim = detect_delimiter(text);
    let mut rows: Vec<Vec<String>> = Vec::new();
    let mut row: Vec<String> = Vec::new();
    let mut field = String::new();
    let mut in_quotes = false;
    let mut chars = text.chars().peekable();
    let mut any_field = false;
    while let Some(c) = chars.next() {
        if in_quotes {
            if c == '"' {
                if chars.peek() == Some(&'"') {
                    field.push('"');
                    chars.next();
                } else {
                    in_quotes = false;
                }
            } else {
                field.push(c);
            }
            continue;
        }
        match c {
            '"' if field.is_empty() => {
                in_quotes = true;
                any_field = true;
            }
            c if c == delim => {
                row.push(std::mem::take(&mut field));
                any_field = true;
            }
            '\r' => {}
            '\n' => {
                if any_field || !field.is_empty() {
                    row.push(std::mem::take(&mut field));
                    rows.push(std::mem::take(&mut row));
                }
                field.clear();
                any_field = false;
            }
            other => {
                field.push(other);
                any_field = true;
            }
        }
    }
    if any_field || !field.is_empty() || !row.is_empty() {
        row.push(field);
        rows.push(row);
    }
    // Ignora linhas totalmente vazias.
    rows.into_iter()
        .filter(|r| !(r.len() == 1 && r[0].trim().is_empty()))
        .collect()
}

fn csv_escape(s: &str, delim: char) -> String {
    if s.contains(delim) || s.contains('"') || s.contains('\n') || s.contains('\r') {
        format!("\"{}\"", s.replace('"', "\"\""))
    } else {
        s.to_string()
    }
}

fn value_to_csv_cell(field: &crate::meta::FieldDef, v: &Value) -> String {
    let api = db_to_api(field, v.clone());
    match api {
        Value::Null => String::new(),
        Value::Bool(b) => {
            if b {
                "Sim".to_string()
            } else {
                "Não".to_string()
            }
        }
        Value::Number(n) => {
            if field.typ == "money" {
                format!("{:.2}", n.as_f64().unwrap_or(0.0))
            } else {
                n.to_string()
            }
        }
        Value::String(s) => s,
        other => other.to_string(),
    }
}

fn export_columns(def: &EntityDef) -> Vec<&crate::meta::FieldDef> {
    let mut cols: Vec<&crate::meta::FieldDef> =
        def.fields.iter().filter(|f| f.typ == "id").collect();
    cols.extend(def.writable_fields());
    cols
}

// --------------------------------------------------------------------- export

pub fn export_entity(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    format: &str,
) -> AppResult<(String, String, Vec<u8>)> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual {
        return Err(AppError::bad_request("Entidades derivadas (ex.: stock_balances) não têm exportação própria; exporte os produtos e movimentos."));
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?;
    let order = def
        .default_order
        .clone()
        .unwrap_or_else(|| "id ASC".to_string());
    let order = order.replace(';', "");
    let rows = query_maps(
        conn,
        &format!("SELECT * FROM \"{table}\" ORDER BY {order}"),
        &[],
    )?;
    let cols = export_columns(def);
    match format {
        "csv" => {
            let mut out = String::from("\u{feff}");
            out.push_str(
                &cols
                    .iter()
                    .map(|c| csv_escape(&c.key, ';'))
                    .collect::<Vec<_>>()
                    .join(";"),
            );
            out.push_str("\r\n");
            for r in &rows {
                let cells: Vec<String> = cols
                    .iter()
                    .map(|c| {
                        csv_escape(
                            &value_to_csv_cell(c, r.get(&c.key).unwrap_or(&Value::Null)),
                            ';',
                        )
                    })
                    .collect();
                out.push_str(&cells.join(";"));
                out.push_str("\r\n");
            }
            Ok((
                format!("{entity}.csv"),
                "text/csv; charset=utf-8".to_string(),
                out.into_bytes(),
            ))
        }
        "json" => {
            let items: Vec<Value> = rows
                .iter()
                .map(|r| {
                    let mut m = Map::new();
                    for c in &cols {
                        m.insert(
                            c.key.clone(),
                            db_to_api(c, r.get(&c.key).cloned().unwrap_or(Value::Null)),
                        );
                    }
                    Value::Object(m)
                })
                .collect();
            let body = serde_json::to_vec_pretty(&items)?;
            Ok((
                format!("{entity}.json"),
                "application/json; charset=utf-8".to_string(),
                body,
            ))
        }
        other => Err(AppError::bad_request(format!(
            "Formato de exportação não suportado: '{other}' (use csv ou json)."
        ))),
    }
}

pub fn export_all(conn: &Connection, meta: &Meta) -> AppResult<Value> {
    let mut entities = Map::new();
    for (name, def) in &meta.defs {
        if def.is_virtual || def.table.is_none() {
            continue;
        }
        let table = def.table().unwrap();
        let order = def
            .default_order
            .clone()
            .unwrap_or_else(|| "id ASC".to_string());
        let rows = query_maps(
            conn,
            &format!(
                "SELECT * FROM \"{table}\" ORDER BY {}",
                order.replace(';', "")
            ),
            &[],
        )?;
        let cols = export_columns(def);
        let items: Vec<Value> = rows
            .iter()
            .map(|r| {
                let mut m = Map::new();
                for c in &cols {
                    m.insert(
                        c.key.clone(),
                        db_to_api(c, r.get(&c.key).cloned().unwrap_or(Value::Null)),
                    );
                }
                Value::Object(m)
            })
            .collect();
        entities.insert(name.clone(), Value::Array(items));
    }
    Ok(json!({
        "format": "korvetlia-export",
        "version": 1,
        "product_id": PRODUCT_ID,
        "app_version": APP_VERSION,
        "exported_at": now_rfc3339(),
        "note": "Exportação somente dos campos persistidos (sem colunas derivadas). Senhas e chaves não são armazenadas pelo app.",
        "entities": entities,
    }))
}

// --------------------------------------------------------------------- import

fn rows_from_payload(payload: &Value, def: &EntityDef) -> AppResult<Vec<Map<String, Value>>> {
    let format = payload
        .get("format")
        .and_then(|v| v.as_str())
        .unwrap_or("json")
        .to_lowercase();
    let data = payload.get("data").cloned().unwrap_or(Value::Null);
    match format.as_str() {
        "json" => {
            let arr: Vec<Value> = match data {
                Value::String(s) => {
                    let parsed: Value = serde_json::from_str(&s)
                        .map_err(|e| AppError::validation(format!("JSON inválido: {e}")))?;
                    match parsed {
                        Value::Array(a) => a,
                        Value::Object(o) => o
                            .get("items")
                            .and_then(|v| v.as_array())
                            .cloned()
                            .ok_or_else(|| {
                                AppError::validation(
                                    "JSON deve ser uma lista de objetos ou {\"items\": [...]}.",
                                )
                            })?,
                        _ => {
                            return Err(AppError::validation("JSON deve ser uma lista de objetos."))
                        }
                    }
                }
                Value::Array(a) => a,
                Value::Object(o) => match o.get("items").and_then(|v| v.as_array()) {
                    Some(a) => a.clone(),
                    None => {
                        return Err(AppError::validation(
                            "JSON deve ser uma lista de objetos ou {\"items\": [...]}.",
                        ))
                    }
                },
                _ => {
                    return Err(AppError::validation(
                        "Campo 'data' deve conter a lista de registros.",
                    ))
                }
            };
            let mut out = Vec::new();
            for (i, v) in arr.into_iter().enumerate() {
                match v {
                    Value::Object(m) => out.push(m),
                    _ => {
                        return Err(AppError::validation(format!(
                            "Item {} não é um objeto JSON.",
                            i + 1
                        )))
                    }
                }
            }
            Ok(out)
        }
        "csv" => {
            let text = data
                .as_str()
                .ok_or_else(|| AppError::validation("Campo 'data' deve conter o texto CSV."))?;
            let parsed = parse_csv(text);
            if parsed.is_empty() {
                return Ok(Vec::new());
            }
            let headers: Vec<String> = parsed[0]
                .iter()
                .map(|h| h.trim().trim_start_matches('\u{feff}').to_string())
                .collect();
            if headers.iter().any(|h| h.is_empty()) {
                return Err(AppError::validation("Cabeçalho CSV contém coluna vazia."));
            }
            let known: Vec<String> = export_columns(def).iter().map(|f| f.key.clone()).collect();
            let unknown: Vec<&String> = headers.iter().filter(|h| !known.contains(h)).collect();
            if !unknown.is_empty() {
                return Err(AppError::validation(format!(
                    "Colunas desconhecidas no CSV: {}. Colunas aceitas: {}",
                    unknown
                        .iter()
                        .map(|s| s.as_str())
                        .collect::<Vec<_>>()
                        .join(", "),
                    known.join(", ")
                )));
            }
            let mut out = Vec::new();
            for (ri, cells) in parsed.iter().skip(1).enumerate() {
                if cells.len() > headers.len()
                    && cells[headers.len()..].iter().any(|c| !c.trim().is_empty())
                {
                    return Err(AppError::validation(format!(
                        "Linha {} do CSV tem mais colunas que o cabeçalho.",
                        ri + 2
                    )));
                }
                let mut m = Map::new();
                for (i, h) in headers.iter().enumerate() {
                    let cell = cells.get(i).cloned().unwrap_or_default();
                    m.insert(h.clone(), Value::String(cell));
                }
                out.push(m);
            }
            Ok(out)
        }
        other => Err(AppError::validation(format!(
            "Formato de importação não suportado: '{other}' (use csv ou json)."
        ))),
    }
}

fn validate_row_shape(def: &EntityDef, row: &Map<String, Value>) -> Vec<String> {
    let fields = def.writable_fields();
    let mut errs = Vec::new();
    for key in row.keys() {
        let ok = key == "id" || fields.iter().any(|f| &f.key == key);
        if !ok {
            errs.push(format!("campo desconhecido ou somente leitura: '{key}'"));
        }
    }
    if let Some(idv) = row.get("id") {
        if !idv.is_null()
            && !(idv.is_string() && idv.as_str().map(|s| s.trim().is_empty()).unwrap_or(true))
        {
            let id_field = crate::meta::FieldDef {
                key: "id".into(),
                label: "ID".into(),
                typ: "id".into(),
                ..Default::default()
            };
            if let Err(e) = coerce_value(&id_field, idv) {
                errs.push(format!("id: {e}"));
            }
        }
    }
    // Valida tipos/obrigatoriedade/opções/refs sem gravar.
    for f in &fields {
        match row.get(&f.key) {
            Some(v) => {
                if let Err(e) = coerce_value(f, v) {
                    errs.push(format!("{}: {e}", f.key));
                }
            }
            None => {
                if f.required && f.typ != "boolean" && f.default.is_none() {
                    errs.push(format!("{}: campo obrigatório ausente", f.key));
                }
            }
        }
    }
    errs
}

fn normalize_row(def: &EntityDef, row: &Map<String, Value>) -> Map<String, Value> {
    // Mantém apenas as chaves informadas (o update é parcial; o create aplica defaults).
    let fields = def.writable_fields();
    let mut out = Map::new();
    for (k, v) in row {
        if k == "id" || fields.iter().any(|f| &f.key == k) {
            out.insert(k.clone(), v.clone());
        }
    }
    out
}

/// Mensagem legível de um AppError, incluindo erros por campo quando existirem.
fn error_text(e: &AppError) -> String {
    if let Some(Value::Array(items)) = &e.details {
        let parts: Vec<String> = items
            .iter()
            .filter_map(|d| {
                let field = d.get("field").and_then(|v| v.as_str());
                let err = d.get("error").and_then(|v| v.as_str())?;
                Some(match field {
                    Some(f) => format!("{f}: {err}"),
                    None => err.to_string(),
                })
            })
            .collect();
        if !parts.is_empty() {
            return format!("{} {}", e.message, parts.join("; "));
        }
    }
    e.message.clone()
}

#[allow(clippy::too_many_arguments)]
fn apply_row(
    conn: &Connection,
    meta: &Meta,
    entity: &str,
    def: &EntityDef,
    table: &str,
    row: &Map<String, Value>,
    mode: &str,
    ator: &str,
    today: chrono::NaiveDate,
) -> AppResult<&'static str> {
    let _ = def;
    let id = row
        .get("id")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    let existing = match &id {
        Some(i) => fetch_raw(conn, table, i)?,
        None => None,
    };
    if existing.is_some() {
        if mode == "insert" {
            let i = id.unwrap_or_default();
            return Err(AppError::conflict(format!(
                "Registro com id '{i}' já existe (use mode 'upsert' para atualizar)."
            )));
        }
        let i = id.unwrap_or_default();
        update_entity(
            conn,
            meta,
            entity,
            &i,
            &Value::Object(row.clone()),
            ator,
            today,
        )
        .map(|_| "updated")
    } else {
        create_entity(conn, meta, entity, &Value::Object(row.clone()), ator).map(|_| "created")
    }
}

/// Importa registros de uma entidade. Fluxo seguro:
/// 1) simulação em transação revertida (relatório de erros por linha);
/// 2) se `confirm=true` e não houver erros: backup automático + gravação atômica.
pub fn import_entity(
    conn: &mut Connection,
    meta: &Meta,
    entity: &str,
    payload: &Value,
    data_dir: &Path,
    ator: &str,
) -> AppResult<Value> {
    let def = meta
        .def(entity)
        .ok_or_else(|| AppError::not_found(format!("Entidade '{entity}' não encontrada.")))?;
    if def.is_virtual || def.readonly {
        return Err(AppError::bad_request(format!(
            "Entidade '{entity}' é somente leitura."
        )));
    }
    let table = def
        .table()
        .ok_or_else(|| AppError::internal("entidade sem tabela"))?
        .to_string();
    let mode = payload
        .get("mode")
        .and_then(|v| v.as_str())
        .unwrap_or("insert")
        .to_lowercase();
    if !matches!(mode.as_str(), "insert" | "upsert") {
        return Err(AppError::validation("mode deve ser 'insert' ou 'upsert'."));
    }
    let confirm = payload
        .get("confirm")
        .and_then(|v| v.as_bool())
        .unwrap_or(false);
    let dry_run = payload
        .get("dry_run")
        .and_then(|v| v.as_bool())
        .unwrap_or(!confirm);
    let rows = rows_from_payload(payload, def)?;
    let ator_full = format!("{ator} (importação)");
    let today = ref_date_from_param(None)?;

    // Validação estrutural linha a linha.
    let mut invalid: Vec<Value> = Vec::new();
    let mut normalized: Vec<(usize, Map<String, Value>)> = Vec::new();
    for (i, row) in rows.iter().enumerate() {
        let errs = validate_row_shape(def, row);
        if errs.is_empty() {
            normalized.push((i + 1, normalize_row(def, row)));
        } else {
            invalid.push(json!({"row": i + 1, "errors": errs}));
        }
    }

    // Simulação real em transação revertida (detecta FKs e violações de unicidade).
    let mut simulated_created = 0i64;
    let mut simulated_updated = 0i64;
    {
        let tx = conn.transaction()?;
        for (row_no, row) in &normalized {
            match apply_row(
                &tx, meta, entity, def, &table, row, &mode, &ator_full, today,
            ) {
                Ok(kind) => {
                    if kind == "updated" {
                        simulated_updated += 1
                    } else {
                        simulated_created += 1
                    }
                }
                Err(e) => {
                    invalid.push(json!({"row": row_no, "errors": [error_text(&e)]}));
                }
            }
        }
        tx.rollback()?;
    }
    invalid.sort_by_key(|v| v.get("row").and_then(|r| r.as_i64()).unwrap_or(0));

    let total = rows.len();
    let valid_count = total.saturating_sub(invalid.len());
    let mut report = json!({
        "entity": entity,
        "format": payload.get("format").and_then(|v| v.as_str()).unwrap_or("json"),
        "mode": mode,
        "total_rows": total,
        "valid_rows": valid_count,
        "invalid_rows": invalid.len(),
        "errors": invalid.iter().take(50).collect::<Vec<_>>(),
        "dry_run": dry_run || !confirm || !invalid.is_empty(),
        "applied": false,
        "would_create": simulated_created,
        "would_update": simulated_updated,
        "created": 0,
        "updated": 0,
        "backup": Value::Null,
    });

    if dry_run || !confirm {
        return Ok(report);
    }
    if !invalid.is_empty() {
        return Ok(report);
    }
    if total == 0 {
        report["applied"] = json!(true);
        return Ok(report);
    }

    let backup = backup::create_backup(conn, data_dir, Some(&format!("pre-import:{entity}")))?;
    let tx = conn.transaction()?;
    let mut created = 0i64;
    let mut updated = 0i64;
    for (_, row) in &normalized {
        match apply_row(
            &tx, meta, entity, def, &table, row, &mode, &ator_full, today,
        ) {
            Ok(kind) => {
                if kind == "updated" {
                    updated += 1
                } else {
                    created += 1
                }
            }
            Err(e) => {
                // Rollback total: tx é descartada sem commit.
                drop(tx);
                return Err(AppError::internal(format!(
                    "Falha durante a importação; nenhuma alteração foi gravada: {}",
                    error_text(&e)
                )));
            }
        }
    }
    tx.commit()?;
    audit(
        conn,
        &ator_full,
        "importar",
        Some(entity),
        None,
        Some(&format!("{created} criados, {updated} atualizados")),
    );
    report["applied"] = json!(true);
    report["dry_run"] = json!(false);
    report["created"] = json!(created);
    report["updated"] = json!(updated);
    report["backup"] = json!({"id": backup.get("id"), "file": backup.get("file")});
    Ok(report)
}
