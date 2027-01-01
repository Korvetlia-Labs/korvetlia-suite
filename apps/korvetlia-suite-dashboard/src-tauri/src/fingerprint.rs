//! Fingerprint de dispositivo `uol-hw-v1` (mesmo algoritmo do UOL Agent/License Manager).
//!
//! Componentes: identificador de máquina do SO + UUID do produto (DMI/SMBIOS) + plataforma.
//! Nunca são usados IP, MAC ou hostname. Somente o hash SHA-256 final é exposto.

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

pub const ALGORITHM: &str = "uol-hw-v1";

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct FingerprintInfo {
    pub algorithm: String,
    pub platform: String,
    pub fingerprint: String,
    pub machine_id_present: bool,
    pub product_uuid_present: bool,
    pub warnings: Vec<String>,
}

pub fn fingerprint_from_components(
    platform: &str,
    machine_id: &str,
    product_uuid: &str,
) -> FingerprintInfo {
    let platform = platform.trim().to_ascii_lowercase();
    let machine_id = machine_id.trim();
    let product_uuid = product_uuid.trim();
    let mut warnings = Vec::new();
    let machine_id_present = !machine_id.is_empty();
    let product_uuid_present = !product_uuid.is_empty();
    if !machine_id_present {
        warnings.push("machine_id ausente: usando cadeia vazia (entropia reduzida)".to_string());
    }
    if !product_uuid_present {
        warnings.push("product_uuid ausente: usando cadeia vazia (entropia reduzida)".to_string());
    }
    if platform.is_empty() {
        warnings.push("plataforma vazia: fingerprint não é portável".to_string());
    }
    let canonical = format!(
        "uol-hw-v1\nplatform={platform}\nmachine_id={machine_id}\nproduct_uuid={product_uuid}\n"
    );
    let digest = Sha256::digest(canonical.as_bytes());
    FingerprintInfo {
        algorithm: ALGORITHM.to_string(),
        platform,
        fingerprint: hex::encode(digest),
        machine_id_present,
        product_uuid_present,
        warnings,
    }
}

pub fn detect_platform() -> &'static str {
    if cfg!(target_os = "windows") {
        "windows"
    } else if cfg!(target_os = "macos") {
        "macos"
    } else if cfg!(target_os = "linux") {
        "linux"
    } else if cfg!(target_os = "android") {
        "android"
    } else if cfg!(target_os = "ios") {
        "ios"
    } else {
        std::env::consts::OS
    }
}

pub fn current_fingerprint() -> Result<FingerprintInfo, String> {
    let platform = detect_platform();
    let (machine_id, product_uuid) = collect_components(platform)?;
    Ok(fingerprint_from_components(
        platform,
        &machine_id,
        &product_uuid,
    ))
}

/// Identidade estável por instalação para plataformas móveis (Android/iOS).
///
/// Não usa IMEI, MAC, Android ID, IDFA ou IDFV: gera um identificador aleatório
/// de 128 bits na primeira execução e o persiste no diretório privado do app
/// (`device_identity.json`, permissão 0600). O algoritmo continua sendo o
/// `uol-hw-v1` (mesmo formato de fingerprint do UOL/License Manager).
/// Identificador aleatório persistido por instalação em Android/iOS (128 bits).
pub fn mobile_install_id(data_dir: &std::path::Path, platform: &str) -> Result<String, String> {
    let platform = platform.trim().to_ascii_lowercase();
    if platform.is_empty() {
        return Err("plataforma vazia para identidade de instalação".to_string());
    }
    std::fs::create_dir_all(data_dir)
        .map_err(|e| format!("não foi possível criar diretório de identidade: {e}"))?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = std::fs::set_permissions(data_dir, std::fs::Permissions::from_mode(0o700));
    }
    let path = data_dir.join("device_identity.json");
    let existing = std::fs::read_to_string(&path)
        .ok()
        .and_then(|s| serde_json::from_str::<serde_json::Value>(&s).ok())
        .and_then(|v| {
            let p = v.get("platform").and_then(|x| x.as_str()).unwrap_or("");
            let id = v.get("install_id").and_then(|x| x.as_str()).unwrap_or("");
            if p == platform && id.len() == 32 && id.chars().all(|c| c.is_ascii_hexdigit()) {
                Some(id.to_string())
            } else {
                None
            }
        });
    let install_id = match existing {
        Some(id) => id,
        None => {
            let mut buf = [0u8; 16];
            getrandom::getrandom(&mut buf)
                .map_err(|e| format!("falha ao gerar identidade de instalação: {e}"))?;
            let id: String = buf.iter().map(|b| format!("{b:02x}")).collect();
            let body = serde_json::json!({
                "format": "korvetlia-device-identity",
                "version": 1,
                "platform": platform,
                "install_id": id,
            });
            let tmp = path.with_extension("json.tmp");
            std::fs::write(&tmp, serde_json::to_vec_pretty(&body).unwrap_or_default())
                .map_err(|e| format!("falha ao gravar identidade de instalação: {e}"))?;
            #[cfg(unix)]
            {
                use std::os::unix::fs::PermissionsExt;
                let _ = std::fs::set_permissions(&tmp, std::fs::Permissions::from_mode(0o600));
            }
            std::fs::rename(&tmp, &path)
                .map_err(|e| format!("falha ao finalizar identidade de instalação: {e}"))?;
            id
        }
    };
    Ok(install_id)
}

