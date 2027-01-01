# THIRD PARTY NOTICES — Korvetlia Suite Dashboard

Este arquivo lista as bibliotecas de terceiros utilizadas pelo aplicativo **Korvetlia Suite Dashboard 0.6.0** (núcleo Rust, shell Tauri 2 desktop/mobile e UI web local). O aplicativo em si é proprietário (ver `LICENSE-PROPRIETARIA.md` e `EULA.md` na raiz do repositório Korvetlia Suite). As licenças abaixo são as declaradas pelos próprios pacotes em `src-tauri/Cargo.lock`, `desktop/src-tauri/Cargo.lock`, `frontend/pnpm-lock.yaml` e nos arquivos Gradle do projeto Android.

## 1. Rust — núcleo + shell Tauri 2 (479 crates únicos de terceiros)

- Núcleo (`src-tauri/Cargo.lock`): **190** crates de terceiros.
- Shell desktop/mobile (`desktop/src-tauri/Cargo.lock`, inclui Tauri 2, plugins dialog/fs e o núcleo): **475** crates de terceiros.
- União única por nome+versão: **479** crates.

Licenças declaradas: todas as dependências são de licenças permissivas ou fracamente copyleft (MPL-2.0, arquivos não modificados de dependências do ecossistema Tauri), sem GPL/AGPL como licença única. `r-efi` declara alternativa LGPL-2.1-or-later; `cssparser`, `cssparser-macros`, `dtoa-short`, `option-ext` e `selectors` declaram MPL-2.0 (usados sem modificação; código-fonte disponível nos respectivos pacotes do crates.io).

Dependências diretas do núcleo: `tiny_http`, `serde`, `serde_json`, `rusqlite` (SQLite embutido via `libsqlite3-sys`), `sha2`, `hex`, `chrono`, `zip`, `ed25519-dalek`, `base64`, `calamine` (feature `dates`), `include_dir`, `ureq` (TLS rustls), `getrandom`, `argon2`, `chacha20poly1305` (criptografia autenticada de backups); desenvolvimento: `tempfile`.

Dependências diretas do shell: `tauri` 2, `tauri-plugin-dialog` 2, `tauri-plugin-fs` 2, `serde`, `serde_json`, `tauri-build`; o núcleo Rust acima.

Distribuição por licença declarada (crates únicos):

- 214 crate(s) — MIT OR Apache-2.0
- 108 crate(s) — MIT
- 53 crate(s) — Apache-2.0 OR MIT
- 18 crate(s) — Unicode-3.0
- 16 crate(s) — Zlib OR Apache-2.0 OR MIT
- 15 crate(s) — MIT/Apache-2.0
- 5 crate(s) — BSD-3-Clause
- 5 crate(s) — Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT
- 5 crate(s) — MPL-2.0
- 4 crate(s) — Unlicense OR MIT
- 3 crate(s) — ISC
- 3 crate(s) — Apache-2.0
- 3 crate(s) — Apache-2.0/MIT
- 2 crate(s) — CC0-1.0 OR MIT-0 OR Apache-2.0
- 2 crate(s) — Zlib
- 2 crate(s) — MIT OR Apache-2.0 OR LGPL-2.1-or-later
- 2 crate(s) — CDLA-Permissive-2.0
- 2 crate(s) — MIT OR Zlib OR Apache-2.0
- 2 crate(s) — BSD-3-Clause OR MIT OR Apache-2.0
- 2 crate(s) — MIT OR Apache-2.0 OR Zlib
- 2 crate(s) — Unlicense/MIT
- 1 crate(s) — (Apache-2.0 OR MIT) AND BSD-3-Clause
- 1 crate(s) — MIT OR Apache-2.0 OR BSD-1-Clause
- 1 crate(s) — Apache-2.0 / MIT
- 1 crate(s) — Apache-2.0 AND ISC
- 1 crate(s) — Apache-2.0 OR ISC OR MIT
- 1 crate(s) — (MIT OR Apache-2.0) AND Unicode-3.0
- 1 crate(s) — 0BSD OR MIT OR Apache-2.0
- 1 crate(s) — BSD-3-Clause AND MIT
- 1 crate(s) — BSD-3-Clause/MIT
- 1 crate(s) — Apache-2.0 AND MIT
- 1 crate(s) — Apache-2.0 WITH LLVM-exception

