# KORVETLIA SUITE

**Gestão Empresarial Integrada** — CRM · ERP · BI · Financeiro · Comercial · Estoque · Compras · Serviços · Produção · Marketing · Pessoas · Documentos · Fiscal Gerencial · 45 Calculadoras.

**KORVETLIA SUITE** é um software empresarial proprietário baseado em planilhas eletrônicas, **offline first / local first**, com formatos oficiais **Microsoft Excel (`.xlsx`)** e **LibreOffice Calc (`.ods`)**, além de CSV UTF-8, PDF e JSON para intercâmbio.

- **Titularidade comercial:** Korvetlia
- **Contato oficial:** jonathandebritolabs@gmail.com
- **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.
- **Condição comercial oficial:** **pagamento único + licença de uso vitalícia** (sem prazo de expiração), **com atualizações vitalícias e gratuitas do mesmo produto**, sem mensalidade, anuidade, renovação periódica obrigatória ou cobrança recorrente. **Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.**
- **Versão desta edição:** 1.0.0 (pt-BR, moeda R$, datas DD/MM/AAAA)

> Este é um produto comercial real, não uma demonstração. Não há telemetria, rastreamento, publicidade, conta em nuvem obrigatória, envio automático de dados nem dependência de servidores/APIs externas para as funcionalidades essenciais.

---

## 1. O que está incluído

| Componente | Descrição |
|---|---|
| **Planilha oficial XLSX** | `02_BUILD/excel/KORVETLIA-SUITE.xlsx` — 121 abas, ~300 mil fórmulas nativas, sem macros obrigatórias |
| **Planilha oficial ODS** | `02_BUILD/libreoffice/KORVETLIA-SUITE.ods` — gerada a partir do mesmo modelo lógico via LibreOffice, com fórmulas, validações, formatação condicional e 25 gráficos nativos |
| **Demonstração sintética** | `02_BUILD/excel/KORVETLIA-SUITE-DEMONSTRACAO.xlsx` e `.ods` — dados **fictícios** para treinamento/avaliação; não é o produto oficial |
| **Gerador e modelo lógico** | `01_PRODUCAO/KORVETLIA_SUITE/` — código Python do gerador, `schema.json`, calculadoras, dashboards e configuração |
| **CLI de intercâmbio** | `01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py` — importação CSV validada, exportação, backup e restauração com SHA-256 |
| **Integrações UOL cliente** | `01_PRODUCAO/UOL_LICENSING/` — adaptadores Excel VBA e LibreOffice Basic, esquemas JSON, documentação e testes de fluxo |
| **Documentação completa** | `04_DOCUMENTACAO/` — manual, dicionário de dados, fórmulas/calculadoras, arquitetura, segurança, licenciamento, compatibilidade, testes e políticas |
| **Versão comercial congelada** | `05_VERSOES_COMERCIAIS/v1.0.0/` — pacote imutável com hashes SHA-256 |
| **License Manager (repo separado)** | `$HOME/Documentos/Projetos/Korvetlia Suite/korvetlia-suite-license-manager/` — aplicativo administrativo proprietário, UOL Core/Agent/Hardware/Protocol/Storage, SQLite, UI local |
| **Website (repo separado)** | `$HOME/Documentos/Projetos/Korvetlia Suite/korvetlia-suite-website/` — site institucional estático em pt-BR |
| **Aplicativo Dashboard (0.4.0, candidato a release — não publicado)** | `apps/korvetlia-suite-dashboard/` — núcleo Rust (SQLite + API local `127.0.0.1` com token/cookie, Host/Origin, CSP) + UI React/Vite embutida; **58 entidades em 15 módulos** com CRUD, produção/fiscal/pessoas/cotações/depósitos/inventário/caixa/transferências/orçamento/apontamentos, 45 calculadoras, 16 templates, 11 kits, backup/restauração, CSV/JSON, **ativação por serial KVS1 Ed25519** (chave pública UOL de produção `key_3b2af21d4909fc85`), **planilha completa 139 abas em XLSX/ODS/PDF nativos em desktop e mobile (sem LibreOffice)**, importação controlada, **5 relatórios (inclui DRE) em JSON/CSV/PDF nativo + 57 modelos CSV**, **efeitos reconciliados de pedidos/compras/inventário/produção**, shell **Tauri 2** desktop/mobile com plugins nativos de arquivo, **atualizador com feed assinado, staging, confirmação, backup, rollback e histórico** (chave pública própria `key_ef907f5edf4ed630`), identidade móvel persistida sem IMEI/MAC. Builds de validação em Linux x64/ARM64, Windows x64/ARM64, macOS Intel/Apple Silicon e iOS (sem assinatura comercial); **Android com APK universal/por ABI e AAB de release assinados no CI** via secrets de keystore (sem conta Google Play/publicação). **Sem release comercial, assinaturas externas Windows/Apple/lojas, homologação completa em dispositivo físico ou publicação**; lacunas em `docs/desktop-mobile/PARITY_GAPS.md`, evidências em `docs/desktop-mobile/HOMOLOGATION.md` |

