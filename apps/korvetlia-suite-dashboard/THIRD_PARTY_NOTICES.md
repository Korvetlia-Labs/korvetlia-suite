# THIRD PARTY NOTICES — Korvetlia Suite Dashboard

Este arquivo lista as bibliotecas de terceiros utilizadas pelo aplicativo **Korvetlia Suite Dashboard 0.3.0** (backend Rust e UI web local). O aplicativo em si é proprietário (ver `LICENSE-PROPRIETARIA.md` e `EULA.md` na raiz do repositório Korvetlia Suite). As licenças abaixo são as declaradas pelos próprios pacotes em `src-tauri/Cargo.lock` e `frontend/pnpm-lock.yaml`.

## 1. Backend Rust (dependências resolvidas em `src-tauri/Cargo.lock`)

Total: 139 crates de terceiros (diretos e transitivos), todos sob licenças permissivas declaradas (MIT, Apache-2.0, BSD, ISC, Zlib, 0BSD, Unlicense, Unicode-3.0 ou combinações; `r-efi` declara alternativa LGPL-2.1-or-later). Nenhum crate GPL/AGPL é usado como licença única.

Dependências diretas: `tiny_http`, `serde`, `serde_json`, `rusqlite` (SQLite embutido via `libsqlite3-sys`), `sha2`, `hex`, `chrono`, `zip`, `ed25519-dalek`, `base64` (0.22, usado no serial KVS1 e no envio de planilhas), `calamine` 0.41 com feature `dates` (leitura de XLSX/ODS na importação), `include_dir`; desenvolvimento: `tempfile`.

Distribuição por licença declarada: 78 crate(s) — MIT OR Apache-2.0; 18 crate(s) — Apache-2.0 OR MIT; 16 crate(s) — MIT; 6 crate(s) — MIT/Apache-2.0; 3 crate(s) — Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT; 3 crate(s) — BSD-3-Clause; 2 crate(s) — BSD-2-Clause OR Apache-2.0 OR MIT; 2 crate(s) — Unlicense OR MIT; 2 crate(s) — Zlib; 1 crate(s) — (Apache-2.0 OR MIT) AND BSD-3-Clause; 1 crate(s) — (MIT OR Apache-2.0) AND Unicode-3.0; 1 crate(s) — 0BSD OR MIT OR Apache-2.0; 1 crate(s) — Apache-2.0; 1 crate(s) — Apache-2.0 / MIT; 1 crate(s) — CC0-1.0 OR MIT-0 OR Apache-2.0; 1 crate(s) — MIT OR Apache-2.0 OR BSD-1-Clause; 1 crate(s) — MIT OR Apache-2.0 OR LGPL-2.1-or-later; 1 crate(s) — MIT OR Zlib OR Apache-2.0.

