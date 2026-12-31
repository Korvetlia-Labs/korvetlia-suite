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

/// Consulta o status legado via UOL Agent (usado como fallback e em testes antigos).
pub fn agent_license_status() -> Value {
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

/// Compatibilidade: status legado via UOL Agent (sem verificar ativação local por serial).
pub fn license_status() -> Value {
    agent_license_status()
}

// =====================================================================
// Ativação por serial textual (KVS1) — fluxo principal do Dashboard
// =====================================================================

use crate::error::{AppError, AppResult};
use crate::serial::{self, VerifiedSerial};
use serde_json::Map;

pub const ACTIVATION_FILE: &str = "activation.json";

fn license_dir(data_dir: &Path) -> PathBuf {
    data_dir.join("license")
}

pub fn activation_path(data_dir: &Path) -> PathBuf {
    license_dir(data_dir).join(ACTIVATION_FILE)
}

fn device_json(info: Option<&crate::fingerprint::FingerprintInfo>) -> Value {
    match info {
        Some(f) => json!({
            "device_code": f.fingerprint,
            "device_fingerprint": f.fingerprint,
            "fingerprint_algorithm": f.algorithm,
            "platform": f.platform,
            "machine_id_present": f.machine_id_present,
            "product_uuid_present": f.product_uuid_present,
            "fingerprint_warnings": f.warnings,
        }),
        None => json!({
            "device_code": Value::Null,
            "device_fingerprint": Value::Null,
            "fingerprint_algorithm": crate::fingerprint::ALGORITHM,
            "platform": crate::fingerprint::detect_platform(),
            "fingerprint_warnings": ["não foi possível calcular o fingerprint do dispositivo"],
        }),
    }
}

fn with_device(mut v: Value, fp: Option<&crate::fingerprint::FingerprintInfo>) -> Value {
    if let (Some(obj), Some(dev)) = (v.as_object_mut(), device_json(fp).as_object()) {
        for (k, val) in dev {
            obj.insert(k.clone(), val.clone());
        }
    }
    v
}

fn write_activation(data_dir: &Path, serial_text: &str, v: &VerifiedSerial) -> AppResult<()> {
    let dir = license_dir(data_dir);
    std::fs::create_dir_all(&dir)
        .map_err(|e| AppError::internal(format!("Não foi possível criar pasta de licença: {e}")))?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = std::fs::set_permissions(&dir, std::fs::Permissions::from_mode(0o700));
    }
    let path = activation_path(data_dir);
    let tmp = dir.join(format!("activation.tmp-{}", std::process::id()));
    let payload = json!({
        "format": "korvetlia-serial-activation-v1",
        "serial": serial_text,
        "activated_at": now_rfc3339(),
        "license_id": v.license_id,
        "license_type": "PERPETUAL",
        "product_id": PRODUCT_ID,
        "device_fingerprint": v.device_fingerprint,
        "key_id": v.key_id,
        "serial_sha256": v.serial_sha256,
    });
    let bytes =
        serde_json::to_vec_pretty(&payload).map_err(|e| AppError::internal(e.to_string()))?;
    {
        use std::io::Write;
        #[cfg(unix)]
        use std::os::unix::fs::OpenOptionsExt;
        let mut opts = std::fs::OpenOptions::new();
        opts.write(true).create(true).truncate(true);
        #[cfg(unix)]
        opts.mode(0o600);
        let mut f = opts
            .open(&tmp)
            .map_err(|e| AppError::internal(format!("Não foi possível gravar ativação: {e}")))?;
        f.write_all(&bytes)
            .map_err(|e| AppError::internal(format!("Não foi possível gravar ativação: {e}")))?;
        f.sync_all().map_err(|e| {
            AppError::internal(format!("Não foi possível sincronizar ativação: {e}"))
        })?;
    }
    std::fs::rename(&tmp, &path)
        .map_err(|e| AppError::internal(format!("Não foi possível finalizar ativação: {e}")))?;
    Ok(())
}

