# Bibliotecas de terceiros — resumo (0.3.0)

A lista completa e versionada está em [`apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md`](../../apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md). Este arquivo resume o essencial.

## Backend Rust (115 crates de terceiros, `src-tauri/Cargo.lock`)

Todas as licenças são permissivas: MIT, Apache-2.0, BSD-2/3-Clause, ISC, Zlib, 0BSD, Unlicense ou combinações `MIT OR Apache-2.0` etc. **Nenhum crate GPL/AGPL.** Nenhum crate foi modificado.

| Dependência direta | Uso | Licença |
|---|---|---|
| `tiny_http` 0.12 | servidor HTTP local | MIT OR Apache-2.0 |
| `serde` / `serde_json` 1 | serialização JSON | MIT OR Apache-2.0 |
| `rusqlite` 0.32 (bundled) + `libsqlite3-sys` 0.30 | SQLite embutido | MIT (SQLite: domínio público) |
| `sha2` 0.10, `hex` 0.4 | SHA-256 | MIT OR Apache-2.0 |
| `chrono` 0.4 | datas/horas | MIT OR Apache-2.0 |
| `zip` 2.6 (deflate) | backups ZIP | MIT |
| `ed25519-dalek` 2.2 | verificação de assinatura do updater | BSD-3-Clause |
| `include_dir` 0.7 | embutir a UI no binário | MIT |
| `tempfile` 3.27 (dev) | testes | MIT OR Apache-2.0 |

Distribuição: 70 `MIT OR Apache-2.0`; 14 `Apache-2.0 OR MIT`; 10 `MIT`; 5 `MIT/Apache-2.0`; 3 `BSD-3-Clause`; 3 `Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT`; 2 `BSD-2-Clause OR Apache-2.0 OR MIT`; 1 cada: `0BSD OR MIT OR Apache-2.0`, `MIT OR Apache-2.0 OR BSD-1-Clause`, `Zlib`, `Unlicense OR MIT`, `MIT OR Zlib OR Apache-2.0`, `MIT OR Apache-2.0 OR LGPL-2.1-or-later` (dupla licença — usada a opção MIT/Apache), `(MIT OR Apache-2.0) AND Unicode-3.0`, `Apache-2.0`.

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