---

## 2. O que o produto faz

- **CRM:** leads, clientes PF/PJ com validação de CPF/CNPJ, pipeline personalizável com probabilidades, atividades/follow-ups, conversão, inatividade, ticket médio, frequência e recência de compra.
- **Vendas/Comercial:** produtos/SKUs, serviços, orçamentos, pedidos com itens, descontos, margens, comissões, metas, histórico e rankings.
- **Compras:** fornecedores, cotações, ordens de compra, recebimento, custo médio, prazo de entrega, atrasos.
- **Estoque:** saldos consolidados por produto (compras recebidas + movimentos + produção − vendas faturadas − consumo), custo médio, valor imobilizado, giro, cobertura, ponto de reposição, alertas, inventário e classificação ABC.
- **Financeiro:** contas a receber/pagar (parcelas automáticas de vendas/compras + títulos avulsos), recebimentos/pagamentos parciais, caixa e bancos, transferências, saldos por conta, fluxo de caixa mensal/diário/semanal (realizado e projetado), DRE gerencial, orçamento previsto x realizado, aging e inadimplência.
- **Serviços/Operações:** ordens de serviço, apontamentos de horas/materiais, custos, prazos, margem, projetos e tarefas.
- **Produção:** fichas técnicas (BOM), ordens de produção, consumo real, custo planejado x real, rendimento, perdas e variação de material.
- **Marketing:** campanhas, canais, investimento, leads atribuídos, conversões, receita atribuída, CPL, CAC, ROI e ROAS — 100% local.
- **Pessoas:** colaboradores/prestadores, custo mensal, horas, custo/hora, tarefas, ausências, reembolsos e indicadores gerenciais (não substitui folha oficial).
- **Documentos e Fiscal gerencial:** validade de documentos, links locais, obrigações, vencimentos, pagamentos, documentos fiscais de referência e tributos destacados (não emite NF-e/NFS-e/NFC-e nem transmite declarações).
- **Dashboards e BI:** 11 dashboards com filtros por período/empresa/filial/centro de custo/responsável/situação/categoria/fornecedor/canal, cartões de KPI, alertas e gráficos.
- **Calculadoras:** 45 calculadoras independentes em 4 categorias, cada uma com entradas, resultados, memória de cálculo, interpretação, exemplo, avisos e fórmulas documentadas.
- **Intercâmbio e backup:** 14 modelos CSV UTF-8, importação com validação prévia e detecção de duplicidades, exportação CSV/JSON/XLSX/ODS/PDF, backup ZIP com manifesto e restauração verificada por SHA-256.
- **Licenciamento UOL offline por serial textual:** o cliente ativa o Dashboard digitando um **serial KVS1 único do titular**, emitido pelo Korvetlia Suite License Manager privado; a verificação Ed25519 e o registro da ativação ocorrem localmente, sem importar arquivos e sem internet permanente. **Regra fundamental:** uma compra = uma licença = um único serial do titular, utilizável em **todos os dispositivos do titular, sem limite quantitativo**, em Windows, Linux, macOS, Android e iOS/iPadOS, sem licenças/pagamentos/seriais separados por SO, arquitetura ou dispositivo. O Computer ID local (`uol-hw-v1`, sem IP/MAC; em mobile, ID aleatório do sandbox) é apenas identificação de suporte e não vincula obrigatoriamente o serial a um aparelho. A licença é individual do titular e não pode ser compartilhada, revendida ou sublicenciada. **Licença comercial vitalícia, sem prazo de expiração, concedida mediante pagamento único**, com **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite efetivamente desenvolvidas e disponibilizadas**, compartilhada entre as interfaces e dispositivos do titular. A **planilha completa ODS/XLSX é incluída gratuitamente na mesma licença**, funciona offline e de forma independente e **não exige segunda ativação nem serial próprio**; o painel `LICENCA` é informativo. Limites offline (revogação não chega sozinha) estão documentados.
- **Aplicativo Dashboard (0.4.0):** dashboard executivo + dashboards de produção/admin, CRUD schema-driven, 45 calculadoras, templates/kits, backup/restauração SQLite (com criptografia opcional por senha), CSV/JSON, **ativação por serial textual offline com Ed25519**, **planilha completa ODS/XLSX/PDF nativos (139 abas, desktop e mobile) com importação controlada**, **relatórios/PDF nativo (DRE competência+caixa)/57 modelos CSV**, **automações de parcelas e estoque**, **filiais e metas por período/vendedor**, **token de sessão local + rate limiting** e shell **Tauri 2**. ODS/PDF do workbook não exigem LibreOffice; planilha independente sem segunda ativação. Paridade funcional ainda tem lacunas finas documentadas em `docs/desktop-mobile/PARITY_GAPS.md`.

