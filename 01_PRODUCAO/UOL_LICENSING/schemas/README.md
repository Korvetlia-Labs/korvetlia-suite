# Esquemas

Arquivos desta pasta:

| Arquivo | Descrição |
|---|---|
| `uol-request.schema.json` | JSON Schema (draft 2020-12) do `.uolreq` (`uol-request` v1) |
| `uol-license.schema.json` | JSON Schema do `.uollic` (`uol-license` v1), incluindo payload e bloco de assinatura |
| `uol-state.schema.json` | JSON Schema do `.uolstate` (`uol-state` v1) |
| `uol-backup.schema.json` | JSON Schema do `.uolbackup` (`uol-backup` v1) |
| `uol-report.schema.json` | JSON Schema do `.uolreport` (`uol-report` v1) |
| `uol-keyring.schema.json` | JSON Schema do keyring público (`uol-keyring` v1) |
| `sqlite-schema.sql` | DDL SQLite versão 1 aplicado por `uol-storage` (fonte única: incluído em tempo de compilação) |

Os JSON Schemas descrevem a **estrutura** dos arquivos. Regras semânticas
adicionais são aplicadas pelo código (`uol-protocol`, `uol-core`,
`uol-storage`), entre elas:

- hashes calculados sobre o JSON canônico `uol-canon-v1`
  (`request_sha256`, `payload_sha256`, `content_sha256`, `manifest_sha256`);
- assinatura Ed25519 sobre `canonical(payload)` e igualdade dos `key_id`;
- `key_id` derivado da chave pública;
- `row_count == rows.length`;
- `expires_at` estritamente posterior a `issued_at` quando não nulo (compatibilidade/legado/testes; novas licenças comerciais são vitalícias com `expires_at: null`);
- `key_id` do keyring correspondente à chave pública e `key_id` único;
- `content_sha256` e `manifest_sha256` verificados antes de qualquer uso.

O `sqlite-schema.sql` é embutido no crate `uol-storage` via `include_str!` e
aplicado dentro de uma transação; a versão fica registrada em
`schema_migrations`. Os PRAGMAs de conexão (`foreign_keys=ON`,
`journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout`) são aplicados pela
aplicação a cada conexão.
