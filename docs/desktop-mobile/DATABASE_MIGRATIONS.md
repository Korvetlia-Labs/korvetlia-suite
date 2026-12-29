# Migrações de banco — 0.1.0

## 1. Controle

Tabela `schema_migrations(version INTEGER PRIMARY KEY, name TEXT NOT NULL, applied_at TEXT NOT NULL)`. O runner (`src-tauri/src/db.rs::migrate`) lê as versões aplicadas e executa, em ordem, cada migração pendente dentro de uma **transação** (DDL + registro da versão juntos). A migração 1 cria a própria tabela de controle (idempotente via `CREATE TABLE IF NOT EXISTS`).

| Versão | Nome | Conteúdo |
|---|---|---|
| 1 | `core` | `schema_migrations`, `audit_log` + índice por data |
| 2 | `entities` | Criação de todas as tabelas físicas a partir de `shared/dashboard/entities.json` (colunas, tipos, `NOT NULL`, `UNIQUE`, FKs `ON DELETE RESTRICT`), índices automáticos em FKs/únicas e 21 índices de consulta (datas/status/chaves de junção) |
| 3 | `library_execution` | `kit_execution_items`, `kit_execution_checks` (com FKs `ON DELETE CASCADE` para a execução/item) + índices de componentes, respostas, instâncias, templates e execuções |
| 4 | `seed_catalog` | Seed idempotente (`INSERT OR IGNORE`): 21 parâmetros `CFG_*`, 6 estágios de pipeline e o catálogo embutido (16 templates, 11 kits, 72 componentes, 10 formulários, 9 checklists com 51 itens, 10 POPs, 6 briefings, 9 mensagens, 6 jornadas, 6 planos de ação, 7 manuais) |

Estado atual: **4 migrações aplicadas**, 44 tabelas, 71 índices `idx_*` (verificado no banco semeado).

## 2. PRAGMAs e ciclo de vida

- `journal_mode = WAL` (não se aplica em bancos `:memory:` usados em testes), `synchronous = NORMAL`, `foreign_keys = ON` por conexão, `busy_timeout = 5000 ms`.
- `open_database(dir)` cria o diretório, abre `<dir>/korvetlia.db`, aplica PRAGMAs e migrações.
- Restauração de backup: o banco restaurado é validado (`integrity_check`), substituído e a conexão reaberta; `migrate` roda em seguida para aplicar migrações pendentes (backup de schema anterior é atualizado sem perda).
- Seed de dados de demonstração (`demo-data`, `demo.rs`) **não** é migração: é comando CLI explícito, só roda em banco sem clientes e usa as mesmas funções de CRUD/validação.

## 3. Regras ao adicionar uma migração

1. Crie um novo par `(N, "nome")` em `MIGRATIONS` e trate `N` em `apply_migration` (nunca edite migrações já lançadas — bancos existentes não as reexecutam).
2. Prefira mudanças **aditivas** (`CREATE TABLE/INDEX IF NOT EXISTS`, `ALTER TABLE ... ADD COLUMN`); `SQLite` tem suporte limitado a `ALTER` destrutivo. Recriar tabela exige copiar dados em transação.
3. Tudo dentro da transação da migração: DDL + `INSERT INTO schema_migrations`. Erros fazem rollback e a próxima abertura tenta de novo.
4. Dados de catálogo/seed: use `INSERT OR IGNORE` com IDs estáveis para manter idempotência e rastreabilidade.
5. Se criar tabela nova com FKs, garanta que as tabelas referenciadas existam (a ordem de criação das entidades vem de `entities.json`; FKs para tabelas já criadas em migrações anteriores são seguras).
6. Atualize `tests/crud_domain.rs::migrations_are_versioned_and_seeded` (lista de versões e contagem de tabelas se mudar) e a documentação (`DATA_MODEL.md`, este arquivo, `CHANGELOG.md`).
7. Se a mudança depender de metadados, rode `python3 apps/korvetlia-suite-dashboard/scripts/extract_schema.py` e versione `shared/dashboard/entities.json`.
8. Migrações rodam em bancos de teste `:memory:` a cada teste — mantenha-as rápidas (< 50 ms).

## 4. Diagnóstico

- `GET /api/migrations` lista versões aplicadas (`version`, `name`, `applied_at`).
- `GET /api/health` inclui `schema_migrations`.
- Inspeção direta: `sqlite3 <data-dir>/korvetlia.db "SELECT * FROM schema_migrations; PRAGMA integrity_check;"` (o comando `sqlite3` é opcional; o app não depende dele).
