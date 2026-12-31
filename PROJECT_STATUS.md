# PROJECT STATUS — KORVETLIA SUITE

**Data:** 2026-12-30 (atualizado após finalização 0.4.0: ODS/PDF nativos, validações, filiais/metas, DRE competência+caixa, backups criptografados, rate limit, auditoria de dependências e pipeline de release fail-closed)
**Versão do produto:** planilha comercial 1.0.0 congelada; Dashboard **0.4.0 candidato a release** (não publicado como release)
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
| License Manager (repo separado) | **Implementado, compilado e testado** | 126 testes Rust, clippy/fmt OK, build release, smoke HTTP/UI (30 verificações), 13 screenshots reais; serial KVS1 com auditoria, backup externo 0600 e limpeza de temporários na restauração |
| Website (repo separado) | **Implementado e validado; capturas reais inseridas; atualizado no Prompt Zero** | 19 páginas; `scripts/check_site.py` **17.508 verificações, 0 falhas** (inclui seção 12 de frase comercial, pagamento único/licença vitalícia, serviços, LGPD/registro); screenshots do workbook e License Manager |
| Versão comercial v1.0.0 | **Congelada** | `05_VERSOES_COMERCIAIS/v1.0.0/` com `MANIFESTO.json` e `SHA256SUMS.txt` |
| Repositórios remotos | **Visibilidade oficial aplicada: produto e website públicos; License Manager privado** | ver seção 5; auditoria de segredos antes da mudança; workflow de validação do website não iniciou por limite de billing da conta GitHub (não é falha de código) |
| **Dashboard desktop/mobile (0.4.0 — candidato a release, não publicado)** | **Paridade ampliada, ODS/PDF nativos, segurança e pipeline de release** | `apps/korvetlia-suite-dashboard/`: **58 entidades/15 módulos/6 migrações**, 45 calculadoras, templates/kits, backup/restauração (senha opcional), exportação XLSX/ODS/PDF nativa (139 abas, desktop/mobile sem LibreOffice), importação controlada, relatórios JSON/CSV/PDF + DRE competência+caixa + 57 modelos CSV, filiais e metas por vendedor/período, validações CPF/CNPJ/CEP, automações idempotentes, token/Host/Origin/rate limit, backups 0600, chave pública UOL de produção, chave pública própria do atualizador, shell Tauri 2 desktop/mobile. Verificação: **77 testes Rust (9 unitários + 68 integração)**, clippy/fmt OK, `pnpm build` OK, **45/45 smoke API**, **25/25 telas**, `cargo audit`/`pnpm audit` sem vulnerabilidades, smoke Android API 35; builds desktop/iOS sem assinatura comercial; Android release assinado no CI. Bloqueios: Windows Authenticode, Apple/notarização/provisioning, contas Google Play/App Store, homologação física/GUI, feed HTTPS oficial. Ver `docs/desktop-mobile/FINALIZACAO-0.4.0.md` |
| **Builds desktop Tauri 0.3.0 (validação, não assinados)** | **Compilados/empacotados em 5 alvos; não homologados/publicados** | Workflow `dashboard-desktop.yml` (run `52606315205`): Linux x86_64 e ARM64 (deb/rpm/AppImage), Windows x86_64 (NSIS/MSI) e ARM64 (NSIS), macOS arm64 (`.dmg`) gerados como artifacts unsigned; macOS Intel na fila de runner. Nenhuma assinatura comercial, instalação real ou release publicada; detalhes/hashes em `docs/desktop-mobile/validation-builds-0.3.0.md` |

## 2. Testes — resultado da última execução completa

