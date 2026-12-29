# Segurança — 0.3.0

## 1. Superfície de ataque e controles implementados

| Controle | Implementação | Evidência |
|---|---|---|
| Escuta apenas local | `Server::http("127.0.0.1:<porta>")`; não há opção de bind em `0.0.0.0` | `server.rs`, `main.rs` |
| CSP restritiva na UI | `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'` aplicada a **todas** as respostas (inclusive API) | smoke.sh (checagem de cabeçalhos) |
| Cabeçalhos de segurança | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy: camera=(), microphone=(), geolocation=()` | `server.rs::send_response` |
| Sem CORS permissivo | Nenhum cabeçalho `Access-Control-Allow-Origin`; a UI é servida da mesma origem | `server.rs` |
| Sem recursos remotos | UI embutida no binário; sem CDN, fontes externas, imagens remotas, analytics ou telemetria | `static_assets.rs`, `index.html`, build Vite |
| SQL parametrizado | Valores sempre via `params!`/`params_from_iter`; nomes de tabela/coluna vêm exclusivamente dos metadados estáticos (`entities.json`) ou de listas validadas contra `PRAGMA table_info` | `entities.rs`, `domain.rs`, `library.rs` |
| Sem injeção de shell | Nenhum uso de `sh -c`/`cmd`; `uol-agent` é executado com `Command::new(path).args([...])` | `license.rs` |
| Limite de corpo | 2 MiB para JSON em geral; 32 MiB para `/api/entities/:entity/import`; excedente → **413** | `server.rs` |
| Validação de entrada | Tipos, obrigatórios, listas de opções, datas (`chrono`), e-mail básico, IDs com padrão restrito, JSON parseado, FKs verificadas, faixas min/max em inteiros | `entities.rs::coerce_value` |
| IDs e caminhos de arquivo | `id` de backup restrito a `[A-Za-z0-9._-]{1,128}` (sem `/` ou `..`); backups só são lidos da pasta `backups/` | `backup.rs` |
| Downloads | `Content-Disposition: attachment` + tipo explícito; nomes de arquivo gerados pelo servidor | `server.rs` |
| Caminho estático | `static_assets::resolve` rejeita `..`; arquivos inexistentes com extensão retornam 404 (sem fallback para `index.html`) | `static_assets.rs` |
| Erros | Mensagens em pt-BR sem stack trace; erros de SQLite mapeados para 409/422 genéricos | `error.rs` |
| Segredos | Nenhuma chave privada, senha, token ou `.env` no repositório; `.gitignore` cobre bancos, backups e chaves | `.gitignore`, `THIRD_PARTY_NOTICES.md` |
| Dependências | 115 crates Rust + deps npm sob licenças permissivas (MIT/Apache/BSD/ISC/Zlib); nenhum GPL/AGPL; lockfiles versionados | `Cargo.lock`, `pnpm-lock.yaml`, `THIRD_PARTY_NOTICES.md` |
| Rede de saída | Nenhum cliente HTTP no binário; processos externos opcionais: `uol-agent` legado (local) e `soffice` (LibreOffice local, apenas exportação ODS) | `Cargo.toml`, `workbook.rs` |
| Ativação local | Serial KVS1 validado com Ed25519/keyring público; ativação gravada em `activation.json` 0600 | `serial.rs`, `license.rs`, `tests/serial_activation.rs` |
| Backup/restauração | SHA-256 + `integrity_check` + cópia pré-restauração + confirmação explícita | `tests/backup.rs` |
| Atualizador | Verificação Ed25519 + SHA-256; modo `desativada` sem rede | `tests/updater.rs` |

## 2. Riscos residuais e limitações (declarados)

1. **Sem autenticação/autorização.** Qualquer processo ou página no mesmo dispositivo que consiga acessar `127.0.0.1:<porta>` pode chamar a API (incluindo exportar/restaurar/excluir). Mitigações parciais: bind local, CSP `connect-src 'self'` (impede que a própria UI seja usada como proxy por scripts injetados), ausência de CORS. Não há proteção contra outro programa local malicioso — modelo de ameaça: estação de trabalho single-user. Para multiusuário/rede, seria necessário token de sessão, TLS e escuta controlada.
2. **`style-src 'unsafe-inline'`.** Necessário para estilos inline do React/ECharts; scripts permanecem restritos a `'self'`.
3. **Sem criptografia em repouso.** Banco SQLite e backups ZIP não são criptografados; proteja o sistema de arquivos/usuário do SO.
4. **Sem rate limiting ou timeout no `uol-agent`.** Um agente que trave segura a thread daquela requisição.
5. **Auditoria sem assinatura.** `audit_log` fica no mesmo banco e pode ser alterado por quem tiver acesso ao arquivo.
6. **Dados pessoais em backups/exports.** CSV/JSON/ZIP contêm dados cadastrais; trate-os conforme a LGPD (ver `PRIVACY.md`).
7. **Dependências transitivas.** Vulnerabilidades futuras em crates/pacotes devem ser acompanhadas com `cargo audit`/`pnpm audit` (não executados nesta passada; sem rede de atualização automática).
8. **Testes.** Não houve pentest, fuzzing ou revisão externa de segurança nesta versão.

## 3. Boas práticas operacionais recomendadas
- Executar o app com usuário comum (nunca root) e com permissões restritas no diretório de dados (`chmod 700`).
- Não expor a porta via proxy reverso/túnel sem camada de autenticação própria.
- Fazer backup antes de importações/restaurações e guardar cópias fora da máquina quando aplicável.
- Manter `KORVETLIA_UOL_AGENT` apontando apenas para binário confiável e com caminho absoluto.
