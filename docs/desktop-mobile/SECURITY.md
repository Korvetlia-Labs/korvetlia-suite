# Segurança — Korvetlia Suite Dashboard 0.3.0 (30/12/2026)

## 1. Controles implementados

| Controle | Implementação | Evidência |
|---|---|---|
| Escuta apenas local | `127.0.0.1:<porta efêmera>` em desktop e mobile; sem opção `0.0.0.0` | `server.rs`, `desktop/src-tauri/src/lib.rs` |
| Autenticação local por sessão | Token de 256 bits por processo (`getrandom`), obrigatório em `/api/*` exceto `/api/health`, via `X-Korvetlia-Token` ou cookie `kv_session` (`HttpOnly`, `SameSite=Strict`); injetado em `<meta name="korvetlia-token">` | `server.rs`, `server::security_tests`, smoke (401 sem token) |
| Host/Origin locais | Rejeita `Host`/`Origin` não locais (403) — mitiga DNS rebinding/CSRF | `server.rs` |
| CSP restritiva | `default-src 'self'; script-src 'self'; ...; connect-src 'self'; object-src 'none'; frame-ancestors 'none'` em todas as respostas | `server.rs`, smoke |
| Cabeçalhos | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy` | `server.rs::send_response` |
| Sem CORS permissivo / sem recursos remotos | UI embutida; sem CDN, fontes, analytics ou telemetria | `static_assets.rs`, build Vite |
| SQL parametrizado | Valores via `params!`/`params_from_iter`; nomes de tabela/coluna apenas de metadados estáticos/listas validadas | `entities.rs`, `domain.rs` |
| Sem shell arbitrário | `uol-agent` executado com `Command::new(path).args(...)`; `soffice` com argumentos fixos | `license.rs`, `workbook.rs` |
| Limites de corpo | 2 MiB JSON; 32 MiB importação; 413 ao exceder | `server.rs` |
| Caminhos | IDs de backup restritos a `[A-Za-z0-9._-]{1,128}`; estáticos rejeitam `..` | `backup.rs`, `static_assets.rs` |
| Permissões de arquivos | Diretórios `0700`; banco, backups, `activation.json`, `device_identity.json`, staging/rollback do atualizador `0600` (Unix); sandbox privado em Android/iOS | `db.rs`, `backup.rs`, `license.rs`, `fingerprint.rs`, `updater.rs` |
| Segredos | Nenhuma chave privada/senha no repositório; chaves públicas em `shared/*-keyring.json`; privadas UOL/atualizador apenas em `.korvetlia-private/` (`0600`), fora dos repositórios | auditoria de segredos; `SIGNING.md` |
| Licenciamento | Serial KVS1 Ed25519 verificado offline com keyring público de produção; sem importação de `.uollic`/`.uolreq`; política vitalícia/pagamento único | `serial.rs`, `license.rs`, `tests/serial_activation.rs` |
| Backup/restauração | Snapshot `VACUUM INTO`, ZIP com manifesto/SHA-256, `integrity_check`, cópia pré-restauração, confirmação explícita | `tests/backup.rs` |
| Atualizador | Manifesto Ed25519 com chave independente da UOL, hash canônico, SHA-256/tamanho do artefato, HTTPS em produção, staging, confirmação, backup, rollback binário+banco, histórico; `desativada` sem rede | `updater.rs`, `tests/updater.rs`, `tests/updater_flow.rs` |
| Android | `allowBackup=false`; `network_security_config` com cleartext bloqueado por padrão e permitido só para `127.0.0.1`/`localhost`; sem permissão de armazenamento externo | `gen/android/.../AndroidManifest.xml`, `res/xml/network_security_config.xml` |
| iOS | `NSAllowsArbitraryLoads=false`; `NSAllowsLocalNetworking=true`; arquivos no sandbox do app | `Info.ios.plist` |
| Cadeia de suprimentos | Lockfiles (`Cargo.lock` do núcleo e do shell, `pnpm-lock.yaml`); 473 crates Rust únicos + npm + Gradle documentados em `THIRD_PARTY_NOTICES.md`; SBOM em `04_DOCUMENTACAO/engenharia/SBOM-E-DEPENDENCIAS.md` | `THIRD_PARTY_NOTICES.md` |

## 2. Criptografia em repouso — decisão técnica documentada

**Decisão:** o banco SQLite (`korvetlia.db`), os backups ZIP e os arquivos de
exportação **não são criptografados em repouso** nesta versão. A proteção é feita
por permissões do SO (`0700`/`0600`), pelo sandbox de cada app mobile e pelo
controle de acesso do usuário/sistema. Não foi adotado SQLCipher nesta rodada
porque:

1. adicionaria dependência nativa/criptográfica relevante em todas as plataformas
   (incluindo builds Android/iOS) e exigiria gestão de chave local (senha do
   usuário ou chave protegida por Keystore/Keychain) ainda não homologada;
2. sem uma fonte de chave segura, "criptografar" com chave embutida no binário
   daria falsa sensação de segurança;
3. o modelo de uso atual é single-user local, com backup/exportação sob controle
   do usuário.

**Riscos aceitos:** quem tiver acesso ao arquivo/backup (ou ao sandbox
comprometido) consegue ler os dados; backups/exportações compartilhados devem ser
protegidos pelo usuário (disco criptografado, destino seguro). Reavaliar
SQLCipher/criptografia de backup quando houver requisito multiusuário ou de
conformidade específico.

## 3. Riscos residuais e limitações

1. **API local:** token por processo e validação Host/Origin reduzem acesso de
   outros processos/páginas locais, mas não substituem autenticação multiusuário
   nem proteção contra malware com acesso ao mesmo usuário. Sem rate limiting.
2. **`style-src 'unsafe-inline'`:** exigido por estilos dinâmicos React/ECharts;
   scripts continuam restritos a `'self'`.
3. **Sem criptografia em repouso** (seção 2).
4. **Sem timeout configurável no `uol-agent` legado**; um agente que trave segura a
   requisição.
5. **Auditoria não assinada:** `audit_log` fica no mesmo banco.
6. **Atualizador:** feed/manifesto oficiais ainda não existem; a execução de
   instaladores empacotados do SO e elevação de privilégios não foi homologada.
   Chave privada do atualizador existe apenas fora do repositório e não foi usada
   para publicar releases.
7. **Assinaturas comerciais ausentes:** Authenticode, Apple, Android release
   keystore e iOS provisioning não configurados; ver `SIGNING.md`.
8. **Dispositivos móveis:** identidade de instalação é um ID aleatório persistido
   no sandbox (não usa identificadores de hardware); reinstalação/limpeza gera
   novo dispositivo. `activation.json` contém apenas dados públicos da licença
   (serial assinado), não uma chave secreta.
9. **Dependências:** `cargo audit`/`pnpm audit`/OSV e pentest/fuzzing externos não
   foram executados nesta rodada; 5 crates MPL-2.0 e `r-efi` (alternativa
   LGPL-2.1-or-later) estão documentados em `THIRD_PARTY_NOTICES.md`.
10. **Dados pessoais:** CSV/JSON/ZIP/backups contêm dados cadastrais; ver
    `PRIVACY.md` e a LGPD.

## 4. Boas práticas operacionais

- Executar como usuário comum; manter diretório de dados `0700` e backups `0600`.
- Não expor a porta local por proxy/túnel; não usar `0.0.0.0`.
- Guardar chaves privadas UOL/atualizador e certificados apenas em cofres/CI
  secrets; nunca em chats, issues ou repositórios.
- Validar hashes/assinaturas dos artefatos antes de qualquer publicação; nunca
  publicar builds não assinados como release estável.
- Fazer backup antes de importações/restaurações e manter cópias fora da máquina.
