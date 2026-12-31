//! Testes da ativação por serial textual KVS1 (sem arquivos de licença no fluxo do cliente).

use base64::Engine;
use ed25519_dalek::{Signer, SigningKey};
use korvetlia_dashboard::db::{now_rfc3339, open_in_memory};
use korvetlia_dashboard::fingerprint;
use korvetlia_dashboard::license::{activate_serial_in, license_status_in};
use korvetlia_dashboard::serial::{EMBEDDED_KEYRING, KEYRING_ENV};
use serde_json::json;
use std::sync::Mutex;

static ENV_LOCK: Mutex<()> = Mutex::new(());

struct EnvGuard(Vec<(String, Option<String>)>);
impl EnvGuard {
    fn new(key: &str, val: Option<&str>) -> Self {
        let old = std::env::var(key).ok();
        match val {
            Some(v) => std::env::set_var(key, v),
            None => std::env::remove_var(key),
        }
        EnvGuard(vec![(key.to_string(), old)])
    }
}
impl Drop for EnvGuard {
    fn drop(&mut self) {
        for (k, v) in &self.0 {
            match v {
                Some(v) => std::env::set_var(k, v),
                None => std::env::remove_var(k),
            }
        }
    }
}

fn sign_test_serial(
    fp: &str,
    product_id: &str,
    license_type: &str,
    expires: &str,
    status: &str,
    fp_in_serial: &str,
    key_id_override: Option<&str>,
) -> (String, String, String) {
    let sk = SigningKey::from_bytes(&[9u8; 32]);
    let vk = sk.verifying_key().to_bytes();
    use sha2::{Digest, Sha256};
    let key_id = format!("key_{}", hex::encode(&Sha256::digest(vk)[..8]));
    let key_id_used = key_id_override.unwrap_or(&key_id);
    let fp_alg = if fp_in_serial == "*" {
        "uol-any-device-v1"
    } else {
        "uol-hw-v1"
    };
    // JSON canônico (chaves em ordem alfabética, sem espaços)
    let payload = format!(
        "{{\"activation_id\":\"ACT-11111111-1111-4111-8111-111111111111\",\"device_fingerprint\":\"{fp_in_serial}\",\"expires_at\":{expires},\"features\":[\"suite\",\"spreadsheet\",\"updates_vitalicias\"],\"fingerprint_algorithm\":\"{fp_alg}\",\"holder\":{{\"email\":\"holder@example.invalid\",\"name\":\"Titular de Teste\"}},\"issued_at\":\"2026-01-01T00:00:00Z\",\"issued_by\":\"KORVETLIA SUITE LICENSE MANAGER\",\"key_id\":\"{key_id_used}\",\"license_id\":\"LIC-ABCDEF123456\",\"license_type\":\"{license_type}\",\"product_id\":\"{product_id}\",\"product_name\":\"KORVETLIA SUITE\",\"seat\":1,\"status\":\"{status}\"}}"
    );
    let sig = sk.sign(payload.as_bytes());
    let u = base64::engine::general_purpose::URL_SAFE_NO_PAD;
    let serial = format!(
        "KVS1.{}.{}",
        u.encode(payload.as_bytes()),
        u.encode(sig.to_bytes())
    );
    let keyring = json!({"format":"uol-keyring","version":1,"keys":[{"key_id":key_id,"alg":"Ed25519","public_key":base64::engine::general_purpose::STANDARD.encode(vk),"status":"ACTIVE"}]});
    (serial, keyring.to_string(), fp.to_string())
}

