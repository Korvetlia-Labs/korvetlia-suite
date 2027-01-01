//! Servidor HTTP local (127.0.0.1): API JSON + UI React embutida.
//! Sem CORS permissivo, sem shell, com limite de corpo e cabeçalhos de segurança.

use crate::db::{self, APP_VERSION, PRODUCT_ID, PRODUCT_NAME};
use crate::entities::{self, ref_date_from_param, RESERVED_PARAMS};
use crate::error::{AppError, AppResult};
use crate::meta::Meta;
use crate::static_assets;
use crate::{backup, calc, domain, interchange, library, license, reports, updater, workbook};
use rusqlite::Connection;
use serde_json::{json, Map, Value};
use std::collections::VecDeque;
use std::io::Read;
use std::path::PathBuf;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use tiny_http::{Header, Request, Response, Server};

pub const CSP: &str = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'";
const ACTOR: &str = "local";
const JSON_BODY_LIMIT: usize = 2 * 1024 * 1024;
const IMPORT_BODY_LIMIT: usize = 32 * 1024 * 1024;
/// Limite padrão da API local: 300 requisições a cada 10 s (rajada controlada).
/// Suficiente para a UI/smoke locally e bloqueia loops abusivos com 429.
const DEFAULT_RATE_LIMIT: usize = 300;
const DEFAULT_RATE_WINDOW: Duration = Duration::from_secs(10);

/// Limitador de taxa em janela deslizante para a API local (single-user).
pub struct RateLimiter {
    max_requests: usize,
    window: Duration,
    hits: Mutex<VecDeque<Instant>>,
}

impl RateLimiter {
    pub fn new(max_requests: usize, window: Duration) -> Self {
        RateLimiter {
            max_requests: max_requests.max(1),
            window,
            hits: Mutex::new(VecDeque::new()),
        }
    }

    pub fn default_local() -> Self {
        Self::new(DEFAULT_RATE_LIMIT, DEFAULT_RATE_WINDOW)
    }

    /// Registra uma requisição. Em caso de excesso retorna `Retry-After` em segundos (>= 1).
    pub fn check(&self) -> Result<(), u64> {
        let now = Instant::now();
        let mut hits = self.hits.lock().unwrap_or_else(|p| p.into_inner());
        while let Some(front) = hits.front() {
            if now.duration_since(*front) >= self.window {
                hits.pop_front();
            } else {
                break;
            }
        }
        if hits.len() >= self.max_requests {
            let oldest = hits.front().copied().unwrap_or(now);
            let remaining = self.window.saturating_sub(now.duration_since(oldest));
            let secs = remaining.as_secs_f64().ceil().max(1.0) as u64;
            return Err(secs);
        }
        hits.push_back(now);
        Ok(())
    }
}

pub struct AppState {
    pub meta: Meta,
    pub db: Mutex<Connection>,
    pub db_path: PathBuf,
    pub data_dir: PathBuf,
    pub started_at: String,
    pub port: u16,
    /// Token de sessão local gerado por processo; obrigatório em /api (exceto /health),
    /// aceito por header X-Korvetlia-Token ou cookie HttpOnly SameSite=Strict.
    pub api_token: String,
    /// Proteção contra rajadas/loops na API local.
    pub rate_limiter: RateLimiter,
}

pub fn generate_token() -> String {
    let mut buf = [0u8; 32];
    if getrandom::getrandom(&mut buf).is_err() {
        // Fallback improvável: mistura tempo/pid/endereço e aplica SHA-256.
        use sha2::{Digest, Sha256};
        let mut h = Sha256::new();
        let now = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);
        h.update(now.to_le_bytes());
        h.update(std::process::id().to_le_bytes());
        h.update((&buf as *const _ as usize).to_le_bytes());
        let out = h.finalize();
        buf.copy_from_slice(&out[..32]);
    }
    buf.iter().map(|b| format!("{b:02x}")).collect()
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

