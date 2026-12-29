# PROJECT STATUS — KORVETLIA SUITE

**Data:** 2026-12-29 (atualizado após o Prompt Zero, condição comercial vigente e fundação do Dashboard 0.1.0)  
**Versão do produto:** 1.0.0 (Dashboard em desenvolvimento no Prompt 2)  
**Titularidade:** Korvetlia · **Contato:** jonathandebritolabs@gmail.com · **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.

## 1. Situação executiva

| Frente | Estado | Evidência |
|---|---|---|
| Planilha XLSX oficial | **Concluída e testada** | `02_BUILD/excel/KORVETLIA-SUITE.xlsx` (121 abas, ~300 mil fórmulas, 25 gráficos, 1 imagem) |
| Planilha ODS oficial | **Concluída e testada** | `02_BUILD/libreoffice/KORVETLIA-SUITE.ods` (121 tabelas nativas, ~300 mil fórmulas, 25 gráficos; convertida pelo LibreOffice) |
| Módulos CRM/ERP/BI/Financeiro/Comercial/Estoque/Compras/Serviços/Produção/Marketing/Pessoas/Documentos/Fiscal | **Implementados e testados com recálculo real** | Testes de valores em `03_TESTES/RELATORIO-TESTES.json` |
| 45 calculadoras | **Implementadas e testadas** | 69 verificações de referência + casos-limite |
| 11 dashboards + 4 relatórios + DRE/Fluxo/Orçamento | **Implementados** | 25 gráficos; séries mensais; testes de KPI |
| CLI de intercâmbio/backup | **Implementada e testada** | 14 modelos CSV; importação validada; backup/restauração SHA-256 |
| Documentação (20+ documentos) | **Produzida** | `README.md`, `04_DOCUMENTACAO/` (manual, dicionário, fórmulas, arquitetura, compatibilidade, segurança, licenciamento, comercial, etc.) |
| **Prompt Zero (governança, jurídico, LGPD, comercial, PI, segurança)** | **Executado — documentos em minuta/rascunho; nenhum aprovado** | `04_DOCUMENTACAO/governanca/RELATORIO-FINAL-PROMPT-ZERO.md`, `INDICE-DE-DOCUMENTOS.md`, `juridico/` (9), `privacidade/` (10), `comercial/` (12), `seguranca/` (5), `propriedade_intelectual/` (2), `fontes_normativas/` (2), `governanca/` (5), `engenharia/SBOM-E-DEPENDENCIAS.md`; `EULA.md` e `LICENSE-PROPRIETARIA.md` revisados |
| **Condição comercial oficial: pagamento único + licença vitalícia + atualizações vitalícias gratuitas** | **Aplicada em documentação, modelos, site e termo particular (privado)** | `EULA.md` (v0.4), `LICENSE-PROPRIETARIA.md` (v0.4), `juridico/LICENCA-VITALICIA-E-SERVICOS.md` (v1.1), `juridico/ATUALIZACOES-E-SUPORTE.md` (v1.2), política comercial/condições gerais/suporte (v1.2), modelos comerciais (v1.2); site com atualizações vitalícias e gratuitas, 17.508 verificações, 0 falhas; `TERMO-LICENCA-VITALICIA-KORVETLIA-SUITE.docx/.pdf` gerado fora dos repositórios (pasta privada local), classificado como minuta para revisão jurídica |
| UOL lado cliente (adaptadores/schemas/docs) | **Implementado; adaptadores não executados em runtime** | `01_PRODUCAO/UOL_LICENSING/`; revisão sintática; testes do Agent no repo do License Manager |
| License Manager (repo separado) | **Implementado, compilado e testado** | 124 testes Rust, clippy/fmt OK, build release, smoke HTTP/UI (30 verificações), 13 screenshots reais |
| Website (repo separado) | **Implementado e validado; capturas reais inseridas; atualizado no Prompt Zero** | 19 páginas; `scripts/check_site.py` **17.508 verificações, 0 falhas** (inclui seção 12 de frase comercial, pagamento único/licença vitalícia, serviços, LGPD/registro); screenshots do workbook e License Manager |
| Versão comercial v1.0.0 | **Congelada** | `05_VERSOES_COMERCIAIS/v1.0.0/` com `MANIFESTO.json` e `SHA256SUMS.txt` |
| Repositórios remotos | **Visibilidade oficial aplicada: produto e website públicos; License Manager privado** | ver seção 5; auditoria de segredos antes da mudança; workflow de validação do website não iniciou por limite de billing da conta GitHub (não é falha de código) |
| Dashboard desktop/mobile (Prompt 2 — fundação 0.1.0) | **Fundação implementada e verificada; paridade parcial** | `apps/korvetlia-suite-dashboard/` (runtime local Rust + SQLite + UI React embutida; sem shell Tauri compilado/instaladores/mobile nesta build): 41 entidades CRUD, 45/45 calculadoras, 16 templates, 11 kits com execução, backup/restauração, CSV/JSON, licença UOL informativa e atualizador sem rede. Verificação independente: **37/37 testes Rust**, clippy `-D warnings` OK, fmt OK, `pnpm build` OK, **38/38 smoke API**, **16/16 telas** sem erros de console/overflow. Lacunas: `docs/desktop-mobile/PARITY_GAPS.md`; não alegar paridade total |