#[test]
fn serial_activation_end_to_end_and_status_fields() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let data_dir = tmp.path().join("data");
    let fp = fingerprint::current_fingerprint().unwrap();
    let (serial, keyring, _) = sign_test_serial(
        &fp.fingerprint,
        "korvetlia-suite",
        "PERPETUAL",
        "null",
        "ACTIVE",
        &fp.fingerprint,
        None,
    );
    let kr_path = tmp.path().join("keyring.json");
    std::fs::write(&kr_path, &keyring).unwrap();
    let _g = EnvGuard::new(KEYRING_ENV, Some(kr_path.to_str().unwrap()));

    // Antes de ativar: não há ativação local.
    let before = license_status_in(&data_dir);
    assert_ne!(before["state"], "ACTIVE");
    assert_eq!(before["device_code"], json!(fp.fingerprint));
    assert_eq!(before["serial_activation_supported"], json!(true));

    // Serial com espaços/quebras de linha acidentais é aceito.
    let wrapped = format!("  {}\n{}  ", &serial[..30], &serial[30..]);
    let st = activate_serial_in(&data_dir, &wrapped).expect("ativação deveria funcionar");
    assert_eq!(st["state"], "ACTIVE");
    assert_eq!(st["valid"], true);
    assert_eq!(st["license_id"], "LIC-ABCDEF123456");
    assert_eq!(st["holder_name"], "Titular de Teste");
    assert_eq!(st["license_type"], "PERPETUAL");
    assert_eq!(st["modality"], "Vitalícia");
    assert_eq!(st["expiration_label"], "Sem expiração");
    assert_eq!(st["payment_policy"], "Pagamento único");
    assert!(st["updates_policy"]
        .as_str()
        .unwrap()
        .contains("Atualizações vitalícias gratuitas"));
    assert_eq!(st["device_fingerprint"], json!(fp.fingerprint));
    assert_eq!(st["license_scope"], "TITULAR_MULTI_DEVICE");
    assert_eq!(st["device_binding"], false);
    assert_eq!(st["activated_by_app"], true);
    assert!(st["expires_at"].is_null());
    assert_eq!(st["features"].as_array().unwrap().len(), 3);

    // Persistência local: novo status lê a ativação sem UOL Agent.
    let after = license_status_in(&data_dir);
    assert_eq!(after["state"], "ACTIVE");
    assert_eq!(after["license_id"], "LIC-ABCDEF123456");
    // Arquivo de ativação protegido (0600 em Unix)
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let meta =
            std::fs::metadata(korvetlia_dashboard::license::activation_path(&data_dir)).unwrap();
        assert_eq!(meta.permissions().mode() & 0o777, 0o600);
    }
}

