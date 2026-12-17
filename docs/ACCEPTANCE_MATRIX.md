# Matriz de Aceite — Korvetlia Suite vs. Especificação Mestre (auditoria 2026-12-15)

Estados: **IT** = Implementado e Testado · **ITI** = Implementado, Teste Incompleto ·
**IP** = Implementado Parcialmente · **NI** = Não Implementado ·
**BRE** = Bloqueado por Recurso Externo · **NA** = Não Aplicável (justificado).

Evidências executadas nesta auditoria: `pytest` (**54 passed**), probes de
schema/planilha/segurança, build Kivy headless, recálculo LibreOffice,
benchmark 3.000 registros, testes de REST/token e de backup adulterado.
Detalhes reproduzíveis em `docs/TEST_EVIDENCE.md`.

## 1–3. Identidade, repositórios e propriedade intelectual

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R01 | Estrutura física Projetos/Korvetlia com repos irmãos; pai sem Git; site intocado | Workspace | `git rev-parse/status` nas duas pastas (suite limpo @5a2592d; website sem Git, vazio) | IT |
| R02 | EULA, licença comercial, privacidade, terceiros, copyright | Jurídico | `EULA.md`, `LICENSE-COMMERCIAL.md`, `PRIVACY_POLICY.md`, `THIRD_PARTY_NOTICES.md` presentes; revisão jurídica pendente (BRE) | ITI |
| R03 | Auditoria de dependências (licença/versão/transitivas) | Distribuição | `THIRD_PARTY_NOTICES.md` + SBOM SPDX gerado (`scripts/release/sbom.py`, 20 pacotes) | IT |

## 4. Benchmarking

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R04 | 15 referências verificadas (existência/branch/licença); sem cópia | Benchmark | `docs/benchmark/*` conferidos; 13 MIT, 2 sem licença (só leitura) | IT |

## 5–6. Ecossistema e princípios (offline-first, sem telemetria)

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R05 | Offline, sem telemetria/analytics/cloud obrigatória/login externo | Produto | Grep sem endpoints de telemetria; SQLite local; UI sem conta | IT |
| R06 | Sem funcionalidades simuladas/botões inertes | UI/Serviços | Auditoria: 39 módulos ligados a serviços; botões executam operações reais | IT |
| R07 | Modo simples × avançado | Config | `EMPRESA_CONFIG.modo_avancado` + orientações nas visões | ITI |

## 8. Contrato canônico de dados

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R08 | 78 entidades, 1.114 campos, 124 relações; JSON×SQLite coerentes | Schema | Contagens re-verificadas de `schema.json`/`data_dictionary.json`/`relationships.json`; `tests/contracts` verdes | IT |
| R09 | UUID PK + código legível único; FKs; obrigatórios; enums; metadados | Persistência | `Database` (validações reais; teste de FK/enum/obrigatório) | IT |
| R10 | Arquivamento lógico, snapshots, histórico auditável | Persistência | `arquivado`, `snapshot_json`, `AUDITORIA_OPERACIONAL`; testes de fluxo | IT |
| R11 | Migrações versionadas e compatíveis | Schema | `schema/migrations/0001_initial.sql` + `schema_version.json`; upgrade v1→v2 ainda sem exercício real | IP |
| R12 | Dicionário de dados (arquivo + aba) | Schema/Planilha | `schema/data_dictionary.json` + tabela `DICIONARIO_DE_DADOS` | IT |

## 9. CRM + ERP + ferramentas

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R13 | Dashboard: KPIs financeiros/comerciais/operacionais + gráfico | Dashboard | `service.dashboard()` + `revenue_by_month()` + chart canvas; inadimplência | IT |
| R14 | CRM: clientes/contatos/leads/interações/fidelidade/dedup assistida | CRM | Fluxo comercial testado; deduplicação só por busca (sem assistente) | IP |
| R15 | Pipeline com 12 etapas, ponderado, follow-up | CRM | `OPORTUNIDADES` + `weighted_pipeline_cents()` testado | IT |
| R16 | Catálogo: produtos/serviços/pacotes/tipos/margens | Catálogo | CRUD + campos completos; venda de pacote não exercitada ponta a ponta | ITI |
| R17 | Vendas/orçamentos/pedidos c/ itens, snapshot, conversão | Comercial | `convert_quote_to_sale` + `finalize_sale` testados; pedidos via CRUD | ITI |
| R18 | Financeiro: títulos≠liquidações, parcial, juros/multa/desconto, competência×caixa | Financeiro | Testes dedicados (parcial, overpay FIN-PAG-001) | IT |
| R19 | Transferências neutras; retiradas≠despesa; aportes/pró-labore | Financeiro | Teste de transferência + saldos por conta | IT |
| R20 | DRE gerencial, fluxo projetado, orçamento×realizado, inadimplência | Financeiro | `dre_gerencial`, `inadimplencia`, `orcamento_vs_realizado` (testes novos) | IT |
| R21 | Empréstimos/dívidas/reservas como conceitos dedicados | Financeiro | Representáveis via títulos+categorias; sem entidade própria | IP |
| R22 | Precisão Decimal/centavos; arredondamento documentado | Financeiro | `money.py` + testes (HALF_UP, resto na última parcela) | IT |
| R23 | Estoque por movimentações, saldo derivado, custo médio, ABC | Estoque | `stock_balance`, `stock_average_cost_cents`, `abc_curve` testados | IT |
| R24 | Compras c/ recebimento parcial, cotação/fornecedor | Compras | `receive_purchase_item` testado; cotação via template COMPLETO de fornecedores | ITI |
| R25 | Agenda + ordens de serviço | Serviços | CRUD + status/OS; fluxo completo §25.4 exercitado por serviços, sem tela dedicada de OS | ITI |
| R26 | Equipe, comissões (regras), marketing, pós-venda | RH/Mkt | Comissões testadas; campanhas/pós-venda CRUD genérico | ITI |
| R27 | Documentos (snapshot), tarefas, projetos, metas | Operacional | `generate_document` testado; tarefas vencidas no dashboard | IT |
| R28 | Busca/filtros/ordenação/paginação/histórico/estados vazios (UI) | UI | Lista filtrável + busca global + telas por entidade (39 módulos) | ITI |
| R29 | Foco/teclado/acessibilidade avançada | UI | Navegação Kivy padrão; sem auditoria assistiva dedicada | IP |

