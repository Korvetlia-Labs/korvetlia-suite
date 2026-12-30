//! Backup e restauração consistentes do SQLite (VACUUM INTO + ZIP + manifesto SHA-256).

use crate::db::{
    applied_migrations, audit, configure_connection, now_rfc3339, now_string, APP_VERSION,
    PRODUCT_ID,
};
use crate::error::{AppError, AppResult};
use crate::meta::Meta;
use argon2::{Algorithm, Argon2, Params, Version};
use base64::Engine as _;
use chacha20poly1305::aead::{Aead, KeyInit, Payload};
use chacha20poly1305::{XChaCha20Poly1305, XNonce};
use rusqlite::params;
use rusqlite::Connection;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::fs;
use std::io::{Cursor, Read, Write};
use std::path::{Path, PathBuf};
use zip::write::SimpleFileOptions;
use zip::{CompressionMethod, ZipArchive, ZipWriter};

const ENCRYPTION_AAD: &[u8] = b"korvetlia-backup-v1";
const ENCRYPTION_ALG: &str = "xchacha20poly1305";
const ENCRYPTION_KDF: &str = "argon2id";
const ENCRYPTION_M_COST_KIB: u32 = 19_456;
const ENCRYPTION_T_COST: u32 = 2;
const ENCRYPTION_P_COST: u32 = 1;

fn restrict_permissions(path: &Path, mode: u32) {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = std::fs::set_permissions(path, std::fs::Permissions::from_mode(mode));
    }
    #[cfg(not(unix))]
    let _ = (path, mode);
}

pub const BACKUP_FORMAT: &str = "korvetlia-backup";
pub const BACKUP_VERSION: u32 = 1;

const COUNT_TABLES: &[&str] = &[
    "clients",
    "leads",
    "orders",
    "order_items",
    "purchases",
    "stock_movements",
    "finance_titles",
    "settlements",
    "templates",
    "template_instances",
    "kits",
    "kit_executions",
    "documents",
];

pub fn sha256_hex(bytes: &[u8]) -> String {
    let mut hasher = Sha256::new();
    hasher.update(bytes);
    hex::encode(hasher.finalize())
}

fn backups_dir(data_dir: &Path) -> PathBuf {
    data_dir.join("backups")
}

fn valid_backup_id(id: &str) -> bool {
    !id.is_empty()
        && id.len() <= 128
        && id
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, '-' | '_' | '.'))
}

pub fn backup_path(data_dir: &Path, id: &str) -> AppResult<PathBuf> {
    if !valid_backup_id(id) {
        return Err(AppError::bad_request("Identificador de backup inválido."));
    }
    let stem = id.strip_suffix(".zip").unwrap_or(id);
    Ok(backups_dir(data_dir).join(format!("{stem}.zip")))
}

fn derive_key(
    password: &str,
    salt: &[u8],
    m_cost: u32,
    t_cost: u32,
    p_cost: u32,
) -> Result<[u8; 32], String> {
    let params = Params::new(m_cost, t_cost, p_cost, Some(32))
        .map_err(|e| format!("parâmetros de criptografia inválidos: {e}"))?;
    let argon = Argon2::new(Algorithm::Argon2id, Version::V0x13, params);
    let mut key = [0u8; 32];
    argon
        .hash_password_into(password.as_bytes(), salt, &mut key)
        .map_err(|e| format!("falha ao derivar chave do backup: {e}"))?;
    Ok(key)
}

fn encrypt_db(db_bytes: &[u8], password: &str) -> Result<(Vec<u8>, Value), String> {
    let mut salt = [0u8; 16];
    let mut nonce = [0u8; 24];
    getrandom::getrandom(&mut salt).map_err(|e| format!("falha ao gerar salt: {e}"))?;
    getrandom::getrandom(&mut nonce).map_err(|e| format!("falha ao gerar nonce: {e}"))?;
    let key = derive_key(
        password,
        &salt,
        ENCRYPTION_M_COST_KIB,
        ENCRYPTION_T_COST,
        ENCRYPTION_P_COST,
    )?;
    let cipher = XChaCha20Poly1305::new_from_slice(&key)
        .map_err(|_| "falha ao inicializar cifra do backup".to_string())?;
    let ciphertext = cipher
        .encrypt(
            XNonce::from_slice(&nonce),
            Payload {
                msg: db_bytes,
                aad: ENCRYPTION_AAD,
            },
        )
        .map_err(|_| "falha ao criptografar backup".to_string())?;
    let b64 = base64::engine::general_purpose::STANDARD;
    let meta = json!({
        "alg": ENCRYPTION_ALG,
        "kdf": ENCRYPTION_KDF,
        "salt_b64": b64.encode(salt),
        "nonce_b64": b64.encode(nonce),
        "m_cost_kib": ENCRYPTION_M_COST_KIB,
        "t_cost": ENCRYPTION_T_COST,
        "p_cost": ENCRYPTION_P_COST,
    });
    Ok((ciphertext, meta))
}

