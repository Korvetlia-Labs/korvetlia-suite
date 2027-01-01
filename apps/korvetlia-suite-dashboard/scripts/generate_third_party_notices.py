#!/usr/bin/env python3
"""Gera THIRD_PARTY_NOTICES.md a partir dos Cargo.lock/metadata e package.json.

Uso (na raiz de apps/korvetlia-suite-dashboard):
  python3 scripts/generate_third_party_notices.py
"""
from __future__ import annotations

import json
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cargo_packages(manifest: Path) -> dict[tuple[str, str], dict]:
    out = subprocess.check_output(
        ["cargo", "metadata", "--locked", "--format-version", "1", "--manifest-path", str(manifest)],
        cwd=ROOT,
    )
    meta = json.loads(out)
    pkgs: dict[tuple[str, str], dict] = {}
    for p in meta["packages"]:
        if p.get("source") is None:
            continue
        pkgs[(p["name"], p["version"])] = {
            "license": p.get("license") or "UNKNOWN",
        }
    return pkgs


def main() -> int:
    core = cargo_packages(ROOT / "src-tauri" / "Cargo.toml")
    desktop = cargo_packages(ROOT / "desktop" / "src-tauri" / "Cargo.toml")
    merged: dict[tuple[str, str], dict] = {}
    for key, meta in core.items():
        merged[key] = {"license": meta["license"], "where": "núcleo"}
    for key, meta in desktop.items():
        if key in merged:
            merged[key]["where"] = "núcleo + shell desktop/Tauri"
        else:
            merged[key] = {"license": meta["license"], "where": "shell desktop/Tauri/mobile"}

    dist = Counter(v["license"] for v in merged.values())
    pkg_json = json.loads((ROOT / "frontend" / "package.json").read_text(encoding="utf-8"))
    deps = pkg_json.get("dependencies", {})
    dev = pkg_json.get("devDependencies", {})
    # Versões resolvidas instaladas (quando node_modules existe); fallback para a faixa declarada.
    def resolved(name: str, fallback: str) -> str:
        p = ROOT / "frontend" / "node_modules" / name / "package.json"
        if p.is_file():
            try:
                return json.loads(p.read_text(encoding="utf-8")).get("version", fallback)
            except Exception:
                pass
        return fallback

    lines: list[str] = []
    lines += [
        "# THIRD PARTY NOTICES — Korvetlia Suite Dashboard",
        "",
        "Este arquivo lista as bibliotecas de terceiros utilizadas pelo aplicativo **Korvetlia Suite Dashboard 0.6.0** (núcleo Rust, shell Tauri 2 desktop/mobile e UI web local). O aplicativo em si é proprietário (ver `LICENSE-PROPRIETARIA.md` e `EULA.md` na raiz do repositório Korvetlia Suite). As licenças abaixo são as declaradas pelos próprios pacotes em `src-tauri/Cargo.lock`, `desktop/src-tauri/Cargo.lock`, `frontend/pnpm-lock.yaml` e nos arquivos Gradle do projeto Android.",
        "",
        f"## 1. Rust — núcleo + shell Tauri 2 ({len(merged)} crates únicos de terceiros)",
        "",
        f"- Núcleo (`src-tauri/Cargo.lock`): **{len(core)}** crates de terceiros.",
        f"- Shell desktop/mobile (`desktop/src-tauri/Cargo.lock`, inclui Tauri 2, plugins dialog/fs e o núcleo): **{len(desktop)}** crates de terceiros.",
        f"- União única por nome+versão: **{len(merged)}** crates.",
        "",
        "Licenças declaradas: todas as dependências são de licenças permissivas ou fracamente copyleft (MPL-2.0, arquivos não modificados de dependências do ecossistema Tauri), sem GPL/AGPL como licença única. `r-efi` declara alternativa LGPL-2.1-or-later; `cssparser`, `cssparser-macros`, `dtoa-short`, `option-ext` e `selectors` declaram MPL-2.0 (usados sem modificação; código-fonte disponível nos respectivos pacotes do crates.io).",
        "",
        "Dependências diretas do núcleo: `tiny_http`, `serde`, `serde_json`, `rusqlite` (SQLite embutido via `libsqlite3-sys`), `sha2`, `hex`, `chrono`, `zip`, `ed25519-dalek`, `base64`, `calamine` (feature `dates`), `include_dir`, `ureq` (TLS rustls), `getrandom`, `argon2`, `chacha20poly1305` (criptografia autenticada de backups); desenvolvimento: `tempfile`.",
        "",
        "Dependências diretas do shell: `tauri` 2, `tauri-plugin-dialog` 2, `tauri-plugin-fs` 2, `serde`, `serde_json`, `tauri-build`; o núcleo Rust acima.",
        "",
        "Distribuição por licença declarada (crates únicos):",
        "",
    ]
    for lic, count in dist.most_common():
        lines.append(f"- {count} crate(s) — {lic}")
    lines += [
        "",
        "| Crate | Versão | Licença declarada | Onde |",
        "|---|---|---|---|",
    ]
    for (name, version) in sorted(merged, key=lambda k: (k[0].lower(), k[0], k[1])):
        v = merged[(name, version)]
        lines.append(f"| {name} | {version} | {v['license']} | {v['where']} |")

    lines += [
        "",
        "## 2. Frontend (`frontend/package.json` + `frontend/pnpm-lock.yaml`)",
        "",
        "| Pacote | Versão resolvida/faixa | Licença | Uso |",
        "|---|---|---|---|",
    ]
    lic_map = {
        "react": "MIT", "react-dom": "MIT", "react-router-dom": "MIT", "@tanstack/react-query": "MIT",
        "zustand": "MIT", "echarts": "Apache-2.0", "lucide-react": "ISC",
        "@tauri-apps/api": "MIT OR Apache-2.0", "@tauri-apps/plugin-dialog": "MIT OR Apache-2.0",
        "@tauri-apps/plugin-fs": "MIT OR Apache-2.0", "vite": "MIT", "@vitejs/plugin-react": "MIT",
        "typescript": "Apache-2.0", "@types/react": "MIT", "@types/react-dom": "MIT",
    }
    use_map = {
        "react": "UI", "react-dom": "UI", "react-router-dom": "Rotas SPA",
        "@tanstack/react-query": "Cache/dados", "zustand": "Estado de UI", "echarts": "Gráficos",
        "lucide-react": "Ícones", "@tauri-apps/api": "API/IPC Tauri", "@tauri-apps/plugin-dialog": "Diálogo nativo de arquivos (desktop/mobile)",
        "@tauri-apps/plugin-fs": "Leitura/escrita de arquivos via seletor nativo (desktop/mobile)",
        "vite": "Build (dev)", "@vitejs/plugin-react": "Build (dev)", "typescript": "Tipagem/build (dev)",
        "@types/react": "Tipos (dev)", "@types/react-dom": "Tipos (dev)",
    }
    for name, rng in list(deps.items()) + list(dev.items()):
        ver = resolved(name, rng)
        lines.append(f"| {name} | {ver} | {lic_map.get(name, 'ver package.json')} | {use_map.get(name, '')} |")
    lines += [
        "",
        "Dependências transitivas do frontend incluem `zrender` (BSD-3-Clause), `tslib` (0BSD), `scheduler` (MIT), `rollup` (MIT), `esbuild` (MIT), `postcss` (MIT), `nanoid` (MIT), `source-map-js` (BSD-3-Clause), `caniuse-lite` (CC-BY-4.0, dev), `baseline-browser-mapping` (Apache-2.0, dev), `@babel/*` (MIT, dev). A lista completa e as versões exatas estão em `frontend/pnpm-lock.yaml`.",
        "",
        "## 3. Android (Gradle — `desktop/src-tauri/gen/android/app/build.gradle.kts`)",
        "",
        "| Dependência | Versão | Licença | Uso |",
        "|---|---|---|---|",
        "| `androidx.webkit:webkit` | 1.14.0 | Apache-2.0 | WebView compat |",
        "| `androidx.appcompat:appcompat` | 1.7.1 | Apache-2.0 | Compatibilidade de Activities/temas |",
        "| `androidx.activity:activity-ktx` | 1.10.1 | Apache-2.0 | Activity/edge-to-edge |",
        "| `com.google.android.material:material` | 1.12.0 | Apache-2.0 | Tema Material |",
        "| `androidx.lifecycle:lifecycle-process` | 2.10.0 | Apache-2.0 | Ciclo de vida |",
        "| `junit:junit` (test) | 4.13.2 | EPL-1.0 | Testes (nenhum teste Android instrumentado próprio ainda) |",
        "| `androidx.test.ext:junit` / `androidx.test.espresso:espresso-core` (androidTest) | 1.1.4 / 3.5.0 | Apache-2.0 | Testes instrumentados (dependências declaradas pelo template Tauri) |",
        "",
        "O Gradle também baixa o Android Gradle Plugin (Apache-2.0), Kotlin Gradle Plugin (Apache-2.0), Gradle (Apache-2.0) e as bibliotecas Rust do `Cargo.lock` do shell; os crates Rust usados no `.so` Android estão na tabela da seção 1.",
        "",
        "## 4. iOS/iPadOS",
        "",
        "O projeto iOS (gerado por `tauri ios init` no runner macOS) usa o crate Rust do shell (seção 1) e apenas frameworks do sistema Apple (UIKit/WebKit/Foundation). Não há dependência de terceiros via CocoaPods/SPM adicionada por este projeto; o plugin dialog/fs e o Tauri iOS fazem parte dos crates listados.",
        "",
        "## 5. Ativos de marca",
        "",
        "Os logotipos em `frontend/src/assets/` e `desktop/src-tauri/icons/` são marca própria da Korvetlia e não são de terceiros.",
        "",
        "## 6. Observações",
        "",
        "- Nenhuma biblioteca de terceiros foi modificada.",
        "- Nenhum código do License Manager (repositório privado) é usado ou copiado; a verificação KVS2/KVR/KVA/KRL usa apenas chaves públicas Ed25519 embutidas (`shared/dashboard/kva-keyring.json` 0.6.0: `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED histórica, `key_0d4fd685edbeda4f` RETIRED histórica). O legado `uol-agent`/KVS1 não ativa a versão 0.6.0.",
        "- O texto completo das licenças de cada crate/pacote pode ser obtido nos respectivos tarballs registrados nos lockfiles (`cargo vendor` sob demanda / `pnpm licenses list`).",
        "- Este arquivo é gerado por `scripts/generate_third_party_notices.py`; reexecute-o após mudanças em dependências.",
        "",
    ]
    out = ROOT / "THIRD_PARTY_NOTICES.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"gerado {out} ({len(merged)} crates Rust únicos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
