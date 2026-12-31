//! Atualizador: manifesto assinado (Ed25519) + SHA-256, keyring público de
//! produção independente da UOL, consulta explícita de feed, download para
//! staging com verificação, aplicação confirmada com backup, rollback de
//! binário/banco e histórico local. `desativada` não faz nenhuma chamada de rede.

use crate::backup;
use crate::db::{now_rfc3339, APP_VERSION, PRODUCT_ID};
use crate::error::{AppError, AppResult};
use ed25519_dalek::{Signature, Signer, SigningKey, Verifier, VerifyingKey};
use rusqlite::Connection;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::cmp::Ordering;
use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};

pub const MANIFEST_FORMAT: &str = "korvetlia-update-manifest";
pub const UPDATER_MODE_ENV: &str = "KORVETLIA_UPDATER_MODE";
pub const UPDATER_PUBLIC_KEY_ENV: &str = "KORVETLIA_UPDATER_PUBLIC_KEY";
pub const UPDATER_FEED_URL_ENV: &str = "KORVETLIA_UPDATER_FEED_URL";
pub const UPDATER_INSTALL_TARGET_ENV: &str = "KORVETLIA_UPDATER_INSTALL_TARGET";
pub const KEYRING_FORMAT: &str = "korvetlia-updater-keyring";
pub const EMBEDDED_UPDATER_KEYRING: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../../shared/updater-keyring.json"
));
const MAX_MANIFEST_BYTES: u64 = 1024 * 1024;
const MAX_ARTIFACT_BYTES: u64 = 512 * 1024 * 1024;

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

// --------------------------------------------------------------------- keyring / modos / status

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct UpdaterKeyEntry {
    pub key_id: String,
    pub public_key: [u8; 32],
    pub status: String,
}

/// Carrega o keyring público embutido do atualizador (independente do keyring UOL).
pub fn load_keyring() -> AppResult<(&'static str, Vec<UpdaterKeyEntry>)> {
    let v: Value = serde_json::from_str(EMBEDDED_UPDATER_KEYRING)
        .map_err(|e| AppError::internal(format!("Keyring do atualizador inválido: {e}")))?;
    if v.get("format").and_then(|x| x.as_str()) != Some(KEYRING_FORMAT) {
        return Err(AppError::internal(
            "Keyring do atualizador com formato inválido.",
        ));
    }
    let arr = v
        .get("keys")
        .and_then(|x| x.as_array())
        .ok_or_else(|| AppError::internal("Keyring do atualizador sem lista 'keys'."))?;
    let mut out = Vec::new();
    for k in arr {
        let key_id = k
            .get("key_id")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let alg = k.get("alg").and_then(|x| x.as_str()).unwrap_or("");
        let status = k
            .get("status")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let pub_b64 = k.get("public_key").and_then(|x| x.as_str()).unwrap_or("");
        if alg != "Ed25519" || !key_id.starts_with("key_") {
            return Err(AppError::internal(format!(
                "Entrada de keyring do atualizador inválida ({key_id})."
            )));
        }
        let raw = b64_decode(pub_b64).map_err(|e| {
            AppError::internal(format!("Chave pública do atualizador inválida: {e}"))
        })?;
        if raw.len() != 32 {
            return Err(AppError::internal(
                "Chave pública do atualizador não tem 32 bytes.",
            ));
        }
        let mut pk = [0u8; 32];
        pk.copy_from_slice(&raw);
        if key_id_for(&pk) != key_id {
            return Err(AppError::internal(format!(
                "key_id do atualizador não confere com a chave pública ({key_id})."
            )));
        }
        out.push(UpdaterKeyEntry {
            key_id,
            public_key: pk,
            status,
        });
    }
    if out.is_empty() {
        return Err(AppError::internal("Keyring do atualizador vazio."));
    }
    Ok(("keyring", out))
}

fn parse_public_key_env(raw: &str) -> Option<[u8; 32]> {
    let t = raw.trim();
    if t.is_empty() {
        return None;
    }
    let bytes = if t.len() == 64 {
        hex::decode(t).ok()?
    } else {
        b64_decode(t).ok()?
    };
    if bytes.len() != 32 {
        return None;
    }
    let mut k = [0u8; 32];
    k.copy_from_slice(&bytes);
    Some(k)
}

/// Chave pública efetiva: `KORVETLIA_UPDATER_PUBLIC_KEY` (hex/base64, testes/CI)
/// ou a chave pública de produção embutida em `shared/updater-keyring.json`.
pub fn configured_public_key() -> ([u8; 32], &'static str) {
    if let Ok(raw) = std::env::var(UPDATER_PUBLIC_KEY_ENV) {
        if let Some(k) = parse_public_key_env(&raw) {
            return (k, "env");
        }
    }
    if let Ok((_, keys)) = load_keyring() {
        if let Some(active) = keys.iter().find(|k| k.status == "ACTIVE") {
            return (active.public_key, "keyring");
        }
    }
    (dev_public_key(), "dev")
}

pub fn update_mode() -> (UpdateMode, &'static str) {
    configured_mode()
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

pub fn feed_url() -> Option<String> {
    std::env::var(UPDATER_FEED_URL_ENV)
        .ok()
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
}

pub fn current_platform() -> &'static str {
    std::env::consts::OS
}

pub fn current_arch() -> &'static str {
    std::env::consts::ARCH
}

pub fn update_install_target() -> Option<PathBuf> {
    std::env::var(UPDATER_INSTALL_TARGET_ENV)
        .ok()
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .map(PathBuf::from)
}

