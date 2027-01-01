//! Testes de integração do licenciamento offline v2 (KVS2 → KVR → KVA + KRL).
//! Chaves Ed25519 efêmeras de teste; o teste do keyring de produção valida o
//! keyring embutido real sem variáveis de ambiente.

use base64::Engine;
use ed25519_dalek::{Signer, SigningKey};
use korvetlia_dashboard::kva;
use korvetlia_dashboard::license::{
    activate_kva_in, activation_path, create_request_in, import_revocation_list_in, keyring_info,
    license_status_in,
};
use serde_json::{json, Value};
use sha2::Digest;
use std::sync::Mutex;

static ENV_LOCK: Mutex<()> = Mutex::new(());

struct EnvGuard(Vec<(String, Option<String>)>);
impl EnvGuard {
    fn new(vars: &[(&str, Option<&str>)]) -> Self {
        let mut saved = Vec::new();
        for (k, v) in vars {
            saved.push((k.to_string(), std::env::var(k).ok()));
            match v {
                Some(val) => std::env::set_var(k, val),
                None => std::env::remove_var(k),
            }
        }
        EnvGuard(saved)
    }
}
impl Drop for EnvGuard {
    fn drop(&mut self) {
        for (k, v) in &self.0 {
            match v {
                Some(val) => std::env::set_var(k, val),
                None => std::env::remove_var(k),
            }
        }
    }
}

struct LmKey {
    sk: SigningKey,
    key_id: String,
    b64_pk: String,
}

impl LmKey {
    fn new(seed: u8) -> Self {
        let sk = SigningKey::from_bytes(&[seed; 32]);
        let pk = sk.verifying_key().to_bytes();
        let key_id = format!("key_{}", hex::encode(&sha2::Sha256::digest(pk)[..8]));
        let b64_pk = base64::engine::general_purpose::STANDARD.encode(pk);
        LmKey { sk, key_id, b64_pk }
    }
    fn keyring_file(&self, dir: &std::path::Path, status: &str) -> std::path::PathBuf {
        let kr = json!({"format":"uol-keyring","version":1,"keys":[{"key_id":self.key_id,"alg":"Ed25519","public_key":self.b64_pk,"status":status}]});
        let path = dir.join(format!("keyring-{status}.json"));
        std::fs::write(&path, serde_json::to_string(&kr).unwrap()).unwrap();
        path
    }
    fn sign_kvs(
        &self,
        license_id: &str,
        product: &str,
        license_type: &str,
        expires: Option<&str>,
        max: u32,
    ) -> String {
        let payload = json!({
            "format":"kvs","version":2,"license_id":license_id,"product_id":product,
            "product_name":"KORVETLIA SUITE","holder_name":"Titular de Teste",
            "holder_email":"titular@example.invalid","license_type":license_type,
            "expires_at":expires,"features":["suite","spreadsheet","updates_vitalicias"],
            "max_installations":max,"issued_at":"2027-01-01T00:00:00Z",
            "key_id":self.key_id,"issued_by":"KORVETLIA SUITE LICENSE MANAGER"
        });
        sign_kvs_payload(&self.sk, payload)
    }
    fn sign_kva(&self, req: &Value, overrides: Value) -> String {
        let p = &req["payload"];
        let mut payload = json!({
            "format":"kva","version":2,
            "authorization_id":"KVA-11111111-1111-4111-8111-111111111111",
            "license_id":p["license_id"],"product_id":p["product_id"],
            "product_name":"KORVETLIA SUITE","holder_name":"Titular de Teste",
            "holder_email":"titular@example.invalid","license_type":"PERPETUAL",
            "license_expires_at":null,"features":["suite","spreadsheet","updates_vitalicias"],
            "max_installations":2,"installation_id":p["installation_id"],
            "installation_public_key":p["installation_public_key"],
            "hardware":p["hardware"],"request_id":p["request_id"],
            "request_sha256":"",
            "issued_at":"2027-01-01T00:00:00Z",
            "issued_by":"KORVETLIA SUITE LICENSE MANAGER","key_id":self.key_id
        });
        let canonical_req = kva::canonicalize(p).unwrap();
        payload["request_sha256"] =
            json!(hex::encode(sha2::Sha256::digest(canonical_req.as_bytes())));
        if let Some(obj) = overrides.as_object() {
            for (k, v) in obj {
                payload[k] = v.clone();
            }
        }
        sign_kva_payload(&self.sk, payload)
    }
}

