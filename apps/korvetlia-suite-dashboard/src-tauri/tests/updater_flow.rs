//! Fluxo completo do atualizador com servidor HTTP local: consulta, download
//! verificado, aplicação com confirmação/backup e rollback de binário + banco.

mod common;

use ed25519_dalek::SigningKey;
use korvetlia_dashboard::updater::{
    apply_update_in, check_remote_in, configured_public_key, current_arch, current_platform,
    dev_public_key, download_update_in, history_in, load_keyring, mark_startup_success,
    rollback_update_in, sha256_hex, sign_manifest, status_json, update_mode, Artifact,
    ManifestPayload, UpdateMode,
};
use std::collections::HashMap;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::path::PathBuf;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::thread::JoinHandle;
use std::time::Duration;

static ENV_LOCK: Mutex<()> = Mutex::new(());

const ENV_KEYS: &[&str] = &[
    "KORVETLIA_UPDATER_MODE",
    "KORVETLIA_UPDATER_PUBLIC_KEY",
    "KORVETLIA_UPDATER_FEED_URL",
    "KORVETLIA_UPDATER_INSTALL_TARGET",
];

struct EnvGuard {
    saved: Vec<(&'static str, Option<String>)>,
}

impl EnvGuard {
    fn set(vars: &[(&'static str, &str)]) -> Self {
        let saved = ENV_KEYS
            .iter()
            .map(|k| (*k, std::env::var(k).ok()))
            .collect();
        for k in ENV_KEYS {
            std::env::remove_var(k);
        }
        for (k, v) in vars {
            std::env::set_var(k, v);
        }
        EnvGuard { saved }
    }
}

impl Drop for EnvGuard {
    fn drop(&mut self) {
        for (k, v) in &self.saved {
            match v {
                Some(v) => std::env::set_var(k, v),
                None => std::env::remove_var(k),
            }
        }
    }
}

struct TestServer {
    addr: String,
    stop: Arc<AtomicBool>,
    handle: Option<JoinHandle<()>>,
    routes: Arc<Mutex<HashMap<String, Vec<u8>>>>,
}

impl TestServer {
    fn start() -> Self {
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let addr = listener.local_addr().unwrap().to_string();
        listener.set_nonblocking(true).unwrap();
        let stop = Arc::new(AtomicBool::new(false));
        let stop_thread = stop.clone();
        let routes: Arc<Mutex<HashMap<String, Vec<u8>>>> = Arc::new(Mutex::new(HashMap::new()));
        let routes_thread = routes.clone();
        let handle = std::thread::spawn(move || {
            while !stop_thread.load(Ordering::Relaxed) {
                match listener.accept() {
                    Ok((mut stream, _)) => {
                        let _ = stream.set_read_timeout(Some(Duration::from_secs(2)));
                        let mut buf = [0u8; 4096];
                        let n = stream.read(&mut buf).unwrap_or(0);
                        let req = String::from_utf8_lossy(&buf[..n]);
                        let path = req
                            .lines()
                            .next()
                            .and_then(|l| l.split_whitespace().nth(1))
                            .unwrap_or("/");
                        let body = routes_thread.lock().unwrap().get(path).cloned();
                        if let Some(body) = body {
                            let head = format!(
                                "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
                                body.len()
                            );
                            let _ = stream.write_all(head.as_bytes());
                            let _ = stream.write_all(&body);
                        } else {
                            let _ = stream.write_all(
                                b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n",
                            );
                        }
                    }
                    Err(e) if e.kind() == std::io::ErrorKind::WouldBlock => {
                        std::thread::sleep(Duration::from_millis(10));
                    }
                    Err(_) => break,
                }
            }
        });
        TestServer {
            addr,
            stop,
            handle: Some(handle),
            routes,
        }
    }

    fn url(&self, path: &str) -> String {
        format!("http://{}{}", self.addr, path)
    }

    fn set(&self, path: &str, body: Vec<u8>) {
        self.routes.lock().unwrap().insert(path.to_string(), body);
    }
}

impl Drop for TestServer {
    fn drop(&mut self) {
        self.stop.store(true, Ordering::Relaxed);
        let _ = std::net::TcpStream::connect(&self.addr);
        if let Some(h) = self.handle.take() {
            let _ = h.join();
        }
    }
}

fn test_key() -> SigningKey {
    SigningKey::from_bytes(&[7u8; 32])
}

fn payload_with(
    version: &str,
    artifact_url: String,
    artifact_sha: String,
    size: u64,
) -> ManifestPayload {
    ManifestPayload {
        format: "korvetlia-update-manifest".into(),
        manifest_version: 1,
        product_id: "korvetlia-suite".into(),
        version: version.into(),
        channel: "stable".into(),
        published_at: "2026-12-30T12:00:00Z".into(),
        notes: "Atualização de teste.".into(),
        artifacts: vec![Artifact {
            platform: current_platform().to_string(),
            arch: current_arch().to_string(),
            url: Some(artifact_url),
            sha256: artifact_sha,
            size,
        }],
    }
}

fn next_version() -> String {
    let mut parts: Vec<u64> = env!("CARGO_PKG_VERSION")
        .split('.')
        .map(|p| p.parse().unwrap_or(0))
        .collect();
    while parts.len() < 3 {
        parts.push(0);
    }
    parts[2] += 1;
    format!("{}.{}.{}", parts[0], parts[1], parts[2])
}

fn key_hex(key: &SigningKey) -> String {
    hex::encode(key.verifying_key().to_bytes())
}

fn temp_target(dir: &std::path::Path) -> PathBuf {
    let p = dir.join("korvetlia-suite-under-test.bin");
    std::fs::write(&p, b"OLD-BINARY-CONTENT").unwrap();
    p
}

#[test]
fn remote_check_download_apply_and_rollback_roundtrip() {
    let next = next_version();
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let dir = tempfile::tempdir().unwrap();
    let data_dir = dir.path();
    let (mut conn, db_path) = korvetlia_dashboard::open_database(data_dir).unwrap();
    let target = temp_target(data_dir);
    let key = test_key();
    let artifact = format!("NEW-BINARY-CONTENT-v{next}").into_bytes();
    let sha = sha256_hex(&artifact);
    let server = TestServer::start();
    let payload = payload_with(
        &next,
        server.url("/artifact.bin"),
        sha.clone(),
        artifact.len() as u64,
    );
    let manifest = sign_manifest(&payload, &key);
    server.set("/manifest.json", serde_json::to_vec(&manifest).unwrap());
    server.set("/artifact.bin", artifact.clone());

    let _env = EnvGuard::set(&[
        ("KORVETLIA_UPDATER_MODE", "assistida"),
        ("KORVETLIA_UPDATER_PUBLIC_KEY", &key_hex(&key)),
        ("KORVETLIA_UPDATER_FEED_URL", &server.url("/manifest.json")),
        ("KORVETLIA_UPDATER_INSTALL_TARGET", target.to_str().unwrap()),
    ]);
    assert_eq!(update_mode().0, UpdateMode::Assistida);

    let chk = check_remote_in(data_dir).unwrap();
    assert_eq!(chk["result"], "disponivel", "{chk}");
    assert_eq!(chk["available"], true);
    assert_eq!(chk["latest_version"], next.as_str());
    assert_eq!(chk["artifact"]["sha256"], sha);

    let dl = download_update_in(data_dir, None).unwrap();
    assert_eq!(dl["version"], next.as_str());
    assert_eq!(dl["sha256"], sha);
    assert_eq!(dl["size"], artifact.len() as u64);
    let staged = PathBuf::from(dl["staged_path"].as_str().unwrap());
    assert_eq!(std::fs::read(&staged).unwrap(), artifact);
    assert!(staged.starts_with(data_dir.join("updates")));

    // Um registro antes da atualização para provar que o rollback restaura o banco.
    let meta = common::meta();
    common::client(&conn, &meta, "CLI-0301", "Cliente Antes da Atualização");

    // Sem confirmação explícita não altera o binário.
    let no_confirm = apply_update_in(&conn, data_dir, false, Some(next.as_str()));
    assert!(no_confirm.is_err());
    assert_eq!(std::fs::read(&target).unwrap(), b"OLD-BINARY-CONTENT");

    let applied = apply_update_in(&conn, data_dir, true, Some(next.as_str())).unwrap();
    assert_eq!(applied["status"], "applied", "{applied}");
    assert_eq!(applied["version"], next.as_str());
    assert!(applied["backup_id"]
        .as_str()
        .unwrap()
        .starts_with("korvetlia-backup-"));
    assert_eq!(std::fs::read(&target).unwrap(), artifact);
    assert_eq!(applied["rollback_available"], true);

    // Simula dado criado após a atualização: deve sumir no rollback do banco.
    common::client(&conn, &meta, "CLI-0302", "Cliente Depois da Atualização");
    let count_after: i64 = conn
        .query_row("SELECT COUNT(*) FROM clients", [], |r| r.get(0))
        .unwrap();
    assert_eq!(count_after, 2);

    let hist = history_in(data_dir).unwrap();
    let events: Vec<String> = hist["items"]
        .as_array()
        .unwrap()
        .iter()
        .map(|e| e["event"].as_str().unwrap_or("").to_string())
        .collect();
    assert!(events.contains(&"check".to_string()), "{events:?}");
    assert!(events.contains(&"download".to_string()), "{events:?}");
    assert!(events.contains(&"apply".to_string()), "{events:?}");

    assert!(rollback_update_in(&mut conn, &db_path, data_dir, false).is_err());
    let rolled = rollback_update_in(&mut conn, &db_path, data_dir, true).unwrap();
    assert_eq!(rolled["status"], "rolled_back", "{rolled}");
    assert_eq!(std::fs::read(&target).unwrap(), b"OLD-BINARY-CONTENT");
    let count_rolled: i64 = conn
        .query_row("SELECT COUNT(*) FROM clients", [], |r| r.get(0))
        .unwrap();
    assert_eq!(
        count_rolled, 1,
        "rollback deve restaurar o backup pré-atualização"
    );
    let hist2 = history_in(data_dir).unwrap();
    assert!(hist2["items"]
        .as_array()
        .unwrap()
        .iter()
        .any(|e| e["event"] == "rollback"));

    // Sem atualização pendente, rollback falha de forma limpa.
    assert!(rollback_update_in(&mut conn, &db_path, data_dir, true).is_err());
}

#[test]
fn tampered_manifest_mismatched_artifact_and_modes_are_rejected() {
    let next = next_version();
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let dir = tempfile::tempdir().unwrap();
    let data_dir = dir.path();
    let target = temp_target(data_dir);
    let key = test_key();
    let good = b"GOOD-ARTIFACT".to_vec();
    let good_sha = sha256_hex(&good);
    let bad = b"EVIL-ARTIFACT".to_vec();
    let server = TestServer::start();
    let signed = sign_manifest(
        &payload_with(
            &next,
            server.url("/artifact.bin"),
            good_sha.clone(),
            good.len() as u64,
        ),
        &key,
    );
    server.set("/manifest.json", serde_json::to_vec(&signed).unwrap());
    let mut tampered = signed.clone();
    tampered.payload.version = "9.9.9".into();
    server.set("/tampered.json", serde_json::to_vec(&tampered).unwrap());
    server.set("/artifact.bin", bad.clone());

    let _env = EnvGuard::set(&[
        ("KORVETLIA_UPDATER_MODE", "assistida"),
        ("KORVETLIA_UPDATER_PUBLIC_KEY", &key_hex(&key)),
        ("KORVETLIA_UPDATER_FEED_URL", &server.url("/tampered.json")),
        ("KORVETLIA_UPDATER_INSTALL_TARGET", target.to_str().unwrap()),
    ]);
    let err = check_remote_in(data_dir).unwrap_err();
    assert!(
        err.message.contains("assinatura") || err.message.contains("manifesto"),
        "erro inesperado: {}",
        err.message
    );
    assert_eq!(std::fs::read(&target).unwrap(), b"OLD-BINARY-CONTENT");

    // Manifesto válido, mas artefato servido com hash divergente.
    std::env::set_var("KORVETLIA_UPDATER_FEED_URL", server.url("/manifest.json"));
    let chk = check_remote_in(data_dir).unwrap();
    assert_eq!(chk["result"], "disponivel", "{chk}");
    let dl_err = download_update_in(data_dir, None).unwrap_err();
    assert!(
        dl_err.message.contains("SHA-256") || dl_err.message.contains("hash"),
        "{}",
        dl_err.message
    );
    let staged_dir = data_dir.join("updates").join(&next);
    if staged_dir.exists() {
        assert!(!staged_dir.join("artifact.bin").exists());
    }
    assert_eq!(std::fs::read(&target).unwrap(), b"OLD-BINARY-CONTENT");

    // Modo manual permite consultar, mas não baixar automaticamente.
    std::env::set_var("KORVETLIA_UPDATER_MODE", "manual");
    let manual_chk = check_remote_in(data_dir).unwrap();
    assert_eq!(manual_chk["result"], "disponivel");
    assert!(download_update_in(data_dir, None).is_err());

    // Modo desativado: nenhuma chamada de rede e nenhuma alteração.
    std::env::set_var("KORVETLIA_UPDATER_MODE", "desativada");
    let off = check_remote_in(data_dir).unwrap();
    assert_eq!(off["result"], "desativada");
    assert_eq!(off["available"], false);
    assert!(download_update_in(data_dir, None).is_err());
    let st = status_json();
    assert_eq!(st["network_enabled"], false);
    assert_eq!(st["mode"], "desativada");
}

#[test]
fn production_updater_keyring_is_independent_from_uol_and_dev() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let _env = EnvGuard::set(&[]);
    let (pubkey, source) = configured_public_key();
    assert_eq!(source, "keyring");
    let keys = load_keyring().unwrap();
    assert_eq!(keys.0, "keyring");
    assert!(!keys.1.is_empty());
    assert_eq!(keys.1[0].status, "ACTIVE");
    assert_ne!(
        keys.1[0].key_id, "key_3b2af21d4909fc85",
        "não pode reutilizar a chave UOL"
    );
    assert_ne!(
        pubkey,
        dev_public_key(),
        "keyring de produção não é a chave dev"
    );
    let st = status_json();
    assert_eq!(st["verification"]["public_key_source"], "keyring");
    assert_eq!(st["verification"]["public_key_id"], keys.1[0].key_id);
    assert_eq!(st["verification"]["ed25519"], true);
    assert_eq!(st["network_enabled"], false);
}

#[test]
fn startup_after_apply_marks_update_verified() {
    let dir = tempfile::tempdir().unwrap();
    let data_dir = dir.path();
    let state = serde_json::json!({
        "status": "applied",
        "version": env!("CARGO_PKG_VERSION"),
        "previous_version": "0.2.9",
        "backup_id": "korvetlia-backup-test",
        "target": "/tmp/inexistente",
        "target_backup": "/tmp/inexistente.bak",
        "applied_at": "2026-12-30T00:00:00Z"
    });
    let updates = data_dir.join("updates");
    std::fs::create_dir_all(&updates).unwrap();
    std::fs::write(
        updates.join("rollback-state.json"),
        serde_json::to_vec(&state).unwrap(),
    )
    .unwrap();
    mark_startup_success(data_dir);
    let after: serde_json::Value =
        serde_json::from_slice(&std::fs::read(updates.join("rollback-state.json")).unwrap())
            .unwrap();
    assert_eq!(after["status"], "verified");
    assert!(after["verified_at"].is_string());
    let hist = history_in(data_dir).unwrap();
    assert!(hist["items"]
        .as_array()
        .unwrap()
        .iter()
        .any(|e| e["event"] == "verified"));
}