pub fn status_json() -> Value {
    let (mode, source) = configured_mode();
    let feed = feed_url();
    let (pubkey, key_source) = configured_public_key();
    let network_enabled = mode != UpdateMode::Desativada && feed.is_some();
    let message = match mode {
        UpdateMode::Desativada => {
            "Atualizações desativadas. Nenhuma verificação local ou remota foi realizada."
        }
        _ if feed.is_none() => {
            "Nenhum feed de atualizações configurado (KORVETLIA_UPDATER_FEED_URL)."
        }
        _ => "Atualizador pronto: consulte o feed assinado para verificar atualizações.",
    };
    json!({
        "current_version": APP_VERSION,
        "product_id": PRODUCT_ID,
        "mode": mode.as_str(),
        "mode_source": source,
        "supported_modes": ["assistida", "manual", "desativada"],
        "feed_configured": feed.is_some(),
        "network_enabled": network_enabled,
        "update_check_enabled": network_enabled,
        "message": message,
        "verification": {
            "sha256": true,
            "ed25519": true,
            "public_key_id": key_id_for(&pubkey),
            "public_key_source": key_source,
            "note": match key_source {
                "env" => "Chave pública configurada via KORVETLIA_UPDATER_PUBLIC_KEY (testes/CI).",
                "keyring" => "Chave pública de produção embutida (independente da chave UOL).",
                _ => "Chave pública de DESENVOLVIMENTO (testes). Não valida releases reais.",
            },
        },
        "target": {
            "platform": current_platform(),
            "arch": current_arch(),
        },
        "pending": [
            "Assinatura comercial dos instaladores (Authenticode/notarização Apple) e publicação em lojas quando as credenciais forem configuradas; a integridade própria SHA-256 + Ed25519 já está sempre ativa",
            "Feed HTTPS oficial apontando para o manifesto assinado desta release (KORVETLIA_UPDATER_FEED_URL)"
        ],
    })
}