fn sign_kvs_payload(sk: &SigningKey, payload: Value) -> String {
    let canonical = kva::canonicalize(&payload).unwrap();
    let sig = sk.sign(canonical.as_bytes()).to_bytes();
    use base64::engine::general_purpose::URL_SAFE_NO_PAD;
    format!(
        "KVS2.{}.{}",
        URL_SAFE_NO_PAD.encode(canonical.as_bytes()),
        URL_SAFE_NO_PAD.encode(sig)
    )
}

fn sign_kva_payload(sk: &SigningKey, payload: Value) -> String {
    let sk_clone = sk.clone();
    let pk = sk_clone.verifying_key().to_bytes();
    let key_id = format!("key_{}", hex::encode(&sha2::Sha256::digest(pk)[..8]));
    let canonical = kva::canonicalize(&payload).unwrap();
    let sha = hex::encode(sha2::Sha256::digest(canonical.as_bytes()));
    let sig = sk.sign(canonical.as_bytes()).to_bytes();
    let file = json!({
        "format":"kva-authorization","version":2,"alg":"Ed25519","payload":payload,
        "payload_sha256":sha,
        "signature":{"alg":"Ed25519","key_id":key_id,"value":base64::engine::general_purpose::STANDARD.encode(sig)}
    });
    serde_json::to_string_pretty(&file).unwrap()
}

fn sign_krl(sk: &SigningKey, sequence: u64, entries: Value) -> String {
    let pk = sk.verifying_key().to_bytes();
    let key_id = format!("key_{}", hex::encode(&sha2::Sha256::digest(pk)[..8]));
    let payload = json!({
        "format":"kvr-revocation-list","version":2,
        "issued_at":"2027-01-02T00:00:00Z","sequence":sequence,"key_id":key_id,
        "entries":entries
    });
    let canonical = kva::canonicalize(&payload).unwrap();
    let sha = hex::encode(sha2::Sha256::digest(canonical.as_bytes()));
    let sig = sk.sign(canonical.as_bytes()).to_bytes();
    let file = json!({
        "format":"kvr-revocation-list-file","version":2,"payload":payload,
        "payload_sha256":sha,
        "signature":{"alg":"Ed25519","key_id":key_id,"value":base64::engine::general_purpose::STANDARD.encode(sig)}
    });
    serde_json::to_string_pretty(&file).unwrap()
}

fn setup_env(tmp: &std::path::Path, key: &LmKey) -> (EnvGuard, std::path::PathBuf) {
    let kr = key.keyring_file(tmp, "ACTIVE");
    let guard = EnvGuard::new(&[(kva::KEYRING_ENV, Some(kr.to_str().unwrap()))]);
    (guard, tmp.join("data"))
}

fn make_request(data_dir: &std::path::Path, serial: &str) -> Value {
    let res = create_request_in(data_dir, serial).expect("KVR deveria ser gerada");
    let req_text = res["request"].as_str().unwrap();
    serde_json::from_str(req_text).unwrap()
}