fn validate_encryption_metadata(manifest: &Value) -> Result<(), String> {
    let enc = manifest
        .get("encryption")
        .ok_or_else(|| "metadados de criptografia ausentes".to_string())?;
    if enc.get("alg").and_then(|v| v.as_str()) != Some(ENCRYPTION_ALG)
        || enc.get("kdf").and_then(|v| v.as_str()) != Some(ENCRYPTION_KDF)
    {
        return Err("algoritmo de criptografia não suportado".to_string());
    }
    let b64 = base64::engine::general_purpose::STANDARD;
    let salt = b64
        .decode(enc.get("salt_b64").and_then(|v| v.as_str()).unwrap_or(""))
        .map_err(|_| "salt de criptografia inválido".to_string())?;
    let nonce = b64
        .decode(enc.get("nonce_b64").and_then(|v| v.as_str()).unwrap_or(""))
        .map_err(|_| "nonce de criptografia inválido".to_string())?;
    if salt.len() != 16 || nonce.len() != 24 {
        return Err("parâmetros de criptografia inválidos".to_string());
    }
    Ok(())
}

fn decrypt_db(manifest: &Value, ciphertext: &[u8], password: &str) -> Result<Vec<u8>, String> {
    validate_encryption_metadata(manifest)?;
    let enc = &manifest["encryption"];
    let b64 = base64::engine::general_purpose::STANDARD;
    let salt = b64
        .decode(enc["salt_b64"].as_str().unwrap_or(""))
        .map_err(|_| "salt de criptografia inválido".to_string())?;
    let nonce = b64
        .decode(enc["nonce_b64"].as_str().unwrap_or(""))
        .map_err(|_| "nonce de criptografia inválido".to_string())?;
    let m_cost = enc
        .get("m_cost_kib")
        .and_then(|v| v.as_u64())
        .unwrap_or(ENCRYPTION_M_COST_KIB as u64) as u32;
    let t_cost = enc
        .get("t_cost")
        .and_then(|v| v.as_u64())
        .unwrap_or(ENCRYPTION_T_COST as u64) as u32;
    let p_cost = enc
        .get("p_cost")
        .and_then(|v| v.as_u64())
        .unwrap_or(ENCRYPTION_P_COST as u64) as u32;
    let key = derive_key(password, &salt, m_cost, t_cost, p_cost)?;
    let cipher = XChaCha20Poly1305::new_from_slice(&key)
        .map_err(|_| "falha ao inicializar cifra do backup".to_string())?;
    let plaintext = cipher
        .decrypt(
            XNonce::from_slice(&nonce),
            Payload {
                msg: ciphertext,
                aad: ENCRYPTION_AAD,
            },
        )
        .map_err(|_| "senha incorreta ou backup criptografado adulterado".to_string())?;
    verify_manifest_and_bytes(manifest, &plaintext)?;
    Ok(plaintext)
}

