//! Servidor HTTP local (127.0.0.1): API JSON + UI React embutida.
//! Sem CORS permissivo, sem shell, com limite de corpo e cabeçalhos de segurança.

use crate::db::{self, APP_VERSION, PRODUCT_ID, PRODUCT_NAME};
use crate::entities::{self, ref_date_from_param, RESERVED_PARAMS};
use crate::error::{AppError, AppResult};
use crate::meta::Meta;
use crate::static_assets;
use crate::{backup, calc, domain, interchange, library, license, updater, workbook};
use rusqlite::Connection;
use serde_json::{json, Map, Value};
use std::io::Read;
use std::path::PathBuf;
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tiny_http::{Header, Request, Response, Server};

pub const CSP: &str = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'";
const ACTOR: &str = "local";
const JSON_BODY_LIMIT: usize = 2 * 1024 * 1024;
const IMPORT_BODY_LIMIT: usize = 32 * 1024 * 1024;

pub struct AppState {
    pub meta: Meta,
    pub db: Mutex<Connection>,
    pub db_path: PathBuf,
    pub data_dir: PathBuf,
    pub started_at: String,
    pub port: u16,
}

pub struct ApiResponse {
    pub status: u16,
    pub content_type: String,
    pub headers: Vec<(String, String)>,
    pub body: Vec<u8>,
}

impl ApiResponse {
    pub fn json(status: u16, value: &Value) -> Self {
        ApiResponse {
            status,
            content_type: "application/json; charset=utf-8".to_string(),
            headers: vec![("Cache-Control".to_string(), "no-store".to_string())],
            body: serde_json::to_vec(value)
                .unwrap_or_else(|_| b"{\"error\":\"falha ao serializar resposta\"}".to_vec()),
        }
    }
    pub fn ok(value: &Value) -> Self {
        Self::json(200, value)
    }
    pub fn bytes(content_type: &str, body: Vec<u8>) -> Self {
        ApiResponse {
            status: 200,
            content_type: content_type.to_string(),
            headers: vec![("Cache-Control".to_string(), "no-store".to_string())],
            body,
        }
    }
    pub fn attachment(mut self, filename: &str) -> Self {
        self.headers.push((
            "Content-Disposition".to_string(),
            format!("attachment; filename=\"{filename}\""),
        ));
        self
    }
    pub fn header(mut self, k: &str, v: &str) -> Self {
        self.headers.push((k.to_string(), v.to_string()));
        self
    }
    pub fn err(e: AppError) -> Self {
        Self::json(e.status, &e.to_json())
    }
}

// ------------------------------------------------------------------ helpers

pub fn url_decode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out: Vec<u8> = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        match bytes[i] {
            b'+' => {
                out.push(b' ');
                i += 1;
            }
            b'%' if i + 2 < bytes.len() => {
                let hi = (bytes[i + 1] as char).to_digit(16);
                let lo = (bytes[i + 2] as char).to_digit(16);
                match (hi, lo) {
                    (Some(h), Some(l)) => {
                        out.push((h * 16 + l) as u8);
                        i += 3;
                    }
                    _ => {
                        out.push(b'%');
                        i += 1;
                    }
                }
            }
            b => {
                out.push(b);
                i += 1;
            }
        }
    }
    String::from_utf8_lossy(&out).to_string()
}

fn parse_query(q: &str) -> Vec<(String, String)> {
    q.split('&')
        .filter(|p| !p.is_empty())
        .map(|p| match p.split_once('=') {
            Some((k, v)) => (url_decode(k), url_decode(v)),
            None => (url_decode(p), String::new()),
        })
        .collect()
}

fn qget<'a>(q: &'a [(String, String)], key: &str) -> Option<&'a str> {
    q.iter().find(|(k, _)| k == key).map(|(_, v)| v.as_str())
}

fn read_body(request: &mut Request, limit: usize) -> AppResult<Vec<u8>> {
    let mut buf = Vec::new();
    let reader = request.as_reader();
    reader
        .take((limit + 1) as u64)
        .read_to_end(&mut buf)
        .map_err(|e| AppError::bad_request(format!("Falha ao ler corpo da requisição: {e}")))?;
    if buf.len() > limit {
        return Err(AppError::new(
            413,
            format!("Corpo da requisição excede o limite de {} bytes.", limit),
        ));
    }
    Ok(buf)
}

