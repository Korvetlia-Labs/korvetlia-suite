# Backup e recuperação — 0.1.0

## 1. Onde ficam os arquivos

```
<data-dir>/
├── korvetlia.db            # banco SQLite ativo (WAL: korvetlia.db-wal / -shm)
└── backups/
    ├── korvetlia-backup-AAAAMMDD-HHMMSS-mmm[-n].zip
    └── pre-restore-AAAAMMDD-HHMMSS.db
```

`<data-dir>` padrão: `~/.local/share/korvetlia-suite-dashboard` (ou `$XDG_DATA_HOME/korvetlia-suite-dashboard`), configurável por `--data-dir` ou `KORVETLIA_DATA_DIR`.

## 2. Criação do backup (`POST /api/backups`, `{"label": "opcional"}`)

1. **Snapshot consistente:** `VACUUM INTO <temporário>` — inclui dados ainda no WAL e produz um arquivo SQLite íntegro e independente (funciona com o banco em uso).
2. **Manifesto:**
   ```json
   {
     "format": "korvetlia-backup", "version": 1, "product_id": "korvetlia-suite",
     "app_version": "0.1.0", "created_at": "2026-...Z", "label": "opcional",
     "db_file": "korvetlia.db", "db_sha256": "<64 hex>", "size_bytes": 123456,
     "schema_version": 4,
     "tables": { "clients": 4, "leads": 6, "orders": 5, "...": 0 }
   }
   ```
   `tables` contabiliza 13 tabelas principais (clientes, leads, pedidos, itens, compras, movimentos, títulos, liquidações, templates, instâncias, kits, execuções, documentos).
3. **ZIP (deflate):** `manifest.json` + `korvetlia.db`. Gravação em arquivo temporário na pasta `backups/` e `rename` atômico para o nome final.
4. Registro em `audit_log` (`criar_backup`).

**Tamanho/conteúdo:** o backup contém **todos** os dados do banco (CRM, ERP, financeiro, templates, kits, execuções, respostas de formulários, parâmetros, auditoria). Não contém binários, arquivos externos referenciados por caminho (`documents.arquivo_local`) nem outros backups.

## 3. Listagem e verificação

- `GET /api/backups` lê cada ZIP, extrai o manifesto **e** o banco, recalcula o SHA-256 e o tamanho; retorna `valid: true/false` e `error` quando inválido.
- `POST /api/backups/:id/verify` faz a mesma checagem para um backup específico.
- Identificadores são validados (`[A-Za-z0-9._-]{1,128}`); tentativa de path traversal retorna 400; id inexistente 404.
- Download: `GET /api/backups/:id/download` (ZIP).

## 4. Restauração (`POST /api/backups/:id/restore`, `{"confirm": true}`)

Proteções (todas implementadas):
1. **Confirmação explícita** — sem `confirm: true` retorna 422 e nada muda.
2. **Integridade do backup** — formato `korvetlia-backup`, `product_id` correto, `size_bytes` e **SHA-256** do banco conferem. Divergência → 422 e nada muda.
3. **Validação antes de tocar no banco ativo** — o banco do ZIP é gravado em arquivo temporário e submetido a `PRAGMA integrity_check` (precisa ser `ok`) e à checagem de existência de `schema_migrations`.
4. **Cópia pré-restauração** — `VACUUM INTO backups/pre-restore-<timestamp>.db` do banco atual.
5. **Troca atômica controlada** — `PRAGMA wal_checkpoint(TRUNCATE)`, conexão antiga é descartada, arquivo do backup copiado sobre `korvetlia.db`, `-wal`/`-shm` removidos, conexão reaberta com os mesmos PRAGMAs e migrações pendentes aplicadas.
6. **Auditoria** — `restaurar_backup` com o nome da cópia pré-restauração.

Resposta: `{ restored: true, backup_id, pre_restore_file, manifest, schema_migrations, restored_at }`.

Na UI (`/backup`), a restauração abre um diálogo com o resumo do backup (clientes, pedidos, títulos, execuções), exige marcar "Entendo que o banco atual será substituído…" e recarrega os dados após concluir.

## 5. Recuperação manual (se necessário)

Se o app não abrir ou o banco estiver corrompido:
1. Pare o processo.
2. Preserve `korvetlia.db*` atuais (copie para outro nome).
3. Baixe/obtenha um backup válido (ZIP com `manifest.json` + `korvetlia.db`) e extraia `korvetlia.db` para `<data-dir>/korvetlia.db` (remova `korvetlia.db-wal`/`-shm`).
4. Inicie o app; as migrações pendentes são aplicadas automaticamente. Confira em `/api/health` e `/api/backups` → "Verificar".
5. Equivalentemente, copie um `backups/pre-restore-*.db` para `korvetlia.db`.

## 6. Testes (`tests/backup.rs`, 3 testes)

- `backup_restore_roundtrip_with_pre_restore_copy`: cria backup, verifica, muta dados (exclui/cria cliente), recusa restauração sem confirmação, restaura com confirmação, confere dados restaurados, existência e conteúdo da cópia pré-restauração, auditoria e uso contínuo do banco.
- `tampered_backup_is_detected_and_not_restored`: altera o banco dentro do ZIP mantendo o manifesto → `verify` inválido, `restore` 422, dados intactos e nenhuma cópia pré-restauração criada.
- `backup_manifest_fields_are_consistent`: formato, produto, schema_version, contagens do catálogo, SHA-256 com 64 hex.

## 7. Limitações
- Backups **não são criptografados** (ZIP + SHA-256 garantem integridade, não confidencialidade). Guarde-os em local seguro.
- Sem backup agendado automático nem retenção/rotação (o usuário cria manualmente; a pasta acumula arquivos até limpeza manual).
- Restauração é tudo-ou-nada do banco; não há merge entre bancos.
- Sem backup automático antes de exclusões de registros individuais (apenas antes de importação e restauração).