pub fn install_fingerprint_in(
    data_dir: &std::path::Path,
    platform: &str,
) -> Result<FingerprintInfo, String> {
    let platform = platform.trim().to_ascii_lowercase();
    let install_id = mobile_install_id(data_dir, &platform)?;
    let mut info = fingerprint_from_components(&platform, &install_id, "");
    info.warnings = vec![
        "Identidade de instalação por app (Android/iOS): reinstalação ou limpeza de dados gera nova identificação local (informativa); o mesmo serial do titular continua válido e pode ser reativado offline, sem novo pagamento.".to_string(),
    ];
    Ok(info)
}

/// Fingerprint adequado à plataforma: desktop usa identificadores do SO
/// (uol-hw-v1); Android/iOS usam a identidade persistida no diretório privado.
pub fn current_fingerprint_in(
    data_dir: Option<&std::path::Path>,
) -> Result<FingerprintInfo, String> {
    #[cfg(any(target_os = "android", target_os = "ios"))]
    {
        let dir = data_dir.ok_or_else(|| {
            "diretório de dados obrigatório para identidade em Android/iOS".to_string()
        })?;
        install_fingerprint_in(dir, detect_platform())
    }
    #[cfg(not(any(target_os = "android", target_os = "ios")))]
    {
        let _ = data_dir;
        current_fingerprint()
    }
}

#[cfg(target_os = "linux")]
fn collect_components(platform: &str) -> Result<(String, String), String> {
    if platform != "linux" {
        return Err(format!(
            "plataforma não suportada para coleta de fingerprint: {platform}"
        ));
    }
    Ok((
        read_first_existing(&["/etc/machine-id", "/var/lib/dbus/machine-id"]),
        read_first_existing(&["/sys/class/dmi/id/product_uuid"]),
    ))
}

#[cfg(target_os = "linux")]
fn read_first_existing(paths: &[&str]) -> String {
    for path in paths {
        if let Ok(content) = std::fs::read_to_string(path) {
            let trimmed = content.trim();
            if !trimmed.is_empty() {
                return trimmed.to_string();
            }
        }
    }
    String::new()
}

#[cfg(any(target_os = "windows", target_os = "macos"))]
fn run_fixed(program: &str, args: &[&str]) -> Option<String> {
    let output = std::process::Command::new(program)
        .args(args)
        .output()
        .ok()?;
    if !output.status.success() {
        return None;
    }
    String::from_utf8(output.stdout).ok()
}

#[cfg(any(target_os = "windows", test))]
pub fn parse_reg_machine_guid(output: &str) -> Option<String> {
    for line in output.lines() {
        if line.contains("MachineGuid") {
            if let Some(value) = line.split_whitespace().last() {
                let value = value.trim();
                if !value.is_empty() {
                    return Some(value.to_string());
                }
            }
        }
    }
    None
}

#[cfg(any(target_os = "windows", test))]
pub fn parse_plain_uuid(output: &str) -> Option<String> {
    output
        .lines()
        .map(str::trim)
        .find(|l| !l.is_empty() && !l.eq_ignore_ascii_case("uuid"))
        .map(|s| s.to_string())
}

#[cfg(any(test, target_os = "macos"))]
pub fn parse_ioreg_platform_uuid(output: &str) -> Option<String> {
    for line in output.lines() {
        if line.contains("\"IOPlatformUUID\"") {
            let (_, rhs) = line.split_once('=')?;
            let rhs = rhs.trim().trim_matches('"');
            if !rhs.is_empty() {
                return Some(rhs.to_string());
            }
        }
    }
    None
}