fn parse_json_body(body: &[u8]) -> AppResult<Value> {
    if body.is_empty() {
        return Ok(Value::Null);
    }
    serde_json::from_slice::<Value>(body)
        .map_err(|e| AppError::bad_request(format!("JSON inválido no corpo da requisição: {e}")))
}

fn obj_body(body: &[u8]) -> AppResult<Map<String, Value>> {
    let v = parse_json_body(body)?;
    match v {
        Value::Object(m) => Ok(m),
        Value::Null => Ok(Map::new()),
        _ => Err(AppError::bad_request(
            "O corpo da requisição deve ser um objeto JSON.",
        )),
    }
}

fn last_id<'a>(segs: &'a [&'a str]) -> AppResult<&'a str> {
    segs.last()
        .copied()
        .filter(|s| !s.is_empty())
        .ok_or_else(|| AppError::bad_request("Identificador ausente na URL."))
}

// ------------------------------------------------------------------ static

fn serve_static(method: &str, path: &str) -> ApiResponse {
    if method != "GET" && method != "HEAD" {
        return ApiResponse::json(405, &json!({"error": "Método não permitido."}));
    }
    match static_assets::resolve(path) {
        Some((bytes, mime, immutable)) => ApiResponse {
            status: 200,
            content_type: mime.to_string(),
            headers: vec![(
                "Cache-Control".to_string(),
                if immutable {
                    "public, max-age=31536000, immutable".to_string()
                } else {
                    "no-cache".to_string()
                },
            )],
            body: bytes.to_vec(),
        },
        None => ApiResponse {
            status: 404,
            content_type: "text/plain; charset=utf-8".to_string(),
            headers: vec![("Cache-Control".to_string(), "no-store".to_string())],
            body: b"Recurso nao encontrado".to_vec(),
        },
    }
}

// ------------------------------------------------------------------ routing

pub fn route(
    state: &Arc<AppState>,
    method: &str,
    path: &str,
    query: &[(String, String)],
    body: &[u8],
) -> AppResult<ApiResponse> {
    let segs: Vec<&str> = path.split('/').filter(|s| !s.is_empty()).collect();
    if segs.first() != Some(&"api") {
        return Err(AppError::not_found("Rota não encontrada."));
    }
    let rest = &segs[1..];
    if rest.is_empty() {
        return Err(AppError::not_found("Rota não encontrada."));
    }
    let seg = |i: usize| -> &str { rest.get(i).copied().unwrap_or("") };
    let mut guard = state
        .db
        .lock()
        .map_err(|_| AppError::internal("Banco de dados indisponível."))?;
    let conn: &mut Connection = &mut guard;
    let meta = &state.meta;

    match (method, rest[0]) {
        ("GET", "health") => {
            let ok: i64 = conn.query_row("SELECT 1", [], |r| r.get(0))?;
            let migrations = db::applied_migrations(conn)?;
            Ok(ApiResponse::ok(&json!({
                "status": if ok == 1 { "ok" } else { "erro" },
                "version": APP_VERSION,
                "product_id": PRODUCT_ID,
                "product": PRODUCT_NAME,
                "database": "sqlite",
                "serial_activation_supported": true,
                "schema_migrations": migrations,
                "started_at": state.started_at,
                "port": state.port,
            })))
        }
        ("GET", "meta") => {
            let mut v = meta.to_api();
            if let Some(o) = v.as_object_mut() {
                o.insert("app_version".into(), json!(APP_VERSION));
                o.insert(
                    "supported_calculators".into(),
                    json!(calc::registry().len()),
                );
            }
            Ok(ApiResponse::ok(&v))
        }
        ("GET", "migrations") => Ok(ApiResponse::ok(
            &json!({"migrations": db::applied_migrations(conn)?}),
        )),
        ("GET", "dashboard") => {
            let ref_date = ref_date_from_param(qget(query, "date"))?;
            Ok(ApiResponse::ok(&domain::dashboard(conn, ref_date)?))
        }
        ("GET", "stock") if seg(1) == "balances" => {
            let ref_date = ref_date_from_param(qget(query, "date"))?;
            let limit = qget(query, "limit")
                .and_then(|s| s.parse().ok())
                .unwrap_or(200);
            let offset = qget(query, "offset")
                .and_then(|s| s.parse().ok())
                .unwrap_or(0);
            Ok(ApiResponse::ok(&entities::list_entity(
                conn,
                meta,
                "stock_balances",
                &[],
                ref_date,
                qget(query, "search"),
                None,
                limit,
                offset,
            )?))
        }
        ("GET", "calculators") => {
            let list: Vec<Value> = calc::registry()
                .list()
                .iter()
                .map(|c| {
                    json!({
                        "code": c.code,
                        "title": c.title,
                        "category": c.category,
                        "objective": c.objective,
                        "sheet": c.sheet,
                        "inputs": c.inputs,
                        "outputs": c.outputs.iter().map(|o| json!({"key": o.key, "label": o.label, "unit": o.unit, "fmt": o.fmt, "formula_text": o.formula_text, "desc": o.desc, "bold": o.bold})).collect::<Vec<_>>(),
                        "example": c.example,
                        "warnings": c.warnings,
                    })
                })
                .collect();
            Ok(ApiResponse::ok(
                &json!({"items": list, "total": list.len()}),
            ))
        }
        ("POST", "calculators") if seg(2) == "evaluate" && rest.len() == 3 => {
            let code = seg(1);
            let provided = obj_body(body)?;
            let config = db::load_config(conn)?;
            let mut extra = std::collections::HashMap::new();
            extra.insert(
                "__total_estoque".to_string(),
                domain::total_stock_value(conn)?,
            );
            let result = calc::evaluate(code, &provided, &config, &extra)?;
            Ok(ApiResponse::ok(&result))
        }
        ("GET", "entities") => {
            let entity = seg(1);
            if seg(2) == "export" {
                let format = qget(query, "format").unwrap_or("csv");
                let (filename, ctype, bytes) =
                    interchange::export_entity(conn, meta, entity, format)?;
                return Ok(ApiResponse::bytes(&ctype, bytes).attachment(&filename));
            }
            if entity.is_empty() {
                return Err(AppError::bad_request("Entidade não informada."));
            }
            if rest.len() >= 3 {
                let id = last_id(rest)?;
                let ref_date = ref_date_from_param(qget(query, "date"))?;
                return Ok(ApiResponse::ok(&entities::get_entity(
                    conn, meta, entity, id, ref_date,
                )?));
            }
            let ref_date = ref_date_from_param(qget(query, "date"))?;
            let search = qget(query, "search");
            let sort = qget(query, "sort").or_else(|| qget(query, "order"));
            let limit = qget(query, "limit")
                .and_then(|s| s.parse().ok())
                .unwrap_or(200);
            let offset = qget(query, "offset")
                .and_then(|s| s.parse().ok())
                .unwrap_or(0);
            let filters: Vec<(String, String)> = query
                .iter()
                .filter(|(k, _)| !RESERVED_PARAMS.contains(&k.as_str()))
                .cloned()
                .collect();
            Ok(ApiResponse::ok(&entities::list_entity(
                conn, meta, entity, &filters, ref_date, search, sort, limit, offset,
            )?))
        }
        ("POST", "entities") => {
            let entity = seg(1);
            if seg(2) == "import" {
                let payload = parse_json_body(body)?;
                let report = interchange::import_entity(
                    conn,
                    meta,
                    entity,
                    &payload,
                    &state.data_dir,
                    ACTOR,
                )?;
                return Ok(ApiResponse::ok(&report));
            }
            if !seg(2).is_empty() {
                return Err(AppError::not_found("Rota não encontrada."));
            }
            let payload = parse_json_body(body)?;
            let rec = entities::create_entity(conn, meta, entity, &payload, ACTOR)?;
            Ok(ApiResponse::json(201, &Value::Object(rec)))
        }
        ("PUT", "entities") if rest.len() == 3 => {
            let entity = seg(1);
            let id = seg(2);
            let payload = parse_json_body(body)?;
            let ref_date = ref_date_from_param(qget(query, "date"))?;
            let rec = entities::update_entity(conn, meta, entity, id, &payload, ACTOR, ref_date)?;
            Ok(ApiResponse::ok(&Value::Object(rec)))
        }
        ("DELETE", "entities") if rest.len() == 3 => {
            let entity = seg(1);
            let id = seg(2);
            entities::delete_entity(conn, meta, entity, id, ACTOR)?;
            Ok(ApiResponse::ok(
                &json!({"deleted": true, "id": id, "entity": entity}),
            ))
        }
        ("GET", "options") if rest.len() == 2 => {
            let entity = seg(1);
            let limit = qget(query, "limit")
                .and_then(|s| s.parse().ok())
                .unwrap_or(1000);
            Ok(ApiResponse::ok(&entities::entity_options(
                conn, meta, entity, limit,
            )?))
        }
        // ---------------------------------------------------------------- templates
        ("GET", "templates") if rest.len() >= 2 => {
            Ok(ApiResponse::ok(&library::get_template(conn, meta, seg(1))?))
        }
        ("GET", "templates") => {
            let v = library::list_templates(
                conn,
                meta,
                qget(query, "search"),
                qget(query, "categoria"),
                qget(query, "segmento"),
            )?;
            Ok(ApiResponse::ok(&v))
        }
        ("POST", "templates") if rest.len() == 3 && seg(2) == "install" => {
            let id = seg(1);
            let payload = parse_json_body(body)?;
            let v = library::install_template(conn, meta, id, &payload, ACTOR)?;
            Ok(ApiResponse::json(201, &v))
        }
        ("POST", "templates") if rest.len() == 1 => {
            let payload = parse_json_body(body)?;
            let v = library::create_template(conn, meta, &payload, ACTOR)?;
            Ok(ApiResponse::json(201, &v))
        }
        ("PUT", "templates") if rest.len() == 2 => {
            let id = seg(1);
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::ok(&library::update_template(
                conn, meta, id, &payload, ACTOR,
            )?))
        }
        ("DELETE", "templates") if rest.len() == 2 => {
            let id = seg(1);
            library::delete_template(conn, meta, id, ACTOR)?;
            Ok(ApiResponse::ok(
                &json!({"deleted": true, "id": id, "entity": "templates"}),
            ))
        }
        ("GET", "template-instances") => {
            if rest.len() >= 2 {
                return Ok(ApiResponse::ok(&library::get_instance(conn, meta, seg(1))?));
            }
            Ok(ApiResponse::ok(&library::list_instances(
                conn,
                meta,
                qget(query, "id_template"),
                qget(query, "status"),
            )?))
        }
        ("PUT", "template-instances") => {
            let id = last_id(rest)?;
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::ok(&library::update_instance(
                conn, meta, id, &payload, ACTOR,
            )?))
        }
        ("DELETE", "template-instances") => {
            let id = last_id(rest)?;
            library::uninstall_instance(conn, meta, id, ACTOR)?;
            Ok(ApiResponse::ok(
                &json!({"deleted": true, "id": id, "entity": "template_instances"}),
            ))
        }
        ("POST", "template-instances") if seg(2) == "duplicate" => {
            let id = seg(1);
            Ok(ApiResponse::json(
                201,
                &library::duplicate_instance(conn, meta, id, ACTOR)?,
            ))
        }
        ("POST", "template-instances") if seg(2) == "rebase" => {
            let id = seg(1);
            Ok(ApiResponse::ok(&library::rebase_instance(
                conn, meta, id, ACTOR,
            )?))
        }
        // ---------------------------------------------------------------- kits
        ("GET", "kits") if rest.len() >= 2 => {
            Ok(ApiResponse::ok(&library::get_kit(conn, meta, seg(1))?))
        }
        ("GET", "kits") => Ok(ApiResponse::ok(&library::list_kits(
            conn,
            meta,
            qget(query, "search"),
            qget(query, "categoria"),
            qget(query, "segmento"),
        )?)),
        ("POST", "kits") if rest.len() == 3 && seg(2) == "new-version" => {
            let id = seg(1);
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::ok(&library::new_kit_version(
                conn, meta, id, &payload, ACTOR,
            )?))
        }
        ("POST", "kits") if rest.len() == 3 && seg(2) == "components" => {
            let kit_id = seg(1);
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::json(
                201,
                &library::add_kit_component(conn, meta, kit_id, &payload, ACTOR)?,
            ))
        }
        ("POST", "kits") if rest.len() == 1 => {
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::json(
                201,
                &library::create_kit(conn, meta, &payload, ACTOR)?,
            ))
        }
        ("PUT", "kits") if rest.len() == 4 && seg(2) == "components" && seg(3) == "order" => {
            let kit_id = seg(1);
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::ok(&library::reorder_kit_components(
                conn, meta, kit_id, &payload, ACTOR,
            )?))
        }
        ("PUT", "kits") if rest.len() == 4 && seg(2) == "components" => {
            let kit_id = seg(1);
            let cid = seg(3);
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::ok(&library::update_kit_component(
                conn, meta, kit_id, cid, &payload, ACTOR,
            )?))
        }
        ("PUT", "kits") if rest.len() == 2 => {
            let id = seg(1);
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::ok(&library::update_kit(
                conn, meta, id, &payload, ACTOR,
            )?))
        }
        ("DELETE", "kits") if rest.len() == 4 && seg(2) == "components" => {
            let kit_id = seg(1);
            let cid = seg(3);
            Ok(ApiResponse::ok(&library::delete_kit_component(
                conn, meta, kit_id, cid, ACTOR,
            )?))
        }
        ("DELETE", "kits") if rest.len() == 2 => {
            let id = seg(1);
            library::delete_kit(conn, meta, id, ACTOR)?;
            Ok(ApiResponse::ok(
                &json!({"deleted": true, "id": id, "entity": "kits"}),
            ))
        }
        // ---------------------------------------------------------------- execuções
        ("GET", "kit-executions") => {
            if rest.len() >= 2 {
                let id = seg(1);
                if seg(2) == "report" {
                    let (text, nome) = library::execution_report(conn, id)?;
                    let filename = format!(
                        "relatorio-{}.md",
                        nome.chars()
                            .map(|c| if c.is_ascii_alphanumeric() { c } else { '-' })
                            .collect::<String>()
                    );
                    return Ok(ApiResponse::bytes(
                        "text/markdown; charset=utf-8",
                        text.into_bytes(),
                    )
                    .attachment(&filename));
                }
                let ref_date = ref_date_from_param(qget(query, "date"))?;
                return Ok(ApiResponse::ok(&library::get_execution(
                    conn,
                    meta,
                    id,
                    Some(ref_date),
                )?));
            }
            Ok(ApiResponse::ok(&library::list_executions(
                conn,
                meta,
                qget(query, "status"),
            )?))
        }
        ("POST", "kit-executions") if rest.len() == 3 && seg(2) == "finish" => {
            let id = seg(1);
            Ok(ApiResponse::ok(&library::finish_execution(
                conn, meta, id, ACTOR,
            )?))
        }
        ("POST", "kit-executions") if rest.len() == 1 => {
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::json(
                201,
                &library::start_execution(conn, meta, &payload, ACTOR)?,
            ))
        }
        ("PUT", "kit-executions") if rest.len() == 2 => {
            let id = seg(1);
            let payload = parse_json_body(body)?;
            Ok(ApiResponse::ok(&library::update_execution(
                conn, meta, id, &payload, ACTOR,
            )?))
        }
        ("POST", "kit-executions") if rest.len() >= 5 && seg(2) == "items" => {
            let exec_id = seg(1);
            let item_id = seg(3);
            let payload = parse_json_body(body)?;
            match seg(4) {
                "complete" => Ok(ApiResponse::ok(&library::complete_execution_item(
                    conn, meta, exec_id, item_id, &payload, ACTOR,
                )?)),
                "reopen" => Ok(ApiResponse::ok(&library::reopen_execution_item(
                    conn, meta, exec_id, item_id, ACTOR,
                )?)),
                "form" => Ok(ApiResponse::ok(&library::answer_execution_form(
                    conn, meta, exec_id, item_id, &payload, ACTOR,
                )?)),
                "checks" => {
                    let check_id = seg(5);
                    if check_id.is_empty() {
                        return Err(AppError::bad_request(
                            "Identificador do subitem do checklist ausente.",
                        ));
                    }
                    Ok(ApiResponse::ok(&library::toggle_execution_check(
                        conn, meta, exec_id, item_id, check_id, &payload, ACTOR,
                    )?))
                }
                _ => Err(AppError::not_found("Ação de item não encontrada.")),
            }
        }
        // ---------------------------------------------------------------- licença (serial textual) / updates
        ("GET", "license") if seg(1) == "status" => {
            drop(guard);
            Ok(ApiResponse::ok(&license::license_status_in(
                &state.data_dir,
            )))
        }
        ("GET", "license") if seg(1) == "device" => {
            drop(guard);
            let fp = crate::fingerprint::current_fingerprint();
            Ok(ApiResponse::ok(&match fp {
                Ok(f) => json!({
                    "ok": true,
                    "device_code": f.fingerprint,
                    "device_fingerprint": f.fingerprint,
                    "fingerprint_algorithm": f.algorithm,
                    "platform": f.platform,
                    "warnings": f.warnings,
                }),
                Err(e) => json!({"ok": false, "error": e, "device_code": Value::Null}),
            }))
        }
        ("GET", "license") if seg(1) == "keyring" => {
            drop(guard);
            Ok(ApiResponse::ok(&license::keyring_info()))
        }
        ("POST", "license") if seg(1) == "activate-serial" => {
            let p = parse_json_body(body)?;
            let serial_text = p.get("serial").and_then(|v| v.as_str()).unwrap_or("");
            drop(guard);
            match license::activate_serial_in(&state.data_dir, serial_text) {
                Ok(st) => Ok(ApiResponse::ok(&st)),
                Err(e) => Err(e),
            }
        }
        ("GET", "updates") if seg(1) == "status" => Ok(ApiResponse::ok(&updater::status_json())),
        ("POST", "updates") if seg(1) == "verify" => {
            let p = obj_body(body)?;
            let manifest = p.get("manifest").cloned().unwrap_or(Value::Null);
            let artifact = p.get("artifact_sha256").and_then(|v| v.as_str());
            Ok(ApiResponse::ok(&updater::verify_json(&manifest, artifact)))
        }
        // ---------------------------------------------------------------- backups / export / audit
        ("GET", "backups") => {
            if rest.len() >= 3 && seg(2) == "download" {
                let id = seg(1);
                let path = backup::backup_path(&state.data_dir, id)?;
                let bytes = std::fs::read(&path)
                    .map_err(|_| AppError::not_found(format!("Backup '{id}' não encontrado.")))?;
                let stem = id.strip_suffix(".zip").unwrap_or(id);
                return Ok(
                    ApiResponse::bytes("application/zip", bytes).attachment(&format!("{stem}.zip"))
                );
            }
            Ok(ApiResponse::ok(&backup::list_backups(&state.data_dir)?))
        }
        ("POST", "backups") if rest.len() == 3 && seg(2) == "verify" => {
            let id = seg(1);
            Ok(ApiResponse::ok(&backup::verify_backup(
                &state.data_dir,
                id,
            )?))
        }
        ("POST", "backups") if rest.len() == 3 && seg(2) == "restore" => {
            let id = seg(1);
            let p = obj_body(body)?;
            let confirm = p.get("confirm").and_then(|v| v.as_bool()).unwrap_or(false);
            let res = backup::restore_backup(conn, &state.db_path, &state.data_dir, id, confirm)?;
            Ok(ApiResponse::ok(&res))
        }
        ("POST", "backups") if rest.len() == 1 => {
            let p = obj_body(body)?;
            let label = p.get("label").and_then(|v| v.as_str());
            let res = backup::create_backup(conn, &state.data_dir, label)?;
            Ok(ApiResponse::json(201, &res))
        }
        // ---------------------------------------------------------------- planilha completa (exportar/importar)
        ("GET", "workbook") if seg(1) == "info" => {
            Ok(ApiResponse::ok(&workbook::export_capabilities(meta)))
        }
        ("POST", "export") if seg(1) == "workbook" => {
            let st = license::license_status_in(&state.data_dir);
            if st.get("valid").and_then(|v| v.as_bool()) != Some(true) {
                return Err(AppError::new(
                    403,
                    "Licença ativa obrigatória para exportar a planilha completa. Ative o Korvetlia Suite em 'Ativar licença'.",
                )
                .with_details(json!({"code": "LICENSE_REQUIRED", "license_state": st.get("state")})));
            }
            let p = parse_json_body(body)?;
            let format = workbook::ExportFormat::parse(
                p.get("format").and_then(|v| v.as_str()).unwrap_or("xlsx"),
            )?;
            let mode = workbook::DataMode::parse(
                p.get("data_mode")
                    .and_then(|v| v.as_str())
                    .unwrap_or("with_data"),
            )?;
            let bytes = match format {
                workbook::ExportFormat::Xlsx => workbook::export_xlsx(conn, meta, mode)?,
                workbook::ExportFormat::Ods => workbook::export_ods(conn, meta, mode)?,
            };
            crate::db::audit(
                conn,
                ACTOR,
                "exportar_planilha_completa",
                Some("workbook"),
                None,
                Some(&format!(
                    "format={} mode={:?} bytes={}",
                    format.extension(),
                    mode,
                    bytes.len()
                )),
            );
            let ctype = match format {
                workbook::ExportFormat::Xlsx => {
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                }
                workbook::ExportFormat::Ods => "application/vnd.oasis.opendocument.spreadsheet",
            };
            Ok(ApiResponse::bytes(ctype, bytes)
                .attachment(&format!("KORVETLIA-SUITE.{}", format.extension())))
        }
        ("POST", "workbook") if seg(1) == "import" && seg(2) == "preview" => {
            let st = license::license_status_in(&state.data_dir);
            if st.get("valid").and_then(|v| v.as_bool()) != Some(true) {
                return Err(AppError::new(
                    403,
                    "Licença ativa obrigatória para importar alterações da planilha.",
                )
                .with_details(json!({"code": "LICENSE_REQUIRED"})));
            }
            let p = parse_json_body(body)?;
            let file_b64 = p.get("file_base64").and_then(|v| v.as_str()).unwrap_or("");
            let bytes = decode_b64(file_b64)?;
            let report = workbook::preview_import(conn, meta, &bytes)?;
            Ok(ApiResponse::ok(&report))
        }
        ("POST", "workbook") if seg(1) == "import" && seg(2) == "apply" => {
            let st = license::license_status_in(&state.data_dir);
            if st.get("valid").and_then(|v| v.as_bool()) != Some(true) {
                return Err(AppError::new(
                    403,
                    "Licença ativa obrigatória para importar alterações da planilha.",
                )
                .with_details(json!({"code": "LICENSE_REQUIRED"})));
            }
            let p = parse_json_body(body)?;
            let file_b64 = p.get("file_base64").and_then(|v| v.as_str()).unwrap_or("");
            let confirm = p.get("confirm").and_then(|v| v.as_bool()).unwrap_or(false);
            let bytes = decode_b64(file_b64)?;
            let report = workbook::apply_import(conn, meta, &state.data_dir, &bytes, confirm)?;
            crate::db::audit(
                conn,
                ACTOR,
                "importar_planilha_completa",
                Some("workbook"),
                None,
                Some("confirm=true"),
            );
            Ok(ApiResponse::ok(&report))
        }
        ("GET", "export") if seg(1) == "all" => {
            let all = interchange::export_all(conn, meta)?;
            let filename = format!(
                "korvetlia-export-{}.json",
                chrono::Local::now().format("%Y%m%d-%H%M%S")
            );
            Ok(ApiResponse::bytes(
                "application/json; charset=utf-8",
                serde_json::to_vec_pretty(&all)?,
            )
            .attachment(&filename))
        }
        ("GET", "audit") => {
            let limit = qget(query, "limit")
                .and_then(|s| s.parse::<i64>().ok())
                .unwrap_or(100)
                .clamp(1, 500);
            let rows = entities::query_maps(conn, &format!("SELECT id, ts, ator, acao, entidade, registro_id, detalhes FROM audit_log ORDER BY id DESC LIMIT {limit}"), &[])?;
            Ok(ApiResponse::ok(
                &json!({"items": rows, "total": rows.len()}),
            ))
        }
        _ => Err(AppError::not_found(format!(
            "Rota não encontrada: {method} {path}"
        ))),
    }
}

