import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { RefreshCw, ScrollText } from 'lucide-react';
import { api, errorMessage } from '../api';
import { dateTimeBR } from '../lib/format';
import { Badge, Card, EmptyState, ErrorBox, Spinner } from '../components/ui';

interface AuditRow {
  id: number;
  ts: string;
  ator: string;
  acao: string;
  entidade?: string | null;
  registro_id?: string | null;
  detalhes?: string | null;
}

const acaoTone = (acao: string) => {
  if (acao.startsWith('excluir') || acao.startsWith('desinstalar') || acao.startsWith('cancelar')) return 'danger' as const;
  if (acao.startsWith('criar') || acao.startsWith('instalar') || acao.startsWith('iniciar') || acao.startsWith('concluir') || acao.startsWith('importar') || acao.startsWith('restaurar')) return 'success' as const;
  if (acao.includes('backup') || acao.includes('atualizar') || acao.includes('nova_versao')) return 'info' as const;
  return 'neutral' as const;
};

export function AuditPage() {
  const [limit, setLimit] = useState(100);
  const query = useQuery({ queryKey: ['audit', limit], queryFn: () => api<{ items: AuditRow[]; total: number }>(`/audit?limit=${limit}`) });
  const items = query.data?.items ?? [];

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Trilha de auditoria</h2>
          <p>Registro local das operações que alteram dados: criação, edição, exclusão, importação, backup, restauração, instalação de modelos, execução de kits e respostas de formulários. Fica no próprio SQLite (<code>audit_log</code>), sem envio externo.</p>
        </div>
        <div className="page-intro-actions">
          <select value={limit} onChange={(e) => setLimit(Number(e.target.value))} aria-label="Quantidade de registros">
            <option value={50}>Últimos 50</option>
            <option value={100}>Últimos 100</option>
            <option value={250}>Últimos 250</option>
            <option value={500}>Últimos 500</option>
          </select>
          <button type="button" className="btn" onClick={() => query.refetch()}><RefreshCw size={15} /> Atualizar</button>
        </div>
      </div>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      <Card title={<span><ScrollText size={17} /> Eventos recentes</span>} subtitle={`${items.length} evento(s) exibido(s)`}>
        {query.isLoading ? (
          <Spinner label="Carregando auditoria…" />
        ) : items.length === 0 ? (
          <EmptyState title="Nenhum evento registrado ainda" hint="As ações feitas no dashboard aparecem aqui automaticamente." />
        ) : (
          <div className="table-wrap">
            <table className="data-table compact">
              <thead>
                <tr><th>#</th><th>Quando</th><th>Ator</th><th>Ação</th><th>Entidade</th><th>Registro</th><th>Detalhes</th></tr>
              </thead>
              <tbody>
                {items.map((a) => (
                  <tr key={a.id}>
                    <td className="mono">{a.id}</td>
                    <td>{dateTimeBR(a.ts)}</td>
                    <td>{a.ator}</td>
                    <td><Badge tone={acaoTone(a.acao)}>{a.acao}</Badge></td>
                    <td>{a.entidade ?? '—'}</td>
                    <td className="mono">{a.registro_id ?? '—'}</td>
                    <td>{a.detalhes ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