fn build_backup_bytes(
    conn: &Connection,
    data_dir: &Path,
    label: Option<&str>,
    password: Option<&str>,
) -> AppResult<(Vec<u8>, Value)> {
    let dir = backups_dir(data_dir);
    fs::create_dir_all(&dir)
        .map_err(|e| AppError::internal(format!("Não foi possível criar pasta de backups: {e}")))?;
    restrict_permissions(&dir, 0o700);
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp = dir.join(format!(".kv-backup-{}-{}.db", std::process::id(), nanos));
    let tmp_s = tmp.to_string_lossy().to_string();
    let _ = fs::remove_file(&tmp);
    // VACUUM INTO gera um snapshot consistente (inclui dados ainda no WAL) em um único arquivo.
    conn.execute("VACUUM INTO ?1", params![tmp_s])?;
    restrict_permissions(&tmp, 0o600);
    let read_result = fs::read(&tmp);
    let _ = fs::remove_file(&tmp);
    let bytes = read_result
        .map_err(|e| AppError::internal(format!("Falha ao ler snapshot temporário: {e}")))?;
    let db_sha256 = sha256_hex(&bytes);

    let mut tables = serde_json::Map::new();
    for t in COUNT_TABLES {
        let n: i64 = conn.query_row(&format!("SELECT COUNT(*) FROM \"{t}\""), [], |r| r.get(0))?;
        tables.insert((*t).to_string(), json!(n));
    }
    let schema_version: i64 = conn.query_row(
        "SELECT COALESCE(MAX(version), 0) FROM schema_migrations",
        [],
        |r| r.get(0),
    )?;
    let mut manifest = json!({
        "format": BACKUP_FORMAT,
        "version": BACKUP_VERSION,
        "product_id": PRODUCT_ID,
        "app_version": APP_VERSION,
        "created_at": now_rfc3339(),
        "label": label,
        "db_file": "korvetlia.db",
        "db_sha256": db_sha256,
        "size_bytes": bytes.len(),
        "schema_version": schema_version,
        "tables": tables,
    });
    let (entry_name, payload) = match password.filter(|p| !p.trim().is_empty()) {
        Some(pw) => {
            let (cipher, enc_meta) = encrypt_db(&bytes, pw)
                .map_err(|e| AppError::internal(format!("Falha ao criptografar backup: {e}")))?;
            manifest["version"] = json!(2);
            manifest["db_file"] = json!("korvetlia.db.enc");
            manifest["encryption"] = enc_meta;
            ("korvetlia.db.enc", cipher)
        }
        None => ("korvetlia.db", bytes),
    };

    let mut cursor = Cursor::new(Vec::<u8>::new());
    {
        let mut zipw = ZipWriter::new(&mut cursor);
        let opts = SimpleFileOptions::default().compression_method(CompressionMethod::Deflated);
        zipw.start_file("manifest.json", opts)
            .map_err(|e| AppError::internal(format!("Falha ao criar ZIP: {e}")))?;
        zipw.write_all(serde_json::to_string_pretty(&manifest)?.as_bytes())
            .map_err(|e| AppError::internal(format!("Falha ao gravar manifesto: {e}")))?;
        zipw.start_file(entry_name, opts)
            .map_err(|e| AppError::internal(format!("Falha ao criar ZIP: {e}")))?;
        zipw.write_all(&payload)
            .map_err(|e| AppError::internal(format!("Falha ao gravar banco no ZIP: {e}")))?;
        zipw.finish()
            .map_err(|e| AppError::internal(format!("Falha ao finalizar ZIP: {e}")))?;
    }
    Ok((cursor.into_inner(), manifest))
}

pub fn create_backup(conn: &Connection, data_dir: &Path, label: Option<&str>) -> AppResult<Value> {
    create_backup_with_password(conn, data_dir, label, None)
}

pub fn create_backup_with_password(
    conn: &Connection,
    data_dir: &Path,
    label: Option<&str>,
    password: Option<&str>,
) -> AppResult<Value> {
    let dir = backups_dir(data_dir);
    fs::create_dir_all(&dir)
        .map_err(|e| AppError::internal(format!("Não foi possível criar pasta de backups: {e}")))?;
    restrict_permissions(&dir, 0o700);
    let (zip_bytes, manifest) = build_backup_bytes(conn, data_dir, label, password)?;
    let stamp = chrono::Local::now().format("%Y%m%d-%H%M%S").to_string();
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.subsec_millis())
        .unwrap_or(0);
    let mut id = format!("korvetlia-backup-{stamp}-{nanos:03}");
    let mut n = 1;
    while dir.join(format!("{id}.zip")).exists() {
        id = format!("korvetlia-backup-{stamp}-{nanos:03}-{n}");
        n += 1;
    }
    let final_path = dir.join(format!("{id}.zip"));
    let tmp_path = dir.join(format!(".{id}.tmp"));
    fs::write(&tmp_path, &zip_bytes)
        .map_err(|e| AppError::internal(format!("Falha ao gravar backup: {e}")))?;
    restrict_permissions(&tmp_path, 0o600);
    fs::rename(&tmp_path, &final_path)
        .map_err(|e| AppError::internal(format!("Falha ao finalizar backup: {e}")))?;
    audit(
        conn,
        "sistema",
        "criar_backup",
        Some("backups"),
        Some(&id),
        label,
    );
    Ok(json!({
        "id": id,
        "file": format!("{id}.zip"),
        "created": true,
        "encrypted": password.map(|p| !p.trim().is_empty()).unwrap_or(false),
        "manifest": manifest,
        "verified": true,
    }))
}