fn decode_b64(s: &str) -> AppResult<Vec<u8>> {
    use base64::Engine;
    let t = s.trim();
    let b64 = t.split_once("base64,").map(|(_, r)| r).unwrap_or(t);
    base64::engine::general_purpose::STANDARD
        .decode(b64.trim())
        .map_err(|e| AppError::bad_request(format!("Arquivo em base64 inválido: {e}")))
}

fn send_response(request: Request, resp: ApiResponse, head_only: bool) {
    let mut headers: Vec<Header> = Vec::new();
    if let Ok(h) = Header::from_bytes(&b"Content-Type"[..], resp.content_type.as_bytes()) {
        headers.push(h);
    }
    let base_headers: [(&str, &str); 5] = [
        ("Content-Security-Policy", CSP),
        ("X-Content-Type-Options", "nosniff"),
        ("Referrer-Policy", "no-referrer"),
        ("X-Frame-Options", "DENY"),
        (
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=()",
        ),
    ];
    for (k, v) in base_headers {
        if let Ok(h) = Header::from_bytes(k.as_bytes(), v.as_bytes()) {
            headers.push(h);
        }
    }
    for (k, v) in &resp.headers {
        if let Ok(h) = Header::from_bytes(k.as_bytes(), v.as_bytes()) {
            headers.push(h);
        }
    }
    let data: Vec<u8> = if head_only && resp.body.len() > 64 {
        Vec::new()
    } else {
        resp.body
    };
    let mut out = Response::from_data(data).with_status_code(resp.status);
    for h in headers {
        out.add_header(h);
    }
    let _ = request.respond(out);
}

