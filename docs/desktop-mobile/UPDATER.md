# Atualizador — Korvetlia Suite 0.4.0

> **Direito contratual preservado:** a licença comercial vigente inclui direito
> vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo
> Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas, sem
> pagamento adicional (sem obrigação de periodicidade/quantidade mínima; mudança de
> numeração/arquitetura/interface/tecnologia não cria automaticamente produto novo;
> produtos independentes não incluídos). O atualizador abaixo não cria modalidade
> de atualização paga e não exige nova ativação.

## 1. Estado real

| Capacidade | Estado | Evidência |
|---|---|---|
| Manifesto assinado (payload + hash + assinatura Ed25519) | Implementado | `src-tauri/src/updater.rs`, `tests/updater.rs` |
| Keyring público de produção **independente da UOL** | Implementado | `shared/updater-keyring.json`, `key_id=key_ef907f5edf4ed630`; privada somente em `.korvetlia-private/updater/` (fora dos repositórios, `0600`) |
| Consulta de feed HTTPS/HTTP configurável | Implementado | `KORVETLIA_UPDATER_FEED_URL`; `POST /api/updates/check`; `tests/updater_flow.rs` com servidor HTTP local |
| Verificação de assinatura, `key_id`, hash canônico e SHA-256/tamanho do artefato | Implementado | `verify_manifest`, `download_update_in`, `apply_update_in` |
| Download para staging com verificação | Implementado | `POST /api/updates/download`; arquivo só é promovido após tamanho e SHA-256 corretos |
| Confirmação explícita do usuário | Implementado | `confirm=true` obrigatório em apply e rollback; UI exige checkbox |
| Backup prévio (banco + binário) | Implementado | `backup::create_backup` + cópia `previous-target.bin` em `data_dir/updates/rollback/` |
| Instalação atômica do binário | Implementado | `replace_file_atomic`; alvo configurável por `KORVETLIA_UPDATER_INSTALL_TARGET` para testes |
| Migrações na próxima inicialização e verificação | Implementado | `open_database` executa migrações e chama `mark_startup_success` |
| Rollback de binário + banco | Implementado | `POST /api/updates/rollback` restaura binário e backup via `backup::restore_backup` |
| Histórico local | Implementado | `data_dir/updates/history.json`, `GET /api/updates/history` |
| Modos `assistida` / `manual` / `desativada` | Implementado | `KORVETLIA_UPDATER_MODE`; padrão `desativada` (zero rede) |
| Interface `/atualizacoes` | Implementado | Verificar, baixar, confirmar/aplicar, rollback, histórico e verificação criptográfica |
| Mobile | Implementado como loja oficial | `apply_update_in` retorna erro explícito em Android/iOS: atualizações via Google Play/App Store |
| Aplicação por pacote empacotado | Implementado | AppImage (substituição atômica no Linux), NSIS `/S` no Windows (backup do executável anterior + rollback), DMG no macOS (montagem somente leitura, backup do `.app`, troca atômica e rollback do bundle) |
| Assinatura própria Ed25519 (manifesto + artefatos) | Implementado | `key_ef907f5edf4ed630` (`shared/updater-keyring.json`); `.sig` por artefato gerado no assemble |
| Assinatura comercial dos instaladores | Opcional | Authenticode/Developer ID/notarização quando os secrets existirem; ausência não bloqueia a distribuição independente (avisos SmartScreen/Gatekeeper documentados) |
| Feed/release oficiais | Publicado via GitHub Release (environment protegido `release`) | URLs HTTPS do release oficial no manifesto assinado; mobile atualiza por loja/APK manual |

## 2. Variáveis de ambiente

| Variável | Valores / uso | Padrão |
|---|---|---|
| `KORVETLIA_UPDATER_MODE` | `assistida`, `manual`, `desativada` (aliases `desligada`, `off`) | `desativada` |
| `KORVETLIA_UPDATER_FEED_URL` | URL HTTPS do manifesto JSON assinado (`http://` aceito somente em loopback para testes) | vazio (sem rede) |
| `KORVETLIA_UPDATER_PUBLIC_KEY` | Chave pública Ed25519 em hex (64) ou base64 (32 bytes) — **somente testes/CI** | keyring de produção embutido |
| `KORVETLIA_UPDATER_INSTALL_TARGET` | Caminho alternativo do binário alvo (testes/homologação) | executável atual |

- `desativada`: nenhuma chamada de rede; `check` retorna `result=desativada`.
- `manual`: permite consultar e ver o link/artefato, mas **recusa** download/aplicação automática.
- `assistida`: permite consultar, baixar para staging, aplicar com confirmação e reverter com confirmação.
- A rede só é acessada por ação explícita (`POST /api/updates/check` ou `/download`); abrir a página/consultar status não faz chamadas externas.

## 3. Rotas da API local (exigem token de sessão)

| Rota | Descrição |
|---|---|
| `GET /api/updates/status` | Versão atual, modo, origem da chave pública, `feed_configured`, `network_enabled`, pendências |
| `POST /api/updates/check` | Consulta o feed, valida assinatura e retorna `disponivel`/`atualizado`/`sem_artefato`/`desativada` |
| `POST /api/updates/download` | Baixa o artefato do manifesto (corpo opcional `{manifest}`; sem ele reconsulta o feed), valida tamanho/SHA-256 e grava em staging |
| `POST /api/updates/apply` | Corpo `{confirm:true, version?}`; cria backups, substitui alvo atômico e grava estado de rollback |
| `POST /api/updates/rollback` | Corpo `{confirm:true}`; restaura binário anterior e banco pré-atualização |
| `POST /api/updates/verify` | Verifica manifesto JSON local + `artifact_sha256` opcional |
| `GET /api/updates/history` | Histórico local (até 200 eventos) |

