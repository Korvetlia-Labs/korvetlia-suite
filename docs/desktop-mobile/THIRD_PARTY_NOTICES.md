# Bibliotecas de terceiros — resumo (0.3.0)

A lista completa e versionada está em [`apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md`](../../apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md). Este arquivo resume o essencial.

## Backend Rust (139 crates de terceiros, `src-tauri/Cargo.lock`)

Todas as licenças declaradas são permissivas (MIT, Apache-2.0, BSD-2/3-Clause, ISC, Zlib, 0BSD, Unlicense, Unicode-3.0 ou combinações; `r-efi` declara alternativa LGPL-2.1-or-later). **Nenhum crate GPL/AGPL como licença única.** A tabela completa por crate/versão/licença está em [`apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md`](../../apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md).

| Dependência direta | Uso | Licença |
|---|---|---|
| `tiny_http` 0.12 | servidor HTTP local | MIT OR Apache-2.0 |
| `serde` / `serde_json` 1 | serialização JSON | MIT OR Apache-2.0 |
| `rusqlite` 0.32 (bundled) + `libsqlite3-sys` 0.30 | SQLite embutido | MIT (SQLite: domínio público) |
| `sha2` 0.10, `hex` 0.4 | SHA-256 | MIT OR Apache-2.0 |
| `chrono` 0.4 | datas/horas | MIT OR Apache-2.0 |
| `zip` 2.6 (deflate) | backups ZIP / template XLSX | MIT |
| `ed25519-dalek` 2.2 | verificação do serial KVS1 e manifesto do updater | BSD-3-Clause |
| `base64` 0.22 | serial base64url e upload de planilha | MIT OR Apache-2.0 |
| `calamine` 0.41 (`dates`) | leitura de XLSX/ODS na importação | MIT |
| `include_dir` 0.7 | embutir a UI no binário | MIT |
| `tempfile` 3.27 (dev) | testes | MIT OR Apache-2.0 |

## Frontend (`frontend/package.json` + `frontend/pnpm-lock.yaml`)

| Pacote | Versão | Licença | Uso |
|---|---|---|---|
| `react` / `react-dom` | 18.3.1 | MIT | UI |
| `react-router-dom` | 6.30.6 | MIT | rotas SPA |
| `@tanstack/react-query` | 5.109.0 | MIT | cache de dados |
| `zustand` | 5.1.1 | MIT | estado de UI |
| `echarts` | 5.6.0 | Apache-2.0 | gráficos |
| `lucide-react` | 0.468.0 | ISC | ícones |
| `vite` (dev) | 6.4.6 | MIT | build |
| `@vitejs/plugin-react` (dev) | 4.7.0 | MIT | build |
| `typescript` (dev) | 5.9.3 | Apache-2.0 | tipos/build |
| `@types/react` / `@types/react-dom` (dev) | 18.3.33 / 18.3.7 | MIT | tipos |

Transitivas relevantes: `zrender` (BSD-3-Clause), `tslib` (0BSD), `scheduler` (MIT), `rollup` (MIT), `esbuild` (MIT), `nanoid` (MIT), `source-map-js` (BSD-3-Clause), `caniuse-lite` (CC-BY-4.0, dev), `baseline-browser-mapping` (Apache-2.0, dev), `@babel/*` (MIT, dev).

## Marca e conteúdo
- Logotipos: ativos próprios da Korvetlia (copiados de `01_PRODUCAO/KORVETLIA_SUITE/assets/branding/`).
- Templates, kits, POPs, mensagens e dados de demonstração: conteúdo autoral/fictício criado para este app.
- Nenhum código do License Manager privado, da planilha (macros VBA/Basic) ou de terceiros não listado é incluído.
