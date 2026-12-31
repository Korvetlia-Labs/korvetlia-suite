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
/// Licença única do titular: válida em todos os dispositivos/plataformas.
pub const TITULAR_FINGERPRINT: &str = "*";
pub const TITULAR_FINGERPRINT_ALGORITHM: &str = "uol-any-device-v1";
pub const KEYRING_ENV: &str = "KORVETLIA_UOL_KEYRING";
pub const EMBEDDED_KEYRING: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/uol-keyring.json"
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

/// Carrega o keyring público: env `KORVETLIA_UOL_KEYRING` (arquivo) ou o keyring público embutido.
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
    Ok((parse_keyring(EMBEDDED_KEYRING)?, "embutido"))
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
        // Garante que o keyring não foi adulterado: key_id derivado da chave pública.
        let digest = <sha2::Sha256 as sha2::Digest>::digest(pk);
        let expected_key_id = format!("key_{}", &hex::encode(digest)[..16]);
        if key_id != expected_key_id {
            return Err(SerialError::new(
                "KEYRING",
                format!("key_id {key_id} não confere com a chave pública ({expected_key_id})"),
            ));
        }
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
    let upper = cleaned.to_ascii_uppercase();
    if upper.starts_with("ACT-") {
        return Err(SerialError::new(
            "FORMAT",
            "Você colou um ID de ativação (ACT-...), que não é o serial de licença. O serial correto começa com KVS1. e é longo (payload + assinatura Ed25519). No Korvetlia Suite License Manager, abra Licenças > Detalhes da licença > Copiar serial KVS1.",
        ));
    }
    if upper.starts_with("LIC-") {
        return Err(SerialError::new(
            "FORMAT",
            "Você colou um ID de licença (LIC-...), que não é o serial de ativação. O serial correto começa com KVS1. e é longo (payload + assinatura Ed25519). No Korvetlia Suite License Manager, abra Licenças > Detalhes da licença > Copiar serial KVS1.",
        ));
    }
    if upper.starts_with("REQ-") {
        return Err(SerialError::new(
            "FORMAT",
            "Você colou um ID de solicitação (REQ-...), que não é o serial de licença. Use o serial KVS1 obtido em Licenças > Detalhes da licença > Copiar serial KVS1.",
        ));
    }
    let parts: Vec<&str> = cleaned.split('.').collect();
    if cleaned.starts_with(SERIAL_PREFIX) && parts.len() != 3 {
        return Err(SerialError::new(
            "FORMAT",
            "Serial KVS1 incompleto: são necessários 3 segmentos no formato KVS1.<payload>.<assinatura>. Copie o serial completo pelo botão Copiar serial KVS1 no License Manager.",
        ));
    }
    if parts.len() != 3 || parts[0] != SERIAL_PREFIX || parts[1].is_empty() || parts[2].is_empty() {
        return Err(SerialError::new(
            "FORMAT",
            "Serial inválido: formato esperado KVS1.<payload>.<assinatura>. Verifique se copiou o serial completo (não use os IDs ACT-... ou LIC-... do painel administrativo).",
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
        .ok_or_else(|| {
            let trusted: Vec<&str> = keyring
                .iter()
                .filter(|k| matches!(k.status.as_str(), "ACTIVE" | "RETIRED"))
                .map(|k| k.key_id.as_str())
                .collect();
            SerialError::new(
                "UNKNOWN_KEY",
                format!(
                    "Chave de assinatura desconhecida ({key_id}). Este aplicativo confia em: {}. O serial foi emitido por outra instalação/chave do License Manager (não use uma chave local diferente da de produção) ou o aplicativo precisa ser atualizado com o keyring público correspondente. No License Manager, confira a chave ativa em Chaves de assinatura e use o banco de produção com o keyring compatível.",
                    if trusted.is_empty() { "(nenhuma chave confiável)".to_string() } else { trusted.join(", ") }
                ),
            )
        })?;
    // Somente ACTIVE e RETIRED validam (mesma regra do License Manager); REVOKED
    // ou qualquer estado desconhecido é rejeitado por segurança.
    if entry.status == "REVOKED" {
        return Err(SerialError::new(
            "REVOKED_KEY",
            "A chave que assinou este serial foi revogada. Contate o suporte.",
        ));
    }
    if !matches!(entry.status.as_str(), "ACTIVE" | "RETIRED") {
        return Err(SerialError::new(
            "REVOKED_KEY",
            "A chave que assinou este serial não está ativa/retirada válida. Contate o suporte.",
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
    let serial_fp = payload
        .get("device_fingerprint")
        .and_then(Value::as_str)
        .unwrap_or("");
    let legacy_ok = fp_alg == fingerprint::ALGORITHM
        && serial_fp.len() == 64
        && serial_fp
            .chars()
            .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase());
    let titular_ok = fp_alg == TITULAR_FINGERPRINT_ALGORITHM && serial_fp == TITULAR_FINGERPRINT;
    if !legacy_ok && !titular_ok {
        return Err(SerialError::new(
            "UNSUPPORTED_FINGERPRINT",
            "Escopo/algoritmo de licença do serial não suportado.",
        ));
    }
    // Regra comercial: uma compra, uma licença, um único serial do titular,
    // utilizável em todos os dispositivos e plataformas, sem limite quantitativo.
    // O Computer ID local não restringe mais a ativação; a integridade continua
    // garantida pela assinatura Ed25519 do payload (que inclui o titular).
    let _ = expected_fingerprint;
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

    #[test]
    fn administrative_ids_are_rejected_with_clear_guidance() {
        let kr = parse_keyring(EMBEDDED_KEYRING).unwrap();
        let act = verify_serial("ACT-97e3341d-866a-4995-98c4-bf284b5361f4", &kr, "x").unwrap_err();
        assert_eq!(act.code, "FORMAT");
        assert!(act.message.contains("ID de ativação"), "{}", act.message);
        assert!(act.message.contains("KVS1"), "{}", act.message);
        assert!(
            act.message.contains("Copiar serial KVS1"),
            "{}",
            act.message
        );

        let lic = verify_serial("LIC-ABCDEF123456", &kr, "x").unwrap_err();
        assert_eq!(lic.code, "FORMAT");
        assert!(lic.message.contains("ID de licença"), "{}", lic.message);

        let req = verify_serial("REQ-0f8fad5b-d9cb-469f-a165-70867728950e", &kr, "x").unwrap_err();
        assert_eq!(req.code, "FORMAT");
        assert!(req.message.contains("ID de solicitação"), "{}", req.message);

        let trunc = verify_serial("KVS1.eyJhIjoxfQ", &kr, "x").unwrap_err();
        assert_eq!(trunc.code, "FORMAT");
        assert!(trunc.message.contains("incompleto"), "{}", trunc.message);
    }

    #[test]
    fn rejects_keyring_with_mismatched_key_id() {
        let bad = r#"{"format":"uol-keyring","version":1,"keys":[{"key_id":"key_0000000000000000","alg":"Ed25519","public_key":"RGZV4fxaKy/GPKTCGMuL2j6eZEYTaa6qv0KVxJertjI=","status":"ACTIVE"}]}"#;
        assert_eq!(parse_keyring(bad).unwrap_err().code, "KEYRING");
        // Chave real com key_id correto continua válida.
        assert_eq!(parse_keyring(EMBEDDED_KEYRING).unwrap().len(), 1);
    }
}
