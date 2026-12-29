//! Integração UOL (cliente): consulta o status ao `uol-agent` quando disponível.
//! Este app NÃO ativa, NÃO emite e NÃO valida criptograficamente licenças por conta
//! própria: apenas consome o contrato público `uol-agent status --product korvetlia-suite --json`.

use crate::db::{now_rfc3339, PRODUCT_ID, PRODUCT_NAME};
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use std::process::Command;

pub const UOL_AGENT_ENV: &str = "KORVETLIA_UOL_AGENT";
pub const UOL_STATES: &[&str] = &[
    "ACTIVE",
    "NOT_ACTIVATED",
    "INVALID",
    "EXPIRED",
    "SUSPENDED",
    "REVOKED",
    "REPLACED",
    "CANCELLED",
    "WRONG_DEVICE",
    "UNKNOWN_KEY",
    "ERROR",
];

/// Procura o executável do agente: caminho configurado por env ou `uol-agent` no PATH.
pub fn resolve_agent() -> Option<(String, &'static str)> {
    if let Ok(cfg) = std::env::var(UOL_AGENT_ENV) {
        let cfg = cfg.trim().to_string();
        if !cfg.is_empty() && is_executable_file(Path::new(&cfg)) {
            return Some((cfg, "env"));
        }
    }
    let path_var = std::env::var_os("PATH")?;
    for dir in std::env::split_paths(&path_var) {
        for name in ["uol-agent", "uol-agent.exe"] {
            let cand = dir.join(name);
            if is_executable_file(&cand) {
                return Some((cand.to_string_lossy().to_string(), "PATH"));
            }
        }
    }
    None
}

fn is_executable_file(p: &Path) -> bool {
    let meta = match std::fs::metadata(p) {
        Ok(m) => m,
        Err(_) => return false,
    };
    if !meta.is_file() {
        return false;
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        meta.permissions().mode() & 0o111 != 0
    }
    #[cfg(not(unix))]
    {
        true
    }
}

fn compat_response(message: &str) -> Value {
    json!({
        "mode": "compatibilidade",
        "compat_mode": true,
        "agent_available": false,
        "agent_path": Value::Null,
        "agent_source": Value::Null,
        "product_id": PRODUCT_ID,
        "product_name": PRODUCT_NAME,
        "state": "AGENT_INDISPONIVEL",
        "valid": false,
        "license_id": Value::Null,
        "holder_name": Value::Null,
        "holder_email": Value::Null,
        "expires_at": Value::Null,
        "key_id": Value::Null,
        "device_fingerprint": Value::Null,
        "message": message,
        "checked_at": now_rfc3339(),
        "exit_code": Value::Null,
        "activated_by_app": false,
        "limitations": [
            "O binário 'uol-agent' não foi encontrado (configure KORVETLIA_UOL_AGENT ou instale-o no PATH).",
            "Em modo compatibilidade o painel é apenas informativo: nenhuma verificação criptográfica de licença é feita pelo dashboard.",
            "A ativação e a verificação de licenças são responsabilidade do UOL Agent (cliente), com o mesmo product_id 'korvetlia-suite'.",
            "O dashboard não emite licenças, não gera solicitações de ativação e não embarca chaves privadas."
        ],
    })
}

fn error_response(
    path: &str,
    source: &str,
    message: String,
    exit_code: Option<i32>,
    raw: Option<&str>,
) -> Value {
    json!({
        "mode": "uol-agent",
        "compat_mode": false,
        "agent_available": true,
        "agent_path": path,
        "agent_source": source,
        "product_id": PRODUCT_ID,
        "product_name": PRODUCT_NAME,
        "state": "ERROR",
        "valid": false,
        "license_id": Value::Null,
        "holder_name": Value::Null,
        "holder_email": Value::Null,
        "expires_at": Value::Null,
        "key_id": Value::Null,
        "device_fingerprint": Value::Null,
        "message": message,
        "checked_at": now_rfc3339(),
        "exit_code": exit_code,
        "raw_output": raw,
        "activated_by_app": false,
    })
}

