//! Testes de backup/restauração: roundtrip, pré-restauração e detecção de adulteração.

mod common;
use common::*;
use korvetlia_dashboard::backup;
use korvetlia_dashboard::entities::{get_entity, ref_date_from_param};
use korvetlia_dashboard::open_database;
use serde_json::json;
use std::io::{Cursor, Read, Write};
use zip::write::SimpleFileOptions;
use zip::{CompressionMethod, ZipArchive, ZipWriter};

fn tamper_backup(path: &std::path::Path) {
    let data = std::fs::read(path).unwrap();
    let mut archive = ZipArchive::new(Cursor::new(data)).unwrap();
    let mut manifest = String::new();
    archive
        .by_name("manifest.json")
        .unwrap()
        .read_to_string(&mut manifest)
        .unwrap();
    let mut db = Vec::new();
    archive
        .by_name("korvetlia.db")
        .unwrap()
        .read_to_end(&mut db)
        .unwrap();
    db.extend_from_slice(b"adulterado");
    let mut out = Cursor::new(Vec::<u8>::new());
    {
        let mut w = ZipWriter::new(&mut out);
        let opts = SimpleFileOptions::default().compression_method(CompressionMethod::Deflated);
        w.start_file("manifest.json", opts).unwrap();
        w.write_all(manifest.as_bytes()).unwrap();
        w.start_file("korvetlia.db", opts).unwrap();
        w.write_all(&db).unwrap();
        w.finish().unwrap();
    }
    std::fs::write(path, out.into_inner()).unwrap();
}