#[cfg(target_os = "windows")]
fn collect_components(platform: &str) -> Result<(String, String), String> {
    let _ = platform;
    let machine_id = run_fixed(
        "reg",
        &[
            "query",
            r"HKLM\SOFTWARE\Microsoft\Cryptography",
            "/v",
            "MachineGuid",
        ],
    )
    .and_then(|out| parse_reg_machine_guid(&out))
    .unwrap_or_default();
    let product_uuid = run_fixed(
        "powershell",
        &[
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "(Get-CimInstance -ClassName Win32_ComputerSystemProduct).UUID",
        ],
    )
    .and_then(|out| parse_plain_uuid(&out))
    .unwrap_or_default();
    Ok((machine_id, product_uuid))
}

#[cfg(target_os = "macos")]
fn collect_components(platform: &str) -> Result<(String, String), String> {
    let _ = platform;
    let uuid = run_fixed("ioreg", &["-rd1", "-c", "IOPlatformExpertDevice"])
        .and_then(|out| parse_ioreg_platform_uuid(&out))
        .unwrap_or_default();
    Ok((String::new(), uuid))
}

#[cfg(not(any(target_os = "linux", target_os = "windows", target_os = "macos")))]
fn collect_components(platform: &str) -> Result<(String, String), String> {
    Err(format!("plataforma sem coleta de fingerprint: {platform}"))
}

fn sha256_opt_component(value: &str) -> Option<String> {
    let trimmed = value.trim();
    if trimmed.is_empty() {
        None
    } else {
        Some(hex::encode(Sha256::digest(trimmed.as_bytes())))
    }
}

/// Hardware atual no formato do licenciamento v2 (somente hashes dos componentes).
pub fn current_hardware_info(
    data_dir: Option<&std::path::Path>,
) -> Result<crate::kva::HardwareInfo, String> {
    let platform = detect_platform().to_string();
    #[cfg(any(target_os = "android", target_os = "ios"))]
    {
        let dir = data_dir.ok_or_else(|| {
            "diretório de dados obrigatório para identidade em Android/iOS".to_string()
        })?;
        let install_id = mobile_install_id(dir, &platform)?;
        let info = fingerprint_from_components(&platform, &install_id, "");
        let machine_sha = sha256_opt_component(&install_id);
        return Ok(crate::kva::HardwareInfo {
            platform,
            algorithm: ALGORITHM.to_string(),
            fingerprint: info.fingerprint,
            machine_id_sha256: machine_sha,
            product_uuid_sha256: None,
        });
    }
    #[cfg(not(any(target_os = "android", target_os = "ios")))]
    {
        let _ = data_dir;
        let (machine_id, product_uuid) = collect_components(&platform)?;
        let info = fingerprint_from_components(&platform, &machine_id, &product_uuid);
        Ok(crate::kva::HardwareInfo {
            platform,
            algorithm: ALGORITHM.to_string(),
            fingerprint: info.fingerprint,
            machine_id_sha256: sha256_opt_component(&machine_id),
            product_uuid_sha256: sha256_opt_component(&product_uuid),
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn fixed_vector_matches_uol_hardware() {
        let info = fingerprint_from_components("linux", "abc", "def");
        assert_eq!(
            info.fingerprint,
            "4b78c12a181b448ce9f86591321be10f36d31ce7648d835c39cdc133ff6eb457"
        );
        assert_eq!(info.algorithm, "uol-hw-v1");
        assert!(info.machine_id_present && info.product_uuid_present);
        assert!(info.warnings.is_empty());
    }

    #[test]
    fn normalizes_whitespace_and_platform() {
        let a = fingerprint_from_components("linux", "abc", "def");
        let b = fingerprint_from_components("  LINUX \n", " abc\n", "def\r\n");
        assert_eq!(a.fingerprint, b.fingerprint);
        let c = fingerprint_from_components("linux", "", "");
        assert_eq!(c.warnings.len(), 2);
    }

    #[test]
    fn parses_windows_and_macos_fields() {
        assert_eq!(
            parse_reg_machine_guid("    MachineGuid    REG_SZ    1234-ABCD\n"),
            Some("1234-ABCD".into())
        );
        assert_eq!(parse_plain_uuid("UUID\nABC-DEF\n"), Some("ABC-DEF".into()));
        assert_eq!(
            parse_ioreg_platform_uuid("  \"IOPlatformUUID\" = \"00112233-4455\"\n"),
            Some("00112233-4455".into())
        );
    }
}
