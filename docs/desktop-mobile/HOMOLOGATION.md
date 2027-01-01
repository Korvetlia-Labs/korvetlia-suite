# Homologação e evidências — Korvetlia Suite 0.5.0

**Data:** 2027-01-01 · **Tag:** `v0.5.0` · **Escopo:** distribuição independente (Linux, Windows, macOS, Android; IPA iOS não assinado) com integridade SHA-256 + assinatura própria Ed25519. Evidências de versões anteriores permanecem preservadas no backup local `.korvetlia-backups/` e no histórico Git; não são mais referenciadas como releases ativas.

## 1. Fontes e licenciamento v2 (KVS2 → KVR → KVA + KRL)

- **Nova chave de produção:** `key_0d4fd685edbeda4f` (ACTIVE), gerada no License Manager de produção em 2027-01-01; chaves anteriores aposentadas/removidas do keyring embutido. Keyring público embutido `shared/dashboard/kva-keyring.json` contém **somente** essa chave.
- **Migração SQLite v2:** `licenses.max_installations` (default 1, CHECK 1..100), `installation_requests`, `issuance_authorizations`, índices únicos parciais e trigger de piso de cota; licenças existentes preservadas com limite 1.
- **Atomicidade:** emissão de KVA em transação `IMMEDIATE`; falha de cota/estado não consome cota nem altera solicitação; rollback verificado por testes.
- **Revogação offline:** `POST /api/authorizations/{id}/revoke`, `GET /api/revocations/export` (KRL assinada, sequência monotônica); Dashboard rejeita rollback/adulteração e aplica estado `REVOKED`.
- **Backup/restauração:** backup criptografado cobre as novas tabelas; restauração valida hash, integridade, tabelas por versão e preserva banco anterior; backups antigos (schema 1) continuam restauráveis e migram para v2.
- **Rejeição de legado:** KVS1 retorna `LEGACY_FORMAT`; `activation.json` antigo é preservado e reportado `INVALID` (não `ACTIVE`); agentes/chaves antigos não ativam; `POST /api/license/activate-serial` retorna `LEGACY_FLOW_REMOVED`.

## 2. Testes automatizados executados localmente (2027-01-01)

| Verificação | Resultado |
|---|---|
| License Manager `cargo test --workspace` | **OK** (protocolo/core/storage/agent/license-manager; 143 testes OK, incluindo KVS2/KVR/KVA/KRL, cota, atomicidade, backup/restauração, HTTP/UI/CLI) |
| License Manager `cargo clippy --workspace --all-targets -- -D warnings` / `cargo fmt --check` | **OK** |
| Dashboard `cargo test --locked` | **OK** (inclui `kva_activation` com 7 testes de integração e 4 unitários em `kva.rs`, além de paridade, workbook, backup, atualizador, http_api) |
| Dashboard `cargo clippy --locked --all-targets -- -D warnings` / `cargo fmt --check` | **OK** |
| Frontend `pnpm build` (`tsc --noEmit && vite build`) | **OK** |
| Smoke de API + telas reais (`scripts/smoke.sh`, Chrome headless) | **69/69 API OK + 25/25 telas OK**, 0 erros de console, 0 overflow horizontal |
| ACL Tauri (`scripts/verify_acl.py`) | **OK** — origem remota local + `dialog:allow-save/open` + `fs` read/write |
| E2E License Manager ↔ Dashboard com **keyring embutido** (sem env) e banco de produção **copiado** | **18/18 OK**: KVS2 nova chave, KVR, KVA, ativação, exportação XLSX/ODS, rejeição de reuso/cota, revogação + KRL, bloqueio de exportação após revogação |
| Exportações reais | **XLSX, ODS e PDF** (vazia e com dados; ODS com mimetype OpenDocument), **CSV/JSON** de entidades, **relatórios JSON/CSV/PDF**, roundtrip de importação XLSX; erros de formato/modo/licença validados |
| Backup/restauração com nova licença | testes de storage + UI/CLI; backup antigo compatível |

## 3. Fluxo E2E com keyring embutido (produção)

O teste `apps/korvetlia-suite-dashboard/scripts/e2e_lm_dashboard.py` sobe o License Manager real sobre uma **cópia** do banco de produção (a chave privada ativa é a mesma; o banco original não é alterado) e o Dashboard real **sem `KORVETLIA_KVA_KEYRING`**, comprovando o keyring embutido:

1. LM gera KVS2 com `key_0d4fd685edbeda4f`; Dashboard mostra keyring `embutido` com somente essa chave ACTIVE.
2. Dashboard rejeita KVS1 legado; gera KVR exclusivo da instalação.
3. LM importa KVR, emite KVA individual assinada e ativa no Dashboard (`ACTIVE`, `max_installations` respeitado).
4. Exportação real XLSX/ODS funciona com a licença KVA.
5. KVA copiada para outra instalação falha (`NO_INSTALLATION`/`WRONG_INSTALLATION`); segundo KVR com o mesmo serial é bloqueado pela cota (`409`).
6. LM revoga KVA e exporta KRL assinada; Dashboard importa KRL e passa a `REVOKED`; exportação é bloqueada com `LICENSE_REQUIRED`.

