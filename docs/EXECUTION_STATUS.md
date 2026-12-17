# Estado de Execução — Korvetlia Suite (registro permanente)

Última atualização: 2026-12-16 (release v0.1.0 publicada) ·

> **Remote final:** `origin` da suite aponta para
> `Korvetlia-Labs/korvetlia-suite` (privado; organização). Website
> `Korvetlia-Labs/korvetlia-suite-website` (público) existe vazio e
> intocado — Gate pendente. Nenhuma release/tag criada.


Fase atual: **Fase 4 (preparação comercial)** · Próximo marco: decisão formal
do proprietário sobre o Gate (ver `docs/ACCEPTANCE_AUDIT_0.1.0.md`).

## Release 0.2.0 publicada (2026-12-17)

Tag `v0.2.0` em `34b6aee`; release estável (não pré-release) com 20 assets
(19 arquivos + SHA256SUMS), cobrindo Linux x86_64/ARM64, Windows x64/ARM64,
macOS Intel/Apple Silicon/Universal2, Android e iOS. Matriz inteira verde;
downloads reverificados (19/19). URL:
https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.2.0
As releases v0.1.0 e v0.1.0-stable permanecem intactas.

## Release estável v0.1.0-stable publicada (2026-12-16)

Tag `v0.1.0-stable` em `936e094`; release com `prerelease=false`, 9 assets
(8 pacotes + SHA256SUMS), checksums reverificados por download remoto
(8/8 SUCESSO). Inclui Linux x86_64 (AppImage/DEB/RPM), Linux ARM64
(AppImage; DEB/RPM estrutura verificada) e Windows x64 (portátil/Inno).
Não inclui macOS, Android, iOS nem Windows ARM64 (não suportados nesta
release). URL: https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.1.0-stable

## Release v0.1.0 publicada (2026-12-16, pré-release)

Tag `v0.1.0` em commit `751463d`, 17 artefatos, pré-release, checksums
validados por download remoto (17/17 SUCESSO). Auditoria individual em
`/tmp/opencode/audit_17.md`. URL:
https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.1.0

Diferença tag→main: apenas documentação (2 arquivos). Nenhum código alterado.

**Nota:** A promoção para release estável requer builds assinados
(Windows/macOS/iOS), chave de produção Ed25519 e revisão jurídica.
A pré-release v0.1.0 permanece como a versão publicada mais recente.

## Billing do Actions (recorrente, 2026-12-16)

Conta restabelecida pelo Suporte do GitHub e CI já verde em todos os builds
individuais (CI 49859898822, Linux 49846231809, Windows x64 no run
49846231998, macOS 49846231933, Android 49859899020, iOS 49846231955).
Porém, ao final de 2026-12-16 o GitHub voltou a recusar jobs no repositório
privado: "recent account payments have failed or your spending limit needs
to be increased". É ação do proprietário (billing/limite), não de código.
O site público continua publicando (minutos públicos gratuitos).

## Windows ARM64 (investigação, 2026-12-16)

Viabilidade comprovada no runner nativo `windows-11-arm`: SDL2/GLEW via
vcpkg, GStreamer 1.28 ARM64 oficial, wheel `Kivy-2.3.2-cp312-win_arm64`
gerado e testes executados. Falta validar o empacotamento final
(PyInstaller/smoke/ZIP/Inno), bloqueado pelo billing. Detalhes e
critérios em `docs/developer/WINDOWS_ARM64.md`. **Não é plataforma
declarada suportada.**

## Website (Korvetlia-Labs/korvetlia-suite-website)

Site institucional estático publicado (identidade cinza oficial, sem
telemetria/cookies). O Suite permanece privado; o site não expõe código,
modelos internos, credenciais ou downloads inexistentes.

## Continuidade final (2026-12-15, última sessão)

- **Backup da chave dev**: formato v2 autenticado (AES-256-GCM) implementado
  em `scripts/recovery/migrate_dev_key_backup.py` e **migração executada
  pelo proprietário** (frase-passe já no gerenciador; script rodado em
  terminal local): `dev_private.pem.enc.v2` existe (magic `KORBKP02`,
  600k iterações), frase errada rejeita (`InvalidTag`), fingerprint
  confere, e `BACKUP_PASSPHRASE.txt` **não está mais no disco**. Legado
  CBC preservado até aposentadoria explícita. Script aborta sem TTY sem
  tocar em nada (verificado).