| Crate | Versão | Licença declarada | Onde |
|---|---|---|---|
| adler2 | 2.0.1 | 0BSD OR MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| adler32furious | 0.1.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| aead | 0.5.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| aho-corasick | 1.1.5 | Unlicense OR MIT | shell desktop/Tauri/mobile |
| alloc-no-stdlib | 3.0.0 | BSD-3-Clause | shell desktop/Tauri/mobile |
| alloc-stdlib | 0.3.0 | BSD-3-Clause | shell desktop/Tauri/mobile |
| android_system_properties | 0.1.7 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| anyhow | 1.0.105 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| argon2 | 0.5.3 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| ascii | 1.1.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| async-channel | 2.5.0 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| atk | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| atk-sys | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| atoi_simd | 0.18.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| atomic-waker | 1.1.2 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| autocfg | 1.5.2 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| base64 | 0.21.7 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| base64 | 0.22.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| base64 | 0.23.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| base64ct | 1.8.3 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| bit-set | 0.11.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| bit-vec | 0.10.2 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| bitflags | 2.13.3 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| blake2 | 0.10.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| block-buffer | 0.10.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| block-buffer | 0.12.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| block2 | 0.6.2 | MIT | shell desktop/Tauri/mobile |
| brotli | 9.1.6 | BSD-3-Clause AND MIT | shell desktop/Tauri/mobile |
| brotli-decompressor | 6.4.2 | BSD-3-Clause/MIT | shell desktop/Tauri/mobile |
| bumpalo | 3.20.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| byteorder | 1.5.1 | Unlicense OR MIT | núcleo + shell desktop/Tauri |
| bytes | 1.12.2 | MIT | shell desktop/Tauri/mobile |
| cairo-rs | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| cairo-sys-rs | 0.22.9 | MIT | shell desktop/Tauri/mobile |
| calamine | 0.41.0 | MIT | núcleo + shell desktop/Tauri |
| camino | 1.2.6 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| cargo-platform | 0.3.5 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| cargo_metadata | 0.23.1 | MIT | shell desktop/Tauri/mobile |
| cargo_toml | 1.0.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| cc | 1.16.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| cesu8 | 1.1.0 | Apache-2.0/MIT | shell desktop/Tauri/mobile |
| cfb | 0.14.0 | MIT | shell desktop/Tauri/mobile |
| cfb | 0.17.0 | MIT | núcleo + shell desktop/Tauri |
| cfg-expr | 0.20.11 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| cfg-if | 1.0.5 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| cfg_aliases | 0.2.2 | MIT | núcleo + shell desktop/Tauri |
| chacha20 | 0.9.1 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| chacha20poly1305 | 0.10.1 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| chrono | 0.4.46 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| chunked_transfer | 1.6.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| cipher | 0.4.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| codepage | 0.1.3 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| combine | 4.6.10 | MIT | shell desktop/Tauri/mobile |
| concurrent-queue | 2.5.0 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| const-oid | 0.10.3 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| const-oid | 0.9.6 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| constant_time_eq | 0.6.2 | CC0-1.0 OR MIT-0 OR Apache-2.0 | núcleo + shell desktop/Tauri |
| cookie | 0.18.4 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| core-foundation | 0.10.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| core-foundation-sys | 0.8.7 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| core-graphics | 0.25.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| core-graphics-types | 0.2.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| core_detect | 1.0.0 | MIT/Apache-2.0 | núcleo + shell desktop/Tauri |
| cpufeatures | 0.2.17 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| cpufeatures | 0.3.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| crc32fast | 1.5.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| crossbeam-channel | 0.5.17 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| crossbeam-utils | 0.8.23 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| crypto-common | 0.1.7 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| crypto-common | 0.2.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| cssparser | 0.38.0 | MPL-2.0 | shell desktop/Tauri/mobile |
| cssparser-macros | 0.7.1 | MPL-2.0 | shell desktop/Tauri/mobile |
| ctor | 1.0.15 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| curve25519-dalek | 4.1.4 | BSD-3-Clause | núcleo + shell desktop/Tauri |
| curve25519-dalek-derive | 0.1.1 | MIT/Apache-2.0 | núcleo + shell desktop/Tauri |
| darling | 0.24.1 | MIT | shell desktop/Tauri/mobile |
| darling_core | 0.24.1 | MIT | shell desktop/Tauri/mobile |
| darling_macro | 0.24.1 | MIT | shell desktop/Tauri/mobile |
| dbus | 0.9.12 | Apache-2.0/MIT | shell desktop/Tauri/mobile |
| debug_unsafe | 0.1.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| der | 0.7.10 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| deranged | 0.5.9 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| derive_more | 2.1.1 | MIT | shell desktop/Tauri/mobile |
| derive_more-impl | 2.1.1 | MIT | shell desktop/Tauri/mobile |
| digest | 0.10.7 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| digest | 0.11.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| dirs | 7.0.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| dirs-sys | 0.5.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| dispatch2 | 0.3.1 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| displaydoc | 0.2.7 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| dlopen2 | 0.8.2 | MIT | shell desktop/Tauri/mobile |
| dlopen2_derive | 0.4.3 | MIT | shell desktop/Tauri/mobile |
| dom_query | 0.30.1 | MIT | shell desktop/Tauri/mobile |
| dpi | 0.1.2 | Apache-2.0 AND MIT | shell desktop/Tauri/mobile |
| dtoa | 1.0.11 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| dtoa-short | 0.3.5 | MPL-2.0 | shell desktop/Tauri/mobile |
| dunce | 1.0.5 | CC0-1.0 OR MIT-0 OR Apache-2.0 | shell desktop/Tauri/mobile |
| dyn-clone | 1.0.20 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| ed25519 | 2.2.3 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| ed25519-dalek | 2.2.0 | BSD-3-Clause | núcleo + shell desktop/Tauri |
| embed-resource | 3.0.12 | MIT | shell desktop/Tauri/mobile |
| embed_plist | 1.2.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| encoding_rs | 0.8.44 | (Apache-2.0 OR MIT) AND BSD-3-Clause | núcleo + shell desktop/Tauri |
| equivalent | 1.0.3 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| erased-serde | 0.4.12 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| errno | 0.3.15 | MIT OR Apache-2.0 | núcleo |
| event-listener | 5.4.2 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| event-listener-strategy | 0.5.4 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| fallible-iterator | 0.3.0 | MIT/Apache-2.0 | núcleo + shell desktop/Tauri |
| fallible-streaming-iterator | 0.1.9 | MIT/Apache-2.0 | núcleo + shell desktop/Tauri |
| fast-float2 | 0.2.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| fastrand | 2.5.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| fdeflate | 0.3.7 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| fiat-crypto | 0.2.9 | MIT OR Apache-2.0 OR BSD-1-Clause | núcleo + shell desktop/Tauri |
| field-offset | 0.3.8 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| find-msvc-tools | 0.1.18 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| flate2 | 1.2.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| fnv | 1.0.7 | Apache-2.0 / MIT | núcleo + shell desktop/Tauri |
| foldhash | 0.2.0 | Zlib | núcleo + shell desktop/Tauri |
| foreign-types | 0.5.0 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| foreign-types-macros | 0.2.4 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| foreign-types-shared | 0.3.1 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| form_urlencoded | 1.2.3 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| futures-channel | 0.3.34 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| futures-core | 0.3.34 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| futures-executor | 0.3.34 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| futures-io | 0.3.34 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| futures-macro | 0.3.34 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| futures-sink | 0.3.34 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| futures-task | 0.3.34 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| futures-util | 0.3.34 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| gdk | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| gdk-pixbuf | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| gdk-pixbuf-sys | 0.22.9 | MIT | shell desktop/Tauri/mobile |
| gdk-sys | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| gdkwayland-sys | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| gdkx11 | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| gdkx11-sys | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| generic-array | 0.14.7 | MIT | núcleo + shell desktop/Tauri |
| getrandom | 0.2.17 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| getrandom | 0.3.4 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| getrandom | 0.4.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| gio | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| gio-sys | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| glib | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| glib-macros | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| glib-sys | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| glob | 0.3.4 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| gobject-sys | 0.22.9 | MIT | shell desktop/Tauri/mobile |
| gtk | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| gtk-sys | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| gtk3-macros | 0.19.0 | MIT | shell desktop/Tauri/mobile |
| hashbrown | 0.12.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| hashbrown | 0.17.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| hashlink | 0.12.3 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| heck | 0.5.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| hex | 0.4.3 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| html5ever | 0.40.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| http | 1.6.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| http-body | 1.1.0 | MIT | shell desktop/Tauri/mobile |
| http-body-util | 0.1.5 | MIT | shell desktop/Tauri/mobile |
| httparse | 1.10.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| httpdate | 1.0.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| hybrid-array | 0.4.16 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| hyper | 1.13.1 | MIT | shell desktop/Tauri/mobile |
| hyper-util | 0.1.23 | MIT | shell desktop/Tauri/mobile |
| iana-time-zone | 0.1.65 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| iana-time-zone-haiku | 0.1.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| ico | 0.6.0 | MIT | shell desktop/Tauri/mobile |
| icu_collections | 2.4.0 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| icu_locale_core | 2.4.0 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| icu_normalizer | 2.4.0 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| icu_normalizer_data | 2.4.0 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| icu_properties | 2.4.0 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| icu_properties_data | 2.4.0 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| icu_provider | 2.4.0 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| ident_case | 1.0.1 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| idna | 1.1.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| idna_adapter | 1.2.2 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| include_dir | 0.7.4 | MIT | núcleo + shell desktop/Tauri |
| include_dir_macros | 0.7.4 | MIT | núcleo + shell desktop/Tauri |
| indexmap | 1.9.3 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| indexmap | 2.15.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| infer | 0.22.0 | MIT | shell desktop/Tauri/mobile |
| inout | 0.1.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| ipnet | 2.12.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| itoa | 1.0.19 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| javascriptcore-rs | 2.1.0 | MIT | shell desktop/Tauri/mobile |
| javascriptcore-rs-sys | 2.1.0 | MIT | shell desktop/Tauri/mobile |
| jni | 0.21.1 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| jni-sys | 0.3.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| jni-sys | 0.4.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| jni-sys-macros | 0.4.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| js-sys | 0.3.108 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| json-patch | 5.0.0 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| jsonptr | 0.8.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| keyboard-types | 0.8.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| libappindicator | 0.10.0 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| libappindicator-sys | 0.10.0 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| libc | 0.2.192 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| libdbus-sys | 0.2.7 | Apache-2.0/MIT | shell desktop/Tauri/mobile |
| libloading | 0.9.1 | ISC | shell desktop/Tauri/mobile |
| libredox | 0.1.25 | MIT | shell desktop/Tauri/mobile |
| libsqlite3-sys | 0.41.0 | MIT | núcleo + shell desktop/Tauri |
| link-section | 0.19.5 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| linux-raw-sys | 0.12.1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | núcleo |
| litemap | 0.8.3 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| lock_api | 0.4.14 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| log | 0.4.35 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| markup5ever | 0.40.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| memchr | 2.8.4 | Unlicense OR MIT | núcleo + shell desktop/Tauri |
| memoffset | 0.9.1 | MIT | shell desktop/Tauri/mobile |
| mime | 0.3.18 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| miniz_oxide | 0.8.9 | MIT OR Zlib OR Apache-2.0 | shell desktop/Tauri/mobile |
| miniz_oxide | 0.9.1 | MIT OR Zlib OR Apache-2.0 | shell desktop/Tauri/mobile |
| mio | 1.2.6 | MIT | shell desktop/Tauri/mobile |
| muda | 0.22.3 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| multiversion_no_op | 1.0.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| ndk | 0.9.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| ndk-context | 0.1.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| ndk-sys | 0.6.0+11769913 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| new_debug_unreachable | 1.0.6 | MIT | shell desktop/Tauri/mobile |
| nix | 0.32.0 | MIT | núcleo + shell desktop/Tauri |
| num-conv | 0.2.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| num-traits | 0.2.19 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| num_enum | 0.7.7 | BSD-3-Clause OR MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| num_enum_derive | 0.7.7 | BSD-3-Clause OR MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| objc2 | 0.6.5 | MIT | shell desktop/Tauri/mobile |
| objc2-app-kit | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-cloud-kit | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-core-data | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-core-foundation | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-core-graphics | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-core-image | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-core-location | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-core-text | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-encode | 4.1.0 | MIT | shell desktop/Tauri/mobile |
| objc2-exception-helper | 0.1.1 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-foundation | 0.3.2 | MIT | shell desktop/Tauri/mobile |
| objc2-io-surface | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-quartz-core | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-ui-kit | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-uniform-type-identifiers | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-user-notifications | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| objc2-web-kit | 0.3.2 | Zlib OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| once_cell | 1.21.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| opaque-debug | 0.3.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| option-ext | 0.2.0 | MPL-2.0 | shell desktop/Tauri/mobile |
| pango | 0.22.9 | MIT | shell desktop/Tauri/mobile |
| pango-sys | 0.22.11 | MIT | shell desktop/Tauri/mobile |
| parking | 2.2.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| parking_lot | 0.12.5 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| parking_lot_core | 0.9.12 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| password-hash | 0.5.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| percent-encoding | 2.3.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| phf | 0.14.0 | MIT | shell desktop/Tauri/mobile |
| phf_codegen | 0.14.0 | MIT | shell desktop/Tauri/mobile |
| phf_generator | 0.14.0 | MIT | shell desktop/Tauri/mobile |
| phf_macros | 0.14.0 | MIT | shell desktop/Tauri/mobile |
| phf_shared | 0.14.0 | MIT | shell desktop/Tauri/mobile |
| pin-project-lite | 0.2.19 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| pkcs8 | 0.10.2 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| pkg-config | 0.3.34 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| plist | 1.11.1 | MIT | shell desktop/Tauri/mobile |
| png | 0.18.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| poly1305 | 0.8.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| potential_utf | 0.1.6 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| powerfmt | 0.2.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| precomputed-hash | 0.1.1 | MIT | shell desktop/Tauri/mobile |
| proc-macro-crate | 3.5.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| proc-macro2 | 1.0.113 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| quick-xml | 0.42.0 | MIT | núcleo + shell desktop/Tauri |
| quick-xml | 0.43.0 | MIT | shell desktop/Tauri/mobile |
| quote | 1.0.47 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| r-efi | 5.3.0 | MIT OR Apache-2.0 OR LGPL-2.1-or-later | shell desktop/Tauri/mobile |
| r-efi | 7.2.0 | MIT OR Apache-2.0 OR LGPL-2.1-or-later | núcleo + shell desktop/Tauri |
| rand_core | 0.6.4 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| raw-window-handle | 0.6.2 | MIT OR Apache-2.0 OR Zlib | shell desktop/Tauri/mobile |
| redox_syscall | 0.5.18 | MIT | shell desktop/Tauri/mobile |
| redox_users | 0.5.3 | MIT | shell desktop/Tauri/mobile |
| regex | 1.13.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| regex-automata | 0.4.19 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| regex-syntax | 0.8.12 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| reqwest | 0.13.6 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| rfd | 0.18.0 | MIT | shell desktop/Tauri/mobile |
| ring | 0.17.14 | Apache-2.0 AND ISC | núcleo + shell desktop/Tauri |
| rsqlite-vfs | 0.2.0 | MIT | núcleo + shell desktop/Tauri |
| rusqlite | 0.44.0 | MIT | núcleo + shell desktop/Tauri |
| rustc-hash | 2.1.5 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| rustc_version | 0.4.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| rustix | 1.1.7 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | núcleo |
| rustls | 0.23.49 | Apache-2.0 OR ISC OR MIT | núcleo + shell desktop/Tauri |
| rustls-pki-types | 1.16.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| rustls-webpki | 0.103.17 | ISC | núcleo + shell desktop/Tauri |
| rustversion | 1.0.23 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| same-file | 1.0.6 | Unlicense/MIT | shell desktop/Tauri/mobile |
| schemars | 0.8.22 | MIT | shell desktop/Tauri/mobile |
| schemars_derive | 0.8.22 | MIT | shell desktop/Tauri/mobile |
| scopeguard | 1.2.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| selectors | 0.41.0 | MPL-2.0 | shell desktop/Tauri/mobile |
| semver | 1.0.28 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| serde | 1.0.230 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| serde-untagged | 0.1.9 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| serde_core | 1.0.230 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| serde_derive | 1.0.230 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| serde_derive_internals | 0.29.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| serde_json | 1.0.157 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| serde_repr | 0.1.21 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| serde_spanned | 1.1.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| serde_with | 3.25.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| serde_with_macros | 3.25.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| serialize-to-javascript | 0.1.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| serialize-to-javascript-impl | 0.1.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| servo_arc | 0.5.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| sha2 | 0.10.9 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| sha2 | 0.11.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| shlex | 2.0.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| signature | 2.2.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| simd-adler32 | 0.3.10 | MIT | núcleo + shell desktop/Tauri |
| simdutf8 | 0.1.5 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| siphasher | 1.0.6 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| sirocco | 0.4.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| slab | 0.4.12 | MIT | núcleo + shell desktop/Tauri |
| smallvec | 1.16.7 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| socket2 | 0.6.7 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| soup3 | 0.9.0 | MIT | shell desktop/Tauri/mobile |
| soup3-sys | 0.9.0 | MIT | shell desktop/Tauri/mobile |
| spki | 0.7.3 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| sqlite-wasm-rs | 0.7.1 | MIT | núcleo + shell desktop/Tauri |
| stable_deref_trait | 1.2.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| static_vcruntime | 3.0.0 | MIT OR Apache-2.0 OR Zlib | shell desktop/Tauri/mobile |
| string_cache | 0.11.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| string_cache_codegen | 0.11.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| strsim | 0.11.1 | MIT | shell desktop/Tauri/mobile |
| subtle | 2.6.1 | BSD-3-Clause | núcleo + shell desktop/Tauri |
| swift-rs | 1.0.9 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| syn | 2.0.119 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| syn | 3.0.12 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| sync_wrapper | 1.0.3 | Apache-2.0 | shell desktop/Tauri/mobile |
| synstructure | 0.14.0 | MIT | núcleo + shell desktop/Tauri |
| system-deps | 7.0.8 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| system-deps | 9.0.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| tao | 0.38.0 | Apache-2.0 | shell desktop/Tauri/mobile |
| tao-macros | 0.1.4 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| target-lexicon | 0.13.5 | Apache-2.0 WITH LLVM-exception | shell desktop/Tauri/mobile |
| tauri | 2.13.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-build | 2.8.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-codegen | 2.8.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-macros | 2.8.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-plugin | 2.8.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-plugin-dialog | 2.9.0 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-plugin-fs | 2.8.0 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-runtime | 2.13.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-runtime-wry | 2.14.0 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-utils | 2.11.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| tauri-winres | 0.3.7 | MIT | shell desktop/Tauri/mobile |
| tempfile | 3.27.0 | MIT OR Apache-2.0 | núcleo |
| tendril | 0.5.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| thiserror | 1.0.69 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| thiserror | 2.0.27 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| thiserror-impl | 1.0.69 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| thiserror-impl | 2.0.27 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| time | 0.3.55 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| time-core | 0.1.9 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| time-macros | 0.2.32 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| tiny_http | 0.12.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| tinystr | 0.8.5 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| tokio | 1.55.1 | MIT | núcleo + shell desktop/Tauri |
| tokio-util | 0.7.20 | MIT | shell desktop/Tauri/mobile |
| toml | 1.2.3+spec-1.1.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| toml_datetime | 1.1.3+spec-1.1.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| toml_edit | 0.25.22+spec-1.1.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| toml_parser | 1.1.7+spec-1.1.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| toml_writer | 1.2.0+spec-1.1.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| tower | 0.5.3 | MIT | shell desktop/Tauri/mobile |
| tower-http | 0.7.1 | MIT | shell desktop/Tauri/mobile |
| tower-layer | 0.3.3 | MIT | shell desktop/Tauri/mobile |
| tower-service | 0.3.3 | MIT | shell desktop/Tauri/mobile |
| tracing | 0.1.45 | MIT | shell desktop/Tauri/mobile |
| tracing-core | 0.1.37 | MIT | shell desktop/Tauri/mobile |
| tray-icon | 0.27.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| try-lock | 0.2.5 | MIT | shell desktop/Tauri/mobile |
| typed-path | 0.13.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| typeid | 1.0.3 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| typenum | 1.20.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| unicode-ident | 1.0.27 | (MIT OR Apache-2.0) AND Unicode-3.0 | núcleo + shell desktop/Tauri |
| unicode-segmentation | 1.14.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| universal-hash | 0.5.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| untrusted | 0.9.0 | ISC | núcleo + shell desktop/Tauri |
| ureq | 2.12.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| url | 2.5.9 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| urlpattern | 0.6.0 | MIT | shell desktop/Tauri/mobile |
| utf8_iter | 1.1.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| utf_types | 1.0.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| uuid | 1.30.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| vcpkg | 0.2.15 | MIT/Apache-2.0 | núcleo + shell desktop/Tauri |
| version-compare | 0.2.2 | MIT | shell desktop/Tauri/mobile |
| version_check | 0.9.5 | MIT/Apache-2.0 | núcleo + shell desktop/Tauri |
| vswhom | 0.1.0 | MIT | shell desktop/Tauri/mobile |
| vswhom-sys | 0.1.3 | MIT | shell desktop/Tauri/mobile |
| walkdir | 2.5.1 | Unlicense/MIT | shell desktop/Tauri/mobile |
| want | 0.3.2 | MIT | shell desktop/Tauri/mobile |
| wasi | 0.11.1+wasi-snapshot-preview1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| wasip2 | 1.0.4+wasi-0.2.12 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| wasm-bindgen | 0.2.131 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| wasm-bindgen-futures | 0.4.81 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| wasm-bindgen-macro | 0.2.131 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| wasm-bindgen-macro-support | 0.2.131 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| wasm-bindgen-shared | 0.2.131 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| wasm-streams | 0.5.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| web-sys | 0.3.108 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| web-time | 1.1.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| web_atoms | 0.3.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| webkit2gtk | 3.1.0 | MIT | shell desktop/Tauri/mobile |
| webkit2gtk-sys | 3.1.0 | MIT | shell desktop/Tauri/mobile |
| webpki-roots | 0.26.11 | CDLA-Permissive-2.0 | núcleo + shell desktop/Tauri |
| webpki-roots | 1.0.12 | CDLA-Permissive-2.0 | núcleo + shell desktop/Tauri |
| webview2-com | 0.39.1 | MIT | shell desktop/Tauri/mobile |
| webview2-com-macros | 0.8.1 | MIT | shell desktop/Tauri/mobile |
| webview2-com-sys | 0.39.1 | MIT | shell desktop/Tauri/mobile |
| winapi | 0.3.9 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| winapi-i686-pc-windows-gnu | 0.4.0 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| winapi-util | 0.1.11 | Unlicense OR MIT | shell desktop/Tauri/mobile |
| winapi-x86_64-pc-windows-gnu | 0.4.0 | MIT/Apache-2.0 | shell desktop/Tauri/mobile |
| window-vibrancy | 0.8.1 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| windows | 0.62.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows-collections | 0.3.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows-core | 0.62.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-future | 0.3.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows-implement | 0.60.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-interface | 0.59.3 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-link | 0.101.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-link | 0.2.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-numerics | 0.3.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows-result | 0.4.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-strings | 0.5.1 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-sys | 0.101.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-sys | 0.45.0 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows-sys | 0.52.0 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-sys | 0.61.2 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-targets | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows-targets | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows-threading | 0.2.1 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows-version | 0.1.7 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_aarch64_gnullvm | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_aarch64_gnullvm | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows_aarch64_msvc | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_aarch64_msvc | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows_i686_gnu | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_i686_gnu | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows_i686_gnullvm | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows_i686_msvc | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_i686_msvc | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows_x86_64_gnu | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_x86_64_gnu | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows_x86_64_gnullvm | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_x86_64_gnullvm | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| windows_x86_64_msvc | 0.42.2 | MIT OR Apache-2.0 | shell desktop/Tauri/mobile |
| windows_x86_64_msvc | 0.52.6 | MIT OR Apache-2.0 | núcleo + shell desktop/Tauri |
| winnow | 1.0.5 | MIT | shell desktop/Tauri/mobile |
| winreg | 0.56.0 | MIT | shell desktop/Tauri/mobile |
| wit-bindgen | 0.57.1 | Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| writeable | 0.6.4 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| wry | 0.58.2 | Apache-2.0 OR MIT | shell desktop/Tauri/mobile |
| x11 | 2.21.0 | MIT | shell desktop/Tauri/mobile |
| x11-dl | 2.21.0 | MIT | shell desktop/Tauri/mobile |
| yoke | 0.8.4 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| yoke-derive | 0.8.4 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| zerofrom | 0.1.8 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| zerofrom-derive | 0.1.8 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| zeroize | 1.9.2 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| zeroize_derive | 1.5.0 | Apache-2.0 OR MIT | núcleo + shell desktop/Tauri |
| zerotrie | 0.2.5 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| zerovec | 0.11.9 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| zerovec-derive | 0.11.7 | Unicode-3.0 | núcleo + shell desktop/Tauri |
| zip | 9.10.1 | MIT | núcleo + shell desktop/Tauri |
| zlib-rs | 0.6.10 | Zlib | núcleo + shell desktop/Tauri |
| zmij | 1.0.23 | MIT | núcleo + shell desktop/Tauri |
| zopfli | 0.8.4 | Apache-2.0 | núcleo + shell desktop/Tauri |

