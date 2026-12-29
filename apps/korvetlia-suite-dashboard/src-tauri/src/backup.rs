//! Backup e restauração consistentes do SQLite (VACUUM INTO + ZIP + manifesto SHA-256).

use crate::db::{
    applied_migrations, audit, configure_connection, now_rfc3339, now_string, APP_VERSION,
    PRODUCT_ID,
};
use crate::error::{AppError, AppResult};
use crate::meta::Meta;
use rusqlite::params;
use rusqlite::Connection;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::fs;
use std::io::{Cursor, Read, Write};
use std::path::{Path, PathBuf};
use zip::write::SimpleFileOptions;
use zip::{CompressionMethod, ZipArchive, ZipWriter};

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

fn build_backup_bytes(conn: &Connection, label: Option<&str>) -> AppResult<(Vec<u8>, Value)> {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let tmp = std::env::temp_dir().join(format!("kv-backup-{}-{}.db", std::process::id(), nanos));
    let tmp_s = tmp.to_string_lossy().to_string();
    // VACUUM INTO gera um snapshot consistente (inclui dados ainda no WAL) em um único arquivo.
    let _ = fs::remove_file(&tmp);
    conn.execute("VACUUM INTO ?1", params![tmp_s])?;
    let bytes = fs::read(&tmp)
        .map_err(|e| AppError::internal(format!("Falha ao ler snapshot temporário: {e}")))?;
    let _ = fs::remove_file(&tmp);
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
    let manifest = json!({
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

    let mut cursor = Cursor::new(Vec::<u8>::new());
    {
        let mut zipw = ZipWriter::new(&mut cursor);
        let opts = SimpleFileOptions::default().compression_method(CompressionMethod::Deflated);
        zipw.start_file("manifest.json", opts)
            .map_err(|e| AppError::internal(format!("Falha ao criar ZIP: {e}")))?;
        zipw.write_all(serde_json::to_string_pretty(&manifest)?.as_bytes())
            .map_err(|e| AppError::internal(format!("Falha ao gravar manifesto: {e}")))?;
        zipw.start_file("korvetlia.db", opts)
            .map_err(|e| AppError::internal(format!("Falha ao criar ZIP: {e}")))?;
        zipw.write_all(&bytes)
            .map_err(|e| AppError::internal(format!("Falha ao gravar banco no ZIP: {e}")))?;
        zipw.finish()
            .map_err(|e| AppError::internal(format!("Falha ao finalizar ZIP: {e}")))?;
    }
    Ok((cursor.into_inner(), manifest))
}

pub fn create_backup(conn: &Connection, data_dir: &Path, label: Option<&str>) -> AppResult<Value> {
    let dir = backups_dir(data_dir);
    fs::create_dir_all(&dir)
        .map_err(|e| AppError::internal(format!("Não foi possível criar pasta de backups: {e}")))?;
    restrict_permissions(&dir, 0o700);
    let (zip_bytes, manifest) = build_backup_bytes(conn, label)?;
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
        "manifest": manifest,
        "verified": true,
    }))
}

fn read_backup_zip(path: &Path) -> Result<(Value, Vec<u8>), String> {
    let data = fs::read(path).map_err(|e| format!("falha ao ler arquivo: {e}"))?;
    let mut archive =
        ZipArchive::new(Cursor::new(data)).map_err(|e| format!("ZIP inválido: {e}"))?;
    let mut manifest_str = String::new();
    {
        let mut mf = archive
            .by_name("manifest.json")
            .map_err(|_| "manifest.json ausente no backup".to_string())?;
        mf.read_to_string(&mut manifest_str)
            .map_err(|e| format!("falha ao ler manifesto: {e}"))?;
    }
    let manifest: Value =
        serde_json::from_str(&manifest_str).map_err(|e| format!("manifesto inválido: {e}"))?;
    let mut db_bytes = Vec::new();
    {
        let mut db = archive
            .by_name("korvetlia.db")
            .map_err(|_| "korvetlia.db ausente no backup".to_string())?;
        db.read_to_end(&mut db_bytes)
            .map_err(|e| format!("falha ao ler banco do backup: {e}"))?;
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

pub fn verify_backup(data_dir: &Path, id: &str) -> AppResult<Value> {
    let path = backup_path(data_dir, id)?;
    if !path.exists() {
        return Err(AppError::not_found(format!(
            "Backup '{id}' não encontrado."
        )));
    }
    match read_backup_zip(&path) {
        Ok((manifest, db_bytes)) => match verify_manifest_and_bytes(&manifest, &db_bytes) {
            Ok(()) => Ok(json!({"id": id, "valid": true, "manifest": manifest})),
            Err(e) => Ok(json!({"id": id, "valid": false, "error": e, "manifest": manifest})),
        },
        Err(e) => Ok(json!({"id": id, "valid": false, "error": e, "manifest": Value::Null})),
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
                    let check = verify_manifest_and_bytes(&manifest, &db_bytes);
                    items.push(json!({
                        "id": id,
                        "file": format!("{id}.zip"),
                        "size_bytes": size,
                        "valid": check.is_ok(),
                        "error": check.err(),
                        "manifest": manifest,
                    }));
                }
                Err(e) => items.push(json!({"id": id, "file": format!("{id}.zip"), "size_bytes": size, "valid": false, "error": e, "manifest": Value::Null})),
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
    if !confirm {
        return Err(AppError::validation("Restauração exige confirmação explícita (confirm=true). Um backup de segurança será criado antes."));
    }
    let path = backup_path(data_dir, id)?;
    if !path.exists() {
        return Err(AppError::not_found(format!(
            "Backup '{id}' não encontrado."
        )));
    }
    let (manifest, db_bytes) = read_backup_zip(&path)
        .map_err(|e| AppError::validation(format!("Backup inválido: {e}")))?;
    verify_manifest_and_bytes(&manifest, &db_bytes)
        .map_err(|e| AppError::validation(format!("Backup inválido: {e}")))?;

    // Valida o arquivo restaurado em um local temporário antes de tocar no banco ativo.
    let tmp = std::env::temp_dir().join(format!(
        "kv-restore-{}-{}.db",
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
