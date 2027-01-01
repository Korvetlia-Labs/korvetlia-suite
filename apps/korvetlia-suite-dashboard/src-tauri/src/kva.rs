//! Licenciamento offline v2 do Dashboard: KVS2 (licença comercial), KVR
//! (solicitação exclusiva da instalação), KVA (autorização Ed25519 individual)
//! e KRL (lista de revogação offline). Somente chaves públicas são embutidas.

use crate::db::{now_rfc3339, PRODUCT_ID, PRODUCT_NAME};
use crate::error::{AppError, AppResult};
use crate::fingerprint;
use base64::engine::general_purpose::{STANDARD, URL_SAFE_NO_PAD};
use base64::Engine;
use ed25519_dalek::{Signature, Signer, SigningKey, VerifyingKey};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::path::{Path, PathBuf};

pub const KVS_PREFIX: &str = "KVS2";
pub const KVR_FORMAT: &str = "kvr-installation-request";
pub const KVA_FORMAT: &str = "kva-authorization";
pub const KRL_FORMAT: &str = "kvr-revocation-list";
pub const KVA_VERSION: u32 = 2;
pub const KEYRING_ENV: &str = "KORVETLIA_KVA_KEYRING";
pub const EMBEDDED_KEYRING: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/dashboard/kva-keyring.json"
));
pub const INSTALLATION_FILE: &str = "installation.json";
pub const PENDING_REQUEST_FILE: &str = "pending-request.json";
pub const REVOCATION_FILE: &str = "revocation-list.json";
pub const MAX_INSTALLATIONS_LIMIT: u32 = 100;

// ---------------------------------------------------------------------------
// Erros com códigos estáveis
// ---------------------------------------------------------------------------

#[derive(Debug, Clone)]
pub struct KvaError {
    pub code: &'static str,
    pub message: String,
}

impl KvaError {
    pub fn new(code: &'static str, message: impl Into<String>) -> Self {
        KvaError {
            code,
            message: message.into(),
        }
    }
    pub fn app(self) -> AppError {
        AppError::validation(self.message).with_details(json!({ "code": self.code }))
    }
}

// ---------------------------------------------------------------------------
// Canonicalização uol-canon-v1 (mesmas regras do License Manager)
// ---------------------------------------------------------------------------

fn canonical_write(value: &Value, out: &mut String) -> Result<(), KvaError> {
    match value {
        Value::Null => out.push_str("null"),
        Value::Bool(true) => out.push_str("true"),
        Value::Bool(false) => out.push_str("false"),
        Value::Number(n) => {
            if let Some(i) = n.as_i64() {
                out.push_str(&i.to_string());
            } else if let Some(u) = n.as_u64() {
                out.push_str(&u.to_string());
            } else {
                return Err(KvaError::new(
                    "FORMAT",
                    format!("número não inteiro não suportado no canônico: {n}"),
                ));
            }
        }
        Value::String(s) => canonical_write_string(s, out),
        Value::Array(items) => {
            out.push('[');
            for (idx, item) in items.iter().enumerate() {
                if idx > 0 {
                    out.push(',');
                }
                canonical_write(item, out)?;
            }
            out.push(']');
        }
        Value::Object(map) => {
            let mut keys: Vec<&String> = map.keys().collect();
            keys.sort();
            out.push('{');
            for (idx, key) in keys.iter().enumerate() {
                if idx > 0 {
                    out.push(',');
                }
                canonical_write_string(key, out);
                out.push(':');
                canonical_write(&map[*key], out)?;
            }
            out.push('}');
        }
    }
    Ok(())
}

fn canonical_write_string(s: &str, out: &mut String) {
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\u{0008}' => out.push_str("\\b"),
            '\u{000C}' => out.push_str("\\f"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str("\\u00");
                const HEX: &[u8; 16] = b"0123456789abcdef";
                let v = c as u32;
                out.push(HEX[((v >> 4) & 0xF) as usize] as char);
                out.push(HEX[(v & 0xF) as usize] as char);
            }
            c => out.push(c),
        }
    }
    out.push('"');
}

pub fn canonicalize(value: &Value) -> Result<String, KvaError> {
    let mut out = String::new();
    canonical_write(value, &mut out)?;
    Ok(out)
}

fn canon_bytes_of<T: Serialize>(value: &T) -> Result<Vec<u8>, KvaError> {
    let v = serde_json::to_value(value)
        .map_err(|e| KvaError::new("FORMAT", format!("falha ao serializar: {e}")))?;
    Ok(canonicalize(&v)?.into_bytes())
}

fn sha256_hex(bytes: &[u8]) -> String {
    hex::encode(Sha256::digest(bytes))
}

// ---------------------------------------------------------------------------
// Utilidades de validação
// ---------------------------------------------------------------------------

