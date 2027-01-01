# RELATÓRIO FINAL — PROMPT ZERO (KORVETLIA SUITE)

**Data:** 29/12/2026  
**Escopo:** auditoria e preparação jurídica, comercial, LGPD/privacidade, segurança, propriedade intelectual, documental e institucional dos três repositórios Korvetlia Suite.  
**Natureza:** relatório interno de execução e evidências; **não é parecer jurídico nem declaração de conformidade integral**.  
**Contato oficial:** jonathandebritolabs@gmail.com · **Licença:** PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.

---

## 1. Resultado executivo

- A auditoria dos três repositórios foi executada e registrada em `AUDITORIA-GERAL.md`.
- A visibilidade oficial foi aplicada e verificada via GitHub API: `korvetlia-suite` **público**, `korvetlia-suite-website` **público**, `korvetlia-suite-license-manager` **privado** — sem outras alterações de acesso.
- A auditoria de segredos no histórico completo (commits, branches, tags) não encontrou chaves privadas, keystores, certificados ou credenciais reais nos três repositórios.
- Foram produzidos/revisados **documentos jurídicos, comerciais, de privacidade/LGPD, segurança, propriedade intelectual e SBOM**, todos em estado de rascunho/minuta/pendência — **nenhum documento está marcado como APROVADO**.
- O website institucional foi atualizado (frase comercial obrigatória, licença compartilhada, privacidade/LGPD, termos, seção de documentos legais) e validado: **19 páginas, 17.508 verificações, 0 falhas** (`python3 scripts/check_site.py`).
- A versão comercial congelada `05_VERSOES_COMERCIAIS/v1.0.0/` **não foi alterada**: `sha256sum -c SHA256SUMS.txt` OK; hashes de `SHA256SUMS.txt` e `MANIFESTO.json` idênticos aos registrados antes da etapa.
- **Pendências mantidas e explícitas:** dados cadastrais do titular, revisão jurídica profissional, pesquisa formal de marca no INPI, prazos de retenção/DPO, especificação UOL externa, builds/testes multiplataforma, Dashboard (Prompt 2), autorização para deploy do site e publicação de releases.

---

## 2. Os 30 entregáveis mínimos

