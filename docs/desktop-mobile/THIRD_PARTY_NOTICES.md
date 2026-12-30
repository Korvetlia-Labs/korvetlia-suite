# Bibliotecas de terceiros — resumo (0.3.0, atualizado em 30/12/2026)

A lista completa e versionada está em
[`apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md`](../../apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md),
gerada por `apps/korvetlia-suite-dashboard/scripts/generate_third_party_notices.py`.

## Backend Rust — 473 crates únicos de terceiros

- **Núcleo (`apps/korvetlia-suite-dashboard/src-tauri/Cargo.lock`):** 139+ crates
  (inclui `ureq` 2.12 com TLS rustls/webpki-roots, `ring`, `sha2`, `ed25519-dalek`,
  `calamine`, `rusqlite` bundled, `tiny_http`, `zip`).
- **Shell desktop/mobile (`desktop/src-tauri/Cargo.lock`):** inclui Tauri 2.13,
  `tauri-plugin-dialog` 2.9, `tauri-plugin-fs` 2.8, `wry`, `tao`, `webkit2gtk`
  bindings, além do núcleo.
- **União única por nome+versão:** **473 crates**. Distribuição declarada inclui
  210 `MIT OR Apache-2.0`, 107 `MIT`, 50 `Apache-2.0 OR MIT`, 18 `Unicode-3.0`,
  16 `Zlib OR Apache-2.0 OR MIT`, 5 `BSD-3-Clause`, 5 MPL-2.0
  (`cssparser`, `cssparser-macros`, `dtoa-short`, `option-ext`, `selectors`,
  usados sem modificação pelo ecossistema Tauri) e `r-efi` tri-licenciado
  (`MIT OR Apache-2.0 OR LGPL-2.1-or-later`). **Nenhum crate GPL/AGPL como licença
  única.** Tabela completa por crate/versão/licença no arquivo do app.

| Dependência direta (núcleo) | Uso | Licença |
|---|---|---|
| `tiny_http` 0.12 | servidor HTTP local | MIT OR Apache-2.0 |
| `serde`/`serde_json` 1 | JSON | MIT OR Apache-2.0 |
| `rusqlite` 0.32 (bundled) | SQLite embutido | MIT (SQLite domínio público) |
| `sha2`/`hex`/`base64`/`getrandom` | hash/codificação/aleatoriedade | MIT OR Apache-2.0 |
| `chrono` 0.4 | datas | MIT OR Apache-2.0 |
| `zip` 2.6 | ZIP/backups/XLSX | MIT |
| `ed25519-dalek` 2.2 | serial KVS1 + manifesto do atualizador | BSD-3-Clause |
| `calamine` 0.41 (`dates`) | leitura XLSX/ODS | MIT |
| `include_dir` 0.7 | UI embutida | MIT |
| `ureq` 2.12 (TLS rustls) | feed/download do atualizador | MIT OR Apache-2.0 |
| `tempfile` (dev) | testes | MIT OR Apache-2.0 |

Dependências diretas do shell Tauri: `tauri` 2 (MIT OR Apache-2.0),
`tauri-plugin-dialog` 2 (MIT OR Apache-2.0), `tauri-plugin-fs` 2
(MIT OR Apache-2.0), `serde`/`serde_json` (MIT OR Apache-2.0), `tauri-build`
(MIT OR Apache-2.0).

## Frontend (`frontend/package.json` + `pnpm-lock.yaml`)

`react`/`react-dom` 18 (MIT), `react-router-dom` 6 (MIT),
`@tanstack/react-query` 5 (MIT), `zustand` 5 (MIT), `echarts` 5 (Apache-2.0),
`lucide-react` (ISC), `@tauri-apps/api` 2 (MIT OR Apache-2.0),
`@tauri-apps/plugin-dialog` 2 e `@tauri-apps/plugin-fs` 2 (MIT OR Apache-2.0);
dev: `vite` (MIT), `@vitejs/plugin-react` (MIT), `typescript` (Apache-2.0),
`@types/*` (MIT). Transitivas relevantes: `zrender` (BSD-3-Clause), `tslib`
(0BSD), `scheduler` (MIT), `rollup` (MIT), `esbuild` (MIT), `nanoid` (MIT),
`source-map-js` (BSD-3-Clause).

## Android (Gradle)

`androidx.webkit:webkit` 1.14.0, `androidx.appcompat:appcompat` 1.7.1,
`androidx.activity:activity-ktx` 1.10.1, `com.google.android.material:material`
1.12.0, `androidx.lifecycle:lifecycle-process` 2.10.0 (Apache-2.0);
`junit:junit` 4.13.2 (EPL-1.0, testes); `androidx.test.ext:junit` 1.1.4 e
`androidx.test.espresso:espresso-core` 3.5.0 (Apache-2.0). O Gradle baixa AGP,
Kotlin Gradle Plugin e Gradle (Apache-2.0).

## iOS/iPadOS

Apenas o crate Rust do shell e frameworks do sistema Apple; sem CocoaPods/SPM de
terceiros adicionados pelo projeto.

## Marca e conteúdo

Logotipos, textos, ícones e capturas são ativos próprios da Korvetlia. Nenhuma
biblioteca de terceiros foi modificada. O texto completo das licenças está nos
tarballs/pacotes registrados nos lockfiles e no `THIRD_PARTY_NOTICES.md` do app.