fn serve_static(method: &str, path: &str, token: &str) -> ApiResponse {
    if method != "GET" && method != "HEAD" {
        return ApiResponse::json(405, &json!({"error": "Método não permitido."}));
    }
    match static_assets::resolve(path) {
        Some((bytes, mime, immutable)) => {
            if mime.starts_with("text/html") {
                let html = String::from_utf8_lossy(bytes);
                let meta = format!("<meta name=\"korvetlia-token\" content=\"{token}\">");
                let injected = html.replacen("</head>", &format!("{meta}\n</head>"), 1);
                return ApiResponse {
                    status: 200,
                    content_type: mime.to_string(),
                    headers: vec![
                        ("Cache-Control".to_string(), "no-store".to_string()),
                        (
                            "Set-Cookie".to_string(),
                            format!("kv_session={token}; HttpOnly; SameSite=Strict; Path=/"),
                        ),
                    ],
                    body: injected.into_bytes(),
                };
            }
            ApiResponse {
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
            }
        }
        None => ApiResponse {
            status: 404,
            content_type: "text/plain; charset=utf-8".to_string(),
            headers: vec![("Cache-Control".to_string(), "no-store".to_string())],
            body: b"Recurso nao encontrado".to_vec(),
        },
    }
}

fn header_value<'a>(headers: &'a [(String, String)], name: &str) -> Option<&'a str> {
    headers
        .iter()
        .find(|(k, _)| k.eq_ignore_ascii_case(name))
        .map(|(_, v)| v.as_str())
}

fn host_is_local(host: &str) -> bool {
    let h = host.trim().trim_end_matches('.').to_ascii_lowercase();
    let name = if h.starts_with('[') {
        h.split(']')
            .next()
            .map(|s| format!("{s}]"))
            .unwrap_or_default()
    } else {
        h.split(':').next().unwrap_or("").to_string()
    };
    matches!(name.as_str(), "127.0.0.1" | "localhost" | "[::1]" | "::1")
}

fn origin_is_local(origin: &str) -> bool {
    let o = origin.trim().to_ascii_lowercase();
    o == "http://127.0.0.1"
        || o.starts_with("http://127.0.0.1:")
        || o == "http://localhost"
        || o.starts_with("http://localhost:")
        || o == "http://[::1]"
        || o.starts_with("http://[::1]:")
}

/// Validação de fronteira HTTP: bloqueia Host/Origin não locais (DNS rebinding/CSRF)
/// e exige token de sessão em /api (exceto /api/health).
pub fn validate_request(
    path: &str,
    headers: &[(String, String)],
    token: &str,
) -> Result<(), ApiResponse> {
    if let Some(host) = header_value(headers, "host") {
        if !host_is_local(host) {
            return Err(ApiResponse::json(
                403,
                &json!({"error": "Host não permitido: acesso restrito a 127.0.0.1/localhost."}),
            ));
        }
    }
    if let Some(origin) = header_value(headers, "origin") {
        if !origin_is_local(origin) {
            return Err(ApiResponse::json(
                403,
                &json!({"error": "Origem não permitida para a API local."}),
            ));
        }
    }
    if path == "/api" || path.starts_with("/api/") {
        if path == "/api/health" {
            return Ok(());
        }
        let by_header = header_value(headers, "x-korvetlia-token") == Some(token);
        let by_cookie = header_value(headers, "cookie")
            .map(|c| {
                c.split(';')
                    .any(|p| p.trim().strip_prefix("kv_session=") == Some(token))
            })
            .unwrap_or(false);
        if !by_header && !by_cookie {
            return Err(ApiResponse::json(
                401,
                &json!({"error": "Autenticação local obrigatória: token de sessão ausente ou inválido."}),
            ));
        }
    }
    Ok(())
}

// ------------------------------------------------------------------ routing