- **Billing**: bloqueio global do Actions confirmado na anotação oficial
  (pagamentos/limite). CI de custo: concurrency cancel-in-progress,
  cache buildozer/NDK, retenção 14d Android/iOS. Runs novos não iniciam
  até regularização do proprietário (`docs/developer/GITHUB_ACTIONS_BILLING.md`).
- **Android/iOS**: cadeias corrigidas até as receitas/toolchain; conclusão
  dos builds depende do billing. **Windows ARM64**: bloqueio comprovado
  (`kivy_deps.gstreamer_dev` sem win_arm64) — ver auditoria dedicada.

## CI multiplataforma + ARM64 (2026-12-15, continuação)

- **Verdes repetidos em runs reais**: CI Linux, Linux x86_64 **e AArch64**
  (DEB/RPM/AppImage + smoke nativos), Windows x86_64 (EXE/portátil/Inno +
  smoke), macOS arm64 **e** x86_64 (Intel) + **Universal2 via lipo**.
- **Windows ARM64**: job nativo comprova o bloqueio — `kivy_deps.gstreamer_dev`
  sem distribuição win_arm64 (Kivy 2.3.2 não publica wheel ARM64 Windows).
- **Android**: cadeia de fixes aplicada (SDK/tools layout, skip_update,
  libtool/libltdl-dev p/ libffi, Cython do buildozer, pin python3.11
  casado); builds longos chegaram às receitas (SDL2 etc.).
- **iOS**: toolchain+projeto+build de simulador comprovados; scheme real
  descoberto dinamicamente (correção aplicada).
- **BLOQUEIO GLOBAL PONTO DE AÇÃO DO PROPRIETÁRIO**: o GitHub Actions
  passou a recusar novas execuções — *"recent account payments have
  failed or your spending limit needs to be increased"* (Billing &
  plans). Jobs nem iniciam (0 steps). Até regularizar
  billing/limite, Android/iOS não concluem; os demais estão provados.
- Novos workflows de matriz x86_64+ARM64 com `fail-fast: false`,
  artefatos por arch com inspeção (`file`/badging/ABIs/`lipo`) e checksums.

## Etapa final de segurança do licenciamento (2026-12-15, continuação)

- **Chave de desenvolvedor migrada para fora do workspace**:
  `~/.config/korvetlia/keys/dev_private.pem` (700/600), fingerprint
  `a2f6b1e3…d39a` e `key_id dev-a2f6b1e31a441905` idênticos, assinatura
  com a cópia externa `VALIDA`, suíte verde antes de remover a cópia do
  workspace. Backup criptografado AES-256 ao lado (round-trip conferido;
  frase-passe para o gerenciador do proprietário — ver preservação).
- **Android Keystore**: envelope AES-GCM (chave no Keystore via Pyjnius,
  ciphertext no filesDir). **iOS Keychain**: item `genp`
  `WhenUnlockedThisDeviceOnly` via ctypes/SecItem. Lógica testada com
  fakes; exercício em aparelho/emulador com a tela aberta não automatizado
  (limitação documentada em `docs/licensing/ANDROID_KEYSTORE.md` /
  `IOS_KEYCHAIN.md` / `PLATFORM_STORAGE_MATRIX.md`).
- Desktop: sem backend seguro ⇒ erro explícito (nunca texto puro);
  dev-file somente com opt-in. Testes: **86 passed**, ruff limpo.
- CI: Linux/Windows/macOS verdes repetidos; Android em iteração
  (deps do host p4a/libtool) e iOS com toolchain longa em execução —
  estados finais conferidos no Actions a cada push. Chave de produção
  **não gerada** (aguarda autorização expressa).

## Licenciamento comercial Ed25519 (sessão dedicada, 2026-12-15)

- **Chave de desenvolvedor preservada e comprovada**: privada em
  `licensing/keys/dev_private.pem` (600, fora do Git), pública embutida
  confere byte a byte; fingerprint `a2f6b1e3…d39a`, key_id
  `dev-a2f6b1e31a441905`. Nenhuma alteração/regen.
- Formato v2 (`korvetlia-license/2`) aditivo e compatível com v1:
  produto/edição/features/utilização×manutenção independentes, rotação por
  `key_id` sem invalidar passado. Ativação offline `.req` assinada pela
  instalação; identidade Ed25519 por instalação via armazenamento seguro
  (keyring/secret-tool/Keychain; dev-file só com opt-in explícito).
