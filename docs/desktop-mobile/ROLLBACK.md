# Rollback — procedimentos e limites (0.3.0)

## 1. Rollback de dados (implementado e testado)

Toda operação de risco cria pontos de retorno:

| Operação | Ponto de retorno | Como voltar |
|---|---|---|
| Restauração de backup | `backups/pre-restore-AAAAMMDD-HHMMSS.db` (snapshot consistente do banco anterior via `VACUUM INTO`, gravado antes de substituir o arquivo) | Pare o app, copie o arquivo `pre-restore-*.db` sobre `korvetlia.db` (removendo `-wal`/`-shm`) ou use-o como base em um diretório de dados novo |
| Importação confirmada (`confirm: true`) | Backup ZIP `pre-import:<entidade>` criado antes da transação | Página **Backup → Restaurar** (ou restauração via API) |
| Backup manual | ZIP em `backups/` | Página **Backup → Restaurar** |
| Qualquer alteração antes de um marco | Backup manual | idem |

**Restauração pela UI/API (`POST /api/backups/:id/restore` com `{"confirm": true}`):**
1. valida formato/produto/tamanho/SHA-256 do ZIP;
2. testa o banco restaurado em arquivo temporário com `PRAGMA integrity_check` (precisa retornar `ok` e conter `schema_migrations`);
3. grava a cópia `pre-restore-*.db` do banco atual;
4. faz `wal_checkpoint(TRUNCATE)`, substitui o arquivo principal, remove `-wal`/`-shm`, reabre a conexão e aplica migrações pendentes (se o backup for de schema anterior);
5. registra `restaurar_backup` no `audit_log`.

**Limite importante:** o rollback restaura o banco inteiro para o instante do backup; dados criados depois do backup são perdidos (a menos que estejam na cópia `pre-restore-*.db`). Não há rollback seletivo por registro (use a lixeira/auditoria para diagnóstico; exclusões são físicas).

## 2. Rollback de aplicação (binário)

- **Não há rollback automático de binário** (o atualizador não baixa/instala versões nesta build).
- Procedimento manual: mantenha o binário anterior (ex.: `korvetlia-suite-dashboard-0.3.0`) antes de trocar de versão; pare o app, substitua o executável e reinicie com o mesmo `--data-dir`.
- Compatibilidade de banco: migrações são **aditivas** (criam tabelas/índices/seed; não removem colunas). Um binário antigo tende a continuar abrindo um banco migrado por versão mais nova, mas isso **não é garantido** para migrações futuras que alterem dados. Antes de voltar de versão, faça backup e, se necessário, restaure o backup feito antes da atualização.
- O ZIP de backup guarda `schema_version` (maior migração aplicada) no manifesto; a restauração aplica migrações pendentes ao reabrir.

## 3. Rollback de conteúdo da biblioteca (templates e kits)

- **Templates:** ao atualizar o modelo (nova versão), instâncias podem ser rebased preservando personalizações; o relatório informa as descartadas. Para voltar atrás, restaure o backup feito antes (o rebase não guarda o snapshot antigo da instância além do backup).
- **Kits:** alterações em kits personalizados são diretas no banco (sem histórico de versões anterior além do campo `changelog`). Kits integrados não são editáveis — use "Derivar". Kits com execuções não podem ser excluídos (apenas arquivados/status Arquivado).
- **Execuções:** depois de concluídas ou canceladas são imutáveis (itens não podem ser alterados). Só é possível reabrir componentes enquanto a execução está "Em andamento".

## 4. Rollback de release (quando houver atualizador)
Pendente: não há download/instalação automática nem troca de binário. O plano (documentado em `RELEASES.md`/`UPDATER.md`) inclui manter o binário anterior e validar hash/assinatura antes de qualquer troca.
