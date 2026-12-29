//! Ativação por serial textual UOL (KVS1): `KVS1.<payload_base64url>.<assinatura_base64url>`.
//! O payload é o mesmo objeto `payload` do `.uollic` (JSON canônico `uol-canon-v1`), assinado
//! com Ed25519 pelo License Manager. Este módulo contém apenas chaves públicas de verificação.

use crate::db::{now_rfc3339, PRODUCT_ID};
use crate::fingerprint;
use base64::engine::general_purpose::{STANDARD, URL_SAFE_NO_PAD};
use base64::Engine;
use ed25519_dalek::{Signature, VerifyingKey};
use serde_json::{json, Value};
use std::path::Path;

pub const SERIAL_PREFIX: &str = "KVS1";
pub const KEYRING_ENV: &str = "KORVETLIA_UOL_KEYRING";
pub const EMBEDDED_KEYRING: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/uol-keyring-dev.json"
));

#[derive(Debug, Clone)]
pub struct KeyEntry {
    pub key_id: String,
    pub public_key: [u8; 32],
    pub status: String,
}

#[derive(Debug, Clone)]
pub struct VerifiedSerial {
    pub raw_serial: String,
    pub serial_sha256: String,
    pub license_id: String,
    pub holder_name: String,
    pub holder_email: String,
    pub key_id: String,
    pub device_fingerprint: String,
    pub issued_at: String,
    pub activation_id: String,
    pub features: Vec<String>,
    pub issued_by: String,
    pub license_type: String,
    pub product_id: String,
}

#[derive(Debug, Clone)]
pub struct SerialError {
    pub code: &'static str,
    pub message: String,
}

impl SerialError {
    fn new(code: &'static str, message: impl Into<String>) -> Self {
        SerialError {
            code,
            message: message.into(),
        }
    }
}

fn b64_url_decode(field: &str, value: &str) -> Result<Vec<u8>, SerialError> {
    let cleaned = value.trim().trim_end_matches('=');
    if cleaned.is_empty() {
        return Err(SerialError::new(
            "FORMAT",
            format!("segmento {field} vazio no serial"),
        ));
    }
    URL_SAFE_NO_PAD.decode(cleaned).map_err(|_| {
        SerialError::new(
            "FORMAT",
            format!("segmento {field} do serial não é base64url válido"),
        )
    })
}

/// Carrega o keyring público: env `KORVETLIA_UOL_KEYRING` (arquivo) ou o keyring embutido de desenvolvimento.
pub fn load_keyring() -> Result<(Vec<KeyEntry>, &'static str), SerialError> {
    if let Ok(path) = std::env::var(KEYRING_ENV) {
        let p = path.trim();
        if !p.is_empty() {
            let text = std::fs::read_to_string(Path::new(p)).map_err(|e| {
                SerialError::new(
                    "KEYRING",
                    format!("não foi possível ler o keyring público '{p}': {e}"),
                )
            })?;
            return Ok((parse_keyring(&text)?, "env"));
        }
    }
    Ok((parse_keyring(EMBEDDED_KEYRING)?, "embutido-dev"))
}

fn parse_keyring(text: &str) -> Result<Vec<KeyEntry>, SerialError> {
    let v: Value = serde_json::from_str(text).map_err(|e| {
        SerialError::new("KEYRING", format!("keyring público inválido (JSON): {e}"))
    })?;
    if v.get("format").and_then(Value::as_str) != Some("uol-keyring") {
        return Err(SerialError::new(
            "KEYRING",
            "keyring público com formato inválido (esperado 'uol-keyring')",
        ));
    }
    let arr = v
        .get("keys")
        .and_then(Value::as_array)
        .ok_or_else(|| SerialError::new("KEYRING", "keyring público sem lista 'keys'"))?;
    let mut keys = Vec::new();
    for k in arr {
        let key_id = k
            .get("key_id")
            .and_then(Value::as_str)
            .unwrap_or("")
            .to_string();
        let alg = k.get("alg").and_then(Value::as_str).unwrap_or("");
        let pub_b64 = k.get("public_key").and_then(Value::as_str).unwrap_or("");
        let status = k
            .get("status")
            .and_then(Value::as_str)
            .unwrap_or("")
            .to_string();
        if alg != "Ed25519" || !key_id.starts_with("key_") {
            return Err(SerialError::new(
                "KEYRING",
                "entrada de keyring inválida (algoritmo ou key_id)",
            ));
        }
        let raw = STANDARD.decode(pub_b64).map_err(|_| {
            SerialError::new("KEYRING", format!("chave pública inválida em {key_id}"))
        })?;
        if raw.len() != 32 {
            return Err(SerialError::new(
                "KEYRING",
                format!("chave pública de {key_id} não tem 32 bytes"),
            ));
        }
        let mut pk = [0u8; 32];
        pk.copy_from_slice(&raw);
        keys.push(KeyEntry {
            key_id,
            public_key: pk,
            status,
        });
    }
    Ok(keys)
}

