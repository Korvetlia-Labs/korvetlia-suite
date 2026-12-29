# Compatibilidade — o que foi verificado e o que é apenas esperado

## 1. Ambiente de verificação (evidência real)

| Item | Valor verificado |
|---|---|
| Sistema | Linux x86_64 (Ubuntu, kernel 7.0.0-56-generic) |
| Rust | `cargo 1.101.0` / `rustc 1.101.0` (estável) |
| Node.js | v22.14.0 (baixado localmente em `/tmp/opencode/node`; não instalado no sistema) |
| pnpm | 9.15.9 (instalado localmente em `/tmp/opencode/npm-global`) |
| Navegador de validação | Google Chrome headless (CDP) para smoke e screenshots |
| Build frontend | Vite 6.4.6 + TypeScript 5.9.3 (`tsc --noEmit` + bundle em `frontend/dist`) |
| Binário Rust | `cargo build` (debug) e `cargo test`; UI embutida via `include_dir!` |

Ver `TESTING.md` para comandos e resultados.

## 2. Navegadores

- **Verificado:** Chrome/Chromium moderno (engine Blink) em desktop e viewport mobile.
- **Esperado, não testado:** Microsoft Edge (mesma engine), Firefox recente, Safari recente (WebKit), navegadores móveis Android/iOS atuais. A UI usa recursos amplamente suportados (ES2020, CSS Grid/Flex, `ResizeObserver`, Canvas 2D via ECharts).
- **Não suportado:** Internet Explorer.

## 3. Formatos e idioma

- Interface 100% em **pt-BR**; moeda **BRL** (`R$ 1.234,56`); datas exibidas `DD/MM/AAAA`; entrada de datas em `AAAA-MM-DD` (campo `type=date` do navegador) e armazenamento ISO.
- Entrada numérica aceita formato pt-BR (`1.234,56`, `12,5`) e ponto decimal; percentuais são editados em % na UI (ex.: `15` = 15%) e armazenados como fração (`0.15`).
- CSV exportado em UTF-8 com BOM e separador `;` para compatibilidade com Excel pt-BR/LibreOffice; datas ISO para roundtrip seguro.

## 4. Plataformas e empacotamento

| Alvo | Status |
|---|---|
| Linux x86_64 — servidor local + navegador | **Verificado** |
| Linux desktop Tauri (WebKitGTK) | Não compilado neste ambiente (sem headers GTK/WebKitGTK e `pkg-config`); roteiro em `ARCHITECTURE_DESKTOP_MOBILE.md` §4 |
| Windows 10/11 | Não construído/testado (código Rust/portável; requer MSVC, WebView2 e testes reais) |
| macOS | Não construído/testado |
| Android / iOS | Não construído/testado |

## 5. Intercâmbio com a planilha

- **CSV/JSON:** implementados e testados (`tests/interchange.rs`).
- **XLSX/ODS/PDF e leitura direta de `.xlsx/.ods`:** pendentes. Os artefatos oficiais da planilha permanecem intactos e não são necessários para o funcionamento do app.

## 6. Compatibilidade de dados

- O banco é criado e migrado automaticamente (`schema_migrations` v1–v4). Bancos de versões anteriores são atualizados ao abrir; backups antigos são aceitos na restauração com aplicação de migrações pendentes.
- O formato de backup (`korvetlia-backup` v1) e o manifesto de atualização (`korvetlia-update-manifest` v1) têm campo `version`/`manifest_version` para evolução futura.
