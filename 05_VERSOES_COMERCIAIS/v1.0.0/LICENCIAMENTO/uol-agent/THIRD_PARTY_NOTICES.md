# THIRD-PARTY NOTICES — KORVETLIA SUITE LICENSE MANAGER

Este produto inclui componentes de código aberto de terceiros, listados abaixo com suas
licenças. O código proprietário da Korvetlia não é abrangido por essas licenças.

- Total de pacotes externos (workspace completo, todas as plataformas): **135**.
- Todas as licenças são permissivas e compatíveis com uso proprietário: MIT, Apache-2.0,
  BSD-2-Clause, BSD-3-Clause, Unlicense (duplo MIT), Unicode-3.0 e Apache-2.0 WITH
  LLVM-exception. **Não há dependências GPL, AGPL, LGPL-only, MPL ou SSPL.**
- Pacotes com dupla/tripla licença são utilizados sob a opção **MIT** ou **Apache-2.0**.
  Em especial, `r-efi` (dependência apenas de alvos UEFI/Windows) é usado sob MIT ou
  Apache-2.0, não sob LGPL-2.1-or-later; `unicode-ident` é usado sob
  (MIT OR Apache-2.0) AND Unicode-3.0.
- A lista foi gerada a partir de `cargo metadata --format-version 1 --all-features`
  (inclui dependências transitivas e específicas de plataforma; o build Linux usa um
  subconjunto menor).

## Dependências diretas por crate

| Crate | Dependências diretas (runtime) | Dev-dependencies |
|---|---|---|
| `uol-protocol` | serde, serde_json, sha2, hex, base64, chrono, uuid, getrandom, thiserror | — |
| `uol-core` | uol-protocol, ed25519-dalek, getrandom, zeroize, chrono, thiserror | serde_json |
| `uol-hardware` | serde, sha2, hex, thiserror, zeroize | serde_json |
| `uol-storage` | uol-protocol, uol-core, rusqlite (SQLite embutido), serde, serde_json, chrono, thiserror, argon2, chacha20poly1305, getrandom, zeroize | tempfile, sha2, hex |
| `uol-agent` | uol-protocol, uol-core, uol-hardware, clap, serde, serde_json, chrono, zeroize | tempfile |
| `license-manager` | uol-protocol, uol-core, uol-storage, clap, tiny_http, serde, serde_json, base64, chrono, zeroize, open, form_urlencoded, getrandom | tempfile, rusqlite, sha2 |

## Lista completa de pacotes externos e licenças

