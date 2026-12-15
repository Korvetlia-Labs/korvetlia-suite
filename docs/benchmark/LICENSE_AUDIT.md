# Auditoria de Licenças — Benchmarking e Dependências (2026-12-15)

## Referências externas (GitHub API, campo `license.spdx_id`)

| Repositório | SPDX | Decisão |
|---|---|---|
| planoranest/excel-template | MIT | Referência conceitual; sem cópia |
| ColorlibHQ/gentelella | MIT | Referência visual; sem cópia |
| adminkit/adminkit | MIT | Referência visual; sem cópia |
| ColorlibHQ/AdminLTE | MIT | Referência visual; sem cópia |
| xttrust/Vectra-UI-KIT | MIT | Referência visual; sem cópia |
| mmrahmanbappi/100-free-admin-dashboards | MIT | Referência de variedade; sem cópia |
| fatiboams/dashboard-ui-kit | MIT | Referência auxiliar; sem cópia |
| kivy/kivy | MIT | **Dependência adotada** (2.3.2) |
| TomSchimansky/CustomTkinter | MIT | Comparativo; não adotado |
| farzadnikfam/TkinterGUI-Template | MIT | Comparativo; não adotado |
| zauberzeug/nicegui | MIT | Comparativo; não adotado |
| IslandCodeGod/CRM | MIT | Referência conceitual; sem cópia |
| devranjeet/Inventory-Management-System | MIT | Referência conceitual; sem cópia |
| sanneel/Inventory-Management-System | **none** | **Sem licença — proibido copiar; só leitura** |
| MEolh/simpleinventory | **none** | **Sem licença — proibido copiar; só leitura** |

Observação: a licença MIT do repositório não foi presumida válida para
arquivos internos, fontes ou imagens de cada projeto. Por isso, mesmo dos
projetos MIT, nada foi incorporado — apenas conceitos/padrões recriados.

## Dependências efetivas do produto

| Dependência | Licença | Compatibilidade proprietária |
|---|---|---|
| Kivy 2.3.2 | MIT | Compatível (manter aviso em THIRD_PARTY_NOTICES.md) |
| openpyxl 3.1.5 | MIT | Compatível |
| cryptography 51.x | Apache-2.0 OR BSD-3-Clause | Compatível com distribuição proprietária; **não é MIT** — registrado explicitamente |
| SQLite (CPython) | Domínio público | Compatível |
| pytest 9.x (dev) | MIT | Compatível (não vai ao binário final) |

## Regra permanente

Antes de adotar qualquer componente: verificar licença (incl. transitivas e
assets), versão/commit, restrições comerciais e registrar em
`THIRD_PARTY_NOTICES.md`. Dúvida ⇒ submeter ao proprietário.
Material original Korvetlia **nunca** é publicado sob MIT.
