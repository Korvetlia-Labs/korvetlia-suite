//! Testes da integração UOL com um agente falso (scripts locais). Nenhuma chave real.
#![cfg(unix)]

use korvetlia_dashboard::license::{license_status, resolve_agent, UOL_AGENT_ENV};
use std::os::unix::fs::PermissionsExt;
use std::path::PathBuf;
use std::sync::Mutex;

static ENV_LOCK: Mutex<()> = Mutex::new(());

struct EnvGuard {
    saved: Vec<(String, Option<String>)>,
}

impl EnvGuard {
    fn new(vars: &[(&str, Option<&str>)]) -> EnvGuard {
        let mut saved = Vec::new();
        for (k, v) in vars {
            saved.push((k.to_string(), std::env::var(k).ok()));
            match v {
                Some(val) => std::env::set_var(k, val),
                None => std::env::remove_var(k),
            }
        }
        EnvGuard { saved }
    }
}

impl Drop for EnvGuard {
    fn drop(&mut self) {
        for (k, v) in &self.saved {
            match v {
                Some(val) => std::env::set_var(k, val),
                None => std::env::remove_var(k),
            }
        }
    }
}

fn fake_agent(dir: &std::path::Path, name: &str, body: &str) -> PathBuf {
    let path = dir.join(name);
    std::fs::write(&path, format!("#!/bin/sh\n{body}\n")).unwrap();
    let mut perms = std::fs::metadata(&path).unwrap().permissions();
    perms.set_mode(0o755);
    std::fs::set_permissions(&path, perms).unwrap();
    path
}

const ACTIVE_JSON: &str = r#"{"state":"ACTIVE","valid":true,"product_id":"korvetlia-suite","license_id":"LIC-TEST-0001","holder_name":"Titular Teste","holder_email":"titular@example.com","expires_at":null,"key_id":"key_0123456789abcdef","device_fingerprint":"abc123","message":"Licença ativa e válida neste dispositivo.","checked_at":"2026-01-01T12:00:00Z"}"#;

#[test]
fn without_agent_reports_honest_compatibility_mode() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let empty_path = tmp.path().to_string_lossy().to_string();
    let _g = EnvGuard::new(&[(UOL_AGENT_ENV, None), ("PATH", Some(&empty_path))]);
    assert!(resolve_agent().is_none());
    let s = license_status();
    assert_eq!(s["mode"], "compatibilidade");
    assert_eq!(s["compat_mode"], true);
    assert_eq!(s["agent_available"], false);
    assert_eq!(s["state"], "AGENT_INDISPONIVEL");
    assert_eq!(s["valid"], false);
    assert_eq!(s["product_id"], "korvetlia-suite");
    assert_eq!(s["activated_by_app"], false);
    assert!(s["license_id"].is_null());
    assert!(s["limitations"].as_array().unwrap().len() >= 3);
    assert!(s["message"]
        .as_str()
        .unwrap()
        .contains("UOL Agent não encontrado"));
    // Caminho configurado inexistente também cai em compatibilidade
    drop(_g);
    let _g2 = EnvGuard::new(&[
        (UOL_AGENT_ENV, Some("/caminho/que/nao/existe/uol-agent")),
        ("PATH", Some(&empty_path)),
    ]);
    let s2 = license_status();
    assert_eq!(s2["mode"], "compatibilidade");
}