- **Produto planilha:** `python3 03_TESTES/run_tests.py` → **100 verificações, 100 aprovadas, 0 falhas** (última reexecução: 230,4 s em 29/12/2026; evidência em `03_TESTES/RELATORIO-TESTES.json`), incluindo recálculo real no LibreOffice 26.2 (demonstração sem erros de fórmula), equivalência ODS↔XLSX, casos-limite de calculadoras, template oficial vazio sem erros, CLI/backup e verificações de segurança estrutural. Relatório: `03_TESTES/RELATORIO-TESTES.json`.
- **License Manager:** `cargo test --workspace` → aprovado (inclui novos testes de serial KVS1, auditoria de emissão, permissão 0600 do backup externo e limpeza de temporários WAL/SHM na restauração); `cargo clippy --workspace --all-targets -- -D warnings` OK; `cargo fmt --all -- --check` OK; build release OK; commit `87e3250` no remoto privado. Pendências da auditoria: testes de múltiplos administradores/alteração de senha, tabelas `activation_requests`/`support_cases` com dados no backup, banco próximo de 512 MiB e restauração em Windows ainda não exercitados; proteção em repouso do DB ativo mantida (permissões 0600).
- **Website:** `python3 scripts/check_site.py` → **OK, 19 páginas, 17.530 verificações, 0 falhas** (atualizado com ativação por serial no Dashboard, planilha completa incluída, matriz real de plataformas/downloads sem links fictícios).
- **Prompt Zero:** auditoria de segredos no histórico dos 3 repositórios sem chaves reais; `v1.0.0` reverificada (`sha256sum -c SHA256SUMS.txt` OK; hashes de `SHA256SUMS.txt`/`MANIFESTO.json` inalterados); visibilidade confirmada via `gh api`.
- **Condição comercial oficial:** pagamento único + licença vitalícia sem prazo de expiração + **atualizações vitalícias e gratuitas do mesmo produto** (todas as atualizações e novas releases oficiais efetivamente desenvolvidas e disponibilizadas, sem pagamento adicional; sem obrigação de desenvolvimento/periodicidade; sem retirada unilateral); sem mensalidade/anuidade/renovação obrigatória/cobrança recorrente; nenhum plano/assinatura criado; preço definido individualmente com valor total exato na proposta e no contrato. Suporte personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos.
- **Termo particular de licença vitalícia:** `TERMO-LICENCA-VITALICIA-KORVETLIA-SUITE.docx` e `.pdf` gerados na pasta privada local `.korvetlia-private/comercial/contratos/` (fora dos três repositórios Git, não versionar/publicar), classificados como **MINUTA PARA REVISÃO JURÍDICA**; PDF com 7 páginas e 43 verificações textuais aprovadas. Contém campos editáveis para LICENCIANTE/LICENCIADO (PF/PJ), pagamento único, licença vitalícia, preço negociado e atualizações vitalícias e gratuitas.
- **Não executados (motivo):** Excel Desktop/Windows, OnlyOffice, WPS, apps móveis (indisponíveis no ambiente Linux); macros VBA/Basic em runtime; instaladores Windows/Tauri (sem Node/WebKitGTK/certificados); revisão jurídica profissional; teste de carga com 100% de ocupação simultânea de todas as tabelas.
- **Dashboard 0.3.0 (continuação, 29/12/2026):** `cargo fmt --check` OK; `cargo clippy --all-targets -- -D warnings` OK; `cargo test` → **8 unitários + 49 testes de integração aprovados** (11 suítes, inclui `parity` 4, `serial_activation` 3 e `workbook` 5 com ODS nativo no LibreOffice); `pnpm build` OK; `scripts/smoke.sh` → **45/45 verificações de API OK** e **25/25 telas OK**; chave UOL de produção gerada, backup restaurado em ambiente limpo e licença/serial/ativação validados; build Tauri em validação no GitHub Actions (`dashboard-desktop.yml`).
- **Não executados no Dashboard:** builds Android/iOS e testes em dispositivo real; assinatura comercial (Authenticode/Apple/Android/updater); publicação de releases; atualizador com rede/download/instalação/rollback; testes E2E interativos de todas as telas; homologação Excel Desktop/OnlyOffice/WPS/mobile; `cargo audit`/`pnpm audit`.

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
11. **Histórico do Dashboard 0.3.0 (superado pela Seção 9 — 0.4.0):** ativação por serial textual KVS1 e Minha Licença implementadas com chave pública de produção `key_3b2af21d4909fc85` (privada fora dos repositórios); exportação XLSX/ODS da planilha completa (139 abas) e importação controlada implementadas para 56/56 entidades (68 abas); novos módulos de produção, fiscal, pessoas, cotações, depósitos, inventário, caixa/transferências/orçamento e apontamentos, relatórios/PDF nativo/modelos CSV, automações de pedidos/compras e autenticação local por token; ODS exige LibreOffice local; sem PDF/modelos CSV; sem geração automática de parcelas/estoque, cotações, depósitos, inventário, produção, fiscal, pessoas (horas/ausências/reembolsos), transferências/orçamento financeiro, DRE completo, relatórios `REL_*` e dashboards `DASH_PRODUCAO`/`DASH_ADMINISTRATIVO`; atualizador sem rede/download/rollback; sem autenticação na API local; sem criptografia em repouso; sem shell Tauri compilado, instaladores multiplataforma (Windows/Linux/macOS, x86_64/ARM64/ARMv7) ou apps Android/iOS; nenhuma release oficial publicada; homologação de planilha limitada a LibreOffice Calc 26.2 (Linux)+calamine. Lista completa em `docs/desktop-mobile/PARITY_GAPS.md`.

