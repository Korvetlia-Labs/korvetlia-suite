# AUDITORIA GERAL — PROMPT ZERO

**Data:** 29/12/2026  
**Escopo:** três repositórios oficiais Korvetlia Suite.  
**Natureza:** auditoria técnica e documental interna; não é auditoria jurídica ou contábil independente.

## 1. Diretório principal e repositórios

Raiz: `$HOME/Documentos/Projetos/Korvetlia Suite/` (sem `.git` na raiz).

| Projeto | Diretório | Remote | Branch | `.git` | Estado inicial da working tree | Visibilidade oficial (correção vinculante) |
|---|---|---|---|---|---|---|
| Korvetlia Suite | `korvetlia-suite` | `Korvetlia-Labs/korvetlia-suite` | `main` | próprio | limpo, head `f9e249e` | **PÚBLICO** |
| License Manager | `korvetlia-suite-license-manager` | `Korvetlia-Labs/korvetlia-suite-license-manager` | `main` | próprio | limpo, head `d7ac732` | **PRIVADO** |
| Website | `korvetlia-suite-website` | `Korvetlia-Labs/korvetlia-suite-website` | `main` | próprio | limpo, head `ad65ebf` | **PÚBLICO** |

- Backups espelhos privados em `.korvetlia-backups/repos/`: `korvetlia-suite.git` (93 commits; tags `v0.1.0`, `v0.1.0-stable`, `v0.2.0`, `v1.0.0`) e `korvetlia-suite-website.git` (14 commits); `git fsck` sem erros reportados.
- O repositório antigo do produto (aplicativo Python/Kivy) foi substituído na branch principal por commit de substituição (`3bfc886`); o histórico e as tags antigas permanecem preservados, não representando a versão atual.
- A visibilidade foi ajustada conforme a **CORREÇÃO VINCULANTE** recebida nesta etapa: produto e website públicos; License Manager privado. Antes da alteração, foi feita varredura de segredos no histórico completo.

## 2. Ativos e produtos existentes

### 2.1 Korvetlia Suite (planilhas + documentação + UOL cliente)
- **Workbook oficial:** 121 abas (68 tabelas/configuração, 11 dashboards, 4 relatórios, 3 demonstrativos financeiros customizados, hub + 45 calculadoras, 7 abas institucionais/de interface), ~300 mil fórmulas nativas, 25 gráficos, 389 validações, 317 regras de formatação condicional, 1 logotipo/imagem na capa, proteção sem senha (não criptográfica).
- **Formatos:** `02_BUILD/excel/KORVETLIA-SUITE.xlsx` e `02_BUILD/libreoffice/KORVETLIA-SUITE.ods`; demonstração sintética em `02_BUILD/excel/KORVETLIA-SUITE-DEMONSTRACAO*.xlsx` e ODS.
- **Gerador/modelo:** Python (`01_PRODUCAO/KORVETLIA_SUITE/generators/kvgen/`), `data_model/schema.json`, `calculators_map.json`, openpyxl 3.1.5 + et_xmlfile 2.0.0 vendorizados (MIT).
- **CLI:** `intercambio.py` (14 modelos CSV, importação validada, exportação CSV/JSON/XLSX/ODS/PDF, backup ZIP com SHA-256 e restauração verificada).
- **UOL cliente:** adaptadores Excel VBA e LibreOffice Basic, schemas, chaves (somente documentação, sem chaves privadas), docs e testes de fluxo.
- **Versão comercial:** `05_VERSOES_COMERCIAIS/v1.0.0/` — 287 arquivos, ~29 MB; `SHA256SUMS.txt` verificado com sucesso; `SHA256SUMS.txt` = `3a084f87be03e43a390a3d3291d172926cce59290a7c0101b2080705b65d8c47`; `MANIFESTO.json` = `e70a67c18182fbde5cdd6389de708a800cae29f8b38c19f74364d62705f2be1a`. **Preservada, não modificada nesta etapa.**
- **Testes:** `03_TESTES/RELATORIO-TESTES.json` — 100/100 aprovados (206,6 s) incluindo recálculo real no LibreOffice 26.2, ODS↔XLSX, casos-limite, CLI/backup; reexecução rápida 87/87.
- **Documentação:** 29 arquivos em `04_DOCUMENTACAO/` + README/CHANGELOG/ROADMAP/PROJECT_STATUS/EULA/LICENSE-PROPRIETARIA.

### 2.2 Korvetlia Suite License Manager (repositório privado)
- Workspace Rust (6 crates + apps), SQLite, Ed25519/SHA-256/Argon2id/ChaCha20-Poly1305, UOL Core/Agent/Hardware/Protocol/Storage, UI web local embutida em pt-BR, 13 capturas reais.
- **Testes:** 124 testes Rust aprovados; `cargo fmt --check`/`clippy -D warnings` OK; `scripts/smoke-e2e.sh` = SMOKE OK (30 verificações); build release Linux (`korvetlia-license-manager` ~7,5 MB; `uol-agent` ~1,35 MB).
- **Licenças:** 135 pacotes externos no grafo completo, sem GPL/AGPL/MPL/SSPL obrigatórios; `THIRD_PARTY_NOTICES.md` próprio.
- **Limitações:** Tauri não compilado (sem Node/WebKitGTK dev); integrações VBA/Basic não executadas em runtime; Windows/macOS não testados em execução; sem chave pública de produção embutida.

