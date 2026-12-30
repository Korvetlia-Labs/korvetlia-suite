#![allow(clippy::needless_return)]
use korvetlia_dashboard::db;
use korvetlia_dashboard::meta::Meta;
use korvetlia_dashboard::server::{generate_token, spawn_server, AppState};
use std::path::PathBuf;
use std::sync::{Arc, Mutex};
use tauri::{Manager, WebviewUrl, WebviewWindowBuilder};

fn resolve_data_dir(app: &tauri::App) -> Result<PathBuf, Box<dyn std::error::Error>> {
    if let Ok(dir) = std::env::var("KORVETLIA_DATA_DIR") {
        if !dir.trim().is_empty() {
            return Ok(PathBuf::from(dir));
        }
    }
    #[cfg(target_os = "linux")]
    {
        if let Ok(x) = std::env::var("XDG_DATA_HOME") {
            if !x.trim().is_empty() {
                return Ok(PathBuf::from(x).join("korvetlia-suite-dashboard"));
            }
        }
        if let Ok(h) = std::env::var("HOME") {
            return Ok(PathBuf::from(h).join(".local/share/korvetlia-suite-dashboard"));
        }
    }
    Ok(app.path().app_data_dir()?)
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .setup(|app| {
            let data_dir = resolve_data_dir(app)?;
            std::fs::create_dir_all(&data_dir)?;
            let (conn, db_path) = korvetlia_dashboard::open_database(&data_dir)
                .map_err(|e| std::io::Error::other(e.message))?;
            let state = Arc::new(AppState {
                meta: Meta::load(),
                db: Mutex::new(conn),
                db_path,
                data_dir,
                started_at: db::now_string(),
                port: 0,
                api_token: generate_token(),
                rate_limiter: korvetlia_dashboard::server::RateLimiter::default_local(),
            });
            let (port, _handle) = spawn_server(state, "127.0.0.1:0")
                .map_err(|e| std::io::Error::other(e.message))?;
            let url: tauri::Url = format!("http://127.0.0.1:{port}")
                .parse()
                .map_err(|e| std::io::Error::other(format!("URL local inválida: {e}")))?;
            let builder = WebviewWindowBuilder::new(app, "main", WebviewUrl::External(url))
                .title("Korvetlia Suite");
            // Em desktop, abre em tamanho confortável; em Android/iOS a janela
            // deve ocupar o viewport real do dispositivo (sem tamanho desktop).
            #[cfg(not(any(target_os = "android", target_os = "ios")))]
            let builder = builder.inner_size(1280.0, 860.0).min_inner_size(960.0, 540.0);
            builder.build()?;
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("erro ao executar o Korvetlia Suite Dashboard");
}