Capacidades: 68 tabelas de dados/configuração (ex.: CRM_LEADS 1.000; CRM_CLIENTES 1.000; VEN_PEDIDOS 500; VEN_ITENS 1.500; COM_COMPRAS 500; EST_MOVIMENTOS 1.000; FIN_RECEBER e FIN_PAGAR 6.000 parcelas cada; FIN_RECEBIMENTOS/PAGAMENTOS 1.500), 11 dashboards, 4 relatórios, 3 demonstrativos financeiros customizados, 45 calculadoras, 7 abas institucionais/de interface = **121 abas**.

---

## 3. Início rápido

1. Abra `02_BUILD/excel/KORVETLIA-SUITE.xlsx` no Excel ou `02_BUILD/libreoffice/KORVETLIA-SUITE.ods` no LibreOffice Calc.
2. Leia `00_AJUDA` e `00_CONFIG`; ajuste parâmetros (data de referência, juros, multa, comissão, taxas, limites ABC, alíquotas estimadas).
3. Cadastre empresas/filiais/centros de custo/categorias/contas e produtos/serviços.
4. Registre CRM, pedidos (cabeçalho + itens), compras, estoque, financeiro, serviços, produção etc.
5. Use `DASH_EXECUTIVO` e os demais dashboards, `REL_*`, `CALCULADORAS`.
6. Importe/exporte com `intercambio.py` e gere backups (`06_BACKUPS/`).

Comandos úteis (na pasta do repositório):

```bash
python3 01_PRODUCAO/KORVETLIA_SUITE/generators/build_all.py   # reconstrói XLSX, ODS, demo (requer openpyxl vendorizado + LibreOffice)
python3 03_TESTES/run_tests.py                                # executa a suíte de testes (ver 04_DOCUMENTACAO/arquitetura/TESTES.md)
python3 01_PRODUCAO/KORVETLIA_SUITE/interfaces/intercambio.py listar-modelos
```

