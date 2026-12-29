//! Fundação do atualizador: modelo de manifesto assinado (Ed25519) + SHA-256,
//! verificação local e modos de operação. NÃO há cliente HTTP/rede nesta build:
//! `desativada` não faz nenhuma chamada; `assistida`/`manual` apenas reportam que
//! a verificação remota ainda não está habilitada.

use crate::db::{APP_VERSION, PRODUCT_ID};
use ed25519_dalek::{Signature, Signer, SigningKey, Verifier, VerifyingKey};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};

pub const MANIFEST_FORMAT: &str = "korvetlia-update-manifest";
pub const UPDATER_MODE_ENV: &str = "KORVETLIA_UPDATER_MODE";
pub const UPDATER_PUBLIC_KEY_ENV: &str = "KORVETLIA_UPDATER_PUBLIC_KEY";

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum UpdateMode {
    Assistida,
    Manual,
    Desativada,
}

impl UpdateMode {
    pub fn as_str(&self) -> &'static str {
        match self {
            UpdateMode::Assistida => "assistida",
            UpdateMode::Manual => "manual",
            UpdateMode::Desativada => "desativada",
        }
    }
    pub fn parse(s: &str) -> Option<UpdateMode> {
        match s.trim().to_lowercase().as_str() {
            "assistida" => Some(UpdateMode::Assistida),
            "manual" => Some(UpdateMode::Manual),
            "desativada" | "desligada" | "off" => Some(UpdateMode::Desativada),
            _ => None,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct Artifact {
    pub platform: String,
    pub arch: String,
    #[serde(default)]
    pub url: Option<String>,
    pub sha256: String,
    pub size: u64,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct ManifestPayload {
    pub format: String,
    pub manifest_version: u32,
    pub product_id: String,
    pub version: String,
    pub channel: String,
    pub published_at: String,
    #[serde(default)]
    pub notes: String,
    pub artifacts: Vec<Artifact>,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct ManifestSignature {
    pub alg: String,
    pub key_id: String,
    pub value: String,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct SignedManifest {
    #[serde(flatten)]
    pub payload: ManifestPayload,
    pub payload_sha256: String,
    pub signature: ManifestSignature,
}

// --------------------------------------------------------------------- base64 (RFC 4648 padrão, com padding)

const B64: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

pub fn b64_encode(data: &[u8]) -> String {
    let mut out = String::with_capacity(data.len().div_ceil(3) * 4);
    for chunk in data.chunks(3) {
        let b = [
            chunk[0],
            *chunk.get(1).unwrap_or(&0),
            *chunk.get(2).unwrap_or(&0),
        ];
        let n = ((b[0] as u32) << 16) | ((b[1] as u32) << 8) | b[2] as u32;
        out.push(B64[((n >> 18) & 63) as usize] as char);
        out.push(B64[((n >> 12) & 63) as usize] as char);
        out.push(if chunk.len() > 1 {
            B64[((n >> 6) & 63) as usize] as char
        } else {
            '='
        });
        out.push(if chunk.len() > 2 {
            B64[(n & 63) as usize] as char
        } else {
            '='
        });
    }
    out
}

pub fn b64_decode(s: &str) -> Result<Vec<u8>, String> {
    let cleaned: Vec<u8> = s.bytes().filter(|b| !b.is_ascii_whitespace()).collect();
    if cleaned.len() % 4 != 0 {
        return Err("base64 com tamanho inválido".to_string());
    }
    let val = |c: u8| -> Result<u32, String> {
        match c {
            b'A'..=b'Z' => Ok((c - b'A') as u32),
            b'a'..=b'z' => Ok((c - b'a' + 26) as u32),
            b'0'..=b'9' => Ok((c - b'0' + 52) as u32),
            b'+' => Ok(62),
            b'/' => Ok(63),
            _ => Err("caractere base64 inválido".to_string()),
        }
    };
    let mut out = Vec::new();
    for chunk in cleaned.chunks(4) {
        let pad = chunk.iter().filter(|&&c| c == b'=').count();
        if pad > 2 {
            return Err("padding base64 inválido".to_string());
        }
        let mut n = 0u32;
        for (i, &c) in chunk.iter().enumerate() {
            let v = if c == b'=' {
                if i < 4 - pad {
                    return Err("padding base64 inválido".to_string());
                }
                0
            } else {
                if i >= 4 - pad {
                    return Err("padding base64 inválido".to_string());
                }
                val(c)?
            };
            n = (n << 6) | v;
        }
        out.push(((n >> 16) & 0xFF) as u8);
        if pad < 2 {
            out.push(((n >> 8) & 0xFF) as u8);
        }
        if pad < 1 {
            out.push((n & 0xFF) as u8);
        }
    }
    Ok(out)
}

// --------------------------------------------------------------------- canonicalização e chaves

/// Bytes canônicos do payload: JSON compacto UTF-8 com os campos na ordem do schema
/// (sem espaços e sem os campos de assinatura/hash).
pub fn canonical_payload_bytes(payload: &ManifestPayload) -> Vec<u8> {
    serde_json::to_vec(payload).unwrap_or_default()
}

pub fn payload_sha256_hex(payload: &ManifestPayload) -> String {
    sha256_hex(&canonical_payload_bytes(payload))
}

pub fn sha256_hex(bytes: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(bytes);
    hex::encode(h.finalize())
}

/// `key_id = "key_" + 16 primeiros hex de SHA-256(public_key_bytes_32)` (contrato UOL).
pub fn key_id_for(public_key: &[u8; 32]) -> String {
    let h = sha256_hex(public_key);
    format!("key_{}", &h[..16])
}

/// Chave pública de DESENVOLVIMENTO (derivada da seed [7u8; 32]) usada apenas para
/// testes e para a rota de verificação local. Não é uma chave de produção.
pub fn dev_public_key() -> [u8; 32] {
    SigningKey::from_bytes(&[7u8; 32])
        .verifying_key()
        .to_bytes()
}

pub fn public_key_from_env_or_dev() -> ([u8; 32], &'static str) {
    if let Ok(hexkey) = std::env::var(UPDATER_PUBLIC_KEY_ENV) {
        let t = hexkey.trim();
        if t.len() == 64 {
            if let Ok(bytes) = hex::decode(t) {
                if bytes.len() == 32 {
                    let mut k = [0u8; 32];
                    k.copy_from_slice(&bytes);
                    return (k, "env");
                }
            }
        }
    }
    (dev_public_key(), "dev")
}

/// Assina um payload gerando um manifesto completo (usado em testes/ferramentas de build).
pub fn sign_manifest(payload: &ManifestPayload, signing_key: &SigningKey) -> SignedManifest {
    let bytes = canonical_payload_bytes(payload);
    let sig = signing_key.sign(&bytes);
    let pubkey = signing_key.verifying_key().to_bytes();
    SignedManifest {
        payload_sha256: sha256_hex(&bytes),
        signature: ManifestSignature {
            alg: "Ed25519".to_string(),
            key_id: key_id_for(&pubkey),
            value: b64_encode(&sig.to_bytes()),
        },
        payload: payload.clone(),
    }
}

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct VerifyOutcome {
    pub valid: bool,
    pub errors: Vec<String>,
    pub version: Option<String>,
    pub key_id: Option<String>,
}

/// Verifica formato, produto, hash canônico e assinatura Ed25519 do manifesto.
pub fn verify_manifest(
    manifest: &SignedManifest,
    public_key: &[u8; 32],
    expected_product: &str,
) -> VerifyOutcome {
    let mut errors: Vec<String> = Vec::new();
    if manifest.payload.format != MANIFEST_FORMAT {
        errors.push(format!(
            "formato de manifesto inválido: '{}'",
            manifest.payload.format
        ));
    }
    if manifest.payload.manifest_version != 1 {
        errors.push(format!(
            "versão de manifesto não suportada: {}",
            manifest.payload.manifest_version
        ));
    }
    if manifest.payload.product_id != expected_product {
        errors.push(format!(
            "produto do manifesto ('{}') difere de '{}'",
            manifest.payload.product_id, expected_product
        ));
    }
    if manifest.signature.alg != "Ed25519" {
        errors.push(format!(
            "algoritmo de assinatura não suportado: '{}'",
            manifest.signature.alg
        ));
    }
    let bytes = canonical_payload_bytes(&manifest.payload);
    let computed_hash = sha256_hex(&bytes);
    if !computed_hash.eq_ignore_ascii_case(&manifest.payload_sha256) {
        errors.push(format!(
            "payload_sha256 divergente (calculado {computed_hash})"
        ));
    }
    let expected_key_id = key_id_for(public_key);
    if manifest.signature.key_id != expected_key_id {
        errors.push(format!(
            "key_id desconhecido ('{}'; esperado '{expected_key_id}')",
            manifest.signature.key_id
        ));
    }
    match b64_decode(&manifest.signature.value) {
        Ok(sig_bytes) => {
            if sig_bytes.len() != 64 {
                errors.push("assinatura Ed25519 com tamanho inválido".to_string());
            } else {
                let sig_arr: [u8; 64] = sig_bytes.try_into().unwrap();
                let sig = Signature::from_bytes(&sig_arr);
                match VerifyingKey::from_bytes(public_key) {
                    Ok(vk) => {
                        if vk.verify(&bytes, &sig).is_err() {
                            errors.push("assinatura Ed25519 inválida (conteúdo adulterado ou chave incorreta)".to_string());
                        }
                    }
                    Err(e) => errors.push(format!("chave pública inválida: {e}")),
                }
            }
        }
        Err(e) => errors.push(format!("assinatura não é base64 válido: {e}")),
    }
    VerifyOutcome {
        valid: errors.is_empty(),
        errors,
        version: Some(manifest.payload.version.clone()),
        key_id: Some(expected_key_id),
    }
}

impl ManifestPayload {
    pub fn artifact(&self, platform: &str, arch: &str) -> Option<&Artifact> {
        self.artifacts.iter().find(|a| {
            a.platform.eq_ignore_ascii_case(platform) && a.arch.eq_ignore_ascii_case(arch)
        })
    }
}

/// Confere o SHA-256 do artefato baixado contra o hash declarado no manifesto.
pub fn verify_artifact_hash(artifact: &Artifact, actual_sha256: &str) -> bool {
    artifact.sha256.eq_ignore_ascii_case(actual_sha256.trim())
}

// --------------------------------------------------------------------- modos / status

#[derive(Debug, Clone, PartialEq, Serialize)]
#[serde(tag = "result", rename_all = "snake_case")]
pub enum CheckOutcome {
    Desativada { message: String },
    SemRedeNestaBuild { mode: String, message: String },
}

/// Ponto único de entrada para "verificar atualizações". Nesta build não existe
/// cliente de rede: `desativada` retorna imediatamente sem qualquer I/O.
pub fn check_for_updates(mode: UpdateMode) -> CheckOutcome {
    match mode {
        UpdateMode::Desativada => CheckOutcome::Desativada {
            message: "Atualizações desativadas. Nenhuma verificação local ou remota foi realizada.".to_string(),
        },
        other => CheckOutcome::SemRedeNestaBuild {
            mode: other.as_str().to_string(),
            message: "Verificação de atualizações ainda não habilitada nesta build: o cliente de rede e o download de artefatos estão pendentes.".to_string(),
        },
    }
}

pub fn configured_mode() -> (UpdateMode, &'static str) {
    match std::env::var(UPDATER_MODE_ENV) {
        Ok(v) => match UpdateMode::parse(&v) {
            Some(m) => (m, "env"),
            None => (UpdateMode::Desativada, "padrao"),
        },
        Err(_) => (UpdateMode::Desativada, "padrao"),
    }
}

pub fn status_json() -> Value {
    let (mode, source) = configured_mode();
    let (pubkey, key_source) = public_key_from_env_or_dev();
    let outcome = check_for_updates(mode);
    json!({
        "current_version": APP_VERSION,
        "product_id": PRODUCT_ID,
        "mode": mode.as_str(),
        "mode_source": source,
        "supported_modes": ["assistida", "manual", "desativada"],
        "network_enabled": false,
        "update_check_enabled": false,
        "message": "Verificação de atualizações ainda não habilitada nesta build.",
        "check": outcome,
        "verification": {
            "sha256": true,
            "ed25519": true,
            "public_key_id": key_id_for(&pubkey),
            "public_key_source": key_source,
            "note": if key_source == "dev" { "Chave pública de DESENVOLVIMENTO (testes). Não valida releases reais." } else { "Chave pública configurada via KORVETLIA_UPDATER_PUBLIC_KEY." },
        },
        "pending": [
            "Cliente de rede para consultar GitHub Releases / servidor de atualizações",
            "Download e instalação de artefatos por plataforma",
            "Chave pública de produção e keyring de release",
            "Assinatura e empacotamento dos instaladores Windows/macOS/Linux"
        ],
    })
}

/// Verifica um manifesto recebido via JSON (rota /api/updates/verify) com a chave pública configurada.
pub fn verify_json(manifest_json: &Value, artifact_sha256: Option<&str>) -> Value {
    let manifest: SignedManifest = match serde_json::from_value(manifest_json.clone()) {
        Ok(m) => m,
        Err(e) => return json!({"valid": false, "errors": [format!("manifesto inválido: {e}")]}),
    };
    let (pubkey, key_source) = public_key_from_env_or_dev();
    let outcome = verify_manifest(&manifest, &pubkey, PRODUCT_ID);
    let mut errors = outcome.errors.clone();
    if let Some(actual) = artifact_sha256.filter(|s| !s.trim().is_empty()) {
        let known = manifest
            .payload
            .artifacts
            .iter()
            .any(|a| verify_artifact_hash(a, actual));
        if !known {
            errors.push(
                "hash SHA-256 do artefato não corresponde a nenhum artefato do manifesto"
                    .to_string(),
            );
        }
    }
    json!({
        "valid": errors.is_empty(),
        "errors": errors,
        "version": manifest.payload.version,
        "product_id": manifest.payload.product_id,
        "key_id": outcome.key_id,
        "public_key_source": key_source,
    })
}