/// Verifica um manifesto recebido via JSON (rota /api/updates/verify) com a chave pública configurada.
pub fn verify_json(manifest_json: &Value, artifact_sha256: Option<&str>) -> Value {
    let manifest: SignedManifest = match serde_json::from_value(manifest_json.clone()) {
        Ok(m) => m,
        Err(e) => return json!({"valid": false, "errors": [format!("manifesto inválido: {e}")]}),
    };
    let (pubkey, key_source) = configured_public_key();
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

// --------------------------------------------------------------------- cliente HTTP / staging

fn is_loopback_http_url(u: &str) -> bool {
    let Some(rest) = u.strip_prefix("http://") else {
        return false;
    };
    let authority = rest.split(['/', '?', '#']).next().unwrap_or("");
    if authority.is_empty() || authority.contains('@') {
        return false;
    }
    let host = if let Some(stripped) = authority.strip_prefix('[') {
        stripped.split(']').next().unwrap_or("")
    } else {
        authority.split(':').next().unwrap_or("")
    };
    matches!(
        host.to_ascii_lowercase().as_str(),
        "localhost" | "127.0.0.1" | "::1"
    )
}

/// URLs de produção devem usar HTTPS. HTTP só é aceito em loopback
/// (homologação/testes locais); qualquer outro http:// é rejeitado.
fn validate_http_url(url: &str) -> AppResult<()> {
    let u = url.trim();
    if u.len() > 2048 {
        return Err(AppError::validation("URL do atualizador muito longa."));
    }
    if u.starts_with("https://") {
        return Ok(());
    }
    if u.starts_with("http://") && is_loopback_http_url(u) {
        return Ok(());
    }
    Err(AppError::validation(
        "URL do atualizador inválida: use https:// (http:// somente em loopback para testes).",
    ))
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum InstallerKind {
    RawBinary,
    WindowsNsis,
    MacOsDmg,
}

/// Classifica o artefato conforme plataforma/arquivo. Um alvo explícito via
/// `KORVETLIA_UPDATER_INSTALL_TARGET` força substituição binária (testes/homologação).
pub fn classify_installer(platform: &str, filename: &str, explicit_target: bool) -> InstallerKind {
    if explicit_target {
        return InstallerKind::RawBinary;
    }
    let lower = filename.to_ascii_lowercase();
    if platform.eq_ignore_ascii_case("windows") && lower.ends_with(".exe") {
        InstallerKind::WindowsNsis
    } else if platform.eq_ignore_ascii_case("macos") && lower.ends_with(".dmg") {
        InstallerKind::MacOsDmg
    } else {
        InstallerKind::RawBinary
    }
}

fn macos_bundle_from_exe(exe: &Path) -> AppResult<PathBuf> {
    let macos = exe
        .parent()
        .ok_or_else(|| AppError::internal("Executável macOS sem diretório MacOS."))?;
    let contents = macos
        .parent()
        .ok_or_else(|| AppError::internal("Executável macOS sem diretório Contents."))?;
    let bundle = contents
        .parent()
        .ok_or_else(|| AppError::internal("Executável macOS sem bundle .app."))?;
    if bundle.extension().and_then(|e| e.to_str()) != Some("app") {
        return Err(AppError::internal(format!(
            "Executável macOS não está dentro de um bundle .app: {}",
            exe.display()
        )));
    }
    Ok(bundle.to_path_buf())
}

#[cfg(target_os = "macos")]
fn run_status(program: &str, args: &[&std::ffi::OsStr]) -> AppResult<String> {
    let output = std::process::Command::new(program)
        .args(args)
        .output()
        .map_err(|e| AppError::internal(format!("Falha ao executar '{program}': {e}")))?;
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    if !output.status.success() {
        return Err(AppError::internal(format!(
            "'{program}' falhou ({}): {}",
            output.status,
            stderr.trim().chars().take(400).collect::<String>()
        )));
    }
    Ok(stdout)
}

/// Instala um DMG macOS verificado: monta em modo somente leitura, localiza o
/// `.app`, move o bundle atual para backup (rollback) e copia o novo bundle.
#[cfg(target_os = "macos")]
fn install_macos_dmg(dmg: &Path, bundle_target: &Path, rb_dir: &Path) -> AppResult<PathBuf> {
    use std::ffi::OsStr;
    let mount = rb_dir.join("dmg-mount");
    fs::create_dir_all(&mount)
        .map_err(|e| AppError::internal(format!("Falha ao criar ponto de montagem: {e}")))?;
    let backup_bundle = rb_dir.join("previous-bundle.app");
    let mount_s = mount.as_os_str();
    let dmg_s = dmg.as_os_str();
    run_status(
        "hdiutil",
        &[
            OsStr::new("attach"),
            OsStr::new("-nobrowse"),
            OsStr::new("-readonly"),
            OsStr::new("-noautoopen"),
            OsStr::new("-mountpoint"),
            mount_s,
            dmg_s,
        ],
    )?;
    let result = (|| -> AppResult<PathBuf> {
        let mut app_src: Option<PathBuf> = None;
        for entry in fs::read_dir(&mount)
            .map_err(|e| AppError::internal(format!("Falha ao listar DMG montado: {e}")))?
        {
            let entry = entry.map_err(|e| AppError::internal(format!("Falha no DMG: {e}")))?;
            let p = entry.path();
            if p.is_dir() && p.extension().and_then(|e| e.to_str()) == Some("app") {
                app_src = Some(p);
                break;
            }
        }
        let app_src = app_src.ok_or_else(|| {
            AppError::validation("O DMG de atualização não contém um bundle .app.")
        })?;
        if bundle_target.exists() {
            fs::rename(bundle_target, &backup_bundle).map_err(|e| {
                AppError::internal(format!(
                    "Sem permissão para substituir o aplicativo instalado ({}): {e}",
                    bundle_target.display()
                ))
            })?;
        }
        let copy_res = run_status("ditto", &[app_src.as_os_str(), bundle_target.as_os_str()]);
        if let Err(e) = copy_res {
            if backup_bundle.exists() {
                let _ = fs::remove_dir_all(bundle_target);
                let _ = fs::rename(&backup_bundle, bundle_target);
            }
            return Err(e);
        }
        Ok(backup_bundle)
    })();
    let _ = run_status(
        "hdiutil",
        &[OsStr::new("detach"), mount_s, OsStr::new("-force")],
    );
    result
}

#[cfg(not(target_os = "macos"))]
fn install_macos_dmg(_dmg: &Path, _bundle_target: &Path, _rb_dir: &Path) -> AppResult<PathBuf> {
    Err(AppError::conflict(
        "Atualização por DMG só pode ser aplicada no macOS.",
    ))
}

/// Executa o instalador NSIS em modo silencioso e confirma que o alvo continua
/// presente após a instalação.
#[cfg(target_os = "windows")]
fn install_windows_nsis(installer: &Path, target: &Path) -> AppResult<()> {
    let status = std::process::Command::new(installer)
        .arg("/S")
        .status()
        .map_err(|e| AppError::internal(format!("Falha ao executar instalador NSIS: {e}")))?;
    if !status.success() {
        return Err(AppError::internal(format!(
            "Instalador NSIS retornou falha ({}).",
            status
        )));
    }
    if !target.is_file() {
        return Err(AppError::internal(format!(
            "Instalador concluiu, mas o executável alvo não foi encontrado em {}.",
            target.display()
        )));
    }
    Ok(())
}

#[cfg(not(target_os = "windows"))]
fn install_windows_nsis(_installer: &Path, _target: &Path) -> AppResult<()> {
    Err(AppError::conflict(
        "Atualização por instalador NSIS só pode ser aplicada no Windows.",
    ))
}

fn http_agent() -> ureq::Agent {
    ureq::AgentBuilder::new()
        .timeout_connect(std::time::Duration::from_secs(10))
        .timeout_read(std::time::Duration::from_secs(60))
        .timeout_write(std::time::Duration::from_secs(30))
        .build()
}

fn http_get_bytes(url: &str, max_bytes: u64) -> AppResult<Vec<u8>> {
    validate_http_url(url)?;
    let response = http_agent().get(url).call().map_err(|e| {
        AppError::new(
            502,
            format!("Falha ao consultar o feed de atualizações: {e}"),
        )
    })?;
    let mut buf = Vec::new();
    response
        .into_reader()
        .take(max_bytes + 1)
        .read_to_end(&mut buf)
        .map_err(|e| AppError::new(502, format!("Falha ao ler resposta do feed: {e}")))?;
    if buf.len() as u64 > max_bytes {
        return Err(AppError::new(
            502,
            "Resposta do feed de atualizações excede o limite permitido.",
        ));
    }
    Ok(buf)
}

fn parse_version(s: &str) -> (u64, u64, u64) {
    let trimmed = s.trim().trim_start_matches(['v', 'V']);
    let core = trimmed.split(['-', '+']).next().unwrap_or(trimmed);
    let mut nums = core.split('.').map(|p| {
        p.chars()
            .take_while(|c| c.is_ascii_digit())
            .collect::<String>()
            .parse::<u64>()
            .unwrap_or(0)
    });
    (
        nums.next().unwrap_or(0),
        nums.next().unwrap_or(0),
        nums.next().unwrap_or(0),
    )
}

fn version_cmp(a: &str, b: &str) -> Ordering {
    parse_version(a).cmp(&parse_version(b))
}

fn same_platform(a: &str, b: &str) -> bool {
    let norm = |s: &str| match s.trim().to_ascii_lowercase().as_str() {
        "darwin" | "macos" | "mac" | "osx" => "macos".to_string(),
        "win" | "win32" | "windows" => "windows".to_string(),
        other => other.to_string(),
    };
    norm(a) == norm(b)
}

fn same_arch(a: &str, b: &str) -> bool {
    let norm = |s: &str| match s.trim().to_ascii_lowercase().as_str() {
        "arm64" | "aarch64" | "arm64e" => "aarch64".to_string(),
        "amd64" | "x64" | "x86_64" => "x86_64".to_string(),
        "armv7" | "armv7l" | "arm" | "armhf" => "arm".to_string(),
        "i386" | "i686" | "x86" => "x86".to_string(),
        other => other.to_string(),
    };
    norm(a) == norm(b)
}

pub fn select_artifact(manifest: &ManifestPayload) -> Option<&Artifact> {
    manifest.artifacts.iter().find(|a| {
        same_platform(&a.platform, current_platform()) && same_arch(&a.arch, current_arch())
    })
}

fn parse_signed_manifest(bytes: &[u8]) -> AppResult<SignedManifest> {
    serde_json::from_slice(bytes)
        .map_err(|e| AppError::validation(format!("Manifesto de atualização inválido: {e}")))
}

fn verify_signed_manifest(manifest: &SignedManifest) -> AppResult<()> {
    let (pubkey, source) = configured_public_key();
    let outcome = verify_manifest(manifest, &pubkey, PRODUCT_ID);
    if !outcome.valid {
        return Err(AppError::validation(format!(
            "Manifesto de atualização rejeitado ({}): {}",
            source,
            outcome.errors.join("; ")
        )));
    }
    Ok(())
}

fn fetch_feed_manifest() -> AppResult<SignedManifest> {
    let url = feed_url().ok_or_else(|| {
        AppError::bad_request(
            "Nenhum feed de atualizações configurado (KORVETLIA_UPDATER_FEED_URL).",
        )
    })?;
    let bytes = http_get_bytes(&url, MAX_MANIFEST_BYTES)?;
    parse_signed_manifest(&bytes)
}

fn updates_dir(data_dir: &Path) -> PathBuf {
    data_dir.join("updates")
}

fn history_path(data_dir: &Path) -> PathBuf {
    updates_dir(data_dir).join("history.json")
}

fn rollback_state_path(data_dir: &Path) -> PathBuf {
    updates_dir(data_dir).join("rollback-state.json")
}

fn restrict_permissions(path: &Path, mode: u32) {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = fs::set_permissions(path, fs::Permissions::from_mode(mode));
    }
    #[cfg(not(unix))]
    let _ = (path, mode);
}

fn write_private_json(path: &Path, value: &Value) -> AppResult<()> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)
            .map_err(|e| AppError::internal(format!("Falha ao criar pasta do atualizador: {e}")))?;
        restrict_permissions(parent, 0o700);
    }
    let tmp = path.with_extension(format!(
        "{}.tmp-{}",
        path.extension().and_then(|e| e.to_str()).unwrap_or("json"),
        std::process::id()
    ));
    fs::write(&tmp, serde_json::to_vec_pretty(value).unwrap_or_default())
        .map_err(|e| AppError::internal(format!("Falha ao gravar estado do atualizador: {e}")))?;
    restrict_permissions(&tmp, 0o600);
    fs::rename(&tmp, path).map_err(|e| {
        AppError::internal(format!("Falha ao finalizar estado do atualizador: {e}"))
    })?;
    Ok(())
}