/// Loop principal do servidor local. Bloqueia até o processo ser encerrado.
pub fn run_server(state: Arc<AppState>, addr: &str) -> AppResult<()> {
    let server = Server::http(addr)
        .map_err(|e| AppError::internal(format!("Não foi possível abrir {addr}: {e}")))?;
    for request in server.incoming_requests() {
        let state = Arc::clone(&state);
        std::thread::spawn(move || {
            let head_only = request.method().as_str().eq_ignore_ascii_case("HEAD");
            let method = request.method().as_str().to_uppercase();
            let url = request.url().to_string();
            let (path, query_str) = url.split_once('?').unwrap_or((url.as_str(), ""));
            let query = parse_query(query_str);
            let resp = if path == "/api" || path.starts_with("/api/") {
                let limit = if path.ends_with("/import") || path.starts_with("/api/workbook/import")
                {
                    IMPORT_BODY_LIMIT
                } else {
                    JSON_BODY_LIMIT
                };
                if matches!(method.as_str(), "POST" | "PUT" | "PATCH") {
                    // Lê o corpo antes de rotear (o Request é consumido apenas no respond).
                    let mut request = request;
                    let body = match read_body(&mut request, limit) {
                        Ok(b) => b,
                        Err(e) => {
                            send_response(request, ApiResponse::err(e), false);
                            return;
                        }
                    };
                    let res = route(&state, &method, path, &query, &body)
                        .unwrap_or_else(ApiResponse::err);
                    send_response(request, res, head_only);
                    return;
                }
                route(&state, &method, path, &query, &[]).unwrap_or_else(ApiResponse::err)
            } else {
                serve_static(&method, path)
            };
            send_response(request, resp, head_only);
        });
    }
    Ok(())
}

#[allow(dead_code)]
pub fn default_timeout() -> Duration {
    Duration::from_secs(30)
}