- Emissor administrativo `scripts/issuer.py` (issue/inspect/transfer/list +
  ledger JSONL sem segredos) e tela **Licenciamento** no app (39→40 módulos),
  sem bloquear dados/backup/exportação em nenhuma falha.
- Testes: **80 passed** no total (19 novos de licenciamento, incl. CLI do
  emissor em subprocesso). Chave de produção **não gerada** (decisão do
  proprietário; apenas a estrutura pronta — ver `docs/licensing/`).
- Nota de transparência: o commit `1e52f0d` (autorizado para o CI Android)
  incluiu os arquivos de código de licenciamento já escritos na árvore;
  nenhum segredo/chave foi incluído. A documentação de licenciamento
  posterior está commitada localmente e aguarda autorização de push.

## CI multiplataforma (sessão anterior, mesmo dia)

- Verdes confirmados em runs reais: **CI Linux**, **Linux** (AppImage/DEB/RPM
  + smoke), **Windows** (EXE/portátil/Inno + smoke), **macOS** (.app/DMG).
- Android/iOS: workflows corrigidos iterativamente (NDK/build-tools/spec/
  Cython/p4a); builds longos em andamento nas últimas execuções — estados
  finais devem ser conferidos no GitHub Actions antes de qualquer Gate.
  Assinaturas reais seguem gated por Secrets (ver `docs/developer/CI_*`).

## Auditoria de aceite da 0.1.0 (sessão de continuidade, 2026-12-15)

- Base conferida: `main @ 5a2592d`, árvore limpa; 39 testes reexecutados verdes.
- Matriz de 70 requisitos: **35 IT · 12 ITI · 15 IP · 1 NI (OFX) · 7 BRE**.
  Detalhe: `docs/ACCEPTANCE_MATRIX.md`; pendências: `docs/REMAINING_WORK.md`.
- Correções aplicadas (código+testes+docs): normalização na persistência,
  curva ABC, 10 serviços novos, UI 20→39 módulos com busca/editar/arquivar/
  relatórios/IO/gráfico, catálogos 30 templates/12 kits, inadimplência na
  planilha, OpenAPI, lint ruff + SBOM + SHAs no CI, benchmark.
- Suíte final: **54 passed**, ruff (E9,F) limpo, ODS recalculado no LO,
  benchmark 3.000 registros registrado (`docs/TEST_EVIDENCE.md`).
- **Recomendação técnica: NÃO aprovar o Gate integral ainda** — faltam CI
  remoto verde (push não autorizado nesta etapa), builds Win/Mac/Android/iOS,
  chave de produção e revisão jurídica. Website continua intocado.
- Estado do código: alterações **commitadas localmente, sem push**
  (aguardando autorização explícita do proprietário).

## Fase e etapa atuais

- Fase 0 (auditoria): **concluída** — ver `docs/PROJECT_AUDIT.md`.
- Fase 1 (planilha universal): **concluída e validada** no LibreOffice.
- Fase 2 (aplicativo Kivy): **concluído o núcleo** (desktop Linux validado).
- Fase 3 (integração): **concluída** (banco↔planilha↔catálogos↔licenças↔REST).
- Fase 4 (comercial/distribuição): **em andamento** — CI Linux pronto;
  builds Win/Mac/Android/iOS bloqueados por runners/credenciais (abaixo).
- Fase 5 (site): **NÃO iniciada** (aguarda Gate + aprovação). Pasta
  `korvetlia-website/` intocada, conforme especificação.

## Requisitos concluídos (implementado + testado + documentado)

- [x] Separação física: `Projetos/Korvetlia/{korvetlia-suite,korvetlia-website}`;
      Git inicializado somente na suite; pasta-mãe sem Git.
- [x] Logos oficiais preservados em `assets/brand/original/` (checksums iguais).
- [x] Benchmarking dos 15 repositórios (licença/branch reais via API);
      matriz + auditorias em `docs/benchmark/`; sem cópia de código/assets.
- [x] Contrato canônico: 78 entidades / 1.114 campos / 124 relações
      (`schema/` gerado de `app/domain/schema_def.py`; testes de contrato).
- [x] Planilha ODS+XLSX: 28 visíveis + 78 técnicas, fórmulas comuns,
      validações, DEMO removível, sem macros (`workbook/`).
- [x] SQLite: FK, WAL, transações, centavos inteiros, arquivamento lógico,
      snapshots, backup ZIP consistente com checksum, restauração testada.