fn read_json_file(path: &Path) -> AppResult<Option<Value>> {
    if !path.exists() {
        return Ok(None);
    }
    let text = fs::read_to_string(path)
        .map_err(|e| AppError::internal(format!("Falha ao ler '{}': {e}", path.display())))?;
    let v = serde_json::from_str(&text)
        .map_err(|e| AppError::internal(format!("JSON inválido em '{}': {e}", path.display())))?;
    Ok(Some(v))
}

fn append_history(data_dir: &Path, event: Value) -> AppResult<()> {
    let path = history_path(data_dir);
    let mut items = match read_json_file(&path)? {
        Some(Value::Array(arr)) => arr,
        Some(Value::Object(obj)) => obj
            .get("items")
            .and_then(|v| v.as_array())
            .cloned()
            .unwrap_or_default(),
        _ => Vec::new(),
    };
    let seq = items.len() as i64 + 1;
    let stamp = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let mut obj = match event {
        Value::Object(m) => m,
        other => {
            let mut m = serde_json::Map::new();
            m.insert("detail".into(), other);
            m
        }
    };
    obj.insert("id".into(), json!(format!("upd-{stamp:x}-{seq}")));
    obj.insert("at".into(), json!(now_rfc3339()));
    items.push(Value::Object(obj));
    if items.len() > 200 {
        let start = items.len() - 200;
        items.drain(0..start);
    }
    write_private_json(
        &path,
        &json!({"format": "korvetlia-updater-history", "items": items}),
    )
}

/// Histórico local de verificações, downloads, aplicações, rollbacks e inicializações.
pub fn history_in(data_dir: &Path) -> AppResult<Value> {
    let items = match read_json_file(&history_path(data_dir))? {
        Some(v) => v.get("items").cloned().unwrap_or_else(|| json!([])),
        None => json!([]),
    };
    Ok(json!({"items": items}))
}

fn safe_filename(raw: &str, fallback: &str) -> String {
    let s: String = raw
        .chars()
        .filter(|c| c.is_ascii_alphanumeric() || matches!(c, '.' | '_' | '-'))
        .collect();
    if s.is_empty() || s == "." || s == ".." {
        fallback.to_string()
    } else {
        s
    }
}

fn safe_version(version: &str) -> AppResult<String> {
    let v = version.trim();
    if v.is_empty()
        || v.len() > 64
        || !v
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, '.' | '_' | '-'))
        || v == "."
        || v == ".."
    {
        return Err(AppError::validation("Versão de atualização inválida."));
    }
    Ok(v.to_string())
}

fn artifact_filename(artifact: &Artifact) -> String {
    let raw = artifact
        .url
        .as_deref()
        .unwrap_or("")
        .split(['?', '#'])
        .next()
        .unwrap_or("")
        .rsplit('/')
        .next()
        .unwrap_or("");
    safe_filename(raw, "artifact.bin")
}

fn sha256_file(path: &Path) -> AppResult<(String, u64)> {
    let mut file = fs::File::open(path)
        .map_err(|e| AppError::internal(format!("Falha ao abrir artefato: {e}")))?;
    let mut hasher = Sha256::new();
    let mut buf = [0u8; 64 * 1024];
    let mut total = 0u64;
    loop {
        let n = file
            .read(&mut buf)
            .map_err(|e| AppError::internal(format!("Falha ao ler artefato: {e}")))?;
        if n == 0 {
            break;
        }
        hasher.update(&buf[..n]);
        total += n as u64;
    }
    Ok((hex::encode(hasher.finalize()), total))
}

