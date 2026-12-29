# PROJECT STATUS — KORVETLIA SUITE

**Data:** 2026-12-29  
**Versão do produto:** 1.0.0  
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
| UOL lado cliente (adaptadores/schemas/docs) | **Implementado; adaptadores não executados em runtime** | `01_PRODUCAO/UOL_LICENSING/`; revisão sintática; testes do Agent no repo do License Manager |
| License Manager (repo separado) | **Implementado, compilado e testado** | 124 testes Rust, clippy/fmt OK, build release, smoke HTTP/UI (30 verificações), 13 screenshots reais |
| Website (repo separado) | **Implementado e validado; capturas reais inseridas** | 19 páginas; `scripts/check_site.py` 17.210 verificações, 0 falhas; screenshots do workbook e License Manager |
| Versão comercial v1.0.0 | **Congelada** | `05_VERSOES_COMERCIAIS/v1.0.0/` com `MANIFESTO.json` e `SHA256SUMS.txt` |
| Repositórios remotos | **Atualizados (push fast-forward) e privados** | ver seção 5; workflow de validação do website não iniciou por limite de billing da conta GitHub (não é falha de código) |

## 2. Testes — resultado da última execução completa

- **Produto planilha:** `python3 03_TESTES/run_tests.py` → **100 verificações, 100 aprovadas, 0 falhas** (206,6 s), incluindo recálculo real no LibreOffice 26.2 (demonstração sem erros de fórmula), equivalência ODS↔XLSX, casos-limite de calculadoras, template oficial vazio sem erros, CLI/backup e verificações de segurança estrutural. Relatório: `03_TESTES/RELATORIO-TESTES.json`.
- **License Manager:** `cargo test --workspace` → **124 testes aprovados, 0 falhas**; `cargo clippy --workspace --all-targets -- -D warnings` OK; `cargo fmt --check` OK; `scripts/smoke-e2e.sh` → SMOKE OK (30 verificações); UI validada em Chrome headless com 0 erros de console.
- **Website:** `python3 scripts/check_site.py` → **OK, 19 páginas, 17.210 verificações, 0 falhas** (após inserção das capturas reais e ajuste do validador).
- **Não executados (motivo):** Excel Desktop/Windows, OnlyOffice, WPS, apps móveis (indisponíveis no ambiente Linux); macros VBA/Basic em runtime; instaladores Windows/Tauri (sem Node/WebKitGTK/certificados); revisão jurídica profissional; teste de carga com 100% de ocupação simultânea de todas as tabelas.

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

## 5. Repositórios e remotes

| Projeto | Diretório | Remote origin | Branch | Backup | Push |
|---|---|---|---|---|---|
| Korvetlia Suite | `korvetlia-suite/` | `Korvetlia-Labs/korvetlia-suite` | `main` | espelho privado local `.korvetlia-backups/repos/korvetlia-suite.git` (93 commits; tags v0.1.0, v0.1.0-stable, v0.2.0, v1.0.0) | **concluído** — fast-forward `56f7913..3bfc886`; remoto privado verificado |
| License Manager | `korvetlia-suite-license-manager/` | `Korvetlia-Labs/korvetlia-suite-license-manager` | `main` | repositório novo (remoto estava vazio) | **concluído** — novo branch `main` em `d7ac732`; remoto privado verificado |
| Website | `korvetlia-suite-website/` | `Korvetlia-Labs/korvetlia-suite-website` | `main` | espelho privado local `.korvetlia-backups/repos/korvetlia-suite-website.git` (14 commits) | **concluído** — fast-forward `03efff0..ad65ebf`; workflow de deploy removido; remoto privado verificado |

Cada projeto tem `.git` próprio; a pasta raiz não é repositório Git.

**Registro de auditoria de visibilidade:** na verificação pré-push, os remotos `korvetlia-suite` e `korvetlia-suite-website` foram encontrados públicos (embora estivessem privados no início da sessão; o remoto não havia recebido push desta sessão). Antes de qualquer push, a visibilidade foi restaurada para **privada** (estado original) e confirmada via API; nenhum conteúdo novo foi enviado enquanto estavam públicos. O remoto do License Manager permaneceu privado do início ao fim.

**Workflow do website:** o push acionou apenas `.github/workflows/validate.yml` (sem deploy/Pages). A execução no GitHub Actions não iniciou por limite de billing/spending da conta GitHub ("job was not started because recent account payments have failed or your spending limit needs to be increased"); a validação equivalente (`python3 scripts/check_site.py`) passou localmente com 0 falhas. Nenhum deploy foi executado.

## 6. Problemas conhecidos / pendências

1. **Excel Desktop/OnlyOffice/WPS/mobile não testados** — matriz de compatibilidade descreve o que é projetado/limitado.
2. **Adaptadores de licença não executados em runtime** (Excel/LibreOffice Basic) — revisão sintática apenas.
3. **Especificação UOL externa ausente** — implementado contrato consolidado; confrontar quando fornecida.
4. **Chave pública de produção UOL** não gerada — pacote cliente usa keyring (`--keyring`); procedimento documentado.
5. **Documentos jurídicos são minutas** — revisão profissional recomendada.
6. **Website:** domínio oficial não definido (sem `sitemap.xml`/`canonical`/`og:url`); revisão jurídica das páginas legais pendente.
7. **Tauri/não compilado** no License Manager (sem Node/WebKitGTK) — app local Rust + UI web entregue; instaladores Windows/macOS não gerados.
8. **Sem teste de carga com 100% das capacidades simultâneas**; recomenda-se ampliar capacidade apenas com apoio técnico.
9. **Sem macros obrigatórias** implica passos manuais (ex.: lançar ajuste de inventário em `EST_MOVIMENTOS`).
10. **Saldo de estoque consolidado por produto** (não por depósito) nesta versão.

## 7. Próximos passos recomendados

1. Homologação prática em Excel Desktop Windows e LibreOffice Calc Windows; corrigir eventuais diferenças de renderização/recálculo.
2. Testar as macros adaptadoras em desktop real com UOL Agent/keyring e gerar chave pública de produção.
3. Revisão jurídica do EULA, termos, privacidade, política comercial e licença proprietária.
4. Definir domínio oficial e publicar o site somente com autorização expressa.
5. Evoluir Roadmap v1.1.0/v1.2.0 (estoque por depósito, parcelas irregulares, relatórios adicionais, instaladores nativos).