- [x] CRM+ERP: clientes/lotes; pipeline; produtos/serviços/pacotes;
      orçamentos→venda; pedidos; financeiro (títulos/liquidações parciais,
      transferências neutras, competência×caixa, aportes/pro-labore);
      estoque por movimentações c/ bloqueio de saldo negativo; compras com
      recebimento parcial; agenda/OS; equipe/comissões; marketing/pós-venda;
      projetos/tarefas/metas; dashboard de KPIs.
- [x] Calculadoras (31) com Decimal + premissas/fórmulas exibidas.
- [x] Catálogos proprietários: 20 templates (campos dinâmicos) + 10 kits
      executáveis (incl. o kit de prestação de serviços da especificação).
- [x] Importação/exportação: XLSX/CSV/JSON/ZIP, anti formula-injection,
      round-trip testado.
- [x] API interna de serviços; REST local opcional 127.0.0.1 (desktop,
      testado); Connector Hub (CSV real; demais *planejados* honestos);
      webhooks com HMAC/fila local, desligados por padrão.
- [x] i18n pt-BR/en-US/es-419 (BCP-47) + pacote BR (CPF/CNPJ/CEP/UF/telefone).
- [x] Licenciamento Ed25519 `.lic` offline; chave privada de dev local e
      **ignorada pelo Git**; script de emissão documentado.
- [x] Erros catalogados com códigos permanentes; logs locais sem PII.
- [x] UI Kivy: sidebar adaptativa, topbar, dashboard, telas de entidade
      ligadas aos serviços, calculadoras, backup — build headless validado.
- [x] CI GitHub Actions (Linux): schema drift check + pytest + build da
      planilha + checksums + artefatos.
- [x] Documentação: README, EULA, licença comercial, privacidade,
      terceiros, guias de usuário/desenvolvedor/API, troubleshooting.

## Testes executados (resultados reais)

- `pytest tests -q` → **39 passed** (contratos, cálculos com valores exatos,
  unidade/validadores, fluxos de integração, licenciamento).
- `python -m app.main --check` → schema 1.0.0, integridade `ok`, 78 entidades.
- Kivy headless: build da shell + telas Dashboard/Clientes/Calculadoras OK.
- LibreOffice: conversão XLSX→ODS OK; recálculo conferido (91,666…).
- REST local: `/health`, `/dashboard`, `/entities/CLIENTES` OK (loopback).
- Backup/restore: round-trip com dados conferido.

## Builds produzidos

- `workbook/xlsx/korvetlia-suite.xlsx` (122.829 bytes)
- `workbook/ods/korvetlia-suite.ods` (56.319 bytes)
- Artefatos de CI sobem como *artifacts* do workflow (não como release).

## Plataformas testadas

| Plataforma | Estado |
|---|---|
| Linux desktop | **Testado** (app + planilha LibreOffice) |
| Windows / macOS | Não testado (sem runner) |
| Android / iOS | Não testado (sem SDK/Xcode/teste em dispositivo) |
| Excel / Sheets / ONLYOFFICE / WPS | Pendente (só validação estrutural) |

## Pendências e bloqueios externos

1. **Runners/credenciais** para Win/Mac/Android/iOS (incl. certificados
   Apple/Google e notarização) — nada inventado; ver `docs/developer/builds.md`.
2. **Chave de produção** de licenciamento: gerar par real, embutir só a
   pública; privada em cofre/Secrets do emissor.
3. **Revisão jurídica** de EULA/privacidade antes da venda.
4. **OpenAPI/SDK** da REST local quando houver consumidor externo real.
5. **Empacotamento** instaladores (AppImage/DEB/RPM/MSI/DMG/APK/AAB/IPA)
   após item 1; assinatura/SBOM quando viável.
6. **Gate de conclusão** (seção 26) aguarda aprovação do proprietário;
   somente então a Fase 5 (site) começa, no repositório público irmão.

## Riscos conhecidos

- Kivy mobile pode exigir ajustes de toolchain/performance em aparelhos reais.
- Planilha grande degrada em editores web; volumes devem migrar ao app/SQLite.
- Sincronização do arquivo SQLite por nuvem corrompe — educar no onboarding
  (já documentado em backup/importação e na UI de Configurações).

## Estado do código

Commit inicial da suite em `main` (push para o repositório **privado**
`Korvetlia-Labs/korvetlia-suite`). Nenhum segredo/chave/licença emitida,
banco local ou `.venv` versionados (`.gitignore` conferido).