/// Consulta o feed configurado, verifica assinatura Ed25519 e retorna se há
/// atualização compatível com esta plataforma/arquitetura. Em modo `desativada`
/// nenhuma chamada de rede é feita.
pub fn check_remote_in(data_dir: &Path) -> AppResult<Value> {
    let (mode, _) = configured_mode();
    if mode == UpdateMode::Desativada {
        return Ok(json!({
            "result": "desativada",
            "available": false,
            "current_version": APP_VERSION,
            "message": "Atualizações desativadas; nenhuma chamada de rede foi realizada.",
        }));
    }
    let manifest = fetch_feed_manifest()?;
    verify_signed_manifest(&manifest)?;
    let latest = manifest.payload.version.clone();
    let current = APP_VERSION;
    let artifact = select_artifact(&manifest.payload).cloned();
    let available = version_cmp(&latest, current) == Ordering::Greater && artifact.is_some();
    let result = if artifact.is_none() {
        "sem_artefato"
    } else if available {
        "disponivel"
    } else {
        "atualizado"
    };
    let (_, key_source) = configured_public_key();
    let key_id = manifest.signature.key_id.clone();
    let out = json!({
        "result": result,
        "available": available,
        "current_version": current,
        "latest_version": latest,
        "channel": manifest.payload.channel,
        "published_at": manifest.payload.published_at,
        "notes": manifest.payload.notes,
        "artifact": artifact.as_ref().map(|a| json!({
            "platform": a.platform,
            "arch": a.arch,
            "url": a.url,
            "sha256": a.sha256,
            "size": a.size,
        })),
        "key_id": key_id,
        "public_key_source": key_source,
        "mode": mode.as_str(),
        "manifest": serde_json::to_value(&manifest).unwrap_or(Value::Null),
    });
    let _ = append_history(
        data_dir,
        json!({
            "event": "check",
            "result": result,
            "current_version": current,
            "latest_version": latest,
            "available": available,
        }),
    );
    Ok(out)
}

/// Baixa o artefato para a área de staging, validando tamanho e SHA-256 contra o
/// manifesto assinado. Não instala nada e não altera o binário em execução.
/// `manifest` opcional permite usar o manifesto já retornado pela consulta;
/// sem ele o feed é consultado novamente.
pub fn download_update_in(data_dir: &Path, manifest: Option<&Value>) -> AppResult<Value> {
    let (mode, _) = configured_mode();
    match mode {
        UpdateMode::Desativada => {
            return Err(AppError::conflict(
                "Atualizações desativadas: nenhum download será realizado.",
            ))
        }
        UpdateMode::Manual => {
            return Err(AppError::conflict(
                "Modo manual: baixe o artefato pela URL oficial e aplique manualmente; download automático não é permitido.",
            ))
        }
        UpdateMode::Assistida => {}
    }
    let signed = match manifest {
        Some(v) => serde_json::from_value::<SignedManifest>(v.clone())
            .map_err(|e| AppError::validation(format!("Manifesto de atualização inválido: {e}")))?,
        None => fetch_feed_manifest()?,
    };
    verify_signed_manifest(&signed)?;
    let version = safe_version(&signed.payload.version)?;
    let artifact = select_artifact(&signed.payload).cloned().ok_or_else(|| {
        AppError::not_found(format!(
            "O manifesto não possui artefato para {} / {}.",
            current_platform(),
            current_arch()
        ))
    })?;
    let url = artifact
        .url
        .as_deref()
        .filter(|u| !u.trim().is_empty())
        .ok_or_else(|| AppError::validation("Artefato do manifesto sem URL de download."))?;
    validate_http_url(url)?;
    if artifact.size == 0 {
        return Err(AppError::validation(
            "Artefato do manifesto com tamanho inválido (0 bytes).",
        ));
    }
    if artifact.size > MAX_ARTIFACT_BYTES {
        return Err(AppError::validation(
            "Artefato do manifesto excede o limite permitido.",
        ));
    }
    if artifact.sha256.len() != 64 || !artifact.sha256.chars().all(|c| c.is_ascii_hexdigit()) {
        return Err(AppError::validation(
            "Hash SHA-256 do artefato no manifesto é inválido.",
        ));
    }
    let filename = artifact_filename(&artifact);
    let stage_dir = updates_dir(data_dir).join(&version);
    fs::create_dir_all(&stage_dir)
        .map_err(|e| AppError::internal(format!("Falha ao criar pasta de staging: {e}")))?;
    restrict_permissions(&updates_dir(data_dir), 0o700);
    restrict_permissions(&stage_dir, 0o700);
    let final_path = stage_dir.join(&filename);
    let part_path = stage_dir.join(format!(".{filename}.part"));
    let _ = fs::remove_file(&part_path);
    write_private_json(
        &stage_dir.join("manifest.json"),
        &serde_json::to_value(&signed).unwrap(),
    )?;

    let result = (|| -> AppResult<(String, u64)> {
        let response = http_agent().get(url).call().map_err(|e| {
            AppError::new(
                502,
                format!("Falha ao baixar o artefato de atualização: {e}"),
            )
        })?;
        let mut reader = response.into_reader().take(MAX_ARTIFACT_BYTES + 1);
        let mut file = fs::File::create(&part_path)
            .map_err(|e| AppError::internal(format!("Falha ao criar arquivo temporário: {e}")))?;
        restrict_permissions(&part_path, 0o600);
        let mut hasher = Sha256::new();
        let mut total = 0u64;
        let mut buf = [0u8; 64 * 1024];
        loop {
            let n = reader
                .read(&mut buf)
                .map_err(|e| AppError::new(502, format!("Falha ao receber artefato: {e}")))?;
            if n == 0 {
                break;
            }
            total += n as u64;
            if total > MAX_ARTIFACT_BYTES {
                return Err(AppError::validation(
                    "Artefato baixado excede o limite permitido.",
                ));
            }
            hasher.update(&buf[..n]);
            file.write_all(&buf[..n])
                .map_err(|e| AppError::internal(format!("Falha ao gravar artefato: {e}")))?;
        }
        file.sync_all()
            .map_err(|e| AppError::internal(format!("Falha ao sincronizar artefato: {e}")))?;
        drop(file);
        if total != artifact.size {
            return Err(AppError::validation(format!(
                "Tamanho do artefato divergente: esperado {}, recebido {total}.",
                artifact.size
            )));
        }
        let actual_sha = hex::encode(hasher.finalize());
        if !verify_artifact_hash(&artifact, &actual_sha) {
            return Err(AppError::validation(format!(
                "Hash SHA-256 do artefato divergente: esperado {}, recebido {actual_sha}.",
                artifact.sha256
            )));
        }
        Ok((actual_sha, total))
    })();
    let (actual_sha, total) = match result {
        Ok(v) => v,
        Err(e) => {
            let _ = fs::remove_file(&part_path);
            return Err(e);
        }
    };
    fs::rename(&part_path, &final_path)
        .map_err(|e| AppError::internal(format!("Falha ao finalizar download do artefato: {e}")))?;
    restrict_permissions(&final_path, 0o600);
    let _ = append_history(
        data_dir,
        json!({
            "event": "download",
            "version": version,
            "sha256": actual_sha,
            "size": total,
            "filename": filename,
        }),
    );
    Ok(json!({
        "result": "baixado",
        "version": version,
        "sha256": actual_sha,
        "size": total,
        "filename": filename,
        "staged_path": final_path.to_string_lossy(),
    }))
}