## 2. Frontend (`frontend/package.json` + `frontend/pnpm-lock.yaml`)

| Pacote | Versão resolvida/faixa | Licença | Uso |
|---|---|---|---|
| @tanstack/react-query | 5.109.0 | MIT | Cache/dados |
| @tauri-apps/api | 2.13.0 | MIT OR Apache-2.0 | API/IPC Tauri |
| @tauri-apps/plugin-dialog | 2.9.0 | MIT OR Apache-2.0 | Diálogo nativo de arquivos (desktop/mobile) |
| @tauri-apps/plugin-fs | 2.8.0 | MIT OR Apache-2.0 | Leitura/escrita de arquivos via seletor nativo (desktop/mobile) |
| echarts | 6.1.0 | Apache-2.0 | Gráficos |
| lucide-react | 0.468.0 | ISC | Ícones |
| react | 18.3.1 | MIT | UI |
| react-dom | 18.3.1 | MIT | UI |
| react-router-dom | 7.18.8 | MIT | Rotas SPA |
| zustand | 5.1.1 | MIT | Estado de UI |
| @types/react | 18.3.33 | MIT | Tipos (dev) |
| @types/react-dom | 18.3.7 | MIT | Tipos (dev) |
| @vitejs/plugin-react | 4.7.0 | MIT | Build (dev) |
| typescript | 5.9.3 | Apache-2.0 | Tipagem/build (dev) |
| vite | 6.4.6 | MIT | Build (dev) |