const BACKUP_MANIFEST_LIMIT: u64 = 1024 * 1024;
const BACKUP_DB_LIMIT: u64 = 1024 * 1024 * 1024;

fn read_backup_zip(path: &Path) -> Result<(Value, Vec<u8>), String> {
    let meta = fs::metadata(path).map_err(|e| format!("falha ao ler arquivo: {e}"))?;
    if meta.len() > BACKUP_DB_LIMIT + BACKUP_MANIFEST_LIMIT + 1024 * 1024 {
        return Err("backup excede o limite de tamanho permitido".to_string());
    }
    let data = fs::read(path).map_err(|e| format!("falha ao ler arquivo: {e}"))?;
    let mut archive =
        ZipArchive::new(Cursor::new(data)).map_err(|e| format!("ZIP inválido: {e}"))?;
    let mut manifest_str = String::new();
    {
        let mf = archive
            .by_name("manifest.json")
            .map_err(|_| "manifest.json ausente no backup".to_string())?;
        if mf.size() > BACKUP_MANIFEST_LIMIT {
            return Err(format!(
                "manifest.json excede o limite de {} bytes",
                BACKUP_MANIFEST_LIMIT
            ));
        }
        mf.take(BACKUP_MANIFEST_LIMIT + 1)
            .read_to_string(&mut manifest_str)
            .map_err(|e| format!("falha ao ler manifesto: {e}"))?;
        if manifest_str.len() as u64 > BACKUP_MANIFEST_LIMIT {
            return Err("manifest.json excede o limite permitido".to_string());
        }
    }
    let manifest: Value =
        serde_json::from_str(&manifest_str).map_err(|e| format!("manifesto inválido: {e}"))?;
    let entry = if manifest.get("encryption").is_some() {
        "korvetlia.db.enc"
    } else {
        "korvetlia.db"
    };
    let mut db_bytes = Vec::new();
    {
        let db = archive
            .by_name(entry)
            .map_err(|_| format!("{entry} ausente no backup"))?;
        if db.size() > BACKUP_DB_LIMIT {
            return Err(format!(
                "conteúdo do backup excede o limite de {} bytes",
                BACKUP_DB_LIMIT
            ));
        }
        db.take(BACKUP_DB_LIMIT + 1)
            .read_to_end(&mut db_bytes)
            .map_err(|e| format!("falha ao ler banco do backup: {e}"))?;
        if db_bytes.len() as u64 > BACKUP_DB_LIMIT {
            return Err("conteúdo do backup excede o limite permitido".to_string());
        }
    }
    Ok((manifest, db_bytes))
}

fn verify_manifest_and_bytes(manifest: &Value, db_bytes: &[u8]) -> Result<(), String> {
    if manifest.get("format").and_then(|v| v.as_str()) != Some(BACKUP_FORMAT) {
        return Err("formato de backup não reconhecido".to_string());
    }
    if manifest.get("product_id").and_then(|v| v.as_str()) != Some(PRODUCT_ID) {
        return Err("backup pertence a outro produto".to_string());
    }
    let expected = manifest
        .get("db_sha256")
        .and_then(|v| v.as_str())
        .unwrap_or("");
    let actual = sha256_hex(db_bytes);
    if expected != actual {
        return Err(format!(
            "SHA-256 divergente (manifesto {expected}, arquivo {actual})"
        ));
    }
    if let Some(size) = manifest.get("size_bytes").and_then(|v| v.as_u64()) {
        if size != db_bytes.len() as u64 {
            return Err("tamanho do banco divergente do manifesto".to_string());
        }
    }
    Ok(())
}

fn verify_backup_payload(
    manifest: &Value,
    payload: &[u8],
    encrypted: bool,
    password: Option<&str>,
) -> Result<(), String> {
    if !encrypted {
        return verify_manifest_and_bytes(manifest, payload);
    }
    validate_encryption_metadata(manifest)?;
    let Some(pw) = password.filter(|p| !p.trim().is_empty()) else {
        return Err("backup criptografado: informe a senha para verificar".to_string());
    };
    decrypt_db(manifest, payload, pw).map(|_| ())
}