#[test]
fn active_agent_status_is_parsed_and_arguments_are_correct() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let args_file = tmp.path().join("args.txt");
    let script = fake_agent(
        tmp.path(),
        "uol-agent-active",
        &format!(
            "echo \"$@\" > '{}'\ncat <<'JSON'\n{}\nJSON\nexit 0",
            args_file.display(),
            ACTIVE_JSON
        ),
    );
    let _g = EnvGuard::new(&[(UOL_AGENT_ENV, Some(script.to_str().unwrap()))]);
    let s = license_status();
    assert_eq!(s["mode"], "uol-agent");
    assert_eq!(s["compat_mode"], false);
    assert_eq!(s["agent_available"], true);
    assert_eq!(s["agent_source"], "env");
    assert_eq!(s["state"], "ACTIVE");
    assert_eq!(s["state_known"], true);
    assert_eq!(s["valid"], true);
    assert_eq!(s["license_id"], "LIC-TEST-0001");
    assert_eq!(s["holder_name"], "Titular Teste");
    assert_eq!(s["holder_email"], "titular@example.com");
    assert_eq!(s["key_id"], "key_0123456789abcdef");
    assert_eq!(s["device_fingerprint"], "abc123");
    assert_eq!(s["checked_at"], "2026-01-01T12:00:00Z");
    assert_eq!(s["product_id"], "korvetlia-suite");
    assert_eq!(s["product_match"], true);
    assert_eq!(s["activated_by_app"], false);
    assert_eq!(s["exit_code"], 0);
    // O agente foi chamado exatamente com o contrato público
    let args = std::fs::read_to_string(&args_file).unwrap();
    assert_eq!(args.trim(), "status --product korvetlia-suite --json");
}

#[test]
fn not_activated_agent_exit_code_2_is_reported() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let script = fake_agent(
        tmp.path(),
        "uol-agent-inactive",
        r#"cat <<'JSON'
{"state":"NOT_ACTIVATED","valid":false,"product_id":"korvetlia-suite","license_id":null,"holder_name":null,"holder_email":null,"expires_at":null,"key_id":null,"device_fingerprint":"fp","message":"Produto não está ativado neste dispositivo.","checked_at":"2026-01-01T12:00:00Z"}
JSON
exit 2"#,
    );
    let _g = EnvGuard::new(&[(UOL_AGENT_ENV, Some(script.to_str().unwrap()))]);
    let s = license_status();
    assert_eq!(s["mode"], "uol-agent");
    assert_eq!(s["state"], "NOT_ACTIVATED");
    assert_eq!(s["valid"], false);
    assert_eq!(s["exit_code"], 2);
    assert!(s["license_id"].is_null());
    assert!(s["message"].as_str().unwrap().contains("não está ativado"));
}

#[test]
fn invalid_agent_output_and_broken_agent_report_error_state() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    // JSON inválido
    let script = fake_agent(
        tmp.path(),
        "uol-agent-broken",
        "echo 'isto nao e json'\nexit 1",
    );
    let _g = EnvGuard::new(&[(UOL_AGENT_ENV, Some(script.to_str().unwrap()))]);
    let s = license_status();
    assert_eq!(s["mode"], "uol-agent");
    assert_eq!(s["agent_available"], true);
    assert_eq!(s["state"], "ERROR");
    assert_eq!(s["valid"], false);
    assert_eq!(s["exit_code"], 1);
    assert!(s["message"].as_str().unwrap().contains("Resposta inválida"));
    drop(_g);
    // JSON sem campo state
    let script2 = fake_agent(
        tmp.path(),
        "uol-agent-nostate",
        "echo '{\"valid\":true}'\nexit 0",
    );
    let _g2 = EnvGuard::new(&[(UOL_AGENT_ENV, Some(script2.to_str().unwrap()))]);
    let s2 = license_status();
    assert_eq!(s2["state"], "ERROR");
    assert!(s2["message"].as_str().unwrap().contains("state"));
    drop(_g2);
    // Estado ACTIVE com valid=false não é aceito como válido
    let script3 = fake_agent(
        tmp.path(),
        "uol-agent-liar",
        "echo '{\"state\":\"ACTIVE\",\"valid\":false}'\nexit 0",
    );
    let _g3 = EnvGuard::new(&[(UOL_AGENT_ENV, Some(script3.to_str().unwrap()))]);
    let s3 = license_status();
    assert_eq!(s3["valid"], false);
}
