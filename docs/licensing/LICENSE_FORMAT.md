# Formato Oficial de Licença (.lic)

## v1 — `korvetlia-license/1` (legado, continua verificável)

Campos: `format`, `license_id`, `licensee`, `device_id`, `features`,
`issued_at`, `expires_at` (uso), `revoked`, `transfer_from`, `signature`.
Semântica legada: `expires_at` vencido ⇒ uso expirado.

## v2 — `korvetlia-license/2` (atual)

| Campo | Significado |
|---|---|
| `format` | `korvetlia-license/2` |
| `schema_version` | Versão do contrato de licenciamento (ex.: `1.0.0`) |
| `product_id` / `product_name` | `korvetlia-suite` / `Korvetlia Suite` (validação de produto) |
| `license_id` | Identificador único (ex.: `KOR-…`) |
| `licensee_id` / `licensee_reference` | ID interno / referência comercial do titular |
| `edition` | `base` \| `pro` \| `enterprise` (configurável em `EDITION_FEATURES`) |
| `features` | Funcionalidades explícitas adicionais à edição |
| `device_public_key` | Chave pública Ed25519 **da instalação** (base64 cru) |
| `device_id` | Derivado da pública da instalação (`korvetlia-inst-<fingerprint>`) |
| `issued_at` / `valid_from` | Emissão / início de validade (UTC ISO 8601) |
| `expires_at` | Fim do **uso** — somente `license_type=temporary`; perpétua ignora |
| `maintenance_until` | Fim da manutenção/atualizações/suporte (independente do uso) |
| `license_type` | `perpetual` (padrão) \| `temporary` |
| `key_id` | Identifica a chave emissora no registro `TRUSTED_KEYS` |
| `revoked` | Revogação conhecida pelo emissor (ver limitações offline) |
| `transfer_from` | `license_id` anterior em transferências/reemissões |
| `signature` | Ed25519 (base64) sobre a serialização canônica |

## Serialização e assinatura

Canônica: JSON com chaves ordenadas, separadores compactos, UTF-8, **todos**
os campos exceto `signature`. Qualquer alteração pós-assinatura invalida a
verificação. Campos desconhecidos futuros entram na assinatura (não são
confiáveis sem assinatura válida) e são ignorados por versões antigas.

## Verificação (`verify_license`)

Ordem: formato → revogada → assinatura (chave por `key_id`; legado v1 sem
`key_id` tenta todas as confiáveis) → produto → instalação (se informada)
→ datas. Status: `VALIDA`, `MANUTENCAO_VENCIDA` (uso ok), `EXPIRADA`
(só temporária/legado), `REVOGADA`, `INVALIDA`, `PRODUTO_INCOMPATIVEL`,
`INSTALACAO_INCOMPATIVEL`, `LICENCA_AUSENTE`. Resultado inclui
`usage_valid`, `maintenance_valid`, `edition` e `features` efetivas.

## Compatibilidade

- v1 continua verificável nas mesmas regras de assinatura; `expires_at`
  mantém a semântica legada; sem `maintenance_until` ⇒ sem manutenção separada.
- v2 com `license_type=perpetual` nunca expira o uso (campo zerado na emissão).
- Rotação: chaves `retired` permanecem no registro e continuam verificando
  licenças antigas (ver `KEY_MANAGEMENT.md`).