/// Ativa/registra localmente um serial textual válido. Não usa rede.
pub fn activate_serial_in(data_dir: &Path, serial_text: &str) -> AppResult<Value> {
    let fp = crate::fingerprint::current_fingerprint_in(Some(data_dir)).map_err(|e| {
        AppError::internal(format!(
            "Não foi possível calcular o código do dispositivo: {e}"
        ))
    })?;
    let (keyring, source) = serial::load_keyring()
        .map_err(|e| AppError::validation(e.message).with_details(json!({"code": e.code})))?;
    let verified = serial::verify_serial(serial_text, &keyring, &fp.fingerprint).map_err(|e| {
        AppError::validation(e.message)
            .with_details(json!({"code": e.code, "keyring_source": source}))
    })?;
    write_activation(data_dir, &verified.raw_serial, &verified)?;
    Ok(license_status_in(data_dir))
}

fn serial_active_response(v: &VerifiedSerial, activated_at: &str) -> Value {
    json!({
        "mode": "serial",
        "compat_mode": false,
        "agent_available": false,
        "agent_path": Value::Null,
        "agent_source": Value::Null,
        "product_id": PRODUCT_ID,
        "product_name": PRODUCT_NAME,
        "state": "ACTIVE",
        "state_known": true,
        "valid": true,
        "license_id": v.license_id,
        "holder_name": v.holder_name,
        "holder_email": v.holder_email,
        "license_type": "PERPETUAL",
        "modality": "Vitalícia",
        "expires_at": Value::Null,
        "expiration_label": "Sem expiração",
        "payment_policy": "Pagamento único",
        "updates_policy": "Atualizações vitalícias gratuitas do mesmo produto",
        "license_scope": "TITULAR_MULTI_DEVICE",
        "device_binding": false,
        "devices_policy": "Todos os dispositivos do titular, sem limite quantitativo, em Windows, Linux, macOS, Android e iOS/iPadOS",
        "features": v.features,
        "components": serial::components_label(&v.features),
        "key_id": v.key_id,
        "device_fingerprint": v.device_fingerprint,
        "issued_at": v.issued_at,
        "issued_by": v.issued_by,
        "activation_id": v.activation_id,
        "activated_at": activated_at,
        "message": "Licença vitalícia ativa e válida em todos os dispositivos do titular.",
        "checked_at": now_rfc3339(),
        "exit_code": 0,
        "activated_by_app": true,
        "activation_source": "serial-local",
        "serial_sha256": v.serial_sha256,
    })
}

