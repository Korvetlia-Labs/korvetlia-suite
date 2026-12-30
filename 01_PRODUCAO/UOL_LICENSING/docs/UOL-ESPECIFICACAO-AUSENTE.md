# AUSÊNCIA DA ESPECIFICAÇÃO UOL EXTERNA — REGISTRO

**Data:** 29/12/2026  
**Versão:** 1.0.0

O arquivo referenciado no prompt mestre como obrigatório:

`00_REFERENCIAS/LICENCIAMENTO/UOL-ESPECIFICACAO-REFERENCIA.txt`

**não foi disponibilizado no ambiente** (verificado em `$HOME/Documentos`, nos três repositórios e nos anexos do prompt). Nenhum arquivo foi fabricado com esse nome.

## O que foi usado como referência

Os requisitos explícitos do prompt sobre o UOL (seção 13 do prompt mestre e adendo do License Manager) foram consolidados em:

- `00_REFERENCIAS/LICENCIAMENTO/UOL-CONTRATO-TECNICO.md` (cópia em `01_PRODUCAO/UOL_LICENSING/docs/UOL-PROTOCOLO.md`)
- `docs/CONTRATO-UOL.md` e `docs/UOL-PROTOCOLO.md` no repositório do License Manager
- JSON Schemas em `01_PRODUCAO/UOL_LICENSING/schemas/` e no License Manager

## O que foi implementado com base nesse contrato

- Criptografia: Ed25519, SHA-256, canonicalização `uol-canon-v1`, `key_id`, rotação (ACTIVE/RETIRED/REVOKED), fingerprints `uol-hw-v1` sem IP/MAC.
- Formatos: `.uolreq`, `.uollic`, `.uolstate`, `.uolbackup` (Argon2id + ChaCha20-Poly1305), `.uolreport`, keyring público.
- Estados: PENDING, ACTIVE, SUSPENDED, REVOKED, REPLACED, EXPIRED, CANCELLED.
- Política: uma compra = uma licença = um único serial do titular para todos os dispositivos do titular, sem limite quantitativo, em Windows/Linux/macOS/Android/iOS; licença individual não compartilhável/revendável/sublicenciável; licença comercial vitalícia (sem expiração) mediante pagamento único; Computer ID apenas informativo; `device_fingerprint="*"` + `fingerprint_algorithm="uol-any-device-v1"` para novas licenças, com legado `uol-hw-v1` aceito. O campo técnico `expires_at` permanece por compatibilidade/legado/testes.
- Banco SQLite administrativo (customers, products, licenses, activation_requests, activations, support_cases, license_events, signing_keys, administrators, audit_log) com restrições, índices e histórico append-only.
- Agent CLI, License Manager (UI local), adaptadores Excel/LibreOffice, fluxo offline de ativação.
- Testes: 124 testes Rust no repositório do License Manager, incluindo assinatura válida/adulterada, produto incorreto, fingerprint diferente, solicitação duplicada, segunda ativação, suspensão, revogação, recuperação, substituição, backup/restauração e rotação de chaves.

## Pendência

Quando a especificação oficial for entregue, confrontar este contrato item a item e corrigir divergências em **nova versão**; a v1.0.0 congelada não deve ser alterada retroativamente. **Não há declaração de conformidade com um documento que não foi fornecido.**