fn find_staged_manifest(
    data_dir: &Path,
    version: Option<&str>,
) -> AppResult<(String, PathBuf, SignedManifest)> {
    let root = updates_dir(data_dir);
    if !root.is_dir() {
        return Err(AppError::not_found(
            "Nenhuma atualização baixada/encontrada para aplicar.",
        ));
    }
    let mut dirs: Vec<(String, PathBuf)> = Vec::new();
    for entry in fs::read_dir(&root)
        .map_err(|e| AppError::internal(format!("Falha ao listar atualizações: {e}")))?
    {
        let entry = entry.map_err(|e| AppError::internal(format!("Falha ao ler pasta: {e}")))?;
        let ft = entry
            .file_type()
            .map_err(|e| AppError::internal(format!("Falha ao inspecionar pasta: {e}")))?;
        if !ft.is_dir() {
            continue;
        }
        let name = entry.file_name().to_string_lossy().to_string();
        if name == "rollback" {
            continue;
        }
        if let Some(wanted) = version {
            if name != wanted {
                continue;
            }
        }
        if entry.path().join("manifest.json").is_file() {
            dirs.push((name, entry.path()));
        }
    }
    if dirs.is_empty() {
        return Err(AppError::not_found(match version {
            Some(v) => format!("Nenhuma atualização baixada para a versão {v}."),
            None => "Nenhuma atualização baixada/encontrada para aplicar.".to_string(),
        }));
    }
    dirs.sort_by(|a, b| version_cmp(&a.0, &b.0));
    let (ver, dir) = dirs.pop().unwrap();
    let manifest_v = read_json_file(&dir.join("manifest.json"))?
        .ok_or_else(|| AppError::not_found("Manifesto da atualização baixada não encontrado."))?;
    let manifest: SignedManifest = serde_json::from_value(manifest_v)
        .map_err(|e| AppError::validation(format!("Manifesto salvo inválido: {e}")))?;
    Ok((ver, dir, manifest))
}

fn replace_file_atomic(target: &Path, new_file: &Path) -> AppResult<()> {
    let parent = target
        .parent()
        .ok_or_else(|| AppError::internal("Destino de instalação sem diretório pai."))?;
    fs::create_dir_all(parent).map_err(|e| {
        AppError::internal(format!("Falha ao preparar diretório de instalação: {e}"))
    })?;
    let file_name = target.file_name().and_then(|n| n.to_str()).unwrap_or("app");
    let tmp = parent.join(format!(".{file_name}.update-{}.tmp", std::process::id()));
    let _ = fs::remove_file(&tmp);
    fs::copy(new_file, &tmp)
        .map_err(|e| AppError::internal(format!("Falha ao preparar novo binário: {e}")))?;
    if let Ok(meta) = fs::metadata(target) {
        let _ = fs::set_permissions(&tmp, meta.permissions());
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        if let Ok(meta) = fs::metadata(target) {
            let mode = meta.permissions().mode();
            let _ = fs::set_permissions(&tmp, fs::Permissions::from_mode(mode | 0o100));
        }
    }
    if let Ok(f) = fs::File::open(&tmp) {
        let _ = f.sync_all();
    }
    #[cfg(windows)]
    {
        match fs::rename(&tmp, target) {
            Ok(()) => return Ok(()),
            Err(_) => {
                let old = parent.join(format!(".{file_name}.old-{}", std::process::id()));
                let _ = fs::remove_file(&old);
                fs::rename(target, &old).map_err(|e| {
                    AppError::internal(format!("Falha ao preparar substituição: {e}"))
                })?;
                if let Err(e) = fs::rename(&tmp, target) {
                    let _ = fs::rename(&old, target);
                    return Err(AppError::internal(format!(
                        "Falha ao substituir binário: {e}"
                    )));
                }
                let _ = fs::remove_file(&old);
                return Ok(());
            }
        }
    }
    #[cfg(not(windows))]
    {
        fs::rename(&tmp, target)
            .map_err(|e| AppError::internal(format!("Falha ao substituir binário: {e}")))
    }
}

/// Em Android/iOS as atualizações são gerenciadas exclusivamente pelas lojas oficiais.
#[cfg(any(target_os = "android", target_os = "ios"))]
pub fn apply_update_in(
    _conn: &Connection,
    _data_dir: &Path,
    _confirm: bool,
    _version: Option<&str>,
) -> AppResult<Value> {
    Err(AppError::conflict(
        "Em Android/iOS as atualizações são gerenciadas pela loja oficial (Google Play/App Store).",
    ))
}