## 9.8 Calculadoras

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R30 | 31 calculadoras Decimal c/ fórmula, premissas, validações | Cálculos | `calculations.py` (0×`float(`); `tests/calculations` valores de referência independentes | IT |
| R31 | Calculadoras acessíveis na UI/planilha | UI/Planilha | UI: preço margem/markup · Planilha: 6 vivas (margem, markup, PE, ticket, conversão, ROI) | IP |

## 10. Templates (proprietários)

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R32 | Metadados completos + campos dinâmicos tipados/validados | Templates | 30 templates originais; instâncias independentes testadas | IT |
| R33 | Central: busca/filtros/favoritos/histórico/recomendações | Templates | Busca global + instanciar/duplicar/versionar (`create_template_version`); favoritos só campo | IP |
| R34 | Cobertura: categorias §10.4 (21) | Templates | 14 categorias presentes; faltam coleções completas por subcategoria | IP |
| R35 | Especialização §10.5 (21 segmentos) | Templates | 12 segmentos (MEI, Autônomos, Beleza, Oficinas, Alimentação, E-commerce, Educação, Eventos, Transporte, Locadoras, Infoprodutores, Representantes…) | IP |
| R36 | Sistemas compostos §10.6 | Templates | 4 compostos entregues (MEI, CRM+venda, Comércio, Prestador); demais listados pendentes | IP |

## 11. Kits operacionais

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R37 | Kits executáveis: instância/execução/estados/progresso/evidências | Kits | 12 kits; `start_kit_execution`, checklist executável c/ progresso testado | IT |
| R38 | Categorias de componentes (docs/forms/checklist/POP/briefing/roteiro/mensagem/onboarding/jornadas/planos/análise/manuais/treinamentos) | Kits | Todos os 11 tipos presentes (incl. PLANO_ACAO corrigido); jornada = kit dedicado | IT |
| R39 | Montador: adicionar/remover/reordenar/etapas/dependências | Kits | `add/remove/reorder_kit_component` (testados); editor visual no kit = tela genérica | IP |
| R40 | Kit prestação de serviços (§11.10) ponta a ponta | Kits | 12 componentes na sequência da especificação; execução por serviços testada | ITI |

## 12. Planilha universal

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R41 | 28 abas visíveis + 78 técnicas coerentes c/ contrato | Planilha | openpyxl: 106 abas na ordem; cabeçalhos = schema (import sem erros) | IT |
| R42 | Fórmulas comuns, validações, filtros, navegação, impressão | Planilha | Recálculo LibreOffice (dashboard, inadimplência, calculadora 91,666…) | IT |
| R43 | Independente (sem app/servidor/macros) c/ dados DEMO removíveis + limites | Planilha | INICIO/AJUDA documentam limites; DEMO marcado e removível | IT |
| R44 | Excel / Google Sheets / ONLYOFFICE / WPS | Planilha | Ambientes indisponíveis; validação estrutural do XLSX apenas | BRE |

## 13–14. Aplicativo, SQLite, importação/exportação

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R45 | Kivy multiplataforma, layout adaptativo 320→4K | App | Smoke headless: 8 larguras sem erro + orientação correta; **sem** teste em GUI real/dispositivo | ITI |
| R46 | SQLite: FK, transações, WAL, índices, threading, recuperação | Persistência | Testes (FK, backup WAL, reabertura); thread-sharing serializado documentado | IT |
| R47 | Importação (prévia/erros/conflitos) XLSX/CSV/JSON | IO | `apply_import` testado: duplicado rejeitado, inválido/FK rejeitados, update opt-in | IT |
| R48 | OFX/XML bancário | IO | Parser OFX 1.x/2.x + `import_ofx` (prévia/aplicação) testados (`test_ofx_and_more`) | IT |
| R49 | Backup ZIP + manifest + checksums + restauração (incl. adulterado) | IO | Round-trip + tamper detectado (`IMP-XLSX-001`) testados | IT |
| R50 | Interrupção/repetição de importação sem perda | IO | Transacional por registro; repetição vira rejeição de duplicado (testado) | ITI |