### Dashboard local (0.4.0 — candidato a release, não publicado)

```bash
export PATH="/tmp/opencode/node/bin:/tmp/opencode/npm-global/bin:$PATH"   # Node 22 + pnpm locais neste ambiente
cd apps/korvetlia-suite-dashboard/frontend && pnpm install --frozen-lockfile && pnpm build
cd ../src-tauri && cargo build --locked --release
./target/release/korvetlia-suite-dashboard --no-open --port 7878   # abra http://127.0.0.1:7878
```

Estado desta build: código 0.4.0 com **58 entidades / 15 módulos / 6 migrações**, workbook 139 abas em **XLSX/ODS/PDF nativos em desktop e mobile**, validações CPF/CNPJ/CEP, filiais, metas por período/vendedor, DRE competência+caixa, backups criptografados opcionais, rate limiting, atualizador e pipeline de release fail-closed. **Ainda não publicado:** o workflow comercial exige credenciais de assinatura Windows/Apple/updater e contas Google Play/App Store que não estão presentes no ambiente; o Android já possui keystore de release configurado por secrets e gera APK/AAB assinados (ver evidências). Nenhuma release/tag comercial foi criada; `05_VERSOES_COMERCIAIS/v1.0.0/` permanece intacta. Detalhes e evidências em `docs/desktop-mobile/`.

---

## 4. Estrutura do repositório

```text
korvetlia-suite/
├── 00_REFERENCIAS/            # identidade visual original, contrato UOL consolidado, pendência da especificação externa
├── 01_PRODUCAO/
│   ├── KORVETLIA_SUITE/       # modelo lógico, geradores, formulários, dashboards, calculadoras, assets, interface CLI
│   └── UOL_LICENSING/         # integrações cliente (Excel/LibreOffice), schemas, docs, testes de fluxo (sem License Manager)
├── 02_BUILD/                  # excel/, libreoffice/, mobile/, packages/
├── 03_TESTES/                 # suíte de testes, dataset sintético e resultados
├── 04_DOCUMENTACAO/           # engenharia, arquitetura, usuario, comercial, licenciamento, seguranca, compatibilidade,
│                              # governanca, juridico, privacidade, propriedade_intelectual, fontes_normativas + indice central
├── apps/korvetlia-suite-dashboard/  # Dashboard 0.3.0 (Rust+SQLite+React/Vite embutida; serial+planilha completa; sem Tauri compilado)
├── docs/desktop-mobile/       # paridade, arquitetura, modelo de dados, licenciamento, atualizador, backup, testes e lacunas
├── shared/dashboard/          # metadados/catálogo (calculadoras, entidades, biblioteca) embutidos no app
├── .github/workflows/         # CI somente leitura do Dashboard (sem release/deploy)
├── 05_VERSOES_COMERCIAIS/     # releases congeladas e imutáveis (v1.0.0)
├── 06_BACKUPS/                # backups gerados pelo usuário (não versionados)
├── README.md · CHANGELOG.md · ROADMAP.md · PROJECT_STATUS.md
├── LICENSE-PROPRIETARIA.md · EULA.md
```

