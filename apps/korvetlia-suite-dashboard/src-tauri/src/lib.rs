//! Korvetlia Suite Dashboard — runtime desktop local.
//!
//! Este crate NÃO depende de Tauri nesta build: o binário é um servidor HTTP local
//! (127.0.0.1) com SQLite e a UI React embutida. A fronteira para o shell Tauri
//! futuro está documentada em docs/desktop-mobile/ARCHITECTURE_DESKTOP_MOBILE.md.

pub mod backup;
pub mod calc;
pub mod db;
pub mod demo;
pub mod domain;
pub mod entities;
pub mod error;
pub mod fingerprint;
pub mod interchange;
pub mod library;
pub mod license;
pub mod meta;
pub mod reports;
pub mod serial;
pub mod server;
pub mod static_assets;
pub mod updater;
pub mod workbook;

use error::AppResult;
use rusqlite::Connection;
use std::path::{Path, PathBuf};

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

/// Abre (ou cria) o banco no diretório de dados informado, aplicando migrações.
pub fn open_database(data_dir: &Path) -> AppResult<(Connection, PathBuf)> {
    let db_path = data_dir.join("korvetlia.db");
    let conn = db::open(&db_path)?;
    // Se uma atualização foi aplicada antes do reinício, o banco abriu e as
    // migrações rodaram com sucesso: registra a verificação no histórico.
    updater::mark_startup_success(data_dir);
    Ok((conn, db_path))
}