/// Efeitos automáticos idempotentes ao criar/atualizar pedidos, itens e compras
/// via API/UI: parcelas em finance_titles e movimentos de estoque.
fn apply_entity_side_effects(
    conn: &Connection,
    entity: &str,
    rec: &Map<String, Value>,
) -> AppResult<()> {
    match entity {
        "orders" => {
            if let Some(id) = rec.get("id").and_then(|v| v.as_str()) {
                domain::sync_order_effects(conn, id, ACTOR)?;
            }
        }
        "order_items" => {
            if let Some(pid) = rec.get("id_pedido").and_then(|v| v.as_str()) {
                domain::sync_order_effects(conn, pid, ACTOR)?;
            }
        }
        "purchases" => {
            if let Some(id) = rec.get("id").and_then(|v| v.as_str()) {
                domain::sync_purchase_effects(conn, id, ACTOR)?;
            }
        }
        "stock_counts" => {
            if let Some(id) = rec.get("id").and_then(|v| v.as_str()) {
                domain::sync_stock_count_effect(conn, id, ACTOR)?;
            }
        }
        "production_orders" => {
            if let Some(id) = rec.get("id").and_then(|v| v.as_str()) {
                domain::sync_production_effects(conn, id, ACTOR)?;
            }
        }
        "production_consumptions" => {
            if let Some(oid) = rec.get("id_ordem").and_then(|v| v.as_str()) {
                domain::sync_production_effects(conn, oid, ACTOR)?;
            }
        }
        _ => {}
    }
    Ok(())
}

