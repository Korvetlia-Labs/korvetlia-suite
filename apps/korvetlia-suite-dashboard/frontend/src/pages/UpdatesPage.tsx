import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  AlertTriangle, CheckCircle2, Clock, Download, History, Info, RefreshCw, RotateCcw,
  ShieldCheck, WifiOff,
} from 'lucide-react';
import { api, errorMessage } from '../api';
import type { UpdateCheck, UpdateHistoryItem, UpdatesStatus } from '../types';
import { bytesLabel } from '../lib/format';
import { useUi } from '../store';
import { Badge, Card, ErrorBox, Spinner } from '../components/ui';

export function UpdatesPage() {
  const toast = useUi((s) => s.toast);
  const qc = useQueryClient();
  const [check, setCheck] = useState<UpdateCheck | null>(null);
  const [downloaded, setDownloaded] = useState<{ version: string; filename: string; size: number; sha256: string; staged_path: string } | null>(null);
  const [applied, setApplied] = useState<{ version: string; backup_id: string; message?: string } | null>(null);
  const [rolledBack, setRolledBack] = useState<{ restored_version: string; rolled_back_from: string } | null>(null);
  const [confirmed, setConfirmed] = useState(false);

  const statusQuery = useQuery({ queryKey: ['updates'], queryFn: () => api<UpdatesStatus>('/updates/status'), staleTime: 0 });
  const historyQuery = useQuery({ queryKey: ['updates-history'], queryFn: () => api<{ items: UpdateHistoryItem[] }>('/updates/history'), staleTime: 0 });
  const s = statusQuery.data;
  const items = historyQuery.data?.items ?? [];
  const lastLifecycle = [...items].reverse().find((e) => e.event === 'apply' || e.event === 'rollback');
  const canRollback = lastLifecycle?.event === 'apply' && !rolledBack;

  const checkMut = useMutation({
    mutationFn: () => api<UpdateCheck>('/updates/check', { method: 'POST', body: {} }),
    onSuccess: (res) => {
      setCheck(res);
      setDownloaded(null);
      setApplied(null);
      setConfirmed(false);
      void qc.invalidateQueries({ queryKey: ['updates-history'] });
      const msg = res.result === 'disponivel'
        ? `Versão ${res.latest_version} disponível (instalada: ${res.current_version}).`
        : res.result === 'atualizado'
          ? `Você já está na versão mais recente (${res.current_version}).`
          : res.result === 'sem_artefato'
            ? `O manifesto não possui artefato para ${res.artifact ? '' : 'esta plataforma/arquitetura'}.`
            : res.message ?? res.result;
      toast(res.available ? 'success' : 'info', 'Verificação de atualização', msg);
    },
    onError: (e) => toast('error', 'Não foi possível verificar atualizações', errorMessage(e)),
  });

  const downloadMut = useMutation({
    mutationFn: () => api<{ version: string; filename: string; size: number; sha256: string; staged_path: string }>('/updates/download', {
      method: 'POST',
      body: { manifest: check?.manifest },
    }),
    onSuccess: (res) => {
      setDownloaded(res);
      setApplied(null);
      setConfirmed(false);
      void qc.invalidateQueries({ queryKey: ['updates-history'] });
      toast('success', 'Atualização baixada e verificada', `${res.filename} (${bytesLabel(res.size)}) — SHA-256 conferido contra o manifesto assinado.`);
    },
    onError: (e) => toast('error', 'Download recusado', errorMessage(e)),
  });

  const applyMut = useMutation({
    mutationFn: () => api<{ version: string; backup_id: string; message?: string }>('/updates/apply', {
      method: 'POST',
      body: { confirm: true, version: downloaded?.version },
    }),
    onSuccess: (res) => {
      setApplied(res);
      setConfirmed(false);
      void qc.invalidateQueries({ queryKey: ['updates-history'] });
      toast('success', 'Atualização aplicada', `Backup ${res.backup_id} criado. Reinicie o aplicativo para concluir migrações e verificação.`);
    },
    onError: (e) => toast('error', 'Aplicação recusada', errorMessage(e)),
  });

  const rollbackMut = useMutation({
    mutationFn: () => api<{ restored_version: string; rolled_back_from: string }>('/updates/rollback', {
      method: 'POST',
      body: { confirm: true },
    }),
    onSuccess: (res) => {
      setRolledBack(res);
      setApplied(null);
      void qc.invalidateQueries({ queryKey: ['updates-history'] });
      toast('success', 'Rollback concluído', `Binário e banco restaurados para ${res.restored_version}. Reinicie o aplicativo.`);
    },
    onError: (e) => toast('error', 'Rollback não realizado', errorMessage(e)),
  });

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Atualizações</h2>
          <p>Atualizador com manifesto assinado (Ed25519, chave independente da licença UOL), verificação SHA-256, download para staging, confirmação explícita, backup prévio, rollback de binário/banco e histórico. Nada é baixado sem sua ação.</p>
        </div>
        <div className="page-intro-actions">
          <button
            type="button"
            className="btn"
            onClick={() => checkMut.mutate()}
            disabled={checkMut.isPending || !s?.network_enabled}
          >
            <RefreshCw size={15} className={checkMut.isPending ? 'spin' : ''} /> Verificar atualizações
          </button>
        </div>
      </div>

      {statusQuery.isError && <ErrorBox message={errorMessage(statusQuery.error)} onRetry={() => statusQuery.refetch()} />}
      {statusQuery.isLoading && !s && <Spinner label="Consultando status do atualizador…" />}

      {s && (
        <>
          <Card className="update-hero">
            <div className="update-hero-grid">
              <div>
                <span className="stat-label">Versão instalada</span>
                <div className="update-version">v{s.current_version}</div>
                <span className="muted">Produto <code>{s.product_id}</code> · alvo {s.target?.platform}/{s.target?.arch}</span>
              </div>
              <div>
                <span className="stat-label">Modo configurado</span>
                <div className="update-mode"><Badge tone={s.mode === 'desativada' ? 'neutral' : 'info'}>{s.mode}</Badge></div>
                <span className="muted">Origem: {s.mode_source === 'env' ? 'variável KORVETLIA_UPDATER_MODE' : 'padrão desta build (desativada)'}</span>
              </div>
              <div>
                <span className="stat-label">Feed / rede</span>
                <div className="update-mode">
                  {s.network_enabled
                    ? <Badge tone="success"><CheckCircle2 size={12} /> feed configurado</Badge>
                    : <Badge tone="warning"><WifiOff size={12} /> sem consulta externa</Badge>}
                </div>
                <span className="muted">{s.network_enabled ? 'A rede só é acessada quando você clica em verificar/baixar.' : s.message}</span>
              </div>
            </div>
          </Card>

          {!s.network_enabled && (
            <div className="warn-box big">
              <Info size={18} />
              <div>
                <strong>Consulta de atualizações indisponível nesta configuração.</strong>
                <p>{s.message}</p>
                <p>
                  Para habilitar em builds de teste/homologação, defina <code>KORVETLIA_UPDATER_MODE=assistida</code> e
                  <code> KORVETLIA_UPDATER_FEED_URL</code> apontando para um manifesto assinado. O modo <code>manual</code> permite consultar e baixar manualmente o pacote oficial; <code>desativada</code> não faz nenhuma chamada de rede.
                </p>
              </div>
            </div>
          )}

          {check && (
            <Card title={<span><Download size={17} /> Resultado da verificação</span>} subtitle={`Chave ${check.key_id ?? s.verification.public_key_id} (${check.public_key_source ?? s.verification.public_key_source})`}>
              {check.available ? (
                <>
                  <div className="success-box" role="status">
                    <CheckCircle2 size={16} />
                    <span>Atualização disponível: <strong>v{check.latest_version}</strong> (instalada v{check.current_version}).</span>
                  </div>
                  {check.notes && <p className="hint">{check.notes}</p>}
                  {check.artifact && (
                    <ul className="check-notes">
                      <li className="ok"><CheckCircle2 size={15} /> Artefato para {check.artifact.platform}/{check.artifact.arch} · {bytesLabel(check.artifact.size)}</li>
                      <li className="ok"><CheckCircle2 size={15} /> SHA-256 declarado: <code>{check.artifact.sha256}</code></li>
                    </ul>
                  )}
                  {!downloaded && (
                    <div className="export-actions">
                      <button type="button" className="btn btn-primary" onClick={() => downloadMut.mutate()} disabled={downloadMut.isPending}>
                        {downloadMut.isPending ? <RefreshCw size={15} className="spin" /> : <Download size={15} />}
                        {downloadMut.isPending ? 'Baixando e verificando…' : 'Baixar atualização'}
                      </button>
                      <span className="inline-note">O download só é aceito no modo <code>assistida</code> e o SHA-256 é conferido antes de gravar o staging.</span>
                    </div>
                  )}
                </>
              ) : (
                <div className="info-box subtle">
                  <Info size={15} />
                  <div>{check.result === 'atualizado' ? `Você já está na versão mais recente (${check.current_version}).` : check.message ?? `Resultado: ${check.result}`}</div>
                </div>
              )}
            </Card>
          )}

          {downloaded && !applied && (
            <Card title={<span><ShieldCheck size={17} /> Atualização baixada e verificada</span>} subtitle={`v${downloaded.version} · ${downloaded.filename} · ${bytesLabel(downloaded.size)}`}>
              <ul className="check-notes">
                <li className="ok"><CheckCircle2 size={15} /> SHA-256 conferido: <code>{downloaded.sha256}</code></li>
                <li className="ok"><CheckCircle2 size={15} /> Staging local: <code>{downloaded.staged_path}</code></li>
              </ul>
              <div className="warn-box">
                <AlertTriangle size={17} />
                <div>
                  <strong>Confirmação obrigatória antes de instalar.</strong>

                  <p>Será criado um backup consistente do banco e uma cópia do binário/bundle atual para rollback. O pacote verificado será aplicado (AppImage/NSIS/DMG conforme a plataforma) e as migrações ocorrerão na próxima inicialização.</p>
                </div>
              </div>
              <label className="toggle-line" style={{ display: 'flex', gap: 8, alignItems: 'center', margin: '10px 0' }}>
                <input type="checkbox" checked={confirmed} onChange={(e) => setConfirmed(e.target.checked)} />
                <span>Confirmo que desejo aplicar a versão v{downloaded.version} e reiniciar depois.</span>
              </label>
              <div className="export-actions">
                <button type="button" className="btn btn-primary" onClick={() => applyMut.mutate()} disabled={!confirmed || applyMut.isPending}>
                  {applyMut.isPending ? <RefreshCw size={15} className="spin" /> : <ShieldCheck size={15} />}
                  {applyMut.isPending ? 'Aplicando com backup…' : 'Aplicar atualização'}
                </button>
              </div>
            </Card>
          )}

          {applied && (
            <div className="success-box" role="status">
              <CheckCircle2 size={16} />
              <span>Atualização v{applied.version} aplicada. Backup: <strong>{applied.backup_id}</strong>. {applied.message ?? 'Reinicie o aplicativo para concluir as migrações.'}</span>
            </div>
          )}

          {rolledBack && (
            <div className="success-box" role="status">
              <RotateCcw size={16} />
              <span>Rollback concluído: {rolledBack.rolled_back_from} → {rolledBack.restored_version}. Reinicie o aplicativo para usar o binário e o banco restaurados.</span>
            </div>
          )}

          <div className="two-col">
            <Card title={<span><ShieldCheck size={17} /> Verificação criptográfica</span>} subtitle="Manifesto assinado, hash canônico e SHA-256 do artefato">
              <ul className="check-notes">
                <li className="ok"><CheckCircle2 size={15} /> Assinatura Ed25519 verificada com chave pública de produção independente da UOL.</li>
                <li className="ok"><CheckCircle2 size={15} /> <code>payload_sha256</code> calculado sobre o JSON canônico do payload.</li>
                <li className="ok"><CheckCircle2 size={15} /> Artefato só é aceito com tamanho e SHA-256 idênticos aos do manifesto.</li>
                <li className="ok"><CheckCircle2 size={15} /> Modo <code>desativada</code> não faz nenhuma chamada de rede.</li>
              </ul>
              <div className="verify-box">
                <div><span>SHA-256</span><Badge tone={s.verification.sha256 ? 'success' : 'danger'}>{s.verification.sha256 ? 'ativo' : 'inativo'}</Badge></div>
                <div><span>Ed25519</span><Badge tone={s.verification.ed25519 ? 'success' : 'danger'}>{s.verification.ed25519 ? 'ativo' : 'inativo'}</Badge></div>
                <div><span>Chave pública</span><code>{s.verification.public_key_id}</code></div>
                <div><span>Origem da chave</span><Badge tone={s.verification.public_key_source === 'dev' ? 'warning' : 'success'}>{s.verification.public_key_source === 'keyring' ? 'keyring de produção' : s.verification.public_key_source}</Badge></div>
              </div>
              <p className="hint">{s.verification.note}</p>
            </Card>

            <Card title={<span><RotateCcw size={17} /> Rollback e itens pendentes</span>} subtitle="Recuperação de binário e banco antes de confirmar a nova versão">
              {canRollback && (
                <div className="warn-box">
                  <AlertTriangle size={17} />
                  <div>
                    <strong>Reverter a última atualização aplicada?</strong>
                    <p>O binário anterior e o backup do banco criado antes da atualização serão restaurados. Dados gravados depois do backup serão substituídos pelo conteúdo restaurado (um backup de segurança é criado pelo próprio restore).</p>
                  </div>
                </div>
              )}
              {canRollback && (
                <div className="export-actions">
                  <button type="button" className="btn" onClick={() => rollbackMut.mutate()} disabled={rollbackMut.isPending}>
                    {rollbackMut.isPending ? <RefreshCw size={15} className="spin" /> : <RotateCcw size={15} />}
                    {rollbackMut.isPending ? 'Revertendo…' : 'Reverter última atualização (com confirmação)'}
                  </button>
                </div>
              )}
              <ul className="pending-list">
                {s.pending.map((p, i) => (
                  <li key={i}><span className="pending-dot" /> {p}</li>
                ))}
              </ul>
              <div className="info-box subtle">
                <Info size={15} />
                <div>
                  Variáveis: <code>KORVETLIA_UPDATER_MODE</code> (<code>assistida</code>/<code>manual</code>/<code>desativada</code>), <code>KORVETLIA_UPDATER_FEED_URL</code> e <code>KORVETLIA_UPDATER_PUBLIC_KEY</code> (hex/base64, somente testes/CI).
                </div>
              </div>
            </Card>
          </div>

          <Card
            title={<span><History size={17} /> Histórico do atualizador</span>}
            subtitle="Eventos locais: verificações, downloads, aplicações, rollbacks e inicializações verificadas"
            actions={<button type="button" className="btn btn-sm" onClick={() => historyQuery.refetch()}><RefreshCw size={13} /> Atualizar</button>}
          >
            {historyQuery.isLoading && <Spinner label="Lendo histórico…" />}
            {items.length === 0 ? (
              <p className="hint"><Clock size={13} /> Nenhum evento registrado ainda.</p>
            ) : (
              <div className="table-wrap">
                <table className="table">
                  <thead><tr><th>Data</th><th>Evento</th><th>Versão</th><th>Detalhes</th></tr></thead>
                  <tbody>
                    {[...items].reverse().map((e) => (
                      <tr key={e.id}>
                        <td><code>{e.at}</code></td>
                        <td><Badge tone={e.event === 'rollback' ? 'warning' : e.event === 'apply' ? 'success' : 'neutral'}>{e.event}</Badge></td>
                        <td>{e.version ?? e.latest_version ?? e.restored_version ?? '—'}</td>
                        <td>
                          {e.result && <span>{e.result} </span>}
                          {e.event === 'download' && <span>{e.filename} · {bytesLabel(e.size ?? 0)}</span>}
                          {e.event === 'apply' && <span>backup {e.backup_id}</span>}
                          {e.event === 'rollback' && <span>{e.from_version} → {e.restored_version}</span>}
                          {e.event === 'check' && <span>disponível: {String(e.available)}</span>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </>
      )}
    </div>
  );
}