pub fn verify_backup(data_dir: &Path, id: &str) -> AppResult<Value> {
    verify_backup_with_password(data_dir, id, None)
}

pub fn verify_backup_with_password(
    data_dir: &Path,
    id: &str,
    password: Option<&str>,
) -> AppResult<Value> {
    let path = backup_path(data_dir, id)?;
    if !path.exists() {
        return Err(AppError::not_found(format!(
            "Backup '{id}' não encontrado."
        )));
    }
    match read_backup_zip(&path) {
        Ok((manifest, payload)) => {
            let encrypted = manifest.get("encryption").is_some();
            match verify_backup_payload(&manifest, &payload, encrypted, password) {
                Ok(()) => Ok(
                    json!({"id": id, "valid": true, "encrypted": encrypted, "manifest": manifest}),
                ),
                Err(e) => Ok(
                    json!({"id": id, "valid": false, "encrypted": encrypted, "error": e, "manifest": manifest}),
                ),
            }
        }
        Err(e) => Ok(
            json!({"id": id, "valid": false, "encrypted": false, "error": e, "manifest": Value::Null}),
        ),
    }
}

pub fn list_backups(data_dir: &Path) -> AppResult<Value> {
    let dir = backups_dir(data_dir);
    let mut items: Vec<Value> = Vec::new();
    if dir.exists() {
        let mut entries: Vec<PathBuf> = fs::read_dir(&dir)
            .map_err(|e| AppError::internal(format!("Falha ao listar backups: {e}")))?
            .filter_map(|e| e.ok().map(|e| e.path()))
            .filter(|p| p.extension().and_then(|s| s.to_str()) == Some("zip"))
            .collect();
        entries.sort();
        entries.reverse();
        for p in entries {
            let id = p
                .file_stem()
                .and_then(|s| s.to_str())
                .unwrap_or("")
                .to_string();
            let size = fs::metadata(&p).map(|m| m.len()).unwrap_or(0);
            match read_backup_zip(&p) {
                Ok((manifest, db_bytes)) => {
                    let encrypted = manifest.get("encryption").is_some();
                    let check = if encrypted {
                        validate_encryption_metadata(&manifest)
                    } else {
                        verify_manifest_and_bytes(&manifest, &db_bytes)
                    };
                    items.push(json!({
                        "id": id,
                        "file": format!("{id}.zip"),
                        "size_bytes": size,
                        "valid": check.is_ok(),
                        "encrypted": encrypted,
                        "integrity_checked": !encrypted,
                        "error": check.err(),
                        "manifest": manifest,
                    }));
                }
                Err(e) => items.push(json!({"id": id, "file": format!("{id}.zip"), "size_bytes": size, "valid": false, "encrypted": false, "integrity_checked": false, "error": e, "manifest": Value::Null})),
            }
        }
    }
    Ok(json!({"items": items, "total": items.len(), "directory": dir.to_string_lossy()}))
}

/// Restaura um backup verificado. Antes de substituir, grava uma cópia de segurança
/// do banco atual (`pre-restore-*.db`). A conexão é reaberta no mesmo caminho.
pub fn restore_backup(
    conn: &mut Connection,
    db_path: &Path,
    data_dir: &Path,
    id: &str,
    confirm: bool,
) -> AppResult<Value> {
    restore_backup_with_password(conn, db_path, data_dir, id, confirm, None)
}