/// Limpa efeitos automáticos após excluir um registro (ou reconcilia o pai).
fn cleanup_entity_side_effects(
    conn: &Connection,
    entity: &str,
    id: &str,
    old: Option<&Map<String, Value>>,
) -> AppResult<()> {
    match entity {
        "orders" => {
            domain::clear_order_effects(conn, id, ACTOR)?;
        }
        "order_items" => {
            if let Some(pid) = old
                .and_then(|r| r.get("id_pedido"))
                .and_then(|v| v.as_str())
            {
                domain::sync_order_effects(conn, pid, ACTOR)?;
            }
        }
        "purchases" => {
            domain::clear_purchase_effects(conn, id, ACTOR)?;
        }
        "stock_counts" => {
            domain::clear_stock_count_effect(conn, id, ACTOR)?;
        }
        "production_orders" => {
            domain::clear_production_effects(conn, id, ACTOR)?;
        }
        "production_consumptions" => {
            if let Some(oid) = old.and_then(|r| r.get("id_ordem")).and_then(|v| v.as_str()) {
                domain::sync_production_effects(conn, oid, ACTOR)?;
            }
        }
        _ => {}
    }
    Ok(())
}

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
            apply_entity_side_effects(conn, entity, &rec)?;
            Ok(ApiResponse::json(201, &Value::Object(rec)))
        }
        ("PUT", "entities") if rest.len() == 3 => {
            let entity = seg(1);
            let id = seg(2);
            let payload = parse_json_body(body)?;
            let ref_date = ref_date_from_param(qget(query, "date"))?;
            let old = entities::get_raw_entity(conn, meta, entity, id)?;
            let rec = entities::update_entity(conn, meta, entity, id, &payload, ACTOR, ref_date)?;
            apply_entity_side_effects(conn, entity, &rec)?;
            // Se o item mudou de pai, reconcilia também o pai anterior.
            if matches!(entity, "order_items" | "production_consumptions") {
                if let Some(prev) = old.as_ref() {
                    let same_parent = match entity {
                        "order_items" => prev.get("id_pedido") == rec.get("id_pedido"),
                        _ => prev.get("id_ordem") == rec.get("id_ordem"),
                    };
                    if !same_parent {
                        apply_entity_side_effects(conn, entity, prev)?;
                    }
                }
            }
            Ok(ApiResponse::ok(&Value::Object(rec)))
        }
        ("DELETE", "entities") if rest.len() == 3 => {
            let entity = seg(1);
            let id = seg(2);
            let old = entities::get_raw_entity(conn, meta, entity, id)?;
            entities::delete_entity(conn, meta, entity, id, ACTOR)?;
            cleanup_entity_side_effects(conn, entity, id, old.as_ref())?;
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
            let fp = crate::fingerprint::current_fingerprint_in(Some(&state.data_dir));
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
        ("GET", "license") if seg(1) == "installation" => {
            drop(guard);
            Ok(ApiResponse::ok(&license::installation_info_in(
                &state.data_dir,
            )))
        }
        ("POST", "license") if seg(1) == "request" => {
            let p = parse_json_body(body)?;
            let serial_text = p.get("serial").and_then(|v| v.as_str()).unwrap_or("");
            drop(guard);
            Ok(ApiResponse::ok(&license::create_request_in(
                &state.data_dir,
                serial_text,
            )?))
        }
        ("POST", "license") if seg(1) == "preview-kva" => {
            let p = parse_json_body(body)?;
            let kva_text = p
                .get("kva")
                .and_then(|v| v.as_str())
                .or_else(|| p.get("content").and_then(|v| v.as_str()))
                .unwrap_or("");
            drop(guard);
            Ok(ApiResponse::ok(&license::preview_kva_in(
                &state.data_dir,
                kva_text,
            )?))
        }
        ("POST", "license") if seg(1) == "activate-kva" => {
            let p = parse_json_body(body)?;
            let kva_text = p
                .get("kva")
                .and_then(|v| v.as_str())
                .or_else(|| p.get("content").and_then(|v| v.as_str()))
                .unwrap_or("");
            drop(guard);
            Ok(ApiResponse::ok(&license::activate_kva_in(
                &state.data_dir,
                kva_text,
            )?))
        }
        ("POST", "license") if seg(1) == "import-revocation-list" => {
            let p = parse_json_body(body)?;
            let text = p
                .get("content")
                .and_then(|v| v.as_str())
                .or_else(|| p.get("krl").and_then(|v| v.as_str()))
                .unwrap_or("");
            drop(guard);
            Ok(ApiResponse::ok(&license::import_revocation_list_in(
                &state.data_dir,
                text,
            )?))
        }
        ("POST", "license") if seg(1) == "activate-serial" => {
            drop(guard);
            Err(AppError::validation(
                "Ativação direta por serial KVS1 foi removida na versão 0.5.0. Informe um serial comercial KVS2 em /api/license/request para gerar a solicitação KVR e depois importe a autorização KVA individual em /api/license/activate-kva.",
            )
            .with_details(json!({"code": "LEGACY_FLOW_REMOVED"})))
        }
        ("GET", "updates") if seg(1) == "status" => Ok(ApiResponse::ok(&updater::status_json())),
        ("GET", "updates") if seg(1) == "history" => {
            Ok(ApiResponse::ok(&updater::history_in(&state.data_dir)?))
        }
        ("POST", "updates") if seg(1) == "check" => {
            Ok(ApiResponse::ok(&updater::check_remote_in(&state.data_dir)?))
        }
        ("POST", "updates") if seg(1) == "download" => {
            let p = obj_body(body)?;
            let manifest = p.get("manifest");
            Ok(ApiResponse::ok(&updater::download_update_in(
                &state.data_dir,
                manifest,
            )?))
        }
        ("POST", "updates") if seg(1) == "apply" => {
            let p = obj_body(body)?;
            let confirm = p.get("confirm").and_then(|v| v.as_bool()).unwrap_or(false);
            let version = p.get("version").and_then(|v| v.as_str());
            Ok(ApiResponse::ok(&updater::apply_update_in(
                conn,
                &state.data_dir,
                confirm,
                version,
            )?))
        }
        ("POST", "updates") if seg(1) == "rollback" => {
            let p = obj_body(body)?;
            let confirm = p.get("confirm").and_then(|v| v.as_bool()).unwrap_or(false);
            Ok(ApiResponse::ok(&updater::rollback_update_in(
                conn,
                &state.db_path,
                &state.data_dir,
                confirm,
            )?))
        }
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
            let p = obj_body(body)?;
            let password = p.get("password").and_then(|v| v.as_str());
            Ok(ApiResponse::ok(&backup::verify_backup_with_password(
                &state.data_dir,
                id,
                password,
            )?))
        }
        ("POST", "backups") if rest.len() == 3 && seg(2) == "restore" => {
            let id = seg(1);
            let p = obj_body(body)?;
            let confirm = p.get("confirm").and_then(|v| v.as_bool()).unwrap_or(false);
            let password = p.get("password").and_then(|v| v.as_str());
            let res = backup::restore_backup_with_password(
                conn,
                &state.db_path,
                &state.data_dir,
                id,
                confirm,
                password,
            )?;
            Ok(ApiResponse::ok(&res))
        }
        ("POST", "backups") if rest.len() == 1 => {
            let p = obj_body(body)?;
            let label = p.get("label").and_then(|v| v.as_str());
            let password = p.get("password").and_then(|v| v.as_str());
            let res = backup::create_backup_with_password(conn, &state.data_dir, label, password)?;
            Ok(ApiResponse::json(201, &res))
        }
        // ---------------------------------------------------------------- relatórios, PDF e modelos CSV
        ("GET", "reports") if rest.len() == 1 => Ok(ApiResponse::ok(&reports::list_reports())),
        ("GET", "reports") if rest.len() == 2 => {
            let code = seg(1);
            let ref_date = ref_date_from_param(qget(query, "date"))?;
            let report = reports::build_report(conn, meta, code, ref_date)?;
            let format = qget(query, "format").unwrap_or("json").to_lowercase();
            match format.as_str() {
                "json" => Ok(ApiResponse::ok(&report)),
                "csv" => {
                    crate::db::audit(
                        conn,
                        ACTOR,
                        "exportar_relatorio",
                        Some("report"),
                        Some(code),
                        Some("format=csv"),
                    );
                    Ok(ApiResponse::bytes(
                        "text/csv; charset=utf-8",
                        reports::report_csv(&report).into_bytes(),
                    )
                    .attachment(&format!("relatorio-{code}.csv")))
                }
                "pdf" => {
                    crate::db::audit(
                        conn,
                        ACTOR,
                        "exportar_relatorio",
                        Some("report"),
                        Some(code),
                        Some("format=pdf"),
                    );
                    Ok(
                        ApiResponse::bytes("application/pdf", reports::report_pdf(&report)?)
                            .attachment(&format!("relatorio-{code}.pdf")),
                    )
                }
                _ => Err(AppError::bad_request(
                    "format inválido para relatório (use json, csv ou pdf).",
                )),
            }
        }
        ("GET", "models") if seg(1) == "csv" && rest.len() == 2 => {
            Ok(ApiResponse::ok(&reports::csv_models(meta)))
        }
        ("GET", "models") if seg(1) == "csv" && rest.len() == 3 => {
            let (filename, csv) = reports::csv_model(meta, seg(2))?;
            Ok(
                ApiResponse::bytes("text/csv; charset=utf-8", csv.into_bytes())
                    .attachment(&filename),
            )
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
                workbook::ExportFormat::Pdf => workbook::export_pdf(conn, meta, mode)?,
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
                workbook::ExportFormat::Pdf => "application/pdf",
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
    serve_loop(server, state);
    Ok(())
}

