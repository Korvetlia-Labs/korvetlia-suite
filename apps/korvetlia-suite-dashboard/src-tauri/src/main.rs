use korvetlia_dashboard::{db, demo, error::AppResult, open_database, server, VERSION};
use std::path::PathBuf;
use std::sync::{Arc, Mutex};

const DEFAULT_PORT: u16 = 7878;

fn usage() -> String {
    format!(
        "KORVETLIA SUITE DASHBOARD v{VERSION} — runtime desktop local (HTTP em 127.0.0.1 + SQLite)\n\n\
Uso:\n  korvetlia-suite-dashboard [--port N] [--data-dir DIR] [--no-open]\n  korvetlia-suite-dashboard demo-data [--data-dir DIR]\n  korvetlia-suite-dashboard version\n\n\
Opções:\n  --port N          Porta local (padrão {DEFAULT_PORT}; env KORVETLIA_PORT)\n  --data-dir DIR    Diretório de dados (padrão ~/.local/share/korvetlia-suite-dashboard; env KORVETLIA_DATA_DIR)\n  --no-open         Não tenta abrir o navegador (env KORVETLIA_NO_BROWSER=1)\n  --help            Esta ajuda\n\n\
Variáveis de ambiente:\n  KORVETLIA_KVA_KEYRING     Keyring público alternativo (padrão: embutido no binário)\n  KORVETLIA_UPDATER_MODE    assistida | manual | desativada (padrão: desativada)\n  KORVETLIA_UPDATER_FEED_URL    URL do manifesto JSON assinado do atualizador\n  KORVETLIA_UPDATER_PUBLIC_KEY  Chave pública Ed25519 em hex/base64 (padrão: keyring de produção)\n"
    )
}

fn default_data_dir() -> PathBuf {
    if let Ok(d) = std::env::var("KORVETLIA_DATA_DIR") {
        if !d.trim().is_empty() {
            return PathBuf::from(d);
        }
    }
    if let Ok(x) = std::env::var("XDG_DATA_HOME") {
        if !x.trim().is_empty() {
            return PathBuf::from(x).join("korvetlia-suite-dashboard");
        }
    }
    if let Ok(home) = std::env::var("HOME") {
        return PathBuf::from(home).join(".local/share/korvetlia-suite-dashboard");
    }
    PathBuf::from("./korvetlia-suite-dashboard-data")
}

fn pick_port(base: u16) -> u16 {
    for p in base..base.saturating_add(20) {
        if std::net::TcpListener::bind(("127.0.0.1", p)).is_ok() {
            return p;
        }
    }
    base
}

fn open_browser(url: &str) {
    #[cfg(target_os = "linux")]
    let cmd = ("xdg-open", vec![url]);
    #[cfg(target_os = "macos")]
    let cmd = ("open", vec![url]);
    #[cfg(target_os = "windows")]
    let cmd = ("cmd", vec!["/C", "start", "", url]);
    #[cfg(not(any(target_os = "linux", target_os = "macos", target_os = "windows")))]
    let cmd = ("", vec![url]);
    if cmd.0.is_empty() {
        return;
    }
    let _ = std::process::Command::new(cmd.0)
        .args(cmd.1)
        .stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .spawn();
}

fn run() -> AppResult<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args
        .iter()
        .any(|a| a == "--help" || a == "-h" || a == "help")
    {
        println!("{}", usage());
        return Ok(());
    }
    if args.first().map(|s| s.as_str()) == Some("version")
        || args.iter().any(|a| a == "--version" || a == "-V")
    {
        println!(
            "korvetlia-suite-dashboard {VERSION} (produto {})",
            db::PRODUCT_ID
        );
        return Ok(());
    }

    let mut data_dir = default_data_dir();
    let mut port: u16 = std::env::var("KORVETLIA_PORT")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(DEFAULT_PORT);
    let mut no_open = std::env::var("KORVETLIA_NO_BROWSER")
        .map(|v| !v.is_empty() && v != "0")
        .unwrap_or(false);
    let mut mode_demo = false;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "demo-data" => mode_demo = true,
            "--port" => {
                i += 1;
                port = args.get(i).and_then(|s| s.parse().ok()).unwrap_or_else(|| {
                    eprintln!("Porta inválida.");
                    std::process::exit(2);
                });
            }
            "--data-dir" => {
                i += 1;
                if let Some(d) = args.get(i) {
                    data_dir = PathBuf::from(d);
                }
            }
            "--no-open" => no_open = true,
            other => {
                eprintln!("Argumento desconhecido: {other}\n\n{}", usage());
                std::process::exit(2);
            }
        }
        i += 1;
    }

    std::fs::create_dir_all(&data_dir).map_err(|e| {
        korvetlia_dashboard::error::AppError::internal(format!(
            "Não foi possível criar o diretório de dados '{}': {e}",
            data_dir.display()
        ))
    })?;
    let (mut conn, db_path) = open_database(&data_dir)?;

    if mode_demo {
        match demo::seed_demo(&mut conn) {
            Ok(v) => println!(
                "Dados de demonstração inseridos em {}:\n{}",
                db_path.display(),
                serde_json::to_string_pretty(&v).unwrap_or_default()
            ),
            Err(e) => {
                eprintln!(
                    "Não foi possível inserir dados de demonstração: {}",
                    e.message
                );
                std::process::exit(1);
            }
        }
        return Ok(());
    }

    let port = pick_port(port);
    let state = Arc::new(server::AppState {
        meta: korvetlia_dashboard::meta::Meta::load(),
        db: Mutex::new(conn),
        db_path,
        data_dir: data_dir.clone(),
        started_at: db::now_string(),
        port,
        api_token: server::generate_token(),
        rate_limiter: server::RateLimiter::default_local(),
    });
    let url = format!("http://127.0.0.1:{port}");
    println!("KORVETLIA SUITE DASHBOARD v{VERSION}");
    println!("  UI/API local: {url}");
    println!("  Banco SQLite: {}", state.db_path.display());
    println!("  Dados/backups: {}", data_dir.display());
    println!("  Encerre com Ctrl+C. Nenhum dado sai desta máquina (sem telemetria).");
    if !no_open {
        open_browser(&url);
    }
    server::run_server(state, &format!("127.0.0.1:{port}"))
}

fn main() {
    if let Err(e) = run() {
        eprintln!("Erro: {}", e.message);
        std::process::exit(1);
    }
}