## 7. Próximos passos recomendados

1. Homologação prática em Excel Desktop Windows e LibreOffice Calc Windows; corrigir eventuais diferenças de renderização/recálculo.
2. Testar as macros adaptadoras em desktop real com UOL Agent/keyring e gerar chave pública de produção.
3. Preencher dados cadastrais e submeter TODO o pacote jurídico/comercial/LGPD (`04_DOCUMENTACAO/governanca/RELATORIO-DE-REVISAO-JURIDICA.md`) à revisão de advogado; concluir pesquisa formal de marca no INPI. Definir, por proposta, o valor total, condições de pagamento único e itens de atualização/suporte/manutenção incluídos, sem criar planos/assinaturas.
3-A. Ampliar a paridade do Dashboard 0.3.0 com a planilha (ver `docs/desktop-mobile/PARITY_GAPS.md`), implementar cliente de rede/instalação do atualizador, empacotamento Tauri e builds multiplataforma/mobile com assinatura e releases oficiais — sem alegar paridade total antes de testes reais.
4. Definir domínio oficial e publicar o site somente com autorização expressa.
5. Evoluir Roadmap v1.1.0/v1.2.0 (estoque por depósito, parcelas irregulares, relatórios adicionais, instaladores nativos).

## 8. Atualização 30/12/2026 — compatibilidade multiplataforma (continuação)

- **Licença única do titular (regra fundamental 30/12/2026):** uma compra = uma licença = um único serial KVS1 do titular, válido em todos os dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo, sem licença/pagamento/serial por SO/arquitetura/dispositivo; licença individual, não compartilhável/revendável/sublicenciável. O protocolo/LM/Dashboard foram adaptados (`device_fingerprint="*"`/`uol-any-device-v1`; legado `uol-hw-v1` aceito sem bloquear outros dispositivos; Computer ID apenas informativo/suporte). LM privado `41592b6` (127 testes); Dashboard com testes de ativação em outro dispositivo e UI/docs atualizados; website `ae54a11` atualizado (17.516 verificações/0 falhas).

- **Commits no branch `feat/cross-platform-homologation`:** plano, reconciliação de efeitos/inventário/produção, atualizador completo, projeto Android Tauri, identidade móvel, plugins nativos de arquivo, workflows Android/iOS/desktop e documentação/SBOM.
- **Dashboard Rust:** 69 testes (8 unitários + 61 integração), incluindo reconciliação de pedidos/compras, ajuste de inventário, produção (BOM/consumo/entrada), identidade móvel e fluxo completo do atualizador (check/download/apply/rollback com servidor HTTP local).
- **Atualizador:** feed assinado, staging verificado, confirmação, backup banco+binário, substituição atômica, rollback, histórico; chave pública própria `key_ef907f5edf4ed630` (privada fora do repositório, independente da UOL). Sem feed/release oficial publicado.
- **Desktop:** builds de validação não assinados (6 alvos) em CI; testes nativos Rust aprovados em Linux ARM64 e Windows x86_64; smoke do `.deb` Linux x86_64 (instalação, execução headless 25 s, criação de banco, remoção) aprovado em CI.
- **Android:** projeto Tauri em `gen/android`, APKs debug por ABI (debug keystore), APK/AAB release **não assinados**, smoke em emulador x86_64 API 35 (evidência em `docs/desktop-mobile/HOMOLOGATION.md`).
- **iOS:** build de simulador ARM64 executado em simulador em CI com screenshot/log; build de dispositivo sem assinatura; sem IPA/TestFlight/App Store.
- **Website:** atualizado para 139 abas/estado real de builds/updater; `check_site.py` 19 páginas/17.530 verificações/0 falhas; sem deploy.
- **SBOM/THIRD_PARTY:** 473 crates Rust únicos (núcleo + shell Tauri/plugins), npm e Gradle documentados; script gerador versionado.
- **Bloqueios mantidos:** assinaturas comerciais (Authenticode, Apple codesign/notarização, Android release keystore/Google Play, iOS provisioning/App Store), homologação em dispositivos físicos/GUI completa/distros Linux, feed HTTPS oficial, release/tag/deploy (somente com autorização expressa). Nada não assinado foi publicado como release estável.

## 9. Atualização 30/12/2026 — finalização 0.4.0 (candidato; não publicado)