/// Aplica uma atualização previamente baixada: exige confirmação, cria backup do
/// banco e do binário atual, substitui o alvo de forma atômica e registra estado
/// para rollback. As migrações ocorrem na próxima inicialização do novo binário.
#[cfg(not(any(target_os = "android", target_os = "ios")))]
pub fn apply_update_in(
    conn: &Connection,
    data_dir: &Path,
    confirm: bool,
    version: Option<&str>,
) -> AppResult<Value> {
    let (mode, _) = configured_mode();
    if mode != UpdateMode::Assistida {
        return Err(AppError::conflict(
            "Aplicação automática exige modo 'assistida'. Em modo manual aplique o pacote oficial manualmente.",
        ));
    }
    if !confirm {
        return Err(AppError::validation(
            "Aplicação de atualização exige confirmação explícita (confirm=true).",
        ));
    }
    let wanted = match version {
        Some(v) => Some(safe_version(v)?),
        None => None,
    };
    let (ver, stage_dir, signed) = find_staged_manifest(data_dir, wanted.as_deref())?;
    verify_signed_manifest(&signed)?;
    if version_cmp(&ver, APP_VERSION) != Ordering::Greater {
        return Err(AppError::validation(format!(
            "A versão baixada ({ver}) não é mais nova que a instalada ({APP_VERSION})."
        )));
    }
    let artifact = select_artifact(&signed.payload).cloned().ok_or_else(|| {
        AppError::not_found("Manifesto sem artefato compatível com este dispositivo.")
    })?;
    let artifact_path = stage_dir.join(artifact_filename(&artifact));
    if !artifact_path.is_file() {
        return Err(AppError::not_found(
            "Arquivo do artefato não encontrado no staging; baixe novamente.",
        ));
    }
    let (sha, size) = sha256_file(&artifact_path)?;
    if size != artifact.size || !verify_artifact_hash(&artifact, &sha) {
        return Err(AppError::validation(
            "Artefato em staging não confere mais com o manifesto assinado; download rejeitado.",
        ));
    }
    let explicit_target = update_install_target();
    let target = explicit_target
        .clone()
        .or_else(|| std::env::current_exe().ok())
        .ok_or_else(|| {
            AppError::internal("Não foi possível determinar o binário alvo da atualização.")
        })?;
    if !target.is_file() {
        return Err(AppError::not_found(format!(
            "Binário alvo da atualização não encontrado: {}",
            target.display()
        )));
    }
    let filename = artifact_filename(&artifact);
    let kind = classify_installer(current_platform(), &filename, explicit_target.is_some());

    // 1) Backup do banco e preparação do diretório de rollback.
    let stamp = chrono::Local::now().format("%Y%m%d-%H%M%S").to_string();
    let rb_dir = updates_dir(data_dir).join("rollback").join(&stamp);
    fs::create_dir_all(&rb_dir)
        .map_err(|e| AppError::internal(format!("Falha ao criar pasta de rollback: {e}")))?;
    restrict_permissions(&updates_dir(data_dir), 0o700);
    restrict_permissions(&updates_dir(data_dir).join("rollback"), 0o700);
    restrict_permissions(&rb_dir, 0o700);
    let backup_res = backup::create_backup(conn, data_dir, Some(&format!("pre-update-{ver}")))?;
    let backup_id = backup_res
        .get("id")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    if backup_id.is_empty() {
        return Err(AppError::internal(
            "Backup pré-atualização não retornou identificador.",
        ));
    }

    let (mode_name, managed_target, target_backup, state): (&str, PathBuf, PathBuf, Value) =
        match kind {
            InstallerKind::MacOsDmg => {
                let bundle = macos_bundle_from_exe(&target)?;
                if !bundle.is_dir() {
                    return Err(AppError::not_found(format!(
                        "Bundle .app alvo não encontrado: {}",
                        bundle.display()
                    )));
                }
                let backup_bundle = rb_dir.join("previous-bundle.app");
                let st = json!({
                    "status": "applying",
                    "mode": "macos_bundle",
                    "version": ver,
                    "previous_version": APP_VERSION,
                    "backup_id": backup_id,
                    "target": bundle.to_string_lossy(),
                    "target_backup": backup_bundle.to_string_lossy(),
                    "staged_sha256": sha,
                    "applied_at": Value::Null,
                    "verified_at": Value::Null,
                });
                ("macos_bundle", bundle, backup_bundle, st)
            }
            other => {
                let target_backup = rb_dir.join("previous-target.bin");
                fs::copy(&target, &target_backup).map_err(|e| {
                    AppError::internal(format!("Falha ao copiar binário anterior: {e}"))
                })?;
                let (previous_sha, _) = sha256_file(&target_backup)?;
                let mode_name = match other {
                    InstallerKind::WindowsNsis => "windows_nsis",
                    _ => "raw_binary",
                };
                let st = json!({
                    "status": "applying",
                    "mode": mode_name,
                    "version": ver,
                    "previous_version": APP_VERSION,
                    "backup_id": backup_id,
                    "target": target.to_string_lossy(),
                    "target_backup": target_backup.to_string_lossy(),
                    "previous_target_sha256": previous_sha,
                    "staged_sha256": sha,
                    "applied_at": Value::Null,
                    "verified_at": Value::Null,
                });
                (mode_name, target.clone(), target_backup, st)
            }
        };

    // 2) Grava estado ANTES de substituir: se a substituição falhar, o estado
    // permanece recuperável e o backup do banco já existe.
    write_private_json(&rollback_state_path(data_dir), &state)?;

    // 3) Aplica conforme o tipo de pacote/plataforma.
    let apply_result: AppResult<()> = match kind {
        InstallerKind::RawBinary => replace_file_atomic(&managed_target, &artifact_path),
        InstallerKind::WindowsNsis => {
            let res = install_windows_nsis(&artifact_path, &managed_target);
            if res.is_err() && target_backup.is_file() {
                let _ = replace_file_atomic(&managed_target, &target_backup);
            }
            res
        }
        InstallerKind::MacOsDmg => {
            install_macos_dmg(&artifact_path, &managed_target, &rb_dir).map(|_| ())
        }
    };
    if let Err(e) = apply_result {
        let _ = fs::remove_file(rollback_state_path(data_dir));
        return Err(e);
    }
    let mut state = state;
    if let Some(obj) = state.as_object_mut() {
        obj.insert("status".into(), json!("applied"));
        obj.insert("applied_at".into(), json!(now_rfc3339()));
    }
    write_private_json(&rollback_state_path(data_dir), &state)?;

    crate::db::audit(
        conn,
        "sistema",
        "aplicar_atualizacao",
        Some("updates"),
        Some(&ver),
        Some(&format!("backup_id={backup_id} sha256={sha}")),
    );
    let _ = append_history(
        data_dir,
        json!({
            "event": "apply",
            "version": ver,
            "previous_version": APP_VERSION,
            "sha256": sha,
            "backup_id": backup_id,
            "mode": mode_name,
            "target": managed_target.to_string_lossy(),
        }),
    );
    Ok(json!({
        "result": "aplicado",
        "status": "applied",
        "version": ver,
        "previous_version": APP_VERSION,
        "sha256": sha,
        "backup_id": backup_id,
        "mode": mode_name,
        "rollback_available": true,
        "restart_required": true,
        "message": "Atualização aplicada. Reinicie o aplicativo para executar as migrações e concluir a verificação.",
    }))
}