/// Sobe o servidor local em uma thread e retorna a porta efetivamente aberta
/// (útil para o shell Tauri e testes de integração HTTP).
pub fn spawn_server(
    state: Arc<AppState>,
    addr: &str,
) -> AppResult<(u16, std::thread::JoinHandle<()>)> {
    let server = Server::http(addr)
        .map_err(|e| AppError::internal(format!("Não foi possível abrir {addr}: {e}")))?;
    let port = server.server_addr().to_ip().map(|a| a.port()).unwrap_or(0);
    let handle = std::thread::spawn(move || serve_loop(server, state));
    Ok((port, handle))
}

fn serve_loop(server: Server, state: Arc<AppState>) {
    for request in server.incoming_requests() {
        let state = Arc::clone(&state);
        std::thread::spawn(move || {
            let head_only = request.method().as_str().eq_ignore_ascii_case("HEAD");
            let method = request.method().as_str().to_uppercase();
            let url = request.url().to_string();
            let (path, query_str) = url.split_once('?').unwrap_or((url.as_str(), ""));
            let query = parse_query(query_str);
            let headers_in: Vec<(String, String)> = request
                .headers()
                .iter()
                .map(|h| {
                    (
                        format!("{}", h.field).to_ascii_lowercase(),
                        h.value.as_str().to_string(),
                    )
                })
                .collect();
            if path == "/api" || path.starts_with("/api/") {
                if let Err(retry_after) = state.rate_limiter.check() {
                    let mut resp = ApiResponse::json(
                        429,
                        &json!({
                            "error": "Limite de requisições locais excedido. Aguarde e tente novamente.",
                            "retry_after_seconds": retry_after
                        }),
                    );
                    resp.headers
                        .push(("Retry-After".to_string(), retry_after.to_string()));
                    send_response(request, resp, head_only);
                    return;
                }
            }
            if let Err(resp) = validate_request(path, &headers_in, &state.api_token) {
                send_response(request, resp, head_only);
                return;
            }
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
                serve_static(&method, path, &state.api_token)
            };
            send_response(request, resp, head_only);
        });
    }
}