Dependências transitivas do frontend incluem `zrender` (BSD-3-Clause), `tslib` (0BSD), `scheduler` (MIT), `rollup` (MIT), `esbuild` (MIT), `postcss` (MIT), `nanoid` (MIT), `source-map-js` (BSD-3-Clause), `caniuse-lite` (CC-BY-4.0, dev), `baseline-browser-mapping` (Apache-2.0, dev), `@babel/*` (MIT, dev). A lista completa e as versões exatas estão em `frontend/pnpm-lock.yaml`.

## 3. Android (Gradle — `desktop/src-tauri/gen/android/app/build.gradle.kts`)

| Dependência | Versão | Licença | Uso |
|---|---|---|---|
| `androidx.webkit:webkit` | 1.14.0 | Apache-2.0 | WebView compat |
| `androidx.appcompat:appcompat` | 1.7.1 | Apache-2.0 | Compatibilidade de Activities/temas |
| `androidx.activity:activity-ktx` | 1.10.1 | Apache-2.0 | Activity/edge-to-edge |
| `com.google.android.material:material` | 1.12.0 | Apache-2.0 | Tema Material |
| `androidx.lifecycle:lifecycle-process` | 2.10.0 | Apache-2.0 | Ciclo de vida |
| `junit:junit` (test) | 4.13.2 | EPL-1.0 | Testes (nenhum teste Android instrumentado próprio ainda) |
| `androidx.test.ext:junit` / `androidx.test.espresso:espresso-core` (androidTest) | 1.1.4 / 3.5.0 | Apache-2.0 | Testes instrumentados (dependências declaradas pelo template Tauri) |