## 4. Manifesto

```json
{
  "format": "korvetlia-update-manifest",
  "manifest_version": 1,
  "product_id": "korvetlia-suite",
  "version": "0.5.0",
  "channel": "stable",
  "published_at": "2026-12-30T12:00:00Z",
  "notes": "Notas da versão...",
  "artifacts": [
    {
      "platform": "linux",
      "arch": "x86_64",
      "url": "https://.../Korvetlia-Suite.AppImage",
      "sha256": "<64 hex>",
      "size": 12345678
    }
  ],
  "payload_sha256": "<sha256 do payload canônico>",
  "signature": { "alg": "Ed25519", "key_id": "key_ef907f5edf4ed630", "value": "<base64 64 bytes>" }
}
```

- Canonicalização: `serde_json::to_vec` do payload (campos na ordem do schema, JSON compacto UTF-8, sem `payload_sha256`/`signature`).
- `key_id = "key_" + 16 primeiros hex de SHA-256(chave pública de 32 bytes)`.
- Plataformas aceitas: `linux`, `windows`, `macos`, `android`, `ios`; arquiteturas normalizadas (`amd64`→`x86_64`, `arm64`→`aarch64`, `armv7`→`arm`, `i686`→`x86`).
- `url` deve ser `https://` em produção; `http://` é rejeitado fora de loopback (`127.0.0.1`, `localhost`, `::1`).
- Manifestos assinados são gerados com `apps/korvetlia-suite-dashboard/scripts/sign_update_manifest.py` e a chave privada do atualizador (ver `SIGNING.md`).

## 5. Fluxo e garantias

1. **Check:** busca o manifesto (limite 1 MiB), valida formato/produto/hash/assinatura/chave, seleciona artefato do SO/arquitetura e compara versão semântica numérica.
2. **Download:** só em modo `assistida`; grava em `data_dir/updates/<version>/`, arquivo `.part` com limite 512 MiB; confere tamanho e SHA-256; só então renomeia para o nome final; falha remove o `.part`.
3. **Apply:** exige `confirm=true` e versão mais nova que a instalada; revalida hash/tamanho em staging e assinatura do manifesto; grava backup consistente do SQLite e estado `applying`; aplica conforme o artefato/plataforma: AppImage/binário substituído atomicamente, instalador NSIS executado com `/S` (com restauração do executável anterior em falha), DMG macOS montado em somente leitura com backup e troca atômica do bundle `.app`; grava estado `applied`; audita e registra histórico.
4. **Startup:** na próxima inicialização o novo binário abre o SQLite, aplica migrações pendentes e `mark_startup_success` marca `verified` e registra evento no histórico.
5. **Rollback:** exige `confirm=true`; verifica SHA-256 do backup do binário; restaura alvo atômico; restaura o banco via `backup::restore_backup` (que valida integridade, migra e cria cópia pré-restauração); marca `rolled_back`; registra histórico. Nova tentativa após rollback retorna conflito.
6. **Segurança:** a chave privada do atualizador nunca é embutida no cliente; o cliente contém apenas chave pública; UOL e atualizador usam pares de chaves distintos; qualquer divergência de hash/assinatura/tamanho aborta sem alterar o alvo.

## 6. Testes

- `tests/updater.rs` (5 testes): base64/`key_id`, manifesto válido, adulterações (versão, hash, assinatura, chave errada, produto, formato, base64), hash de artefato divergente, modos/keyring e status.
- `tests/updater_flow.rs` (4 testes): fluxo completo check→download→apply→histórico→rollback com servidor HTTP local e verificação do binário + banco restaurados; manifesto adulterado/hash divergente/modos manuais/desativados; keyring de produção independente da UOL e da chave dev; verificação de inicialização (`mark_startup_success`).
- `tests/http_api.rs`: rotas de atualização em modo desativado e confirmações obrigatórias.

## 7. Publicação e limites conhecidos

- **Manifesto e assinatura:** o pipeline `dashboard-release.yml` gera o manifesto (`build_update_manifest_payload.py` + `sign_update_manifest.py`) e as assinaturas destacadas `.sig` com `UPDATER_PRIVATE_KEY_PEM` (secret cadastrado em 31/12/2026; chave independente da UOL; valor nunca exibido). O preflight exige apenas keystore Android + chave do atualizador; certificados comerciais e lojas são opcionais.
- **Feed HTTPS oficial:** aponta para a GitHub Release oficial (`https://github.com/Korvetlia-Labs/korvetlia-suite/releases/download/v0.4.0/update-manifest.json`) e cobre AppImage (Linux x64/ARM64), NSIS (Windows x64/ARM64) e DMG (macOS Intel/Apple Silicon). O cliente só acessa a rede com `KORVETLIA_UPDATER_MODE` diferente de `desativada`, `KORVETLIA_UPDATER_FEED_URL` configurada e ação explícita do usuário.
- **Homologação:** o fluxo local (servidor HTTP + staging + apply + rollback) é coberto por testes automatizados; a aplicação real de instaladores NSIS/DMG empacotados em máquinas físicas Windows/macOS e a elevação de privilégios (quando aplicável) permanecem dependentes de homologação nesses sistemas. AppImage é substituído atomicamente sem elevação.
- **Mobile:** Android/iOS não aplicam atualização interna (`apply_update_in` recusa); Android independente atualiza instalando novo APK assinado manualmente; lojas oficiais quando configuradas.