## 2. Testes — resultado da última execução completa

- **Produto planilha:** `python3 03_TESTES/run_tests.py` → **100 verificações, 100 aprovadas, 0 falhas** (última reexecução: 230,4 s em 29/12/2026; evidência em `03_TESTES/RELATORIO-TESTES.json`), incluindo recálculo real no LibreOffice 26.2 (demonstração sem erros de fórmula), equivalência ODS↔XLSX, casos-limite de calculadoras, template oficial vazio sem erros, CLI/backup e verificações de segurança estrutural. Relatório: `03_TESTES/RELATORIO-TESTES.json`.
- **License Manager:** `cargo test --workspace` → **124 testes aprovados, 0 falhas**; `cargo clippy --workspace --all-targets -- -D warnings` OK; `cargo fmt --check` OK; `scripts/smoke-e2e.sh` → SMOKE OK (30 verificações); UI validada em Chrome headless com 0 erros de console.
- **Website:** `python3 scripts/check_site.py` → **OK, 19 páginas, 17.508 verificações, 0 falhas** (após a atualização de pagamento único, licença vitalícia e atualizações vitalícias gratuitas e ajuste do validador).
- **Prompt Zero:** auditoria de segredos no histórico dos 3 repositórios sem chaves reais; `v1.0.0` reverificada (`sha256sum -c SHA256SUMS.txt` OK; hashes de `SHA256SUMS.txt`/`MANIFESTO.json` inalterados); visibilidade confirmada via `gh api`.
- **Condição comercial oficial:** pagamento único + licença vitalícia sem prazo de expiração + **atualizações vitalícias e gratuitas do mesmo produto** (todas as atualizações e novas releases oficiais efetivamente desenvolvidas e disponibilizadas, sem pagamento adicional; sem obrigação de desenvolvimento/periodicidade; sem retirada unilateral); sem mensalidade/anuidade/renovação obrigatória/cobrança recorrente; nenhum plano/assinatura criado; preço definido individualmente com valor total exato na proposta e no contrato. Suporte personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos.
- **Termo particular de licença vitalícia:** `TERMO-LICENCA-VITALICIA-KORVETLIA-SUITE.docx` e `.pdf` gerados na pasta privada local `.korvetlia-private/comercial/contratos/` (fora dos três repositórios Git, não versionar/publicar), classificados como **MINUTA PARA REVISÃO JURÍDICA**; PDF com 7 páginas e 43 verificações textuais aprovadas. Contém campos editáveis para LICENCIANTE/LICENCIADO (PF/PJ), pagamento único, licença vitalícia, preço negociado e atualizações vitalícias e gratuitas.
- **Não executados (motivo):** Excel Desktop/Windows, OnlyOffice, WPS, apps móveis (indisponíveis no ambiente Linux); macros VBA/Basic em runtime; instaladores Windows/Tauri (sem Node/WebKitGTK/certificados); revisão jurídica profissional; teste de carga com 100% de ocupação simultânea de todas as tabelas.
- **Dashboard 0.1.0 (verificação independente, 29/12/2026):** `cargo fmt --check` OK; `cargo clippy --locked --all-targets -- -D warnings` OK; `cargo test --locked` → **37 aprovados, 0 falhas** (8 suítes); `pnpm build` (tsc strict + Vite) OK; `scripts/smoke.sh` → **38/38 verificações de API OK** e **16/16 telas OK** (0 erros de console, 0 overflow horizontal; screenshots de verificação em diretório temporário, preservando as evidências versionadas em `docs/desktop-mobile/screenshots/`).
- **Não executados no Dashboard:** build Tauri/WebKitGTK, instaladores Windows/macOS/Linux empacotados, builds Android/iOS, atualizador com rede/download/instalação, testes com agente UOL real, autenticação, testes E2E interativos de UI, `cargo audit`/`pnpm audit`.