/// Resultado estruturado para a interface (códigos de erro estáveis).
pub fn verify_serial(
    serial_text: &str,
    keyring: &[KeyEntry],
    expected_fingerprint: &str,
) -> Result<VerifiedSerial, SerialError> {
    // Aceita espaços/quebras de linha acidentais e, opcionalmente, o serial entre aspas.
    let cleaned = serial_text
        .trim()
        .trim_matches('"')
        .trim_matches('\'')
        .chars()
        .filter(|c| !c.is_whitespace())
        .collect::<String>();
    if cleaned.is_empty() {
        return Err(SerialError::new("EMPTY", "Informe o serial de licença."));
    }
    let parts: Vec<&str> = cleaned.split('.').collect();
    if parts.len() != 3 || parts[0] != SERIAL_PREFIX || parts[1].is_empty() || parts[2].is_empty() {
        return Err(SerialError::new(
            "FORMAT",
            "Serial inválido: formato esperado KVS1.<payload>.<assinatura>. Verifique se copiou o serial completo.",
        ));
    }
    let payload_bytes = b64_url_decode("payload", parts[1])?;
    let sig_bytes = b64_url_decode("assinatura", parts[2])?;
    if sig_bytes.len() != 64 {
        return Err(SerialError::new(
            "FORMAT",
            "Serial inválido: assinatura com tamanho incorreto.",
        ));
    }
    let payload: Value = serde_json::from_slice(&payload_bytes).map_err(|e| {
        SerialError::new(
            "FORMAT",
            format!("Serial inválido: payload JSON corrompido ({e})."),
        )
    })?;

    let key_id = payload.get("key_id").and_then(Value::as_str).unwrap_or("");
    let entry = keyring
        .iter()
        .find(|k| k.key_id == key_id)
        .ok_or_else(|| SerialError::new("UNKNOWN_KEY", format!("Chave de assinatura desconhecida ({key_id}). Atualize o aplicativo ou contate o suporte.")))?;
    if entry.status == "REVOKED" {
        return Err(SerialError::new(
            "REVOKED_KEY",
            "A chave que assinou este serial foi revogada. Contate o suporte.",
        ));
    }
    let vk = VerifyingKey::from_bytes(&entry.public_key)
        .map_err(|_| SerialError::new("KEYRING", "Chave pública inválida no keyring."))?;
    let sig_arr: [u8; 64] = sig_bytes
        .try_into()
        .map_err(|_| SerialError::new("FORMAT", "Assinatura inválida."))?;
    let sig = Signature::from_bytes(&sig_arr);
    vk.verify_strict(&payload_bytes, &sig).map_err(|_| {
        SerialError::new(
            "BAD_SIGNATURE",
            "Assinatura digital inválida: o serial foi alterado ou corrompido.",
        )
    })?;

    let product_id = payload
        .get("product_id")
        .and_then(Value::as_str)
        .unwrap_or("");
    if product_id != PRODUCT_ID {
        return Err(SerialError::new(
            "WRONG_PRODUCT",
            format!("Este serial pertence a outro produto ('{product_id}'), não a '{PRODUCT_ID}'."),
        ));
    }
    let license_type = payload
        .get("license_type")
        .and_then(Value::as_str)
        .unwrap_or("");
    if license_type != "PERPETUAL" {
        return Err(SerialError::new(
            "NOT_LIFETIME",
            "Este serial não corresponde a uma licença vitalícia (PERPETUAL).",
        ));
    }
    if !payload
        .get("expires_at")
        .map(Value::is_null)
        .unwrap_or(true)
    {
        return Err(SerialError::new(
            "NOT_LIFETIME",
            "Licença vitalícia não pode conter data de expiração.",
        ));
    }
    let status = payload.get("status").and_then(Value::as_str).unwrap_or("");
    if status != "ACTIVE" {
        let msg = match status {
            "SUSPENDED" => "Licença suspensa. Contate o suporte.",
            "REVOKED" => "Licença revogada. Contate o suporte.",
            "REPLACED" => "Licença substituída por outra ativação. Use o serial mais recente ou contate o suporte.",
            "CANCELLED" => "Licença cancelada. Contate o suporte.",
            "PENDING" => "Licença ainda não ativada pelo administrador. Contate o suporte.",
            _ => "Licença não está ativa.",
        };
        return Err(SerialError::new("NOT_ACTIVE", msg));
    }
    let fp_alg = payload
        .get("fingerprint_algorithm")
        .and_then(Value::as_str)
        .unwrap_or("");
    if fp_alg != fingerprint::ALGORITHM {
        return Err(SerialError::new(
            "UNSUPPORTED_FINGERPRINT",
            "Algoritmo de fingerprint do serial não suportado.",
        ));
    }
    let serial_fp = payload
        .get("device_fingerprint")
        .and_then(Value::as_str)
        .unwrap_or("");
    if serial_fp != expected_fingerprint {
        return Err(SerialError::new(
            "WRONG_DEVICE",
            "Este serial está vinculado a outro dispositivo. Copie o código do dispositivo desta máquina e solicite ao administrador uma nova emissão/ajuste autorizado.",
        ));
    }
    let license_id = payload
        .get("license_id")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    if license_id.is_empty() {
        return Err(SerialError::new(
            "FORMAT",
            "Serial sem identificador de licença.",
        ));
    }
    let holder = payload.get("holder").cloned().unwrap_or(Value::Null);
    let holder_name = holder
        .get("name")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    let holder_email = holder
        .get("email")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    let features: Vec<String> = payload
        .get("features")
        .and_then(Value::as_array)
        .map(|a| {
            a.iter()
                .filter_map(|x| x.as_str().map(str::to_string))
                .collect()
        })
        .unwrap_or_default();
    if features.is_empty() {
        return Err(SerialError::new(
            "FORMAT",
            "Serial sem componentes/recursos autorizados.",
        ));
    }
    let issued_at = payload
        .get("issued_at")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    let activation_id = payload
        .get("activation_id")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    let issued_by = payload
        .get("issued_by")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    let serial_sha256 = hex::encode(<sha2::Sha256 as sha2::Digest>::digest(cleaned.as_bytes()));
    Ok(VerifiedSerial {
        raw_serial: cleaned,
        serial_sha256,
        license_id,
        holder_name,
        holder_email,
        key_id: key_id.to_string(),
        device_fingerprint: serial_fp.to_string(),
        issued_at,
        activation_id,
        features,
        issued_by,
        license_type: license_type.to_string(),
        product_id: product_id.to_string(),
    })
}