#[test]
fn fluxo_completo_kvs2_kvr_kva_ativa_e_persiste() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let key = LmKey::new(9);
    let (_g, data) = setup_env(tmp.path(), &key);

    let before = license_status_in(&data);
    assert_eq!(before["state"], "NOT_ACTIVATED");
    assert_eq!(before["valid"], false);
    assert_eq!(before["serial_activation_supported"], false);

    let serial = key.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 2);
    let req = make_request(&data, &serial);
    assert_eq!(req["payload"]["license_id"], "LIC-ABCDEF123456");
    assert!(req["payload"]["request_id"]
        .as_str()
        .unwrap()
        .starts_with("KVR-"));
    // A solicitação não contém o serial comercial.
    assert!(!req.to_string().contains(&serial));
    // Persistência pendente sem serial.
    let pending = std::fs::read_to_string(data.join("license/pending-request.json")).unwrap();
    assert!(!pending.contains("KVS2."));

    let kva = key.sign_kva(&req, json!({}));
    let st = activate_kva_in(&data, &kva).expect("KVA legítima deveria ativar");
    assert_eq!(st["state"], "ACTIVE");
    assert_eq!(st["valid"], true);
    assert_eq!(st["license_id"], "LIC-ABCDEF123456");
    assert_eq!(st["holder_name"], "Titular de Teste");
    assert_eq!(st["license_type"], "PERPETUAL");
    assert_eq!(st["modality"], "Vitalícia");
    assert_eq!(st["expiration_label"], "Sem expiração");
    assert_eq!(st["license_scope"], "INSTALLATION_BOUND");
    assert_eq!(st["device_binding"], true);
    assert_eq!(st["max_installations"], 2);
    assert_eq!(st["key_id"], key.key_id);
    assert_eq!(
        st["authorization_id"],
        "KVA-11111111-1111-4111-8111-111111111111"
    );
    assert_eq!(
        st["activation_id"],
        "KVA-11111111-1111-4111-8111-111111111111"
    );
    assert_eq!(st["kva_activation_supported"], true);
    assert_eq!(st["hardware_tolerance_used"], false);
    assert!(st["installation_id"].as_str().unwrap().len() == 32);

    // Arquivo local 0600 e sem o serial comercial.
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let meta = std::fs::metadata(activation_path(&data)).unwrap();
        assert_eq!(meta.permissions().mode() & 0o777, 0o600);
        let meta_id = std::fs::metadata(kva::installation_path(&data)).unwrap();
        assert_eq!(meta_id.permissions().mode() & 0o777, 0o600);
    }
    let act_text = std::fs::read_to_string(activation_path(&data)).unwrap();
    assert!(!act_text.contains("KVS2."));
    assert!(!act_text.contains("serial"));

    // Persistência: novo status lê a ativação KVA sem rede.
    let after = license_status_in(&data);
    assert_eq!(after["state"], "ACTIVE");
    assert_eq!(after["installation_id"], st["installation_id"]);

    // Reimportar a mesma KVA é idempotente.
    let again = activate_kva_in(&data, &kva).expect("reaplicação idempotente");
    assert_eq!(again["state"], "ACTIVE");
}

#[test]
fn rejeita_kvs1_serial_invalido_adulterado_produto_chave_desconhecida_e_expirado() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let key = LmKey::new(11);
    let (_g, data) = setup_env(tmp.path(), &key);

    // vazio / formato / KVS1 legado
    let e = create_request_in(&data, "  ").unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "EMPTY");
    let e = create_request_in(&data, "KVS1.aaa.bbb").unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "LEGACY_FORMAT");
    let e = create_request_in(&data, "LIC-ABCDEF123456").unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "FORMAT");
    let serial = key.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 1);
    let truncated: String = serial.chars().take(40).collect();
    let e = create_request_in(&data, &truncated).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "FORMAT");

    // Adulterado (troca caractere do payload)
    let mut parts: Vec<String> = serial.split('.').map(str::to_string).collect();
    let mid = parts[1].len() / 2;
    let ch = if parts[1].as_bytes()[mid] == b'A' {
        'B'
    } else {
        'A'
    };
    parts[1].replace_range(mid..mid + 1, &ch.to_string());
    let e = create_request_in(&data, &parts.join(".")).unwrap_err();
    assert!(matches!(
        e.details.unwrap()["code"].as_str(),
        Some("BAD_SIGNATURE" | "FORMAT")
    ));

    // Produto incorreto
    let wrong = key.sign_kvs("LIC-ABCDEF123456", "outro-produto", "PERPETUAL", None, 1);
    assert_eq!(
        create_request_in(&data, &wrong)
            .unwrap_err()
            .details
            .unwrap()["code"],
        "WRONG_PRODUCT"
    );
    // Chave desconhecida (assinado por outra chave)
    let other = LmKey::new(12);
    let foreign = other.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 1);
    assert_eq!(
        create_request_in(&data, &foreign)
            .unwrap_err()
            .details
            .unwrap()["code"],
        "UNKNOWN_KEY"
    );
    // Chave revogada no keyring
    let revoked_path = other.keyring_file(tmp.path(), "REVOKED");
    {
        let _g2 = EnvGuard::new(&[(kva::KEYRING_ENV, Some(revoked_path.to_str().unwrap()))]);
        let e = create_request_in(&data, &foreign).unwrap_err();
        assert_eq!(e.details.unwrap()["code"], "REVOKED_KEY");
    }
    // Licença comercial expirada
    let expired = key.sign_kvs(
        "LIC-ABCDEF123456",
        "korvetlia-suite",
        "TEMPORARY",
        Some("2020-01-01T00:00:00Z"),
        1,
    );
    assert_eq!(
        create_request_in(&data, &expired)
            .unwrap_err()
            .details
            .unwrap()["code"],
        "EXPIRED"
    );
    // Temporária futura é aceita para gerar KVR
    let temp = key.sign_kvs(
        "LIC-ABCDEF123456",
        "korvetlia-suite",
        "TEMPORARY",
        Some("2035-01-01T00:00:00Z"),
        1,
    );
    create_request_in(&data, &temp).expect("temporária futura deve gerar KVR");
}