pub fn restore_backup_with_password(
    conn: &mut Connection,
    db_path: &Path,
    data_dir: &Path,
    id: &str,
    confirm: bool,
    password: Option<&str>,
) -> AppResult<Value> {
    if !confirm {
        return Err(AppError::validation("Restauração exige confirmação explícita (confirm=true). Um backup de segurança será criado antes."));
    }
    let path = backup_path(data_dir, id)?;
    if !path.exists() {
        return Err(AppError::not_found(format!(
            "Backup '{id}' não encontrado."
        )));
    }
    let (manifest, payload) = read_backup_zip(&path)
        .map_err(|e| AppError::validation(format!("Backup inválido: {e}")))?;
    let encrypted = manifest.get("encryption").is_some();
    let db_bytes = if encrypted {
        validate_encryption_metadata(&manifest)
            .map_err(|e| AppError::validation(format!("Backup inválido: {e}")))?;
        let Some(pw) = password.filter(|p| !p.trim().is_empty()) else {
            return Err(AppError::validation(
                "Backup criptografado: informe a senha para restaurar.",
            ));
        };
        decrypt_db(&manifest, &payload, pw)
            .map_err(|e| AppError::validation(format!("Backup inválido: {e}")))?
    } else {
        verify_manifest_and_bytes(&manifest, &payload)
            .map_err(|e| AppError::validation(format!("Backup inválido: {e}")))?;
        payload
    };

    // Valida o arquivo restaurado em um local temporário 0600 antes de tocar no banco ativo.
    let tmp_dir = backups_dir(data_dir);
    fs::create_dir_all(&tmp_dir)
        .map_err(|e| AppError::internal(format!("Falha ao preparar pasta de dados: {e}")))?;
    restrict_permissions(&tmp_dir, 0o700);
    let tmp = tmp_dir.join(format!(
        ".kv-restore-{}-{}.db",
        std::process::id(),
        chrono::Local::now().timestamp_nanos_opt().unwrap_or(0)
    ));
    fs::write(&tmp, &db_bytes)
        .map_err(|e| AppError::internal(format!("Falha ao preparar restauração: {e}")))?;
    restrict_permissions(&tmp, 0o600);
    let integrity = {
        let probe = Connection::open(&tmp).map_err(|e| {
            AppError::validation(format!("Arquivo restaurado não é um SQLite válido: {e}"))
        })?;
        let res: Result<String, _> = probe.query_row("PRAGMA integrity_check", [], |r| r.get(0));
        let migrations_ok: bool = probe
            .query_row("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='schema_migrations'", [], |r| r.get::<_, i64>(0))
            .map(|n| n > 0)
            .unwrap_or(false);
        (res, migrations_ok)
    };
    match integrity {
        (Ok(s), true) if s == "ok" => {}
        (Ok(s), _) if s != "ok" => {
            let _ = fs::remove_file(&tmp);
            return Err(AppError::validation(format!(
                "Backup reprovado no integrity_check: {s}"
            )));
        }
        _ => {
            let _ = fs::remove_file(&tmp);
            return Err(AppError::validation(
                "Backup não contém um banco Korvetlia Suite válido.",
            ));
        }
    }

    // 1) Cópia de segurança do banco atual (consistente, via VACUUM INTO).
    let dir = backups_dir(data_dir);
    fs::create_dir_all(&dir)
        .map_err(|e| AppError::internal(format!("Falha ao criar pasta de backups: {e}")))?;
    restrict_permissions(&dir, 0o700);
    let stamp = chrono::Local::now().format("%Y%m%d-%H%M%S").to_string();
    let pre_name = format!("pre-restore-{stamp}.db");
    let pre_path = dir.join(&pre_name);
    let _ = fs::remove_file(&pre_path);
    conn.execute(
        "VACUUM INTO ?1",
        params![pre_path.to_string_lossy().to_string()],
    )?;
    restrict_permissions(&pre_path, 0o600);
    conn.execute_batch("PRAGMA wal_checkpoint(TRUNCATE);")?;

    // 2) Substitui o arquivo do banco e reabre a conexão.
    let placeholder = Connection::open_in_memory()
        .map_err(|e| AppError::internal(format!("Falha ao preparar conexão: {e}")))?;
    let old = std::mem::replace(conn, placeholder);
    drop(old);
    fs::copy(&tmp, db_path)
        .map_err(|e| AppError::internal(format!("Falha ao substituir banco: {e}")))?;
    restrict_permissions(db_path, 0o600);
    let _ = fs::remove_file(&tmp);
    for suffix in ["-wal", "-shm"] {
        let mut p = db_path.as_os_str().to_os_string();
        p.push(suffix);
        let _ = fs::remove_file(PathBuf::from(p));
    }
    let reopened = Connection::open(db_path)
        .map_err(|e| AppError::internal(format!("Falha ao reabrir banco restaurado: {e}")))?;
    configure_connection(&reopened)?;
    *conn = reopened;
    let meta = Meta::load();
    crate::db::migrate(conn, &meta)?;
    audit(
        conn,
        "sistema",
        "restaurar_backup",
        Some("backups"),
        Some(id),
        Some(&pre_name),
    );
    let migrations = applied_migrations(conn)?;
    Ok(json!({
        "restored": true,
        "backup_id": id,
        "pre_restore_file": pre_name,
        "manifest": manifest,
        "schema_migrations": migrations,
        "restored_at": now_string(),
    }))
}
