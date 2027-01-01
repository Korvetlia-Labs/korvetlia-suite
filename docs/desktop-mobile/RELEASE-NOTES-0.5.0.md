# Korvetlia Suite 0.5.0 — licenciamento offline KVS2/KVR/KVA e correção do seletor nativo

Publicado em 2027-01-01. Esta é uma release de **segurança de licenciamento**, correção de exportação e manutenção geral. Todos os dados locais e backups existentes são preservados.

## Destaques

### 1. Novo licenciamento offline por instalação (KVS2 → KVR → KVA)

- **Fim da ativação por serial KVS1 reutilizável.** O Dashboard 0.5.0 rejeita KVS1 e chaves antigas (`LEGACY_FORMAT` / `UNKNOWN_KEY`) — o keyring embutido contém apenas a chave de produção nova `key_0d4fd685edbeda4f` (ACTIVE).
- **KVS2:** serial comercial assinado pelo License Manager que identifica licença, titular, modalidade e **limite finito de instalações** (padrão 1; configurável 1..100). Não ativa sozinho.
- **KVR:** o Dashboard gera uma solicitação exclusiva da instalação (chave Ed25519 local + fingerprint `uol-hw-v1`, sem o serial comercial).
- **KVA:** o administrador importa o KVR no License Manager, valida licença ativa/cota e emite uma autorização individual assinada com Ed25519 em transação atômica. A KVA é vinculada à instalação, chave pública, hardware, licença e produto.
- **Validação local:** assinatura, hash, `key_id`, produto, licença, `installation_id`, chave pública, hardware com tolerância controlada a um componente, expiração, integridade do vínculo local e KRL de revogação — 100% offline, somente chaves públicas embutidas.
- **Cota e transferência:** reutilizar KVA em outro dispositivo/reinstalação falha; a mesma instalação não recebe duas autorizações ativas; reduzir cota abaixo das ativas é bloqueado; revogar libera cota; emissão atômica não consome cota em falha.
- **Revogação offline (KRL):** License Manager exporta lista assinada e monotônica; Dashboard importa, rejeita rollback/adulteração e passa a reportar `REVOKED`.
- **Backup/restauração** cobre as novas tabelas; restauração valida tabelas por versão de esquema e preserva o banco anterior. Migração SQLite v2 preserva licenças existentes com `max_installations=1`.
- **Limites documentados:** revogação não é instantânea sem internet; administrador local pode manipular arquivos/binário; clonagem de disco inteiro preserva identidade. Não há promessa de proteção inviolável.

### 2. Correção do seletor nativo de exportação (`plugin:dialog|save not allowed by ACL`)

- **Causa-raiz:** a janela principal carrega a UI do servidor local em `http://127.0.0.1:<porta>` via `WebviewUrl::External`, tratada como origem remota pelo Tauri 2. A capability não declarava `remote.urls`, portanto `dialog:save/open` e `fs` eram negados pela ACL.
- **Correção:** `desktop/src-tauri/capabilities/default.json` agora declara `local:false`, `remote.urls: ["http://127.0.0.1:*", "http://localhost:*"]` e permissões explícitas `dialog:allow-open`, `dialog:allow-save`, `fs:allow-read-file`, `fs:allow-write-file` (além de `dialog:default`, `fs:default`, `core:default`). O seletor nativo continua sendo usado (sem solução improvisada); o arquivo escolhido é autorizado no escopo fs pelo próprio plugin de diálogo.
- **Validação:** `scripts/verify_acl.py` + smoke de API com exportações reais XLSX/ODS/PDF (vazia e com dados), CSV/JSON de entidades, relatórios JSON/CSV/PDF, erros de formato/modo e importação roundtrip.

### 3. Dashboard e License Manager

- Nova tela **Autorizações KVA** no License Manager: importar KVR, emitir KVA, baixar/copiar `.kva`, revogar, exportar KRL, listar autorizações; limite de instalações editável na licença; serial KVS2; CLI `license serial` assinado com a chave ativa e KVS2; auditoria sem segredos.
- UI de ativação do Dashboard em 3 etapas (identificação → KVS2/KVR → KVA), importação de arquivo KVA e KRL, cópia/download de KVR pelo seletor nativo, tela Minha Licença atualizada (autorização, instalação, cota, KRL, tolerância de hardware).
- Novos documentos: licenciamento, troubleshooting, notas desta release e homologação; README com logotipo oficial.

## Plataformas e verificação

- Linux x86_64/ARM64, Windows x64/ARM64, macOS Intel/Apple Silicon, Android (APK universal/por ABI + AAB assinados) e iOS ARM64 (**IPA não assinado**; não instala diretamente sem assinatura Apple Developer/provisioning).
- Integridade: `SHA256SUMS.txt`, assinatura Ed25519 própria por arquivo (`.sig`), `update-manifest.json` assinado (`key_ef907f5edf4ed630`), SBOM CycloneDX e `THIRD_PARTY_NOTICES.md`.
- Testes locais: Dashboard Rust 82 testes (incluindo `kva_activation`), clippy/fmt sem warnings, License Manager 143 testes, E2E produção 18/18 com keyring embutido, smoke 69/69 API + 25/25 telas reais.
- Homologação física/GUI em Windows/macOS e dispositivos reais Android/iOS permanece pendente; assinaturas comerciais Authenticode/notarização e lojas Google Play/App Store continuam externas. Detalhes em `HOMOLOGATION.md`.

## Atualização a partir de 0.4.x

1. Instale a 0.5.0; a ativação antiga KVS1 não será aceita (proteção contra serial vazado).
2. No License Manager, gere o **Serial KVS2** da licença no menu Licenças.
3. No Dashboard, gere o **KVR** e envie ao administrador; importe-o no License Manager em Autorizações KVA e emita a **KVA**.
4. Importe o `.kva` no Dashboard. A licença antiga é preservada no LM com limite inicial de 1 instalação (ajuste explicitamente a cota se necessário).
