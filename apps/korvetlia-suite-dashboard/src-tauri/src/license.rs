//! Fachada de licenciamento offline v2 do Dashboard (KVS2 → KVR → KVA + KRL).
//!
//! Toda verificação criptográfica acontece localmente em `kva.rs` usando apenas
//! chaves públicas embutidas; nenhuma chave privada administrativa existe aqui.

use crate::error::AppResult;
use crate::kva;
use serde_json::Value;
use std::path::{Path, PathBuf};

/// Status da licença neste dispositivo (KVA local, KRL, hardware e expiração).
pub fn license_status_in(data_dir: &Path) -> Value {
    kva::license_status_in(data_dir)
}

/// Valida o serial comercial KVS2 e gera a solicitação KVR exclusiva da instalação.
pub fn create_request_in(data_dir: &Path, serial_text: &str) -> AppResult<Value> {
    kva::create_activation_request_in(data_dir, serial_text)
}

/// Pré-visualiza uma KVA válida para a instalação atual sem gravar a ativação.
pub fn preview_kva_in(data_dir: &Path, kva_text: &str) -> AppResult<Value> {
    kva::preview_kva_in(data_dir, kva_text)
}

/// Importa/ativa uma autorização KVA individual assinada pelo License Manager.
pub fn activate_kva_in(data_dir: &Path, kva_text: &str) -> AppResult<Value> {
    kva::activate_kva_in(data_dir, kva_text)
}

/// Importa lista assinada de revogação offline (KRL) com proteção anti-rollback.
pub fn import_revocation_list_in(data_dir: &Path, text: &str) -> AppResult<Value> {
    kva::import_revocation_list_in(data_dir, text)
}

/// Keyring público embutido (somente chaves públicas) e esquema ativo.
pub fn keyring_info() -> Value {
    kva::keyring_info()
}

/// Identidade pública da instalação (sem semente privada).
pub fn installation_info_in(data_dir: &Path) -> Value {
    kva::installation_info_in(data_dir)
}

/// Caminho do arquivo de ativação local (para testes/diagnóstico).
pub fn activation_path(data_dir: &Path) -> PathBuf {
    kva::activation_path(data_dir)
}
