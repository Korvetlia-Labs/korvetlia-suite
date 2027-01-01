# 05_VERSOES_COMERCIAIS — versões congeladas e imutáveis

Cada subpasta `vX.Y.Z/` é um pacote comercial imutável após aprovação: nunca
sobrescreva arquivos de uma versão congelada. Correções e funcionalidades novas
geram nova versão. Consulte `04_DOCUMENTACAO/arquitetura/HISTORICO-DE-VERSOES.md`.

- `v1.0.0/` — primeira edição comercial (planilha XLSX/ODS + documentação + CLI + integrações UOL cliente + manifesto/hashes). **Congelada e não alterada.**
- `v0.5.0/` — release comercial KVS2 → KVR → KVA + KRL (Dashboard 0.5.0 + License Manager 1.1.0), 46 assets. **Preservada.**
- `v0.6.0/` — release comercial atual (Dashboard 0.6.0 + License Manager 1.2.0): keyring sincronizado, ativação guiada com preview, ajuda integrada, reset operacional controlado e âncoras históricas; 46 assets publicados em 2027-01-01T17:07:46Z. **Congelada.**