## 3. Identidade visual

- Logotipos originais preservados em `00_REFERENCIAS/IDENTIDADE_VISUAL/` e nos três repositórios.
- Paleta oficial extraída dos arquivos RGBA (grafite/preto/aço/prata/cromado) e documentada em `tokens.json`/`IDENTIDADE-VISUAL.md`.
- Workbook: capa com logotipo com tipografia, faixas grafite, tabelas premium, design system funcional.
- License Manager: tema escuro grafite/prata, login/sobre com logotipo, símbolo como favicon.
- Website: tema grafite/cromado, lockup completo no hero/sobre/rodapé, símbolo no cabeçalho compacto/favicon.
- **Pendência:** nenhuma para a identidade em si; a paleta foi derivada dos originais, não inventada.

## 4. Situação do UOL / licenciamento

- Contrato consolidado (especificação externa ausente) implementado em Rust no repositório do License Manager (protocolo, core Ed25519, hardware fingerprint, storage SQLite, Agent, License Manager).
- Nenhuma chave privada de produção/desenvolvimento foi commitada no produto; testes usam chaves efêmeras.
- Pacote cliente v1.0.0 inclui `uol-agent` Linux x86_64 compilado (sem chave pública de produção embutida), adaptadores, schemas e documentação; ativação em produção exige keyring público gerado no License Manager (procedimento documentado).
- Adaptadores Excel/LibreOffice: revisados por inspeção; **não executados em runtime** neste ambiente.
- Política comercial vigente: licença **vitalícia, sem prazo de expiração, mediante pagamento único**; `expires_at` permanece apenas por compatibilidade/legado/testes. A versão congelada `v1.0.0` mantém a redação histórica sobre modalidade temporária em seus artefatos.

## 5. Repositórios e remotes

| Projeto | Diretório | Remote origin | Branch | Backup | Push |
|---|---|---|---|---|---|
| Korvetlia Suite | `korvetlia-suite/` | `Korvetlia-Labs/korvetlia-suite` | `main` | espelho privado local `.korvetlia-backups/repos/korvetlia-suite.git` (93 commits; tags v0.1.0, v0.1.0-stable, v0.2.0, v1.0.0) | **concluído** — fast-forward `56f7913..3bfc886`; remoto privado verificado |
| License Manager | `korvetlia-suite-license-manager/` | `Korvetlia-Labs/korvetlia-suite-license-manager` | `main` | repositório novo (remoto estava vazio) | **concluído** — novo branch `main` em `d7ac732`; remoto privado verificado |
| Website | `korvetlia-suite-website/` | `Korvetlia-Labs/korvetlia-suite-website` | `main` | espelho privado local `.korvetlia-backups/repos/korvetlia-suite-website.git` (14 commits) | **concluído** — fast-forward `03efff0..ad65ebf`; workflow de deploy removido; remoto privado verificado |

Cada projeto tem `.git` próprio; a pasta raiz não é repositório Git.

**Registro de auditoria de visibilidade (correção vinculante do Prompt Zero):** por determinação expressa do titular registrada nesta etapa, a visibilidade oficial passou a ser: **`korvetlia-suite` PÚBLICO**, **`korvetlia-suite-website` PÚBLICO** e **`korvetlia-suite-license-manager` PRIVADO**. Antes da alteração, foi executada varredura de segredos e dados sensíveis no histórico completo dos três repositórios (nenhuma chave/keystore/segredo real encontrado; ver `04_DOCUMENTACAO/seguranca/INVENTARIO-DE-SEGREDOS-E-REPOSITORIOS.md`). A visibilidade foi ajustada via GitHub CLI e confirmada por API (`public`/`public`/`private`). Estar público não altera a licença proprietária. Titularidade, permissões e colaboradores não foram alterados.