#[test]
fn rejeita_kva_adulterada_chave_desconhecida_outro_produto_outra_instalacao_e_hardware() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let key = LmKey::new(21);
    let (_g, data) = setup_env(tmp.path(), &key);
    let serial = key.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 2);
    let req = make_request(&data, &serial);
    let kva = key.sign_kva(&req, json!({}));

    // Vazio / lixo
    assert_eq!(
        activate_kva_in(&data, "").unwrap_err().details.unwrap()["code"],
        "FORMAT"
    );
    // Assinatura inválida (payload alterado mantendo assinatura)
    let mut v: Value = serde_json::from_str(&kva).unwrap();
    v["payload"]["holder_name"] = json!("Outro Titular");
    let e = activate_kva_in(&data, &v.to_string()).unwrap_err();
    assert!(matches!(
        e.details.unwrap()["code"].as_str(),
        Some("CORRUPT" | "BAD_SIGNATURE")
    ));
    // Assinatura adulterada
    let mut v: Value = serde_json::from_str(&kva).unwrap();
    let sig = v["signature"]["value"].as_str().unwrap().to_string();
    let mut bytes = base64::engine::general_purpose::STANDARD
        .decode(sig)
        .unwrap();
    bytes[0] ^= 0xFF;
    v["signature"]["value"] = json!(base64::engine::general_purpose::STANDARD.encode(bytes));
    assert_eq!(
        activate_kva_in(&data, &v.to_string())
            .unwrap_err()
            .details
            .unwrap()["code"],
        "BAD_SIGNATURE"
    );

    // Chave desconhecida
    let other = LmKey::new(22);
    let foreign_req = req.clone();
    let foreign = other.sign_kva(&foreign_req, json!({}));
    assert_eq!(
        activate_kva_in(&data, &foreign)
            .unwrap_err()
            .details
            .unwrap()["code"],
        "UNKNOWN_KEY"
    );
    // Produto incorreto (assinado pela chave confiável, mas produto != korvetlia-suite)
    let wrong_prod = key.sign_kva(&req, json!({"product_id":"outro-produto"}));
    assert_eq!(
        activate_kva_in(&data, &wrong_prod)
            .unwrap_err()
            .details
            .unwrap()["code"],
        "WRONG_PRODUCT"
    );
    // Expirada (temporária no passado)
    let expired = key.sign_kva(
        &req,
        json!({"license_type":"TEMPORARY","license_expires_at":"2020-01-01T00:00:00Z"}),
    );
    assert_eq!(
        activate_kva_in(&data, &expired)
            .unwrap_err()
            .details
            .unwrap()["code"],
        "EXPIRED"
    );
    // Hardware divergente (fingerprint e componentes de outra máquina)
    let wrong_hw = key.sign_kva(
        &req,
        json!({"hardware":{"platform":"linux","algorithm":"uol-hw-v1","fingerprint":"00".repeat(32),"machine_id_sha256":"11".repeat(32),"product_uuid_sha256":"22".repeat(32)}}),
    );
    let e = activate_kva_in(&data, &wrong_hw).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "WRONG_DEVICE");

    // Reutilização da KVA em outra instalação (outro data dir)
    let data2 = tmp.path().join("data2");
    let e = activate_kva_in(&data2, &kva).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "NO_INSTALLATION");
    let req2 = make_request(&data2, &serial);
    assert_ne!(
        req["payload"]["installation_id"], req2["payload"]["installation_id"],
        "instalações distintas precisam de chaves/IDs distintos"
    );
    let e = activate_kva_in(&data2, &kva).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "WRONG_INSTALLATION");

    // KVA legítima para a primeira instalação ativa normalmente.
    assert_eq!(activate_kva_in(&data, &kva).unwrap()["state"], "ACTIVE");
}

