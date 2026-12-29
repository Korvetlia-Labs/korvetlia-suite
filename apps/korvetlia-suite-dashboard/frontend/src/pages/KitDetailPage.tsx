import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { ArrowDown, ArrowLeft, ArrowUp, Copy, GitBranchPlus, Pencil, Play, Plus, Rocket, Trash2 } from 'lucide-react';
import { api, errorMessage } from '../api';
import type { Kit, KitComponent, OptionItem } from '../types';
import { useUi } from '../store';
import { Badge, Card, ErrorBox, Spinner, statusTone } from '../components/ui';
import { ConfirmModal, Modal } from '../components/Modal';
import { COMPONENT_TYPES, ComponentPreview, componentEntityFor } from '../components/ComponentPreview';
import { StartExecutionModal } from '../components/StartExecutionModal';

function AddComponentPanel({ kitId, onDone }: { kitId: string; onDone: () => void }) {
  const toast = useUi((s) => s.toast);
  const [tipo, setTipo] = useState(COMPONENT_TYPES[0]);
  const [compId, setCompId] = useState('');
  const [titulo, setTitulo] = useState('');
  const [prazo, setPrazo] = useState('');
  const [obrigatorio, setObrigatorio] = useState(true);
  const [instrucoes, setInstrucoes] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const ent = componentEntityFor(tipo);
  const opts = useQuery({
    queryKey: ['options', ent],
    queryFn: () => api<{ items: OptionItem[] }>(`/options/${ent}?limit=1500`),
    enabled: !!ent,
  });

  const submit = async () => {
    if (!compId) {
      setError('Selecione o componente da biblioteca.');
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await api<Kit>(`/kits/${encodeURIComponent(kitId)}/components`, {
        method: 'POST',
        body: { tipo, id_componente: compId, titulo: titulo.trim() || undefined, obrigatorio, prazo_dias: prazo.trim() === '' ? null : Number(prazo), instrucoes: instrucoes.trim() || undefined },
      });
      toast('success', 'Componente adicionado ao kit');
      setCompId('');
      setTitulo('');
      setPrazo('');
      setInstrucoes('');
      onDone();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Card title="Adicionar componente" subtitle="Escolha um item real da biblioteca (formulários, checklists, POPs, briefings, mensagens, jornadas, planos ou manuais)">
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="form-grid">
        <div className="field">
          <label>Tipo *</label>
          <select value={tipo} onChange={(e) => { setTipo(e.target.value); setCompId(''); }}>
            {COMPONENT_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Componente da biblioteca *</label>
          <select value={compId} onChange={(e) => setCompId(e.target.value)}>
            <option value="">{opts.isLoading ? 'Carregando…' : '— selecione —'}</option>
            {(opts.data?.items ?? []).map((o) => <option key={o.id} value={o.id}>{o.label}</option>)}
          </select>
        </div>
        <div className="field"><label>Título no kit (opcional)</label><input value={titulo} onChange={(e) => setTitulo(e.target.value)} placeholder="Padrão: nome do componente" /></div>
        <div className="field"><label>Prazo (dias após o início)</label><input type="number" min={0} value={prazo} onChange={(e) => setPrazo(e.target.value)} placeholder="ex.: 7" /></div>
        <div className="field"><label>Instruções para o executor</label><input value={instrucoes} onChange={(e) => setInstrucoes(e.target.value)} placeholder="Opcional" /></div>
        <div className="field">
          <label>Obrigatório para concluir a execução?</label>
          <label className="checkline"><input type="checkbox" checked={obrigatorio} onChange={(e) => setObrigatorio(e.target.checked)} /> <span>Sim, obrigatório</span></label>
        </div>
      </div>
      <div className="form-actions left">
        <button type="button" className="btn btn-primary" onClick={submit} disabled={busy}><Plus size={15} /> {busy ? 'Adicionando…' : 'Adicionar ao kit'}</button>
      </div>
    </Card>
  );
}

function EditComponentModal({ kitId, comp, onClose }: { kitId: string; comp: KitComponent; onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [tipo, setTipo] = useState(comp.tipo);
  const [compId, setCompId] = useState(comp.id_componente);
  const [titulo, setTitulo] = useState(comp.titulo);
  const [prazo, setPrazo] = useState(comp.prazo_dias === null || comp.prazo_dias === undefined ? '' : String(comp.prazo_dias));
  const [obrigatorio, setObrigatorio] = useState(comp.obrigatorio);
  const [instrucoes, setInstrucoes] = useState(comp.instrucoes ?? '');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const ent = componentEntityFor(tipo);
  const opts = useQuery({ queryKey: ['options', ent], queryFn: () => api<{ items: OptionItem[] }>(`/options/${ent}?limit=1500`), enabled: !!ent });

  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      await api(`/kits/${encodeURIComponent(kitId)}/components/${encodeURIComponent(comp.id)}`, {
        method: 'PUT',
        body: { tipo, id_componente: compId, titulo: titulo.trim() || undefined, obrigatorio, prazo_dias: prazo.trim() === '' ? null : Number(prazo), instrucoes: instrucoes.trim() ? instrucoes : null },
      });
      toast('success', 'Componente atualizado');
      await qc.invalidateQueries({ queryKey: ['kit', kitId] });
      onClose();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Modal
      open
      title="Editar componente do kit"
      subtitle="Tipo e componente referenciado precisam existir na biblioteca"
      onClose={onClose}
      size="md"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy}>{busy ? 'Salvando…' : 'Salvar componente'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="form-grid">
        <div className="field">
          <label>Tipo *</label>
          <select value={tipo} onChange={(e) => { setTipo(e.target.value); setCompId(''); }}>
            {COMPONENT_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Componente *</label>
          <select value={compId} onChange={(e) => setCompId(e.target.value)}>
            <option value="">— selecione —</option>
            {compId && !(opts.data?.items ?? []).some((o) => o.id === compId) && <option value={compId}>{compId} (atual)</option>}
            {(opts.data?.items ?? []).map((o) => <option key={o.id} value={o.id}>{o.label}</option>)}
          </select>
        </div>
        <div className="field field-wide"><label>Título no kit</label><input value={titulo} onChange={(e) => setTitulo(e.target.value)} /></div>
        <div className="field"><label>Prazo (dias)</label><input type="number" min={0} value={prazo} onChange={(e) => setPrazo(e.target.value)} /></div>
        <div className="field">
          <label>Obrigatório</label>
          <label className="checkline"><input type="checkbox" checked={obrigatorio} onChange={(e) => setObrigatorio(e.target.checked)} /> <span>Sim</span></label>
        </div>
        <div className="field field-wide"><label>Instruções</label><textarea rows={2} value={instrucoes} onChange={(e) => setInstrucoes(e.target.value)} /></div>
      </div>
    </Modal>
  );
}

function EditKitModal({ kit, onClose }: { kit: Kit; onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [nome, setNome] = useState(kit.nome);
  const [categoria, setCategoria] = useState(kit.categoria ?? '');
  const [segmento, setSegmento] = useState(kit.segmento ?? '');
  const [descricao, setDescricao] = useState(kit.descricao ?? '');
  const [objetivo, setObjetivo] = useState(kit.objetivo ?? '');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      await api(`/kits/${encodeURIComponent(kit.id)}`, { method: 'PUT', body: { nome: nome.trim(), categoria, segmento, descricao, objetivo } });
      toast('success', 'Kit atualizado');
      await qc.invalidateQueries({ queryKey: ['kit', kit.id] });
      await qc.invalidateQueries({ queryKey: ['kits'] });
      onClose();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Modal
      open
      title="Editar dados do kit"
      onClose={onClose}
      size="md"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy}>{busy ? 'Salvando…' : 'Salvar'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="form-grid">
        <div className="field field-wide"><label>Nome *</label><input value={nome} onChange={(e) => setNome(e.target.value)} /></div>
        <div className="field"><label>Categoria</label><input value={categoria} onChange={(e) => setCategoria(e.target.value)} /></div>
        <div className="field"><label>Segmento</label><input value={segmento} onChange={(e) => setSegmento(e.target.value)} /></div>
        <div className="field field-wide"><label>Descrição</label><textarea rows={2} value={descricao} onChange={(e) => setDescricao(e.target.value)} /></div>
        <div className="field field-wide"><label>Objetivo</label><textarea rows={2} value={objetivo} onChange={(e) => setObjetivo(e.target.value)} /></div>
      </div>
    </Modal>
  );
}

function NewVersionModal({ kit, onClose }: { kit: Kit; onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [changelog, setChangelog] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      const updated = await api<Kit>(`/kits/${encodeURIComponent(kit.id)}/new-version`, { method: 'POST', body: { changelog: changelog.trim() || undefined } });
      toast('success', 'Nova versão publicada', `Versão ${updated.versao} (${updated.status})`);
      await qc.invalidateQueries({ queryKey: ['kit', kit.id] });
      await qc.invalidateQueries({ queryKey: ['kits'] });
      onClose();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Modal
      open
      title="Publicar nova versão do kit"
      subtitle={`Versão atual: ${kit.versao}. A nova versão incrementa o número menor (ex.: 1.0.0 → 1.1.0) e marca o kit como Publicado.`}
      onClose={onClose}
      size="sm"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy}><Rocket size={14} /> {busy ? 'Publicando…' : 'Publicar versão'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="field">
        <label>Changelog (o que mudou)</label>
        <textarea rows={3} value={changelog} onChange={(e) => setChangelog(e.target.value)} placeholder="Ex.: Adicionado POP de conferência de caixa; checklist revisado." />
      </div>
    </Modal>
  );
}

export function KitDetailPage() {
  const { id = '' } = useParams();
  const navigate = useNavigate();
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [executing, setExecuting] = useState(false);
  const [editing, setEditing] = useState(false);
  const [newVersion, setNewVersion] = useState(false);
  const [editComp, setEditComp] = useState<KitComponent | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [busy, setBusy] = useState(false);

  const query = useQuery({ queryKey: ['kit', id], queryFn: () => api<Kit>(`/kits/${encodeURIComponent(id)}`) });
  const kit = query.data;

  const refresh = async () => {
    await qc.invalidateQueries({ queryKey: ['kit', id] });
    await qc.invalidateQueries({ queryKey: ['kits'] });
  };

  if (query.isLoading) return <Spinner label="Carregando kit…" />;
  if (query.isError || !kit) return <ErrorBox message={errorMessage(query.error ?? new Error('Kit não encontrado.'))} onRetry={() => query.refetch()} />;

  const comps = kit.componentes ?? [];
  const editable = !kit.builtin;

  const reorder = async (index: number, dir: -1 | 1) => {
    const target = index + dir;
    if (target < 0 || target >= comps.length) return;
    const ids = comps.map((c) => c.id);
    const tmp = ids[index];
    ids[index] = ids[target];
    ids[target] = tmp;
    setBusy(true);
    try {
      await api(`/kits/${encodeURIComponent(kit.id)}/components/order`, { method: 'PUT', body: { ids } });
      await refresh();
    } catch (e) {
      toast('error', 'Não foi possível reordenar', errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const removeComp = async (c: KitComponent) => {
    setBusy(true);
    try {
      await api(`/kits/${encodeURIComponent(kit.id)}/components/${encodeURIComponent(c.id)}`, { method: 'DELETE' });
      toast('success', 'Componente removido do kit');
      await refresh();
    } catch (e) {
      toast('error', 'Não foi possível remover', errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const derive = async () => {
    setBusy(true);
    try {
      const copy = await api<Kit>('/kits', { method: 'POST', body: { derivar_de: kit.id, nome: `${kit.nome} (cópia)` } });
      toast('success', 'Kit derivado', `${copy.nome} (${copy.id})`);
      await qc.invalidateQueries({ queryKey: ['kits'] });
      navigate(`/kits/${copy.id}`);
    } catch (e) {
      toast('error', 'Não foi possível derivar', errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const removeKit = async () => {
    setBusy(true);
    try {
      await api(`/kits/${encodeURIComponent(kit.id)}`, { method: 'DELETE' });
      toast('success', 'Kit excluído');
      await qc.invalidateQueries({ queryKey: ['kits'] });
      navigate('/kits');
    } catch (e) {
      toast('error', 'Não foi possível excluir', errorMessage(e));
      setDeleting(false);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page">
      <div className="crumbs">
        <Link to="/kits" className="btn btn-sm"><ArrowLeft size={14} /> Kits operacionais</Link>
      </div>

      <Card className="kit-header">
        <div className="kit-header-top">
          <div>
            <div className="tpl-card-top">
              {kit.categoria && <Badge tone="info">{kit.categoria}</Badge>}
              {kit.segmento && <Badge tone="neutral">{kit.segmento}</Badge>}
              {kit.builtin ? <Badge tone="accent">integrado</Badge> : <Badge tone="success">personalizado</Badge>}
              <Badge tone={statusTone(kit.status)}>{kit.status}</Badge>
              <Badge tone="neutral">v{kit.versao}</Badge>
            </div>
            <h2>{kit.nome}</h2>
            <p className="mono muted">{kit.codigo} · {kit.id}</p>
          </div>
          <div className="page-intro-actions">
            <button type="button" className="btn btn-primary" onClick={() => setExecuting(true)} disabled={kit.status === 'Arquivado' || comps.length === 0} title={comps.length === 0 ? 'Adicione componentes antes de executar' : undefined}>
              <Play size={15} /> Iniciar execução
            </button>
            {editable ? (
              <>
                <button type="button" className="btn" onClick={() => setEditing(true)}><Pencil size={14} /> Editar</button>
                <button type="button" className="btn" onClick={() => setNewVersion(true)}><GitBranchPlus size={14} /> Nova versão</button>
                <button type="button" className="btn btn-ghost-danger" onClick={() => setDeleting(true)}><Trash2 size={14} /> Excluir</button>
              </>
            ) : (
              <button type="button" className="btn" onClick={derive} disabled={busy}><Copy size={14} /> Derivar para personalizar</button>
            )}
          </div>
        </div>
        {kit.descricao && <p className="kit-desc">{kit.descricao}</p>}
        {kit.objetivo && <p className="kit-obj"><strong>Objetivo:</strong> {kit.objetivo}</p>}
        {kit.builtin && <p className="hint">Kits integrados são somente leitura para preservar o catálogo. Use “Derivar para personalizar” para criar uma cópia editável com todos os componentes.</p>}
        {kit.changelog && (
          <details className="changelog">
            <summary>Changelog do kit</summary>
            <pre className="pre-block">{kit.changelog}</pre>
          </details>
        )}
      </Card>

      <div className="section-head">
        <h3>Componentes do kit <span className="tab-count">{comps.length}</span></h3>
        <span className="muted">A ordem define a sequência de execução.</span>
      </div>

      {comps.length === 0 ? (
        <Card><p className="muted pad">Este kit ainda não tem componentes. Adicione os primeiros no painel abaixo.</p></Card>
      ) : (
        <div className="comp-list-wrap">
          {comps.map((c, idx) => (
            <article key={c.id} className="comp-card">
              <header className="comp-head">
                <div className="comp-order">{c.ordem}</div>
                <div className="comp-title">
                  <div className="tpl-card-top">
                    <Badge tone="info">{c.tipo}</Badge>
                    {c.obrigatorio ? <Badge tone="accent">obrigatório</Badge> : <Badge tone="neutral">opcional</Badge>}
                    {c.prazo_dias !== null && c.prazo_dias !== undefined && <Badge tone="neutral">prazo: {c.prazo_dias} dia(s)</Badge>}
                  </div>
                  <h4>{c.titulo}</h4>
                  <span className="muted mono">{c.titulo_componente ?? c.componente?.titulo ?? c.id_componente}</span>
                </div>
                {editable && (
                  <div className="comp-actions">
                    <button type="button" className="btn btn-sm" onClick={() => reorder(idx, -1)} disabled={busy || idx === 0} aria-label="Mover para cima"><ArrowUp size={14} /></button>
                    <button type="button" className="btn btn-sm" onClick={() => reorder(idx, 1)} disabled={busy || idx === comps.length - 1} aria-label="Mover para baixo"><ArrowDown size={14} /></button>
                    <button type="button" className="btn btn-sm" onClick={() => setEditComp(c)}><Pencil size={13} /> Editar</button>
                    <button type="button" className="btn btn-sm btn-ghost-danger" onClick={() => removeComp(c)} disabled={busy}><Trash2 size={13} /></button>
                  </div>
                )}
              </header>
              {c.instrucoes && <p className="comp-instr"><strong>Instruções:</strong> {c.instrucoes}</p>}
              <details className="comp-details">
                <summary>Ver conteúdo do componente</summary>
                <ComponentPreview view={c.componente} />
              </details>
            </article>
          ))}
        </div>
      )}

      {editable && <AddComponentPanel kitId={kit.id} onDone={refresh} />}

      {executing && <StartExecutionModal kit={kit} onClose={() => setExecuting(false)} />}
      {editing && <EditKitModal kit={kit} onClose={() => setEditing(false)} />}
      {newVersion && <NewVersionModal kit={kit} onClose={() => setNewVersion(false)} />}
      {editComp && <EditComponentModal kitId={kit.id} comp={editComp} onClose={() => setEditComp(null)} />}
      {deleting && (
        <ConfirmModal open title="Excluir kit personalizado?" tone="danger" confirmLabel="Excluir kit" busy={busy} onClose={() => setDeleting(false)} onConfirm={removeKit}>
          <p>Excluir <strong>{kit.nome}</strong> e seus {comps.length} componente(s)? Kits com execuções registradas não podem ser excluídos — arquive-os pelo botão Editar.</p>
        </ConfirmModal>
      )}
    </div>
  );
}
