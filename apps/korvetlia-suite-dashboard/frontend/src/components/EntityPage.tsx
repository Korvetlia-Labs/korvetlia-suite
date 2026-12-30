import { useEffect, useMemo, useRef, useState } from 'react';
import { useParams, useSearchParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { ArrowDown, ArrowUp, Download, FileJson, FileSpreadsheet, Pencil, Plus, Search, Trash2, Upload } from 'lucide-react';
import { api, downloadGet, errorMessage, exportUrl, isTauriRuntime, qs } from '../api';
import { useMeta } from '../meta-context';
import { useUi } from '../store';
import type { FieldDef, ImportReport, ListResponse, Rec } from '../types';
import { brl, dateBR, dateTimeBR, num, pct, truncate } from '../lib/format';
import { Badge, Card, EmptyState, ErrorBox, Spinner, statusTone } from './ui';
import { ConfirmModal, Modal } from './Modal';
import { EntityForm } from './EntityForm';

export function formatCell(field: FieldDef | undefined, value: unknown): string {
  if (!field) return value === null || value === undefined ? '—' : truncate(String(value), 48);
  if (value === null || value === undefined || value === '') return '—';
  switch (field.type) {
    case 'money':
      return brl(value);
    case 'percent':
      return pct(value);
    case 'boolean':
      return value ? 'Sim' : 'Não';
    case 'date':
      return dateBR(value);
    case 'datetime':
      return dateTimeBR(value);
    case 'number':
    case 'integer':
      return num(value, 4);
    case 'json':
      return truncate(typeof value === 'string' ? value : JSON.stringify(value), 48);
    default:
      return truncate(String(value), 60);
  }
}

function cellTone(field: FieldDef | undefined, value: unknown) {
  if (!field) return null;
  if (field.key === 'situacao' || field.key === 'status' || field.key === 'status_estoque' || field.key === 'situacao_prazo' || field.key === 'situacao_doc' || field.key === 'faixa_aging' || field.key === 'entrega_atrasada') {
    return statusTone(String(value ?? ''));
  }
  return null;
}

function ImportModal({ entity, label, onClose }: { entity: string; label: string; onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [format, setFormat] = useState<'csv' | 'json'>('csv');
  const [mode, setMode] = useState<'insert' | 'upsert'>('insert');
  const [data, setData] = useState('');
  const [report, setReport] = useState<ImportReport | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [confirmChecked, setConfirmChecked] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const run = async (apply: boolean) => {
    setBusy(true);
    setError(null);
    try {
      const rep = await api<ImportReport>(`/entities/${entity}/import`, {
        method: 'POST',
        body: { format, data, mode, dry_run: !apply, confirm: apply },
      });
      setReport(rep);
      if (rep.applied) {
        toast('success', 'Importação concluída', `${rep.created} criado(s), ${rep.updated} atualizado(s). Backup: ${rep.backup?.id ?? '—'}`);
        await qc.invalidateQueries({ queryKey: ['entity', entity] });
        await qc.invalidateQueries({ queryKey: ['dashboard'] });
      }
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const onFile = async (f: File | undefined) => {
    if (!f) return;
    setData(await f.text());
    setFormat(f.name.toLowerCase().endsWith('.json') ? 'json' : 'csv');
    setReport(null);
  };

  return (
    <Modal
      open
      title={`Importar ${label}`}
      subtitle="CSV (UTF-8, separador ; ou ,) ou JSON. A simulação não grava nada."
      onClose={onClose}
      size="lg"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>
            Fechar
          </button>
          <button type="button" className="btn" onClick={() => run(false)} disabled={busy || !data.trim()}>
            {busy ? 'Processando…' : 'Simular importação'}
          </button>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => run(true)}
            disabled={busy || !report || report.applied || report.invalid_rows > 0 || report.total_rows === 0 || !confirmChecked}
            title={!confirmChecked ? 'Marque a confirmação para gravar' : undefined}
          >
            Importar e gravar
          </button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="form-grid">
        <div className="field">
          <label>Formato</label>
          <select value={format} onChange={(e) => { setFormat(e.target.value as 'csv' | 'json'); setReport(null); }}>
            <option value="csv">CSV (separador ; ou , com cabeçalho)</option>
            <option value="json">JSON (lista de objetos)</option>
          </select>
        </div>
        <div className="field">
          <label>Modo</label>
          <select value={mode} onChange={(e) => { setMode(e.target.value as 'insert' | 'upsert'); setReport(null); }}>
            <option value="insert">Inserir (IDs existentes geram erro)</option>
            <option value="upsert">Inserir ou atualizar por ID</option>
          </select>
        </div>
        <div className="field field-wide">
          <label>Arquivo (opcional)</label>
          <input ref={fileRef} type="file" accept=".csv,.json,text/csv,application/json" onChange={(e) => onFile(e.target.files?.[0])} />
        </div>
        <div className="field field-wide">
          <label>Conteúdo</label>
          <textarea className="mono" rows={7} value={data} onChange={(e) => { setData(e.target.value); setReport(null); }} placeholder={format === 'csv' ? 'id;nome;...\nCLI-0100;Maria;...' : '[{"id":"CLI-0100","nome":"Maria"}]'} spellCheck={false} />
          <small>Dica: use “Exportar JSON” como modelo de colunas. Datas em AAAA-MM-DD; valores monetários aceitam 1.234,56.</small>
        </div>
      </div>

      {report && (
        <div className="import-report">
          <div className="report-stats">
            <div><span>Linhas</span><strong>{report.total_rows}</strong></div>
            <div><span>Válidas</span><strong>{report.valid_rows}</strong></div>
            <div><span>Inválidas</span><strong className={report.invalid_rows > 0 ? 'text-danger' : ''}>{report.invalid_rows}</strong></div>
            <div><span>{report.applied ? 'Criados' : 'Seriam criados'}</span><strong>{report.applied ? report.created : report.would_create}</strong></div>
            <div><span>{report.applied ? 'Atualizados' : 'Seriam atualizados'}</span><strong>{report.applied ? report.updated : report.would_update}</strong></div>
          </div>
          {report.errors.length > 0 && (
            <div className="table-wrap">
              <table className="data-table compact">
                <thead><tr><th>Linha</th><th>Erros</th></tr></thead>
                <tbody>
                  {report.errors.map((e) => (
                    <tr key={e.row}><td>{e.row}</td><td>{e.errors.join(' · ')}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {report.applied ? (
            <div className="success-box">
              Importação gravada com sucesso. Backup automático criado antes da gravação: <strong>{report.backup?.id ?? '—'}</strong>.
            </div>
          ) : report.invalid_rows === 0 && report.total_rows > 0 ? (
            <label className="checkline confirm-line">
              <input type="checkbox" checked={confirmChecked} onChange={(e) => setConfirmChecked(e.target.checked)} />
              <span>Confirmo a gravação. Um backup automático será criado antes de aplicar as alterações.</span>
            </label>
          ) : null}
        </div>
      )}
    </Modal>
  );
}

export function EntityPage() {
  const { entity = '' } = useParams();
  const meta = useMeta();
  const def = meta.entities[entity];
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [searchParams, setSearchParams] = useSearchParams();

  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [offset, setOffset] = useState(0);
  const [sort, setSort] = useState('');
  const [modal, setModal] = useState<{ mode: 'create' | 'edit' | 'view'; record: Rec | null } | null>(null);
  const [deleting, setDeleting] = useState<Rec | null>(null);
  const [importOpen, setImportOpen] = useState(false);
  const [serverError, setServerError] = useState<string | null>(null);
  const limit = 25;

  useEffect(() => {
    setSearchInput('');
    setSearch('');
    setOffset(0);
    setSort('');
    setModal(null);
    setDeleting(null);
    setImportOpen(false);
  }, [entity]);

  useEffect(() => {
    const t = window.setTimeout(() => {
      setSearch(searchInput);
      setOffset(0);
    }, 300);
    return () => window.clearTimeout(t);
  }, [searchInput]);

  // Filtro opcional via query string (?filter=col:valor), usado por atalhos do dashboard.
  const filterParam = searchParams.get('filter');

  const query = useQuery({
    queryKey: ['entity', entity, search, offset, sort, filterParam, meta.schema_version],
    queryFn: () => {
      let path = `/entities/${entity}${qs({ search, limit, offset, sort })}`;
      if (filterParam) {
        const idx = filterParam.indexOf(':');
        if (idx > 0) {
          const k = filterParam.slice(0, idx);
          const v = filterParam.slice(idx + 1);
          path += `${path.includes('?') ? '&' : '?'}${encodeURIComponent(k)}=${encodeURIComponent(v)}`;
        }
      }
      return api<ListResponse>(path);
    },
    enabled: !!def,
    placeholderData: (prev) => prev,
  });

  const saveMutation = useMutation({
    mutationFn: async (payload: Record<string, unknown>) => {
      if (modal?.mode === 'edit' && modal.record) {
        return api<Rec>(`/entities/${entity}/${encodeURIComponent(modal.record.id)}`, { method: 'PUT', body: payload });
      }
      return api<Rec>(`/entities/${entity}`, { method: 'POST', body: payload });
    },
    onSuccess: async (rec) => {
      toast('success', modal?.mode === 'edit' ? 'Registro atualizado' : 'Registro criado', `ID: ${rec.id}`);
      setModal(null);
      setServerError(null);
      await qc.invalidateQueries({ queryKey: ['entity', entity] });
      await qc.invalidateQueries({ queryKey: ['dashboard'] });
    },
    onError: (e) => setServerError(errorMessage(e)),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api(`/entities/${entity}/${encodeURIComponent(id)}`, { method: 'DELETE' }),
    onSuccess: async () => {
      toast('success', 'Registro excluído');
      setDeleting(null);
      await qc.invalidateQueries({ queryKey: ['entity', entity] });
      await qc.invalidateQueries({ queryKey: ['dashboard'] });
    },
    onError: (e) => {
      toast('error', 'Não foi possível excluir', errorMessage(e));
      setDeleting(null);
    },
  });

  const columns = useMemo(() => {
    if (!def) return [] as { key: string; label: string; type?: string; field?: FieldDef }[];
    if (def.virtual) {
      return def.fields.filter((f) => f.key !== 'id').slice(0, 10).map((f) => ({ key: f.key, label: f.label, type: f.type, field: f }));
    }
    const stored = def.fields.filter((f) => f.type !== 'id' && !f.computed && f.type !== 'textarea' && f.type !== 'json');
    const chosen = stored.slice(0, 5);
    const computed = def.computed ?? [];
    const seen = new Set(chosen.map((f) => f.key));
    const cols = [...chosen, ...computed.filter((c) => !seen.has(c.key)).slice(0, 7)].map((f) => ({ key: f.key, label: f.label, type: f.type, field: f }));
    return cols;
  }, [def]);

  if (!def) {
    return <ErrorBox message={`Entidade '${entity}' não existe nos metadados.`} />;
  }

  const canWrite = !def.virtual && !def.readonly;
  const items = query.data?.items ?? [];
  const total = query.data?.total ?? 0;
  const sortedCol = sort.startsWith('id:') ? 'id' : sort.split(':')[0];
  const sortedDesc = sort.endsWith(':desc');

  const nativeDownload = async (path: string, fallback: string) => {
    try {
      const res = await downloadGet(path, fallback);
      toast('success', 'Download concluído', res.savedPath ? `${res.filename} salvo em ${res.savedPath}` : res.filename);
    } catch (e) {
      toast('error', 'Download não realizado', errorMessage(e));
    }
  };

  const toggleSort = (key: string) => {
    if (!canWrite && def.virtual) return;
    if (sortedCol === key) setSort(sortedDesc ? `${key}:asc` : `${key}:desc`);
    else setSort(`${key}:asc`);
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>{def.label}</h2>
          <p>{def.help ?? `Cadastro de ${def.label.toLowerCase()} com validação e persistência em SQLite local.`}</p>
        </div>
        <div className="page-intro-actions">
          {def.virtual ? (
            <Badge tone="info">Derivado · somente leitura</Badge>
          ) : (
            <>
              <a
                className="btn"
                href={exportUrl(entity, 'csv')}
                download
                onClick={(e) => {
                  if (isTauriRuntime()) {
                    e.preventDefault();
                    void nativeDownload(exportUrl(entity, 'csv'), `${entity}.csv`);
                  }
                }}
              >
                <FileSpreadsheet size={15} /> CSV
              </a>
              <a
                className="btn"
                href={exportUrl(entity, 'json')}
                download
                onClick={(e) => {
                  if (isTauriRuntime()) {
                    e.preventDefault();
                    void nativeDownload(exportUrl(entity, 'json'), `${entity}.json`);
                  }
                }}
              >
                <FileJson size={15} /> JSON
              </a>
              <button type="button" className="btn" onClick={() => setImportOpen(true)}>
                <Upload size={15} /> Importar
              </button>
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => {
                  setServerError(null);
                  setModal({ mode: 'create', record: null });
                }}
              >
                <Plus size={16} /> Novo
              </button>
            </>
          )}
        </div>
      </div>

      <Card>
        <div className="toolbar">
          <div className="search-box">
            <Search size={16} />
            <input value={searchInput} onChange={(e) => setSearchInput(e.target.value)} placeholder={`Buscar em ${def.label.toLowerCase()}…`} aria-label="Buscar" />
          </div>
          <div className="toolbar-info">
            {query.isFetching ? <Spinner /> : <span>{total} registro(s)</span>}
            {filterParam && (
              <button type="button" className="btn btn-sm" onClick={() => setSearchParams({})}>
                Limpar filtro: {filterParam}
              </button>
            )}
          </div>
        </div>

        {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
        {query.isLoading ? (
          <Spinner label="Carregando registros…" />
        ) : items.length === 0 && !query.isError ? (
          <EmptyState
            title="Nenhum registro encontrado"
            hint={search ? 'Tente outra busca.' : canWrite ? 'Crie o primeiro registro ou importe um arquivo CSV/JSON.' : 'Os saldos aparecem aqui quando há produtos e movimentos de estoque.'}
            action={canWrite && !search ? <button type="button" className="btn btn-primary" onClick={() => setModal({ mode: 'create', record: null })}><Plus size={15} /> Criar registro</button> : undefined}
          />
        ) : (
          <>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th className="col-id" onClick={() => toggleSort('id')}>
                      ID {sortedCol === 'id' && (sortedDesc ? <ArrowDown size={12} /> : <ArrowUp size={12} />)}
                    </th>
                    {columns.map((c) => (
                      <th key={c.key} onClick={() => toggleSort(c.key)} title={c.key}>
                        {c.label} {sortedCol === c.key && (sortedDesc ? <ArrowDown size={12} /> : <ArrowUp size={12} />)}
                      </th>
                    ))}
                    <th className="col-actions">Ações</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((rec) => (
                    <tr key={rec.id}>
                      <td className="col-id mono">{rec.id}</td>
                      {columns.map((c) => {
                        const raw = rec[c.key];
                        const tone = cellTone(c.field, raw);
                        return (
                          <td key={c.key}>
                            {tone ? <Badge tone={tone}>{String(raw ?? '—')}</Badge> : formatCell(c.field, raw)}
                          </td>
                        );
                      })}
                      <td className="col-actions">
                        {canWrite ? (
                          <div className="row-actions">
                            <button type="button" className="btn btn-sm" onClick={() => { setServerError(null); setModal({ mode: 'edit', record: rec }); }}>
                              <Pencil size={13} /> Editar
                            </button>
                            <button type="button" className="btn btn-sm btn-ghost-danger" onClick={() => setDeleting(rec)} aria-label={`Excluir ${rec.id}`}>
                              <Trash2 size={13} />
                            </button>
                          </div>
                        ) : (
                          <button type="button" className="btn btn-sm" onClick={() => setModal({ mode: 'view', record: rec })}>
                            Ver
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {total > limit && (
              <div className="pager">
                <button type="button" className="btn btn-sm" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - limit))}>
                  ← Anterior
                </button>
                <span>
                  {offset + 1}–{Math.min(offset + limit, total)} de {total}
                </span>
                <button type="button" className="btn btn-sm" disabled={offset + limit >= total} onClick={() => setOffset(offset + limit)}>
                  Próxima →
                </button>
              </div>
            )}
          </>
        )}
      </Card>

      {modal && modal.mode !== 'view' && (
        <Modal
          open
          title={modal.mode === 'edit' ? `Editar ${def.label}` : `Novo — ${def.label}`}
          subtitle={modal.mode === 'edit' ? `ID: ${modal.record?.id}` : 'Os campos com * são obrigatórios. Valores derivados são calculados pelo backend.'}
          onClose={() => { setModal(null); setServerError(null); }}
          size="lg"
        >
          <EntityForm
            key={`${entity}-${modal.mode}-${modal.record?.id ?? 'new'}`}
            def={def}
            entityName={entity}
            record={modal.record}
            busy={saveMutation.isPending}
            serverError={serverError}
            onSubmit={(payload) => saveMutation.mutate(payload)}
            onCancel={() => { setModal(null); setServerError(null); }}
          />
        </Modal>
      )}

      {modal && modal.mode === 'view' && modal.record && (
        <Modal open title={`${def.label} — ${modal.record.id}`} subtitle="Registro derivado (somente leitura)" onClose={() => setModal(null)} size="md">
          <dl className="detail-list">
            {def.fields.filter((f) => f.key !== 'id').map((f) => (
              <div key={f.key}>
                <dt>{f.label}</dt>
                <dd>{formatCell(f, modal.record?.[f.key])}</dd>
              </div>
            ))}
          </dl>
        </Modal>
      )}

      {deleting && (
        <ConfirmModal
          open
          title="Excluir registro?"
          tone="danger"
          confirmLabel="Excluir definitivamente"
          busy={deleteMutation.isPending}
          onClose={() => setDeleting(null)}
          onConfirm={() => deleteMutation.mutate(deleting.id)}
        >
          <p>
            Excluir <strong>{deleting.id}</strong> de <strong>{def.label}</strong>? Esta ação não pode ser desfeita. Registros vinculados a outros cadastros são protegidos por chave estrangeira.
          </p>
        </ConfirmModal>
      )}

      {importOpen && <ImportModal entity={entity} label={def.label} onClose={() => setImportOpen(false)} />}
    </div>
  );
}

export function DownloadLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <a className="btn" href={href} download>
      <Download size={15} /> {children}
    </a>
  );
}
