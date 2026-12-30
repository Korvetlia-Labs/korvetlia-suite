import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { CheckCircle2, DatabaseBackup, Download, FileJson, HardDriveDownload, History, RotateCcw, ShieldCheck, Trash2, XCircle } from 'lucide-react';
import { api, downloadGet, errorMessage, isTauriRuntime } from '../api';
import type { BackupItem } from '../types';
import { bytesLabel, dateTimeBR } from '../lib/format';
import { useUi } from '../store';
import { Badge, Card, EmptyState, ErrorBox, Spinner } from '../components/ui';
import { Modal } from '../components/Modal';

interface BackupList { items: BackupItem[]; total: number; directory: string }

export function BackupPage() {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [label, setLabel] = useState('');
  const [password, setPassword] = useState('');
  const [creating, setCreating] = useState(false);
  const [restoreTarget, setRestoreTarget] = useState<BackupItem | null>(null);
  const [restoreConfirm, setRestoreConfirm] = useState(false);
  const [restoring, setRestoring] = useState(false);
  const [restoreResult, setRestoreResult] = useState<{ pre_restore_file: string; backup_id: string } | null>(null);
  const [checking, setChecking] = useState<string | null>(null);

  const query = useQuery({ queryKey: ['backups'], queryFn: () => api<BackupList>('/backups') });
  const items = query.data?.items ?? [];

  const nativeDownload = async (path: string, fallback: string) => {
    try {
      const res = await downloadGet(path, fallback);
      toast('success', 'Download concluído', res.savedPath ? `${res.filename} salvo em ${res.savedPath}` : res.filename);
    } catch (e) {
      toast('error', 'Download não realizado', errorMessage(e));
    }
  };

  const createBackup = async () => {
    setCreating(true);
    try {
      const res = await api<{ id: string; encrypted?: boolean; manifest: { size_bytes?: number } }>('/backups', { method: 'POST', body: { label: label.trim() || undefined, password: password.trim() || undefined } });
      toast('success', res.encrypted ? 'Backup criptografado criado' : 'Backup criado', `${res.id} (${bytesLabel(res.manifest?.size_bytes)}) — ${res.encrypted ? 'criptografado com Argon2id + XChaCha20-Poly1305' : 'verificado por SHA-256'}.`);
      setLabel('');
      setPassword('');
      await qc.invalidateQueries({ queryKey: ['backups'] });
    } catch (e) {
      toast('error', 'Não foi possível criar o backup', errorMessage(e));
    } finally {
      setCreating(false);
    }
  };

  const verify = async (b: BackupItem) => {
    setChecking(b.id);
    try {
      const res = await api<{ valid: boolean; error?: string }>(`/backups/${encodeURIComponent(b.id)}/verify`, { method: 'POST', body: { password: password.trim() || undefined } });
      if (res.valid) toast('success', 'Backup íntegro', b.encrypted ? 'Senha correta, autenticação e SHA-256 conferem.' : 'Manifesto, tamanho e SHA-256 conferem.');
      else toast('error', 'Backup inválido', res.error ?? 'Falha na verificação.');
      await qc.invalidateQueries({ queryKey: ['backups'] });
    } catch (e) {
      toast('error', 'Falha ao verificar', errorMessage(e));
    } finally {
      setChecking(null);
    }
  };

  const restore = async () => {
    if (!restoreTarget) return;
    setRestoring(true);
    try {
      const res = await api<{ restored: boolean; pre_restore_file: string; backup_id: string }>(`/backups/${encodeURIComponent(restoreTarget.id)}/restore`, { method: 'POST', body: { confirm: true, password: password.trim() || undefined } });
      setRestoreTarget(null);
      setRestoreConfirm(false);
      setPassword('');
      setRestoreResult({ pre_restore_file: res.pre_restore_file, backup_id: res.backup_id });
      toast('success', 'Banco restaurado', `Cópia de segurança do estado anterior: ${res.pre_restore_file}`);
      qc.clear();
      await qc.invalidateQueries();
    } catch (e) {
      toast('error', 'Não foi possível restaurar', errorMessage(e));
    } finally {
      setRestoring(false);
    }
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Backup e restauração</h2>
          <p>Backups consistentes do SQLite local (snapshot <code>VACUUM INTO</code>, incluindo dados do WAL) empacotados em ZIP com manifesto e SHA-256. A restauração valida o hash e o <code>integrity_check</code> antes de substituir o banco e sempre preserva uma cópia do estado anterior.</p>
        </div>
        <div className="page-intro-actions">
          <a className="btn" href="/api/export/all" download onClick={(e) => { if (isTauriRuntime()) { e.preventDefault(); void nativeDownload('/api/export/all', 'korvetlia-suite-export-all.json'); } }}><FileJson size={15} /> Exportar tudo (JSON)</a>
        </div>
      </div>

      <Card title="Criar novo backup" subtitle={query.data?.directory ? `Pasta local: ${query.data.directory}` : 'Os arquivos ficam na pasta de dados do aplicativo'}>
        <div className="backup-create">
          <div className="field grow">
            <label htmlFor="backup-label">Rótulo (opcional)</label>
            <input id="backup-label" value={label} onChange={(e) => setLabel(e.target.value)} placeholder="Ex.: antes do fechamento de junho" />
          </div>
          <div className="field grow">
            <label htmlFor="backup-password">Senha de criptografia (opcional)</label>
            <input id="backup-password" type="password" autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Deixe vazio para backup ZIP comum (v1)" />
          </div>
          <button type="button" className="btn btn-primary" onClick={createBackup} disabled={creating}>
            <DatabaseBackup size={16} /> {creating ? 'Criando backup…' : 'Criar backup agora'}
          </button>
        </div>
        <p className="hint">O que é incluído: todas as tabelas do banco (CRM, ERP, financeiro, templates, kits, execuções, parâmetros, auditoria). Com senha, o banco é cifrado com Argon2id + XChaCha20-Poly1305 e só pode ser verificado/restaurado com a mesma senha (backups v1 antigos continuam compatíveis). Guarde a senha em local seguro: ela não é armazenada pelo aplicativo. O que não é incluído: os próprios arquivos de backup e binários.</p>
      </Card>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      {restoreResult && (
        <div className="success-box">
          <CheckCircle2 size={16} /> Banco restaurado a partir de <strong>{restoreResult.backup_id}</strong>. Cópia do estado anterior salva como <strong>{restoreResult.pre_restore_file}</strong> na pasta de backups.
          <button type="button" className="btn btn-sm" onClick={() => setRestoreResult(null)}>Fechar</button>
        </div>
      )}

      <Card title="Backups disponíveis" subtitle="Ordenados do mais recente para o mais antigo; para backups criptografados, informe a senha acima antes de verificar/restaurar" actions={<button type="button" className="btn btn-sm" onClick={() => query.refetch()}><History size={13} /> Atualizar</button>}>
        {query.isLoading ? (
          <Spinner label="Lendo backups…" />
        ) : items.length === 0 ? (
          <EmptyState title="Nenhum backup ainda" hint="Crie o primeiro backup antes de atualizações, importações grandes ou mudanças de versão." />
        ) : (
          <div className="backup-list">
            {items.map((b) => {
              const m = b.manifest;
              const t = m?.tables ?? {};
              return (
                <article key={b.id} className={`backup-item ${b.valid ? '' : 'invalid'}`}>
                  <div className="backup-main">
                    <div className="tpl-card-top">
                      <Badge tone={b.valid ? 'success' : 'danger'}>{b.valid ? (b.encrypted ? 'criptografado' : 'íntegro') : 'inválido'}</Badge>
                      {b.encrypted && <Badge tone="info">Argon2id + XChaCha20-Poly1305</Badge>}
                      {m?.label && <Badge tone="neutral">{m.label}</Badge>}
                      {m?.app_version && <Badge tone="info">app v{m.app_version}</Badge>}
                    </div>
                    <h4 className="mono">{b.id}</h4>
                    <div className="backup-meta">
                      <span>Criado em {dateTimeBR((m?.created_at ?? '').replace('T', ' ').replace('Z', ''))}</span>
                      <span>{bytesLabel(b.size_bytes)}</span>
                      <span>schema v{m?.schema_version ?? '—'}</span>
                      <span>SHA-256 <code title={m?.db_sha256}>{m?.db_sha256 ? `${m.db_sha256.slice(0, 12)}…` : '—'}</code></span>
                    </div>
                    {m?.tables && (
                      <div className="backup-counts">
                        <span>Clientes <strong>{t.clients ?? 0}</strong></span>
                        <span>Pedidos <strong>{t.orders ?? 0}</strong></span>
                        <span>Títulos <strong>{t.finance_titles ?? 0}</strong></span>
                        <span>Movimentos <strong>{t.stock_movements ?? 0}</strong></span>
                        <span>Templates <strong>{t.templates ?? 0}</strong></span>
                        <span>Kits <strong>{t.kits ?? 0}</strong></span>
                        <span>Execuções <strong>{t.kit_executions ?? 0}</strong></span>
                      </div>
                    )}
                    {!b.valid && b.error && <p className="field-error">Falha de integridade: {b.error}</p>}
                  </div>
                  <div className="backup-actions">
                    <a className="btn btn-sm" href={`/api/backups/${encodeURIComponent(b.id)}/download`} download onClick={(e) => { if (isTauriRuntime()) { e.preventDefault(); void nativeDownload(`/api/backups/${encodeURIComponent(b.id)}/download`, b.file || `${b.id}.zip`); } }}><Download size={13} /> Baixar</a>
                    <button type="button" className="btn btn-sm" onClick={() => verify(b)} disabled={checking === b.id}><ShieldCheck size={13} /> {checking === b.id ? 'Verificando…' : 'Verificar'}</button>
                    <button type="button" className="btn btn-sm btn-warn" onClick={() => { setRestoreTarget(b); setRestoreConfirm(false); }} disabled={!b.valid}><RotateCcw size={13} /> Restaurar</button>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </Card>

      <Card title="Como funciona a restauração" subtitle="Proteções contra perda de dados">
        <ol className="steps-list">
          <li><HardDriveDownload size={15} /> O ZIP é aberto e o manifesto é validado (formato, produto <code>korvetlia-suite</code>, tamanho e SHA-256 do banco).</li>
          <li><ShieldCheck size={15} /> O banco restaurado é gravado em arquivo temporário e passa por <code>PRAGMA integrity_check</code> antes de qualquer alteração.</li>
          <li><History size={15} /> O banco atual é copiado para <code>backups/pre-restore-AAAAMMDD-HHMMSS.db</code> (snapshot consistente via <code>VACUUM INTO</code>).</li>
          <li><Trash2 size={15} /> Somente então o arquivo principal é substituído, os arquivos <code>-wal/-shm</code> são descartados e a conexão é reaberta com as migrações conferidas.</li>
        </ol>
        <p className="hint">Backups inválidos ou adulterados são recusados e nada é alterado. A restauração é uma ação local e irreversível dentro do app — por isso exige confirmação explícita.</p>
      </Card>

      {restoreTarget && (
        <Modal
          open
          title="Restaurar backup"
          subtitle={restoreTarget.id}
          onClose={() => { if (!restoring) { setRestoreTarget(null); setRestoreConfirm(false); } }}
          size="md"
          footer={
            <>
              <button type="button" className="btn" onClick={() => { setRestoreTarget(null); setRestoreConfirm(false); }} disabled={restoring}>Cancelar</button>
              <button type="button" className="btn btn-danger" onClick={restore} disabled={!restoreConfirm || restoring}>{restoring ? 'Restaurando…' : 'Restaurar banco agora'}</button>
            </>
          }
        >
          <div className="warn-box">
            <strong>Atenção:</strong> todos os dados atuais do banco serão substituídos pelo conteúdo deste backup
            {restoreTarget.manifest?.created_at ? ` (criado em ${dateTimeBR(restoreTarget.manifest.created_at.replace('T', ' ').replace('Z', ''))})` : ''}. Uma cópia do estado atual será salva automaticamente em <code>pre-restore-*.db</code> antes da substituição.
          </div>
          <div className="report-stats">
            <div><span>Clientes no backup</span><strong>{restoreTarget.manifest?.tables?.clients ?? 0}</strong></div>
            <div><span>Pedidos</span><strong>{restoreTarget.manifest?.tables?.orders ?? 0}</strong></div>
            <div><span>Títulos</span><strong>{restoreTarget.manifest?.tables?.finance_titles ?? 0}</strong></div>
            <div><span>Execuções de kit</span><strong>{restoreTarget.manifest?.tables?.kit_executions ?? 0}</strong></div>
          </div>
          {restoreTarget.encrypted && (
            <div className="field">
              <label htmlFor="restore-password">Senha de criptografia do backup</label>
              <input id="restore-password" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Obrigatória para backup criptografado" />
            </div>
          )}
          <label className="checkline confirm-line">
            <input type="checkbox" checked={restoreConfirm} onChange={(e) => setRestoreConfirm(e.target.checked)} />
            <span>Entendo que o banco atual será substituído e confirmo a restauração.</span>
          </label>
          {!restoreTarget.valid && <p className="field-error"><XCircle size={14} /> Este backup não passou na verificação de integridade.</p>}
        </Modal>
      )}
    </div>
  );
}