fn is_lower_hex(value: &str, len: usize) -> bool {
    value.len() == len
        && value
            .bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

fn is_valid_key_id(value: &str) -> bool {
    value.len() == 20 && value.starts_with("key_") && is_lower_hex(&value[4..], 16)
}

fn is_valid_license_id(value: &str) -> bool {
    value.len() == 16
        && value.starts_with("LIC-")
        && value[4..]
            .bytes()
            .all(|b| b.is_ascii_digit() || (b'A'..=b'F').contains(&b))
}

fn is_valid_slug(value: &str) -> bool {
    let len_ok = (2..=64).contains(&value.len());
    let edge = |c: Option<char>| {
        c.map(|c| c.is_ascii_lowercase() || c.is_ascii_digit())
            .unwrap_or(false)
    };
    len_ok
        && edge(value.chars().next())
        && edge(value.chars().last())
        && value
            .chars()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-')
}

fn is_valid_platform(value: &str) -> bool {
    matches!(value, "linux" | "windows" | "macos" | "android" | "ios")
}

fn is_valid_timestamp(value: &str) -> bool {
    if value.len() != 20 || !value.ends_with('Z') {
        return false;
    }
    chrono::NaiveDateTime::parse_from_str(value, "%Y-%m-%dT%H:%M:%SZ").is_ok()
}

fn now_utc() -> String {
    chrono::Utc::now().format("%Y-%m-%dT%H:%M:%SZ").to_string()
}

fn is_valid_uuid_prefixed(value: &str, prefix: &str) -> bool {
    let Some(rest) = value.strip_prefix(prefix) else {
        return false;
    };
    let b = rest.as_bytes();
    if b.len() != 36 {
        return false;
    }
    let hyphens = [8usize, 13, 18, 23];
    for (i, c) in b.iter().enumerate() {
        if hyphens.contains(&i) {
            if *c != b'-' {
                return false;
            }
        } else if !c.is_ascii_hexdigit() || c.is_ascii_uppercase() {
            return false;
        }
    }
    b[14] == b'4' && matches!(b[19], b'8' | b'9' | b'a' | b'b')
}

fn random_bytes<const N: usize>() -> Result<[u8; N], KvaError> {
    let mut out = [0u8; N];
    getrandom::getrandom(&mut out)
        .map_err(|e| KvaError::new("RANDOM", format!("falha ao gerar aleatoriedade: {e}")))?;
    Ok(out)
}

fn new_uuid_prefixed(prefix: &str) -> Result<String, KvaError> {
    let mut b = random_bytes::<16>()?;
    b[6] = (b[6] & 0x0f) | 0x40;
    b[8] = (b[8] & 0x3f) | 0x80;
    let h = hex::encode(b);
    Ok(format!(
        "{prefix}-{}-{}-{}-{}-{}",
        &h[0..8],
        &h[8..12],
        &h[12..16],
        &h[16..20],
        &h[20..32]
    ))
}

fn installation_id_from_public_key(pk: &[u8; 32]) -> String {
    hex::encode(&Sha256::digest(pk)[..16])
}

// ---------------------------------------------------------------------------
// Keyring público
// ---------------------------------------------------------------------------

#[derive(Debug, Clone)]
pub struct KeyEntry {
    pub key_id: String,
    pub public_key: [u8; 32],
    pub status: String,
}

pub fn load_keyring() -> Result<(Vec<KeyEntry>, String), KvaError> {
    if let Ok(path) = std::env::var(KEYRING_ENV) {
        let p = path.trim();
        if !p.is_empty() {
            let text = std::fs::read_to_string(Path::new(p)).map_err(|e| {
                KvaError::new(
                    "KEYRING",
                    format!("não foi possível ler o keyring público '{p}': {e}"),
                )
            })?;
            return Ok((parse_keyring(&text)?, "env".into()));
        }
    }
    Ok((parse_keyring(EMBEDDED_KEYRING)?, "embutido".into()))
}

pub fn parse_keyring(text: &str) -> Result<Vec<KeyEntry>, KvaError> {
    let v: Value = serde_json::from_str(text)
        .map_err(|e| KvaError::new("KEYRING", format!("keyring público inválido (JSON): {e}")))?;
    if v.get("format").and_then(Value::as_str) != Some("uol-keyring") {
        return Err(KvaError::new(
            "KEYRING",
            "keyring público com formato inválido (esperado 'uol-keyring')",
        ));
    }
    let arr = v
        .get("keys")
        .and_then(Value::as_array)
        .ok_or_else(|| KvaError::new("KEYRING", "keyring público sem lista 'keys'"))?;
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
        if alg != "Ed25519" || !is_valid_key_id(&key_id) {
            return Err(KvaError::new(
                "KEYRING",
                "entrada de keyring inválida (algoritmo ou key_id)",
            ));
        }
        let raw = STANDARD
            .decode(pub_b64)
            .map_err(|_| KvaError::new("KEYRING", format!("chave pública inválida em {key_id}")))?;
        if raw.len() != 32 {
            return Err(KvaError::new(
                "KEYRING",
                format!("chave pública de {key_id} não tem 32 bytes"),
            ));
        }
        let mut pk = [0u8; 32];
        pk.copy_from_slice(&raw);
        let digest = Sha256::digest(pk);
        let expected = format!("key_{}", &hex::encode(digest)[..16]);
        if key_id != expected {
            return Err(KvaError::new(
                "KEYRING",
                format!("key_id {key_id} não confere com a chave pública ({expected})"),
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

fn b64_32(field: &str, value: &str, code: &'static str) -> Result<[u8; 32], KvaError> {
    let raw = STANDARD
        .decode(value)
        .map_err(|_| KvaError::new(code, format!("{field}: base64 inválido")))?;
    raw.try_into().map_err(|_| {
        KvaError::new(
            code,
            format!("{field}: tamanho inválido (esperado 32 bytes)"),
        )
    })
}

fn b64_64(field: &str, value: &str) -> Result<[u8; 64], KvaError> {
    let raw = STANDARD
        .decode(value)
        .map_err(|_| KvaError::new("FORMAT", format!("{field}: base64 inválido")))?;
    raw.try_into()
        .map_err(|_| KvaError::new("FORMAT", format!("{field}: assinatura deve ter 64 bytes")))
}

fn verify_sig(
    keyring: &[KeyEntry],
    key_id: &str,
    message: &[u8],
    sig_b64: &str,
) -> Result<&'static str, KvaError> {
    let entry = keyring.iter().find(|k| k.key_id == key_id).ok_or_else(|| {
        KvaError::new(
            "UNKNOWN_KEY",
            format!(
                "Não foi possível validar esta licença porque o aplicativo não reconhece a chave que a assinou. Verifique se está usando uma versão atualizada do aplicativo ou entre em contato com o suporte. (Detalhe técnico: chave desconhecida {key_id}; chaves confiáveis neste keyring: {}.)",
                if keyring.is_empty() {
                    "(nenhuma)".to_string()
                } else {
                    keyring
                        .iter()
                        .map(|k| format!("{} [{}]", k.key_id, k.status))
                        .collect::<Vec<_>>()
                        .join(", ")
                }
            ),
        )
    })?;
    if entry.status == "REVOKED" || !matches!(entry.status.as_str(), "ACTIVE" | "RETIRED") {
        return Err(KvaError::new(
            "REVOKED_KEY",
            "Não foi possível validar esta licença porque a chave que a assinou foi revogada por segurança. Solicite ao administrador uma nova licença/atualização emitida com a chave ativa atual ou entre em contato com o suporte.",
        ));
    }
    let vk = VerifyingKey::from_bytes(&entry.public_key)
        .map_err(|_| KvaError::new("KEYRING", "chave pública inválida no keyring"))?;
    let sig_arr = b64_64("signature", sig_b64)?;
    let sig = Signature::from_bytes(&sig_arr);
    vk.verify_strict(message, &sig).map_err(|_| {
        KvaError::new(
            "BAD_SIGNATURE",
            "Assinatura digital inválida: o artefato foi alterado, corrompido ou emitido por outra chave.",
        )
    })?;
    Ok("ok")
}

// ---------------------------------------------------------------------------
// Estruturas dos formatos
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SignatureBlock {
    pub alg: String,
    pub key_id: String,
    pub value: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct KvsPayload {
    pub format: String,
    pub version: u32,
    pub license_id: String,
    pub product_id: String,
    pub product_name: String,
    pub holder_name: String,
    pub holder_email: String,
    pub license_type: String,
    pub expires_at: Option<String>,
    pub features: Vec<String>,
    pub max_installations: u32,
    pub issued_at: String,
    pub key_id: String,
    pub issued_by: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct HardwareInfo {
    pub platform: String,
    pub algorithm: String,
    pub fingerprint: String,
    pub machine_id_sha256: Option<String>,
    pub product_uuid_sha256: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct InstallationRequestPayload {
    pub request_id: String,
    pub created_at: String,
    pub product_id: String,
    pub product_version: String,
    pub installation_id: String,
    pub installation_public_key: String,
    pub hardware: HardwareInfo,
    pub license_id: String,
    pub license_serial_sha256: String,
    pub nonce: String,
    pub key_id: String,
    pub app_version: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct InstallationRequestFile {
    pub format: String,
    pub version: u32,
    pub alg: String,
    pub payload: InstallationRequestPayload,
    pub payload_sha256: String,
    pub signature: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct AuthorizationPayload {
    pub format: String,
    pub version: u32,
    pub authorization_id: String,
    pub license_id: String,
    pub product_id: String,
    pub product_name: String,
    pub holder_name: String,
    pub holder_email: String,
    pub license_type: String,
    pub license_expires_at: Option<String>,
    pub features: Vec<String>,
    pub max_installations: u32,
    pub installation_id: String,
    pub installation_public_key: String,
    pub hardware: HardwareInfo,
    pub request_id: String,
    pub request_sha256: String,
    pub issued_at: String,
    pub issued_by: String,
    pub key_id: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct AuthorizationFile {
    pub format: String,
    pub version: u32,
    pub alg: String,
    pub payload: AuthorizationPayload,
    pub payload_sha256: String,
    pub signature: SignatureBlock,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RevocationEntry {
    pub authorization_id: Option<String>,
    pub license_id: Option<String>,
    pub revoked_at: String,
    pub reason: String,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RevocationListPayload {
    pub format: String,
    pub version: u32,
    pub issued_at: String,
    pub sequence: u64,
    pub key_id: String,
    pub entries: Vec<RevocationEntry>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct RevocationListFile {
    pub format: String,
    pub version: u32,
    pub payload: RevocationListPayload,
    pub payload_sha256: String,
    pub signature: SignatureBlock,
}

// ---------------------------------------------------------------------------
// Identidade da instalação (chave Ed25519 exclusiva + persistida 0600)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone)]
pub struct InstallationIdentity {
    pub installation_id: String,
    pub public_key: [u8; 32],
    pub public_key_b64: String,
    pub seed: [u8; 32],
    pub platform: String,
    pub created_at: String,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct InstallationFile {
    format: String,
    version: u32,
    created_at: String,
    platform: String,
    alg: String,
    seed_base64: String,
    public_key: String,
    installation_id: String,
}

pub fn license_dir(data_dir: &Path) -> PathBuf {
    data_dir.join("license")
}

pub fn installation_path(data_dir: &Path) -> PathBuf {
    license_dir(data_dir).join(INSTALLATION_FILE)
}

pub fn activation_path(data_dir: &Path) -> PathBuf {
    license_dir(data_dir).join("activation.json")
}

pub fn revocation_list_path(data_dir: &Path) -> PathBuf {
    license_dir(data_dir).join(REVOCATION_FILE)
}

fn write_private_file(dir: &Path, path: &Path, bytes: &[u8]) -> Result<(), KvaError> {
    std::fs::create_dir_all(dir).map_err(|e| {
        KvaError::new(
            "IO",
            format!("não foi possível criar pasta de licença: {e}"),
        )
    })?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = std::fs::set_permissions(dir, std::fs::Permissions::from_mode(0o700));
    }
    let tmp = path.with_extension(format!("tmp-{}", std::process::id()));
    {
        use std::io::Write;
        #[cfg(unix)]
        use std::os::unix::fs::OpenOptionsExt;
        let mut opts = std::fs::OpenOptions::new();
        opts.write(true).create(true).truncate(true);
        #[cfg(unix)]
        opts.mode(0o600);
        let mut f = opts.open(&tmp).map_err(|e| {
            KvaError::new("IO", format!("não foi possível gravar arquivo local: {e}"))
        })?;
        f.write_all(bytes).map_err(|e| {
            KvaError::new("IO", format!("não foi possível gravar arquivo local: {e}"))
        })?;
        f.sync_all().map_err(|e| {
            KvaError::new(
                "IO",
                format!("não foi possível sincronizar arquivo local: {e}"),
            )
        })?;
    }
    std::fs::rename(&tmp, path).map_err(|e| {
        KvaError::new(
            "IO",
            format!("não foi possível finalizar arquivo local: {e}"),
        )
    })?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = std::fs::set_permissions(path, std::fs::Permissions::from_mode(0o600));
    }
    Ok(())
}

/// Lê a identidade existente; `None` se ainda não foi criada.
pub fn read_installation(data_dir: &Path) -> Result<Option<InstallationIdentity>, KvaError> {
    let path = installation_path(data_dir);
    let text = match std::fs::read_to_string(&path) {
        Ok(t) => t,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(None),
        Err(e) => {
            return Err(KvaError::new(
                "INSTALLATION_READ",
                format!("não foi possível ler a identidade da instalação: {e}"),
            ))
        }
    };
    let file: InstallationFile = serde_json::from_str(&text).map_err(|e| {
        KvaError::new(
            "INSTALLATION_CORRUPT",
            format!("identidade da instalação corrompida: {e}. Preserve/remova o arquivo license/installation.json com cuidado."),
        )
    })?;
    if file.format != "korvetlia-installation-v2" || file.version != 2 || file.alg != "Ed25519" {
        return Err(KvaError::new(
            "INSTALLATION_CORRUPT",
            "identidade da instalação com formato inválido",
        ));
    }
    let seed_vec = STANDARD
        .decode(&file.seed_base64)
        .map_err(|_| KvaError::new("INSTALLATION_CORRUPT", "semente da instalação inválida"))?;
    let seed: [u8; 32] = seed_vec.try_into().map_err(|_| {
        KvaError::new(
            "INSTALLATION_CORRUPT",
            "semente da instalação com tamanho inválido",
        )
    })?;
    let sk = SigningKey::from_bytes(&seed);
    let pk = sk.verifying_key().to_bytes();
    let pk_b64 = STANDARD.encode(pk);
    let derived_id = installation_id_from_public_key(&pk);
    if file.public_key != pk_b64 || file.installation_id != derived_id {
        return Err(KvaError::new(
            "INSTALLATION_CORRUPT",
            "identidade da instalação inconsistente (chave pública/ID não conferem)",
        ));
    }
    Ok(Some(InstallationIdentity {
        installation_id: derived_id,
        public_key: pk,
        public_key_b64: pk_b64,
        seed,
        platform: file.platform,
        created_at: file.created_at,
    }))
}

/// Obtém ou cria a identidade exclusiva desta instalação.
pub fn ensure_installation(data_dir: &Path) -> Result<InstallationIdentity, KvaError> {
    if let Some(id) = read_installation(data_dir)? {
        return Ok(id);
    }
    let seed = random_bytes::<32>()?;
    let sk = SigningKey::from_bytes(&seed);
    let pk = sk.verifying_key().to_bytes();
    let pk_b64 = STANDARD.encode(pk);
    let installation_id = installation_id_from_public_key(&pk);
    let platform = fingerprint::detect_platform().to_string();
    let created_at = now_utc();
    let file = InstallationFile {
        format: "korvetlia-installation-v2".into(),
        version: 2,
        created_at: created_at.clone(),
        platform: platform.clone(),
        alg: "Ed25519".into(),
        seed_base64: STANDARD.encode(seed),
        public_key: pk_b64.clone(),
        installation_id: installation_id.clone(),
    };
    let bytes = serde_json::to_vec_pretty(&file).map_err(|e| {
        KvaError::new(
            "INSTALLATION",
            format!("falha ao serializar identidade: {e}"),
        )
    })?;
    let dir = license_dir(data_dir);
    write_private_file(&dir, &installation_path(data_dir), &bytes)?;
    Ok(InstallationIdentity {
        installation_id,
        public_key: pk,
        public_key_b64: pk_b64,
        seed,
        platform,
        created_at,
    })
}

// ---------------------------------------------------------------------------
// Verificações criptográficas
// ---------------------------------------------------------------------------

pub fn decode_kvs_serial(serial: &str) -> Result<(KvsPayload, Vec<u8>, [u8; 64]), KvaError> {
    let cleaned: String = serial
        .trim()
        .trim_matches('"')
        .trim_matches('\'')
        .chars()
        .filter(|c| !c.is_whitespace())
        .collect();
    if cleaned.is_empty() {
        return Err(KvaError::new("EMPTY", "Informe o serial KVS2."));
    }
    let upper = cleaned.to_ascii_uppercase();
    if upper.starts_with("KVS1.") {
        return Err(KvaError::new(
            "LEGACY_FORMAT",
            "Serial KVS1 legado não é aceito na versão 0.5.0: ele autorizava instalações ilimitadas. Peça ao License Manager um serial KVS2 da chave ativa, gere a solicitação KVR e receba uma autorização KVA individual.",
        ));
    }
    if upper.starts_with("ACT-")
        || upper.starts_with("LIC-")
        || upper.starts_with("REQ-")
        || upper.starts_with("KVR-")
    {
        return Err(KvaError::new(
            "FORMAT",
            "Você colou um identificador administrativo (ACT-/LIC-/REQ-/KVR-), que não é o serial comercial. O serial correto começa com KVS2. No License Manager, use Licenças → Detalhes → Serial KVS2.",
        ));
    }
    let parts: Vec<&str> = cleaned.split('.').collect();
    if cleaned.starts_with(KVS_PREFIX) && parts.len() != 3 {
        return Err(KvaError::new(
            "FORMAT",
            "Serial KVS2 incompleto: são necessários 3 segmentos no formato KVS2.<payload>.<assinatura>.",
        ));
    }
    if parts.len() != 3 || parts[0] != KVS_PREFIX || parts[1].is_empty() || parts[2].is_empty() {
        return Err(KvaError::new(
            "FORMAT",
            "Serial inválido: formato esperado KVS2.<payload>.<assinatura>.",
        ));
    }
    let payload_bytes = URL_SAFE_NO_PAD
        .decode(parts[1].trim_end_matches('='))
        .map_err(|_| {
            KvaError::new(
                "FORMAT",
                "segmento payload do serial não é base64url válido",
            )
        })?;
    let payload: KvsPayload = serde_json::from_slice(&payload_bytes).map_err(|e| {
        KvaError::new(
            "FORMAT",
            format!("Serial inválido: payload JSON corrompido ({e})."),
        )
    })?;
    if canon_bytes_of(&payload)? != payload_bytes {
        return Err(KvaError::new(
            "FORMAT",
            "Serial inválido: payload não está em forma canônica.",
        ));
    }
    let sig_vec = URL_SAFE_NO_PAD
        .decode(parts[2].trim_end_matches('='))
        .map_err(|_| {
            KvaError::new(
                "FORMAT",
                "segmento de assinatura do serial não é base64url válido",
            )
        })?;
    let sig: [u8; 64] = sig_vec
        .try_into()
        .map_err(|_| KvaError::new("FORMAT", "assinatura do serial com tamanho incorreto"))?;
    Ok((payload, payload_bytes, sig))
}

fn validate_kvs_payload(p: &KvsPayload) -> Result<(), KvaError> {
    if p.format != "kvs" || p.version != KVA_VERSION {
        return Err(KvaError::new("FORMAT", "payload KVS2 inválido"));
    }
    if !is_valid_license_id(&p.license_id) {
        return Err(KvaError::new(
            "FORMAT",
            "identificador de licença inválido no serial",
        ));
    }
    if !is_valid_slug(&p.product_id) {
        return Err(KvaError::new("FORMAT", "produto inválido no serial"));
    }
    if p.product_id != PRODUCT_ID {
        return Err(KvaError::new(
            "WRONG_PRODUCT",
            format!(
                "Este serial pertence ao produto '{}', não a '{PRODUCT_ID}'.",
                p.product_id
            ),
        ));
    }
    if p.license_type != "PERPETUAL" && p.license_type != "TEMPORARY" {
        return Err(KvaError::new(
            "FORMAT",
            "modalidade de licença inválida no serial",
        ));
    }
    if p.license_type == "PERPETUAL" && p.expires_at.is_some() {
        return Err(KvaError::new(
            "NOT_LIFETIME",
            "licença perpétua não pode ter expiração",
        ));
    }
    if p.license_type == "TEMPORARY" {
        let Some(exp) = &p.expires_at else {
            return Err(KvaError::new("FORMAT", "licença temporária sem expiração"));
        };
        if !is_valid_timestamp(exp) {
            return Err(KvaError::new("FORMAT", "expiração inválida no serial"));
        }
    }
    if p.features.is_empty() {
        return Err(KvaError::new("FORMAT", "serial sem recursos autorizados"));
    }
    if p.max_installations == 0 || p.max_installations > MAX_INSTALLATIONS_LIMIT {
        return Err(KvaError::new(
            "FORMAT",
            "limite de instalações inválido no serial",
        ));
    }
    if !is_valid_key_id(&p.key_id) || !is_valid_timestamp(&p.issued_at) {
        return Err(KvaError::new(
            "FORMAT",
            "campos de assinatura/emissão inválidos",
        ));
    }
    Ok(())
}

/// Verifica um serial comercial KVS2 contra o keyring embutido (não ativa).
pub fn verify_kvs2(serial_text: &str, keyring: &[KeyEntry]) -> Result<KvsPayload, KvaError> {
    let (payload, bytes, sig) = decode_kvs_serial(serial_text)?;
    validate_kvs_payload(&payload)?;
    verify_sig(keyring, &payload.key_id, &bytes, &STANDARD.encode(sig))?;
    Ok(payload)
}

pub fn verify_authorization_file(
    file: &AuthorizationFile,
    keyring: &[KeyEntry],
) -> Result<(), KvaError> {
    if file.format != KVA_FORMAT || file.version != KVA_VERSION || file.alg != "Ed25519" {
        return Err(KvaError::new(
            "FORMAT",
            "arquivo KVA inválido (esperado kva-authorization v2 Ed25519)",
        ));
    }
    let p = &file.payload;
    if p.format != "kva" || p.version != KVA_VERSION {
        return Err(KvaError::new("FORMAT", "payload KVA inválido"));
    }
    if !is_valid_uuid_prefixed(&p.authorization_id, "KVA-") {
        return Err(KvaError::new(
            "FORMAT",
            "identificador de autorização inválido",
        ));
    }
    if !is_valid_license_id(&p.license_id) {
        return Err(KvaError::new("FORMAT", "licença inválida na autorização"));
    }
    if !is_valid_slug(&p.product_id) {
        return Err(KvaError::new("FORMAT", "produto inválido na autorização"));
    }
    if p.product_id != PRODUCT_ID {
        return Err(KvaError::new(
            "WRONG_PRODUCT",
            format!(
                "Esta autorização pertence ao produto '{}', não a '{PRODUCT_ID}'.",
                p.product_id
            ),
        ));
    }
    if p.license_type != "PERPETUAL" && p.license_type != "TEMPORARY" {
        return Err(KvaError::new(
            "FORMAT",
            "modalidade inválida na autorização",
        ));
    }
    if p.license_type == "PERPETUAL" && p.license_expires_at.is_some() {
        return Err(KvaError::new(
            "FORMAT",
            "licença perpétua não pode ter expiração",
        ));
    }
    if p.features.is_empty() {
        return Err(KvaError::new("FORMAT", "autorização sem recursos"));
    }
    if p.max_installations == 0 || p.max_installations > MAX_INSTALLATIONS_LIMIT {
        return Err(KvaError::new(
            "FORMAT",
            "limite de instalações inválido na autorização",
        ));
    }
    if !is_lower_hex(&p.installation_id, 32) {
        return Err(KvaError::new(
            "FORMAT",
            "identificador de instalação inválido",
        ));
    }
    let pk = b64_32(
        "installation_public_key",
        &p.installation_public_key,
        "FORMAT",
    )?;
    if installation_id_from_public_key(&pk) != p.installation_id {
        return Err(KvaError::new(
            "FORMAT",
            "identificador de instalação não corresponde à chave pública",
        ));
    }
    validate_hardware(&p.hardware, "FORMAT")?;
    if !is_valid_uuid_prefixed(&p.request_id, "KVR-") || !is_lower_hex(&p.request_sha256, 64) {
        return Err(KvaError::new(
            "FORMAT",
            "solicitação de origem inválida na autorização",
        ));
    }
    if !is_valid_timestamp(&p.issued_at) || !is_valid_key_id(&p.key_id) {
        return Err(KvaError::new(
            "FORMAT",
            "emissão/chave inválidas na autorização",
        ));
    }
    if !is_valid_key_id(&file.signature.key_id) || file.signature.key_id != p.key_id {
        return Err(KvaError::new(
            "FORMAT",
            "key_id da assinatura difere do payload",
        ));
    }
    if file.signature.alg != "Ed25519" {
        return Err(KvaError::new(
            "FORMAT",
            "algoritmo de assinatura não suportado",
        ));
    }
    let bytes = canon_bytes_of(p)?;
    if !is_lower_hex(&file.payload_sha256, 64) || file.payload_sha256 != sha256_hex(&bytes) {
        return Err(KvaError::new(
            "CORRUPT",
            "Hash do payload KVA não confere: arquivo alterado ou corrompido.",
        ));
    }
    b64_64("signature.value", &file.signature.value)?;
    verify_sig(keyring, &p.key_id, &bytes, &file.signature.value)?;
    Ok(())
}

fn validate_hardware(h: &HardwareInfo, code: &'static str) -> Result<(), KvaError> {
    if !is_valid_platform(&h.platform) {
        return Err(KvaError::new(code, "plataforma inválida no hardware"));
    }
    if h.algorithm != fingerprint::ALGORITHM || !is_lower_hex(&h.fingerprint, 64) {
        return Err(KvaError::new(code, "fingerprint inválido no hardware"));
    }
    for value in [&h.machine_id_sha256, &h.product_uuid_sha256]
        .into_iter()
        .flatten()
    {
        if !is_lower_hex(value, 64) {
            return Err(KvaError::new(code, "componente de hardware inválido"));
        }
    }
    Ok(())
}

pub fn verify_revocation_list_file(
    file: &RevocationListFile,
    keyring: &[KeyEntry],
) -> Result<(), KvaError> {
    if file.format != "kvr-revocation-list-file" || file.version != KVA_VERSION {
        return Err(KvaError::new("FORMAT", "lista de revogação KRL inválida"));
    }
    let p = &file.payload;
    if p.format != KRL_FORMAT || p.version != KVA_VERSION || !is_valid_key_id(&p.key_id) {
        return Err(KvaError::new("FORMAT", "payload de revogação inválido"));
    }
    if file.signature.alg != "Ed25519" || file.signature.key_id != p.key_id {
        return Err(KvaError::new("FORMAT", "assinatura da KRL inconsistente"));
    }
    for e in &p.entries {
        let has_target = e.authorization_id.is_some() || e.license_id.is_some();
        let auth_ok = e
            .authorization_id
            .as_deref()
            .map(|id| is_valid_uuid_prefixed(id, "KVA-"))
            .unwrap_or(true);
        let lic_ok = e
            .license_id
            .as_deref()
            .map(is_valid_license_id)
            .unwrap_or(true);
        if !has_target || !auth_ok || !lic_ok || !is_valid_timestamp(&e.revoked_at) {
            return Err(KvaError::new(
                "FORMAT",
                "entrada inválida na lista de revogação",
            ));
        }
    }
    let bytes = canon_bytes_of(p)?;
    if file.payload_sha256 != sha256_hex(&bytes) {
        return Err(KvaError::new("CORRUPT", "hash da KRL divergente"));
    }
    verify_sig(keyring, &p.key_id, &bytes, &file.signature.value)?;
    Ok(())
}

// ---------------------------------------------------------------------------
// Hardware atual
// ---------------------------------------------------------------------------

pub fn current_hardware(data_dir: &Path) -> Result<HardwareInfo, KvaError> {
    fingerprint::current_hardware_info(Some(data_dir)).map_err(|e| {
        KvaError::new(
            "HARDWARE",
            format!("não foi possível coletar o hardware: {e}"),
        )
    })
}

/// Tolerância controlada: plataforma igual e fingerprint exato OU ao menos um
/// dos componentes de hardware (machine-id / product-uuid) igual ao emitido.
fn hardware_matches(issued: &HardwareInfo, current: &HardwareInfo) -> Result<bool, KvaError> {
    if issued.platform != current.platform {
        return Err(KvaError::new(
            "WRONG_DEVICE",
            format!(
                "Autorização emitida para a plataforma '{}', mas este dispositivo é '{}'.",
                issued.platform, current.platform
            ),
        ));
    }
    if issued.fingerprint == current.fingerprint {
        return Ok(false);
    }
    let pairs = [
        (&issued.machine_id_sha256, &current.machine_id_sha256),
        (&issued.product_uuid_sha256, &current.product_uuid_sha256),
    ];
    let mut issued_components = 0usize;
    let mut matches = 0usize;
    for (a, b) in pairs {
        if a.is_some() {
            issued_components += 1;
        }
        if let (Some(x), Some(y)) = (a, b) {
            if x == y {
                matches += 1;
            }
        }
    }
    if issued_components > 0 && matches >= 1 {
        return Ok(true);
    }
    Err(KvaError::new(
        "WRONG_DEVICE",
        "A autorização KVA está vinculada a outra instalação/dispositivo (identificação de instalação ou hardware divergente). Gere uma nova solicitação KVR neste dispositivo e peça ao License Manager uma autorização individual; em caso de troca de equipamento, o administrador deve revogar a autorização antiga.",
    ))
}

// ---------------------------------------------------------------------------
// Estado de revogação offline (KRL)
// ---------------------------------------------------------------------------

fn load_revocation_list(
    data_dir: &Path,
    keyring: &[KeyEntry],
) -> Result<Option<RevocationListFile>, KvaError> {
    let path = revocation_list_path(data_dir);
    let text = match std::fs::read_to_string(&path) {
        Ok(t) => t,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(None),
        Err(e) => {
            return Err(KvaError::new(
                "REVOCATION_READ",
                format!("não foi possível ler a lista de revogação local: {e}"),
            ))
        }
    };
    let file: RevocationListFile = serde_json::from_str(&text).map_err(|e| {
        KvaError::new(
            "REVOCATION_CORRUPT",
            format!("lista de revogação local corrompida: {e}"),
        )
    })?;
    verify_revocation_list_file(&file, keyring)?;
    Ok(Some(file))
}

fn is_revoked(
    list: &RevocationListFile,
    authorization_id: &str,
    license_id: &str,
) -> Option<String> {
    for e in &list.payload.entries {
        if e.authorization_id.as_deref() == Some(authorization_id)
            || e.license_id.as_deref() == Some(license_id)
        {
            return Some(if e.reason.is_empty() {
                "revogado pela lista KRL importada".to_string()
            } else {
                e.reason.clone()
            });
        }
    }
    None
}

// ---------------------------------------------------------------------------
// Geração do KVR (solicitação exclusiva da instalação)
// ---------------------------------------------------------------------------

pub fn create_activation_request_in(data_dir: &Path, serial_text: &str) -> AppResult<Value> {
    let (keyring, source) = load_keyring().map_err(|e| e.app())?;
    let kvs = verify_kvs2(serial_text, &keyring).map_err(|e| {
        AppError::validation(e.message)
            .with_details(json!({"code": e.code, "keyring_source": source}))
    })?;
    if let Some(exp) = &kvs.expires_at {
        if exp.as_str() <= now_utc().as_str() {
            return Err(AppError::validation(
                "A licença comercial expirou; solicite uma nova licença ao administrador.",
            )
            .with_details(json!({"code": "EXPIRED"})));
        }
    }
    let identity = ensure_installation(data_dir).map_err(|e| e.app())?;
    let hardware = current_hardware(data_dir).map_err(|e| e.app())?;
    let cleaned: String = serial_text
        .trim()
        .trim_matches('"')
        .trim_matches('\'')
        .chars()
        .filter(|c| !c.is_whitespace())
        .collect();
    let nonce: String = random_bytes::<16>()
        .map_err(|e| e.app())?
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    let payload = InstallationRequestPayload {
        request_id: new_uuid_prefixed("KVR").map_err(|e| e.app())?,
        created_at: now_utc(),
        product_id: kvs.product_id.clone(),
        product_version: crate::VERSION.to_string(),
        installation_id: identity.installation_id.clone(),
        installation_public_key: identity.public_key_b64.clone(),
        hardware: hardware.clone(),
        license_id: kvs.license_id.clone(),
        license_serial_sha256: sha256_hex(cleaned.as_bytes()),
        nonce,
        key_id: kvs.key_id.clone(),
        app_version: crate::VERSION.to_string(),
    };
    let payload_bytes = canon_bytes_of(&payload).map_err(|e| e.app())?;
    let payload_sha256 = sha256_hex(&payload_bytes);
    let signing = SigningKey::from_bytes(&identity.seed);
    let sig = signing.sign(&payload_bytes).to_bytes();
    let file = InstallationRequestFile {
        format: KVR_FORMAT.to_string(),
        version: KVA_VERSION,
        alg: "Ed25519".to_string(),
        payload,
        payload_sha256,
        signature: STANDARD.encode(sig),
    };
    let request_text = serde_json::to_string_pretty(&file)
        .map_err(|e| AppError::internal(format!("falha ao gerar KVR: {e}")))?;
    // Registra apenas metadados pendentes (nunca o serial comercial).
    let pending = json!({
        "request_id": file.payload.request_id,
        "license_id": file.payload.license_id,
        "created_at": file.payload.created_at,
        "installation_id": file.payload.installation_id,
    });
    let pending_bytes = serde_json::to_vec_pretty(&pending)
        .map_err(|e| AppError::internal(format!("falha ao registrar KVR pendente: {e}")))?;
    write_private_file(
        &license_dir(data_dir),
        &license_dir(data_dir).join(PENDING_REQUEST_FILE),
        &pending_bytes,
    )
    .map_err(|e| e.app())?;
    Ok(json!({
        "request_id": file.payload.request_id,
        "license_id": file.payload.license_id,
        "holder_name": kvs.holder_name,
        "holder_email": kvs.holder_email,
        "product_name": kvs.product_name,
        "license_type": kvs.license_type,
        "expires_at": kvs.expires_at,
        "features": kvs.features,
        "max_installations": kvs.max_installations,
        "key_id": kvs.key_id,
        "installation_id": identity.installation_id,
        "device_fingerprint": hardware.fingerprint,
        "platform": hardware.platform,
        "request": request_text,
        "filename": format!("korvetlia-{}-{}.kvr", kvs.license_id, file.payload.request_id),
        "instructions": "Envie o arquivo .kvr ao administrador do License Manager. Ele emitirá uma autorização KVA individual (.kva) para esta instalação."
    }))
}

// ---------------------------------------------------------------------------
// Ativação/validação da KVA e armazenamento local
// ---------------------------------------------------------------------------

fn load_kva_from_text(text: &str) -> Result<(AuthorizationFile, Value), KvaError> {
    if text.len() > 512 * 1024 {
        return Err(KvaError::new(
            "FORMAT",
            "arquivo KVA excede o limite de 512 KiB",
        ));
    }
    let v: Value = serde_json::from_str(text)
        .map_err(|e| KvaError::new("FORMAT", format!("KVA não é JSON válido: {e}")))?;
    let file: AuthorizationFile = serde_json::from_value(v.clone())
        .map_err(|e| KvaError::new("FORMAT", format!("estrutura KVA inválida: {e}")))?;
    Ok((file, v))
}

fn check_kva_binding(
    file: &AuthorizationFile,
    keyring: &[KeyEntry],
    data_dir: &Path,
    require_installation: bool,
) -> Result<(InstallationIdentity, HardwareInfo, bool), KvaError> {
    verify_authorization_file(file, keyring)?;
    let p = &file.payload;
    if p.product_id != PRODUCT_ID {
        return Err(KvaError::new(
            "WRONG_PRODUCT",
            "autorização de outro produto",
        ));
    }
    let identity = match read_installation(data_dir)? {
        Some(id) => id,
        None => {
            if require_installation {
                return Err(KvaError::new(
                    "NO_INSTALLATION",
                    "Este dispositivo ainda não possui identidade de instalação. Gere uma solicitação KVR a partir do serial KVS2 antes de importar a KVA.",
                ));
            }
            return Err(KvaError::new(
                "NO_INSTALLATION",
                "identidade de instalação ausente",
            ));
        }
    };
    if identity.installation_id != p.installation_id
        || identity.public_key_b64 != p.installation_public_key
    {
        return Err(KvaError::new(
            "WRONG_INSTALLATION",
            "Esta autorização KVA foi emitida para outra instalação (outro dispositivo, reinstalação ou licença local). Cada autorização vale para uma única instalação; gere uma nova solicitação KVR neste dispositivo e peça uma nova KVA ao administrador.",
        ));
    }
    let hardware = current_hardware(data_dir)?;
    let tolerated = hardware_matches(&p.hardware, &hardware)?;
    if let Some(exp) = &p.license_expires_at {
        if exp.as_str() <= now_utc().as_str() {
            return Err(KvaError::new(
                "EXPIRED",
                format!("A licença expirou em {exp}. Solicite uma nova licença ao administrador."),
            ));
        }
    }
    if let Some(list) = load_revocation_list(data_dir, keyring)? {
        if let Some(reason) = is_revoked(&list, &p.authorization_id, &p.license_id) {
            return Err(KvaError::new(
                "REVOKED",
                format!(
                    "Esta autorização/licença consta como revogada na KRL importada: {reason}."
                ),
            ));
        }
    }
    Ok((identity, hardware, tolerated))
}

/// Pré-visualiza uma KVA válida para a instalação atual sem gravá-la.
/// Permite a etapa de conferência do fluxo guiado do Dashboard.
pub fn preview_kva_in(data_dir: &Path, text: &str) -> AppResult<Value> {
    let (file, _kva_value) = load_kva_from_text(text).map_err(|e| e.app())?;
    let (keyring, source) = load_keyring().map_err(|e| e.app())?;
    let (_identity, _hardware, tolerated) = check_kva_binding(&file, &keyring, data_dir, true)
        .map_err(|e| {
            AppError::validation(e.message)
                .with_details(json!({"code": e.code, "keyring_source": source}))
        })?;
    let p = &file.payload;
    Ok(json!({
        "valid": true,
        "authorization_id": p.authorization_id,
        "license_id": p.license_id,
        "product_id": p.product_id,
        "product_name": p.product_name,
        "holder_name": p.holder_name,
        "holder_email": p.holder_email,
        "license_type": p.license_type,
        "modality": if p.license_type == "TEMPORARY" { "Temporária" } else { "Vitalícia" },
        "license_expires_at": p.license_expires_at,
        "features": p.features,
        "max_installations": p.max_installations,
        "issued_at": p.issued_at,
        "issued_by": p.issued_by,
        "key_id": p.key_id,
        "hardware_tolerance_used": tolerated,
        "ready_to_activate": true,
        "message": "Licença reconhecida e vinculada a esta instalação. Confira os dados e clique em Ativar para concluir."
    }))
}

/// Ativa/importa uma autorização KVA assinada, vinculando-a à instalação local.
pub fn activate_kva_in(data_dir: &Path, text: &str) -> AppResult<Value> {
    let (file, kva_value) = load_kva_from_text(text).map_err(|e| e.app())?;
    let (keyring, source) = load_keyring().map_err(|e| e.app())?;
    let (identity, _hardware, _tolerated) = check_kva_binding(&file, &keyring, data_dir, true)
        .map_err(|e| {
            AppError::validation(e.message)
                .with_details(json!({"code": e.code, "keyring_source": source}))
        })?;
    let activated_at = now_utc();
    let kva_bytes = canon_bytes_of(&kva_value).map_err(|e| e.app())?;
    let kva_sha256 = sha256_hex(&kva_bytes);
    let binding = json!({
        "format": "korvetlia-kva-local-binding-v2",
        "activated_at": activated_at,
        "kva_sha256": kva_sha256,
        "installation_id": identity.installation_id,
    });
    let binding_bytes = canonicalize(&binding).map_err(|e| e.app())?;
    let signing = SigningKey::from_bytes(&identity.seed);
    let binding_sig = signing.sign(binding_bytes.as_bytes()).to_bytes();
    let record = json!({
        "format": "korvetlia-kva-activation-v2",
        "activated_at": activated_at,
        "authorization_id": file.payload.authorization_id,
        "license_id": file.payload.license_id,
        "installation_id": identity.installation_id,
        "kva_sha256": kva_sha256,
        "kva": kva_value,
        "local_binding": STANDARD.encode(binding_sig),
    });
    let bytes = serde_json::to_vec_pretty(&record)
        .map_err(|e| AppError::internal(format!("falha ao serializar ativação: {e}")))?;
    write_private_file(&license_dir(data_dir), &activation_path(data_dir), &bytes)
        .map_err(|e| e.app())?;
    Ok(license_status_in(data_dir))
}

/// Importa uma lista assinada de revogação offline (KRL), rejeitando rollback.
pub fn import_revocation_list_in(data_dir: &Path, text: &str) -> AppResult<Value> {
    if text.len() > 8 * 1024 * 1024 {
        return Err(AppError::validation("KRL excede o limite de 8 MiB"));
    }
    let file: RevocationListFile = serde_json::from_str(text)
        .map_err(|e| AppError::validation(format!("KRL não é JSON válido: {e}")))?;
    let (keyring, source) = load_keyring().map_err(|e| e.app())?;
    verify_revocation_list_file(&file, &keyring).map_err(|e| e.app())?;
    if let Some(existing) = load_revocation_list(data_dir, &keyring).map_err(|e| e.app())? {
        if file.payload.sequence < existing.payload.sequence {
            return Err(AppError::validation(format!(
                "KRL rejeitada: sequência {} é anterior à lista local ({}). Restauração de lista antiga não é permitida.",
                file.payload.sequence, existing.payload.sequence
            ))
            .with_details(json!({"code": "KRL_ROLLBACK"})));
        }
        if file.payload.sequence == existing.payload.sequence
            && sha256_hex(text.as_bytes())
                != sha256_hex(
                    &serde_json::to_string(&existing)
                        .unwrap_or_default()
                        .into_bytes(),
                )
        {
            // mesma sequência com conteúdo diferente: permite apenas se idêntica em payload
            let same_payload = serde_json::to_value(&existing.payload).ok()
                == serde_json::to_value(&file.payload).ok();
            if !same_payload {
                return Err(AppError::validation(
                    "KRL rejeitada: sequência igual à local com conteúdo diferente.",
                )
                .with_details(json!({"code": "KRL_CONFLICT"})));
            }
        }
    }
    let bytes = serde_json::to_vec_pretty(&file)
        .map_err(|e| AppError::internal(format!("falha ao serializar KRL: {e}")))?;
    write_private_file(
        &license_dir(data_dir),
        &revocation_list_path(data_dir),
        &bytes,
    )
    .map_err(|e| e.app())?;
    let status = license_status_in(data_dir);
    Ok(json!({
        "ok": true,
        "sequence": file.payload.sequence,
        "entries": file.payload.entries.len(),
        "key_id": file.signature.key_id,
        "keyring_source": source,
        "license_state": status.get("state").cloned().unwrap_or(Value::Null),
        "message": format!("Lista de revogação KRL (sequência {}) importada e verificada. {} entrada(s).", file.payload.sequence, file.payload.entries.len())
    }))
}

fn base_status(state: &str, valid: bool, message: impl Into<String>) -> Value {
    json!({
        "mode": "kva",
        "compat_mode": false,
        "agent_available": false,
        "agent_path": Value::Null,
        "agent_source": Value::Null,
        "product_id": PRODUCT_ID,
        "product_name": PRODUCT_NAME,
        "state": state,
        "state_known": true,
        "valid": valid,
        "license_id": Value::Null,
        "holder_name": Value::Null,
        "holder_email": Value::Null,
        "license_type": Value::Null,
        "modality": Value::Null,
        "expires_at": Value::Null,
        "expiration_label": Value::Null,
        "payment_policy": "Pagamento único",
        "updates_policy": "Atualizações vitalícias gratuitas do mesmo produto",
        "license_scope": "INSTALLATION_BOUND",
        "device_binding": true,
        "devices_policy": "Autorização individual por instalação; limite finito de instalações por licença",
        "features": [],
        "components": [],
        "key_id": Value::Null,
        "device_fingerprint": Value::Null,
        "issued_at": Value::Null,
        "issued_by": Value::Null,
        "activation_id": Value::Null,
        "authorization_id": Value::Null,
        "installation_id": Value::Null,
        "max_installations": Value::Null,
        "activated_at": Value::Null,
        "message": message.into(),
        "checked_at": now_rfc3339(),
        "exit_code": Value::Null,
        "activated_by_app": true,
        "activation_source": "kva-local",
        "serial_activation_supported": false,
        "kva_activation_supported": true,
        "has_local_activation": false,
    })
}

fn attach_device(mut v: Value, fp: Option<&fingerprint::FingerprintInfo>) -> Value {
    if let Some(obj) = v.as_object_mut() {
        match fp {
            Some(f) => {
                obj.insert("device_code".into(), json!(f.fingerprint));
                obj.insert("device_fingerprint".into(), json!(f.fingerprint));
                obj.insert("fingerprint_algorithm".into(), json!(f.algorithm));
                obj.insert("platform".into(), json!(f.platform));
                obj.insert("machine_id_present".into(), json!(f.machine_id_present));
                obj.insert("product_uuid_present".into(), json!(f.product_uuid_present));
                obj.insert("fingerprint_warnings".into(), json!(f.warnings));
            }
            None => {
                obj.insert("device_code".into(), Value::Null);
                obj.insert("device_fingerprint".into(), Value::Null);
                obj.insert(
                    "fingerprint_algorithm".into(),
                    json!(fingerprint::ALGORITHM),
                );
                obj.insert("platform".into(), json!(fingerprint::detect_platform()));
                obj.insert(
                    "fingerprint_warnings".into(),
                    json!(["não foi possível calcular o fingerprint do dispositivo"]),
                );
            }
        }
    }
    v
}

fn components_label(features: &[String]) -> Vec<String> {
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

fn read_activation_checked(
    data_dir: &Path,
    keyring: &[KeyEntry],
    fp: Option<&fingerprint::FingerprintInfo>,
) -> Value {
    let path = activation_path(data_dir);
    let text = match std::fs::read_to_string(&path) {
        Ok(t) => t,
        Err(e) => {
            if e.kind() == std::io::ErrorKind::NotFound {
                return attach_device(
                    base_status(
                        "NOT_ACTIVATED",
                        false,
                        "Produto ainda não ativado neste dispositivo. Informe o serial comercial KVS2 para gerar a solicitação KVR, envie-a ao administrador do License Manager e importe a autorização KVA recebida.",
                    ),
                    fp,
                );
            }
            return attach_device(
                base_status(
                    "ERROR",
                    false,
                    format!("Não foi possível ler a ativação local ({e}). O arquivo foi preservado; verifique permissões ou reative importando uma KVA válida."),
                ),
                fp,
            );
        }
    };
    let saved: Value = match serde_json::from_str(&text) {
        Ok(v) => v,
        Err(e) => {
            return attach_device(
                base_status(
                    "ERROR",
                    false,
                    format!("Ativação local corrompida ({e}). O arquivo foi preservado; reative importando uma KVA válida."),
                ),
                fp,
            );
        }
    };
    let fail = |state: &str, message: String, extra: Value| -> Value {
        let mut v = base_status(state, false, message);
        if let Some(obj) = v.as_object_mut() {
            for key in [
                "license_id",
                "holder_name",
                "holder_email",
                "key_id",
                "authorization_id",
                "license_type",
                "modality",
                "max_installations",
                "activated_at",
                "activation_id",
            ] {
                if let Some(val) = extra.get(key) {
                    obj.insert(key.into(), val.clone());
                }
            }
            if let Some(code) = extra.get("error_code") {
                obj.insert("error_code".into(), code.clone());
            }
        }
        attach_device(v, fp)
    };
    let extra = json!({
        "license_id": saved.get("license_id").cloned().unwrap_or(Value::Null),
        "authorization_id": saved.get("authorization_id").cloned().unwrap_or(Value::Null),
        "key_id": saved.get("kva").and_then(|k| k.pointer("/payload/key_id")).cloned().unwrap_or(Value::Null),
        "license_type": saved.get("kva").and_then(|k| k.pointer("/payload/license_type")).cloned().unwrap_or(Value::Null),
        "modality": saved.get("kva").and_then(|k| k.pointer("/payload/license_type")).map(|t| if t == "TEMPORARY" { "Temporária" } else { "Vitalícia" }),
        "holder_name": saved.get("kva").and_then(|k| k.pointer("/payload/holder_name")).cloned().unwrap_or(Value::Null),
        "holder_email": saved.get("kva").and_then(|k| k.pointer("/payload/holder_email")).cloned().unwrap_or(Value::Null),
        "max_installations": saved.get("kva").and_then(|k| k.pointer("/payload/max_installations")).cloned().unwrap_or(Value::Null),
        "activated_at": saved.get("activated_at").cloned().unwrap_or(Value::Null),
        "activation_id": saved.get("authorization_id").cloned().unwrap_or(Value::Null),
    });
    if saved.get("format").and_then(Value::as_str) != Some("korvetlia-kva-activation-v2") {
        return fail(
            "INVALID",
            "Formato de ativação local desconhecido. Reative importando uma KVA válida.".into(),
            extra,
        );
    }
    let Some(kva_value) = saved.get("kva").cloned() else {
        return fail(
            "INVALID",
            "Ativação local sem autorização KVA. Reative importando a KVA.".into(),
            extra,
        );
    };
    let file: AuthorizationFile = match serde_json::from_value(kva_value.clone()) {
        Ok(f) => f,
        Err(e) => {
            return fail(
                "INVALID",
                format!("Ativação local inválida: KVA incorporada malformada ({e})."),
                extra,
            );
        }
    };
    // Integridade + vínculo local (assinatura pela chave da instalação).
    let kva_sha_expected = sha256_hex(&match canon_bytes_of(&kva_value) {
        Ok(b) => b,
        Err(e) => return fail("INVALID", e.message, extra),
    });
    if saved.get("kva_sha256").and_then(Value::as_str) != Some(kva_sha_expected.as_str()) {
        return fail(
            "ERROR",
            "Ativação local adulterada: hash da KVA não confere. Reative com a KVA original."
                .into(),
            extra,
        );
    }
    let Some(installation) = read_installation(data_dir).ok().flatten() else {
        return fail("ERROR", "Identidade da instalação ausente/corrompida; preserve o arquivo e reative com nova KVA.".into(), extra);
    };
    let binding = json!({
        "format": "korvetlia-kva-local-binding-v2",
        "activated_at": saved.get("activated_at").cloned().unwrap_or(Value::Null),
        "kva_sha256": kva_sha_expected,
        "installation_id": installation.installation_id,
    });
    let binding_ok = (|| -> bool {
        let Ok(bytes) = canonicalize(&binding) else {
            return false;
        };
        let Some(sig_str) = saved.get("local_binding").and_then(Value::as_str) else {
            return false;
        };
        let Ok(sig_vec) = STANDARD.decode(sig_str) else {
            return false;
        };
        let Ok(sig_arr) = <[u8; 64]>::try_from(sig_vec) else {
            return false;
        };
        let vk = installation_public_key(&installation);
        let Ok(vk) = vk else {
            return false;
        };
        vk.verify_strict(bytes.as_bytes(), &Signature::from_bytes(&sig_arr))
            .is_ok()
    })();
    if !binding_ok {
        return fail("ERROR", "Ativação local adulterada: vínculo com a instalação inválido. Reative com a KVA original.".into(), extra);
    }
    let map_err = |e: KvaError| -> Value {
        let state = match e.code {
            "UNKNOWN_KEY" => "UNKNOWN_KEY",
            "REVOKED" | "REVOKED_KEY" => "REVOKED",
            "EXPIRED" => "EXPIRED",
            "WRONG_PRODUCT" => "INVALID",
            "OTHER_PRODUCT" => "INVALID",
            "NO_INSTALLATION" => "WRONG_DEVICE",
            "WRONG_DEVICE" => "WRONG_DEVICE",
            "BAD_SIGNATURE" | "FORMAT" | "CORRUPT" => "INVALID",
            _ => "ERROR",
        };
        let mut ex = extra.clone();
        ex["error_code"] = json!(e.code);
        fail(state, e.message, ex)
    };
    let (identity, _hardware, tolerated) = match check_kva_binding(&file, keyring, data_dir, true) {
        Ok(x) => x,
        Err(e) => {
            // Mensagem de instalação divergente é mais específica.
            if e.code == "WRONG_INSTALLATION" {
                let mut ex = extra.clone();
                ex["error_code"] = json!(e.code);
                return fail("WRONG_DEVICE", e.message, ex);
            }
            return map_err(e);
        }
    };
    let p = &file.payload;
    let activated_at = saved
        .get("activated_at")
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    let mut v = base_status(
        "ACTIVE",
        true,
        "Autorização KVA válida para esta instalação. Licença ativa e verificada localmente (Ed25519).",
    );
    if let Some(obj) = v.as_object_mut() {
        let features = p.features.clone();
        let modality = if p.license_type == "TEMPORARY" {
            "Temporária"
        } else {
            "Vitalícia"
        };
        obj.insert("license_id".into(), json!(p.license_id));
        obj.insert("holder_name".into(), json!(p.holder_name));
        obj.insert("holder_email".into(), json!(p.holder_email));
        obj.insert("license_type".into(), json!(p.license_type));
        obj.insert("modality".into(), json!(modality));
        obj.insert("expires_at".into(), json!(p.license_expires_at));
        obj.insert(
            "expiration_label".into(),
            json!(if p.license_expires_at.is_some() {
                "Data de expiração da licença"
            } else {
                "Sem expiração"
            }),
        );
        obj.insert("features".into(), json!(features));
        obj.insert("components".into(), json!(components_label(&features)));
        obj.insert("key_id".into(), json!(p.key_id));
        obj.insert("issued_at".into(), json!(p.issued_at));
        obj.insert("issued_by".into(), json!(p.issued_by));
        obj.insert("activation_id".into(), json!(p.authorization_id));
        obj.insert("authorization_id".into(), json!(p.authorization_id));
        obj.insert("installation_id".into(), json!(identity.installation_id));
        obj.insert("max_installations".into(), json!(p.max_installations));
        obj.insert("activated_at".into(), json!(activated_at));
        obj.insert("has_local_activation".into(), json!(true));
        obj.insert("activated_by_app".into(), json!(true));
        obj.insert("kva_sequence_checked".into(), json!(true));
        obj.insert("hardware_tolerance_used".into(), json!(tolerated));
        obj.insert(
            "revocation_list_loaded".into(),
            json!(revocation_list_path(data_dir).exists()),
        );
        obj.insert(
            "device_binding_algorithm".into(),
            json!("Ed25519-installation-key + uol-hw-v1"),
        );
    }
    attach_device(v, fp)
}

fn installation_public_key(id: &InstallationIdentity) -> Result<VerifyingKey, KvaError> {
    VerifyingKey::from_bytes(&id.public_key).map_err(|_| {
        KvaError::new(
            "INSTALLATION_CORRUPT",
            "chave pública da instalação inválida",
        )
    })
}

/// Status completo da licença neste dispositivo (somente KVA local; sem legado).
pub fn license_status_in(data_dir: &Path) -> Value {
    let fp = fingerprint::current_fingerprint_in(Some(data_dir)).ok();
    match load_keyring() {
        Ok((keyring, _source)) if activation_path(data_dir).exists() => {
            read_activation_checked(data_dir, &keyring, fp.as_ref())
        }
        Ok((keyring, _source)) => {
            // Sem ativação: ainda valida se uma KRL local existe (informação).
            let _ = keyring;
            read_activation_checked(
                data_dir,
                &load_keyring().map(|(k, _)| k).unwrap_or_default(),
                fp.as_ref(),
            )
        }
        Err(e) => attach_device(
            base_status(
                "ERROR",
                false,
                format!("Keyring público inválido: {}", e.message),
            ),
            fp.as_ref(),
        ),
    }
}

/// Informações do keyring público e da instalação (sem segredos).
pub fn keyring_info() -> Value {
    match load_keyring() {
        Ok((keys, source)) => json!({
            "ok": true,
            "source": source,
            "keys": keys.iter().map(|k| json!({"key_id": k.key_id, "status": k.status})).collect::<Vec<_>>(),
            "count": keys.len(),
            "scheme": "KVS2/KVR/KVA/KRL v2 (Ed25519)",
        }),
        Err(e) => json!({"ok": false, "code": e.code, "error": e.message, "count": 0}),
    }
}

/// Identidade da instalação para a tela de licença (sem semente privada).
pub fn installation_info_in(data_dir: &Path) -> Value {
    match read_installation(data_dir) {
        Ok(Some(id)) => json!({
            "ok": true,
            "installation_id": id.installation_id,
            "platform": id.platform,
            "created_at": id.created_at,
            "public_key_sha256": sha256_hex(&id.public_key),
        }),
        Ok(None) => {
            json!({"ok": true, "installation_id": Value::Null, "note": "Identidade ainda não criada; será gerada ao criar a solicitação KVR."})
        }
        Err(e) => json!({"ok": false, "code": e.code, "error": e.message}),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn hw(fp: &str, machine: Option<&str>, uuid: Option<&str>) -> HardwareInfo {
        HardwareInfo {
            platform: "linux".into(),
            algorithm: fingerprint::ALGORITHM.into(),
            fingerprint: fp.repeat(32),
            machine_id_sha256: machine.map(|s| s.repeat(32)),
            product_uuid_sha256: uuid.map(|s| s.repeat(32)),
        }
    }

    #[test]
    fn canonical_matches_uol_canon_v1_vectors() {
        let v = json!({"b": 1, "a": 2});
        assert_eq!(canonicalize(&v).unwrap(), r#"{"a":2,"b":1}"#);
        let v = json!({"nested": {"z": [3, 1, 2], "a": "x"}, "a": null});
        assert_eq!(
            canonicalize(&v).unwrap(),
            r#"{"a":null,"nested":{"a":"x","z":[3,1,2]}}"#
        );
        let s = "linha\n\"aspas\" \\ barra / café \u{0001}";
        assert_eq!(
            canonicalize(&json!(s)).unwrap(),
            "\"linha\\n\\\"aspas\\\" \\\\ barra / café \\u0001\""
        );
        assert!(canonicalize(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn hardware_tolerance_is_controlled() {
        // Fingerprint exato: não usa tolerância.
        let issued = hw("aa", Some("11"), Some("22"));
        assert!(!hardware_matches(&issued, &issued).unwrap());
        // Um componente mudou (ex.: troca de placa/armazenamento): tolerado.
        let changed_uuid = hw("ff", Some("11"), Some("33"));
        assert!(hardware_matches(&issued, &changed_uuid).unwrap());
        let changed_machine = hw("ff", Some("44"), Some("22"));
        assert!(hardware_matches(&issued, &changed_machine).unwrap());
        // Ambos os componentes mudaram: rejeitado (outro computador).
        let both = hw("ff", Some("44"), Some("33"));
        assert_eq!(
            hardware_matches(&issued, &both).unwrap_err().code,
            "WRONG_DEVICE"
        );
        // Sem componentes no emitido: exige fingerprint exato.
        let no_components = hw("aa", None, None);
        assert_eq!(
            hardware_matches(&no_components, &hw("ff", Some("11"), Some("22")))
                .unwrap_err()
                .code,
            "WRONG_DEVICE"
        );
        assert!(!hardware_matches(&no_components, &no_components).unwrap());
        // Plataforma diferente é sempre rejeitada.
        let mut other_platform = issued.clone();
        other_platform.platform = "windows".into();
        assert_eq!(
            hardware_matches(&issued, &other_platform).unwrap_err().code,
            "WRONG_DEVICE"
        );
    }

    #[test]
    fn keyring_rejects_mismatched_key_id_and_old_live_keys() {
        let bad = r#"{"format":"uol-keyring","version":1,"keys":[{"key_id":"key_0000000000000000","alg":"Ed25519","public_key":"RGZV4fxaKy/GPKTCGMuL2j6eZEYTaa6qv0KVxJertjI=","status":"ACTIVE"}]}"#;
        assert_eq!(parse_keyring(bad).unwrap_err().code, "KEYRING");
        let keys = parse_keyring(EMBEDDED_KEYRING).unwrap();
        assert_eq!(keys.len(), 4);
        let by_id = |id: &str| keys.iter().find(|k| k.key_id == id).unwrap();
        assert_eq!(by_id("key_995abcc12b90699f").status, "ACTIVE");
        assert_eq!(by_id("key_3214d5173b4664b9").status, "RETIRED");
        assert_eq!(by_id("key_e4b04fd4247805e9").status, "REVOKED");
        assert_eq!(by_id("key_0d4fd685edbeda4f").status, "RETIRED");
        assert_eq!(keys.iter().filter(|k| k.status == "ACTIVE").count(), 1);
        // Nenhum material privado ou campo de segredo no keyring público.
        assert!(!EMBEDDED_KEYRING.to_lowercase().contains("private"));
        assert!(!EMBEDDED_KEYRING.contains("seed"));
    }

    #[test]
    fn verify_sig_accepts_active_and_retired_rejects_revoked_and_unknown() {
        use base64::engine::general_purpose::STANDARD;
        let sk = SigningKey::from_bytes(&[77u8; 32]);
        let pk = sk.verifying_key().to_bytes();
        let key_id = format!("key_{}", hex::encode(&Sha256::digest(pk)[..8]));
        let entry = |status: &str| KeyEntry {
            key_id: key_id.clone(),
            public_key: pk,
            status: status.to_string(),
        };
        let msg = b"payload canonico de teste";
        let sig_b64 = STANDARD.encode(sk.sign(msg).to_bytes());
        // ACTIVE e RETIRED verificam; REVOKED e desconhecida rejeitam.
        assert_eq!(
            verify_sig(&[entry("ACTIVE")], &key_id, msg, &sig_b64).unwrap(),
            "ok"
        );
        assert_eq!(
            verify_sig(&[entry("RETIRED")], &key_id, msg, &sig_b64).unwrap(),
            "ok"
        );
        assert_eq!(
            verify_sig(&[entry("REVOKED")], &key_id, msg, &sig_b64)
                .unwrap_err()
                .code,
            "REVOKED_KEY"
        );
        assert_eq!(
            verify_sig(&[], &key_id, msg, &sig_b64).unwrap_err().code,
            "UNKNOWN_KEY"
        );
        // Assinatura inválida/adulterada e tamanho errado.
        let mut bad = sk.sign(msg).to_bytes();
        bad[0] ^= 0x01;
        let bad_b64 = STANDARD.encode(bad);
        assert_eq!(
            verify_sig(&[entry("ACTIVE")], &key_id, msg, &bad_b64)
                .unwrap_err()
                .code,
            "BAD_SIGNATURE"
        );
        assert_eq!(
            verify_sig(
                &[entry("ACTIVE")],
                &key_id,
                msg,
                &STANDARD.encode([0u8; 63])
            )
            .unwrap_err()
            .code,
            "FORMAT"
        );
    }

    #[test]
    fn keyring_parser_rejects_invalid_json_algorithm_key_id_and_length() {
        let sk = SigningKey::from_bytes(&[88u8; 32]);
        let pk = sk.verifying_key().to_bytes();
        let key_id = format!("key_{}", hex::encode(&Sha256::digest(pk)[..8]));
        let pk_b64 = STANDARD.encode(pk);
        // JSON inválido
        assert_eq!(parse_keyring("{").unwrap_err().code, "KEYRING");
        // Formato errado
        assert!(parse_keyring(r#"{"format":"outro","version":1,"keys":[]}"#).is_err());
        // Algoritmo incompatível
        let bad_alg = format!(
            r#"{{"format":"uol-keyring","version":1,"keys":[{{"key_id":"{key_id}","alg":"RSA","public_key":"{pk_b64}","status":"ACTIVE"}}]}}"#
        );
        assert_eq!(parse_keyring(&bad_alg).unwrap_err().code, "KEYRING");
        // key_id inconsistente
        let bad_id = format!(
            r#"{{"format":"uol-keyring","version":1,"keys":[{{"key_id":"key_0000000000000000","alg":"Ed25519","public_key":"{pk_b64}","status":"ACTIVE"}}]}}"#
        );
        assert_eq!(parse_keyring(&bad_id).unwrap_err().code, "KEYRING");
        // Chave pública com tamanho incorreto
        let bad_len = format!(
            r#"{{"format":"uol-keyring","version":1,"keys":[{{"key_id":"{key_id}","alg":"Ed25519","public_key":"AAAA","status":"ACTIVE"}}]}}"#
        );
        assert_eq!(parse_keyring(&bad_len).unwrap_err().code, "KEYRING");
        // Chave pública não-base64
        let bad_b64 = format!(
            r#"{{"format":"uol-keyring","version":1,"keys":[{{"key_id":"{key_id}","alg":"Ed25519","public_key":"%%%","status":"ACTIVE"}}]}}"#
        );
        assert_eq!(parse_keyring(&bad_b64).unwrap_err().code, "KEYRING");
        // Política: status desconhecido não é aceito como ACTIVE/RETIRED, mas parser preserva o valor e verify rejeita.
        let unknown_status = format!(
            r#"{{"format":"uol-keyring","version":1,"keys":[{{"key_id":"{key_id}","alg":"Ed25519","public_key":"{pk_b64}","status":"UNKNOWN"}}]}}"#
        );
        let parsed = parse_keyring(&unknown_status).unwrap();
        assert_eq!(
            verify_sig(&parsed, &key_id, b"x", &STANDARD.encode([0u8; 64]))
                .unwrap_err()
                .code,
            "REVOKED_KEY"
        );
    }

    #[test]
    fn uuid_and_id_validators() {
        assert!(is_valid_uuid_prefixed(
            "KVA-11111111-1111-4111-8111-111111111111",
            "KVA-"
        ));
        assert!(!is_valid_uuid_prefixed(
            "KVA-11111111-1111-1111-8111-111111111111",
            "KVA-"
        ));
        assert!(!is_valid_uuid_prefixed("KVR-1111", "KVR-"));
        assert!(is_valid_license_id("LIC-ABCDEF123456"));
        assert!(!is_valid_license_id("LIC-abcdef123456"));
        assert!(is_valid_key_id("key_0123456789abcdef"));
    }
}
