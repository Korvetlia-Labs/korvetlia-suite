# Segurança — Korvetlia Suite Dashboard 0.4.0 (30/12/2026)

## 1. Controles implementados

| Controle | Implementação | Evidência |
|---|---|---|
| Escuta apenas local | `127.0.0.1:<porta efêmera>` em desktop e mobile; sem opção `0.0.0.0` | `server.rs`, `desktop/src-tauri/src/lib.rs` |
| Autenticação local por sessão | Token de 256 bits por processo (`getrandom`), obrigatório em `/api/*` exceto `/api/health`, via `X-Korvetlia-Token` ou cookie `kv_session` (`HttpOnly`, `SameSite=Strict`); injetado em `<meta name="korvetlia-token">` | `server.rs`, `server::security_tests`, smoke (401 sem token) |
| Rate limiting da API local | Janela deslizante global em `/api/*`: 300 requisições/10 s por processo; excedente retorna `429` JSON + `Retry-After` | `RateLimiter`, `server::security_tests::rate_limiter_*`, `tests/http_api.rs::http_rate_limit_returns_429_and_retry_after` |
| Host/Origin locais | Rejeita `Host`/`Origin` não locais (403) — mitiga DNS rebinding/CSRF | `server.rs` |
| CSP restritiva | `default-src 'self'; script-src 'self'; ...; connect-src 'self'; object-src 'none'; frame-ancestors 'none'` em todas as respostas | `server.rs`, smoke |
| Cabeçalhos | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy` | `server.rs::send_response` |
| Sem CORS permissivo / sem recursos remotos | UI embutida; sem CDN, fontes, analytics ou telemetria | `static_assets.rs`, build Vite |
| SQL parametrizado | Valores via `params!`/`params_from_iter`; nomes de tabela/coluna apenas de metadados estáticos/listas validadas | `entities.rs`, `domain.rs` |
| Validação de documentos | CPF/CNPJ com dígitos verificadores (rejeita repetidos) em clientes, leads, fornecedores, empresas e filiais; CEP com 8 dígitos (com/sem hífen) em clientes; backend rejeita com 422 estruturado | `entities.rs::{valid_cpf,valid_cnpj,valid_cep,validate_brazilian_field}`, `tests/crud_domain.rs::brazilian_documents_and_cep_are_validated_backend_side` |
| Sem shell arbitrário | `uol-agent` executado com `Command::new(path).args(...)`; nenhum comando de usuário é executado; ODS/PDF do workbook são gerados em Rust (sem `soffice`) | `license.rs`, `workbook.rs` |
| Limites de corpo | 2 MiB JSON; 32 MiB importação; 413 ao exceder | `server.rs` |
| Caminhos e ZIPs | IDs de backup restritos a `[A-Za-z0-9._-]{1,128}`; estáticos rejeitam `..`; manifesto de backup limitado a 1 MiB e banco/comprimido a 1 GiB (proteção contra ZIP bomba/arquivos gigantes) | `backup.rs::read_backup_zip`, `tests/backup.rs::malicious_oversized_backup_members_are_rejected` |
| Permissões e temporários | Diretórios `0700`; banco, backups, `activation.json`, `device_identity.json`, staging/rollback e snapshots/restauração temporários em `0600` (Unix); sandbox privado em Android/iOS; material de assinatura Android removido em `always()` no CI | `db.rs`, `backup.rs`, `license.rs`, `fingerprint.rs`, `updater.rs`, workflow mobile |
| Criptografia de backups | Opcional por senha: Argon2id (19.456 KiB, t=2, p=1) + XChaCha20-Poly1305 com nonce 24 bytes, salt 16 bytes e AAD; `db_sha256` e tamanho validados após decifrar; senha errada/adulteração rejeitadas; backups v1 sem senha continuam aceitos | `backup.rs`, `tests/backup.rs::encrypted_backup_roundtrip_rejects_wrong_password_and_tampering`, UI `/backup` |
| Segredos | Nenhuma chave privada/senha no repositório; chaves públicas em `shared/*-keyring.json`; privadas UOL/atualizador apenas em `.korvetlia-private/` (`0600`), fora dos repositórios; keystore Android somente em GitHub Actions secrets | auditoria de segredos; `check_release_readiness.py` |
| Licenciamento | KVS2 → KVR → KVA (Ed25519) verificado offline com keyring público embutido; cota finita; KVA vinculada à instalação/hardware; revogação por KRL assinada; KVS1/chaves antigas rejeitados; limites offline documentados | `kva.rs`, `license.rs`, `tests/kva_activation.rs` |
| Backup/restauração | Snapshot `VACUUM INTO`, ZIP com manifesto/SHA-256, `integrity_check`, cópia pré-restauração, confirmação explícita | `tests/backup.rs` |
| Atualizador | Manifesto Ed25519 com chave independente da UOL, hash canônico, SHA-256/tamanho do artefato, HTTPS em produção, staging, confirmação, backup, rollback binário+banco, histórico; `desativada` sem rede | `updater.rs`, `tests/updater.rs`, `tests/updater_flow.rs` |
| Android | `allowBackup=false`; `network_security_config` com cleartext bloqueado por padrão e permitido só para `127.0.0.1`/`localhost`; sem permissão de armazenamento externo; release signing configurado por secrets | `gen/android/...`, workflow mobile |
| iOS | `NSAllowsArbitraryLoads=false`; `NSAllowsLocalNetworking=true`; arquivos no sandbox do app | `Info.ios.plist` |
| Dependências | `cargo audit` (núcleo e shell) sem vulnerabilidades — apenas aviso de `chrono` não mantido; `pnpm audit --prod` sem achados após atualização de `echarts` 6.1.0 e `react-router-dom` 7.18.8; job `security-audit` no CI | `Cargo.lock`, `pnpm-lock.yaml`, `dashboard-ci.yml` |
| Cadeia de suprimentos | Lockfiles (`Cargo.lock` do núcleo e do shell, `pnpm-lock.yaml`); 479 crates Rust únicos + npm + Gradle documentados em `THIRD_PARTY_NOTICES.md`; SBOM em `04_DOCUMENTACAO/engenharia/SBOM-E-DEPENDENCIAS.md` | `generate_third_party_notices.py`, `THIRD_PARTY_NOTICES.md` |

## 2. Criptografia em repouso — estado real e decisão

**Banco SQLite ativo (`korvetlia.db`):** permanece **sem criptografia de página**
(SQLCipher não foi adotado nesta rodada). A proteção é feita por permissões do SO
(`0700`/`0600`), pelo sandbox de cada app mobile e pelo controle de acesso do
usuário/sistema. A atualização para `rusqlite` 0.44/`libsqlite3-sys` 0.41 corrigiu
a vulnerabilidade conhecida do SQLite embutido, mas não altera esse modelo.

**Backups:** podem ser criptografados opcionalmente com senha forte (Argon2id +
XChaCha20-Poly1305). A senha não é armazenada pelo app e a perda da senha torna o
backup irrecuperável. Backups sem senha (v1) continuam em texto claro dentro do ZIP
e devem ser protegidos pelo usuário (disco criptografado/destino seguro).

**Por que não SQLCipher nesta rodada:** exigiria dependência nativa/criptográfica em
todas as plataformas (Linux/Windows/macOS/Android/iOS) e gestão de chave local
(Keystore/Keychain) ainda não homologada; sem fonte de chave segura, embutir chave no
binário daria falsa sensação de segurança. Reavaliar quando houver requisito de
conformidade ou armazenamento multiusuário.

## 3. Riscos residuais e limitações

1. **API local:** token por processo, validação Host/Origin e rate limiting reduzem
   abuso local, mas não substituem autenticação multiusuário nem proteção contra
   malware com acesso ao mesmo usuário.
2. **`style-src 'unsafe-inline'`:** exigido por estilos dinâmicos React/ECharts;
   scripts continuam restritos a `'self'`.
3. **Banco ativo sem criptografia** (seção 2); backups só são criptografados se o
   usuário informar senha.
4. **Sem timeout configurável no `uol-agent` legado**; um agente que trave segura a
   requisição.
5. **Auditoria não assinada:** `audit_log` fica no mesmo banco.
6. **Atualizador:** feed/manifesto oficiais ainda não existem; a execução de
   instaladores empacotados do SO e elevação de privilégios não foi homologada.
7. **Assinaturas comerciais:** Android possui keystore de release configurado nos
   secrets (workflow assina e verifica APK/AAB); Windows Authenticode, Apple
   codesign/notarização/provisioning e chaves de loja continuam ausentes. O
   workflow `dashboard-release.yml` falha fechado enquanto faltarem segredos.
8. **Dispositivos móveis:** identidade de instalação é um ID aleatório persistido no
   sandbox (não usa identificadores de hardware); `activation.json` contém apenas
   dados públicos da licença.
9. **Fuzzing/pentest:** foram adicionados testes de entradas malformadas/limites
   (backups gigantes, senha errada/adulteração, manifesto/hash do atualizador,
   CPF/CNPJ/CEP, rate limit), mas **não houve campanha externa de fuzzing nem
   pentest**; `cargo audit` e `pnpm audit` passam (com aviso de manutenção do
   `chrono`).
10. **Dados pessoais:** CSV/JSON/ZIP/backups contêm dados cadastrais; ver
    `PRIVACY.md` e a LGPD.

## 4. Boas práticas operacionais

- Executar como usuário comum; manter diretório de dados `0700` e backups `0600`.
- Para dados sensíveis, criar backups com senha forte e guardá-la separadamente.
- Não expor a porta local por proxy/túnel; não usar `0.0.0.0`.
- Guardar chaves privadas UOL/atualizador e certificados apenas em cofres/CI
  secrets; nunca em chats, issues ou repositórios.
- Validar hashes/assinaturas dos artefatos antes de qualquer publicação; nunca
  publicar builds não assinados como release estável.
- Fazer backup antes de importações/restaurações e manter cópias fora da máquina.
