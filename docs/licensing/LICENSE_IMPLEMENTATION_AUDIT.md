# Auditoria da Implementação Atual de Licenciamento (Fase B)

Base: `app/infrastructure/licensing.py` (v1), `scripts/issue_license.py`,
`tests/licensing/test_licensing.py`. Commit de referência: `517bfeb`.

## O que funciona (preservar)

- Formato `korvetlia-license/1`: JSON + assinatura Ed25519 sobre serialização
  canônica (chaves ordenadas, sem o campo `signature`) — tampering detectado.
- Emissão (`issue_license`), verificação offline (`verify_license`) com
  status `VALIDA|EXPIRADA|REVOGADA|INVALIDA`.
- Identidade de dispositivo estável sem fingerprint de hardware
  (`device_identity`: machine-id hasheado ou UUID local).
- Chave privada fora do Git/binários; testes com chaves descartáveis.

## O que precisava evoluir (corrigido nesta etapa, sem reconstruir)

| Lacuna | Correção |
|---|---|
| Sem `key_id`/registro de chaves (rotação impossível) | Registro `TRUSTED_KEYS` com finalidade/estado; verificação por `key_id` com fallback p/ v1 |
| Sem separação uso×manutenção (só `expires_at`) | v2: `license_type`, `expires_at` (uso, só temporária), `maintenance_until` independente; status `MANUTENCAO_VENCIDA` não bloqueia uso/dados |
| Sem produto/edição/features estruturados | Campos v2 + `effective_features` por edição (configurável, sem preços fixados) |
| Sem identidade criptográfica por instalação | Par Ed25519 por instalação + armazenamento seguro por plataforma (`secure_storage.py`) |
| Sem ativação por arquivos (.req) | `korvetlia-activation/1` assinada pela instalação |
| Sem emissor administrativo com histórico | `scripts/issuer.py` (issue/inspect/transfer/list + ledger JSONL) |
| Sem tela de licenciamento no app | Tela Licenciamento (estado/importar/exportar solicitação) |
| Verificação só tentava a chave embutida | Resolução por `key_id`; legado v1 tenta todas as confiáveis |

## Compatibilidade preservada

- Licenças v1 emitidas continuam verificáveis (mesma canonicalização).
- `issue_license` v1 e `device_identity` permanecem disponíveis.
- A chave de desenvolvedor é registrada como `dev-…` **sem troca**:
  privada intocada, pública embutida idêntica (ver
  `DEVELOPER_KEY_PRESERVATION.md`).

## Dependências dos testes/workflows

- Testes usam chaves efêmeras geradas em memória — CI não precisa de segredos.
- Nenhum workflow referencia chaves reais de licenciamento.
