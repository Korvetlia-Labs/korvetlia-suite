# Fundação do atualizador — 0.3.0

> **Direito às atualizações:** a licença comercial vigente inclui **direito vitalício e gratuito a todas as atualizações e novas releases oficiais do mesmo Korvetlia Suite efetivamente desenvolvidas e oficialmente disponibilizadas, sem pagamento adicional** (sem obrigação de periodicidade/quantidade mínima nem de desenvolvimento; mudança de numeração/arquitetura/interface/tecnologia não cria automaticamente produto novo; produtos independentes não incluídos). O que esta build entrega é apenas a **fundação técnica** do atualizador; a verificação de rede/instalação/rollback automático permanece pendente e não cria modalidade de atualização paga.

## 1. Estado real

| Capacidade | Estado |
|---|---|
| Modelo de manifesto assinado (payload + hash + assinatura) | Implementado (`src-tauri/src/updater.rs`) |
| Canonicalização determinística do payload | Implementado |
| Verificação SHA-256 do payload e de artefato | Implementado |
| Verificação de assinatura Ed25519 + `key_id` | Implementado |
| Modos `assistida` / `manual` / `desativada` | Implementado (leitura de `KORVETLIA_UPDATER_MODE`; padrão `desativada`) |
| `GET /api/updates/status` | Implementado |
| `POST /api/updates/verify` (verificação local de manifesto JSON) | Implementado |
| Página `/atualizacoes` | Implementado (comunica que a verificação não está habilitada) |
| Consulta a GitHub Releases / servidor de atualizações | **Pendente** |
| Download e instalação de artefatos | **Pendente** |
| Rollback automático de binário | **Pendente** |

**Não existe cliente HTTP neste crate.** O modo `desativada` faz **zero** chamadas de rede (e nenhuma verificação); `assistida` e `manual` retornam `sem_rede_nesta_build` com a mensagem "Verificação de atualizações ainda não habilitada nesta build".

## 2. Modelo do manifesto (`MANIFEST_FORMAT = "korvetlia-update-manifest"`)

```json
{
  "format": "korvetlia-update-manifest",
  "manifest_version": 1,
  "product_id": "korvetlia-suite",
  "version": "0.2.0",
  "channel": "stable",
  "published_at": "2026-07-01T12:00:00Z",
  "notes": "Nova versão...",
  "artifacts": [
    { "platform": "linux", "arch": "x86_64", "url": "https://.../app.tar.gz", "sha256": "<64 hex>", "size": 12345 }
  ],
  "payload_sha256": "<sha256 hex do payload canônico>",
  "signature": { "alg": "Ed25519", "key_id": "key_<16 hex>", "value": "<base64 64 bytes>" }
}
```

- **Canonicalização:** JSON compacto UTF-8 do payload (campos na ordem do schema, sem espaços e sem `payload_sha256`/`signature`). `payload_sha256 = SHA-256(bytes canônicos)`.
- **`key_id`:** `"key_" + primeiros 16 hex de SHA-256(chave pública de 32 bytes)` — mesma convenção do protocolo UOL.
- **Assinatura:** Ed25519 sobre os bytes canônicos do payload; `value` em base64 padrão com padding.

## 3. Verificações realizadas (`verify_manifest`)

1. `format == "korvetlia-update-manifest"`, `manifest_version == 1`.
2. `product_id == "korvetlia-suite"`.
3. `signature.alg == "Ed25519"`.
4. `payload_sha256` confere com o hash calculado do payload canônico.
5. `signature.key_id` confere com a chave pública usada.
6. Assinatura Ed25519 válida para os bytes canônicos.
7. `verify_artifact_hash`: SHA-256 do artefato baixado confere com o `sha256` declarado.
8. `verify_json` (rota de API): opcionalmente compara um `artifact_sha256` informado com algum artefato do manifesto.

Qualquer divergência retorna `valid: false` com a lista de erros (sem detalhes sensíveis).

## 4. Chaves

- **Chave de desenvolvimento** (embutida apenas para testes e para `POST /api/updates/verify`): derivada da seed fixa `[7u8; 32]` — **não é chave de produção e não valida releases reais**. `status_json().verification.public_key_source` reporta `"dev"`.
- **Chaveconfigurável:** `KORVETLIA_UPDATER_PUBLIC_KEY` (64 caracteres hex = 32 bytes) substitui a chave de desenvolvimento; `public_key_source` passa a `"env"`.
- **Nenhuma chave privada** é armazenada no repositório ou no binário; a assinatura em testes é feita com a seed de teste em memória.

## 5. Modos e variáveis de ambiente

| Variável | Valores | Padrão |
|---|---|---|
| `KORVETLIA_UPDATER_MODE` | `assistida`, `manual`, `desativada` (aliases: `desligada`, `off`) | `desativada` |
| `KORVETLIA_UPDATER_PUBLIC_KEY` | hex de 32 bytes | chave de desenvolvimento |

`GET /api/updates/status` retorna: `current_version` (`0.3.0`), `product_id`, `mode`, `mode_source` (`env`/`padrao`), `supported_modes`, `network_enabled: false`, `update_check_enabled: false`, `message`, `check` (resultado de `check_for_updates`), `verification` (sha256/ed25519/public_key_id/public_key_source/note) e `pending` (itens ainda não implementados).

## 6. Testes (`tests/updater.rs`, 5 testes)

- base64 roundtrip e `key_id` no formato UOL;
- manifesto válido assinado com chave de desenvolvimento → `valid: true`;
- adulterações: versão trocada (hash + assinatura falham), hash recalculado sem reassinar (assinatura falha), assinatura corrompida, chave errada (`key_id` desconhecido + assinatura inválida), produto diferente, formato inválido, assinatura não-base64;
- hash de artefato divergente (direto e via `verify_json`);
- modos: `desativada` → `Desativada` sem trabalho; `assistida`/`manual` → `SemRedeNestaBuild`; `status_json` com `network_enabled=false` e mensagem honesta.

## 7. Próximos passos (pendentes)
1. Cliente HTTP opt-in com validação TLS e configuração de URL do feed (ex.: GitHub Releases API).
2. Fluxo `assistida`: baixar manifesto → verificar assinatura/hash → baixar artefato para pasta temporária → verificar SHA-256 → exibir confirmação → instalar.
3. Keyring de produção (troca da chave pública via build/assinatura de release) e rotação de chaves.
4. Assinatura de código dos instaladores por plataforma e estratégia de rollback (ver `ROLLBACK.md`).