#[test]
fn revogacao_offline_krl_rollback_e_licenca_revogada() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let key = LmKey::new(31);
    let (_g, data) = setup_env(tmp.path(), &key);
    let serial = key.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 1);
    let req = make_request(&data, &serial);
    let kva = key.sign_kva(&req, json!({}));
    assert_eq!(activate_kva_in(&data, &kva).unwrap()["state"], "ACTIVE");

    // KRL revogando a autorização
    let entries = json!([{
        "authorization_id":"KVA-11111111-1111-4111-8111-111111111111",
        "license_id":"LIC-ABCDEF123456",
        "revoked_at":"2027-01-02T00:00:00Z","reason":"transferência de dispositivo"
    }]);
    let krl = sign_krl(&key.sk, 2, entries);
    let imp = import_revocation_list_in(&data, &krl).unwrap();
    assert_eq!(imp["sequence"], 2);
    let st = license_status_in(&data);
    assert_eq!(st["state"], "REVOKED");
    assert_eq!(st["valid"], false);
    assert!(st["message"].as_str().unwrap().contains("revogada"));

    // KRL antiga (sequência menor) é rejeitada (anti-rollback)
    let old = sign_krl(&key.sk, 1, json!([]));
    let e = import_revocation_list_in(&data, &old).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "KRL_ROLLBACK");

    // KRL adulterada é rejeitada
    let mut bad: Value = serde_json::from_str(&krl).unwrap();
    bad["payload"]["entries"] = json!([]);
    let e = import_revocation_list_in(&data, &bad.to_string()).unwrap_err();
    assert!(matches!(
        e.details.unwrap()["code"].as_str(),
        Some("CORRUPT" | "BAD_SIGNATURE")
    ));

    // KRL mais nova sem a autorização (lista cumulativa do LM) + nova KVA ativa de novo
    let krl3 = sign_krl(&key.sk, 3, json!([]));
    import_revocation_list_in(&data, &krl3).unwrap();
    assert_eq!(license_status_in(&data)["state"], "ACTIVE");

    // Revogação pela licença (license_id) também bloqueia
    let krl4 = sign_krl(
        &key.sk,
        4,
        json!([{"authorization_id":null,"license_id":"LIC-ABCDEF123456","revoked_at":"2027-01-03T00:00:00Z","reason":"licença revogada"}]),
    );
    import_revocation_list_in(&data, &krl4).unwrap();
    assert_eq!(license_status_in(&data)["state"], "REVOKED");
}

