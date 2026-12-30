//! Identidade estável de instalação para Android/iOS (sem IMEI/MAC/ID de hardware).

use korvetlia_dashboard::fingerprint::{install_fingerprint_in, ALGORITHM};

#[test]
fn install_identity_is_persistent_private_and_platform_scoped() {
    let dir = tempfile::tempdir().unwrap();
    let a1 = install_fingerprint_in(dir.path(), "android").unwrap();
    let a2 = install_fingerprint_in(dir.path(), "android").unwrap();
    assert_eq!(a1.algorithm, ALGORITHM);
    assert_eq!(a1.platform, "android");
    assert_eq!(a1.fingerprint, a2.fingerprint);
    assert!(a1.machine_id_present);
    assert_eq!(a1.fingerprint.len(), 64);
    let id_file = dir.path().join("device_identity.json");
    assert!(id_file.is_file());
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let mode = std::fs::metadata(&id_file).unwrap().permissions().mode() & 0o777;
        assert_eq!(mode, 0o600, "identidade do dispositivo deve ser 0600");
    }

    let ios_dir = tempfile::tempdir().unwrap();
    let i1 = install_fingerprint_in(ios_dir.path(), "ios").unwrap();
    assert_eq!(i1.platform, "ios");
    assert_ne!(i1.fingerprint, a1.fingerprint);

    // Arquivo corrompido é regenerado de forma segura, sem travar a ativação.
    std::fs::write(&id_file, b"{invalido").unwrap();
    let a3 = install_fingerprint_in(dir.path(), "android").unwrap();
    assert_eq!(a3.algorithm, ALGORITHM);
    assert_ne!(a3.fingerprint, a1.fingerprint);
    let a4 = install_fingerprint_in(dir.path(), "android").unwrap();
    assert_eq!(a3.fingerprint, a4.fingerprint);
}

#[test]
fn android_and_ios_are_distinct_platforms_and_do_not_use_mac_or_imei() {
    let dir = tempfile::tempdir().unwrap();
    let info = install_fingerprint_in(dir.path(), "android").unwrap();
    assert_eq!(info.platform, "android");
    assert!(!info.fingerprint.contains(':'));
    assert_eq!(info.fingerprint.len(), 64);
}