fn parse_agent_output(
    stdout: &str,
    path: &str,
    source: &str,
    exit_code: Option<i32>,
) -> Result<Value, String> {
    // O agente pode emitir apenas o objeto JSON; toleramos linhas extras ao redor.
    let trimmed = stdout.trim();
    let json_text = if trimmed.starts_with('{') {
        trimmed.to_string()
    } else {
        match (trimmed.find('{'), trimmed.rfind('}')) {
            (Some(a), Some(b)) if b > a => trimmed[a..=b].to_string(),
            _ => return Err("saída do agente não contém JSON".to_string()),
        }
    };
    let v: Value =
        serde_json::from_str(&json_text).map_err(|e| format!("JSON inválido do agente: {e}"))?;
    let state_raw = v
        .get("state")
        .and_then(|s| s.as_str())
        .unwrap_or("ERROR")
        .to_string();
    if v.get("state").and_then(|s| s.as_str()).is_none() {
        return Err("JSON do agente sem campo 'state'".to_string());
    }
    let valid = v.get("valid").and_then(|b| b.as_bool()).unwrap_or(false) && state_raw == "ACTIVE";
    Ok(json!({
        "mode": "uol-agent",
        "compat_mode": false,
        "agent_available": true,
        "agent_path": path,
        "agent_source": source,
        "product_id": PRODUCT_ID,
        "product_name": PRODUCT_NAME,
        "state": state_raw,
        "state_known": UOL_STATES.contains(&state_raw.as_str()),
        "valid": valid,
        "license_id": v.get("license_id").cloned().unwrap_or(Value::Null),
        "holder_name": v.get("holder_name").cloned().unwrap_or(Value::Null),
        "holder_email": v.get("holder_email").cloned().unwrap_or(Value::Null),
        "expires_at": v.get("expires_at").cloned().unwrap_or(Value::Null),
        "key_id": v.get("key_id").cloned().unwrap_or(Value::Null),
        "device_fingerprint": v.get("device_fingerprint").cloned().unwrap_or(Value::Null),
        "message": v.get("message").and_then(|m| m.as_str()).unwrap_or("Status retornado pelo UOL Agent."),
        "checked_at": v.get("checked_at").cloned().unwrap_or_else(|| json!(now_rfc3339())),
        "exit_code": exit_code,
        "product_match": v.get("product_id").and_then(|p| p.as_str()) == Some(PRODUCT_ID),
        "activated_by_app": false,
    }))
}

/// Consulta o status da licença. Não faz nenhuma chamada de rede.
pub fn license_status() -> Value {
    let (path, source) = match resolve_agent() {
        Some(x) => x,
        None => {
            return compat_response(
                "UOL Agent não encontrado: exibindo modo compatibilidade (informativo). Nenhuma licença foi verificada.",
            );
        }
    };
    let output = Command::new(&path)
        .args(["status", "--product", PRODUCT_ID, "--json"])
        .output();
    match output {
        Err(e) => error_response(
            &path,
            source,
            format!("Não foi possível executar o UOL Agent: {e}"),
            None,
            None,
        ),
        Ok(out) => {
            let code = out.status.code();
            let stdout = String::from_utf8_lossy(&out.stdout).to_string();
            let stderr = String::from_utf8_lossy(&out.stderr).to_string();
            match parse_agent_output(&stdout, &path, source, code) {
                Ok(v) => v,
                Err(e) => {
                    let detail = if !stderr.trim().is_empty() {
                        stderr.trim().chars().take(300).collect::<String>()
                    } else {
                        stdout.trim().chars().take(300).collect::<String>()
                    };
                    error_response(
                        &path,
                        source,
                        format!("Resposta inválida do UOL Agent: {e}"),
                        code,
                        Some(&detail),
                    )
                }
            }
        }
    }
}

/// Caminho do executável (usado apenas para diagnóstico/testes).
pub fn agent_path_for_tests() -> Option<PathBuf> {
    resolve_agent().map(|(p, _)| PathBuf::from(p))
}
