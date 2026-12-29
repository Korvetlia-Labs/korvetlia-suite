//! UI React/Vite embutida no binário (include_dir). Nenhum recurso é buscado em CDN.

use include_dir::{include_dir, Dir};

pub static DIST: Dir<'static> = include_dir!("$CARGO_MANIFEST_DIR/../frontend/dist");

pub fn mime_for(path: &str) -> &'static str {
    let ext = path.rsplit('.').next().unwrap_or("").to_lowercase();
    match ext.as_str() {
        "html" | "htm" => "text/html; charset=utf-8",
        "js" | "mjs" => "text/javascript; charset=utf-8",
        "css" => "text/css; charset=utf-8",
        "json" | "map" => "application/json; charset=utf-8",
        "svg" => "image/svg+xml",
        "png" => "image/png",
        "jpg" | "jpeg" => "image/jpeg",
        "ico" => "image/x-icon",
        "woff2" => "font/woff2",
        "woff" => "font/woff",
        "txt" => "text/plain; charset=utf-8",
        "wasm" => "application/wasm",
        _ => "application/octet-stream",
    }
}

/// Resolve um arquivo da UI embutida. Caminhos desconhecidos sem extensão são
/// tratados como rotas SPA e recebem o index.html.
pub fn resolve(url_path: &str) -> Option<(&'static [u8], &'static str, bool)> {
    let rel = url_path.trim_start_matches('/');
    if !rel.is_empty() && !rel.contains("..") {
        if let Some(f) = DIST.get_file(rel) {
            let mime = mime_for(rel);
            let immutable = rel.starts_with("assets/");
            return Some((f.contents(), mime, immutable));
        }
        // Arquivo com extensão inexistente => 404 (não devolve index.html para assets).
        if rel
            .rsplit('/')
            .next()
            .map(|s| s.contains('.'))
            .unwrap_or(false)
        {
            return None;
        }
    }
    DIST.get_file("index.html")
        .map(|f| (f.contents(), "text/html; charset=utf-8", false))
}
