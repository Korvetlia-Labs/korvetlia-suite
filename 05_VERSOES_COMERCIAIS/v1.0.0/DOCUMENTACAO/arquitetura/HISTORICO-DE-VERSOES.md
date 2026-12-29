# HISTÓRICO DE VERSÕES — KORVETLIA SUITE

**KORVETLIA SUITE** · PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. · jonathandebritolabs@gmail.com

## Política de versionamento imutável

- A produção contínua ocorre em `01_PRODUCAO/` e `02_BUILD/`.
- Cada versão comercial aprovada é congelada em `05_VERSOES_COMERCIAIS/vX.Y.Z/`.
- **Versões comerciais congeladas nunca são sobrescritas.** Correções e novas funcionalidades geram nova versão (ex.: `v1.0.1`, `v1.1.0`, `v2.0.0`).
- Cada pacote contém: arquivos XLSX/ODS, documentação, manual em PDF, EULA/licença, manifesto, hashes SHA-256 e (quando aplicável) integrações de licenciamento.
- O histórico Git preserva a evolução; os commits antigos do repositório anterior (software legado) permanecem no histórico e em backup espelhado privado (`.korvetlia-backups/repos/`), mas não representam mais a versão atual.

## Versões

### v1.0.0 — 29/12/2026 — Primeira edição comercial da nova realidade (planilha)

**Natureza:** reescrita integral do produto como software de gestão empresarial baseado em planilhas integradas (a versão anterior do repositório era um aplicativo Python/Kivy; seu conteúdo foi substituído na branch principal, preservando o histórico Git e backups).

**Conteúdo:**
- Workbook integrado com **121 planilhas**: 68 tabelas de dados/configuração, 11 dashboards, 4 relatórios, 3 demonstrativos financeiros customizados, hub + 45 calculadoras e 7 abas institucionais/de interface.
- Formatos oficiais **XLSX** e **ODS** (gerados do mesmo modelo lógico com recálculo real no LibreOffice), além de CSV UTF-8, PDF e JSON via CLI.
- Módulos: Central/Dashboard Executivo; Configurações; CRM; Vendas/Comercial; Compras/Fornecedores; Estoque/Logística; Financeiro (receber, pagar, caixa/bancos, transferências, fluxo mensal/diário/semanal, DRE gerencial, orçamento); Serviços/Operações; Produção; Marketing; Pessoas; Documentos; Fiscal gerencial; Relatórios; Calculadoras; Intercâmbio/backup/mobile/licença.
- 45 calculadoras empresariais com entradas, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas documentadas.
- Integrações de licenciamento UOL para Excel VBA e LibreOffice Basic (lado cliente), painel `LICENCA`, schemas e documentação; License Manager em repositório independente.
- CLI `intercambio.py` com 14 modelos CSV, validação prévia, detecção de duplicidades, backup automático, exportação CSV/JSON/XLSX/ODS/PDF, backup ZIP com manifesto/SHA-256 e restauração verificada.
- Documentação completa (README, manual, guia rápido, dicionário de dados, fórmulas/calculadoras, arquitetura, compatibilidade, segurança/privacidade, licenciamento, política comercial, termos, EULA, suporte, instalação, solução de problemas, testes, changelog, roadmap).
- Identidade visual Korvetlia (logos originais, paleta grafite/prata/cromado) aplicada ao workbook, ao License Manager e ao website.
- Testes: suíte automatizada (`03_TESTES/run_tests.py`) com recálculo real no LibreOffice; License Manager com 124 testes Rust e smoke HTTP/UI; website com validador estático (19 páginas).

**Limitações conhecidas na versão:** Excel Desktop/OnlyOffice/WPS/mobile não testados neste ambiente; adaptadores de licença não executados em runtime; especificação UOL externa ausente (contrato consolidado); saldo de estoque consolidado por produto; inventário não ajusta saldo automaticamente; Tauri não compilado no License Manager (app local Rust + UI web); documentos jurídicos são minutas sujeitas a revisão profissional.

**Hashes e manifesto:** `05_VERSOES_COMERCIAIS/v1.0.0/MANIFESTO.json` e `SHA256SUMS.txt`.

### Versões anteriores (legado — não são a versão atual)

O repositório antigo (`korvetlia-suite`) continha um aplicativo Python/Kivy com versões/tags `v0.1.0`, `v0.1.0-stable`, `v0.2.0` e `v1.0.0`. Esse conteúdo foi integralmente substituído na branch principal por esta nova realidade e preservado apenas no histórico Git e em backup espelho privado. Não deve ser apresentado como versão atual do Korvetlia Suite.

## Próximas versões planejadas

Ver `ROADMAP.md` (não constitui compromisso contratual).
