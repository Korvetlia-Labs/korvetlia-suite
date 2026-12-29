import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Play } from 'lucide-react';
import { api, errorMessage } from '../api';
import type { Execution, Kit, OptionItem } from '../types';
import { todayISO } from '../lib/format';
import { useUi } from '../store';
import { Modal } from './Modal';

export function StartExecutionModal({
  kit, onClose, onStarted,
}: {
  kit?: Kit;
  onClose: () => void;
  onStarted?: (exec: Execution) => void;
}) {
  const qc = useQueryClient();
  const toast = useUi((s) => s.toast);
  const navigate = useNavigate();
  const [kitId, setKitId] = useState(kit?.id ?? '');
  const [cliente, setCliente] = useState('');
  const [projeto, setProjeto] = useState('');
  const [nome, setNome] = useState('');
  const [responsavel, setResponsavel] = useState('');
  const [inicio, setInicio] = useState(todayISO());
  const [prazo, setPrazo] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const kits = useQuery({ queryKey: ['kits', 'all-options'], queryFn: () => api<{ items: Kit[] }>('/kits'), enabled: !kit });
  const clients = useQuery({ queryKey: ['options', 'clients'], queryFn: () => api<{ items: OptionItem[] }>('/options/clients?limit=1000') });
  const projects = useQuery({ queryKey: ['options', 'projects'], queryFn: () => api<{ items: OptionItem[] }>('/options/projects?limit=1000') });

  const submit = async () => {
    if (!kitId) {
      setError('Selecione um kit.');
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const exec = await api<Execution>('/kit-executions', {
        method: 'POST',
        body: {
          id_kit: kitId, id_cliente: cliente || null, id_projeto: projeto || null,
          nome: nome.trim() || undefined, responsavel: responsavel.trim() || undefined,
          data_inicio: inicio, prazo: prazo || null,
        },
      });
      toast('success', 'Execução iniciada', `${exec.nome} (${exec.id})`);
      await qc.invalidateQueries({ queryKey: ['executions'] });
      await qc.invalidateQueries({ queryKey: ['dashboard'] });
      if (onStarted) onStarted(exec);
      onClose();
      navigate(`/execucoes/${exec.id}`);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Modal
      open
      title="Iniciar execução de kit"
      subtitle={kit ? `${kit.nome} · ${kit.componentes?.length ?? kit.total_componentes ?? 0} componente(s)` : 'Escolha o kit e vincule a um cliente e/ou projeto'}
      onClose={onClose}
      size="md"
      footer={
        <>
          <button type="button" className="btn" onClick={onClose} disabled={busy}>Cancelar</button>
          <button type="button" className="btn btn-primary" onClick={submit} disabled={busy}><Play size={14} /> {busy ? 'Iniciando…' : 'Iniciar execução'}</button>
        </>
      }
    >
      {error && <div className="error-box" role="alert">{error}</div>}
      <p className="hint">A execução congela uma cópia dos componentes do kit no momento do início. Alterações posteriores no kit não afetam execuções já iniciadas.</p>
      <div className="form-grid">
        {!kit && (
          <div className="field field-wide">
            <label>Kit *</label>
            <select value={kitId} onChange={(e) => setKitId(e.target.value)}>
              <option value="">— selecione —</option>
              {(kits.data?.items ?? []).filter((k) => k.status !== 'Arquivado').map((k) => (
                <option key={k.id} value={k.id}>{k.nome} (v{k.versao})</option>
              ))}
            </select>
          </div>
        )}
        <div className="field">
          <label>Cliente (opcional)</label>
          <select value={cliente} onChange={(e) => setCliente(e.target.value)}>
            <option value="">— sem cliente —</option>
            {(clients.data?.items ?? []).map((c) => <option key={c.id} value={c.id}>{c.label}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Projeto (opcional)</label>
          <select value={projeto} onChange={(e) => setProjeto(e.target.value)}>
            <option value="">— sem projeto —</option>
            {(projects.data?.items ?? []).map((p) => <option key={p.id} value={p.id}>{p.label}</option>)}
          </select>
        </div>
        <div className="field field-wide">
          <label>Nome da execução</label>
          <input value={nome} onChange={(e) => setNome(e.target.value)} placeholder="Em branco: nome do kit + cliente/data" />
        </div>
        <div className="field">
          <label>Responsável</label>
          <input value={responsavel} onChange={(e) => setResponsavel(e.target.value)} placeholder="Quem conduz a execução" />
        </div>
        <div className="field">
          <label>Início *</label>
          <input type="date" value={inicio} onChange={(e) => setInicio(e.target.value)} />
        </div>
        <div className="field">
          <label>Prazo final (opcional)</label>
          <input type="date" value={prazo} onChange={(e) => setPrazo(e.target.value)} />
        </div>
      </div>
    </Modal>
  );
}