#[allow(dead_code)]
pub fn default_timeout() -> Duration {
    Duration::from_secs(30)
}

#[cfg(test)]
mod security_tests {
    use super::*;

    fn h(pairs: &[(&str, &str)]) -> Vec<(String, String)> {
        pairs
            .iter()
            .map(|(k, v)| (k.to_string(), v.to_string()))
            .collect()
    }

    #[test]
    fn validates_local_host_origin_and_session_token() {
        let token = "abc123";
        assert!(validate_request(
            "/api/meta",
            &h(&[("host", "127.0.0.1:7878"), ("x-korvetlia-token", token)]),
            token
        )
        .is_ok());
        assert!(validate_request(
            "/api/meta",
            &h(&[
                ("host", "localhost:7878"),
                ("cookie", "a=1; kv_session=abc123; b=2")
            ]),
            token
        )
        .is_ok());
        assert!(validate_request("/api/health", &h(&[("host", "127.0.0.1")]), token).is_ok());
        assert_eq!(
            validate_request("/api/meta", &h(&[("host", "127.0.0.1")]), token)
                .err()
                .unwrap()
                .status,
            401
        );
        assert_eq!(
            validate_request(
                "/api/meta",
                &h(&[("host", "evil.example"), ("x-korvetlia-token", token)]),
                token
            )
            .err()
            .unwrap()
            .status,
            403
        );
        assert_eq!(
            validate_request(
                "/api/meta",
                &h(&[
                    ("host", "127.0.0.1"),
                    ("origin", "https://evil.example"),
                    ("x-korvetlia-token", token)
                ]),
                token
            )
            .err()
            .unwrap()
            .status,
            403
        );
        assert!(validate_request(
            "/api/meta",
            &h(&[
                ("host", "127.0.0.1"),
                ("origin", "http://127.0.0.1:7878"),
                ("x-korvetlia-token", token)
            ]),
            token
        )
        .is_ok());
        assert_eq!(
            validate_request(
                "/api/meta",
                &h(&[("host", "127.0.0.1"), ("x-korvetlia-token", "wrong")]),
                token
            )
            .err()
            .unwrap()
            .status,
            401
        );
    }

    #[test]
    fn static_index_injects_token_and_cookie() {
        let resp = serve_static("GET", "/", "tok123");
        assert_eq!(resp.status, 200);
        let body = String::from_utf8_lossy(&resp.body);
        assert!(body.contains("name=\"korvetlia-token\" content=\"tok123\""));
        assert!(resp.headers.iter().any(|(k, v)| k == "Set-Cookie"
            && v.contains("kv_session=tok123")
            && v.contains("HttpOnly")
            && v.contains("SameSite=Strict")));
    }

    #[test]
    fn rate_limiter_enforces_window_and_reports_retry_after() {
        let limiter = RateLimiter::new(3, Duration::from_secs(60));
        assert!(limiter.check().is_ok());
        assert!(limiter.check().is_ok());
        assert!(limiter.check().is_ok());
        let retry = limiter
            .check()
            .expect_err("4ª requisição deve exceder o limite");
        assert!((1..=60).contains(&retry), "Retry-After inesperado: {retry}");
    }
}
