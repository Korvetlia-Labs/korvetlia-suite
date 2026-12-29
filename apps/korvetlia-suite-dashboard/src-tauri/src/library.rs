//! Biblioteca de templates, kits operacionais e execuções de kits.

use crate::db::{audit, now_string, today_string};
use crate::domain::{component_entity_for_tipo, lookup_name};
use crate::entities::{
    coerce_value, fetch_raw, json_to_sql, next_id, query_maps, query_one, ref_date_from_param,
    to_api_record,
};
use crate::error::{AppError, AppResult};
use crate::meta::{FieldDef, Meta};
use chrono::NaiveDate;
use rusqlite::types::Value as SqlValue;
use rusqlite::{params, params_from_iter, Connection};
use serde_json::{json, Map, Value};
use std::collections::HashSet;

fn obj<'a>(payload: &'a Value, what: &str) -> AppResult<&'a Map<String, Value>> {
    payload
        .as_object()
        .ok_or_else(|| AppError::bad_request(format!("{what} deve ser um objeto JSON.")))
}

fn sanitize_id_part(s: &str) -> String {
    s.chars()
        .filter(|c| c.is_ascii_alphanumeric() || *c == '-' || *c == '_')
        .collect::<String>()
        .to_uppercase()
}

// ===================================================================== TEMPLATES

fn template_raw(conn: &Connection, id: &str) -> AppResult<Map<String, Value>> {
    fetch_raw(conn, "templates", id)?
        .ok_or_else(|| AppError::not_found(format!("Modelo '{id}' não encontrado.")))
}

fn template_api(conn: &Connection, meta: &Meta, raw: &Map<String, Value>) -> AppResult<Value> {
    let def = meta
        .def("templates")
        .ok_or_else(|| AppError::internal("metadados de templates ausentes"))?;
    let rec = to_api_record(conn, "templates", def, raw, ref_date_from_param(None)?)?;
    Ok(Value::Object(rec))
}

pub fn list_templates(
    conn: &Connection,
    meta: &Meta,
    search: Option<&str>,
    categoria: Option<&str>,
    segmento: Option<&str>,
) -> AppResult<Value> {
    let all = query_maps(
        conn,
        "SELECT * FROM templates ORDER BY builtin DESC, nome COLLATE NOCASE",
        &[],
    )?;
    let term = search.map(|s| s.trim().to_lowercase()).unwrap_or_default();
    let mut categorias: Vec<String> = Vec::new();
    let mut segmentos: Vec<String> = Vec::new();
    let mut items = Vec::new();
    for raw in &all {
        let cat = raw
            .get("categoria")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let seg = raw
            .get("segmento")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        if !categorias.contains(&cat) {
            categorias.push(cat.clone());
        }
        if !segmentos.contains(&seg) {
            segmentos.push(seg.clone());
        }
        if let Some(c) = categoria.filter(|c| !c.is_empty()) {
            if cat != c {
                continue;
            }
        }
        if let Some(s) = segmento.filter(|s| !s.is_empty()) {
            if seg != s {
                continue;
            }
        }
        if !term.is_empty() {
            let hay = format!(
                "{} {} {} {} {} {}",
                raw.get("nome").and_then(|v| v.as_str()).unwrap_or(""),
                raw.get("descricao").and_then(|v| v.as_str()).unwrap_or(""),
                raw.get("codigo").and_then(|v| v.as_str()).unwrap_or(""),
                cat,
                seg,
                raw.get("instrucoes").and_then(|v| v.as_str()).unwrap_or("")
            )
            .to_lowercase();
            if !hay.contains(&term) {
                continue;
            }
        }
        items.push(template_api(conn, meta, raw)?);
    }
    let total = items.len();
    Ok(json!({"items": items, "total": total, "categorias": categorias, "segmentos": segmentos}))
}

pub fn get_template(conn: &Connection, meta: &Meta, id: &str) -> AppResult<Value> {
    let raw = template_raw(conn, id)?;
    template_api(conn, meta, &raw)
}

fn validate_template_content(v: &Value) -> AppResult<Value> {
    // Aceita objeto ou array JSON; normaliza para objeto com "secoes" quando possível.
    match v {
        Value::Object(_) => Ok(v.clone()),
        Value::Array(_) => Ok(json!({"escopo": "", "secoes": v, "checklist_implantacao": []})),
        _ => Err(AppError::validation(
            "conteudo_json deve ser um objeto ou lista JSON.",
        )),
    }
}

pub fn create_template(
    conn: &Connection,
    meta: &Meta,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let p = obj(payload, "Corpo")?;
    let nome = p
        .get("nome")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .ok_or_else(|| {
            AppError::validation("Campo 'nome' é obrigatório.")
                .with_details(json!([{"field": "nome", "error": "campo obrigatório"}]))
        })?;
    let categoria = p
        .get("categoria")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or_else(|| "Personalizado".to_string());
    let segmento = p
        .get("segmento")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or_else(|| "Todos".to_string());
    let conteudo = p
        .get("conteudo_json")
        .cloned()
        .unwrap_or_else(|| json!({"escopo": "", "secoes": [], "checklist_implantacao": []}));
    let conteudo = validate_template_content(&conteudo)?;
    let id = match p
        .get("id")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
    {
        Some(s) => s,
        None => next_id(conn, "templates", "TPL")?,
    };
    let codigo = match p
        .get("codigo")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
    {
        Some(s) => s,
        None => format!("TPL-CUSTOM-{}", id.trim_start_matches("TPL-")),
    };
    let now = now_string();
    let versao = p.get("versao").and_then(|v| v.as_str()).unwrap_or("1.0.0");
    let deps = p
        .get("dependencias_json")
        .cloned()
        .unwrap_or_else(|| json!([]));
    let deps = match deps {
        Value::String(s) if s.trim().is_empty() => json!([]),
        other => other,
    };
    conn.execute(
        "INSERT INTO templates (id, codigo, nome, categoria, segmento, descricao, conteudo_json, instrucoes, versao, changelog, dependencias_json, builtin, ativo, created_at, updated_at)
         VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,?11,0,1,?12,?12)",
        params![
            id, codigo, nome, categoria, segmento,
            p.get("descricao").and_then(|v| v.as_str()),
            conteudo.to_string(),
            p.get("instrucoes").and_then(|v| v.as_str()),
            versao,
            p.get("changelog").and_then(|v| v.as_str()).unwrap_or("Modelo personalizado criado no dashboard."),
            deps.to_string(), now
        ],
    ).map_err(|e| crate::entities::create_entity_err(e, &meta.def("templates").unwrap().label))?;
    audit(conn, ator, "criar", Some("templates"), Some(&id), None);
    get_template(conn, meta, &id)
}