Documentação detalhada:
- [Manual completo](04_DOCUMENTACAO/usuario/MANUAL-COMPLETO.md) · [Guia rápido](04_DOCUMENTACAO/usuario/GUIA-RAPIDO.md) · [Instalação](04_DOCUMENTACAO/usuario/INSTALACAO.md)
- [Módulos e funcionalidades](04_DOCUMENTACAO/usuario/MODULOS-E-FUNCIONALIDADES.md) · [Dicionário de dados](04_DOCUMENTACAO/usuario/DICIONARIO-DE-DADOS.md) · [Fórmulas e calculadoras](04_DOCUMENTACAO/usuario/FORMULAS-E-CALCULADORAS.md)
- [Importação e exportação](04_DOCUMENTACAO/usuario/IMPORTACAO-E-EXPORTACAO.md) · [Backup e restauração](04_DOCUMENTACAO/usuario/BACKUP-E-RESTAURACAO.md) · [Solução de problemas](04_DOCUMENTACAO/usuario/SOLUCAO-DE-PROBLEMAS.md)
- [Arquitetura](04_DOCUMENTACAO/arquitetura/ARQUITETURA.md) · [Testes](04_DOCUMENTACAO/arquitetura/TESTES.md) · [Compatibilidade](04_DOCUMENTACAO/compatibilidade/COMPATIBILIDADE.md) · [Matriz de compatibilidade](04_DOCUMENTACAO/compatibilidade/MATRIZ-COMPATIBILIDADE.md)
- [Segurança e privacidade](04_DOCUMENTACAO/seguranca/SEGURANCA-E-PRIVACIDADE.md) · [Licenciamento](04_DOCUMENTACAO/licenciamento/LICENCIAMENTO.md)
- [Política comercial](04_DOCUMENTACAO/comercial/POLITICA-COMERCIAL.md) · [Termos de uso](04_DOCUMENTACAO/comercial/TERMOS-DE-USO.md) · [Suporte](04_DOCUMENTACAO/comercial/SUPORTE.md)
- [Histórico de versões](04_DOCUMENTACAO/arquitetura/HISTORICO-DE-VERSOES.md) · [CHANGELOG](CHANGELOG.md) · [ROADMAP](ROADMAP.md) · [Project Status](PROJECT_STATUS.md)
- **Dashboard (0.3.0 — ativação por serial + planilha completa):** [README do app](apps/korvetlia-suite-dashboard/README.md) · [Arquitetura desktop/mobile](docs/desktop-mobile/ARCHITECTURE_DESKTOP_MOBILE.md) · [Matriz de paridade](docs/desktop-mobile/FEATURE_PARITY_MATRIX.md) · [Lacunas de paridade](docs/desktop-mobile/PARITY_GAPS.md) · [Licenciamento no Dashboard](docs/desktop-mobile/LICENSING.md) · [Testes do Dashboard](docs/desktop-mobile/TESTING.md) · [Modelo de dados](docs/desktop-mobile/DATA_MODEL.md) · [Interoperabilidade](docs/desktop-mobile/SPREADSHEET_INTEROP.md) · [Mobile](docs/desktop-mobile/MOBILE.md) · [Atualizador](docs/desktop-mobile/UPDATER.md) · [Engenharia de documentos do Dashboard](docs/desktop-mobile/)
- **Governança (Prompt Zero):** [Índice central de documentos](04_DOCUMENTACAO/INDICE-DE-DOCUMENTOS.md) · [Auditoria geral](04_DOCUMENTACAO/governanca/AUDITORIA-GERAL.md) · [Pendências jurídicas e cadastrais](04_DOCUMENTACAO/governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md) · [Relatório de revisão jurídica](04_DOCUMENTACAO/governanca/RELATORIO-DE-REVISAO-JURIDICA.md) · [Matriz de consistência](04_DOCUMENTACAO/governanca/MATRIZ-DE-CONSISTENCIA.md) · [Relatório final do Prompt Zero](04_DOCUMENTACAO/governanca/RELATORIO-FINAL-PROMPT-ZERO.md)
- **Jurídico e comercial:** [Contrato-base](04_DOCUMENTACAO/juridico/CONTRATO-BASE-DE-LICENCIAMENTO.md) · [Licença vitalícia, pagamento único e serviços](04_DOCUMENTACAO/juridico/LICENCA-VITALICIA-E-SERVICOS.md) · [Uso permitido](04_DOCUMENTACAO/juridico/USO-PERMITIDO.md) · [Redistribuição](04_DOCUMENTACAO/juridico/REDISTRIBUICAO.md) · [Engenharia reversa](04_DOCUMENTACAO/juridico/ENGENHARIA-REVERSA.md) · [Cópias e instalação](04_DOCUMENTACAO/juridico/COPIAS-E-INSTALACAO.md) · [Ativação e dispositivos](04_DOCUMENTACAO/juridico/ATIVACAO-E-DISPOSITIVOS.md) · [Atualizações e suporte](04_DOCUMENTACAO/juridico/ATUALIZACOES-E-SUPORTE.md) · [Encerramento e recuperação](04_DOCUMENTACAO/juridico/ENCERRAMENTO-E-RECUPERACAO.md) · [Condições gerais](04_DOCUMENTACAO/comercial/CONDICOES-GERAIS.md) · [Procedimento de negociação](04_DOCUMENTACAO/comercial/PROCEDIMENTO-DE-NEGOCIACAO.md) · [Modelos comerciais](04_DOCUMENTACAO/comercial/)
- **Privacidade/LGPD:** [Política de Privacidade](04_DOCUMENTACAO/privacidade/POLITICA-DE-PRIVACIDADE.md) · [Aviso do site](04_DOCUMENTACAO/privacidade/AVISO-DE-PRIVACIDADE-SITE.md) · [Aviso de licenciamento](04_DOCUMENTACAO/privacidade/AVISO-DE-PRIVACIDADE-LICENCIAMENTO.md) · [Inventário de dados](04_DOCUMENTACAO/privacidade/INVENTARIO-DE-DADOS-PESSOAIS.md) · [ROPA](04_DOCUMENTACAO/privacidade/ROPA-REGISTRO-DE-OPERACOES.md) · [Cookies](04_DOCUMENTACAO/privacidade/POLITICA-DE-COOKIES.md) · [Retenção](04_DOCUMENTACAO/privacidade/POLITICA-DE-RETENCAO.md) · [Incidentes](04_DOCUMENTACAO/privacidade/PROCEDIMENTO-DE-INCIDENTES.md) · [Direitos do titular](04_DOCUMENTACAO/privacidade/ATENDIMENTO-A-DIREITOS-DOS-TITULARES.md) · [DPA](04_DOCUMENTACAO/privacidade/ANEXO-DE-TRATAMENTO-DE-DADOS-DPA.md)
- **Propriedade intelectual, segurança e terceiros:** [Política de PI](04_DOCUMENTACAO/propriedade_intelectual/POLITICA-DE-PROPRIEDADE-INTELECTUAL.md) · [Pesquisa de marca (preliminar)](04_DOCUMENTACAO/propriedade_intelectual/RELATORIO-PESQUISA-DE-MARCA.md) · [Política de segurança](04_DOCUMENTACAO/seguranca/POLITICA-DE-SEGURANCA-DA-INFORMACAO.md) · [Chaves e credenciais](04_DOCUMENTACAO/seguranca/POLITICA-DE-CHAVES-E-CERTIFICADOS.md) · [Resposta a incidentes](04_DOCUMENTACAO/seguranca/PROCEDIMENTO-DE-RESPOSTA-A-INCIDENTES.md) · [Segredos e repositórios](04_DOCUMENTACAO/seguranca/INVENTARIO-DE-SEGREDOS-E-REPOSITORIOS.md) · [SBOM e dependências](04_DOCUMENTACAO/engenharia/SBOM-E-DEPENDENCIAS.md) · [Fontes normativas](04_DOCUMENTACAO/fontes_normativas/FONTES-CONSULTADAS.md)