/// Reverte a última atualização aplicada: restaura o binário anterior e o backup
/// do banco criado antes da atualização. Exige confirmação explícita.
pub fn rollback_update_in(
    conn: &mut Connection,
    db_path: &Path,
    data_dir: &Path,
    confirm: bool,
) -> AppResult<Value> {
    if !confirm {
        return Err(AppError::validation(
            "Rollback exige confirmação explícita (confirm=true).",
        ));
    }
    let state_path = rollback_state_path(data_dir);
    let mut state = read_json_file(&state_path)?
        .ok_or_else(|| AppError::not_found("Nenhuma atualização aplicada para reverter."))?;
    let status = state
        .get("status")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    if status == "rolled_back" {
        return Err(AppError::conflict("A última atualização já foi revertida."));
    }
    let version = state
        .get("version")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let previous_version = state
        .get("previous_version")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let backup_id = state
        .get("backup_id")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let target = PathBuf::from(state.get("target").and_then(|v| v.as_str()).unwrap_or(""));
    let target_backup = PathBuf::from(
        state
            .get("target_backup")
            .and_then(|v| v.as_str())
            .unwrap_or(""),
    );
    let mode = state
        .get("mode")
        .and_then(|v| v.as_str())
        .unwrap_or("raw_binary")
        .to_string();
    if backup_id.is_empty() || target.as_os_str().is_empty() {
        return Err(AppError::validation(
            "Estado de rollback incompleto: backup do binário ou identificador do backup ausente.",
        ));
    }
    if mode == "macos_bundle" {
        if !target_backup.is_dir() {
            return Err(AppError::validation(
                "Estado de rollback incompleto: bundle anterior de backup ausente.",
            ));
        }
        let rolled_aside = target.with_file_name(format!(
            "{}.rolled-back-{}",
            target.file_name().and_then(|n| n.to_str()).unwrap_or("app"),
            std::process::id()
        ));
        if target.exists() {
            fs::rename(&target, &rolled_aside).map_err(|e| {
                AppError::internal(format!("Falha ao preparar rollback do bundle macOS: {e}"))
            })?;
        }
        if let Err(e) = fs::rename(&target_backup, &target) {
            if rolled_aside.exists() {
                let _ = fs::rename(&rolled_aside, &target);
            }
            return Err(AppError::internal(format!(
                "Falha ao restaurar bundle macOS de backup: {e}"
            )));
        }
        let _ = fs::remove_dir_all(&rolled_aside);
    } else {
        if !target_backup.is_file() {
            return Err(AppError::validation(
                "Estado de rollback incompleto: backup do binário anterior ausente.",
            ));
        }
        let expected_prev_sha = state
            .get("previous_target_sha256")
            .and_then(|v| v.as_str())
            .unwrap_or("");
        let (actual_prev_sha, _) = sha256_file(&target_backup)?;
        if !expected_prev_sha.is_empty() && actual_prev_sha != expected_prev_sha {
            return Err(AppError::validation(
                "Backup do binário anterior corrompido (SHA-256 divergente); rollback abortado.",
            ));
        }
        replace_file_atomic(&target, &target_backup)?;
    }
    let restored = backup::restore_backup(conn, db_path, data_dir, &backup_id, true)?;
    if let Some(obj) = state.as_object_mut() {
        obj.insert("status".into(), json!("rolled_back"));
        obj.insert("rolled_back_at".into(), json!(now_rfc3339()));
        obj.insert("restore_backup".into(), restored);
    }
    write_private_json(&state_path, &state)?;
    let _ = append_history(
        data_dir,
        json!({
            "event": "rollback",
            "from_version": version,
            "restored_version": previous_version,
            "backup_id": backup_id,
        }),
    );
    Ok(json!({
        "result": "revertido",
        "status": "rolled_back",
        "rolled_back_from": version,
        "restored_version": previous_version,
        "backup_id": backup_id,
        "restart_required": true,
    }))
}

/// Marca como verificada a atualização aplicada quando o novo binário inicia e
/// abre o banco com sucesso (executa migrações antes desta chamada).
pub fn mark_startup_success(data_dir: &Path) {
    let path = rollback_state_path(data_dir);
    let Ok(Some(mut state)) = read_json_file(&path) else {
        return;
    };
    let status = state
        .get("status")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let version = state
        .get("version")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    if status == "applied" && version == APP_VERSION {
        if let Some(obj) = state.as_object_mut() {
            obj.insert("status".into(), json!("verified"));
            obj.insert("verified_at".into(), json!(now_rfc3339()));
        }
        let _ = write_private_json(&path, &state);
        let _ = append_history(data_dir, json!({"event": "verified", "version": version}));
    }
}

#[cfg(test)]
mod unit_tests {
    use super::*;

    #[test]
    fn classifies_packaged_installers_per_platform() {
        assert_eq!(
            classify_installer(
                "windows",
                "korvetlia-suite-0.4.0-windows-x86_64-setup.exe",
                false
            ),
            InstallerKind::WindowsNsis
        );
        assert_eq!(
            classify_installer("macos", "korvetlia-suite-0.4.0-macos-aarch64.dmg", false),
            InstallerKind::MacOsDmg
        );
        assert_eq!(
            classify_installer(
                "linux",
                "korvetlia-suite-0.4.0-linux-x86_64.AppImage",
                false
            ),
            InstallerKind::RawBinary
        );
        assert_eq!(
            classify_installer("windows", "setup.exe", true),
            InstallerKind::RawBinary
        );
        assert_eq!(
            classify_installer("macos", "app.dmg", true),
            InstallerKind::RawBinary
        );
    }

    #[test]
    fn requires_https_except_loopback_for_tests() {
        assert!(validate_http_url("https://github.com/Korvetlia-Labs/korvetlia-suite").is_ok());
        assert!(validate_http_url("http://127.0.0.1:8080/manifest.json").is_ok());
        assert!(validate_http_url("http://localhost:9000/a").is_ok());
        assert!(validate_http_url("http://[::1]:9000/a").is_ok());
        assert!(validate_http_url("http://example.com/manifest.json").is_err());
        assert!(validate_http_url("http://user@127.0.0.1/manifest.json").is_err());
        assert!(validate_http_url("ftp://example.com/a").is_err());
    }
}
