# INVENTÁRIO DE TERCEIROS, LICENÇAS E SBOM CONSOLIDADO — KORVETLIA SUITE

**Estado do documento:** RASCUNHO (inventário parcial; atualizar após conclusão do Dashboard) · **Data:** 29/12/2026  
**Produto:** KORVETLIA SUITE · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

Este documento consolida os componentes de terceiros dos três repositórios oficiais. Licenças de terceiros aplicam-se **apenas** aos respectivos componentes, não ao Korvetlia Suite.

## 1. Resumo por repositório

| Repositório | Visibilidade | Linguagem/stack | Componentes de terceiros distribuídos/embarcados | Observação |
|---|---|---|---|---|
| `korvetlia-suite` (produto) | Público | Python (gerador/CLI), XLSX/ODS, Rust/React (Dashboard em desenvolvimento) | openpyxl 3.1.5 (MIT), et_xmlfile 2.0.0 (MIT) no gerador/CLI; dependências do Dashboard a consolidar | Fonte: `01_PRODUCAO/KORVETLIA_SUITE/generators/_vendor/licenses/` |
| `korvetlia-suite-license-manager` | Privado | Rust workspace (SQLite via rusqlite bundled, Ed25519, Argon2id, ChaCha20-Poly1305, tiny_http etc.) | 135 pacotes externos no grafo completo (`cargo metadata --all-features`); todas licenças permissivas (MIT, Apache-2.0, BSD-2/3, Unlicense/MIT, Unicode-3.0, Apache-2.0 WITH LLVM-exception) | Fonte: `THIRD_PARTY_NOTICES.md` do próprio repositório privado; sem GPL/AGPL/LGPL-only/MPL/SSPL |
| `korvetlia-suite-website` | Público | HTML/CSS/JS estáticos (vanilla) | Nenhuma biblioteca/fonte/CDN de terceiros em runtime; logotipos, textos e capturas são ativos próprios do projeto | Validado por `scripts/check_site.py` |

## 2. Produto — componentes e licenças

| Componente | Versão | Licença | Onde | Aviso preservado |
|---|---|---|---|---|
| openpyxl | 3.1.5 | MIT | `01_PRODUCAO/KORVETLIA_SUITE/generators/_vendor/openpyxl/` (vendorizado; também no pacote v1.0.0) | `_vendor/licenses/openpyxl-LICENCE.rst` |
| et_xmlfile | 2.0.0 | MIT | `_vendor/et_xmlfile/` | `_vendor/licenses/et_xmlfile-LICENCE.rst` / `.python` |

**Ferramentas de build/teste não redistribuídas:** Python 3 (PSF License), LibreOffice Calc (MPL-2.0/LGPL, obtido pelo usuário), Rust/Cargo (MIT/Apache-2.0), Node.js/pnpm/Vite/React (MIT e licenças permissivas — usados no build do Dashboard, não embarcados como código-fonte de terceiros no produto além dos avisos exigidos no bundle).

**Ativos originais:** logotipos, símbolos, identidade visual, textos e documentação são de titularidade declarada Korvetlia (confirmar titularidade formal — ver pendências).

## 3. Dashboard — a consolidar

O aplicativo Korvetlia Suite Dashboard (em desenvolvimento no Prompt 2) deve manter `apps/korvetlia-suite-dashboard/THIRD_PARTY_NOTICES.md` com a lista completa de crates Rust (`Cargo.lock`) e pacotes npm do bundle, com licenças e avisos. **Pendente de consolidação aqui após a conclusão do app.**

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

- Consolidar dependências do Dashboard (Rust + npm) após conclusão do Prompt 2.
- Confirmar titularidade/autoria de ativos visuais e textos.
- Revisar licenças em eventual distribuição de binários assinados (notices embarcados nos instaladores/pacotes).

*Inventário técnico interno; não é parecer jurídico.*