## 4. Correção do seletor nativo (ACL Tauri)

- **Erro reportado:** `Não foi possível salvar o arquivo pelo seletor nativo: Command plugin:dialog|save not allowed by ACL`.
- **Causa-raiz:** janela principal carrega a UI via `WebviewUrl::External("http://127.0.0.1:<porta>")`, origem remota para o Tauri 2; a capability `default` não declarava `remote.urls`, então `dialog:save/open` e `fs` não eram autorizados.
- **Correção:** `desktop/src-tauri/capabilities/default.json`: `local:false`, `remote.urls:["http://127.0.0.1:*","http://localhost:*"]`, permissões explícitas `dialog:allow-open`, `dialog:allow-save`, `fs:allow-read-file`, `fs:allow-write-file`, mantendo `dialog:default`, `fs:default`, `core:default`. O seletor nativo continua obrigatório (sem fallback inseguro); o plugin de diálogo autoriza o arquivo escolhido no escopo fs.
- **Validação local:** `scripts/verify_acl.py` OK, smoke de API com todos os formatos/erros OK, frontend compilado. **A execução do diálogo nativo dentro de janela Tauri real depende de runtime gráfico WebKit/GTK e não pôde ser executada neste ambiente sem essas bibliotecas de sistema**; o build Tauri e o fluxo nativo são exercitados no CI de release por alvo (Linux/Windows/macOS/Android/iOS). Registrado como pendência de homologação GUI física.

## 5. Builds e plataformas (CI GitHub Actions)

- Workflow `Korvetlia Suite Commercial Release` compila Linux x86_64/ARM64 (deb/rpm/AppImage), Windows x64/ARM64 (NSIS/MSI x64), macOS Intel/Apple Silicon (DMG), Android (APK universal/por ABI + AAB assinados + smoke em emulador API 35) e iOS (app validado em simulador ARM64 + IPA não assinado).
- **Homologação física/GUI permanece pendente** para Windows/macOS e dispositivos Android/iOS reais; nada aqui é declarado como teste em hardware físico.
- **Assinaturas comerciais/lojas:** Authenticode, Developer ID/notarização, IPA assinado/App Store/TestFlight e Google Play continuam dependendo de credenciais/contas externas. Distribuição independente usa SHA-256 + assinatura Ed25519 própria.

## 6. Evidências de release

Preenchido após publicação em `FINALIZACAO-0.5.0.md` e `05_VERSOES_COMERCIAIS/v0.5.0/MANIFESTO.json`.

## 7. Publicação validada — release `v0.5.0` (2027-01-01)

- **Tag anotada:** `v0.5.0` → commit `b8b05c2a18f959e1d3af06add5b19f256e5d96c3`.
- **Workflow:** run `53152896605` — todos os jobs de build (Linux x64/ARM64, Windows x64/ARM64, macOS Intel/ARM64, Android, iOS simulador + IPA não assinado), emulador Android API 35 e assemble `success`; `publish-github-release` aprovado no environment `release` por `JonaDeBritoLabs`.
- **GitHub Release publicada:** `2027-01-01T15:08:19Z` com **46 assets** em <https://github.com/Korvetlia-Labs/korvetlia-suite/releases/tag/v0.5.0> (HTTP 200, não draft, não prerelease).
- **Pacote comercial local:** `05_VERSOES_COMERCIAIS/v0.5.0/` com os 46 assets baixados, `MANIFESTO.json`, `SHA256SUMS.txt` e `LEIA-ME.md`; `sha256sum -c` OK; `verify_release_artifacts.py --version 0.5.0 --scope independent` **OK (46 arquivos)**.
- **IPA iOS não assinado:** `korvetlia-suite-0.5.0-ios-arm64-unsigned.ipa` (11 MB) verificado (`com.korvetlia.suite`, versão `0.5.0`, sem `_CodeSignature`), HTTP 200 na release; instalável somente após assinatura Apple Developer/provisioning.
- **Website:** commit `fc52d4a` publicado no GitHub Pages (run `53156745797` `success`); HTTP 200 em index/licenciamento/compatibilidade; links apenas para `v0.5.0`, sem referências a releases antigas.
- **Remoção das releases/tags antigas:** após validação da v0.5.0, releases e tags `v0.4.0` e `v0.4.1` foram removidas do GitHub (HTTP 404); tags locais removidas; backups preservados em `.korvetlia-backups/pre-v0.5.0-20270101T140043Z/` (bundles Git, JSONs de releases antigas, `lm-prod` e chaves).
- **Updater:** `update-manifest.json` da v0.5.0 aponta apenas URLs HTTPS `v0.5.0` (6 artefatos desktop) e assinatura válida `key_ef907f5edf4ed630`.
- **Downloads locais:** AppImage 0.5.0 em `~/Downloads/korvetlia-suite-0.5.0-linux-x86_64.AppImage` com SHA-256 conferido; License Manager release 1.1.0 em `~/Downloads/korvetlia-license-manager`.