pub fn update_template(
    conn: &Connection,
    meta: &Meta,
    id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let raw = template_raw(conn, id)?;
    if raw.get("builtin").and_then(|v| v.as_i64()).unwrap_or(0) == 1 {
        return Err(AppError::conflict("Modelo integrado não pode ser editado. Duplique-o para criar uma versão personalizada."));
    }
    let p = obj(payload, "Corpo")?;
    let mut sets: Vec<String> = Vec::new();
    let mut vals: Vec<SqlValue> = Vec::new();
    let mut bump_version = false;
    for key in [
        "codigo",
        "nome",
        "categoria",
        "segmento",
        "descricao",
        "instrucoes",
        "versao",
        "changelog",
    ] {
        if let Some(v) = p.get(key) {
            if matches!(key, "nome" | "codigo" | "categoria" | "segmento")
                && v.as_str().map(|s| s.trim().is_empty()).unwrap_or(true)
            {
                return Err(AppError::validation(format!(
                    "Campo '{key}' não pode ficar vazio."
                )));
            }
            sets.push(format!("\"{key}\" = ?{}", vals.len() + 1));
            vals.push(json_to_sql(&json!(v
                .as_str()
                .map(|s| s.trim().to_string())
                .unwrap_or_default())));
            if key == "codigo" {
                // usa valor original sem trim agressivo
                vals.pop();
                vals.push(SqlValue::Text(v.as_str().unwrap_or("").trim().to_string()));
            }
        }
    }
    if let Some(c) = p.get("conteudo_json") {
        let content = validate_template_content(c)?;
        sets.push(format!("\"conteudo_json\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(content.to_string()));
        bump_version = true;
    }
    if let Some(d) = p.get("dependencias_json") {
        sets.push(format!("\"dependencias_json\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(match d {
            Value::String(s) => serde_json::from_str::<Value>(s)
                .map(|v| v.to_string())
                .unwrap_or_else(|_| "[]".to_string()),
            other => other.to_string(),
        }));
    }
    if let Some(a) = p.get("ativo").and_then(|v| v.as_bool()) {
        sets.push(format!("\"ativo\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Integer(if a { 1 } else { 0 }));
    }
    if p.contains_key("conteudo_json") && !p.contains_key("versao") {
        let cur = raw
            .get("versao")
            .and_then(|v| v.as_str())
            .unwrap_or("1.0.0");
        let next = bump_patch(cur);
        sets.push(format!("\"versao\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(next));
        if !p.contains_key("changelog") {
            sets.push(format!("\"changelog\" = ?{}", vals.len() + 1));
            vals.push(SqlValue::Text(format!(
                "Conteúdo atualizado em {} (versão {})",
                today_string(),
                bump_patch(cur)
            )));
        }
    } else if bump_version && !p.contains_key("changelog") {
        // versão explícita sem changelog: mantém changelog atual
    }
    if sets.is_empty() {
        return get_template(conn, meta, id);
    }
    sets.push(format!("\"updated_at\" = ?{}", vals.len() + 1));
    vals.push(SqlValue::Text(now_string()));
    vals.push(SqlValue::Text(id.to_string()));
    let sql = format!(
        "UPDATE templates SET {} WHERE id = ?{}",
        sets.join(", "),
        vals.len()
    );
    conn.execute(&sql, params_from_iter(vals.iter()))?;
    audit(conn, ator, "atualizar", Some("templates"), Some(id), None);
    get_template(conn, meta, id)
}

fn bump_patch(v: &str) -> String {
    let parts: Vec<&str> = v.split('.').collect();
    let maj: u32 = parts.first().and_then(|s| s.parse().ok()).unwrap_or(1);
    let min: u32 = parts.get(1).and_then(|s| s.parse().ok()).unwrap_or(0);
    let pat: u32 = parts.get(2).and_then(|s| s.parse().ok()).unwrap_or(0);
    format!("{maj}.{min}.{}", pat + 1)
}

fn bump_minor(v: &str) -> String {
    let parts: Vec<&str> = v.split('.').collect();
    let maj: u32 = parts.first().and_then(|s| s.parse().ok()).unwrap_or(1);
    let min: u32 = parts.get(1).and_then(|s| s.parse().ok()).unwrap_or(0);
    format!("{maj}.{}.0", min + 1)
}

pub fn delete_template(conn: &Connection, meta: &Meta, id: &str, ator: &str) -> AppResult<()> {
    crate::entities::delete_entity(conn, meta, "templates", id, ator)
}

// --------------------------------------------------------------------- instâncias

pub fn merge_template_content(base: &Value, pers: &Value) -> Value {
    let mut out = base.clone();
    let p = match pers.as_object() {
        Some(p) => p,
        None => return out,
    };
    if let Some(e) = p.get("escopo") {
        if !e.is_null() {
            out["escopo"] = e.clone();
        }
    }
    let sec_over = p.get("secoes").and_then(|v| v.as_object());
    let campos_over = p.get("campos").and_then(|v| v.as_object());
    if let Some(secoes) = out.get_mut("secoes").and_then(|v| v.as_array_mut()) {
        for sec in secoes.iter_mut() {
            let sid = sec
                .get("id")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            if let Some(txt) = sec_over.and_then(|m| m.get(&sid)).and_then(|v| v.as_str()) {
                sec["conteudo"] = json!(txt);
                sec["personalizado"] = json!(true);
            }
            if let Some(campos) = sec.get_mut("campos").and_then(|v| v.as_array_mut()) {
                for campo in campos.iter_mut() {
                    let ck = campo
                        .get("key")
                        .and_then(|v| v.as_str())
                        .unwrap_or("")
                        .to_string();
                    let path = format!("{sid}.{ck}");
                    if let Some(val) = campos_over.and_then(|m| m.get(&path)) {
                        campo["valor"] = val.clone();
                        campo["personalizado"] = json!(true);
                    }
                }
            }
        }
    }
    out
}

fn content_paths(base: &Value) -> (HashSet<String>, HashSet<String>) {
    let mut secoes = HashSet::new();
    let mut campos = HashSet::new();
    if let Some(arr) = base.get("secoes").and_then(|v| v.as_array()) {
        for s in arr {
            let sid = s
                .get("id")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            if !sid.is_empty() {
                secoes.insert(sid.clone());
            }
            if let Some(cs) = s.get("campos").and_then(|v| v.as_array()) {
                for c in cs {
                    if let Some(ck) = c.get("key").and_then(|v| v.as_str()) {
                        campos.insert(format!("{sid}.{ck}"));
                    }
                }
            }
        }
    }
    (secoes, campos)
}

fn count_personalizations(pers: &Value) -> usize {
    let p = match pers.as_object() {
        Some(p) => p,
        None => return 0,
    };
    let mut n = 0;
    if p.get("escopo").map(|v| !v.is_null()).unwrap_or(false) {
        n += 1;
    }
    n += p
        .get("secoes")
        .and_then(|v| v.as_object())
        .map(|m| m.len())
        .unwrap_or(0);
    n += p
        .get("campos")
        .and_then(|v| v.as_object())
        .map(|m| m.len())
        .unwrap_or(0);
    n
}

fn instance_api(conn: &Connection, meta: &Meta, raw: &Map<String, Value>) -> AppResult<Value> {
    let def = meta.def("template_instances").unwrap();
    let mut rec = to_api_record(
        conn,
        "template_instances",
        def,
        raw,
        ref_date_from_param(None)?,
    )?;
    let tpl_id = rec
        .get("id_template")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let tpl = fetch_raw(conn, "templates", &tpl_id)?;
    let (tpl_nome, tpl_versao) = match &tpl {
        Some(t) => (
            t.get("nome")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string(),
            t.get("versao")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string(),
        ),
        None => (String::new(), String::new()),
    };
    let origem = rec
        .get("versao_template_origem")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let base = rec.get("conteudo_json").cloned().unwrap_or(Value::Null);
    let pers = rec
        .get("personalizacoes_json")
        .cloned()
        .unwrap_or(json!({}));
    let cliente_nome = match rec
        .get("id_cliente")
        .and_then(|v| v.as_str())
        .filter(|s| !s.is_empty())
    {
        Some(cid) => lookup_name(conn, "clients", cid)?,
        None => None,
    };
    rec.insert("template_nome".into(), json!(tpl_nome));
    rec.insert("template_versao_atual".into(), json!(tpl_versao));
    rec.insert(
        "atualizacao_disponivel".into(),
        json!(!tpl_versao.is_empty() && tpl_versao != origem),
    );
    rec.insert(
        "cliente_nome".into(),
        cliente_nome.map(Value::String).unwrap_or(Value::Null),
    );
    rec.insert(
        "conteudo_efetivo".into(),
        merge_template_content(&base, &pers),
    );
    rec.insert(
        "total_personalizacoes".into(),
        json!(count_personalizations(&pers)),
    );
    // Mantém tanto o snapshot base (conteudo_json) quanto o conteúdo efetivo (com personalizações).
    Ok(Value::Object(rec))
}

fn instance_raw(conn: &Connection, id: &str) -> AppResult<Map<String, Value>> {
    fetch_raw(conn, "template_instances", id)?
        .ok_or_else(|| AppError::not_found(format!("Instância '{id}' não encontrada.")))
}

pub fn list_instances(
    conn: &Connection,
    meta: &Meta,
    template_id: Option<&str>,
    status: Option<&str>,
) -> AppResult<Value> {
    let raws = query_maps(
        conn,
        "SELECT * FROM template_instances ORDER BY updated_at DESC, id DESC",
        &[],
    )?;
    let mut items = Vec::new();
    for raw in &raws {
        if let Some(t) = template_id.filter(|s| !s.is_empty()) {
            if raw.get("id_template").and_then(|v| v.as_str()) != Some(t) {
                continue;
            }
        }
        if let Some(s) = status.filter(|s| !s.is_empty()) {
            if raw.get("status").and_then(|v| v.as_str()) != Some(s) {
                continue;
            }
        }
        items.push(instance_api(conn, meta, raw)?);
    }
    let total = items.len();
    Ok(json!({"items": items, "total": total}))
}

pub fn get_instance(conn: &Connection, meta: &Meta, id: &str) -> AppResult<Value> {
    let raw = instance_raw(conn, id)?;
    instance_api(conn, meta, &raw)
}

pub fn install_template(
    conn: &Connection,
    meta: &Meta,
    template_id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let tpl = template_raw(conn, template_id)?;
    if tpl.get("ativo").and_then(|v| v.as_i64()).unwrap_or(1) == 0 {
        return Err(AppError::conflict("Modelo inativo não pode ser instalado."));
    }
    let p = payload.as_object().cloned().unwrap_or_default();
    let id_cliente = p
        .get("id_cliente")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    if let Some(cid) = &id_cliente {
        if fetch_raw(conn, "clients", cid)?.is_none() {
            return Err(AppError::validation(format!(
                "Cliente '{cid}' não encontrado."
            )));
        }
    }
    let tpl_nome = tpl
        .get("nome")
        .and_then(|v| v.as_str())
        .unwrap_or("Modelo")
        .to_string();
    let nome = p
        .get("nome_personalizado")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or_else(|| tpl_nome.clone());
    let id = next_id(conn, "template_instances", "TIN")?;
    let now = now_string();
    let conteudo = tpl
        .get("conteudo_json")
        .and_then(|v| v.as_str())
        .unwrap_or("{\"secoes\": []}")
        .to_string();
    conn.execute(
        "INSERT INTO template_instances (id, id_template, id_cliente, nome_personalizado, conteudo_json, personalizacoes_json, versao_template_origem, status, created_at, updated_at)
         VALUES (?1,?2,?3,?4,?5,?6,?7,'Ativo',?8,?8)",
        params![id, template_id, id_cliente, nome, conteudo, "{}", tpl.get("versao").and_then(|v| v.as_str()).unwrap_or("1.0.0"), now],
    )?;
    audit(
        conn,
        ator,
        "instalar_template",
        Some("template_instances"),
        Some(&id),
        Some(template_id),
    );
    get_instance(conn, meta, &id)
}

pub fn update_instance(
    conn: &Connection,
    meta: &Meta,
    id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let _raw = instance_raw(conn, id)?;
    let p = obj(payload, "Corpo")?;
    let mut sets: Vec<String> = Vec::new();
    let mut vals: Vec<SqlValue> = Vec::new();
    if let Some(v) = p.get("nome_personalizado") {
        let s = v
            .as_str()
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty())
            .ok_or_else(|| AppError::validation("nome_personalizado não pode ficar vazio."))?;
        sets.push(format!("\"nome_personalizado\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(s));
    }
    if let Some(v) = p.get("status") {
        let s = v.as_str().unwrap_or("");
        if !matches!(s, "Ativo" | "Inativo") {
            return Err(AppError::validation(
                "status deve ser 'Ativo' ou 'Inativo'.",
            ));
        }
        sets.push(format!("\"status\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(s.to_string()));
    }
    if let Some(v) = p.get("id_cliente") {
        match v.as_str().map(|s| s.trim()).filter(|s| !s.is_empty()) {
            Some(cid) => {
                if fetch_raw(conn, "clients", cid)?.is_none() {
                    return Err(AppError::validation(format!(
                        "Cliente '{cid}' não encontrado."
                    )));
                }
                sets.push(format!("\"id_cliente\" = ?{}", vals.len() + 1));
                vals.push(SqlValue::Text(cid.to_string()));
            }
            None => {
                sets.push(format!("\"id_cliente\" = ?{}", vals.len() + 1));
                vals.push(SqlValue::Null);
            }
        }
    }
    if let Some(v) = p.get("personalizacoes_json") {
        let parsed: Value = match v {
            Value::String(s) => {
                if s.trim().is_empty() {
                    json!({})
                } else {
                    serde_json::from_str(s).map_err(|e| {
                        AppError::validation(format!("personalizacoes_json inválido: {e}"))
                    })?
                }
            }
            other => other.clone(),
        };
        let o = parsed
            .as_object()
            .ok_or_else(|| AppError::validation("personalizacoes_json deve ser um objeto JSON."))?;
        for k in o.keys() {
            if !matches!(k.as_str(), "campos" | "secoes" | "escopo") {
                return Err(AppError::validation(format!("Chave não permitida em personalizacoes_json: '{k}' (use campos, secoes ou escopo).")));
            }
        }
        if let Some(c) = o.get("campos") {
            if !c.is_object() {
                return Err(AppError::validation(
                    "personalizacoes_json.campos deve ser um objeto {\"secao.campo\": valor}.",
                ));
            }
        }
        if let Some(s) = o.get("secoes") {
            let so = s.as_object().ok_or_else(|| {
                AppError::validation(
                    "personalizacoes_json.secoes deve ser um objeto {\"secao\": \"texto\"}.",
                )
            })?;
            if so.values().any(|v| !v.is_string()) {
                return Err(AppError::validation(
                    "Valores em personalizacoes_json.secoes devem ser textos.",
                ));
            }
        }
        sets.push(format!("\"personalizacoes_json\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(parsed.to_string()));
    }
    if sets.is_empty() {
        return get_instance(conn, meta, id);
    }
    sets.push(format!("\"updated_at\" = ?{}", vals.len() + 1));
    vals.push(SqlValue::Text(now_string()));
    vals.push(SqlValue::Text(id.to_string()));
    conn.execute(
        &format!(
            "UPDATE template_instances SET {} WHERE id = ?{}",
            sets.join(", "),
            vals.len()
        ),
        params_from_iter(vals.iter()),
    )?;
    audit(
        conn,
        ator,
        "atualizar",
        Some("template_instances"),
        Some(id),
        None,
    );
    get_instance(conn, meta, id)
}

pub fn duplicate_instance(
    conn: &Connection,
    meta: &Meta,
    id: &str,
    ator: &str,
) -> AppResult<Value> {
    let raw = instance_raw(conn, id)?;
    let new_id = next_id(conn, "template_instances", "TIN")?;
    let now = now_string();
    let nome = format!(
        "{} (cópia)",
        raw.get("nome_personalizado")
            .and_then(|v| v.as_str())
            .unwrap_or("Instância")
    );
    conn.execute(
        "INSERT INTO template_instances (id, id_template, id_cliente, nome_personalizado, conteudo_json, personalizacoes_json, versao_template_origem, status, created_at, updated_at)
         VALUES (?1,?2,?3,?4,?5,?6,?7,'Ativo',?8,?8)",
        params![
            new_id,
            raw.get("id_template").and_then(|v| v.as_str()),
            raw.get("id_cliente").and_then(|v| v.as_str()),
            nome,
            raw.get("conteudo_json").and_then(|v| v.as_str()).unwrap_or("{}"),
            raw.get("personalizacoes_json").and_then(|v| v.as_str()).unwrap_or("{}"),
            raw.get("versao_template_origem").and_then(|v| v.as_str()),
            now
        ],
    )?;
    audit(
        conn,
        ator,
        "duplicar_instancia",
        Some("template_instances"),
        Some(&new_id),
        Some(id),
    );
    get_instance(conn, meta, &new_id)
}

pub fn uninstall_instance(conn: &Connection, meta: &Meta, id: &str, ator: &str) -> AppResult<()> {
    let _ = instance_raw(conn, id)?;
    let _ = meta;
    conn.execute("DELETE FROM template_instances WHERE id = ?1", params![id])?;
    audit(
        conn,
        ator,
        "desinstalar_template",
        Some("template_instances"),
        Some(id),
        None,
    );
    Ok(())
}

/// Atualiza a instância para a versão atual do modelo, preservando personalizações
/// cujos caminhos ainda existem no novo conteúdo. Retorna o que foi mantido/descartado.
pub fn rebase_instance(conn: &Connection, meta: &Meta, id: &str, ator: &str) -> AppResult<Value> {
    let raw = instance_raw(conn, id)?;
    let tpl_id = raw
        .get("id_template")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let tpl = template_raw(conn, &tpl_id)?;
    let origem = raw
        .get("versao_template_origem")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let nova_versao = tpl
        .get("versao")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    if origem == nova_versao {
        return Ok(
            json!({"updated": false, "message": "A instância já está na versão atual do modelo.", "instance": instance_api(conn, meta, &raw)?}),
        );
    }
    let new_base: Value = tpl
        .get("conteudo_json")
        .and_then(|v| v.as_str())
        .and_then(|s| serde_json::from_str(s).ok())
        .unwrap_or_else(|| json!({"secoes": []}));
    let (secoes_ok, campos_ok) = content_paths(&new_base);
    let pers: Value = raw
        .get("personalizacoes_json")
        .and_then(|v| v.as_str())
        .and_then(|s| serde_json::from_str(s).ok())
        .unwrap_or_else(|| json!({}));
    let mut kept = Map::new();
    let mut discarded: Vec<String> = Vec::new();
    if let Some(e) = pers.get("escopo") {
        if !e.is_null() {
            kept.insert("escopo".into(), e.clone());
        }
    }
    let mut kept_secoes = Map::new();
    if let Some(m) = pers.get("secoes").and_then(|v| v.as_object()) {
        for (k, v) in m {
            if secoes_ok.contains(k) {
                kept_secoes.insert(k.clone(), v.clone());
            } else {
                discarded.push(format!("secao:{k}"));
            }
        }
    }
    let mut kept_campos = Map::new();
    if let Some(m) = pers.get("campos").and_then(|v| v.as_object()) {
        for (k, v) in m {
            if campos_ok.contains(k) {
                kept_campos.insert(k.clone(), v.clone());
            } else {
                discarded.push(format!("campo:{k}"));
            }
        }
    }
    let mantidas = kept_secoes.len() + kept_campos.len() + usize::from(kept.contains_key("escopo"));
    kept.insert("secoes".into(), Value::Object(kept_secoes));
    kept.insert("campos".into(), Value::Object(kept_campos));
    let pers_nova = Value::Object(kept);
    conn.execute(
        "UPDATE template_instances SET conteudo_json = ?1, personalizacoes_json = ?2, versao_template_origem = ?3, updated_at = ?4 WHERE id = ?5",
        params![new_base.to_string(), pers_nova.to_string(), nova_versao, now_string(), id],
    )?;
    audit(
        conn,
        ator,
        "atualizar_instancia_modelo",
        Some("template_instances"),
        Some(id),
        Some(&format!("{origem} -> {nova_versao}")),
    );
    let raw2 = instance_raw(conn, id)?;
    Ok(json!({
        "updated": true,
        "versao_anterior": origem,
        "versao_nova": nova_versao,
        "personalizacoes_mantidas": mantidas,
        "personalizacoes_descartadas": discarded,
        "instance": instance_api(conn, meta, &raw2)?,
    }))
}

// ===================================================================== KITS

fn kit_raw(conn: &Connection, id: &str) -> AppResult<Map<String, Value>> {
    fetch_raw(conn, "kits", id)?
        .ok_or_else(|| AppError::not_found(format!("Kit '{id}' não encontrado.")))
}

fn ensure_kit_editable(raw: &Map<String, Value>) -> AppResult<()> {
    if raw.get("builtin").and_then(|v| v.as_i64()).unwrap_or(0) == 1 {
        return Err(AppError::conflict("Kit integrado não pode ser alterado. Use 'Derivar kit' para criar uma cópia personalizada."));
    }
    Ok(())
}

/// Visão resolvida de um componente da biblioteca (para pré-visualização e snapshot).
pub fn component_view(conn: &Connection, tipo: &str, comp_id: &str) -> AppResult<Option<Value>> {
    let ent = match component_entity_for_tipo(tipo) {
        Some(e) => e,
        None => return Ok(None),
    };
    let table = match ent {
        "forms" => "forms",
        "checklists" => "checklists",
        "procedures" => "procedures",
        "briefings" => "briefings",
        "messages" => "messages",
        "journeys" => "journeys",
        "action_plans" => "action_plans",
        "manuals" => "manuals",
        _ => return Ok(None),
    };
    let raw = match fetch_raw(conn, table, comp_id)? {
        Some(r) => r,
        None => return Ok(None),
    };
    let s = |k: &str| raw.get(k).and_then(|v| v.as_str()).map(|s| s.to_string());
    let parsed = |k: &str| {
        raw.get(k)
            .and_then(|v| v.as_str())
            .and_then(|x| serde_json::from_str::<Value>(x).ok())
    };
    let titulo = s("titulo").or_else(|| s("nome")).unwrap_or_default();
    let mut out = json!({
        "id": comp_id,
        "tipo": tipo,
        "entidade": ent,
        "titulo": titulo,
        "descricao": s("descricao"),
        "categoria": s("categoria"),
        "versao": s("versao"),
        "objetivo": s("objetivo"),
        "publico": s("publico"),
        "canal": s("canal"),
        "assunto": s("assunto"),
        "corpo": s("corpo"),
        "conteudo": s("conteudo"),
        "horizonte": s("horizonte"),
        "schema_json": parsed("schema_json"),
        "etapas_json": parsed("etapas_json"),
        "itens_json": parsed("itens_json"),
    });
    if ent == "checklists" {
        let itens = query_maps(
            conn,
            "SELECT id, ordem, titulo, descricao, obrigatorio, prazo_dias FROM checklist_items WHERE id_checklist = ?1 ORDER BY ordem, id",
            &[SqlValue::Text(comp_id.to_string())],
        )?;
        let arr: Vec<Value> = itens
            .iter()
            .map(|i| {
                json!({
                    "id": i.get("id"),
                    "ordem": i.get("ordem"),
                    "titulo": i.get("titulo"),
                    "descricao": i.get("descricao"),
                    "obrigatorio": i.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1) != 0,
                    "prazo_dias": i.get("prazo_dias"),
                })
            })
            .collect();
        out["itens"] = json!(arr);
    }
    Ok(Some(out))
}

fn kit_api(
    conn: &Connection,
    meta: &Meta,
    raw: &Map<String, Value>,
    include_components: bool,
) -> AppResult<Value> {
    let def = meta.def("kits").unwrap();
    let mut rec = to_api_record(conn, "kits", def, raw, ref_date_from_param(None)?)?;
    let id = rec
        .get("id")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    if include_components {
        rec.insert("componentes".into(), kit_components_resolved(conn, &id)?);
    }
    Ok(Value::Object(rec))
}

fn kit_components_resolved(conn: &Connection, kit_id: &str) -> AppResult<Value> {
    let comps = query_maps(
        conn,
        "SELECT * FROM kit_components WHERE id_kit = ?1 ORDER BY ordem ASC, id ASC",
        &[SqlValue::Text(kit_id.to_string())],
    )?;
    let mut out = Vec::new();
    for c in &comps {
        let tipo = c
            .get("tipo")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let comp_id = c
            .get("id_componente")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let view = component_view(conn, &tipo, &comp_id)?;
        let nome = view
            .as_ref()
            .and_then(|v| v.get("titulo"))
            .and_then(|v| v.as_str())
            .map(|s| s.to_string());
        let view_value = view.unwrap_or(Value::Null);
        out.push(json!({
            "id": c.get("id"),
            "id_kit": c.get("id_kit"),
            "ordem": c.get("ordem"),
            "tipo": tipo,
            "id_componente": comp_id,
            "titulo": c.get("titulo").and_then(|v| v.as_str()).filter(|s| !s.is_empty()).map(|s| s.to_string()).or(nome.clone()).unwrap_or_default(),
            "titulo_componente": nome,
            "obrigatorio": c.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1) != 0,
            "prazo_dias": c.get("prazo_dias"),
            "instrucoes": c.get("instrucoes"),
            "componente": view_value,
        }));
    }
    Ok(json!(out))
}

pub fn list_kits(
    conn: &Connection,
    meta: &Meta,
    search: Option<&str>,
    categoria: Option<&str>,
    segmento: Option<&str>,
) -> AppResult<Value> {
    let all = query_maps(
        conn,
        "SELECT * FROM kits ORDER BY builtin DESC, nome COLLATE NOCASE",
        &[],
    )?;
    let term = search.map(|s| s.trim().to_lowercase()).unwrap_or_default();
    let mut categorias: Vec<String> = Vec::new();
    let mut segmentos: Vec<String> = Vec::new();
    let mut items = Vec::new();
    for raw in &all {
        let cat = raw
            .get("categoria")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let seg = raw
            .get("segmento")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        if !cat.is_empty() && !categorias.contains(&cat) {
            categorias.push(cat.clone());
        }
        if !seg.is_empty() && !segmentos.contains(&seg) {
            segmentos.push(seg.clone());
        }
        if let Some(c) = categoria.filter(|c| !c.is_empty()) {
            if cat != c {
                continue;
            }
        }
        if let Some(s) = segmento.filter(|s| !s.is_empty()) {
            if seg != s {
                continue;
            }
        }
        if !term.is_empty() {
            let hay = format!(
                "{} {} {} {} {}",
                raw.get("nome").and_then(|v| v.as_str()).unwrap_or(""),
                raw.get("descricao").and_then(|v| v.as_str()).unwrap_or(""),
                raw.get("codigo").and_then(|v| v.as_str()).unwrap_or(""),
                cat,
                seg
            )
            .to_lowercase();
            if !hay.contains(&term) {
                continue;
            }
        }
        items.push(kit_api(conn, meta, raw, false)?);
    }
    let total = items.len();
    Ok(json!({"items": items, "total": total, "categorias": categorias, "segmentos": segmentos}))
}

pub fn get_kit(conn: &Connection, meta: &Meta, id: &str) -> AppResult<Value> {
    let raw = kit_raw(conn, id)?;
    kit_api(conn, meta, &raw, true)
}

/// Cria um kit em branco (`derivar_de` ausente) ou derivado de um kit existente,
/// copiando os componentes (sem alterar o kit de origem).
pub fn create_kit(conn: &Connection, meta: &Meta, payload: &Value, ator: &str) -> AppResult<Value> {
    let p = obj(payload, "Corpo")?;
    let derivar_de = p
        .get("derivar_de")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    let source = match &derivar_de {
        Some(src) => Some(kit_raw(conn, src)?),
        None => None,
    };
    let pick = |key: &str| -> Option<String> {
        p.get(key)
            .and_then(|v| v.as_str())
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty())
    };
    let nome = pick("nome")
        .or_else(|| {
            source.as_ref().and_then(|s| {
                s.get("nome")
                    .and_then(|v| v.as_str())
                    .map(|n| format!("{n} (cópia)"))
            })
        })
        .ok_or_else(|| {
            AppError::validation("Campo 'nome' é obrigatório.")
                .with_details(json!([{"field": "nome", "error": "campo obrigatório"}]))
        })?;
    let id = match pick("id") {
        Some(s) => s,
        None => next_id(conn, "kits", "KIT")?,
    };
    let codigo =
        pick("codigo").unwrap_or_else(|| format!("KIT-CUSTOM-{}", id.trim_start_matches("KIT-")));
    let sfield = |key: &str| {
        pick(key).or_else(|| {
            source
                .as_ref()
                .and_then(|s| s.get(key).and_then(|v| v.as_str()).map(|x| x.to_string()))
        })
    };
    let now = now_string();
    let categoria = sfield("categoria").unwrap_or_else(|| "Personalizado".to_string());
    let segmento = sfield("segmento").unwrap_or_else(|| "Todos".to_string());
    let descricao = sfield("descricao");
    let objetivo = sfield("objetivo");
    let changelog = pick("changelog").unwrap_or_else(|| match &derivar_de {
        Some(src) => format!("Derivado de {src} em {}.", today_string()),
        None => format!("Kit criado em {}.", today_string()),
    });
    conn.execute(
        "INSERT INTO kits (id, codigo, nome, categoria, segmento, descricao, objetivo, versao, status, builtin, changelog, created_at, updated_at)
         VALUES (?1,?2,?3,?4,?5,?6,?7,'1.0.0','Rascunho',0,?8,?9,?9)",
        params![id, codigo, nome, categoria, segmento, descricao, objetivo, changelog, now],
    ).map_err(|e| crate::entities::create_entity_err(e, &meta.def("kits").unwrap().label))?;
    if let Some(src) = &source {
        let src_id = src.get("id").and_then(|v| v.as_str()).unwrap_or("");
        let comps = query_maps(
            conn,
            "SELECT * FROM kit_components WHERE id_kit = ?1 ORDER BY ordem, id",
            &[SqlValue::Text(src_id.to_string())],
        )?;
        for (i, c) in comps.iter().enumerate() {
            let cid = next_id(conn, "kit_components", "KCO")?;
            conn.execute(
                "INSERT INTO kit_components (id, id_kit, ordem, tipo, id_componente, titulo, obrigatorio, prazo_dias, instrucoes) VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9)",
                params![
                    cid, id, (i + 1) as i64,
                    c.get("tipo").and_then(|v| v.as_str()), c.get("id_componente").and_then(|v| v.as_str()),
                    c.get("titulo").and_then(|v| v.as_str()), c.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1),
                    c.get("prazo_dias").and_then(|v| v.as_i64()), c.get("instrucoes").and_then(|v| v.as_str())
                ],
            )?;
        }
    }
    audit(
        conn,
        ator,
        "criar",
        Some("kits"),
        Some(&id),
        derivar_de.as_deref(),
    );
    get_kit(conn, meta, &id)
}

pub fn update_kit(
    conn: &Connection,
    meta: &Meta,
    id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let raw = kit_raw(conn, id)?;
    ensure_kit_editable(&raw)?;
    let p = obj(payload, "Corpo")?;
    let mut sets: Vec<String> = Vec::new();
    let mut vals: Vec<SqlValue> = Vec::new();
    for key in [
        "codigo",
        "nome",
        "categoria",
        "segmento",
        "descricao",
        "objetivo",
        "changelog",
    ] {
        if let Some(v) = p.get(key) {
            if matches!(key, "nome" | "codigo")
                && v.as_str().map(|s| s.trim().is_empty()).unwrap_or(true)
            {
                return Err(AppError::validation(format!(
                    "Campo '{key}' não pode ficar vazio."
                )));
            }
            let val = match v {
                Value::Null => SqlValue::Null,
                _ => SqlValue::Text(v.as_str().unwrap_or("").trim().to_string()),
            };
            sets.push(format!("\"{key}\" = ?{}", vals.len() + 1));
            vals.push(val);
        }
    }
    if let Some(v) = p.get("status") {
        let s = v.as_str().unwrap_or("");
        if !matches!(s, "Rascunho" | "Publicado" | "Arquivado") {
            return Err(AppError::validation(
                "status deve ser Rascunho, Publicado ou Arquivado.",
            ));
        }
        sets.push(format!("\"status\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(s.to_string()));
    }
    if sets.is_empty() {
        return get_kit(conn, meta, id);
    }
    sets.push(format!("\"updated_at\" = ?{}", vals.len() + 1));
    vals.push(SqlValue::Text(now_string()));
    vals.push(SqlValue::Text(id.to_string()));
    conn.execute(
        &format!(
            "UPDATE kits SET {} WHERE id = ?{}",
            sets.join(", "),
            vals.len()
        ),
        params_from_iter(vals.iter()),
    )
    .map_err(|e| crate::entities::create_entity_err(e, "kit"))?;
    audit(conn, ator, "atualizar", Some("kits"), Some(id), None);
    get_kit(conn, meta, id)
}

pub fn delete_kit(conn: &Connection, meta: &Meta, id: &str, ator: &str) -> AppResult<()> {
    let raw = kit_raw(conn, id)?;
    ensure_kit_editable(&raw)?;
    let execs: i64 = conn.query_row(
        "SELECT COUNT(*) FROM kit_executions WHERE id_kit = ?1",
        params![id],
        |r| r.get(0),
    )?;
    if execs > 0 {
        return Err(AppError::conflict(format!("Kit possui {execs} execução(ões) registrada(s) e não pode ser excluído. Archive-o em vez de excluir.")));
    }
    // Componentes do kit pertencem ao próprio kit (remoção em conjunto).
    conn.execute("DELETE FROM kit_components WHERE id_kit = ?1", params![id])?;
    conn.execute("DELETE FROM kits WHERE id = ?1", params![id])?;
    audit(conn, ator, "excluir", Some("kits"), Some(id), None);
    let _ = meta;
    Ok(())
}

pub fn new_kit_version(
    conn: &Connection,
    meta: &Meta,
    id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let raw = kit_raw(conn, id)?;
    ensure_kit_editable(&raw)?;
    let p = payload.as_object().cloned().unwrap_or_default();
    let cur = raw
        .get("versao")
        .and_then(|v| v.as_str())
        .unwrap_or("1.0.0");
    let nova = bump_minor(cur);
    let changelog = p
        .get("changelog")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    let entry = format!(
        "[{}] versão {nova}: {}",
        today_string(),
        changelog.unwrap_or_else(|| "Revisão de componentes.".to_string())
    );
    let old_log = raw
        .get("changelog")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();
    let merged = if old_log.is_empty() {
        entry
    } else {
        format!("{old_log}\n{entry}")
    };
    conn.execute(
        "UPDATE kits SET versao = ?1, status = 'Publicado', changelog = ?2, updated_at = ?3 WHERE id = ?4",
        params![nova, merged, now_string(), id],
    )?;
    audit(
        conn,
        ator,
        "nova_versao_kit",
        Some("kits"),
        Some(id),
        Some(&format!("{cur} -> {nova}")),
    );
    get_kit(conn, meta, id)
}

fn validate_component_ref(conn: &Connection, tipo: &str, comp_id: &str) -> AppResult<String> {
    let ent = component_entity_for_tipo(tipo)
        .ok_or_else(|| AppError::validation(format!("Tipo de componente inválido: '{tipo}'.")))?;
    let view = component_view(conn, tipo, comp_id)?;
    match view {
        Some(v) => Ok(v
            .get("titulo")
            .and_then(|t| t.as_str())
            .unwrap_or(comp_id)
            .to_string()),
        None => Err(AppError::validation(format!(
            "Componente '{comp_id}' não encontrado em {ent} (tipo {tipo})."
        ))),
    }
    .map(|t| if t.is_empty() { comp_id.to_string() } else { t })
}

pub fn add_kit_component(
    conn: &Connection,
    meta: &Meta,
    kit_id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let raw = kit_raw(conn, kit_id)?;
    ensure_kit_editable(&raw)?;
    let p = obj(payload, "Corpo")?;
    let tipo = p
        .get("tipo")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let comp_id = p
        .get("id_componente")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .ok_or_else(|| AppError::validation("Campo 'id_componente' é obrigatório."))?;
    let nome = validate_component_ref(conn, &tipo, &comp_id)?;
    let titulo = p
        .get("titulo")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or(nome);
    let obrigatorio = p
        .get("obrigatorio")
        .and_then(|v| v.as_bool())
        .unwrap_or(true);
    let prazo = p.get("prazo_dias").and_then(|v| v.as_i64());
    if let Some(pr) = prazo {
        if pr < 0 {
            return Err(AppError::validation("prazo_dias deve ser >= 0."));
        }
    }
    let max_ordem: i64 = conn.query_row(
        "SELECT COALESCE(MAX(ordem), 0) FROM kit_components WHERE id_kit = ?1",
        params![kit_id],
        |r| r.get(0),
    )?;
    let cid = next_id(conn, "kit_components", "KCO")?;
    conn.execute(
        "INSERT INTO kit_components (id, id_kit, ordem, tipo, id_componente, titulo, obrigatorio, prazo_dias, instrucoes) VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9)",
        params![cid, kit_id, max_ordem + 1, tipo, comp_id, titulo, if obrigatorio { 1 } else { 0 }, prazo, p.get("instrucoes").and_then(|v| v.as_str())],
    )?;
    conn.execute(
        "UPDATE kits SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), kit_id],
    )?;
    audit(
        conn,
        ator,
        "adicionar_componente",
        Some("kits"),
        Some(kit_id),
        Some(&cid),
    );
    get_kit(conn, meta, kit_id)
}

pub fn update_kit_component(
    conn: &Connection,
    meta: &Meta,
    kit_id: &str,
    cid: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let raw = kit_raw(conn, kit_id)?;
    ensure_kit_editable(&raw)?;
    let existing = fetch_raw(conn, "kit_components", cid)?
        .filter(|c| c.get("id_kit").and_then(|v| v.as_str()) == Some(kit_id))
        .ok_or_else(|| {
            AppError::not_found(format!(
                "Componente '{cid}' não encontrado no kit '{kit_id}'."
            ))
        })?;
    let p = obj(payload, "Corpo")?;
    let mut tipo = existing
        .get("tipo")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let mut comp_id = existing
        .get("id_componente")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let mut titulo = existing
        .get("titulo")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let mut refreshed = false;
    if let Some(t) = p.get("tipo").and_then(|v| v.as_str()) {
        tipo = t.to_string();
        refreshed = true;
    }
    if let Some(c) = p.get("id_componente").and_then(|v| v.as_str()) {
        comp_id = c.trim().to_string();
        refreshed = true;
    }
    if refreshed {
        let nome = validate_component_ref(conn, &tipo, &comp_id)?;
        if !p.contains_key("titulo")
            || p.get("titulo")
                .and_then(|v| v.as_str())
                .map(|s| s.trim().is_empty())
                .unwrap_or(true)
        {
            titulo = nome;
        }
    }
    if let Some(t) = p.get("titulo").and_then(|v| v.as_str()) {
        titulo = t.trim().to_string();
    }
    let obrig = p
        .get("obrigatorio")
        .and_then(|v| v.as_bool())
        .map(|b| if b { 1 } else { 0 })
        .unwrap_or_else(|| {
            existing
                .get("obrigatorio")
                .and_then(|v| v.as_i64())
                .unwrap_or(1)
        });
    let prazo = match p.get("prazo_dias") {
        Some(Value::Null) => None,
        Some(v) => {
            let n = v
                .as_i64()
                .ok_or_else(|| AppError::validation("prazo_dias deve ser inteiro."))?;
            if n < 0 {
                return Err(AppError::validation("prazo_dias deve ser >= 0."));
            }
            Some(n)
        }
        None => existing.get("prazo_dias").and_then(|v| v.as_i64()),
    };
    let instrucoes = match p.get("instrucoes") {
        Some(Value::Null) => None,
        Some(v) => v.as_str().map(|s| s.to_string()),
        None => existing
            .get("instrucoes")
            .and_then(|v| v.as_str())
            .map(|s| s.to_string()),
    };
    conn.execute(
        "UPDATE kit_components SET tipo = ?1, id_componente = ?2, titulo = ?3, obrigatorio = ?4, prazo_dias = ?5, instrucoes = ?6 WHERE id = ?7 AND id_kit = ?8",
        params![tipo, comp_id, titulo, obrig, prazo, instrucoes, cid, kit_id],
    )?;
    conn.execute(
        "UPDATE kits SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), kit_id],
    )?;
    audit(
        conn,
        ator,
        "atualizar_componente",
        Some("kits"),
        Some(kit_id),
        Some(cid),
    );
    get_kit(conn, meta, kit_id)
}

pub fn delete_kit_component(
    conn: &Connection,
    meta: &Meta,
    kit_id: &str,
    cid: &str,
    ator: &str,
) -> AppResult<Value> {
    let raw = kit_raw(conn, kit_id)?;
    ensure_kit_editable(&raw)?;
    let existing = fetch_raw(conn, "kit_components", cid)?
        .filter(|c| c.get("id_kit").and_then(|v| v.as_str()) == Some(kit_id))
        .ok_or_else(|| {
            AppError::not_found(format!(
                "Componente '{cid}' não encontrado no kit '{kit_id}'."
            ))
        })?;
    let _ = existing;
    conn.execute(
        "DELETE FROM kit_components WHERE id = ?1 AND id_kit = ?2",
        params![cid, kit_id],
    )?;
    // Reordena os restantes (1..n).
    let rest = query_maps(
        conn,
        "SELECT id FROM kit_components WHERE id_kit = ?1 ORDER BY ordem ASC, id ASC",
        &[SqlValue::Text(kit_id.to_string())],
    )?;
    for (i, r) in rest.iter().enumerate() {
        if let Some(rid) = r.get("id").and_then(|v| v.as_str()) {
            conn.execute(
                "UPDATE kit_components SET ordem = ?1 WHERE id = ?2",
                params![(i + 1) as i64, rid],
            )?;
        }
    }
    conn.execute(
        "UPDATE kits SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), kit_id],
    )?;
    audit(
        conn,
        ator,
        "remover_componente",
        Some("kits"),
        Some(kit_id),
        Some(cid),
    );
    get_kit(conn, meta, kit_id)
}

pub fn reorder_kit_components(
    conn: &Connection,
    meta: &Meta,
    kit_id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let raw = kit_raw(conn, kit_id)?;
    ensure_kit_editable(&raw)?;
    let ids: Vec<String> = payload
        .get("ids")
        .and_then(|v| v.as_array())
        .ok_or_else(|| {
            AppError::validation("Envie {\"ids\": [...]} com a nova ordem dos componentes.")
        })?
        .iter()
        .filter_map(|v| v.as_str().map(|s| s.to_string()))
        .collect();
    let existing = query_maps(
        conn,
        "SELECT id FROM kit_components WHERE id_kit = ?1",
        &[SqlValue::Text(kit_id.to_string())],
    )?;
    let mut existing_ids: Vec<String> = existing
        .iter()
        .filter_map(|r| r.get("id").and_then(|v| v.as_str()).map(|s| s.to_string()))
        .collect();
    let mut new_ids = ids.clone();
    existing_ids.sort();
    new_ids.sort();
    if existing_ids != new_ids {
        return Err(AppError::validation(
            "A lista 'ids' deve conter exatamente os componentes do kit.",
        ));
    }
    for (i, cid) in ids.iter().enumerate() {
        conn.execute(
            "UPDATE kit_components SET ordem = ?1 WHERE id = ?2 AND id_kit = ?3",
            params![(i + 1) as i64, cid, kit_id],
        )?;
    }
    conn.execute(
        "UPDATE kits SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), kit_id],
    )?;
    audit(
        conn,
        ator,
        "reordenar_componentes",
        Some("kits"),
        Some(kit_id),
        None,
    );
    get_kit(conn, meta, kit_id)
}

// ===================================================================== EXECUÇÕES

fn get_raw_execution(conn: &Connection, exec_id: &str) -> AppResult<Map<String, Value>> {
    fetch_raw(conn, "kit_executions", exec_id)?
        .ok_or_else(|| AppError::not_found(format!("Execução '{exec_id}' não encontrada.")))
}

pub fn start_execution(
    conn: &Connection,
    meta: &Meta,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let p = obj(payload, "Corpo")?;
    let kit_id = p
        .get("id_kit")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .ok_or_else(|| {
            AppError::validation("Campo 'id_kit' é obrigatório.")
                .with_details(json!([{"field": "id_kit", "error": "campo obrigatório"}]))
        })?;
    let kit = kit_raw(conn, &kit_id)?;
    if kit.get("status").and_then(|v| v.as_str()) == Some("Arquivado") {
        return Err(AppError::conflict("Kit arquivado não pode ser executado."));
    }
    let comps = query_maps(
        conn,
        "SELECT * FROM kit_components WHERE id_kit = ?1 ORDER BY ordem ASC, id ASC",
        &[SqlValue::Text(kit_id.clone())],
    )?;
    if comps.is_empty() {
        return Err(AppError::validation(
            "O kit não possui componentes para executar.",
        ));
    }
    let id_cliente = p
        .get("id_cliente")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    if let Some(cid) = &id_cliente {
        if fetch_raw(conn, "clients", cid)?.is_none() {
            return Err(AppError::validation(format!(
                "Cliente '{cid}' não encontrado."
            )));
        }
    }
    let id_projeto = p
        .get("id_projeto")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    if let Some(pid) = &id_projeto {
        if fetch_raw(conn, "projects", pid)?.is_none() {
            return Err(AppError::validation(format!(
                "Projeto '{pid}' não encontrado."
            )));
        }
    }
    let data_inicio = match p
        .get("data_inicio")
        .and_then(|v| v.as_str())
        .filter(|s| !s.trim().is_empty())
    {
        Some(d) => crate::db::parse_date(d)
            .ok_or_else(|| AppError::validation("data_inicio inválida (use AAAA-MM-DD)."))?,
        None => ref_date_from_param(None)?,
    };
    let prazo = match p
        .get("prazo")
        .and_then(|v| v.as_str())
        .filter(|s| !s.trim().is_empty())
    {
        Some(d) => Some(
            crate::db::parse_date(d)
                .ok_or_else(|| AppError::validation("prazo inválido (use AAAA-MM-DD)."))?,
        ),
        None => None,
    };
    if let Some(pr) = prazo {
        if pr < data_inicio {
            return Err(AppError::validation(
                "O prazo final não pode ser anterior ao início.",
            ));
        }
    }
    let kit_nome = kit
        .get("nome")
        .and_then(|v| v.as_str())
        .unwrap_or("Kit")
        .to_string();
    let cliente_nome = match &id_cliente {
        Some(cid) => lookup_name(conn, "clients", cid)?,
        None => None,
    };
    let nome = p
        .get("nome")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or_else(|| match &cliente_nome {
            Some(c) => format!("{kit_nome} — {c}"),
            None => format!("{kit_nome} — {}", data_inicio.format("%d/%m/%Y")),
        });
    let responsavel = p
        .get("responsavel")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    let exec_id = next_id(conn, "kit_executions", "EXE")?;
    let now = now_string();
    conn.execute(
        "INSERT INTO kit_executions (id, id_kit, id_cliente, id_projeto, nome, responsavel, status, data_inicio, prazo, data_conclusao, resumo, created_at, updated_at)
         VALUES (?1,?2,?3,?4,?5,?6,'Em andamento',?7,?8,NULL,NULL,?9,?9)",
        params![exec_id, kit_id, id_cliente, id_projeto, nome, responsavel, data_inicio.format("%Y-%m-%d").to_string(), prazo.map(|d| d.format("%Y-%m-%d").to_string()), now],
    )?;

    for c in &comps {
        let tipo = c
            .get("tipo")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let comp_id = c
            .get("id_componente")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let view = component_view(conn, &tipo, &comp_id)?;
        let comp_nome = view
            .as_ref()
            .and_then(|v| v.get("titulo"))
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let titulo = c
            .get("titulo")
            .and_then(|v| v.as_str())
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty())
            .unwrap_or(comp_nome);
        let prazo_dias = c.get("prazo_dias").and_then(|v| v.as_i64());
        let prazo_data = prazo_dias.map(|d| {
            (data_inicio + chrono::Duration::days(d))
                .format("%Y-%m-%d")
                .to_string()
        });
        let item_id = next_id(conn, "kit_execution_items", "KXI")?;
        conn.execute(
            "INSERT INTO kit_execution_items (id, id_execution, id_kit_component, ordem, tipo, id_componente, titulo, instrucoes, snapshot_json, obrigatorio, prazo_dias, prazo_data, status)
             VALUES (?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,?11,?12,'Pendente')",
            params![
                item_id, exec_id, c.get("id").and_then(|v| v.as_str()), c.get("ordem").and_then(|v| v.as_i64()).unwrap_or(0), tipo, comp_id, titulo,
                c.get("instrucoes").and_then(|v| v.as_str()), view.as_ref().map(|v| v.to_string()),
                c.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1), prazo_dias, prazo_data
            ],
        )?;
        // Snapshot dos itens do checklist para execução individual com evidência.
        if tipo == "Checklist" {
            let checklist_items = query_maps(
                conn,
                "SELECT * FROM checklist_items WHERE id_checklist = ?1 ORDER BY ordem ASC, id ASC",
                &[SqlValue::Text(comp_id.clone())],
            )?;
            for ci in &checklist_items {
                let chk_id = next_id(conn, "kit_execution_checks", "KXC")?;
                conn.execute(
                    "INSERT INTO kit_execution_checks (id, id_execution_item, id_checklist_item, ordem, titulo, descricao, obrigatorio, concluido) VALUES (?1,?2,?3,?4,?5,?6,?7,0)",
                    params![
                        chk_id, item_id, ci.get("id").and_then(|v| v.as_str()), ci.get("ordem").and_then(|v| v.as_i64()).unwrap_or(0),
                        ci.get("titulo").and_then(|v| v.as_str()).unwrap_or(""), ci.get("descricao").and_then(|v| v.as_str()),
                        ci.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1)
                    ],
                )?;
            }
        }
    }
    audit(
        conn,
        ator,
        "iniciar_execucao",
        Some("kit_executions"),
        Some(&exec_id),
        Some(&kit_id),
    );
    get_execution(conn, meta, &exec_id, None)
}

fn item_in_execution(
    conn: &Connection,
    exec_id: &str,
    item_id: &str,
) -> AppResult<Map<String, Value>> {
    fetch_raw(conn, "kit_execution_items", item_id)?
        .filter(|i| i.get("id_execution").and_then(|v| v.as_str()) == Some(exec_id))
        .ok_or_else(|| {
            AppError::not_found(format!(
                "Item '{item_id}' não encontrado na execução '{exec_id}'."
            ))
        })
}

fn ensure_execution_open(conn: &Connection, exec_id: &str) -> AppResult<Map<String, Value>> {
    let exec = get_raw_execution(conn, exec_id)?;
    match exec.get("status").and_then(|v| v.as_str()).unwrap_or("") {
        "Em andamento" => Ok(exec),
        "Concluído" => Err(AppError::conflict(
            "Esta execução já foi concluída e não pode ser alterada.",
        )),
        "Cancelado" => Err(AppError::conflict(
            "Esta execução foi cancelada e não pode ser alterada.",
        )),
        _ => Err(AppError::conflict("Execução não está em andamento.")),
    }
}

/// Recalcula o status do item de checklist a partir das marcações dos subitens.
fn refresh_checklist_item(conn: &Connection, item_id: &str) -> AppResult<()> {
    let stats = query_one(
        conn,
        "SELECT COUNT(*) AS total, COALESCE(SUM(CASE WHEN concluido = 1 THEN 1 ELSE 0 END), 0) AS done FROM kit_execution_checks WHERE id_execution_item = ?1",
        &[SqlValue::Text(item_id.to_string())],
    )?;
    let total = stats
        .as_ref()
        .and_then(|s| s.get("total").and_then(|v| v.as_i64()))
        .unwrap_or(0);
    let done = stats
        .as_ref()
        .and_then(|s| s.get("done").and_then(|v| v.as_i64()))
        .unwrap_or(0);
    let now = now_string();
    if total > 0 && done == total {
        conn.execute("UPDATE kit_execution_items SET status = 'Concluído', data_conclusao = COALESCE(data_conclusao, ?1) WHERE id = ?2", params![now, item_id])?;
    } else if done > 0 {
        conn.execute("UPDATE kit_execution_items SET status = 'Em andamento', data_conclusao = NULL WHERE id = ?1", params![item_id])?;
    } else {
        conn.execute("UPDATE kit_execution_items SET status = 'Pendente', data_conclusao = NULL WHERE id = ?1", params![item_id])?;
    }
    Ok(())
}

pub fn toggle_execution_check(
    conn: &Connection,
    meta: &Meta,
    exec_id: &str,
    item_id: &str,
    check_id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let _ = ensure_execution_open(conn, exec_id)?;
    let item = item_in_execution(conn, exec_id, item_id)?;
    if item.get("tipo").and_then(|v| v.as_str()) != Some("Checklist") {
        return Err(AppError::bad_request("Este item não é um checklist."));
    }
    let check = fetch_raw(conn, "kit_execution_checks", check_id)?
        .filter(|c| c.get("id_execution_item").and_then(|v| v.as_str()) == Some(item_id))
        .ok_or_else(|| AppError::not_found(format!("Subitem '{check_id}' não encontrado.")))?;
    let p = payload.as_object().cloned().unwrap_or_default();
    let concluido = p.get("concluido").and_then(|v| v.as_bool()).unwrap_or(true);
    let evidencia = match p.get("evidencia") {
        Some(Value::Null) => None,
        Some(v) => v
            .as_str()
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty()),
        None => None,
    };
    if concluido {
        let ev = evidencia.or_else(|| {
            check
                .get("evidencia")
                .and_then(|v| v.as_str())
                .map(|s| s.to_string())
        });
        conn.execute(
            "UPDATE kit_execution_checks SET concluido = 1, evidencia = ?1, data_conclusao = ?2 WHERE id = ?3",
            params![ev, now_string(), check_id],
        )?;
    } else {
        let ev = evidencia.or_else(|| {
            check
                .get("evidencia")
                .and_then(|v| v.as_str())
                .map(|s| s.to_string())
        });
        conn.execute(
            "UPDATE kit_execution_checks SET concluido = 0, evidencia = ?1, data_conclusao = NULL WHERE id = ?2",
            params![ev, check_id],
        )?;
    }
    refresh_checklist_item(conn, item_id)?;
    conn.execute(
        "UPDATE kit_executions SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), exec_id],
    )?;
    audit(
        conn,
        ator,
        "marcar_item_checklist",
        Some("kit_executions"),
        Some(exec_id),
        Some(&format!(
            "{item_id}/{check_id} -> {}",
            if concluido { "concluído" } else { "pendente" }
        )),
    );
    get_execution(conn, meta, exec_id, None)
}

pub fn complete_execution_item(
    conn: &Connection,
    meta: &Meta,
    exec_id: &str,
    item_id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let _ = ensure_execution_open(conn, exec_id)?;
    let item = item_in_execution(conn, exec_id, item_id)?;
    if item.get("status").and_then(|v| v.as_str()) == Some("Concluído") {
        return Err(AppError::conflict("Este item já está concluído."));
    }
    let tipo = item
        .get("tipo")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let p = payload.as_object().cloned().unwrap_or_default();
    let evidencia = p
        .get("evidencia")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    let observacao = p
        .get("observacao")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    match tipo.as_str() {
        "Checklist" => {
            let pending: i64 = conn.query_row(
                "SELECT COUNT(*) FROM kit_execution_checks WHERE id_execution_item = ?1 AND obrigatorio = 1 AND concluido = 0",
                params![item_id],
                |r| r.get(0),
            )?;
            if pending > 0 {
                return Err(AppError::validation(format!(
                    "Ainda há {pending} item(ns) obrigatório(s) do checklist sem concluir."
                )));
            }
            refresh_checklist_item(conn, item_id)?;
        }
        "Formulário" => {
            if item
                .get("id_form_response")
                .and_then(|v| v.as_str())
                .map(|s| s.is_empty())
                .unwrap_or(true)
            {
                return Err(AppError::validation(
                    "Responda o formulário antes de concluir este componente.",
                ));
            }
            conn.execute(
                "UPDATE kit_execution_items SET status = 'Concluído', data_conclusao = ?1, evidencia = COALESCE(?2, evidencia), observacao = COALESCE(?3, observacao) WHERE id = ?4",
                params![now_string(), evidencia, observacao, item_id],
            )?;
        }
        _ => {
            conn.execute(
                "UPDATE kit_execution_items SET status = 'Concluído', data_conclusao = ?1, evidencia = COALESCE(?2, evidencia), observacao = COALESCE(?3, observacao) WHERE id = ?4",
                params![now_string(), evidencia, observacao, item_id],
            )?;
        }
    }
    conn.execute(
        "UPDATE kit_executions SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), exec_id],
    )?;
    audit(
        conn,
        ator,
        "concluir_item",
        Some("kit_executions"),
        Some(exec_id),
        Some(item_id),
    );
    get_execution(conn, meta, exec_id, None)
}

pub fn reopen_execution_item(
    conn: &Connection,
    meta: &Meta,
    exec_id: &str,
    item_id: &str,
    ator: &str,
) -> AppResult<Value> {
    let _ = ensure_execution_open(conn, exec_id)?;
    let item = item_in_execution(conn, exec_id, item_id)?;
    let tipo = item.get("tipo").and_then(|v| v.as_str()).unwrap_or("");
    if tipo == "Checklist" {
        refresh_checklist_item(conn, item_id)?;
    } else {
        conn.execute("UPDATE kit_execution_items SET status = 'Pendente', data_conclusao = NULL WHERE id = ?1", params![item_id])?;
    }
    conn.execute(
        "UPDATE kit_executions SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), exec_id],
    )?;
    audit(
        conn,
        ator,
        "reabrir_item",
        Some("kit_executions"),
        Some(exec_id),
        Some(item_id),
    );
    get_execution(conn, meta, exec_id, None)
}

fn validate_form_answers(view: &Value, respostas: &Value) -> Vec<Value> {
    let mut errors = Vec::new();
    let obj = match respostas.as_object() {
        Some(o) => o,
        None => {
            return vec![
                json!({"field": "respostas", "error": "as respostas devem ser um objeto JSON"}),
            ]
        }
    };
    let schema = view
        .get("schema_json")
        .and_then(|v| v.as_array())
        .cloned()
        .unwrap_or_default();
    for f in &schema {
        let key = f.get("key").and_then(|v| v.as_str()).unwrap_or("");
        let label = f.get("label").and_then(|v| v.as_str()).unwrap_or(key);
        let ftype = f.get("type").and_then(|v| v.as_str()).unwrap_or("text");
        let required = f.get("required").and_then(|v| v.as_bool()).unwrap_or(false);
        let val = obj.get(key);
        let empty = match val {
            None | Some(Value::Null) => true,
            Some(Value::String(s)) => s.trim().is_empty(),
            Some(Value::Array(a)) => a.is_empty(),
            _ => false,
        };
        if required && empty {
            errors.push(json!({"field": key, "error": format!("'{label}' é obrigatório")}));
            continue;
        }
        if empty {
            continue;
        }
        if let Some(v) = val {
            match ftype {
                "number" => {
                    let ok = v.is_number()
                        || v.as_str()
                            .and_then(crate::entities::parse_pt_number_str)
                            .is_some();
                    if !ok {
                        errors.push(
                            json!({"field": key, "error": format!("'{label}' deve ser numérico")}),
                        );
                    }
                }
                "boolean" => {
                    if !(v.is_boolean()
                        || matches!(v.as_str(), Some("true" | "false" | "Sim" | "Não")))
                    {
                        errors.push(
                            json!({"field": key, "error": format!("'{label}' deve ser booleano")}),
                        );
                    }
                }
                "select" => {
                    if let Some(opts) = f.get("options").and_then(|v| v.as_array()) {
                        let s = v.as_str().unwrap_or("");
                        if !opts.iter().any(|o| o.as_str() == Some(s)) {
                            errors.push(json!({"field": key, "error": format!("'{label}' deve ser uma das opções: {}", opts.iter().filter_map(|o| o.as_str()).collect::<Vec<_>>().join(", "))}));
                        }
                    }
                }
                _ => {}
            }
        }
    }
    errors
}

pub fn answer_execution_form(
    conn: &Connection,
    meta: &Meta,
    exec_id: &str,
    item_id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let exec = ensure_execution_open(conn, exec_id)?;
    let item = item_in_execution(conn, exec_id, item_id)?;
    if item.get("tipo").and_then(|v| v.as_str()) != Some("Formulário") {
        return Err(AppError::bad_request("Este item não é um formulário."));
    }
    let p = obj(payload, "Corpo")?;
    let respostas: Value = match p.get("respostas") {
        Some(Value::String(s)) => serde_json::from_str(s)
            .map_err(|e| AppError::validation(format!("respostas_json inválido: {e}")))?,
        Some(v) => v.clone(),
        None => return Err(AppError::validation("Campo 'respostas' é obrigatório.")),
    };
    let form_id = item
        .get("id_componente")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let view = component_view(conn, "Formulário", &form_id)?.unwrap_or(Value::Null);
    let errors = validate_form_answers(&view, &respostas);
    if !errors.is_empty() {
        return Err(
            AppError::validation("Respostas inválidas para o formulário.")
                .with_details(json!(errors)),
        );
    }
    let respondente = p
        .get("respondente")
        .and_then(|v| v.as_str())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .or_else(|| {
            exec.get("responsavel")
                .and_then(|v| v.as_str())
                .map(|s| s.to_string())
        })
        .unwrap_or_else(|| "Responsável".to_string());
    let today = today_string();
    let respostas_s = respostas.to_string();
    let existing = item
        .get("id_form_response")
        .and_then(|v| v.as_str())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_string());
    let response_id = match existing {
        Some(rid) => {
            conn.execute(
                "UPDATE form_responses SET respondente = ?1, data_resposta = ?2, respostas_json = ?3, status = 'Concluído', id_kit_execution = ?4, id_cliente = ?5 WHERE id = ?6",
                params![respondente, today, respostas_s, exec_id, exec.get("id_cliente").and_then(|v| v.as_str()), rid],
            )?;
            rid
        }
        None => {
            let rid = next_id(conn, "form_responses", "RSP")?;
            conn.execute(
                "INSERT INTO form_responses (id, id_form, id_cliente, id_kit_execution, respondente, data_resposta, respostas_json, status) VALUES (?1,?2,?3,?4,?5,?6,?7,'Concluído')",
                params![rid, form_id, exec.get("id_cliente").and_then(|v| v.as_str()), exec_id, respondente, today, respostas_s],
            )?;
            rid
        }
    };
    conn.execute(
        "UPDATE kit_execution_items SET id_form_response = ?1, status = 'Concluído', data_conclusao = ?2 WHERE id = ?3",
        params![response_id, now_string(), item_id],
    )?;
    conn.execute(
        "UPDATE kit_executions SET updated_at = ?1 WHERE id = ?2",
        params![now_string(), exec_id],
    )?;
    audit(
        conn,
        ator,
        "responder_formulario",
        Some("kit_executions"),
        Some(exec_id),
        Some(&response_id),
    );
    get_execution(conn, meta, exec_id, None)
}

pub fn update_execution(
    conn: &Connection,
    meta: &Meta,
    exec_id: &str,
    payload: &Value,
    ator: &str,
) -> AppResult<Value> {
    let _ = get_raw_execution(conn, exec_id)?;
    let p = obj(payload, "Corpo")?;
    let mut sets: Vec<String> = Vec::new();
    let mut vals: Vec<SqlValue> = Vec::new();
    for key in ["nome", "responsavel"] {
        if let Some(v) = p.get(key) {
            sets.push(format!("\"{key}\" = ?{}", vals.len() + 1));
            vals.push(json_to_sql(&json!(v
                .as_str()
                .map(|s| s.trim())
                .unwrap_or(""))));
        }
    }
    if let Some(v) = p.get("prazo") {
        match v.as_str().filter(|s| !s.trim().is_empty()) {
            Some(d) => {
                let pd = crate::db::parse_date(d)
                    .ok_or_else(|| AppError::validation("prazo inválido (use AAAA-MM-DD)."))?;
                sets.push(format!("\"prazo\" = ?{}", vals.len() + 1));
                vals.push(SqlValue::Text(pd.format("%Y-%m-%d").to_string()));
            }
            None => {
                sets.push(format!("\"prazo\" = ?{}", vals.len() + 1));
                vals.push(SqlValue::Null);
            }
        }
    }
    if let Some(v) = p.get("status") {
        let s = v.as_str().unwrap_or("");
        if s == "Concluído" {
            return Err(AppError::validation(
                "Use a ação 'Concluir execução' para concluir e gerar o relatório.",
            ));
        }
        if !matches!(s, "Em andamento" | "Cancelado") {
            return Err(AppError::validation(
                "status deve ser 'Em andamento' ou 'Cancelado' (ou use a ação de concluir).",
            ));
        }
        if s == "Em andamento" {
            let cur = get_raw_execution(conn, exec_id)?;
            if cur.get("status").and_then(|v| v.as_str()) != Some("Em andamento") {
                return Err(AppError::conflict(
                    "Uma execução concluída ou cancelada não pode voltar a 'Em andamento'.",
                ));
            }
        }
        sets.push(format!("\"status\" = ?{}", vals.len() + 1));
        vals.push(SqlValue::Text(s.to_string()));
    }
    if sets.is_empty() {
        return get_execution(conn, meta, exec_id, None);
    }
    sets.push(format!("\"updated_at\" = ?{}", vals.len() + 1));
    vals.push(SqlValue::Text(now_string()));
    vals.push(SqlValue::Text(exec_id.to_string()));
    conn.execute(
        &format!(
            "UPDATE kit_executions SET {} WHERE id = ?{}",
            sets.join(", "),
            vals.len()
        ),
        params_from_iter(vals.iter()),
    )?;
    audit(
        conn,
        ator,
        "atualizar",
        Some("kit_executions"),
        Some(exec_id),
        None,
    );
    get_execution(conn, meta, exec_id, None)
}

fn generate_report(
    conn: &Connection,
    exec: &Map<String, Value>,
    detail: &Value,
) -> AppResult<String> {
    let s = |k: &str| exec.get(k).and_then(|v| v.as_str()).map(|s| s.to_string());
    let kit_nome = match s("id_kit") {
        Some(id) => lookup_name(conn, "kits", &id)?.unwrap_or_default(),
        None => String::new(),
    };
    let cliente = match s("id_cliente") {
        Some(id) => lookup_name(conn, "clients", &id)?.unwrap_or_else(|| "—".to_string()),
        None => "—".to_string(),
    };
    let itens = detail
        .get("itens")
        .and_then(|v| v.as_array())
        .cloned()
        .unwrap_or_default();
    let total = itens.len();
    let done = itens
        .iter()
        .filter(|i| i.get("status").and_then(|v| v.as_str()) == Some("Concluído"))
        .count();
    let pct = if total > 0 {
        (done as f64 / total as f64 * 100.0).round()
    } else {
        0.0
    };
    let mut out = String::new();
    out.push_str("# Relatório de execução de kit\n\n");
    out.push_str(&format!(
        "- **Execução:** {} ({})\n",
        s("nome").unwrap_or_default(),
        s("id").unwrap_or_default()
    ));
    out.push_str(&format!(
        "- **Kit:** {} (versão {})\n",
        kit_nome,
        detail
            .get("kit_versao")
            .and_then(|v| v.as_str())
            .unwrap_or("—")
    ));
    out.push_str(&format!("- **Cliente:** {cliente}\n"));
    out.push_str(&format!(
        "- **Responsável:** {}\n",
        s("responsavel").unwrap_or_else(|| "—".to_string())
    ));
    out.push_str(&format!(
        "- **Início:** {} | **Prazo:** {} | **Conclusão:** {}\n",
        s("data_inicio").unwrap_or_default(),
        s("prazo").unwrap_or_else(|| "—".to_string()),
        today_string()
    ));
    out.push_str(&format!(
        "- **Progresso:** {done}/{total} componentes concluídos ({pct:.0}%)\n\n"
    ));
    out.push_str("## Componentes\n\n");
    for it in &itens {
        let status = it
            .get("status")
            .and_then(|v| v.as_str())
            .unwrap_or("Pendente");
        let obrig = it
            .get("obrigatorio")
            .and_then(|v| v.as_bool())
            .unwrap_or(true);
        out.push_str(&format!(
            "### {} — {} {}\n",
            it.get("ordem").and_then(|v| v.as_i64()).unwrap_or(0),
            it.get("titulo").and_then(|v| v.as_str()).unwrap_or(""),
            if status == "Concluído" { "✅" } else { "⏳" }
        ));
        out.push_str(&format!(
            "- Tipo: {} | Obrigatório: {} | Status: {}",
            it.get("tipo").and_then(|v| v.as_str()).unwrap_or(""),
            if obrig { "Sim" } else { "Não" },
            status
        ));
        if let Some(d) = it.get("data_conclusao").and_then(|v| v.as_str()) {
            out.push_str(&format!(" | Concluído em: {d}"));
        }
        out.push('\n');
        if let Some(ev) = it
            .get("evidencia")
            .and_then(|v| v.as_str())
            .filter(|s| !s.is_empty())
        {
            out.push_str(&format!("- Evidência: {ev}\n"));
        }
        if let Some(ob) = it
            .get("observacao")
            .and_then(|v| v.as_str())
            .filter(|s| !s.is_empty())
        {
            out.push_str(&format!("- Observação: {ob}\n"));
        }
        if let Some(checks) = it
            .get("checks")
            .and_then(|v| v.as_array())
            .filter(|a| !a.is_empty())
        {
            let cdone = checks
                .iter()
                .filter(|c| {
                    c.get("concluido")
                        .and_then(|v| v.as_bool())
                        .unwrap_or(false)
                })
                .count();
            out.push_str(&format!(
                "- Checklist: {cdone}/{} itens concluídos\n",
                checks.len()
            ));
            for c in checks {
                let mark = if c
                    .get("concluido")
                    .and_then(|v| v.as_bool())
                    .unwrap_or(false)
                {
                    "x"
                } else {
                    " "
                };
                let ev = c
                    .get("evidencia")
                    .and_then(|v| v.as_str())
                    .filter(|s| !s.is_empty())
                    .map(|s| format!(" — evidência: {s}"))
                    .unwrap_or_default();
                out.push_str(&format!(
                    "  - [{mark}] {}{ev}\n",
                    c.get("titulo").and_then(|v| v.as_str()).unwrap_or("")
                ));
            }
        }
        if let Some(rf) = it.get("resposta_form").filter(|v| !v.is_null()) {
            out.push_str(&format!(
                "- Formulário respondido por {} em {}:\n",
                rf.get("respondente")
                    .and_then(|v| v.as_str())
                    .unwrap_or("—"),
                rf.get("data_resposta")
                    .and_then(|v| v.as_str())
                    .unwrap_or("—")
            ));
            if let Some(obj) = rf.get("respostas").and_then(|v| v.as_object()) {
                for (k, v) in obj {
                    let text = match v {
                        Value::String(s) => s.clone(),
                        other => other.to_string(),
                    };
                    out.push_str(&format!("  - {k}: {text}\n"));
                }
            }
        }
        out.push('\n');
    }
    let pendentes: Vec<String> = itens
        .iter()
        .filter(|i| i.get("status").and_then(|v| v.as_str()) != Some("Concluído"))
        .map(|i| {
            i.get("titulo")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string()
        })
        .collect();
    if !pendentes.is_empty() {
        out.push_str("## Componentes não concluídos\n\n");
        for p in pendentes {
            out.push_str(&format!("- {p}\n"));
        }
    }
    Ok(out)
}

pub fn finish_execution(
    conn: &Connection,
    meta: &Meta,
    exec_id: &str,
    ator: &str,
) -> AppResult<Value> {
    let exec = ensure_execution_open(conn, exec_id)?;
    let pending = query_maps(
        conn,
        "SELECT id, titulo FROM kit_execution_items WHERE id_execution = ?1 AND obrigatorio = 1 AND status != 'Concluído' ORDER BY ordem",
        &[SqlValue::Text(exec_id.to_string())],
    )?;
    if !pending.is_empty() {
        let names: Vec<String> = pending
            .iter()
            .map(|p| {
                p.get("titulo")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .to_string()
            })
            .collect();
        return Err(AppError::validation(format!(
            "Existem componentes obrigatórios pendentes: {}.",
            names.join(", ")
        ))
        .with_details(json!(pending)));
    }
    let detail = get_execution(conn, meta, exec_id, None)?;
    let report = generate_report(conn, &exec, &detail)?;
    let today = today_string();
    conn.execute(
        "UPDATE kit_executions SET status = 'Concluído', data_conclusao = ?1, resumo = ?2, updated_at = ?3 WHERE id = ?4",
        params![today, report, now_string(), exec_id],
    )?;
    audit(
        conn,
        ator,
        "concluir_execucao",
        Some("kit_executions"),
        Some(exec_id),
        None,
    );
    get_execution(conn, meta, exec_id, None)
}

pub fn get_execution(
    conn: &Connection,
    meta: &Meta,
    exec_id: &str,
    ref_date: Option<NaiveDate>,
) -> AppResult<Value> {
    let exec = get_raw_execution(conn, exec_id)?;
    let def = meta.def("kit_executions").unwrap();
    let today = ref_date.unwrap_or(ref_date_from_param(None)?);
    let mut rec = to_api_record(conn, "kit_executions", def, &exec, today)?;
    // "atrasada" é sempre relativo à data de referência solicitada (não à data de hoje).
    let atrasada_ref = exec.get("status").and_then(|v| v.as_str()) == Some("Em andamento")
        && exec
            .get("prazo")
            .and_then(|v| v.as_str())
            .and_then(crate::db::parse_date)
            .map(|p| p < today)
            .unwrap_or(false);
    rec.insert("atrasada".into(), json!(atrasada_ref));
    let kit_info = fetch_raw(
        conn,
        "kits",
        rec.get("id_kit").and_then(|v| v.as_str()).unwrap_or(""),
    )?;
    rec.insert(
        "id_kit_nome".into(),
        json!(kit_info
            .as_ref()
            .and_then(|k| k.get("nome"))
            .cloned()
            .unwrap_or(Value::Null)),
    );
    rec.insert(
        "kit_versao".into(),
        json!(kit_info
            .as_ref()
            .and_then(|k| k.get("versao"))
            .cloned()
            .unwrap_or(Value::Null)),
    );
    rec.insert(
        "id_cliente_nome".into(),
        match rec
            .get("id_cliente")
            .and_then(|v| v.as_str())
            .filter(|s| !s.is_empty())
        {
            Some(cid) => json!(lookup_name(conn, "clients", cid)?),
            None => Value::Null,
        },
    );
    rec.insert(
        "id_projeto_nome".into(),
        match rec
            .get("id_projeto")
            .and_then(|v| v.as_str())
            .filter(|s| !s.is_empty())
        {
            Some(pid) => json!(lookup_name(conn, "projects", pid)?),
            None => Value::Null,
        },
    );

    let item_rows = query_maps(
        conn,
        "SELECT * FROM kit_execution_items WHERE id_execution = ?1 ORDER BY ordem ASC, id ASC",
        &[SqlValue::Text(exec_id.to_string())],
    )?;
    let mut itens = Vec::new();
    let mut obrig_total = 0i64;
    let mut obrig_done = 0i64;
    for it in &item_rows {
        let item_id = it
            .get("id")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .to_string();
        let status = it
            .get("status")
            .and_then(|v| v.as_str())
            .unwrap_or("Pendente")
            .to_string();
        let obrig = it.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1) != 0;
        if obrig {
            obrig_total += 1;
            if status == "Concluído" {
                obrig_done += 1;
            }
        }
        let prazo_data = it
            .get("prazo_data")
            .and_then(|v| v.as_str())
            .and_then(crate::db::parse_date);
        let atrasado = status != "Concluído"
            && prazo_data.map(|p| p < today).unwrap_or(false)
            && exec.get("status").and_then(|v| v.as_str()) == Some("Em andamento");
        let checks_rows = query_maps(conn, "SELECT * FROM kit_execution_checks WHERE id_execution_item = ?1 ORDER BY ordem ASC, id ASC", &[SqlValue::Text(item_id.clone())])?;
        let checks: Vec<Value> = checks_rows
            .iter()
            .map(|c| {
                let cp = c.get("prazo_data");
                let _ = cp;
                json!({
                    "id": c.get("id"),
                    "id_checklist_item": c.get("id_checklist_item"),
                    "ordem": c.get("ordem"),
                    "titulo": c.get("titulo"),
                    "descricao": c.get("descricao"),
                    "obrigatorio": c.get("obrigatorio").and_then(|v| v.as_i64()).unwrap_or(1) != 0,
                    "concluido": c.get("concluido").and_then(|v| v.as_i64()).unwrap_or(0) != 0,
                    "evidencia": c.get("evidencia"),
                    "data_conclusao": c.get("data_conclusao"),
                })
            })
            .collect();
        let resposta_form = match it
            .get("id_form_response")
            .and_then(|v| v.as_str())
            .filter(|s| !s.is_empty())
        {
            Some(rid) => match fetch_raw(conn, "form_responses", rid)? {
                Some(r) => json!({
                    "id": r.get("id"),
                    "respondente": r.get("respondente"),
                    "data_resposta": r.get("data_resposta"),
                    "status": r.get("status"),
                    "respostas": r.get("respostas_json").and_then(|v| v.as_str()).and_then(|s| serde_json::from_str::<Value>(s).ok()).unwrap_or(Value::Null),
                }),
                None => Value::Null,
            },
            None => Value::Null,
        };
        let snapshot = it
            .get("snapshot_json")
            .and_then(|v| v.as_str())
            .and_then(|s| serde_json::from_str::<Value>(s).ok())
            .unwrap_or(Value::Null);
        itens.push(json!({
            "id": item_id,
            "id_execution": it.get("id_execution"),
            "id_kit_component": it.get("id_kit_component"),
            "ordem": it.get("ordem"),
            "tipo": it.get("tipo"),
            "id_componente": it.get("id_componente"),
            "titulo": it.get("titulo"),
            "instrucoes": it.get("instrucoes"),
            "obrigatorio": obrig,
            "prazo_dias": it.get("prazo_dias"),
            "prazo_data": it.get("prazo_data"),
            "atrasado": atrasado,
            "status": status,
            "data_conclusao": it.get("data_conclusao"),
            "evidencia": it.get("evidencia"),
            "observacao": it.get("observacao"),
            "id_form_response": it.get("id_form_response"),
            "checks": checks,
            "resposta_form": resposta_form,
            "snapshot": snapshot,
        }));
    }
    rec.insert("itens".into(), json!(itens));
    rec.insert("obrigatorios_total".into(), json!(obrig_total));
    rec.insert("obrigatorios_concluidos".into(), json!(obrig_done));
    rec.insert(
        "pode_concluir".into(),
        json!(
            exec.get("status").and_then(|v| v.as_str()) == Some("Em andamento")
                && obrig_done == obrig_total
        ),
    );
    Ok(Value::Object(rec))
}

pub fn list_executions(conn: &Connection, meta: &Meta, status: Option<&str>) -> AppResult<Value> {
    let raws = query_maps(
        conn,
        "SELECT * FROM kit_executions ORDER BY data_inicio DESC, id DESC",
        &[],
    )?;
    let def = meta.def("kit_executions").unwrap();
    let today = ref_date_from_param(None)?;
    let mut items = Vec::new();
    for raw in &raws {
        if let Some(st) = status.filter(|s| !s.is_empty()) {
            if raw.get("status").and_then(|v| v.as_str()) != Some(st) {
                continue;
            }
        }
        let mut rec = to_api_record(conn, "kit_executions", def, raw, today)?;
        rec.insert(
            "id_kit_nome".into(),
            json!(lookup_name(
                conn,
                "kits",
                raw.get("id_kit").and_then(|v| v.as_str()).unwrap_or("")
            )?),
        );
        rec.insert(
            "id_cliente_nome".into(),
            match raw
                .get("id_cliente")
                .and_then(|v| v.as_str())
                .filter(|s| !s.is_empty())
            {
                Some(cid) => json!(lookup_name(conn, "clients", cid)?),
                None => Value::Null,
            },
        );
        items.push(Value::Object(rec));
    }
    let total = items.len();
    Ok(json!({"items": items, "total": total}))
}

pub fn execution_report(conn: &Connection, exec_id: &str) -> AppResult<(String, String)> {
    let exec = get_raw_execution(conn, exec_id)?;
    let nome = exec
        .get("nome")
        .and_then(|v| v.as_str())
        .unwrap_or("execucao")
        .to_string();
    let resumo = exec
        .get("resumo")
        .and_then(|v| v.as_str())
        .map(|s| s.to_string());
    match resumo {
        Some(r) if !r.trim().is_empty() => Ok((r, nome)),
        _ => {
            // Gera prévia sem gravar (execução ainda em andamento).
            let meta = Meta::load();
            let detail = get_execution(conn, &meta, exec_id, None)?;
            let report = generate_report(conn, &exec, &detail)?;
            Ok((report, nome))
        }
    }
}

/// Campos de texto monetário para CSV: helper para exportações.
pub fn field_is_money(f: &FieldDef) -> bool {
    f.typ == "money"
}

pub fn _unused_sanitize(s: &str) -> String {
    sanitize_id_part(s)
}

pub fn coerce_for_import(f: &FieldDef, v: &Value) -> Result<Value, String> {
    coerce_value(f, v)
}