O Gradle também baixa o Android Gradle Plugin (Apache-2.0), Kotlin Gradle Plugin (Apache-2.0), Gradle (Apache-2.0) e as bibliotecas Rust do `Cargo.lock` do shell; os crates Rust usados no `.so` Android estão na tabela da seção 1.

## 4. iOS/iPadOS

O projeto iOS (gerado por `tauri ios init` no runner macOS) usa o crate Rust do shell (seção 1) e apenas frameworks do sistema Apple (UIKit/WebKit/Foundation). Não há dependência de terceiros via CocoaPods/SPM adicionada por este projeto; o plugin dialog/fs e o Tauri iOS fazem parte dos crates listados.

## 5. Ativos de marca

Os logotipos em `frontend/src/assets/` e `desktop/src-tauri/icons/` são marca própria da Korvetlia e não são de terceiros.

## 6. Observações

- Nenhuma biblioteca de terceiros foi modificada.
- Nenhum código do License Manager (repositório privado) é usado ou copiado; a verificação KVS2/KVR/KVA/KRL usa apenas chaves públicas Ed25519 embutidas (`shared/dashboard/kva-keyring.json` 0.6.0: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED histórica, `key_0d4fd685edbeda4f` RETIRED histórica). O legado `uol-agent`/KVS1 não ativa a versão 0.6.0.
- O texto completo das licenças de cada crate/pacote pode ser obtido nos respectivos tarballs registrados nos lockfiles (`cargo vendor` sob demanda / `pnpm licenses list`).
- Este arquivo é gerado por `scripts/generate_third_party_notices.py`; reexecute-o após mudanças em dependências.