#[test]
fn corrupcao_local_reinstalacao_e_recuperacao() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let key = LmKey::new(41);
    let (_g, data) = setup_env(tmp.path(), &key);
    let serial = key.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 1);
    let req = make_request(&data, &serial);
    let kva = key.sign_kva(&req, json!({}));
    activate_kva_in(&data, &kva).unwrap();

    // Corrupção do activation.json: estado ERROR, arquivo preservado, recuperável.
    let path = activation_path(&data);
    let original = std::fs::read_to_string(&path).unwrap();
    std::fs::write(&path, "{ isto nao e json").unwrap();
    let st = license_status_in(&data);
    assert_eq!(st["state"], "ERROR");
    assert_eq!(st["valid"], false);
    assert!(path.exists());
    let recovered = activate_kva_in(&data, &kva).unwrap();
    assert_eq!(recovered["state"], "ACTIVE");

    // Adulteração do conteúdo (mantendo JSON): hash/vínculo local detectam.
    let mut v: Value = serde_json::from_str(&original).unwrap();
    v["kva"]["payload"]["max_installations"] = json!(99);
    std::fs::write(&path, serde_json::to_string_pretty(&v).unwrap()).unwrap();
    assert_eq!(license_status_in(&data)["state"], "ERROR");
    // Adulterar apenas activated_at quebra o vínculo local.
    let mut v: Value = serde_json::from_str(&original).unwrap();
    v["activated_at"] = json!("2030-01-01T00:00:00Z");
    std::fs::write(&path, serde_json::to_string_pretty(&v).unwrap()).unwrap();
    assert_eq!(license_status_in(&data)["state"], "ERROR");

    // Recuperação: reimportar a KVA original restaura ACTIVE.
    assert_eq!(activate_kva_in(&data, &kva).unwrap()["state"], "ACTIVE");

    // Reinstalação (novo diretório de dados): KVA antiga não vale; nova KVR + nova KVA vale.
    let reinstalled = tmp.path().join("reinstalled");
    let e = activate_kva_in(&reinstalled, &kva).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "NO_INSTALLATION");
    let req_new = make_request(&reinstalled, &serial);
    let e = activate_kva_in(&reinstalled, &kva).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "WRONG_INSTALLATION");
    let kva_new = key.sign_kva(
        &req_new,
        json!({"authorization_id":"KVA-22222222-2222-4222-8222-222222222222"}),
    );
    assert_eq!(
        activate_kva_in(&reinstalled, &kva_new).unwrap()["state"],
        "ACTIVE"
    );
}

#[test]
fn migracao_legada_kvs1_e_ativacao_antiga_sao_rejeitadas() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let key = LmKey::new(51);
    let (_g, data) = setup_env(tmp.path(), &key);
    std::fs::create_dir_all(data.join("license")).unwrap();
    // Simula activation.json da versão 0.4.1 com KVS1.
    let legacy = json!({
        "format":"korvetlia-serial-activation-v1",
        "serial":"KVS1.legado.assinatura",
        "activated_at":"2026-12-31T20:00:00Z",
        "license_id":"LIC-ABCDEF123456",
        "license_type":"PERPETUAL",
        "product_id":"korvetlia-suite",
        "device_fingerprint":"ab".repeat(32),
        "key_id":"key_3b2af21d4909fc85"
    });
    std::fs::write(
        activation_path(&data),
        serde_json::to_vec_pretty(&legacy).unwrap(),
    )
    .unwrap();
    let st = license_status_in(&data);
    assert_ne!(st["state"], "ACTIVE");
    assert_eq!(st["valid"], false);
    assert_eq!(st["state"], "INVALID");
    assert!(activation_path(&data).exists(), "arquivo legado preservado");

    // KVS1 da chave antiga é explicitamente rejeitado.
    let e = create_request_in(&data, "KVS1.eyJhIjoxfQ.assinatura").unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "LEGACY_FORMAT");
    // E uma KVA só é aceita se gerada pela chave nova (desconhecida -> rejeitada).
    let req = make_request(
        &data,
        &key.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 1),
    );
    let other = LmKey::new(52);
    assert_eq!(
        activate_kva_in(&data, &other.sign_kva(&req, json!({})))
            .unwrap_err()
            .details
            .unwrap()["code"],
        "UNKNOWN_KEY"
    );
}