#[test]
fn rejects_invalid_tampered_wrong_device_product_lifetime_and_unknown_key() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let fp = fingerprint::current_fingerprint().unwrap().fingerprint;
    let other_fp = "0".repeat(64);
    let (serial, keyring, _) = sign_test_serial(
        &fp,
        "korvetlia-suite",
        "PERPETUAL",
        "null",
        "ACTIVE",
        &fp,
        None,
    );
    let kr_path = tmp.path().join("keyring.json");
    std::fs::write(&kr_path, &keyring).unwrap();
    let _g = EnvGuard::new(KEYRING_ENV, Some(kr_path.to_str().unwrap()));

    // vazio
    let err = activate_serial_in(&tmp.path().join("d1"), "   ").unwrap_err();
    assert_eq!(err.status, 422);
    assert_eq!(err.details.unwrap()["code"], "EMPTY");
    // formato inválido
    let err = activate_serial_in(&tmp.path().join("d2"), "KVS1.aaa.bbb").unwrap_err();
    assert_eq!(err.details.unwrap()["code"], "FORMAT");
    // O ID de ativação (ACT-...) e o ID da licença (LIC-...) não são o serial KVS1:
    // mensagem orienta o operador a obter o serial no License Manager.
    let err_act = activate_serial_in(
        &tmp.path().join("d2-act"),
        "ACT-97e3341d-866a-4995-98c4-bf284b5361f4",
    )
    .unwrap_err();
    assert_eq!(err_act.status, 422);
    assert_eq!(err_act.details.unwrap()["code"], "FORMAT");
    assert!(
        err_act.message.contains("ID de ativação"),
        "{}",
        err_act.message
    );
    assert!(
        err_act.message.contains("Copiar serial KVS1"),
        "{}",
        err_act.message
    );
    let err_lic = activate_serial_in(&tmp.path().join("d2-lic"), "LIC-ABCDEF123456").unwrap_err();
    assert_eq!(err_lic.status, 422);
    assert!(
        err_lic.message.contains("ID de licença"),
        "{}",
        err_lic.message
    );
    // adulterado (troca um caractere do payload)
    let mut parts: Vec<String> = serial.split('.').map(|s| s.to_string()).collect();
    let mid = parts[1].len() / 2;
    let ch = parts[1].as_bytes()[mid] as char;
    let repl = if ch == 'A' { 'B' } else { 'A' };
    parts[1].replace_range(mid..mid + 1, &repl.to_string());
    let err = activate_serial_in(&tmp.path().join("d3"), &parts.join(".")).unwrap_err();
    assert!(matches!(
        err.details.unwrap()["code"].as_str(),
        Some("BAD_SIGNATURE" | "FORMAT")
    ));
    // Licença é única do titular: o mesmo serial (legado ou titular "*") ativa
    // em outro Computer ID/dispositivo sem erro de vínculo.
    let (serial_other, _, _) = sign_test_serial(
        &fp,
        "korvetlia-suite",
        "PERPETUAL",
        "null",
        "ACTIVE",
        &other_fp,
        None,
    );
    let ok_other = activate_serial_in(&tmp.path().join("d4"), &serial_other)
        .expect("licença deve funcionar em qualquer dispositivo do titular");
    assert_eq!(ok_other["state"], "ACTIVE");
    assert_eq!(ok_other["valid"], true);
    assert_eq!(ok_other["license_scope"], "TITULAR_MULTI_DEVICE");
    assert_eq!(ok_other["device_binding"], false);
    assert!(tmp.path().join("d4/license/activation.json").exists());
    // Serial novo do titular ("*" + uol-any-device-v1) também funciona.
    let (serial_titular, _, _) = sign_test_serial(
        &fp,
        "korvetlia-suite",
        "PERPETUAL",
        "null",
        "ACTIVE",
        "*",
        None,
    );
    let ok_titular = activate_serial_in(&tmp.path().join("d4-titular"), &serial_titular)
        .expect("serial do titular deve ativar");
    assert_eq!(ok_titular["state"], "ACTIVE");
    assert_eq!(ok_titular["license_scope"], "TITULAR_MULTI_DEVICE");
    // produto incorreto
    let (serial_prod, _, _) = sign_test_serial(
        &fp,
        "outro-produto",
        "PERPETUAL",
        "null",
        "ACTIVE",
        &fp,
        None,
    );
    let err = activate_serial_in(&tmp.path().join("d5"), &serial_prod).unwrap_err();
    assert_eq!(err.details.unwrap()["code"], "WRONG_PRODUCT");
    // licença temporária (com expiração)
    let (serial_temp, _, _) = sign_test_serial(
        &fp,
        "korvetlia-suite",
        "TEMPORARY",
        "\"2030-01-01T00:00:00Z\"",
        "ACTIVE",
        &fp,
        None,
    );
    let err = activate_serial_in(&tmp.path().join("d6"), &serial_temp).unwrap_err();
    assert_eq!(err.details.unwrap()["code"], "NOT_LIFETIME");
    // suspensa/revogada
    let (serial_rev, _, _) = sign_test_serial(
        &fp,
        "korvetlia-suite",
        "PERPETUAL",
        "null",
        "REVOKED",
        &fp,
        None,
    );
    let err = activate_serial_in(&tmp.path().join("d7"), &serial_rev).unwrap_err();
    assert_eq!(err.details.unwrap()["code"], "NOT_ACTIVE");
    // chave desconhecida
    let (serial_unknown, _, _) = sign_test_serial(
        &fp,
        "korvetlia-suite",
        "PERPETUAL",
        "null",
        "ACTIVE",
        &fp,
        Some("key_ffffffffffffffff"),
    );
    let err = activate_serial_in(&tmp.path().join("d8"), &serial_unknown).unwrap_err();
    assert_eq!(err.details.unwrap()["code"], "UNKNOWN_KEY");
    // diretórios de ativações inválidas não devem ser criados
    assert!(!tmp.path().join("d5/license/activation.json").exists());
    assert!(!tmp.path().join("d6/license/activation.json").exists());
}