## 15–18. API, i18n, licenciamento, distribuição

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R51 | API interna cobre módulos/casos de uso | API | `KorvetliaService` (UI/REST/IO compartilham); matriz em `docs/api/connector-hub.md` | IT |
| R52 | REST local loopback-only, token, erros, limites | API | Testes: 401 sem token, 200 com token, host 0.0.0.0 recusado | IT |
| R53 | OpenAPI/JSON Schema publicado | API | `docs/api/openapi.json` + teste de contrato × rotas | IT |
| R54 | Webhooks: HMAC, idempotência, fila, desligável | API | `WebhookDispatcher` testado (assinatura); entrega externa real não exercitada | IP |
| R55 | Connector Hub sem simulações | API | `csv-file` disponível; 8 planejados explicitamente indisponíveis | IP |
| R56 | i18n pt-BR/en-US/es-419 (BCP-47) + pacote BR | i18n | 48 chaves × 3 idiomas; CPF/CNPJ/CEP/UF validados em teste | ITI |
| R57 | Licenciamento Ed25519: emitir/assinar/validar/expirar/transferir | Licenças | v1+v2 testados (preservação dev, rotação, manutenção×uso, .req, emissor CLI, armazenamento seguro em memória/dev); chave dev = `dev-a2f6b1e31a441905` (fingerprint conferido, fora do Git) | IT |
| R58 | Chave de produção + revisão jurídica | Licenças | Estrutura pronta (`TRUSTED_KEYS`, emissor, rotação); gerar par de produção (somente pública no app) e revisão jurídica seguem como ação do proprietário — por desenho, não geramos a privada nesta etapa | BRE |
| R59 | Atualizações assinadas/manifestos/rollback; binários por plataforma | Distribuição | Manifest+checksums no backup; updates/binários aguardam runners | IP |

## 19–24. Documentação, erros, segurança, desempenho, CI, plataformas

| ID | Requisito | Módulo | Evidência | Estado |
|---|---|---|---|---|
| R60 | Documentação completa e rastreável | Docs | README + guias + esta auditoria; manuais offline no repo | IT |
| R61 | Catálogo de erros c/ códigos permanentes e contexto | Erros | `errors.py` + `docs/troubleshooting/erros.md`; UI exibe código | IT |
| R62 | Segurança: SQL parametrizado, injection, sem segredos/telemetria | Segurança | Greps nesta auditoria: 0 segredos versionados; injection testada | IT |
| R63 | Conformidade LGPD declarada | Privacidade | Política técnica escrita; conformidade formal exige revisão jurídica | BRE |
| R64 | Desempenho medido (benchmark reproduzível) | Qualidade | `scripts/validation/benchmark.py`: 3.000 clientes, 1,27 ms/reg | ITI |
| R65 | CI: lint/testes/contratos/schema-drift/planilha/SBOM/checksums | CI/CD | Runs remotos verdes repetidos (`ci.yml` success em pushes recentes); SHAs fixados; SBOM no job Linux | IT |
| R66 | Linux desktop x86_64 + AArch64: build + inicialização reais | Plataformas | Runs verdes nas duas archs (matriz nativa; DEB/RPM/AppImage + smoke) | IT |
| R67 | Windows x86_64 validado; Windows ARM64 nativo | Plataformas | x64: EXE/portátil/Inno verdes. ARM64: no runner nativo, vcpkg compilou SDL2/GLEW, GStreamer 1.28 ARM64 oficial instalado, wheel `Kivy-2.3.2-cp312-win_arm64` gerado e testes executados (87 passed/2 skipped/1 falha POSIX corrigida, run 49895839790); empacotamento final pendente por billing do Actions (externo). Ver `docs/developer/WINDOWS_ARM64.md` | IP |
| R68 | macOS arm64 + x86_64 (+Universal2); assinatura/notarização | Plataformas | .app/DMG verdes nas duas archs e merge lipo Universal2 verificado; assinatura/notarização gated por Secrets (não testada) | ITI |
| R69 | Android (APK/AAB) | Plataformas | Build verde no run 49859899020 @b4ce6c9: APK debug + AAB release; badging+ABIs nativas (arm64-v8a+x86_64) verificadas; smoke no emulador success; artefato 96,9 MB | IT |
| R70 | iOS (IPA) | Plataformas | Run 49846231955 @5117c5a verde: toolchain+projeto Xcode+build simulador+smoke+IPA unsigned (37,96 MB); IPA assinado para distribuição não testado (gated por Secrets) | ITI |

## Resumo quantitativo

Ver `docs/ACCEPTANCE_AUDIT_0.1.0.md` (contagens conferidas por grep sobre
esta matriz). Nenhum requisito **IP/NI/BRE** é apresentado como concluído.