### 2.3 Website (repositório público)
- 19 páginas HTML estáticas em pt-BR, CSS/JS vanilla sem CDN, logotipos originais, 7 capturas reais (workbook demo e License Manager), validador `scripts/check_site.py` com **17.210 verificações e 0 falhas**, workflow apenas de validação (sem deploy/Pages).
- Conteúdo declara corretamente limitações do produto (fiscal gerencial, folha, compatibilidade, licenciamento offline, mobile).
- Pendências identificadas: comunicação comercial explícita de preço sob negociação (a corrigir nesta etapa), páginas específicas do aplicativo Dashboard/releases/atualizações (dependem do Prompt 2), domínio oficial/sitemap, revisão jurídica profissional.

## 3. Auditoria de segurança e segredos (evidências redigidas)

| Verificação | Resultado |
|---|---|
| Arquivos sensíveis atuais/históricos (chaves, keystore, `.env`, bancos, backups) | Nenhum arquivo de chave/keystore/certificado binário encontrado no histórico dos três repos |
| Padrões de chave privada/tokens no histórico | Nenhuma ocorrência real; apenas documentação (`keys/README.md`) e teste estático (`apps/license-manager/tests/ui_static.rs`, que contém *strings de asserção*, não chaves) |
| `docs/developer/CI_SECRETS.md` (histórico antigo do produto) | Apenas nomes de secrets e procedimento; **nenhum valor real** |
| Binário `uol-agent` | Não contém chave privada; valida com keyring público; nenhuma chave pública de produção embutida |
| Repositório License Manager | Permanece privado; sem chaves privadas versionadas; dados de demo em diretório temporário |
| `git fsck` nos backups | Sem erros reportados |
| `.gitignore` | Produto e License Manager ignoram bancos, backups, `.env`, chaves; website sem artefatos sensíveis |

**Recomendação:** manter auditoria periódica de segredos e revisar permissões dos repositórios e do ambiente GitHub (billing/actions apresentou bloqueio na conta durante a etapa anterior).

## 4. Conflitos e inconsistências identificados

1. **Visibilidade:** documentos anteriores registravam produto/website como privados; a correção vinculante desta etapa define **produto e website públicos, License Manager privado**. A fonte oficial passa a ser a correção; documentos foram/serão atualizados.
2. **Preço:** documentos comerciais diziam “preços sob consulta/proposta”, mas o website não continha a frase comercial obrigatória exata. Será padronizada: “Preço e condições comerciais definidos mediante negociação. Solicite uma proposta personalizada.”
3. **Licença compartilhada e condição comercial:** EULA e política anteriores mencionavam uma licença por dispositivo sem detalhar explicitamente que planilhas e futuro Dashboard compartilham a mesma licença, e admitiam redação de licença perpétua/temporária. A condição comercial vinculante posterior define **pagamento único + licença vitalícia sem prazo de expiração**, sem mensalidade, anuidade, renovação obrigatória ou cobrança recorrente; a licença é do produto Korvetlia Suite, com `product_id` único `korvetlia-suite`, compartilhada entre as interfaces incluídas na contratação e, pela regra de 30/12/2026, utilizável nos dispositivos do titular autorizados por KVA individual, até o limite finito e configurável de instalações da licença, em Windows, Linux, macOS, Android e iOS/iPadOS.
4. **Documentos jurídicos:** havia apenas EULA, licença proprietária, termos e política comercial resumidos; faltavam contrato-base, modelos comerciais, política de PI formal, documentos de privacidade/LGPD e inventários. Criados nesta etapa.
5. **Dados cadastrais ausentes:** sem razão social, CNPJ, endereço, foro ou representante confirmados — usar placeholders e `PENDENCIAS-JURIDICAS-E-CADASTRAIS.md`.
6. **Especificação UOL externa:** continua ausente; contrato consolidado permanece como referência documentada (ver `PENDENCIAS-REFERENCIA.md`).
7. **Condição comercial superveniente (29/12/2026):** a política de preços e licença foi atualizada para pagamento único, licença vitalícia, **atualizações vitalícias e gratuitas do mesmo produto**, nova frase comercial obrigatória e documentação separada de direitos/serviços (suporte personalizado, manutenção, consultoria, treinamento e desenvolvimento sob encomenda não são automáticos). Foi criado o **Termo Particular de Licença de Uso Vitalícia** em `.docx`/`.pdf` na pasta privada local, fora dos repositórios Git, classificado como minuta para revisão jurídica. Todos os documentos ativos e o site foram alinhados; a versão congelada `v1.0.0` mantém a redação histórica e foi identificada como legado.

## 5. Conclusão da auditoria

Os três projetos estão estruturados, versionados e funcionais no escopo da v1.0.0. Não foram encontrados segredos reais no histórico. A base está apta a receber o Prompt 2 (Dashboard desktop/mobile) e a atualização institucional, observadas as pendências cadastrais/jurídicas e as limitações de ambiente (sem builds nativos multiplataforma neste ambiente).