| Crate | Versão | Licença declarada |
|---|---|---|
| adler2 | 2.0.1 | 0BSD OR MIT OR Apache-2.0 |
| ahash | 0.8.17 | MIT OR Apache-2.0 |
| android_system_properties | 0.1.7 | MIT OR Apache-2.0 |
| arbitrary | 1.5.0 | MIT OR Apache-2.0 |
| ascii | 1.1.0 | Apache-2.0 OR MIT |
| atoi_simd | 0.18.1 | MIT OR Apache-2.0 |
| autocfg | 1.5.2 | Apache-2.0 OR MIT |
| base64 | 0.22.1 | MIT OR Apache-2.0 |
| base64ct | 1.8.3 | Apache-2.0 OR MIT |
| bitflags | 2.13.3 | MIT OR Apache-2.0 |
| block-buffer | 0.10.4 | MIT OR Apache-2.0 |
| bumpalo | 3.20.4 | MIT OR Apache-2.0 |
| byteorder | 1.5.1 | Unlicense OR MIT |
| calamine | 0.41.0 | MIT |
| cc | 1.16.0 | MIT OR Apache-2.0 |
| cfb | 0.17.0 | MIT |
| cfg-if | 1.0.5 | MIT OR Apache-2.0 |
| cfg_aliases | 0.2.2 | MIT |
| chrono | 0.4.46 | MIT OR Apache-2.0 |
| chunked_transfer | 1.6.0 | MIT OR Apache-2.0 |
| codepage | 0.1.3 | Apache-2.0 OR MIT |
| const-oid | 0.9.6 | Apache-2.0 OR MIT |
| constant_time_eq | 0.6.2 | CC0-1.0 OR MIT-0 OR Apache-2.0 |
| core-foundation-sys | 0.8.7 | MIT OR Apache-2.0 |
| core_detect | 1.0.0 | MIT/Apache-2.0 |
| cpufeatures | 0.2.17 | MIT OR Apache-2.0 |
| crc32fast | 1.5.6 | MIT OR Apache-2.0 |
| crossbeam-utils | 0.8.23 | MIT OR Apache-2.0 |
| crypto-common | 0.1.7 | MIT OR Apache-2.0 |
| curve25519-dalek | 4.1.4 | BSD-3-Clause |
| curve25519-dalek-derive | 0.1.1 | MIT/Apache-2.0 |
| debug_unsafe | 0.1.4 | MIT OR Apache-2.0 |
| der | 0.7.10 | Apache-2.0 OR MIT |
| derive_arbitrary | 1.5.0 | MIT OR Apache-2.0 |
| digest | 0.10.7 | MIT OR Apache-2.0 |
| ed25519 | 2.2.3 | Apache-2.0 OR MIT |
| ed25519-dalek | 2.2.0 | BSD-3-Clause |
| encoding_rs | 0.8.44 | (Apache-2.0 OR MIT) AND BSD-3-Clause |
| equivalent | 1.0.3 | Apache-2.0 OR MIT |
| errno | 0.3.15 | MIT OR Apache-2.0 |
| fallible-iterator | 0.3.0 | MIT/Apache-2.0 |
| fallible-streaming-iterator | 0.1.9 | MIT/Apache-2.0 |
| fast-float2 | 0.2.4 | MIT OR Apache-2.0 |
| fastrand | 2.5.0 | Apache-2.0 OR MIT |
| fiat-crypto | 0.2.9 | MIT OR Apache-2.0 OR BSD-1-Clause |
| find-msvc-tools | 0.1.18 | MIT OR Apache-2.0 |
| flate2 | 1.2.0 | MIT OR Apache-2.0 |
| fnv | 1.0.7 | Apache-2.0 / MIT |
| foldhash | 0.2.0 | Zlib |
| futures-core | 0.3.34 | MIT OR Apache-2.0 |
| futures-task | 0.3.34 | MIT OR Apache-2.0 |
| futures-util | 0.3.34 | MIT OR Apache-2.0 |
| generic-array | 0.14.7 | MIT |
| getrandom | 0.2.17 | MIT OR Apache-2.0 |
| getrandom | 0.4.4 | MIT OR Apache-2.0 |
| hashbrown | 0.14.5 | MIT OR Apache-2.0 |
| hashbrown | 0.17.2 | MIT OR Apache-2.0 |
| hashlink | 0.9.1 | MIT OR Apache-2.0 |
| hex | 0.4.3 | MIT OR Apache-2.0 |
| httpdate | 1.0.4 | MIT OR Apache-2.0 |
| iana-time-zone | 0.1.65 | MIT OR Apache-2.0 |
| iana-time-zone-haiku | 0.1.2 | MIT OR Apache-2.0 |
| include_dir | 0.7.4 | MIT |
| include_dir_macros | 0.7.4 | MIT |
| indexmap | 2.15.0 | Apache-2.0 OR MIT |
| itoa | 1.0.19 | MIT OR Apache-2.0 |
| js-sys | 0.3.108 | MIT OR Apache-2.0 |
| libc | 0.2.192 | MIT OR Apache-2.0 |
| libsqlite3-sys | 0.30.1 | MIT |
| linux-raw-sys | 0.12.1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT |
| log | 0.4.35 | MIT OR Apache-2.0 |
| memchr | 2.8.4 | Unlicense OR MIT |
| miniz_oxide | 0.9.1 | MIT OR Zlib OR Apache-2.0 |
| multiversion_no_op | 1.0.0 | Apache-2.0 OR MIT |
| nix | 0.32.0 | MIT |
| num-traits | 0.2.19 | MIT OR Apache-2.0 |
| once_cell | 1.21.4 | MIT OR Apache-2.0 |
| pin-project-lite | 0.2.19 | Apache-2.0 OR MIT |
| pkcs8 | 0.10.2 | Apache-2.0 OR MIT |
| pkg-config | 0.3.34 | MIT OR Apache-2.0 |
| proc-macro2 | 1.0.113 | MIT OR Apache-2.0 |
| quick-xml | 0.42.0 | MIT |
| quote | 1.0.47 | MIT OR Apache-2.0 |
| r-efi | 7.2.0 | MIT OR Apache-2.0 OR LGPL-2.1-or-later |
| rand_core | 0.6.4 | MIT OR Apache-2.0 |
| rusqlite | 0.32.1 | MIT |
| rustc_version | 0.4.1 | MIT OR Apache-2.0 |
| rustix | 1.1.7 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT |
| rustversion | 1.0.23 | MIT OR Apache-2.0 |
| scopeguard | 1.2.0 | MIT OR Apache-2.0 |
| semver | 1.0.28 | MIT OR Apache-2.0 |
| serde | 1.0.230 | MIT OR Apache-2.0 |
| serde_core | 1.0.230 | MIT OR Apache-2.0 |
| serde_derive | 1.0.230 | MIT OR Apache-2.0 |
| serde_json | 1.0.157 | MIT OR Apache-2.0 |
| sha2 | 0.10.9 | MIT OR Apache-2.0 |
| shlex | 2.0.1 | MIT OR Apache-2.0 |
| signature | 2.2.0 | Apache-2.0 OR MIT |
| simd-adler32 | 0.3.10 | MIT |
| simdutf8 | 0.1.5 | MIT OR Apache-2.0 |
| slab | 0.4.12 | MIT |
| smallvec | 1.16.7 | MIT OR Apache-2.0 |
| spki | 0.7.3 | Apache-2.0 OR MIT |
| subtle | 2.6.1 | BSD-3-Clause |
| syn | 2.0.119 | MIT OR Apache-2.0 |
| syn | 3.0.12 | MIT OR Apache-2.0 |
| tempfile | 3.27.0 | MIT OR Apache-2.0 |
| tiny_http | 0.12.2 | MIT OR Apache-2.0 |
| tokio | 1.55.1 | MIT |
| typed-path | 0.13.0 | MIT OR Apache-2.0 |
| typenum | 1.20.1 | MIT OR Apache-2.0 |
| unicode-ident | 1.0.27 | (MIT OR Apache-2.0) AND Unicode-3.0 |
| uuid | 1.30.0 | Apache-2.0 OR MIT |
| vcpkg | 0.2.15 | MIT/Apache-2.0 |
| version_check | 0.9.5 | MIT/Apache-2.0 |
| wasi | 0.11.1+wasi-snapshot-preview1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT |
| wasm-bindgen | 0.2.131 | MIT OR Apache-2.0 |
| wasm-bindgen-macro | 0.2.131 | MIT OR Apache-2.0 |
| wasm-bindgen-macro-support | 0.2.131 | MIT OR Apache-2.0 |
| wasm-bindgen-shared | 0.2.131 | MIT OR Apache-2.0 |
| web-time | 1.1.0 | MIT OR Apache-2.0 |
| windows-core | 0.62.2 | MIT OR Apache-2.0 |
| windows-implement | 0.60.2 | MIT OR Apache-2.0 |
| windows-interface | 0.59.3 | MIT OR Apache-2.0 |
| windows-link | 0.101.0 | MIT OR Apache-2.0 |
| windows-link | 0.2.1 | MIT OR Apache-2.0 |
| windows-result | 0.4.1 | MIT OR Apache-2.0 |
| windows-strings | 0.5.1 | MIT OR Apache-2.0 |
| windows-sys | 0.101.0 | MIT OR Apache-2.0 |
| windows-sys | 0.61.2 | MIT OR Apache-2.0 |
| zerocopy | 0.8.66 | BSD-2-Clause OR Apache-2.0 OR MIT |
| zerocopy-derive | 0.8.66 | BSD-2-Clause OR Apache-2.0 OR MIT |
| zeroize | 1.9.2 | Apache-2.0 OR MIT |
| zeroize_derive | 1.5.0 | Apache-2.0 OR MIT |
| zip | 2.6.1 | MIT |
| zip | 9.10.1 | MIT |
| zlib-rs | 0.6.10 | Zlib |
| zmij | 1.0.23 | MIT |
| zopfli | 0.8.4 | Apache-2.0 |