## 8. Atualização 0.6.0 — keyring sincronizado, ativação guiada e reinicialização autorizada (2027-01-01)

- **Causa raiz corrigida:** o Dashboard 0.5.0 embutia apenas `key_0d4fd685edbeda4f`, enquanto o banco operacional tinha `key_e4b04fd4247805e9` REVOKED e `key_3214d5173b4664b9` ACTIVE. Havia ainda keyrings divergentes no home (`~/Downloads/korvetlia-keyring.json` e `~/.config/korvetlia/uol-keyring.json`).
- **Reinicialização operacional autorizada:** a senha do administrador antigo não estava disponível e não foi possível desbloquear a Chave Mestra/semente de `key_3214...`. Com autorização explícita do titular para prosseguir sem a senha antiga, o diretório operacional antigo foi movido para backup arquivado em `.korvetlia-backups/pre-reinit-<timestamp>/operational-old` (banco antigo, backup `.uolbackup` e snapshot preservados; hash do banco antigo registrado) e um ambiente limpo foi inicializado pelo License Manager 1.2.0 com:
  - novo administrador `admin` com senha aleatória forte armazenada em `.korvetlia-private/operational/credentials.json` (0600, fora dos repositórios Git);
  - nova chave ACTIVE `key_995abcc12b90699f` com semente cifrada no banco;
  - `key_e4b04fd4247805e9` REVOKED;
  - `key_3214d5173b4664b9` e `key_0d4fd685edbeda4f` RETIRED como âncoras públicas históricas (sem chave privada).
- **Reset oficial validado no novo ambiente:** `reset --confirm RESET-OPERATIONAL-DATA` executado com autenticação, validou a chave ACTIVE, removeu somente auditoria antiga, preservou 1 administrador, 4 chaves, 7 configurações, 1 produto padrão e 3 migrações; segunda execução idempotente (0 licenças/clientes removidos, integridade `ok`).
- **Backup pós-reinicialização:** `.korvetlia-private/operational/backups/operacional-pos-reinit-20270101.uolbackup` (senha 0600 separada); restauração testada em diretório isolado com `integrity_check=ok`, 4 chaves, chave ativa correta, autenticação do administrador e reset pós-restauração OK; keyring exportado do restaurado é idêntico ao embutido no Dashboard.
- **Keyring público final (idêntico ao exportado pelo LM 1.2.0):** `shared/dashboard/kva-keyring.json` com `key_995abcc12b90699f` ACTIVE, `key_e4b04fd4247805e9` REVOKED, `key_3214d5173b4664b9` RETIRED e `key_0d4fd685edbeda4f` RETIRED.
- **Testes locais 0.6.0:** Dashboard `cargo test --locked` **85/85**, clippy/fmt OK, frontend `pnpm build` OK, smoke **69/69 API + 25/25 telas reais**; License Manager `cargo test --workspace` **148/148**, clippy/fmt OK; E2E real LM↔Dashboard com keyring embutido e banco operacional copiado **20/20 OK**, incluindo preview KVA sem gravar e persistência após reinício real do Dashboard.
- **Publicação validada:** tag anotada `v0.6.0` no commit `8c1f617d79da77329bb47aeba7d9fd098aa5f787`; workflow `53166059287` concluído com sucesso (todos os builds Linux x64/ARM64, Windows x64/ARM64, macOS Intel/ARM, Android, emulador API 35, iOS simulador + IPA não assinado, assemble e `publish-github-release` aprovado no environment `release` por `JonaDeBritoLabs`); GitHub Release publicada em `2027-01-01T17:07:46Z` com **46 assets**.
- **Pacote local:** `05_VERSOES_COMERCIAIS/v0.6.0/` com 46 assets, `MANIFESTO.json`, `LEIA-ME.md` e `SHA256SUMS.txt`; `sha256sum -c` OK e `verify_release_artifacts.py --version 0.6.0 --scope independent` **OK (46 arquivos)**. `v0.5.0` e `v1.0.0` preservadas; nenhuma release/tag antiga removida.
- **Website:** commit `d41ca6d` publicado no GitHub Pages (workflow `53171346945` `success`; HTTP 200 em index e licenciamento) com versão 0.6.0, capturas reais (`minha-licença`, `exportar-planilha`, `ajuda`) e validação `check_site.py` **OK (19 páginas, 17.603 verificações, 0 falhas)**. Release `v0.5.0` mantida/restaurada com 46 assets (HTTP 200) e `v0.6.0` marcada como Latest.
- **Downloads locais:** AppImage 0.6.0 em `~/Downloads/korvetlia-suite-0.6.0-linux-x86_64.AppImage` (SHA-256 `a78400dab83138fd5dcc02b1ac05238516c086f66b7b51051fb8de373e05d37c`, igual ao `SHA256SUMS.txt`); License Manager 1.2.0 em `~/Downloads/korvetlia-license-manager`.
