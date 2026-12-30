//! Testes da fundação do atualizador (manifesto assinado, hash, modos). Sem rede.

use ed25519_dalek::SigningKey;
use korvetlia_dashboard::updater::{
    b64_decode, b64_encode, canonical_payload_bytes, configured_mode, dev_public_key, key_id_for,
    payload_sha256_hex, sign_manifest, status_json, verify_artifact_hash, verify_manifest,
    Artifact, ManifestPayload, UpdateMode, UPDATER_FEED_URL_ENV, UPDATER_MODE_ENV,
    UPDATER_PUBLIC_KEY_ENV,
};
use std::sync::Mutex;

static ENV_LOCK: Mutex<()> = Mutex::new(());

fn payload() -> ManifestPayload {
    ManifestPayload {
        format: "korvetlia-update-manifest".into(),
        manifest_version: 1,
        product_id: "korvetlia-suite".into(),
        version: "0.2.0".into(),
        channel: "stable".into(),
        published_at: "2026-07-01T12:00:00Z".into(),
        notes: "Nova versão de teste.".into(),
        artifacts: vec![
            Artifact {
                platform: "linux".into(),
                arch: "x86_64".into(),
                url: Some("https://example.invalid/app.tar.gz".into()),
                sha256: "a".repeat(64),
                size: 12345,
            },
            Artifact {
                platform: "windows".into(),
                arch: "x86_64".into(),
                url: None,
                sha256: "b".repeat(64),
                size: 23456,
            },
        ],
    }
}

fn signing_key() -> SigningKey {
    SigningKey::from_bytes(&[7u8; 32])
}

#[test]
fn base64_roundtrip_and_key_id_follow_uol_contract() {
    for data in [
        &b""[..],
        b"a",
        b"ab",
        b"abc",
        b"hello world!",
        &[0u8, 255, 128, 1, 2, 3, 4],
    ] {
        let enc = b64_encode(data);
        assert_eq!(b64_decode(&enc).unwrap(), data);
    }
    assert_eq!(b64_encode(b"abc"), "YWJj");
    assert_eq!(b64_decode("YWJj").unwrap(), b"abc");
    assert!(b64_decode("!!!").is_err());
    let pk = dev_public_key();
    let kid = key_id_for(&pk);
    assert!(kid.starts_with("key_"));
    assert_eq!(kid.len(), 20);
}

#[test]
fn valid_signed_manifest_verifies() {
    let key = signing_key();
    let signed = sign_manifest(&payload(), &key);
    let pk = key.verifying_key().to_bytes();
    assert_eq!(signed.payload_sha256, payload_sha256_hex(&payload()));
    assert_eq!(signed.signature.alg, "Ed25519");
    assert_eq!(signed.signature.key_id, key_id_for(&pk));
    let outcome = verify_manifest(&signed, &pk, "korvetlia-suite");
    assert!(outcome.valid, "erros: {:?}", outcome.errors);
    assert!(outcome.errors.is_empty());
    assert_eq!(outcome.version.as_deref(), Some("0.2.0"));
    // Canonicalização é determinística e não inclui campos de assinatura
    let bytes = canonical_payload_bytes(&signed.payload);
    let text = String::from_utf8(bytes).unwrap();
    assert!(text.starts_with("{\"format\":\"korvetlia-update-manifest\",\"manifest_version\":1"));
    assert!(!text.contains("signature"));
    assert!(!text.contains("payload_sha256"));
}

#[test]
fn tampered_manifest_or_hash_or_wrong_key_is_rejected() {
    let key = signing_key();
    let pk = key.verifying_key().to_bytes();
    let signed = sign_manifest(&payload(), &key);

    // 1) Conteúdo adulterado (versão trocada) => hash e assinatura inválidos
    let mut tampered = signed.clone();
    tampered.payload.version = "9.9.9".into();
    let out = verify_manifest(&tampered, &pk, "korvetlia-suite");
    assert!(!out.valid);
    assert!(out
        .errors
        .iter()
        .any(|e| e.contains("payload_sha256 divergente")));
    assert!(out
        .errors
        .iter()
        .any(|e| e.contains("assinatura Ed25519 inválida")));

    // 2) Hash adulterado para casar com o conteúdo, mas sem reassinar
    let mut rehashed = signed.clone();
    rehashed.payload.version = "9.9.9".into();
    rehashed.payload_sha256 = payload_sha256_hex(&rehashed.payload);
    let out = verify_manifest(&rehashed, &pk, "korvetlia-suite");
    assert!(!out.valid);
    assert!(out
        .errors
        .iter()
        .any(|e| e.contains("assinatura Ed25519 inválida")));
    assert!(!out.errors.iter().any(|e| e.contains("payload_sha256")));

    // 3) Assinatura adulterada
    let mut bad_sig = signed.clone();
    let mut raw = b64_decode(&bad_sig.signature.value).unwrap();
    raw[0] ^= 0xFF;
    bad_sig.signature.value = b64_encode(&raw);
    let out = verify_manifest(&bad_sig, &pk, "korvetlia-suite");
    assert!(!out.valid);
    assert!(out
        .errors
        .iter()
        .any(|e| e.contains("assinatura Ed25519 inválida")));

    // 4) Chave pública errada (key_id desconhecido + assinatura inválida)
    let other_key = SigningKey::from_bytes(&[9u8; 32]);
    let other_pk = other_key.verifying_key().to_bytes();
    let out = verify_manifest(&signed, &other_pk, "korvetlia-suite");
    assert!(!out.valid);
    assert!(out.errors.iter().any(|e| e.contains("key_id desconhecido")));
    assert!(out
        .errors
        .iter()
        .any(|e| e.contains("assinatura Ed25519 inválida")));

    // 5) Produto diferente / formato inválido
    let out = verify_manifest(&signed, &pk, "outro-produto");
    assert!(!out.valid);
    assert!(out
        .errors
        .iter()
        .any(|e| e.contains("produto do manifesto")));
    let mut wrong_format = signed.clone();
    wrong_format.payload.format = "outro".into();
    assert!(!verify_manifest(&wrong_format, &pk, "korvetlia-suite").valid);

    // 6) Assinatura não-base64
    let mut garbage = signed.clone();
    garbage.signature.value = "%%%".into();
    assert!(!verify_manifest(&garbage, &pk, "korvetlia-suite").valid);
}