Componentes nativos embutidos: **SQLite** (domínio público — https://sqlite.org/copyright.html), compilado junto via `libsqlite3-sys`/`rusqlite` (feature `bundled`).

## 2. Frontend (dependências declaradas em `frontend/package.json`; versões travadas em `frontend/pnpm-lock.yaml`)

| Pacote | Versão resolvida | Licença | Uso |
|---|---|---|---|
| react | 18.3.1 | MIT | UI |
| react-dom | 18.3.1 | MIT | UI |
| react-router-dom | 6.30.6 | MIT | Rotas SPA |
| @tanstack/react-query | 5.109.0 | MIT | Cache/dados |
| zustand | 5.1.1 | MIT | Estado de UI |
| echarts | 5.6.0 | Apache-2.0 | Gráficos |
| lucide-react | 0.468.0 | ISC | Ícones |
| vite | 6.4.6 | MIT | Build (dev) |
| @vitejs/plugin-react | 4.7.0 | MIT | Build (dev) |
| typescript | 5.9.3 | Apache-2.0 | Tipagem/build (dev) |
| @types/react | 18.3.33 | MIT | Tipos (dev) |
| @types/react-dom | 18.3.7 | MIT | Tipos (dev) |

Dependências transitivas do frontend incluem, entre outras: `zrender` (BSD-3-Clause, via ECharts), `tslib` (0BSD), `scheduler` (MIT), `rollup` (MIT), `esbuild` (MIT), `postcss` (MIT), `nanoid` (MIT), `source-map-js` (BSD-3-Clause), `caniuse-lite` (CC-BY-4.0, dev), `baseline-browser-mapping` (Apache-2.0, dev), `@babel/*` (MIT, dev). A lista completa e as versões exatas estão em `frontend/pnpm-lock.yaml`.

## 3. Ativos de marca

Os logotipos em `frontend/src/assets/` foram copiados de `01_PRODUCAO/KORVETLIA_SUITE/assets/branding/` (marca própria da Korvetlia) e não são de terceiros.

## 4. Observações

- Nenhuma biblioteca de terceiros foi modificada.
- Nenhum código do License Manager (repositório privado) é usado ou copiado; a verificação do serial KVS1 usa apenas chaves públicas Ed25519 (`uol-keyring.json`, chave pública de produção `key_3b2af21d4909fc85`) e o fallback legado opcional executa o binário cliente `uol-agent` quando presente.
- O texto completo das licenças de cada crate/pacote pode ser obtido nos respectivos tarballs registrados nos lockfiles (`cargo vendor` sob demanda / `pnpm licenses list`).