/// Campos de exibição da licença ativada (Minha Licença).
pub fn components_label(features: &[String]) -> Vec<String> {
    let mut out = Vec::new();
    for f in features {
        let label = match f.as_str() {
            "suite" => "Korvetlia Suite (Dashboard + planilhas ODS/XLSX)",
            "spreadsheet" => "Planilha completa ODS/XLSX",
            "dashboard" => "Dashboard desktop",
            "updates" | "updates_vitalicias" => {
                "Atualizações vitalícias gratuitas do mesmo produto"
            }
            other => other,
        };
        if !out.iter().any(|x| x == label) {
            out.push(label.to_string());
        }
    }
    out
}

pub fn serial_error_json(e: &SerialError) -> Value {
    json!({ "ok": false, "code": e.code, "error": e.message, "checked_at": now_rfc3339() })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_garbage_and_wrong_prefix() {
        let kr = parse_keyring(EMBEDDED_KEYRING).unwrap();
        assert_eq!(verify_serial("", &kr, "x").unwrap_err().code, "EMPTY");
        assert_eq!(verify_serial("abc", &kr, "x").unwrap_err().code, "FORMAT");
        assert_eq!(
            verify_serial("KVS2.aaa.bbb", &kr, "x").unwrap_err().code,
            "FORMAT"
        );
    }
}
