import { useMemo, useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { BookMarked, CheckCircle2, Copy, FileText, Layers, Pencil, Plus, RefreshCw, Search, Sparkles, Trash2, XCircle } from 'lucide-react';
import { api, errorMessage, qs } from '../api';
import type { OptionItem, Rec, TemplateContent, TemplateInstance, TemplateRecord } from '../types';
import { dateTimeBR, truncate } from '../lib/format';
import { useUi } from '../store';
import { Badge, Card, EmptyState, ErrorBox, Spinner, statusTone } from '../components/ui';
import { ConfirmModal, Modal } from '../components/Modal';

function TemplatePreviewContent({ content }: { content: TemplateContent }) {
  const secoes = content.secoes ?? [];
  return (
    <div className="tpl-preview">
      {content.escopo && <p className="tpl-escopo">{content.escopo}</p>}
      {secoes.map((s) => (
        <section key={s.id} className="tpl-sec">
          <h4><span className="mono tpl-sec-id">{s.id}</span> {s.titulo} {s.personalizado && <Badge tone="accent">personalizado</Badge>}</h4>
          <p className="pre">{s.conteudo}</p>
          {(s.campos ?? []).length > 0 && (
            <div className="tpl-fields">
              {s.campos!.map((c) => (
                <div key={c.key} className="tpl-field">
                  <span>{c.label} {c.obrigatorio && <em>*</em>} <code>{s.id}.{c.key}</code></span>
                  <strong>{c.valor !== undefined && c.valor !== null && c.valor !== '' ? String(c.valor) : <em className="muted">não preenchido</em>}</strong>
                </div>
              ))}
            </div>
          )}
        </section>
      ))}
      {(content.checklist_implantacao ?? []).length > 0 && (
        <section className="tpl-sec">
          <h4>Checklist de implantação</h4>
          <ol className="tpl-check">
            {content.checklist_implantacao!.map((c, i) => <li key={i}>{c}</li>)}
          </ol>
        </section>
      )}
    </div>
  );
}

function TemplateFormModal({
  template, onClose, onSaved,
}: { template: TemplateRecord | null; onClose: () => void; onSaved: () => void }) {
  const toast = useUi((s) => s.toast);
  const isEdit = !!template;
  const [nome, setNome] = useState(template?.nome ?? '');
  const [categoria, setCategoria] = useState(template?.categoria ?? 'Personalizado');
  const [segmento, setSegmento] = useState(template?.segmento ?? 'Todos');
  const [descricao, setDescricao] = useState(template?.descricao ?? '');
  const [instrucoes, setInstrucoes] = useState(template?.instrucoes ?? '');
  const [changelog, setChangelog] = useState(template?.changelog ?? '');
  const [conteudo, setConteudo] = useState(() =>
    JSON.stringify(
      template?.conteudo_json ?? {
        escopo: '',
        secoes: [{ id: 'secao-1', titulo: 'Seção 1', conteudo: 'Conteúdo inicial…', campos: [{ key: 'campo_1', label: 'Campo 1', tipo: 'text', obrigatorio: false }] }],
        checklist_implantacao: [],
      },
      null,
      2,
    ),
  );
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    let parsed: unknown;
    try {
      parsed = JSON.parse(conteudo);
    } catch {
      setError('conteudo_json inválido: verifique a sintaxe JSON.');
      return;
    }
    if (!nome.trim()) {
      setError('Informe o nome do modelo.');
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const body: Record<string, unknown> = {
        nome: nome.trim(), categoria: categoria.trim() || 'Personalizado', segmento: segmento.trim() || 'Todos',
        descricao, instrucoes, conteudo_json: parsed, changelog: changelog || undefined,
      };
      if (isEdit && template) {
        await api(`/templates/${encodeURIComponent(template.id)}`, { method: 'PUT', body });
        toast('success', 'Modelo atualizado', 'Se havia instâncias, elas podem ser atualizadas para a nova versão.');
      } else {
        await api('/templates', { method: 'POST', body });
        toast('success', 'Modelo personalizado criado');
      }
      onSaved();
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
      title={isEdit ? `Editar modelo — ${template?.nome}` : 'Novo modelo personalizado'}
      subtitle={isEdit ? 'Alterações no conteúdo geram nova versão (patch) e permitem atualizar instâncias preservando personalizações.' : 'Crie um modelo próprio a partir de uma estrutura JSON com seções e campos.'}
      onClose={onClose}
      size="lg"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy}>{busy ? 'Salvando…' : isEdit ? 'Salvar modelo' : 'Criar modelo'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="form-grid">
        <div className="field"><label>Nome *</label><input value={nome} onChange={(e) => setNome(e.target.value)} /></div>
        <div className="field"><label>Categoria *</label><input value={categoria} onChange={(e) => setCategoria(e.target.value)} /></div>
        <div className="field"><label>Segmento *</label><input value={segmento} onChange={(e) => setSegmento(e.target.value)} /></div>
        <div className="field"><label>Changelog</label><input value={changelog} onChange={(e) => setChangelog(e.target.value)} placeholder="O que mudou nesta versão" /></div>
        <div className="field field-wide"><label>Descrição</label><textarea rows={2} value={descricao} onChange={(e) => setDescricao(e.target.value)} /></div>
        <div className="field field-wide"><label>Instruções de uso</label><textarea rows={2} value={instrucoes} onChange={(e) => setInstrucoes(e.target.value)} /></div>
        <div className="field field-wide">
          <label>Conteúdo (JSON) *</label>
          <textarea className="mono" rows={11} value={conteudo} onChange={(e) => setConteudo(e.target.value)} spellCheck={false} />
          <small>Estrutura: {'{"escopo": "...", "secoes": [{"id","titulo","conteudo","campos":[{"key","label","tipo","obrigatorio"}]}], "checklist_implantacao": []}'}</small>
        </div>
      </div>
    </Modal>
  );
}

function InstallModal({ template, onClose }: { template: TemplateRecord; onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [cliente, setCliente] = useState('');
  const [nome, setNome] = useState(template.nome);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const clients = useQuery({ queryKey: ['options', 'clients'], queryFn: () => api<{ items: OptionItem[] }>('/options/clients?limit=1000') });

  const install = async () => {
    setBusy(true);
    setError(null);
    try {
      const inst = await api<TemplateInstance>(`/templates/${encodeURIComponent(template.id)}/install`, {
        method: 'POST',
        body: { id_cliente: cliente || null, nome_personalizado: nome.trim() || undefined },
      });
      toast('success', 'Modelo instalado', `${inst.nome_personalizado} (${inst.id})`);
      await qc.invalidateQueries({ queryKey: ['template-instances'] });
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
      title="Instalar modelo"
      subtitle={`${template.nome} · versão ${template.versao}`}
      onClose={onClose}
      size="sm"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={install} disabled={busy}>{busy ? 'Instalando…' : 'Instalar modelo'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <p className="hint">A instalação cria uma <strong>instância</strong> independente com uma cópia do conteúdo do modelo. Personalizações posteriores não alteram o modelo original.</p>
      <div className="field">
        <label>Nome da instância</label>
        <input value={nome} onChange={(e) => setNome(e.target.value)} />
      </div>
      <div className="field">
        <label>Cliente / empresa (opcional)</label>
        <select value={cliente} onChange={(e) => setCliente(e.target.value)}>
          <option value="">— sem vínculo —</option>
          {(clients.data?.items ?? []).map((c) => <option key={c.id} value={c.id}>{c.label}</option>)}
        </select>
        {clients.data && clients.data.items.length === 0 && <small>Nenhum cliente cadastrado ainda. Você pode vincular depois.</small>}
      </div>
    </Modal>
  );
}

function InstanceCustomizeModal({ instance, onClose }: { instance: TemplateInstance; onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const efetivo = instance.conteudo_efetivo ?? {};
  const base = instance.conteudo_json ?? {};
  const baseSecoes = useMemo(() => {
    const m: Record<string, string> = {};
    for (const s of base.secoes ?? []) m[s.id] = s.conteudo ?? '';
    return m;
  }, [base]);

  const [secText, setSecText] = useState<Record<string, string>>(() => {
    const v: Record<string, string> = {};
    for (const s of efetivo.secoes ?? []) v[s.id] = s.conteudo ?? '';
    return v;
  });
  const [campVals, setCampVals] = useState<Record<string, string>>(() => {
    const v: Record<string, string> = {};
    for (const s of efetivo.secoes ?? []) {
      for (const c of s.campos ?? []) {
        const key = `${s.id}.${c.key}`;
        v[key] = c.valor === undefined || c.valor === null ? '' : String(c.valor);
      }
    }
    return v;
  });
  const [nome, setNome] = useState(instance.nome_personalizado);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const save = async () => {
    setBusy(true);
    setError(null);
    const campos: Record<string, string> = {};
    for (const [k, val] of Object.entries(campVals)) {
      if (val.trim() !== '') campos[k] = val;
    }
    const secoes: Record<string, string> = {};
    for (const [sid, val] of Object.entries(secText)) {
      if (val !== (baseSecoes[sid] ?? '')) secoes[sid] = val;
    }
    try {
      await api(`/template-instances/${encodeURIComponent(instance.id)}`, {
        method: 'PUT',
        body: { nome_personalizado: nome.trim() || instance.nome_personalizado, personalizacoes_json: { campos, secoes } },
      });
      toast('success', 'Personalizações salvas', `${Object.keys(campos).length} campo(s) e ${Object.keys(secoes).length} seção(ões) personalizada(s).`);
      await qc.invalidateQueries({ queryKey: ['template-instances'] });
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
      title={`Personalizar — ${instance.nome_personalizado}`}
      subtitle={`Modelo: ${instance.template_nome ?? instance.id_template} · versão de origem ${instance.versao_template_origem ?? '—'}`}
      onClose={onClose}
      size="lg"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={save} disabled={busy}>{busy ? 'Salvando…' : 'Salvar personalizações'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <p className="hint">As personalizações são armazenadas separadamente do conteúdo base do modelo. Ao atualizar o modelo, tudo o que ainda existir na nova versão é preservado.</p>
      <div className="field">
        <label>Nome da instância</label>
        <input value={nome} onChange={(e) => setNome(e.target.value)} />
      </div>
      {(efetivo.secoes ?? []).map((s) => (
        <div key={s.id} className="customize-section">
          <h4>{s.titulo} <code>{s.id}</code></h4>
          {(s.campos ?? []).length > 0 && (
            <div className="form-grid">
              {(s.campos ?? []).map((c) => {
                const key = `${s.id}.${c.key}`;
                return (
                  <div className="field" key={key}>
                    <label>{c.label} <code>{key}</code></label>
                    <input value={campVals[key] ?? ''} onChange={(e) => setCampVals((p) => ({ ...p, [key]: e.target.value }))} placeholder="Deixe vazio para usar o texto padrão do modelo" />
                  </div>
                );
              })}
            </div>
          )}
          <div className="field">
            <label>Texto da seção {secText[s.id] !== (baseSecoes[s.id] ?? '') && <Badge tone="accent">alterado</Badge>}</label>
            <textarea rows={3} value={secText[s.id] ?? ''} onChange={(e) => setSecText((p) => ({ ...p, [s.id]: e.target.value }))} />
          </div>
        </div>
      ))}
    </Modal>
  );
}

export function TemplatesPage() {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const [tab, setTab] = useState<'biblioteca' | 'instancias'>('biblioteca');
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [categoria, setCategoria] = useState('');
  const [segmento, setSegmento] = useState('');
  const [preview, setPreview] = useState<TemplateRecord | null>(null);
  const [installing, setInstalling] = useState<TemplateRecord | null>(null);
  const [editing, setEditing] = useState<{ tpl: TemplateRecord | null } | null>(null);
  const [removingTpl, setRemovingTpl] = useState<TemplateRecord | null>(null);
  const [customizing, setCustomizing] = useState<TemplateInstance | null>(null);
  const [removingInst, setRemovingInst] = useState<TemplateInstance | null>(null);
  const [rebaseResult, setRebaseResult] = useState<{ versao_anterior: string; versao_nova: string; personalizacoes_mantidas: number; personalizacoes_descartadas: string[] } | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  const tplQuery = useQuery({
    queryKey: ['templates', search, categoria, segmento],
    queryFn: () => api<{ items: TemplateRecord[]; total: number; categorias: string[]; segmentos: string[] }>(`/templates${qs({ search, categoria, segmento })}`),
  });
  const instQuery = useQuery({
    queryKey: ['template-instances'],
    queryFn: () => api<{ items: TemplateInstance[]; total: number }>('/template-instances'),
  });

  const refresh = async () => {
    await qc.invalidateQueries({ queryKey: ['templates'] });
    await qc.invalidateQueries({ queryKey: ['template-instances'] });
  };

  const duplicateAsCustom = async (t: TemplateRecord) => {
    try {
      const created = await api<TemplateRecord>('/templates', {
        method: 'POST',
        body: {
          nome: `${t.nome} (cópia)`, categoria: t.categoria, segmento: t.segmento, descricao: t.descricao,
          instrucoes: t.instrucoes, conteudo_json: t.conteudo_json, dependencias_json: t.dependencias_json,
          changelog: `Cópia personalizável de ${t.codigo}.`,
        },
      });
      toast('success', 'Cópia criada', `Modelo personalizado ${created.codigo} criado. Edite-o na biblioteca.`);
      await refresh();
      setPreview(null);
      setEditing({ tpl: created });
    } catch (e) {
      toast('error', 'Não foi possível duplicar', errorMessage(e));
    }
  };

  const rebase = async (inst: TemplateInstance) => {
    setBusyId(inst.id);
    try {
      const res = await api<{ updated: boolean; message?: string; versao_anterior: string; versao_nova: string; personalizacoes_mantidas: number; personalizacoes_descartadas: string[] }>(`/template-instances/${encodeURIComponent(inst.id)}/rebase`, { method: 'POST', body: {} });
      if (res.updated) {
        setRebaseResult(res);
        toast('success', 'Instância atualizada para a nova versão do modelo', `${res.personalizacoes_mantidas} personalização(ões) preservada(s).`);
      } else {
        toast('info', 'Nada a atualizar', res.message ?? 'A instância já está na versão atual.');
      }
      await refresh();
    } catch (e) {
      toast('error', 'Falha ao atualizar instância', errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  const duplicateInstance = async (inst: TemplateInstance) => {
    setBusyId(inst.id);
    try {
      const dup = await api<TemplateInstance>(`/template-instances/${encodeURIComponent(inst.id)}/duplicate`, { method: 'POST', body: {} });
      toast('success', 'Instância duplicada', `${dup.nome_personalizado} (${dup.id})`);
      await refresh();
    } catch (e) {
      toast('error', 'Não foi possível duplicar', errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  const toggleInstance = async (inst: TemplateInstance) => {
    setBusyId(inst.id);
    try {
      await api(`/template-instances/${encodeURIComponent(inst.id)}`, { method: 'PUT', body: { status: inst.status === 'Ativo' ? 'Inativo' : 'Ativo' } });
      await refresh();
    } catch (e) {
      toast('error', 'Não foi possível alterar o status', errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  const removeTemplate = async () => {
    if (!removingTpl) return;
    try {
      await api(`/templates/${encodeURIComponent(removingTpl.id)}`, { method: 'DELETE' });
      toast('success', 'Modelo excluído');
      setRemovingTpl(null);
      await refresh();
    } catch (e) {
      toast('error', 'Não foi possível excluir', errorMessage(e));
      setRemovingTpl(null);
    }
  };

  const uninstallInstance = async () => {
    if (!removingInst) return;
    setBusyId(removingInst.id);
    try {
      await api(`/template-instances/${encodeURIComponent(removingInst.id)}`, { method: 'DELETE' });
      toast('success', 'Instância desinstalada');
      setRemovingInst(null);
      await refresh();
    } catch (e) {
      toast('error', 'Não foi possível desinstalar', errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  const tpls = tplQuery.data?.items ?? [];
  const instances = instQuery.data?.items ?? [];

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Biblioteca de templates</h2>
          <p>Modelos prontos por segmento (documentos, rotinas e guias) com conteúdo estruturado em JSON. Instale em um cliente, personalize campos e seções e atualize a instância quando o modelo evoluir sem perder suas personalizações.</p>
        </div>
        <div className="page-intro-actions">
          <button type="button" className="btn" onClick={() => setEditing({ tpl: null })}><Plus size={15} /> Novo modelo</button>
          <button type="button" className="btn" onClick={() => { refresh(); toast('info', 'Biblioteca atualizada'); }}><RefreshCw size={15} /> Atualizar</button>
        </div>
      </div>

      <div className="tabs" role="tablist">
        <button type="button" role="tab" aria-selected={tab === 'biblioteca'} className={`tab ${tab === 'biblioteca' ? 'active' : ''}`} onClick={() => setTab('biblioteca')}>
          <BookMarked size={15} /> Biblioteca <span className="tab-count">{tplQuery.data?.total ?? '…'}</span>
        </button>
        <button type="button" role="tab" aria-selected={tab === 'instancias'} className={`tab ${tab === 'instancias' ? 'active' : ''}`} onClick={() => setTab('instancias')}>
          <Layers size={15} /> Minhas instâncias <span className="tab-count">{instQuery.data?.total ?? '…'}</span>
        </button>
      </div>

      {tab === 'biblioteca' && (
        <>
          <Card>
            <div className="toolbar wrap">
              <div className="search-box">
                <Search size={16} />
                <input
                  value={searchInput}
                  onChange={(e) => {
                    setSearchInput(e.target.value);
                    window.setTimeout(() => setSearch(e.target.value), 250);
                  }}
                  placeholder="Buscar por nome, descrição, código…"
                  aria-label="Buscar modelos"
                />
              </div>
              <select value={categoria} onChange={(e) => setCategoria(e.target.value)} aria-label="Filtrar categoria">
                <option value="">Todas as categorias</option>
                {(tplQuery.data?.categorias ?? []).map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <select value={segmento} onChange={(e) => setSegmento(e.target.value)} aria-label="Filtrar segmento">
                <option value="">Todos os segmentos</option>
                {(tplQuery.data?.segmentos ?? []).map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
              {(search || categoria || segmento) && (
                <button type="button" className="btn btn-sm" onClick={() => { setSearch(''); setSearchInput(''); setCategoria(''); setSegmento(''); }}>Limpar filtros</button>
              )}
            </div>
          </Card>

          {tplQuery.isError && <ErrorBox message={errorMessage(tplQuery.error)} onRetry={() => tplQuery.refetch()} />}
          {tplQuery.isLoading ? (
            <Spinner label="Carregando biblioteca…" />
          ) : tpls.length === 0 ? (
            <Card><EmptyState title="Nenhum modelo encontrado" hint="Ajuste os filtros ou crie um modelo personalizado." /></Card>
          ) : (
            <div className="card-grid">
              {tpls.map((t) => (
                <article key={t.id} className="tpl-card">
                  <div className="tpl-card-top">
                    <Badge tone="info">{t.segmento}</Badge>
                    <Badge tone="neutral">{t.categoria}</Badge>
                    {t.builtin ? <Badge tone="accent">integrado</Badge> : <Badge tone="success">personalizado</Badge>}
                    {!t.ativo && <Badge tone="danger">inativo</Badge>}
                  </div>
                  <h3>{t.nome}</h3>
                  <p>{truncate(t.descricao, 150)}</p>
                  <div className="tpl-meta">
                    <span className="mono">{t.codigo}</span>
                    <span>v{t.versao}</span>
                    <span>{t.conteudo_json?.secoes?.length ?? 0} seção(ões)</span>
                  </div>
                  <div className="tpl-card-actions">
                    <button type="button" className="btn btn-sm btn-primary" onClick={() => setPreview(t)}><FileText size={13} /> Pré-visualizar</button>
                    <button type="button" className="btn btn-sm" onClick={() => setInstalling(t)}><Sparkles size={13} /> Instalar</button>
                    <button type="button" className="btn btn-sm" onClick={() => duplicateAsCustom(t)} title="Criar modelo personalizado a partir deste"><Copy size={13} /></button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </>
      )}

      {tab === 'instancias' && (
        <>
          {instQuery.isError && <ErrorBox message={errorMessage(instQuery.error)} onRetry={() => instQuery.refetch()} />}
          {instQuery.isLoading ? (
            <Spinner label="Carregando instâncias…" />
          ) : instances.length === 0 ? (
            <Card>
              <EmptyState
                title="Nenhuma instância instalada"
                hint="Escolha um modelo na Biblioteca e clique em Instalar para criar a primeira instância (vinculada ou não a um cliente)."
                action={<button type="button" className="btn btn-primary" onClick={() => setTab('biblioteca')}>Ir para a Biblioteca</button>}
              />
            </Card>
          ) : (
            <div className="card-grid">
              {instances.map((inst) => (
                <article key={inst.id} className="tpl-card instance-card">
                  <div className="tpl-card-top">
                    <Badge tone={statusTone(inst.status)}>{inst.status}</Badge>
                    {inst.atualizacao_disponivel && <Badge tone="warning">atualização disponível</Badge>}
                    {inst.total_personalizacoes ? <Badge tone="accent">{inst.total_personalizacoes} personalização(ões)</Badge> : null}
                  </div>
                  <h3>{inst.nome_personalizado}</h3>
                  <p className="tpl-inst-ref">{inst.template_nome ?? inst.id_template} · {inst.cliente_nome ?? 'sem cliente vinculado'}</p>
                  <div className="tpl-meta">
                    <span className="mono">{inst.id}</span>
                    <span>origem v{inst.versao_template_origem ?? '—'} → atual v{inst.template_versao_atual ?? '—'}</span>
                    <span>atualizada em {dateTimeBR(inst.updated_at)}</span>
                  </div>
                  <div className="tpl-card-actions">
                    <button type="button" className="btn btn-sm btn-primary" onClick={() => setCustomizing(inst)} disabled={busyId === inst.id}><Pencil size={13} /> Personalizar</button>
                    {inst.atualizacao_disponivel && (
                      <button type="button" className="btn btn-sm btn-warn" onClick={() => rebase(inst)} disabled={busyId === inst.id}><RefreshCw size={13} /> Atualizar modelo</button>
                    )}
                    <button type="button" className="btn btn-sm" onClick={() => duplicateInstance(inst)} disabled={busyId === inst.id}><Copy size={13} /> Duplicar</button>
                    <button type="button" className="btn btn-sm" onClick={() => toggleInstance(inst)} disabled={busyId === inst.id}>{inst.status === 'Ativo' ? <XCircle size={13} /> : <CheckCircle2 size={13} />} {inst.status === 'Ativo' ? 'Desativar' : 'Ativar'}</button>
                    <button type="button" className="btn btn-sm btn-ghost-danger" onClick={() => setRemovingInst(inst)} disabled={busyId === inst.id}><Trash2 size={13} /> Desinstalar</button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </>
      )}

      {preview && (
        <Modal
          open
          title={preview.nome}
          subtitle={`${preview.codigo} · v${preview.versao} · ${preview.segmento} · ${preview.categoria}`}
          onClose={() => setPreview(null)}
          size="lg"
          footer={
            <>
              {preview.builtin ? (
                <button type="button" className="btn" onClick={() => duplicateAsCustom(preview)}><Copy size={14} /> Duplicar como modelo personalizado</button>
              ) : (
                <>
                  <button type="button" className="btn" onClick={() => { setPreview(null); setEditing({ tpl: preview }); }}><Pencil size={14} /> Editar modelo</button>
                  <button type="button" className="btn btn-ghost-danger" onClick={() => { setRemovingTpl(preview); setPreview(null); }}><Trash2 size={14} /> Excluir</button>
                </>
              )}
              <button type="button" className="btn btn-primary" onClick={() => { setInstalling(preview); setPreview(null); }}><Sparkles size={14} /> Instalar modelo</button>
            </>
          }
        >
          {preview.descricao && <p className="tpl-desc">{preview.descricao}</p>}
          {preview.instrucoes && <div className="info-box"><BookMarked size={16} /><div><strong>Instruções:</strong> {preview.instrucoes}</div></div>}
          <TemplatePreviewContent content={preview.conteudo_json ?? {}} />
          {(Boolean(preview.changelog) || (Array.isArray(preview.dependencias_json) && preview.dependencias_json.length > 0)) && (
            <div className="tpl-extra">
              {preview.changelog && <p><strong>Changelog:</strong> {preview.changelog}</p>}
              {Array.isArray(preview.dependencias_json) && preview.dependencias_json.length > 0 && (
                <p><strong>Dependências:</strong> {(preview.dependencias_json as unknown[]).map(String).join(' · ')}</p>
              )}
            </div>
          )}
        </Modal>
      )}

      {installing && <InstallModal template={installing} onClose={() => setInstalling(null)} />}
      {editing && (
        <TemplateFormModal
          template={editing.tpl}
          onClose={() => setEditing(null)}
          onSaved={() => { refresh(); }}
        />
      )}
      {customizing && <InstanceCustomizeModal instance={customizing} onClose={() => setCustomizing(null)} />}

      {removingTpl && (
        <ConfirmModal
          open
          title="Excluir modelo personalizado?"
          tone="danger"
          confirmLabel="Excluir modelo"
          onClose={() => setRemovingTpl(null)}
          onConfirm={removeTemplate}
        >
          <p>Excluir <strong>{removingTpl.nome}</strong>? Modelos com instâncias vinculadas não podem ser excluídos (desinstale as instâncias antes).</p>
        </ConfirmModal>
      )}
      {removingInst && (
        <ConfirmModal
          open
          title="Desinstalar instância?"
          tone="danger"
          confirmLabel="Desinstalar"
          busy={busyId === removingInst.id}
          onClose={() => setRemovingInst(null)}
          onConfirm={uninstallInstance}
        >
          <p>Desinstalar <strong>{removingInst.nome_personalizado}</strong> remove a instância e suas personalizações deste banco local. O modelo original permanece na biblioteca.</p>
        </ConfirmModal>
      )}
      {rebaseResult && (
        <Modal open title="Instância atualizada" subtitle={`Versão ${rebaseResult.versao_anterior} → ${rebaseResult.versao_nova}`} onClose={() => setRebaseResult(null)} size="sm" footer={<button type="button" className="btn btn-primary" onClick={() => setRebaseResult(null)}>Entendi</button>}>
          <div className="info-box"><CheckCircle2 size={16} /><div><strong>{rebaseResult.personalizacoes_mantidas}</strong> personalização(ões) preservada(s) — caminhos que continuam existindo no novo conteúdo do modelo.</div></div>
          {rebaseResult.personalizacoes_descartadas.length > 0 ? (
            <div className="warn-box">
              <strong>Personalizações descartadas ({rebaseResult.personalizacoes_descartadas.length}):</strong>
              <ul>{rebaseResult.personalizacoes_descartadas.map((d) => <li key={d}><code>{d}</code></li>)}</ul>
              <p>Esses campos/seções não existem mais na versão atual do modelo.</p>
            </div>
          ) : (
            <p className="hint">Nenhuma personalização precisou ser descartada.</p>
          )}
        </Modal>
      )}
    </div>
  );
}

export type { Rec };