| Pacote | Versão | Licença (SPDX) |
|---|---|---|
| `aead` | 0.5.2 | MIT OR Apache-2.0 |
| `ahash` | 0.8.17 | MIT OR Apache-2.0 |
| `android_system_properties` | 0.1.7 | MIT OR Apache-2.0 |
| `anstream` | 1.0.1 | MIT OR Apache-2.0 |
| `anstyle` | 1.0.15 | MIT OR Apache-2.0 |
| `anstyle-parse` | 1.0.1 | MIT OR Apache-2.0 |
| `anstyle-query` | 1.1.6 | MIT OR Apache-2.0 |
| `anstyle-wincon` | 3.0.12 | MIT OR Apache-2.0 |
| `argon2` | 0.5.3 | MIT OR Apache-2.0 |
| `ascii` | 1.1.0 | Apache-2.0 OR MIT |
| `autocfg` | 1.5.2 | Apache-2.0 OR MIT |
| `base64` | 0.22.1 | MIT OR Apache-2.0 |
| `base64ct` | 1.8.3 | Apache-2.0 OR MIT |
| `bitflags` | 2.13.3 | MIT OR Apache-2.0 |
| `blake2` | 0.10.6 | MIT OR Apache-2.0 |
| `block-buffer` | 0.10.4 | MIT OR Apache-2.0 |
| `bumpalo` | 3.20.4 | MIT OR Apache-2.0 |
| `cc` | 1.16.0 | MIT OR Apache-2.0 |
| `cfg-if` | 1.0.5 | MIT OR Apache-2.0 |
| `chacha20` | 0.9.1 | Apache-2.0 OR MIT |
| `chacha20poly1305` | 0.10.1 | Apache-2.0 OR MIT |
| `chrono` | 0.4.46 | MIT OR Apache-2.0 |
| `chunked_transfer` | 1.6.0 | MIT OR Apache-2.0 |
| `cipher` | 0.4.4 | MIT OR Apache-2.0 |
| `clap` | 4.6.10 | MIT OR Apache-2.0 |
| `clap_builder` | 4.6.10 | MIT OR Apache-2.0 |
| `clap_derive` | 4.6.9 | MIT OR Apache-2.0 |
| `clap_lex` | 1.1.2 | MIT OR Apache-2.0 |
| `colorchoice` | 1.0.6 | MIT OR Apache-2.0 |
| `const-oid` | 0.9.6 | Apache-2.0 OR MIT |
| `core-foundation-sys` | 0.8.7 | MIT OR Apache-2.0 |
| `cpufeatures` | 0.2.17 | MIT OR Apache-2.0 |
| `crypto-common` | 0.1.7 | MIT OR Apache-2.0 |
| `curve25519-dalek` | 4.1.4 | BSD-3-Clause |
| `curve25519-dalek-derive` | 0.1.1 | MIT/Apache-2.0 |
| `der` | 0.7.10 | Apache-2.0 OR MIT |
| `digest` | 0.10.7 | MIT OR Apache-2.0 |
| `ed25519` | 2.2.3 | Apache-2.0 OR MIT |
| `ed25519-dalek` | 2.2.0 | BSD-3-Clause |
| `errno` | 0.3.15 | MIT OR Apache-2.0 |
| `fallible-iterator` | 0.3.0 | MIT/Apache-2.0 |
| `fallible-streaming-iterator` | 0.1.9 | MIT/Apache-2.0 |
| `fastrand` | 2.5.0 | Apache-2.0 OR MIT |
| `fiat-crypto` | 0.2.9 | MIT OR Apache-2.0 OR BSD-1-Clause |
| `find-msvc-tools` | 0.1.18 | MIT OR Apache-2.0 |
| `form_urlencoded` | 1.2.3 | MIT OR Apache-2.0 |
| `futures-core` | 0.3.34 | MIT OR Apache-2.0 |
| `futures-task` | 0.3.34 | MIT OR Apache-2.0 |
| `futures-util` | 0.3.34 | MIT OR Apache-2.0 |
| `generic-array` | 0.14.7 | MIT |
| `getrandom` | 0.2.17 | MIT OR Apache-2.0 |
| `getrandom` | 0.4.4 | MIT OR Apache-2.0 |
| `hashbrown` | 0.14.5 | MIT OR Apache-2.0 |
| `hashlink` | 0.9.1 | MIT OR Apache-2.0 |
| `heck` | 0.5.0 | MIT OR Apache-2.0 |
| `hex` | 0.4.3 | MIT OR Apache-2.0 |
| `httpdate` | 1.0.4 | MIT OR Apache-2.0 |
| `iana-time-zone` | 0.1.65 | MIT OR Apache-2.0 |
| `iana-time-zone-haiku` | 0.1.2 | MIT OR Apache-2.0 |
| `inout` | 0.1.4 | MIT OR Apache-2.0 |
| `is-docker` | 0.2.0 | MIT |
| `is-wsl` | 0.4.0 | MIT |
| `is_terminal_polyfill` | 1.70.2 | MIT OR Apache-2.0 |
| `itoa` | 1.0.19 | MIT OR Apache-2.0 |
| `js-sys` | 0.3.108 | MIT OR Apache-2.0 |
| `libc` | 0.2.192 | MIT OR Apache-2.0 |
| `libsqlite3-sys` | 0.30.1 | MIT |
| `linux-raw-sys` | 0.12.1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT |
| `log` | 0.4.35 | MIT OR Apache-2.0 |
| `memchr` | 2.8.4 | Unlicense OR MIT |
| `num-traits` | 0.2.19 | MIT OR Apache-2.0 |
| `once_cell` | 1.21.4 | MIT OR Apache-2.0 |
| `once_cell_polyfill` | 1.70.2 | MIT OR Apache-2.0 |
| `opaque-debug` | 0.3.1 | MIT OR Apache-2.0 |
| `open` | 5.4.5 | MIT |
| `password-hash` | 0.5.0 | MIT OR Apache-2.0 |
| `percent-encoding` | 2.3.2 | MIT OR Apache-2.0 |
| `pin-project-lite` | 0.2.19 | Apache-2.0 OR MIT |
| `pkcs8` | 0.10.2 | Apache-2.0 OR MIT |
| `pkg-config` | 0.3.34 | MIT OR Apache-2.0 |
| `poly1305` | 0.8.0 | Apache-2.0 OR MIT |
| `proc-macro2` | 1.0.113 | MIT OR Apache-2.0 |
| `quote` | 1.0.47 | MIT OR Apache-2.0 |
| `r-efi` | 7.2.0 | MIT OR Apache-2.0 OR LGPL-2.1-or-later |
| `rand_core` | 0.6.4 | MIT OR Apache-2.0 |
| `rusqlite` | 0.32.1 | MIT |
| `rustc_version` | 0.4.1 | MIT OR Apache-2.0 |
| `rustix` | 1.1.7 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT |
| `rustversion` | 1.0.23 | MIT OR Apache-2.0 |
| `semver` | 1.0.28 | MIT OR Apache-2.0 |
| `serde` | 1.0.230 | MIT OR Apache-2.0 |
| `serde_core` | 1.0.230 | MIT OR Apache-2.0 |
| `serde_derive` | 1.0.230 | MIT OR Apache-2.0 |
| `serde_json` | 1.0.157 | MIT OR Apache-2.0 |
| `sha2` | 0.10.9 | MIT OR Apache-2.0 |
| `shlex` | 2.0.1 | MIT OR Apache-2.0 |
| `signature` | 2.2.0 | Apache-2.0 OR MIT |
| `slab` | 0.4.12 | MIT |
| `smallvec` | 1.16.7 | MIT OR Apache-2.0 |
| `spki` | 0.7.3 | Apache-2.0 OR MIT |
| `strsim` | 0.11.1 | MIT |
| `subtle` | 2.6.1 | BSD-3-Clause |
| `syn` | 2.0.119 | MIT OR Apache-2.0 |
| `syn` | 3.0.12 | MIT OR Apache-2.0 |
| `tempfile` | 3.27.0 | MIT OR Apache-2.0 |
| `thiserror` | 2.0.27 | MIT OR Apache-2.0 |
| `thiserror-impl` | 2.0.27 | MIT OR Apache-2.0 |
| `tiny_http` | 0.12.2 | MIT OR Apache-2.0 |
| `tokio` | 1.55.1 | MIT |
| `typenum` | 1.20.1 | MIT OR Apache-2.0 |
| `unicode-ident` | 1.0.27 | (MIT OR Apache-2.0) AND Unicode-3.0 |
| `universal-hash` | 0.5.1 | MIT OR Apache-2.0 |
| `utf8parse` | 0.2.2 | Apache-2.0 OR MIT |
| `uuid` | 1.30.0 | Apache-2.0 OR MIT |
| `vcpkg` | 0.2.15 | MIT/Apache-2.0 |
| `version_check` | 0.9.5 | MIT/Apache-2.0 |
| `wasi` | 0.11.1+wasi-snapshot-preview1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT |
| `wasm-bindgen` | 0.2.131 | MIT OR Apache-2.0 |
| `wasm-bindgen-macro` | 0.2.131 | MIT OR Apache-2.0 |
| `wasm-bindgen-macro-support` | 0.2.131 | MIT OR Apache-2.0 |
| `wasm-bindgen-shared` | 0.2.131 | MIT OR Apache-2.0 |
| `windows-core` | 0.62.2 | MIT OR Apache-2.0 |
| `windows-implement` | 0.60.2 | MIT OR Apache-2.0 |
| `windows-interface` | 0.59.3 | MIT OR Apache-2.0 |
| `windows-link` | 0.101.0 | MIT OR Apache-2.0 |
| `windows-link` | 0.2.1 | MIT OR Apache-2.0 |
| `windows-result` | 0.4.1 | MIT OR Apache-2.0 |
| `windows-strings` | 0.5.1 | MIT OR Apache-2.0 |
| `windows-sys` | 0.101.0 | MIT OR Apache-2.0 |
| `windows-sys` | 0.61.2 | MIT OR Apache-2.0 |
| `zerocopy` | 0.8.66 | BSD-2-Clause OR Apache-2.0 OR MIT |
| `zerocopy-derive` | 0.8.66 | BSD-2-Clause OR Apache-2.0 OR MIT |
| `zeroize` | 1.9.2 | Apache-2.0 OR MIT |
| `zeroize_derive` | 1.5.0 | Apache-2.0 OR MIT |
| `zmij` | 1.0.23 | MIT |

## Textos de licença

Os textos completos das licenças MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, Unlicense e
Unicode-3.0 estão disponíveis nos respectivos pacotes no registro crates.io e nos
repositórios de origem. Para redistribuição, preserve os avisos de copyright e licença
exigidos por cada licença (MIT/BSD exigem o texto do aviso; Apache-2.0 exige o texto da
licença e avisos de alterações, se houver).

Contato: jonathandebritolabs@gmail.com
