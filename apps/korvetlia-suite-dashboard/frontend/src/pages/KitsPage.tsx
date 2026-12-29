import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Copy, PackageOpen, Play, Plus, RefreshCw, Search } from 'lucide-react';
import { api, errorMessage, qs } from '../api';
import type { Kit } from '../types';
import { truncate } from '../lib/format';
import { useUi } from '../store';
import { Badge, Card, EmptyState, ErrorBox, Spinner, statusTone } from '../components/ui';
import { Modal } from '../components/Modal';
import { StartExecutionModal } from '../components/StartExecutionModal';

function DeriveKitModal({ source, onClose }: { source: Kit; onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const navigate = useNavigate();
  const [nome, setNome] = useState(`${source.nome} (cópia)`);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      const kit = await api<Kit>('/kits', { method: 'POST', body: { derivar_de: source.id, nome: nome.trim() } });
      toast('success', 'Kit derivado', `${kit.nome} (${kit.id}) — personalize componentes e publique uma nova versão.`);
      await qc.invalidateQueries({ queryKey: ['kits'] });
      onClose();
      navigate(`/kits/${kit.id}`);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Modal
      open
      title="Derivar kit"
      subtitle={`Origem: ${source.nome} (${source.codigo})`}
      onClose={onClose}
      size="sm"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy || !nome.trim()}>{busy ? 'Criando…' : 'Criar cópia personalizável'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <p className="hint">A cópia recebe todos os componentes do kit de origem (sem alterar o original) e nasce como rascunho personalizado, com versão 1.0.0.</p>
      <div className="field">
        <label>Nome do novo kit *</label>
        <input value={nome} onChange={(e) => setNome(e.target.value)} />
      </div>
    </Modal>
  );
}

function NewKitModal({ onClose }: { onClose: () => void }) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const navigate = useNavigate();
  const [nome, setNome] = useState('');
  const [categoria, setCategoria] = useState('Personalizado');
  const [segmento, setSegmento] = useState('Todos');
  const [descricao, setDescricao] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      const kit = await api<Kit>('/kits', { method: 'POST', body: { nome: nome.trim(), categoria, segmento, descricao } });
      toast('success', 'Kit criado', 'Adicione componentes e publique a primeira versão.');
      await qc.invalidateQueries({ queryKey: ['kits'] });
      onClose();
      navigate(`/kits/${kit.id}`);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Modal
      open
      title="Novo kit operacional"
      subtitle="Comece em branco e monte o kit com formulários, checklists, POPs, briefings, mensagens, jornadas, planos e manuais."
      onClose={onClose}
      size="md"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy || !nome.trim()}>{busy ? 'Criando…' : 'Criar kit em branco'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <div className="form-grid">
        <div className="field field-wide"><label>Nome *</label><input value={nome} onChange={(e) => setNome(e.target.value)} placeholder="Ex.: Rotina de abertura de loja" /></div>
        <div className="field"><label>Categoria</label><input value={categoria} onChange={(e) => setCategoria(e.target.value)} /></div>
        <div className="field"><label>Segmento</label><input value={segmento} onChange={(e) => setSegmento(e.target.value)} /></div>
        <div className="field field-wide"><label>Descrição</label><textarea rows={3} value={descricao} onChange={(e) => setDescricao(e.target.value)} /></div>
      </div>
    </Modal>
  );
}

export function KitsPage() {
  const navigate = useNavigate();
  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [categoria, setCategoria] = useState('');
  const [segmento, setSegmento] = useState('');
  const [executing, setExecuting] = useState<Kit | null>(null);
  const [deriving, setDeriving] = useState<Kit | null>(null);
  const [creating, setCreating] = useState(false);
  const qc = useQueryClient();

  const query = useQuery({
    queryKey: ['kits', 'list', search, categoria, segmento],
    queryFn: () => api<{ items: Kit[]; total: number; categorias: string[]; segmentos: string[] }>(`/kits${qs({ search, categoria, segmento })}`),
  });
  const kits = query.data?.items ?? [];

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Kits operacionais</h2>
          <p>Combine formulários, checklists, POPs, briefings, mensagens, jornadas, planos de ação e manuais em roteiros executáveis. Inicie uma execução para um cliente ou projeto, marque itens com evidências, responda formulários e gere o relatório final.</p>
        </div>
        <div className="page-intro-actions">
          <button type="button" className="btn" onClick={() => { qc.invalidateQueries({ queryKey: ['kits'] }); }}><RefreshCw size={15} /> Atualizar</button>
          <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}><Plus size={16} /> Novo kit</button>
        </div>
      </div>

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
              placeholder="Buscar kits por nome, descrição, código…"
              aria-label="Buscar kits"
            />
          </div>
          <select value={categoria} onChange={(e) => setCategoria(e.target.value)} aria-label="Filtrar categoria">
            <option value="">Todas as categorias</option>
            {(query.data?.categorias ?? []).map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <select value={segmento} onChange={(e) => setSegmento(e.target.value)} aria-label="Filtrar segmento">
            <option value="">Todos os segmentos</option>
            {(query.data?.segmentos ?? []).map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
          <span className="toolbar-info">{query.data?.total ?? 0} kit(s)</span>
        </div>
      </Card>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      {query.isLoading ? (
        <Spinner label="Carregando kits…" />
      ) : kits.length === 0 ? (
        <Card><EmptyState title="Nenhum kit encontrado" hint="Ajuste os filtros ou crie um novo kit operacional." action={<button type="button" className="btn btn-primary" onClick={() => setCreating(true)}><Plus size={15} /> Novo kit</button>} /></Card>
      ) : (
        <div className="card-grid">
          {kits.map((k) => (
            <article key={k.id} className="tpl-card kit-card">
              <div className="tpl-card-top">
                {k.categoria && <Badge tone="info">{k.categoria}</Badge>}
                {k.segmento && <Badge tone="neutral">{k.segmento}</Badge>}
                {k.builtin ? <Badge tone="accent">integrado</Badge> : <Badge tone="success">personalizado</Badge>}
                <Badge tone={statusTone(k.status)}>{k.status}</Badge>
              </div>
              <h3>{k.nome}</h3>
              <p>{truncate(k.descricao, 150)}</p>
              <div className="tpl-meta">
                <span className="mono">{k.codigo}</span>
                <span>v{k.versao}</span>
                <span><PackageOpen size={12} /> {k.total_componentes ?? 0} componente(s)</span>
              </div>
              <div className="tpl-card-actions">
                <button type="button" className="btn btn-sm btn-primary" onClick={() => navigate(`/kits/${k.id}`)}>Abrir kit</button>
                <button type="button" className="btn btn-sm" onClick={() => setExecuting(k)} disabled={k.status === 'Arquivado'} title={k.status === 'Arquivado' ? 'Kit arquivado não pode ser executado' : undefined}><Play size={13} /> Executar</button>
                <button type="button" className="btn btn-sm" onClick={() => setDeriving(k)}><Copy size={13} /> Derivar</button>
              </div>
            </article>
          ))}
        </div>
      )}

      {executing && <StartExecutionModal kit={executing} onClose={() => setExecuting(null)} />}
      {deriving && <DeriveKitModal source={deriving} onClose={() => setDeriving(null)} />}
      {creating && <NewKitModal onClose={() => setCreating(false)} />}
    </div>
  );
}