- **Versão:** app elevado para `0.4.0` (Cargo/package/tauri/Android versionName 0.4.0/versionCode 4000); próxima tag comercial definida como `v0.4.0`; `v1.0.0` congelada e verificada (`sha256sum -c` OK); nenhuma tag/release/loja publicada.
- **Paridade:** 58 entidades / 15 módulos / 6 migrações; `branches` (`00_FILIAIS`) e `sales_goals` (`VEN_METAS`) com metas por vendedor/ano/mês; `id_empresa`/`id_filial` em pedidos/compras; **DRE competência + caixa**; validações backend de CPF/CNPJ/CEP; 57 modelos CSV; mapper 58/58 entidades → 68 abas.
- **Planilha:** `KORVETLIA-SUITE-COMPLETO.ods` embutido; **ODS nativo** (injeção XML, sem LibreOffice) e **PDF nativo do workbook (139 abas, sem LibreOffice)** em desktop e mobile; XLSX nativo mantido; reabertura ODS no LibreOffice validada.
- **Segurança:** rate limiting 300 req/10 s (HTTP 429 + `Retry-After`); backups criptografados opcionais (Argon2id + XChaCha20-Poly1305), limites anti-ZIP-bomba; `rusqlite` 0.44/`libsqlite3-sys` 0.41, `zip` 9.10.1, `echarts` 6.1.0, `react-router-dom` 7.18.8; `cargo audit` (núcleo/shell) sem vulnerabilidades (aviso de manutenção do `chrono`), `pnpm audit --prod` sem achados; banco SQLite ativo permanece sem criptografia de página (decisão documentada).
- **Android:** keystore de release presente nos secrets; workflow materializa `keystore.properties` temporário `0600`, assina APK universal/por ABI e AAB e verifica com `apksigner`/`jarsigner` (fail-closed).
- **Release:** `.github/workflows/dashboard-release.yml` fail-closed por tag `v*` com preflight de segredos, build/assinatura por SO, SBOM, hashes, manifesto do atualizador assinado, GitHub Release, Google Play e upload App Store Connect; scripts `check_release_readiness.py`, `verify_release_artifacts.py`, `build_update_manifest_payload.py`.
- **Credenciais:** Android PRONTO; **atualizador PRONTO** (`UPDATER_PRIVATE_KEY_PEM` cadastrado em 31/12/2026, chave independente da UOL); **ausentes** Windows Authenticode, Apple (certificado/time/provisioning/notarização), Google Play service account e App Store Connect API. O preflight do release completo falha fechado enquanto faltarem.
- **Testes locais:** `cargo fmt --check` OK; `cargo clippy --locked --all-targets -- -D warnings` OK; **77 testes Rust (9 unitários + 68 integração) OK**; `pnpm build` OK; `pnpm audit --prod` 0 achados; `cargo audit` 0 vulnerabilidades; smoke/CI registrados em `HOMOLOGATION.md` e `FINALIZACAO-0.4.0.md`.
- **Pendências externas:** assinaturas/contas/lojas, homologação física/GUI/distros completas, feed HTTPS oficial do atualizador, pentest/fuzzing externo, banco SQLite criptografado em repouso, rateios fiscais finos/inscrição estadual/CNPJ alfanumérico.

## 10. Atualização 31/12/2026 — release oficial v0.4.0 (distribuição independente)

- **Política:** certificados comerciais pagos deixam de ser pré-requisito universal; a release inclui assinatura própria Ed25519 (`<arquivo>.sig`) + SHA-256 + manifesto assinado (`key_ef907f5edf4ed630`) e APK/AAB Android assinados com release keystore. Authenticode/Apple/lojas são opcionais e documentados.
- **Pacote completo:** Windows x64 (NSIS/MSI) e ARM64 (NSIS); Linux x86_64/ARM64 (`.deb`/`.rpm`/`.AppImage`); macOS Intel/Apple Silicon (`.dmg` com assinatura ad-hoc ou Developer ID/notarização quando configurados); Android (APK universal/por ABI + AAB); iOS/iPadOS compilado e validado no simulador ARM64 (IPA/App Store dependem de conta Apple/provisioning). `IOS-STATUS.txt` acompanha a release quando não há IPA.
- **Evidência:** dry-run `52999470960` todos os jobs `success`; smoke `.deb`/AppImage Linux x64/ARM64; emulador Android API 35 com instalação limpa, health 0.4.0/migrações 1–6, reinstalação `-r` preservando `firstInstallTime` e desinstalação completa; simulador iOS ARM64 executado; `verify_release_artifacts.py` OK; 81 testes Dashboard + 127 testes License Manager; smoke 45/45 API + 25/25 telas.
- **Pendências externas:** conta Apple Developer/provisioning/App Store Connect (IPA/loja), conta Google Play/service account (AAB), assinatura comercial Authenticode/notarização (avisos SmartScreen/Gatekeeper sem elas), homologação física/GUI em Windows/macOS/distros/dispositivos, revisão jurídica profissional das minutas.