#[test]
fn artifact_hash_mismatch_is_detected() {
    let p = payload();
    let linux = p.artifact("linux", "x86_64").unwrap();
    assert!(verify_artifact_hash(linux, &"a".repeat(64)));
    assert!(verify_artifact_hash(linux, &"A".repeat(64)));
    assert!(!verify_artifact_hash(linux, &"c".repeat(64)));
    assert!(p.artifact("macos", "aarch64").is_none());
    // Relatório de verificação via JSON também acusa hash de artefato divergente
    let signed = sign_manifest(&p, &signing_key());
    let v = serde_json::to_value(&signed).unwrap();
    // A chave de produção embutida é independente da chave dev usada nos testes;
    // para validar o manifesto de teste, injeta-se a chave dev via ambiente.
    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let saved = std::env::var(UPDATER_PUBLIC_KEY_ENV).ok();
    std::env::set_var(
        UPDATER_PUBLIC_KEY_ENV,
        hex::encode(signing_key().verifying_key().to_bytes()),
    );
    let ok = korvetlia_dashboard::updater::verify_json(&v, Some(&"a".repeat(64)));
    assert_eq!(ok["valid"], true, "{}", ok);
    let bad = korvetlia_dashboard::updater::verify_json(&v, Some(&"c".repeat(64)));
    assert_eq!(bad["valid"], false);
    assert!(bad["errors"]
        .to_string()
        .contains("hash SHA-256 do artefato"));
    match saved {
        Some(v) => std::env::set_var(UPDATER_PUBLIC_KEY_ENV, v),
        None => std::env::remove_var(UPDATER_PUBLIC_KEY_ENV),
    }
}

#[test]
fn modes_behave_honestly_and_disabled_does_no_work() {
    assert_eq!(UpdateMode::parse("assistida"), Some(UpdateMode::Assistida));
    assert_eq!(UpdateMode::parse("MANUAL"), Some(UpdateMode::Manual));
    assert_eq!(
        UpdateMode::parse("desativada"),
        Some(UpdateMode::Desativada)
    );
    assert_eq!(UpdateMode::parse("outra"), None);
    assert_eq!(UpdateMode::Desativada.as_str(), "desativada");

    let _lock = ENV_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    let saved_mode = std::env::var(UPDATER_MODE_ENV).ok();
    let saved_feed = std::env::var(UPDATER_FEED_URL_ENV).ok();
    std::env::remove_var(UPDATER_MODE_ENV);
    std::env::remove_var(UPDATER_FEED_URL_ENV);
    std::env::remove_var(UPDATER_PUBLIC_KEY_ENV);
    assert_eq!(configured_mode().0, UpdateMode::Desativada);
    let st = status_json();
    assert_eq!(st["current_version"], env!("CARGO_PKG_VERSION"));
    assert_eq!(st["product_id"], "korvetlia-suite");
    assert_eq!(st["mode"], "desativada");
    assert_eq!(st["feed_configured"], false);
    assert_eq!(st["network_enabled"], false);
    assert_eq!(st["update_check_enabled"], false);
    assert!(st["message"]
        .as_str()
        .unwrap()
        .contains("Atualizações desativadas"));
    assert_eq!(st["verification"]["ed25519"], true);
    assert_eq!(st["verification"]["public_key_source"], "keyring");
    assert_eq!(st["target"]["platform"], std::env::consts::OS);

    // Modo assistido sem feed: não habilita rede nem verificação.
    std::env::set_var(UPDATER_MODE_ENV, "assistida");
    let st2 = status_json();
    assert_eq!(st2["mode"], "assistida");
    assert_eq!(st2["mode_source"], "env");
    assert_eq!(st2["feed_configured"], false);
    assert_eq!(st2["network_enabled"], false);
    assert!(st2["message"].as_str().unwrap().contains("Nenhum feed"));

    // Com feed configurado, o modo assistido habilita a consulta explícita.
    std::env::set_var(
        UPDATER_FEED_URL_ENV,
        "https://example.invalid/manifest.json",
    );
    let st3 = status_json();
    assert_eq!(st3["feed_configured"], true);
    assert_eq!(st3["network_enabled"], true);
    assert_eq!(st3["update_check_enabled"], true);

    match saved_mode {
        Some(v) => std::env::set_var(UPDATER_MODE_ENV, v),
        None => std::env::remove_var(UPDATER_MODE_ENV),
    }
    match saved_feed {
        Some(v) => std::env::set_var(UPDATER_FEED_URL_ENV, v),
        None => std::env::remove_var(UPDATER_FEED_URL_ENV),
    }
}
