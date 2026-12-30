# INVENTÁRIO DE TERCEIROS, LICENÇAS E SBOM CONSOLIDADO — KORVETLIA SUITE

**Estado do documento:** inventário técnico atualizado (não é parecer jurídico) · **Data:** 30/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

Este documento consolida os componentes de terceiros dos três repositórios oficiais. Licenças de terceiros aplicam-se **apenas** aos respectivos componentes, não ao Korvetlia Suite.

## 1. Resumo por repositório

| Repositório | Visibilidade | Linguagem/stack | Componentes de terceiros distribuídos/embarcados | Observação |
|---|---|---|---|---|
| `korvetlia-suite` (produto) | Público | Python (gerador/CLI), XLSX/ODS, Rust/React (Dashboard 0.4.0) | openpyxl 3.1.5 (MIT), et_xmlfile 2.0.0 (MIT) no gerador/CLI; Dashboard 0.4.0: 479 crates Rust únicos de terceiros no núcleo + shell Tauri/plugins (inclui MPL-2.0 não modificados de cssparser/selectors etc., `r-efi` com alternativa LGPL-2.1-or-later; sem GPL/AGPL como licença única), dependências npm (React, React Router, TanStack Query, Zustand, ECharts, Lucide, @tauri-apps/api, plugins dialog/fs, Vite/TypeScript) e dependências Android Gradle (AndroidX/Material Apache-2.0) | Fontes: `01_PRODUCAO/KORVETLIA_SUITE/generators/_vendor/licenses/`, `apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md`, `docs/desktop-mobile/THIRD_PARTY_NOTICES.md` |
| `korvetlia-suite-license-manager` | Privado | Rust workspace (SQLite via rusqlite bundled, Ed25519, Argon2id, ChaCha20-Poly1305, tiny_http etc.) | 135 pacotes externos no grafo completo (`cargo metadata --all-features`); todas licenças permissivas (MIT, Apache-2.0, BSD-2/3, Unlicense/MIT, Unicode-3.0, Apache-2.0 WITH LLVM-exception) | Fonte: `THIRD_PARTY_NOTICES.md` do próprio repositório privado; sem GPL/AGPL/LGPL-only/MPL/SSPL |
| `korvetlia-suite-website` | Público | HTML/CSS/JS estáticos (vanilla) | Nenhuma biblioteca/fonte/CDN de terceiros em runtime; logotipos, textos e capturas são ativos próprios do projeto | Validado por `scripts/check_site.py` |

## 2. Produto — componentes e licenças

| Componente | Versão | Licença | Onde | Aviso preservado |
|---|---|---|---|---|
| openpyxl | 3.1.5 | MIT | `01_PRODUCAO/KORVETLIA_SUITE/generators/_vendor/openpyxl/` (vendorizado; também no pacote v1.0.0) | `_vendor/licenses/openpyxl-LICENCE.rst` |
| et_xmlfile | 2.0.0 | MIT | `_vendor/et_xmlfile/` | `_vendor/licenses/et_xmlfile-LICENCE.rst` / `.python` |

**Ferramentas de build/teste não redistribuídas:** Python 3 (PSF License), LibreOffice Calc (MPL-2.0/LGPL, obtido pelo usuário), Rust/Cargo (MIT/Apache-2.0), Node.js/pnpm/Vite/React (MIT e licenças permissivas — usados no build do Dashboard, não embarcados como código-fonte de terceiros no produto além dos avisos exigidos no bundle).

**Ativos originais:** logotipos, símbolos, identidade visual, textos e documentação são de titularidade declarada Korvetlia (confirmar titularidade formal — ver pendências).

## 3. Dashboard 0.4.0 — consolidado

O aplicativo **Korvetlia Suite Dashboard** (`apps/korvetlia-suite-dashboard/`, fundação 0.1.0) mantém:

- `apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md` — lista completa/versionada de crates Rust (`src-tauri/Cargo.lock`) e pacotes npm do frontend (`frontend/pnpm-lock.yaml`), com licenças e avisos.
- `docs/desktop-mobile/THIRD_PARTY_NOTICES.md` — resumo por dependência direta.

**Resumo (30/12/2026):** **479 crates Rust únicos de terceiros** na união `src-tauri/Cargo.lock` + `desktop/src-tauri/Cargo.lock` (núcleo com `ureq`/rustls + shell Tauri 2.13/plugins dialog/fs; distribuição: 214 MIT OR Apache-2.0, 108 MIT, 53 Apache-2.0 OR MIT, 18 Unicode-3.0, 16 Zlib OR Apache-2.0 OR MIT, 15 MIT/Apache-2.0, 5 BSD-3-Clause, 5 MPL-2.0 não modificados, `r-efi` e mais 1 crate tri-licenciado com alternativa LGPL-2.1-or-later; **nenhum GPL/AGPL como licença única**), dependências npm permissivas (React 18 MIT, React Router MIT, TanStack Query MIT, Zustand MIT, ECharts Apache-2.0, Lucide ISC, `@tauri-apps/api`/plugin-dialog/plugin-fs MIT OR Apache-2.0, Vite MIT, TypeScript Apache-2.0) e AndroidX/Material (Apache-2.0, `junit` EPL-1.0 apenas em testes). Tabela completa gerada por `apps/korvetlia-suite-dashboard/scripts/generate_third_party_notices.py` em `apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md`; lockfiles versionados; `node_modules` e `target` não versionados; nenhum recurso/CDN externo em runtime.

## 4. Website — verificação

- Sem bibliotecas JS/CSS de terceiros, sem CDN, sem fontes externas, sem capturas/ícones de terceiros.
- Sete capturas reais do workbook e do License Manager (dados fictícios/demonstração).
- Fonte de verdade: `scripts/check_site.py` no repositório do site.

## 5. Regras de conformidade

1. Toda nova dependência passa por revisão de licença antes da inclusão.
2. Proibido incorporar código GPL/AGPL incompatível com software proprietário.
3. Preservar avisos de copyright/licença em todos os componentes de terceiros.
4. Manter SBOM/lista atualizada a cada release e antes de tornar repositório público.
5. Chaves/segredos nunca entram em SBOM, repositório ou documentação pública.

## 6. Pendências

- Revisar o SBOM do Dashboard a cada nova versão/dependência; regenerar com `scripts/generate_third_party_notices.py` (479 crates na união atual; rusqlite 0.44/libsqlite3-sys 0.41, zip 9.10.1, argon2, chacha20poly1305).
- Confirmar titularidade/autoria de ativos visuais e textos.
- Revisar licenças em eventual distribuição de binários assinados (notices embarcados nos instaladores/pacotes).

*Inventário técnico interno; não é parecer jurídico.*