---

## 5. Compatibilidade e limites (resumo honesto)

- **Testado com recálculo real:** LibreOffice Calc 26.2 no Linux (XLSX e ODS), abertura, cálculo, salvamento, reabertura, conversão e validação de fórmulas/gráficos/validações/formatação condicional/hyperlinks.
- **Não executado neste ambiente:** Microsoft Excel Desktop para Windows/macOS, OnlyOffice, WPS Office e aplicativos móveis. A matriz de compatibilidade registra o que foi testado e o que é apenas projetado/limitado. Não há afirmação de compatibilidade universal sem teste.
- **Sem macros obrigatórias:** operações de gestão funcionam sem macros. O adaptador de licenciamento (VBA/LibreOffice Basic) é opcional e requer o UOL Agent; foi revisado por inspeção, **não executado** neste ambiente.
- **Proteção de planilha não é criptografia:** o arquivo não é criptografado por padrão. Guarde backups e controle o acesso.
- **Fiscal e trabalhista:** controle gerencial; não emite documentos fiscais, não transmite declarações e não substitui folha de pagamento, contabilidade ou assessoria jurídica/tributária.
- **Offline:** suspensão/revogação de licença não se propaga automaticamente a um cliente sem conexão; passa a valer quando uma nova licença/lista assinada é importada.
- **Especificação UOL externa ausente:** o arquivo `00_REFERENCIAS/LICENCIAMENTO/UOL-ESPECIFICACAO-REFERENCIA.txt` não foi fornecido no ambiente; a implementação segue o contrato técnico consolidado a partir dos requisitos explícitos do prompt, registrado em `00_REFERENCIAS/LICENCIAMENTO/UOL-CONTRATO-TECNICO.md` e em `PENDENCIAS-REFERENCIA.md`. Nenhuma alegação de conformidade com documento externo ausente é feita.