#[test]
fn backup_restore_roundtrip_with_pre_restore_copy() {
    let dir = tempfile::tempdir().unwrap();
    let data_dir = dir.path();
    let (mut conn, db_path) = open_database(data_dir).unwrap();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Original");
    assert_eq!(backup::list_backups(data_dir).unwrap()["total"], 0);

    let b = backup::create_backup(&conn, data_dir, Some("teste roundtrip")).unwrap();
    let id = b["id"].as_str().unwrap().to_string();
    assert_eq!(b["verified"], true);
    assert_eq!(b["manifest"]["format"], "korvetlia-backup");
    assert_eq!(b["manifest"]["product_id"], "korvetlia-suite");
    assert_eq!(b["manifest"]["tables"]["clients"], 1);
    assert_eq!(b["manifest"]["db_sha256"].as_str().unwrap().len(), 64);

    let list = backup::list_backups(data_dir).unwrap();
    assert_eq!(list["total"], 1);
    assert_eq!(list["items"][0]["valid"], true);
    assert_eq!(backup::verify_backup(data_dir, &id).unwrap()["valid"], true);

    // Verificação de identificadores maliciosos
    assert_eq!(
        backup::verify_backup(data_dir, "../korvetlia")
            .unwrap_err()
            .status,
        400
    );
    assert_eq!(
        backup::verify_backup(data_dir, "nao-existe")
            .unwrap_err()
            .status,
        404
    );

    // Mutações após o backup
    korvetlia_dashboard::entities::delete_entity(&conn, &meta, "clients", "CLI-0001", "t").unwrap();
    client(&conn, &meta, "CLI-0002", "Depois do backup");
    assert_eq!(
        get_entity(
            &conn,
            &meta,
            "clients",
            "CLI-0001",
            ref_date_from_param(None).unwrap()
        )
        .unwrap_err()
        .status,
        404
    );

    // Restauração sem confirmação é recusada
    let err = backup::restore_backup(&mut conn, &db_path, data_dir, &id, false).unwrap_err();
    assert_eq!(err.status, 422);
    assert!(err.message.contains("confirmação"));
    // Dados intactos após recusa
    assert!(get_entity(
        &conn,
        &meta,
        "clients",
        "CLI-0002",
        ref_date_from_param(None).unwrap()
    )
    .is_ok());

    // Restauração confirmada
    let res = backup::restore_backup(&mut conn, &db_path, data_dir, &id, true).unwrap();
    assert_eq!(res["restored"], true);
    assert_eq!(res["backup_id"], id);
    let pre = res["pre_restore_file"].as_str().unwrap().to_string();
    assert!(pre.starts_with("pre-restore-"));
    assert!(
        data_dir.join("backups").join(&pre).exists(),
        "cópia pré-restauração deve existir"
    );
    assert_eq!(res["schema_migrations"].as_array().unwrap().len(), 5);

    // Conexão reaberta reflete o backup: CLI-0001 voltou, CLI-0002 desapareceu
    let today = ref_date_from_param(None).unwrap();
    assert_eq!(
        get_entity(&conn, &meta, "clients", "CLI-0001", today).unwrap()["nome"],
        "Original"
    );
    assert_eq!(
        get_entity(&conn, &meta, "clients", "CLI-0002", today)
            .unwrap_err()
            .status,
        404
    );

    // A cópia pré-restauração contém o estado anterior (CLI-0002)
    let pre_conn = rusqlite::Connection::open(data_dir.join("backups").join(&pre)).unwrap();
    let n: i64 = pre_conn
        .query_row(
            "SELECT COUNT(*) FROM clients WHERE id = 'CLI-0002'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(n, 1);

    // O banco restaurado continua utilizável e auditável
    client(&conn, &meta, "CLI-0003", "Depois da restauração");
    let audits: i64 = conn
        .query_row(
            "SELECT COUNT(*) FROM audit_log WHERE acao = 'restaurar_backup'",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(audits, 1);
    // O backup original permanece listado e válido
    assert_eq!(backup::verify_backup(data_dir, &id).unwrap()["valid"], true);
}

#[test]
fn tampered_backup_is_detected_and_not_restored() {
    let dir = tempfile::tempdir().unwrap();
    let data_dir = dir.path();
    let (mut conn, db_path) = open_database(data_dir).unwrap();
    let meta = meta();
    client(&conn, &meta, "CLI-0001", "Intacto");
    let b = backup::create_backup(&conn, data_dir, None).unwrap();
    let id = b["id"].as_str().unwrap().to_string();
    let path = backup::backup_path(data_dir, &id).unwrap();
    tamper_backup(&path);

    let v = backup::verify_backup(data_dir, &id).unwrap();
    assert_eq!(v["valid"], false);
    assert!(v["error"].as_str().unwrap().contains("SHA-256 divergente"));
    let list = backup::list_backups(data_dir).unwrap();
    assert_eq!(list["items"][0]["valid"], false);

    client(&conn, &meta, "CLI-0002", "Novo");
    let err = backup::restore_backup(&mut conn, &db_path, data_dir, &id, true).unwrap_err();
    assert_eq!(err.status, 422);
    assert!(err.message.contains("SHA-256 divergente"));
    // Nada foi alterado
    let today = ref_date_from_param(None).unwrap();
    assert!(get_entity(&conn, &meta, "clients", "CLI-0002", today).is_ok());
    // Nenhuma cópia pré-restauração foi criada para backup inválido
    let pre_count = std::fs::read_dir(data_dir.join("backups"))
        .unwrap()
        .filter_map(|e| e.ok())
        .filter(|e| e.file_name().to_string_lossy().starts_with("pre-restore-"))
        .count();
    assert_eq!(pre_count, 0);
}

#[test]
fn backup_manifest_fields_are_consistent() {
    let dir = tempfile::tempdir().unwrap();
    let (conn, _) = open_database(dir.path()).unwrap();
    let b = backup::create_backup(&conn, dir.path(), Some("vazio")).unwrap();
    let m = &b["manifest"];
    assert_eq!(m["version"], 1);
    assert_eq!(m["label"], "vazio");
    assert_eq!(m["schema_version"], 5);
    assert!(m["created_at"].as_str().unwrap().ends_with('Z'));
    assert_eq!(m["tables"]["templates"], 16);
    assert_eq!(m["tables"]["kits"], 11);
    assert!(m["size_bytes"].as_u64().unwrap() > 0);
    let _ = json!({});
}