**Workflow do website:** o push acionou apenas `.github/workflows/validate.yml` (sem deploy/Pages). A execução no GitHub Actions não iniciou por limite de billing/spending da conta GitHub ("job was not started because recent account payments have failed or your spending limit needs to be increased"); a validação equivalente (`python3 scripts/check_site.py`) passou localmente com 0 falhas. Nenhum deploy foi executado.

## 6. Problemas conhecidos / pendências

1. **Excel Desktop/OnlyOffice/WPS/mobile não testados** — matriz de compatibilidade descreve o que é projetado/limitado.
2. **Adaptadores de licença não executados em runtime** (Excel/LibreOffice Basic) — revisão sintática apenas.
3. **Especificação UOL externa ausente** — implementado contrato consolidado; confrontar quando fornecida.
4. **Chave pública de produção UOL** não gerada — pacote cliente usa keyring (`--keyring`); procedimento documentado.
5. **Documentos jurídicos são minutas/rascunhos** — revisão profissional recomendada; **dados cadastrais, foro, encarregado (DPO), prazos de retenção, validade técnica, SLA, valor total/pagamento de cada proposta e serviços opcionais (suporte personalizado/manutenção/consultoria/treinamento/desenvolvimento sob encomenda) permanecem pendentes** (`04_DOCUMENTACAO/governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`). A condição de pagamento único, licença vitalícia e atualizações vitalícias gratuitas do mesmo produto está definida. Nenhum documento está `APROVADO`.
6. **Website:** domínio oficial não definido (sem `sitemap.xml`/`canonical`/`og:url`); páginas legais são minutas atualizadas (frase comercial de negociação, pagamento único/licença vitalícia/atualizações vitalícias gratuitas, LGPD/DPO pendente, sem afirmação de registro de marca); revisão jurídica pendente; publicação/deploy somente com autorização expressa.
7. **Tauri/não compilado** no License Manager (sem Node/WebKitGTK) — app local Rust + UI web entregue; instaladores Windows/macOS não gerados.
8. **Sem teste de carga com 100% das capacidades simultâneas**; recomenda-se ampliar capacidade apenas com apoio técnico.
9. **Sem macros obrigatórias** implica passos manuais (ex.: lançar ajuste de inventário em `EST_MOVIMENTOS`).
10. **Saldo de estoque consolidado por produto** (não por depósito) nesta versão.
11. **Dashboard 0.1.0 (paridade parcial):** sem geração automática de parcelas/estoque a partir de pedidos/compras; sem cotações, depósitos, inventário, produção, fiscal, pessoas (horas/ausências/reembolsos), transferências/orçamento financeiro, DRE completo, relatórios `REL_*` e dashboards `DASH_PRODUCAO`/`DASH_ADMINISTRATIVO`; sem XLSX/ODS/PDF; licença apenas informativa no app (não bloqueia; ativação pelo `uol-agent`); atualizador sem rede/download/rollback; sem autenticação na API local; sem criptografia em repouso; sem shell Tauri compilado, instaladores nativos ou app mobile. Lista completa em `docs/desktop-mobile/PARITY_GAPS.md`.

## 7. Próximos passos recomendados

1. Homologação prática em Excel Desktop Windows e LibreOffice Calc Windows; corrigir eventuais diferenças de renderização/recálculo.
2. Testar as macros adaptadoras em desktop real com UOL Agent/keyring e gerar chave pública de produção.
3. Preencher dados cadastrais e submeter TODO o pacote jurídico/comercial/LGPD (`04_DOCUMENTACAO/governanca/RELATORIO-DE-REVISAO-JURIDICA.md`) à revisão de advogado; concluir pesquisa formal de marca no INPI. Definir, por proposta, o valor total, condições de pagamento único e itens de atualização/suporte/manutenção incluídos, sem criar planos/assinaturas.
3-A. Ampliar a paridade do Dashboard 0.1.0 com a planilha (ver `docs/desktop-mobile/PARITY_GAPS.md`), implementar cliente de rede/instalação do atualizador, empacotamento Tauri e builds multiplataforma/mobile com assinatura e releases oficiais — sem alegar paridade total antes de testes reais.
4. Definir domínio oficial e publicar o site somente com autorização expressa.
5. Evoluir Roadmap v1.1.0/v1.2.0 (estoque por depósito, parcelas irregulares, relatórios adicionais, instaladores nativos).
