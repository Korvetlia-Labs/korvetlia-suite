import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { AlertTriangle, ListChecks, Plus, RefreshCw } from 'lucide-react';
import { api, errorMessage, qs } from '../api';
import type { Execution } from '../types';
import { dateBR, pct } from '../lib/format';
import { Badge, Card, EmptyState, ErrorBox, ProgressBar, Spinner, statusTone } from '../components/ui';
import { StartExecutionModal } from '../components/StartExecutionModal';

export function ExecutionsPage() {
  const navigate = useNavigate();
  const [status, setStatus] = useState('');
  const [starting, setStarting] = useState(false);
  const query = useQuery({
    queryKey: ['executions', status],
    queryFn: () => api<{ items: Execution[]; total: number }>(`/kit-executions${qs({ status })}`),
  });
  const items = query.data?.items ?? [];

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Execuções de kits</h2>
          <p>Cada execução é um roteiro em andamento vinculado a um kit (e opcionalmente a cliente e projeto). Marque itens de checklist com evidências, responda formulários, conclua componentes e gere o relatório ao finalizar.</p>
        </div>
        <div className="page-intro-actions">
          <button type="button" className="btn" onClick={() => query.refetch()}><RefreshCw size={15} /> Atualizar</button>
          <button type="button" className="btn btn-primary" onClick={() => setStarting(true)}><Plus size={16} /> Nova execução</button>
        </div>
      </div>

      <Card>
        <div className="toolbar wrap">
          <div className="chips" role="group" aria-label="Filtrar por status">
            {[
              ['', 'Todas'],
              ['Em andamento', 'Em andamento'],
              ['Concluído', 'Concluídas'],
              ['Cancelado', 'Canceladas'],
            ].map(([v, label]) => (
              <button key={v} type="button" className={`chip ${status === v ? 'active' : ''}`} onClick={() => setStatus(v)}>{label}</button>
            ))}
          </div>
          <span className="toolbar-info">{query.data?.total ?? 0} execução(ões)</span>
        </div>
      </Card>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      {query.isLoading ? (
        <Spinner label="Carregando execuções…" />
      ) : items.length === 0 ? (
        <Card>
          <EmptyState
            title="Nenhuma execução encontrada"
            hint="Inicie uma execução a partir de um kit para acompanhar checklists, formulários, prazos e evidências."
            action={<button type="button" className="btn btn-primary" onClick={() => setStarting(true)}><Plus size={15} /> Nova execução</button>}
          />
        </Card>
      ) : (
        <div className="card-grid">
          {items.map((e) => (
            <article key={e.id} className="tpl-card exec-card">
              <div className="tpl-card-top">
                <Badge tone={statusTone(e.status)}>{e.status}</Badge>
                {e.atrasada && <Badge tone="warning"><AlertTriangle size={12} /> atrasada</Badge>}
                <Badge tone="neutral">{e.itens_concluidos ?? 0}/{e.total_itens ?? 0} itens</Badge>
              </div>
              <h3>{e.nome}</h3>
              <p className="tpl-inst-ref"><ListChecks size={13} /> {e.id_kit_nome ?? e.id_kit} · {e.id_cliente_nome ?? 'sem cliente'}</p>
              <div className="exec-progress">
                <ProgressBar value={e.progresso_percentual ?? 0} tone={e.status === 'Concluído' ? 'success' : e.atrasada ? 'warning' : 'accent'} />
                <span>{pct(e.progresso_percentual ?? 0)}</span>
              </div>
              <div className="tpl-meta">
                <span className="mono">{e.id}</span>
                <span>início {dateBR(e.data_inicio)}</span>
                <span>prazo {dateBR(e.prazo)}</span>
                {e.responsavel && <span>resp.: {e.responsavel}</span>}
              </div>
              <div className="tpl-card-actions">
                <button type="button" className="btn btn-sm btn-primary" onClick={() => navigate(`/execucoes/${e.id}`)}>Abrir execução</button>
                <Link className="btn btn-sm" to={`/kits/${e.id_kit}`}>Ver kit</Link>
              </div>
            </article>
          ))}
        </div>
      )}

      {starting && <StartExecutionModal onClose={() => setStarting(false)} />}
    </div>
  );
}
