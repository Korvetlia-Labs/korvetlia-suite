# 05_VERSOES_COMERCIAIS — versões congeladas e imutáveis

Cada subpasta `vX.Y.Z/` é um pacote comercial imutável após aprovação: nunca
sobrescreva arquivos de uma versão congelada. Correções e funcionalidades novas
geram nova versão. Consulte `04_DOCUMENTACAO/arquitetura/HISTORICO-DE-VERSOES.md`.

- `v1.0.0/` — primeira edição comercial (planilha XLSX/ODS + documentação + CLI + integrações UOL cliente + manifesto/hashes). **Congelada e não alterada.**
- `v0.4.0/` — **reservada para a próxima release comercial (candidata, ainda não criada)**. Será montada somente após builds assinados/homologados e publicação autorizada pelo workflow `dashboard-release.yml` (tag `v0.4.0`).