| # | Entregável | Arquivo(s) / evidência | Estado |
|---|---|---|---|
| 1 | Auditoria geral dos 3 repositórios | `04_DOCUMENTACAO/governanca/AUDITORIA-GERAL.md`; `seguranca/INVENTARIO-DE-SEGREDOS-E-REPOSITORIOS.md` | Concluído |
| 2 | Pesquisa em fontes normativas oficiais | `04_DOCUMENTACAO/fontes_normativas/FONTES-CONSULTADAS.md` | Concluído (consulta registrada em 29/12/2026) |
| 3 | Inventário normativo e aplicabilidade B2B/B2C | `04_DOCUMENTACAO/fontes_normativas/INVENTARIO-NORMATIVO.md` | Concluído (rascunho) |
| 4 | Licença proprietária revisada | `LICENSE-PROPRIETARIA.md` (v0.2) | Minuta para revisão jurídica · pendente de dados cadastrais |
| 5 | EULA revisado | `EULA.md` (v0.2) | Minuta para revisão jurídica · pendente de dados cadastrais |
| 6 | Contrato de licenciamento | `04_DOCUMENTACAO/juridico/CONTRATO-BASE-DE-LICENCIAMENTO.md` | Minuta para revisão jurídica · pendente de dados cadastrais |
| 7 | Política de propriedade intelectual | `04_DOCUMENTACAO/propriedade_intelectual/POLITICA-DE-PROPRIEDADE-INTELECTUAL.md` | Minuta para revisão jurídica · pendente de dados cadastrais |
| 8 | Política de uso permitido | `04_DOCUMENTACAO/juridico/USO-PERMITIDO.md` | Minuta para revisão jurídica |
| 9 | Política de redistribuição | `04_DOCUMENTACAO/juridico/REDISTRIBUICAO.md` | Minuta para revisão jurídica |
| 10 | Engenharia reversa nos limites legais | `04_DOCUMENTACAO/juridico/ENGENHARIA-REVERSA.md` | Minuta para revisão jurídica |
| 11 | Cópias, instalação e backup | `04_DOCUMENTACAO/juridico/COPIAS-E-INSTALACAO.md` | Minuta para revisão jurídica |
| 12 | Ativação e política de dispositivos | `04_DOCUMENTACAO/juridico/ATIVACAO-E-DISPOSITIVOS.md` | Minuta para revisão jurídica · pendente de dados comerciais |
| 13 | Atualizações e suporte (jurídico) | `04_DOCUMENTACAO/juridico/ATUALIZACOES-E-SUPORTE.md` | Minuta para revisão jurídica · pendente de dados comerciais |
| 14 | Encerramento, rescisão e recuperação | `04_DOCUMENTACAO/juridico/ENCERRAMENTO-E-RECUPERACAO.md` | Minuta para revisão jurídica · pendente de dados cadastrais |
| 15 | Política comercial revisada | `04_DOCUMENTACAO/comercial/POLITICA-COMERCIAL.md` (v0.2) | Minuta para revisão jurídica · pendente de dados cadastrais |
| 16 | Condições gerais de comercialização | `04_DOCUMENTACAO/comercial/CONDICOES-GERAIS.md` | Minuta para revisão jurídica |
| 17 | Procedimento de negociação | `04_DOCUMENTACAO/comercial/PROCEDIMENTO-DE-NEGOCIACAO.md` | Rascunho operacional / minuta |
| 18 | Modelo de proposta comercial | `04_DOCUMENTACAO/comercial/MODELO-PROPOSTA-COMERCIAL.md` | Modelo / minuta |
| 19 | Modelo de orçamento | `04_DOCUMENTACAO/comercial/MODELO-ORCAMENTO.md` | Modelo / minuta |
| 20 | Modelo de pedido/contratação | `04_DOCUMENTACAO/comercial/MODELO-PEDIDO-CONTRATACAO.md` | Modelo / minuta |
| 21 | Termo de aceite | `04_DOCUMENTACAO/comercial/TERMO-DE-ACEITE.md` | Modelo / minuta |
| 22 | Termo de licenciamento | `04_DOCUMENTACAO/comercial/TERMO-DE-LICENCIAMENTO.md` | Minuta para revisão jurídica |
| 23 | Política de suporte e atualizações | `04_DOCUMENTACAO/comercial/POLITICA-DE-SUPORTE-E-ATUALIZACOES.md` + `SUPORTE.md` | Minuta para revisão jurídica · pendente de dados comerciais |
| 24 | Pacote de privacidade/LGPD | `04_DOCUMENTACAO/privacidade/` — 10 documentos: política, aviso do site, aviso de licenciamento, inventário de dados, ROPA, cookies, retenção, incidentes, direitos dos titulares e DPA | Minutas/rascunhos · pendente de dados cadastrais e definições |
| 25 | Pacote de segurança | `04_DOCUMENTACAO/seguranca/` — política de segurança, política de chaves/credenciais, procedimento de resposta a incidentes, inventário de segredos/repositórios (+ documento existente de segurança e privacidade) | Minutas/rascunhos |
| 26 | Inventário de terceiros/SBOM/licenças | `04_DOCUMENTACAO/engenharia/SBOM-E-DEPENDENCIAS.md`; `LICENCAS-DE-TERCEIROS.md`; `THIRD_PARTY_NOTICES.md` no License Manager (privado) | Rascunho — consolidar dependências do Dashboard após Prompt 2 |
| 27 | Pesquisa preliminar de marca (INPI) | `04_DOCUMENTACAO/propriedade_intelectual/RELATORIO-PESQUISA-DE-MARCA.md` | Rascunho; busca formal não realizada; sem afirmação de registro e sem ® |
| 28 | Materiais institucionais | `04_DOCUMENTACAO/comercial/MATERIAIS-INSTITUCIONAIS.md` | Rascunho institucional |
| 29 | Governança documental (índice, matriz, pendências, revisão jurídica) | `04_DOCUMENTACAO/INDICE-DE-DOCUMENTOS.md`; `governanca/MATRIZ-DE-CONSISTENCIA.md`; `governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`; `governanca/RELATORIO-DE-REVISAO-JURIDICA.md` | Concluído (rascunhos controlados) |
| 30 | Atualização do website e validação | Repositório `korvetlia-suite-website`: rodapé e páginas com frase comercial obrigatória, licença compartilhada, privacidade/LGPD, termos, seção de documentos legais; `scripts/check_site.py` seção 12; `README.md`, `CHANGELOG.md`, `docs/CONTEUDO-E-COMPLIANCE.md` atualizados. Evidência: `python3 scripts/check_site.py` → **OK — 19 páginas, 17.508 verificações, 0 falhas** | Concluído (site não publicado; revisão jurídica e domínio pendentes) |

