import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import {
  AlertTriangle, ArrowLeft, Ban, CheckCircle2, ClipboardCheck, Download, FileText, RotateCcw, Save, Send,
} from 'lucide-react';
import { api, downloadGet, errorMessage, isTauriRuntime } from '../api';
import type { Execution, ExecutionItem } from '../types';
import { dateBR, dateTimeBR, pct } from '../lib/format';
import { useUi } from '../store';
import { Badge, Card, ErrorBox, ProgressBar, Spinner, statusTone } from '../components/ui';
import { ConfirmModal } from '../components/Modal';
import { ComponentPreview } from '../components/ComponentPreview';

function FormBody({ execId, item, disabled, onUpdated }: { execId: string; item: ExecutionItem; disabled: boolean; onUpdated: (e: Execution) => void }) {
  const schema = item.snapshot?.schema_json ?? [];
  const [values, setValues] = useState<Record<string, string | boolean>>(() => {
    const v: Record<string, string | boolean> = {};
    const prev = item.resposta_form?.respostas ?? {};
    for (const f of schema) {
      const raw = prev[f.key];
      if (f.type === 'boolean') v[f.key] = Boolean(raw);
      else if (raw === null || raw === undefined) v[f.key] = '';
      else v[f.key] = String(raw);
    }
    return v;
  });
  const [respondente, setRespondente] = useState(item.resposta_form?.respondente ?? '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fieldErr, setFieldErr] = useState<Record<string, string>>({});

  const submit = async () => {
    const respostas: Record<string, unknown> = {};
    const errs: Record<string, string> = {};
    for (const f of schema) {
      const raw = values[f.key];
      if (f.type === 'boolean') {
        respostas[f.key] = Boolean(raw);
        continue;
      }
      const s = String(raw ?? '').trim();
      if (s === '') {
        if (f.required) errs[f.key] = 'Campo obrigatório.';
        else respostas[f.key] = null;
        continue;
      }
      if (f.type === 'number') {
        const norm = s.includes(',') ? s.replace(',', '.') : s;
        const n = Number(norm);
        if (!Number.isFinite(n)) errs[f.key] = 'Informe um número válido.';
        else respostas[f.key] = n;
      } else respostas[f.key] = s;
    }
    setFieldErr(errs);
    if (Object.keys(errs).length > 0) return;
    setBusy(true);
    setError(null);
    try {
      const updated = await api<Execution>(`/kit-executions/${execId}/items/${item.id}/form`, {
        method: 'POST',
        body: { respostas, respondente: respondente.trim() || undefined },
      });
      onUpdated(updated);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="item-body">
      {item.resposta_form && (
        <div className="success-box slim">
          <CheckCircle2 size={15} /> Respondido por <strong>{item.resposta_form.respondente || '—'}</strong> em {dateBR(item.resposta_form.data_resposta)}
        </div>
      )}
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="form-grid">
        {schema.map((f) => (
          <div key={f.key} className={`field ${f.type === 'textarea' ? 'field-wide' : ''}`}>
            <label>{f.label}{f.required && <span className="req"> *</span>}</label>
            {f.type === 'textarea' && <textarea rows={2} value={String(values[f.key] ?? '')} disabled={disabled} onChange={(e) => setValues((p) => ({ ...p, [f.key]: e.target.value }))} />}
            {f.type === 'select' && (
              <select value={String(values[f.key] ?? '')} disabled={disabled} onChange={(e) => setValues((p) => ({ ...p, [f.key]: e.target.value }))}>
                <option value="">— selecione —</option>
                {(f.options ?? []).map((o) => <option key={o} value={o}>{o}</option>)}
              </select>
            )}
            {f.type === 'boolean' && (
              <label className="checkline">
                <input type="checkbox" checked={Boolean(values[f.key])} disabled={disabled} onChange={(e) => setValues((p) => ({ ...p, [f.key]: e.target.checked }))} />
                <span>Sim</span>
              </label>
            )}
            {(f.type === 'text' || f.type === 'number' || f.type === 'date' || !f.type) && (
              <input type={f.type === 'date' ? 'date' : 'text'} inputMode={f.type === 'number' ? 'decimal' : undefined} value={String(values[f.key] ?? '')} disabled={disabled} onChange={(e) => setValues((p) => ({ ...p, [f.key]: e.target.value }))} />
            )}
            {fieldErr[f.key] && <span className="field-error">{fieldErr[f.key]}</span>}
          </div>
        ))}
      </div>
      {!disabled && (
        <div className="item-body-actions">
          <div className="field inline">
            <label>Respondente</label>
            <input value={respondente} onChange={(e) => setRespondente(e.target.value)} placeholder="Quem está respondendo" />
          </div>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy}>
            <Send size={14} /> {busy ? 'Salvando…' : item.resposta_form ? 'Salvar nova versão da resposta' : 'Enviar respostas e concluir'}
          </button>
        </div>
      )}
    </div>
  );
}

function ChecklistBody({ execId, item, disabled, onUpdated }: { execId: string; item: ExecutionItem; disabled: boolean; onUpdated: (e: Execution) => void }) {
  const [evid, setEvid] = useState<Record<string, string>>(() => {
    const v: Record<string, string> = {};
    for (const c of item.checks) v[c.id] = c.evidencia ?? '';
    return v;
  });
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const toggle = async (checkId: string, concluido: boolean) => {
    setBusyId(checkId);
    setError(null);
    try {
      const updated = await api<Execution>(`/kit-executions/${execId}/items/${item.id}/checks/${checkId}`, {
        method: 'POST',
        body: { concluido, evidencia: (evid[checkId] ?? '').trim() || null },
      });
      onUpdated(updated);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  const done = item.checks.filter((c) => c.concluido).length;
  return (
    <div className="item-body">
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="chk-progress"><ChecklistCheckIcon /> {done}/{item.checks.length} subitens concluídos {item.checks.every((c) => !c.obrigatorio || c.concluido) && done === item.checks.length && <Badge tone="success">checklist completo</Badge>}</div>
      <ul className="check-list">
        {item.checks.map((c) => {
          const savedEvid = c.evidencia ?? '';
          const dirty = (evid[c.id] ?? '') !== savedEvid;
          return (
            <li key={c.id} className={`check-row ${c.concluido ? 'done' : ''}`}>
              <label className="check-main">
                <input type="checkbox" checked={c.concluido} disabled={disabled || busyId === c.id} onChange={(e) => toggle(c.id, e.target.checked)} />
                <span className="check-text">
                  <strong>{c.titulo} {c.obrigatorio ? <span className="req">*</span> : <em className="muted">(opcional)</em>}</strong>
                  {c.descricao && <small>{c.descricao}</small>}
                  {c.concluido && c.data_conclusao && <small className="ok-note">Concluído em {dateTimeBR(c.data_conclusao)}</small>}
                </span>
              </label>
              {!disabled && (
                <div className="check-evidence">
                  <input
                    value={evid[c.id] ?? ''}
                    onChange={(e) => setEvid((p) => ({ ...p, [c.id]: e.target.value }))}
                    placeholder="Evidência (ex.: protocolo, link, observação)"
                    aria-label={`Evidência de ${c.titulo}`}
                  />
                  <button type="button" className="btn btn-sm" onClick={() => toggle(c.id, c.concluido)} disabled={!dirty || busyId === c.id} title="Salvar evidência sem alterar a conclusão">
                    <Save size={13} /> Salvar
                  </button>
                </div>
              )}
              {disabled && c.evidencia && <small className="evid-saved">Evidência: {c.evidencia}</small>}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function ChecklistCheckIcon() {
  return <ClipboardCheck size={15} />;
}

function GenericBody({ execId, item, disabled, onUpdated }: { execId: string; item: ExecutionItem; disabled: boolean; onUpdated: (e: Execution) => void }) {
  const [evidencia, setEvidencia] = useState(item.evidencia ?? '');
  const [observacao, setObservacao] = useState(item.observacao ?? '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const concluido = item.status === 'Concluído';

  const complete = async () => {
    setBusy(true);
    setError(null);
    try {
      const updated = await api<Execution>(`/kit-executions/${execId}/items/${item.id}/complete`, { method: 'POST', body: { evidencia: evidencia.trim() || null, observacao: observacao.trim() || null } });
      onUpdated(updated);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };
  const reopen = async () => {
    setBusy(true);
    setError(null);
    try {
      const updated = await api<Execution>(`/kit-executions/${execId}/items/${item.id}/reopen`, { method: 'POST', body: {} });
      onUpdated(updated);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="item-body">
      {error && <div className="error-box" role="alert">{error}</div>}
      <ComponentPreview view={item.snapshot} />
      {concluido && (
        <div className="success-box slim">
          <CheckCircle2 size={15} />
          <span>
            Concluído em {dateTimeBR(item.data_conclusao)}
            {item.evidencia && <> · Evidência: <strong>{item.evidencia}</strong></>}
            {item.observacao && <> · Observação: {item.observacao}</>}
          </span>
        </div>
      )}
      {!disabled && (
        <>
          {!concluido && (
            <div className="form-grid">
              <div className="field"><label>Evidência (opcional)</label><input value={evidencia} onChange={(e) => setEvidencia(e.target.value)} placeholder="Ex.: mensagem enviada, documento arquivado, nº do protocolo" /></div>
              <div className="field"><label>Observação (opcional)</label><input value={observacao} onChange={(e) => setObservacao(e.target.value)} placeholder="Anotações para o histórico" /></div>
            </div>
          )}
          <div className="item-body-actions">
            {concluido ? (
              <button type="button" className="btn" onClick={reopen} disabled={busy}><RotateCcw size={14} /> Reabrir componente</button>
            ) : (
              <button type="button" className="btn btn-primary" onClick={complete} disabled={busy}><CheckCircle2 size={15} /> {busy ? 'Salvando…' : 'Marcar componente como concluído'}</button>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export function ExecutionDetailPage() {
  const { id = '' } = useParams();
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);

  const nativeDownload = async (path: string, fallback: string) => {
    try {
      const res = await downloadGet(path, fallback);
      toast('success', 'Download concluído', res.savedPath ? `${res.filename} salvo em ${res.savedPath}` : res.filename);
    } catch (e) {
      toast('error', 'Download não realizado', errorMessage(e));
    }
  };
  const [finishing, setFinishing] = useState(false);
  const [confirmCancel, setConfirmCancel] = useState(false);
  const [busy, setBusy] = useState(false);

  const query = useQuery({ queryKey: ['execution', id], queryFn: () => api<Execution>(`/kit-executions/${encodeURIComponent(id)}`) });
  const exec = query.data;

  const onUpdated = (updated: Execution) => {
    qc.setQueryData(['execution', id], updated);
    qc.invalidateQueries({ queryKey: ['executions'] });
    qc.invalidateQueries({ queryKey: ['dashboard'] });
  };

  if (query.isLoading) return <Spinner label="Carregando execução…" />;
  if (query.isError || !exec) return <ErrorBox message={errorMessage(query.error ?? new Error('Execução não encontrada.'))} onRetry={() => query.refetch()} />;

  const open = exec.status === 'Em andamento';
  const items = exec.itens ?? [];
  const pendingRequired = (exec.obrigatorios_total ?? 0) - (exec.obrigatorios_concluidos ?? 0);

  const finish = async () => {
    setBusy(true);
    try {
      const updated = await api<Execution>(`/kit-executions/${exec.id}/finish`, { method: 'POST', body: {} });
      onUpdated(updated);
      toast('success', 'Execução concluída', 'Relatório gerado e salvo no histórico da execução.');
      setFinishing(false);
    } catch (e) {
      toast('error', 'Não foi possível concluir', errorMessage(e));
      setFinishing(false);
    } finally {
      setBusy(false);
    }
  };

  const cancelExec = async () => {
    setBusy(true);
    try {
      const updated = await api<Execution>(`/kit-executions/${exec.id}`, { method: 'PUT', body: { status: 'Cancelado' } });
      onUpdated(updated);
      toast('info', 'Execução cancelada');
    } catch (e) {
      toast('error', 'Não foi possível cancelar', errorMessage(e));
    } finally {
      setBusy(false);
      setConfirmCancel(false);
    }
  };

  return (
    <div className="page">
      <div className="crumbs">
        <Link to="/execucoes" className="btn btn-sm"><ArrowLeft size={14} /> Execuções</Link>
      </div>

      <Card className="exec-header">
        <div className="kit-header-top">
          <div>
            <div className="tpl-card-top">
              <Badge tone={statusTone(exec.status)}>{exec.status}</Badge>
              {exec.atrasada && <Badge tone="warning"><AlertTriangle size={12} /> atrasada</Badge>}
              <Badge tone="neutral">{exec.id}</Badge>
            </div>
            <h2>{exec.nome}</h2>
            <p className="muted">
              Kit <Link to={`/kits/${exec.id_kit}`}>{exec.id_kit_nome ?? exec.id_kit}</Link> (v{exec.kit_versao ?? '—'}) · Cliente {exec.id_cliente_nome ?? '—'}
              {exec.id_projeto_nome && <> · Projeto {exec.id_projeto_nome}</>}
            </p>
          </div>
          <div className="page-intro-actions">
            {open && (
              <>
                <button type="button" className="btn" onClick={() => setConfirmCancel(true)} disabled={busy}><Ban size={14} /> Cancelar execução</button>
                <button type="button" className="btn btn-primary" onClick={() => setFinishing(true)} disabled={!exec.pode_concluir || busy} title={!exec.pode_concluir ? `Faltam ${pendingRequired} componente(s) obrigatório(s)` : undefined}>
                  <CheckCircle2 size={15} /> Concluir execução
                </button>
              </>
            )}
            <a className="btn" href={`/api/kit-executions/${encodeURIComponent(exec.id)}/report`} download onClick={(e) => { if (isTauriRuntime()) { e.preventDefault(); void nativeDownload(`/api/kit-executions/${encodeURIComponent(exec.id)}/report`, `relatorio-execucao-${exec.id}.md`); } }}><Download size={14} /> Baixar relatório (.md)</a>
          </div>
        </div>
        <div className="exec-summary-grid">
          <div><span>Responsável</span><strong>{exec.responsavel || '—'}</strong></div>
          <div><span>Início</span><strong>{dateBR(exec.data_inicio)}</strong></div>
          <div><span>Prazo final</span><strong>{dateBR(exec.prazo)}</strong></div>
          <div><span>Conclusão</span><strong>{dateBR(exec.data_conclusao)}</strong></div>
          <div><span>Obrigatórios</span><strong>{exec.obrigatorios_concluidos ?? 0}/{exec.obrigatorios_total ?? 0}</strong></div>
        </div>
        <div className="exec-progress big">
          <ProgressBar value={exec.progresso_percentual ?? 0} tone={exec.status === 'Concluído' ? 'success' : exec.atrasada ? 'warning' : 'accent'} />
          <strong>{exec.itens_concluidos ?? 0}/{exec.total_itens ?? 0} componentes · {pct(exec.progresso_percentual ?? 0)}</strong>
        </div>
        {open && !exec.pode_concluir && (
          <p className="hint warn-text"><AlertTriangle size={14} /> Para concluir a execução, finalize os {pendingRequired} componente(s) obrigatório(s) pendente(s). Componentes opcionais podem ficar em aberto.</p>
        )}
      </Card>

      {exec.status === 'Cancelado' && <div className="warn-box">Esta execução foi cancelada. Os itens ficam somente para consulta.</div>}

      <div className="section-head">
        <h3>Componentes da execução</h3>
        <span className="muted">Os itens abaixo são uma cópia dos componentes do kit no momento do início.</span>
      </div>

      <div className="exec-items">
        {items.map((it) => (
          <article key={it.id} className={`exec-item ${it.status === 'Concluído' ? 'is-done' : ''}`}>
            <header className="exec-item-head">
              <div className="comp-order">{it.ordem}</div>
              <div className="comp-title">
                <div className="tpl-card-top">
                  <Badge tone="info">{it.tipo}</Badge>
                  <Badge tone={statusTone(it.status)}>{it.status}</Badge>
                  {it.obrigatorio ? <Badge tone="accent">obrigatório</Badge> : <Badge tone="neutral">opcional</Badge>}
                  {it.atrasado && <Badge tone="warning"><AlertTriangle size={12} /> prazo vencido em {dateBR(it.prazo_data)}</Badge>}
                  {!it.atrasado && it.prazo_data && it.status !== 'Concluído' && <Badge tone="neutral">prazo {dateBR(it.prazo_data)}</Badge>}
                </div>
                <h4>{it.titulo}</h4>
                {it.instrucoes && <p className="comp-instr"><strong>Instruções:</strong> {it.instrucoes}</p>}
              </div>
              {(it.tipo === 'Checklist' || it.tipo === 'Formulário') && it.status === 'Concluído' && open && (
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={async () => {
                    try {
                      const updated = await api<Execution>(`/kit-executions/${exec.id}/items/${it.id}/reopen`, { method: 'POST', body: {} });
                      onUpdated(updated);
                      toast('info', 'Componente reaberto');
                    } catch (e) {
                      toast('error', 'Não foi possível reabrir', errorMessage(e));
                    }
                  }}
                >
                  <RotateCcw size={13} /> Reabrir
                </button>
              )}
            </header>
            {it.snapshot?.descricao && <p className="item-desc">{it.snapshot.descricao}</p>}
            {it.tipo === 'Formulário' && <FormBody key={`${it.id}-${exec.version ?? ''}-${it.status}`} execId={exec.id} item={it} disabled={!open} onUpdated={onUpdated} />}
            {it.tipo === 'Checklist' && <ChecklistBody execId={exec.id} item={it} disabled={!open} onUpdated={onUpdated} />}
            {it.tipo !== 'Formulário' && it.tipo !== 'Checklist' && <GenericBody execId={exec.id} item={it} disabled={!open} onUpdated={onUpdated} />}
          </article>
        ))}
      </div>

      {exec.resumo && (
        <Card title={<span><FileText size={17} /> Relatório da execução</span>} subtitle="Gerado automaticamente ao concluir e armazenado no banco local">
          <pre className="report-pre">{exec.resumo}</pre>
        </Card>
      )}

      {finishing && (
        <ConfirmModal open title="Concluir execução e gerar relatório?" confirmLabel="Concluir execução" busy={busy} onClose={() => setFinishing(false)} onConfirm={finish}>
          <p>Todos os componentes obrigatórios foram concluídos. Ao concluir, a execução fica bloqueada para edições, o relatório é gerado e a data de conclusão é registrada.</p>
          {pendingRequired === 0 && items.some((i) => !i.obrigatorio && i.status !== 'Concluído') && <p className="hint">Componentes opcionais pendentes serão listados no relatório como não concluídos.</p>}
        </ConfirmModal>
      )}
      {confirmCancel && (
        <ConfirmModal open title="Cancelar execução?" tone="danger" confirmLabel="Cancelar execução" busy={busy} onClose={() => setConfirmCancel(false)} onConfirm={cancelExec}>
          <p>A execução será marcada como <strong>Cancelada</strong> e não poderá mais ser editada nem concluída. O histórico é preservado.</p>
        </ConfirmModal>
      )}
    </div>
  );
}