---

## 6. Propriedade intelectual e terceiros

- **KORVETLIA SUITE** é software proprietário. Todos os direitos reservados. Consulte `LICENSE-PROPRIETARIA.md`, `EULA.md`, o contrato-base e a política de PI (minutas sujeitas a revisão jurídica profissional; ver `04_DOCUMENTACAO/INDICE-DE-DOCUMENTOS.md`). A licença é do produto (`product_id: korvetlia-suite`), única e vitalícia do titular, utilizável em todos os seus dispositivos e plataformas (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo, com um único serial e sem nova compra por interface, sistema operacional, arquitetura ou dispositivo; uso individual, vedados compartilhamento, revenda e sublicenciamento.
- **Preço e condições comerciais:** não há preço público fixo, tabela obrigatória nem plano/assinatura. **Pagamento único + licença vitalícia, sem prazo de expiração, sem mensalidade, anuidade ou renovação obrigatória, com atualizações vitalícias e gratuitas do mesmo produto.** O valor total exato e as condições de pagamento são informados na proposta antes da aceitação e registrados no contrato. **Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.**
- **Atualizações vitalícias e gratuitas:** durante toda a vigência da licença, o cliente tem direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite que forem efetivamente desenvolvidas e oficialmente disponibilizadas, sem pagamento adicional (correções/segurança, melhorias, novas funcionalidades, novas releases/versões principais, ODS/XLSX, Dashboard desktop/mobile e demais componentes oficiais). Mudança de numeração/arquitetura/interface/tecnologia não é considerada automaticamente produto novo; produtos independentes não estão incluídos. Não há obrigação de periodicidade/quantidade mínima nem de desenvolvimento; sem novas atualizações, o cliente continua usando a última versão licenciada. Suporte técnico personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos.
- Dependências de terceiros no produto: **openpyxl 3.1.5 (MIT)** e **et_xmlfile 2.0.0 (MIT)**, vendorizados em `01_PRODUCAO/KORVETLIA_SUITE/generators/_vendor/` com licenças preservadas; usados apenas no gerador/CLI, não são exigidos para abrir as planilhas. LibreOffice é usado opcionalmente para conversão/ODS/PDF e não é redistribuído. Consulte `04_DOCUMENTACAO/engenharia/LICENCAS-DE-TERCEIROS.md`.
- O License Manager (Rust) possui notices próprios em seu repositório; nenhuma chave privada, banco administrativo ou código administrativo interno é distribuído no pacote do cliente.

**KORVETLIA SUITE — Gestão Empresarial Integrada.**  
Contato oficial: **jonathandebritolabs@gmail.com**  
**PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.**