#[test]
fn keyring_embutido_de_producao_aplica_politica_active_revoked_retired() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let _g = EnvGuard::new(&[(kva::KEYRING_ENV, None)]);
    let keys = kva::parse_keyring(kva::EMBEDDED_KEYRING).unwrap();
    let info = keyring_info();
    assert_eq!(info["ok"], true);
    assert_eq!(info["source"], "embutido");
    assert_eq!(info["count"], keys.len());
    assert_eq!(keys.len(), 4);
    let status_of = |id: &str| {
        keys.iter()
            .find(|k| k.key_id == id)
            .map(|k| k.status.as_str())
    };
    assert_eq!(status_of("key_995abcc12b90699f"), Some("ACTIVE"));
    assert_eq!(status_of("key_3214d5173b4664b9"), Some("RETIRED"));
    assert_eq!(status_of("key_e4b04fd4247805e9"), Some("REVOKED"));
    assert_eq!(status_of("key_0d4fd685edbeda4f"), Some("RETIRED"));
    assert_eq!(keys.iter().filter(|k| k.status == "ACTIVE").count(), 1);
    for old in [
        "key_3b2af21d4909fc85",
        "key_d5e54f40a3eafc6c",
        "key_ef907f5edf4ed630",
    ] {
        assert!(
            keys.iter().all(|k| k.key_id != old),
            "chave fora da política presente: {old}"
        );
    }
    // O keyring público não expõe material privado nem campos de segredo.
    let raw_lower = kva::EMBEDDED_KEYRING.to_lowercase();
    assert!(!raw_lower.contains("private"));
    assert!(!raw_lower.contains("seed"));
    assert!(!info.to_string().to_lowercase().contains("private"));
    // Sem env, serial KVS2 assinado por chave desconhecida é rejeitado com mensagem clara.
    let tmp = tempfile::tempdir().unwrap();
    let fake = LmKey::new(99);
    let serial = fake.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 1);
    let e = create_request_in(&tmp.path().join("d"), &serial).unwrap_err();
    assert_eq!(e.details.unwrap()["code"], "UNKNOWN_KEY");
    assert!(e.message.contains("não reconhece a chave"), "{}", e.message);
    assert!(
        e.message.contains("key_e4b04fd4247805e9"),
        "mensagem deve listar chaves confiáveis: {}",
        e.message
    );
}

#[test]
fn preview_kva_valida_sem_gravar_e_depois_ativa() {
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let tmp = tempfile::tempdir().unwrap();
    let key = LmKey::new(61);
    let (_g, data) = setup_env(tmp.path(), &key);
    let serial = key.sign_kvs("LIC-ABCDEF123456", "korvetlia-suite", "PERPETUAL", None, 2);
    let req = make_request(&data, &serial);
    let kva = key.sign_kva(&req, json!({}));
    let preview =
        korvetlia_dashboard::license::preview_kva_in(&data, &kva).expect("preview válido");
    assert_eq!(preview["valid"], true);
    assert_eq!(preview["license_id"], "LIC-ABCDEF123456");
    assert_eq!(preview["product_name"], "KORVETLIA SUITE");
    assert_eq!(preview["holder_name"], "Titular de Teste");
    assert_eq!(preview["modality"], "Vitalícia");
    assert_eq!(preview["max_installations"], 2);
    // Pré-visualizar não grava ativação.
    assert!(!activation_path(&data).exists());
    assert_eq!(license_status_in(&data)["state"], "NOT_ACTIVATED");
    // KVA inválida/adulterada falha no preview sem gravar.
    let mut v: Value = serde_json::from_str(&kva).unwrap();
    v["payload"]["max_installations"] = json!(99);
    let e = korvetlia_dashboard::license::preview_kva_in(&data, &v.to_string()).unwrap_err();
    assert!(matches!(
        e.details.unwrap()["code"].as_str(),
        Some("CORRUPT" | "BAD_SIGNATURE")
    ));
    assert!(!activation_path(&data).exists());
    // Ativação real continua funcionando e é persistente.
    assert_eq!(activate_kva_in(&data, &kva).unwrap()["state"], "ACTIVE");
    assert_eq!(license_status_in(&data)["state"], "ACTIVE");
}