**Documentos de governança adicionais:** `AUDITORIA-GERAL.md`, `RELATORIO-FINAL-PROMPT-ZERO.md` (este), `INDICE-DE-DOCUMENTOS.md`; raiz `EULA.md`, `LICENSE-PROPRIETARIA.md`, `README.md`, `PROJECT_STATUS.md`, `CHANGELOG.md` atualizados.

---

## 3. Evidências de verificação

| Verificação | Comando / método | Resultado |
|---|---|---|
| Visibilidade dos remotos | `gh api repos/Korvetlia-Labs/<repo> --jq .visibility` | `korvetlia-suite` = public; `korvetlia-suite-website` = public; `korvetlia-suite-license-manager` = private |
| Auditoria de segredos no histórico | `git log --all --name-only` + filtro de caminhos sensíveis; `git rev-list --all` + `git grep -I -l -E` para chaves/tokens; inspeção de `CI_SECRETS.md` histórico e teste estático | Nenhuma chave/keystore/certificado/credencial real; apenas documentação e strings de asserção em teste |
| Versão congelada v1.0.0 | `cd 05_VERSOES_COMERCIAIS/v1.0.0 && sha256sum -c SHA256SUMS.txt --quiet` | **OK** — `SHA256SUMS.txt` = `3a084f87be03e43a390a3d3291d172926cce59290a7c0101b2080705b65d8c47`; `MANIFESTO.json` = `e70a67c18182fbde5cdd6389de708a800cae29f8b38c19f74364d62705f2be1a` (inalterados) |
| Validação do website | `python3 scripts/check_site.py` (no repo do site) | **OK — 19 páginas, 17.508 verificações, 0 falhas** (seção 12: 224 verificações) |
| Frase comercial obrigatória | `grep` no produto (15 arquivos) e no site (19 páginas HTML, rodapé + CTAs) | Presente em todos os rodapés e páginas principais; nenhum preço/plano/condição fixa |
| E-mail oficial | `grep` global pelo endereço correto e pelo endereço incorreto (sem a letra “h” após “t”) | 0 ocorrências do endereço incorreto; 318+ ocorrências corretas no produto, site e docs antes desta etapa |
| Links locais do README/índice | verificação por script dos links relativos | 0 links quebrados (após criação deste relatório) |
| Suíte do produto | `python3 03_TESTES/run_tests.py` | **100/100 aprovados, 0 falhas, 230,4 s** (última reexecução em 29/12/2026 após as alterações documentais; `03_TESTES/RELATORIO-TESTES.json` atualizado) |
| Documentos legais `APROVADO` | Inspeção dos cabeçalhos/estado | Nenhum documento marcado como aprovado; todos em rascunho/minuta/pendência |
| Dados inventados | Revisão dos documentos e site | Nenhum CNPJ, razão social, endereço, preço, plano, cliente, depoimento, certificação ou registro foi inventado; placeholders `[PREENCHER — DADO NÃO INFORMADO]` usados |

> **Nota sobre a reexecução da suíte:** o resultado consolidado é 100/100 aprovados; a suíte inclui recálculo real no LibreOffice 26.2, equivalência ODS↔XLSX, casos-limite, CLI/backup e verificações estruturais. Nenhum arquivo funcional do produto ou da versão congelada foi alterado nesta etapa (apenas documentação, EULA, licença proprietária e `PROJECT_STATUS`/`README`/`CHANGELOG`).

---

## 4. Alterações de visibilidade e segurança

1. **Antes de tornar públicos** `korvetlia-suite` e `korvetlia-suite-website`, foi executada varredura no histórico completo dos três repositórios (caminhos e conteúdo), sem encontrar segredos reais.
2. `gh repo edit Korvetlia-Labs/korvetlia-suite --visibility public` aplicado; confirmado por API. `korvetlia-suite-website` já estava público e foi confirmado por API. `korvetlia-suite-license-manager` permaneceu privado e foi confirmado por API.
3. Nenhuma alteração de titularidade, permissões, colaboradores, branch protection ou segredos do GitHub foi feita.
4. Nenhum segredo foi impresso em logs; o histórico antigo do produto contém apenas o documento `CI_SECRETS.md` com **nomes** de secrets e procedimento, sem valores.
5. O License Manager não foi copiado para o repositório público; o código administrativo permanece restrito ao repositório privado.