#[test]
fn activation_errors_are_honest_and_recoverable_without_destroying_file() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let fp = fingerprint::current_fingerprint().unwrap().fingerprint;
    let (serial, keyring, _) = sign_test_serial(
        &fp,
        "korvetlia-suite",
        "PERPETUAL",
        "null",
        "ACTIVE",
        &fp,
        None,
    );
    let kr_path = tmp.path().join("keyring.json");
    std::fs::write(&kr_path, &keyring).unwrap();
    let _g = EnvGuard::new(KEYRING_ENV, Some(kr_path.to_str().unwrap()));

    let d1 = tmp.path().join("device-1");
    let d2 = tmp.path().join("device-2");
    assert_eq!(activate_serial_in(&d1, &serial).unwrap()["state"], "ACTIVE");
    assert_eq!(activate_serial_in(&d2, &serial).unwrap()["state"], "ACTIVE");
    let act = korvetlia_dashboard::license::activation_path(&d1);

    // Arquivo de ativação corrompido: erro explícito, arquivo preservado e
    // recuperação pela reativação com o mesmo serial (sem novo pagamento).
    let original = std::fs::read(&act).unwrap();
    std::fs::write(&act, b"{conteudo-invalido").unwrap();
    let st = license_status_in(&d1);
    assert_eq!(st["state"], "ERROR");
    assert_eq!(st["valid"], false);
    assert_eq!(st["error_code"], "ACTIVATION_CORRUPT");
    assert!(act.is_file());
    assert_eq!(std::fs::read(&act).unwrap(), b"{conteudo-invalido");

    let recovered = activate_serial_in(&d1, &serial).unwrap();
    assert_eq!(recovered["state"], "ACTIVE");
    assert_eq!(recovered["valid"], true);

    // Serial adulterado dentro do arquivo de ativação: nunca vira ACTIVE.
    let saved: serde_json::Value = serde_json::from_slice(&original).unwrap();
    let mut tampered = saved["serial"].as_str().unwrap().to_string();
    let mid = tampered.len() / 2;
    let ch = tampered.as_bytes()[mid] as char;
    let repl = if ch == 'A' { 'B' } else { 'A' };
    tampered.replace_range(mid..mid + 1, &repl.to_string());
    let mut bad = saved.clone();
    bad["serial"] = json!(tampered);
    std::fs::write(&act, serde_json::to_vec_pretty(&bad).unwrap()).unwrap();
    let st_bad = license_status_in(&d1);
    assert_eq!(st_bad["valid"], false);
    assert_ne!(st_bad["state"], "ACTIVE");
    assert!(act.is_file());
    let recovered_again = activate_serial_in(&d1, &serial).unwrap();
    assert_eq!(recovered_again["state"], "ACTIVE");
}

#[test]
fn embedded_production_keyring_is_public_only_and_valid_json() {
    let v: serde_json::Value = serde_json::from_str(EMBEDDED_KEYRING).unwrap();
    assert_eq!(v["format"], "uol-keyring");
    assert!(!v["keys"].as_array().unwrap().is_empty());
    assert!(EMBEDDED_KEYRING.to_lowercase().find("private").is_none());
    // bloco de teste do banco em memória para garantir que não há dependência de DB
    let conn = open_in_memory().unwrap();
    let _ = conn;
    let _ = now_rfc3339();
}