fn read_activation(data_dir: &Path, fp: &crate::fingerprint::FingerprintInfo) -> Option<Value> {
    let path = activation_path(data_dir);
    let text = match std::fs::read_to_string(&path) {
        Ok(t) => t,
        Err(e) => {
            // A ativação existe mas não pôde ser lida: informe o erro sem
            // destruir o arquivo (uma leitura transitória não revoga a licença).
            return Some(with_device(
                json!({
                    "mode": "serial", "compat_mode": false, "agent_available": false,
                    "product_id": PRODUCT_ID, "product_name": PRODUCT_NAME,
                    "state": "ERROR", "valid": false, "license_id": Value::Null,
                    "holder_name": Value::Null, "holder_email": Value::Null, "expires_at": Value::Null,
                    "key_id": Value::Null, "device_fingerprint": fp.fingerprint,
                    "message": format!("Não foi possível ler a ativação local: {e}. O arquivo foi preservado; verifique permissões ou reative com o serial."),
                    "error_code": "ACTIVATION_READ", "checked_at": now_rfc3339(),
                    "activated_by_app": true, "activation_source": "serial-local",
                }),
                Some(fp),
            ));
        }
    };
    let saved: Value = match serde_json::from_str(&text) {
        Ok(v) => v,
        Err(e) => {
            return Some(with_device(
                json!({
                    "mode": "serial", "compat_mode": false, "agent_available": false,
                    "product_id": PRODUCT_ID, "product_name": PRODUCT_NAME,
                    "state": "ERROR", "valid": false, "license_id": Value::Null,
                    "holder_name": Value::Null, "holder_email": Value::Null, "expires_at": Value::Null,
                    "key_id": Value::Null, "device_fingerprint": fp.fingerprint,
                    "message": format!("Ativação local corrompida ({e}). O arquivo foi preservado; reative com o serial original."),
                    "error_code": "ACTIVATION_CORRUPT", "checked_at": now_rfc3339(),
                    "activated_by_app": true, "activation_source": "serial-local",
                }),
                Some(fp),
            ));
        }
    };
    let serial_text = saved.get("serial").and_then(Value::as_str).unwrap_or("");
    let activated_at = saved
        .get("activated_at")
        .and_then(Value::as_str)
        .unwrap_or("");
    match serial::load_keyring() {
        Err(e) => Some(with_device(
            json!({
                "mode": "serial", "compat_mode": false, "agent_available": false,
                "product_id": PRODUCT_ID, "product_name": PRODUCT_NAME,
                "state": "ERROR", "valid": false, "license_id": saved.get("license_id").cloned().unwrap_or(Value::Null),
                "holder_name": Value::Null, "holder_email": Value::Null, "expires_at": Value::Null,
                "key_id": Value::Null, "device_fingerprint": fp.fingerprint,
                "message": format!("Ativação local inválida: {}", e.message),
                "error_code": e.code, "checked_at": now_rfc3339(), "activated_by_app": true, "activation_source": "serial-local",
            }),
            Some(fp),
        )),
        Ok((keyring, _)) => match serial::verify_serial(serial_text, &keyring, &fp.fingerprint) {
            Ok(v) => Some(with_device(
                serial_active_response(&v, activated_at),
                Some(fp),
            )),
            Err(e) => {
                let state = match e.code {
                    "UNKNOWN_KEY" => "UNKNOWN_KEY",
                    "WRONG_DEVICE" => "WRONG_DEVICE",
                    "REVOKED_KEY" | "NOT_ACTIVE" => "REVOKED",
                    "NOT_LIFETIME" | "BAD_SIGNATURE" | "FORMAT" | "WRONG_PRODUCT" => "INVALID",
                    _ => "ERROR",
                };
                Some(with_device(
                    json!({
                        "mode": "serial", "compat_mode": false, "agent_available": false,
                        "product_id": PRODUCT_ID, "product_name": PRODUCT_NAME,
                        "state": state, "valid": false,
                        "license_id": saved.get("license_id").cloned().unwrap_or(Value::Null),
                        "holder_name": Value::Null, "holder_email": Value::Null, "expires_at": Value::Null,
                        "key_id": saved.get("key_id").cloned().unwrap_or(Value::Null),
                        "device_fingerprint": fp.fingerprint,
                        "message": format!("Ativação local não é mais válida: {}", e.message),
                        "error_code": e.code, "checked_at": now_rfc3339(), "activated_by_app": true, "activation_source": "serial-local",
                    }),
                    Some(fp),
                ))
            }
        },
    }
}

/// Status completo para o Dashboard: verifica a ativação por serial local; se não houver,
/// cai para o modo legado do UOL Agent (compatibilidade com instalações anteriores).
pub fn license_status_in(data_dir: &Path) -> Value {
    let fp = crate::fingerprint::current_fingerprint_in(Some(data_dir)).ok();
    if let Some(fp) = fp.as_ref() {
        if activation_path(data_dir).exists() {
            if let Some(v) = read_activation(data_dir, fp) {
                return v;
            }
        }
    }
    let base = agent_license_status();
    let mut v = with_device(base, fp.as_ref());
    if let Some(obj) = v.as_object_mut() {
        let map: &mut Map<String, Value> = obj;
        map.entry("license_type".to_string()).or_insert(Value::Null);
        map.entry("modality".to_string()).or_insert(Value::Null);
        map.entry("expiration_label".to_string())
            .or_insert(Value::Null);
        map.entry("payment_policy".to_string())
            .or_insert(json!("Pagamento único"));
        map.entry("updates_policy".to_string())
            .or_insert(json!("Atualizações vitalícias gratuitas do mesmo produto"));
        map.entry("serial_activation_supported".to_string())
            .or_insert(json!(true));
        map.entry("has_local_activation".to_string())
            .or_insert(json!(false));
    }
    if let Some(obj) = v.as_object_mut() {
        if obj.get("mode").and_then(Value::as_str) == Some("compatibilidade") {
            obj.insert("has_local_activation".into(), json!(false));
        }
    }
    v
}

/// Estatísticas do keyring para a tela de ativação (sem expor chaves privadas).
pub fn keyring_info() -> Value {
    match serial::load_keyring() {
        Ok((keys, source)) => json!({
            "ok": true,
            "source": source,
            "keys": keys.iter().map(|k| json!({"key_id": k.key_id, "status": k.status})).collect::<Vec<_>>(),
            "count": keys.len(),
        }),
        Err(e) => json!({"ok": false, "code": e.code, "error": e.message, "count": 0}),
    }
}