---

## 5. Pendências (não resolvidas nesta etapa)

| Pendência | Impacto | Onde registrada |
|---|---|---|
| Dados cadastrais do titular (razão social, CNPJ/CPF, endereço, foro, representante, dados fiscais/bancários) | Bloqueia contratos, proposta final, nota fiscal e políticas definitivas | `governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md` |
| Revisão jurídica profissional de todo o pacote | Nenhum documento legal pode ser tratado como final/aprovado | `governanca/RELATORIO-DE-REVISAO-JURIDICA.md` |
| Definição do valor total e condições de pagamento de cada proposta, suporte/SLA, validade técnica, itens de atualização/suporte/manutenção incluídos por oferta e reembolso | Itens `[PREENCHER]` nos modelos e políticas; política de pagamento único, licença vitalícia e regra de uma licença do titular com autorizações KVA individuais por instalação para todos os seus dispositivos (respeitado o limite finito e configurável de instalações autorizadas por licença (KVA individual por instalação)) já definidas | `governanca/PENDENCIAS-JURIDICAS-E-CADASTRAIS.md` |
| Encarregado (DPO) formal, prazos de retenção, verificação de identidade, base legal de prospecção, avaliação de DPA/pequeno porte e transferência internacional | Documentos de privacidade permanecem minutas | `privacidade/` e pendências |
| Pesquisa formal de marca no INPI | Não usar ® nem afirmar registro; risco de conflito não avaliado | `propriedade_intelectual/RELATORIO-PESQUISA-DE-MARCA.md` |
| Especificação UOL externa ausente | Implementação segue contrato consolidado; nenhuma conformidade com documento ausente alegada | `engenharia/PENDENCIAS-REFERENCIA.md`, `licenciamento/` |
| Dashboard desktop/mobile (Prompt 2) | Fundação 0.1.0 entregue e verificada (runtime local Rust + SQLite + React; paridade parcial); paridade total com as 121 abas, shell Tauri compilado, builds multiplataforma/mobile, instaladores, assinatura de código, releases e atualizador com rede permanecem pendentes | `PROJECT_STATUS.md`, `docs/desktop-mobile/`, `PARITY_GAPS.md` |
| Dependências do Dashboard (Rust/npm) no SBOM | SBOM consolidado pendente de atualização após o app | `engenharia/SBOM-E-DEPENDENCIAS.md` |
| Ambientes não testados (Excel Desktop, OnlyOffice, WPS, mobile, Windows/macOS/Android/iOS) | Matriz de compatibilidade declara limitações; não simular builds/testes | `compatibilidade/`, `PROJECT_STATUS.md` |
| Domínio oficial, sitemap, canonical, revisão editorial final e autorização de deploy do site | Site não publicado; nenhum deploy realizado | `korvetlia-suite-website/docs/PLANEJAMENTO.md`, `ROADMAP.md` |
| Billing/spending do GitHub Actions | Workflow de validação do site não inicia (não é falha de código); validação local passa | `PROJECT_STATUS.md` |

---

## 6. Atualização vinculante — condição comercial oficial (pagamento único e licença vitalícia)

Em 29/12/2026, após a primeira consolidação do Prompt Zero, foi estabelecida a seguinte condição comercial vinculante, que **prevalece sobre qualquer redação anterior**:

- **Pagamento único + licença de uso vitalícia**, sem prazo de expiração.
- **Sem** mensalidade, anuidade, renovação periódica obrigatória ou cobrança recorrente para continuar usando a licença.
- **Sem** planos de assinatura, pacotes comerciais ou modelos de renovação automática.
- **Preço** definido individualmente por negociação, sem preço público fixo nem tabela obrigatória; cada proposta informa o **valor total exato** e as condições de pagamento antes da aceitação; o contrato registra o valor negociado e as condições; a ausência de tabela pública não significa ausência de preço.
- **Licença compartilhada** entre as interfaces/componentes incluídos na contratação (mesmo `product_id: korvetlia-suite`, mesma identidade de fabricante UOL, mesmo histórico), nos dispositivos do titular autorizados por KVA individual, até o limite finito e configurável de instalações da licença (regra atual de 30/12/2026), respeitada a licença individual e a vedação de compartilhamento/revenda/sublicenciamento.
- **Atualizações vitalícias e gratuitas:** toda licença inclui direito vitalício e gratuito a todas as atualizações e novas releases oficiais do **mesmo Korvetlia Suite** que forem efetivamente desenvolvidas e oficialmente disponibilizadas, sem pagamento adicional (correções e segurança, melhorias/novas funcionalidades, novas releases e versões principais, evoluções das planilhas ODS/XLSX, do Dashboard desktop/mobile e dos demais componentes oficiais). Mudança de numeração, arquitetura, interface ou tecnologia não é considerada automaticamente produto novo; produtos independentes não estão incluídos. Não há obrigação de periodicidade/quantidade mínima nem de desenvolvimento; sem novas atualizações, o cliente pode continuar usando a última versão licenciada, sem expiração da licença pelo decurso do tempo. O direito não pode ser reduzido, restringido ou retirado unilateralmente.
- **Serviços não automáticos:** suporte técnico personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são incluídos automaticamente nem decorrem do direito às atualizações; observa-se o art. 8º da Lei nº 9.609/1998 quanto aos serviços técnicos complementares na validade técnica da versão. Qualquer condição adicional deve ser descrita e acordada antes da contratação, sem inventar cobranças futuras.
- **Termo Particular de Licença de Uso Vitalícia:** `TERMO-LICENCA-VITALICIA-KORVETLIA-SUITE.docx` e `.pdf` gerados na pasta privada local `.korvetlia-private/comercial/contratos/` (fora dos três repositórios Git; não versionar/publicar), com campos editáveis para LICENCIANTE/LICENCIADO (PF/PJ), pagamento único, licença vitalícia, preço negociado, atualizações vitalícias gratuitas, cláusulas essenciais (PI, redistribuição, instalação/atribuição, dispositivos, dados/backup, responsabilidades, encerramento, lei aplicável) e assinaturas/testemunhas/aceite eletrônico. Classificado como **MINUTA PARA REVISÃO JURÍDICA**.
- **Frase obrigatória no website:** “Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.”

**Arquivos atualizados:** `EULA.md` (v0.4), `LICENSE-PROPRIETARIA.md` (v0.4), `04_DOCUMENTACAO/juridico/LICENCA-VITALICIA-E-SERVICOS.md` (v1.1), `ATUALIZACOES-E-SUPORTE.md` (v1.2), `CONTRATO-BASE-DE-LICENCIAMENTO.md`, `ATIVACAO-E-DISPOSITIVOS.md`, `ENCERRAMENTO-E-RECUPERACAO.md`, `USO-PERMITIDO.md`; política comercial/condições gerais/suporte (v1.2), procedimento de negociação (v1.2), modelos de proposta/orçamento/pedido/aceite/termo de licenciamento (v1.2), `SUPORTE.md`, `TERMOS-DE-USO.md`, `MATERIAIS-INSTITUCIONAIS.md`; documentação de licenciamento/UOL (nota de compatibilidade de `expires_at`/`EXPIRED`); privacidade (retenção/ROPA); governança (auditoria, pendências, revisão jurídica, matriz, este relatório, índice); site (19 páginas + validador: **17.508 verificações, 0 falhas**); Termo Particular em pasta privada local fora dos repositórios.

**Legado congelado:** `05_VERSOES_COMERCIAIS/v1.0.0/` não foi alterada e mantém a redação histórica sobre modalidade temporária em seus artefatos; isso está identificado como legado, sem efeito sobre novas contratações. Nenhum plano, assinatura, valor ou cobrança recorrente foi criado.

## 7. Conclusão

O Prompt Zero foi executado no escopo documental, jurídico (minutas), comercial, de privacidade/LGPD, segurança, propriedade intelectual e institucional, com evidências registradas, sem alterar a versão congelada `v1.0.0` e sem inventar dados. **Nenhum documento legal está aprovado** e **nenhuma conformidade jurídica integral é afirmada**. O próximo passo é a revisão jurídica profissional e o preenchimento dos dados cadastrais/comerciais pendentes, em paralelo à conclusão e validação do Prompt 2 (Dashboard), seguido da atualização final do website com capturas reais do aplicativo validado.

*Relatório interno de execução — não é parecer jurídico.*
