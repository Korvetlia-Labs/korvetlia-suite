import { useQuery } from '@tanstack/react-query';
import { Download, FileSpreadsheet, FileText, Table2 } from 'lucide-react';
import { api, downloadGet, errorMessage, isTauriRuntime } from '../api';
import { useUi } from '../store';
import { Badge, Card, ErrorBox, Spinner } from '../components/ui';

interface ReportItem { code: string; title: string; description: string; json: string; csv: string; pdf: string }
interface ReportsList { formats: string[]; reports: ReportItem[] }
interface CsvModel { entity: string; label: string; headers: string[]; url: string }
interface CsvModels { total: number; delimiter: string; encoding: string; items: CsvModel[]; note: string }

export function ReportsPage() {
  const toast = useUi((s) => s.toast);
  const reports = useQuery({ queryKey: ['reports'], queryFn: () => api<ReportsList>('/reports') });
  const models = useQuery({ queryKey: ['csv-models'], queryFn: () => api<CsvModels>('/models/csv') });

  const nativeDownload = async (path: string, fallback: string, title: string) => {
    try {
      const res = await downloadGet(path, fallback);
      toast('success', 'Download concluído', res.savedPath ? `${res.filename} salvo em ${res.savedPath}` : `${title}: ${res.filename}`);
    } catch (e) {
      toast('error', 'Download não realizado', errorMessage(e));
    }
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Relatórios e modelos CSV</h2>
          <p>Relatórios gerenciais gerados em tempo real a partir do banco SQLite local, com exportação em JSON, CSV (UTF-8 com BOM) e PDF nativo. Os modelos CSV servem de base para importação por entidade.</p>
        </div>
      </div>

      {reports.isError && <ErrorBox message={errorMessage(reports.error)} onRetry={() => reports.refetch()} />}
      {reports.isLoading && <Spinner label="Carregando relatórios…" />}
      {reports.data && (
        <Card title="Relatórios disponíveis" subtitle="Dados reais; nenhum relatório substitui contabilidade ou sistema fiscal oficial.">
          <div className="docs-grid">
            {reports.data.reports.map((r) => (
              <article key={r.code} className="doc-card">
                <div className="doc-card-head">
                  <FileText size={18} />
                  <div>
                    <h3>{r.title}</h3>
                    <Badge tone="neutral">{r.code}</Badge>
                  </div>
                </div>
                <p>{r.description}</p>
                <div className="quick-links">
                  <a className="btn btn-sm" href={`/api/reports/${r.code}`} target="_blank" rel="noreferrer" onClick={(e) => { if (isTauriRuntime()) { e.preventDefault(); void nativeDownload(`/api/reports/${r.code}`, `relatorio-${r.code}.json`, r.title); } }}><Table2 size={13} /> JSON</a>
                  <a className="btn btn-sm" href={`/api/reports/${r.code}?format=csv`} download onClick={(e) => { if (isTauriRuntime()) { e.preventDefault(); void nativeDownload(`/api/reports/${r.code}?format=csv`, `relatorio-${r.code}.csv`, r.title); } else { toast('info', 'Download iniciado', `${r.title} (CSV)`); } }}><Download size={13} /> CSV</a>
                  <a className="btn btn-sm" href={`/api/reports/${r.code}?format=pdf`} download onClick={(e) => { if (isTauriRuntime()) { e.preventDefault(); void nativeDownload(`/api/reports/${r.code}?format=pdf`, `relatorio-${r.code}.pdf`, r.title); } else { toast('info', 'Download iniciado', `${r.title} (PDF)`); } }}><FileText size={13} /> PDF</a>
                </div>
              </article>
            ))}
          </div>
        </Card>
      )}

      {models.isError && <ErrorBox message={errorMessage(models.error)} onRetry={() => models.refetch()} />}
      {models.data && (
        <Card title="Modelos CSV por entidade" subtitle={`${models.data.total} modelos · ${models.data.encoding} · separador "${models.data.delimiter}"`}>
          <p className="hint">{models.data.note}</p>
          <div className="table-wrap">
            <table className="data-table compact">
              <thead><tr><th>Entidade</th><th>Rótulo</th><th>Colunas</th><th>Modelo</th></tr></thead>
              <tbody>
                {models.data.items.map((m) => (
                  <tr key={m.entity}>
                    <td className="mono">{m.entity}</td>
                    <td>{m.label}</td>
                    <td>{m.headers.length}</td>
                    <td><a className="btn btn-sm" href={m.url} download onClick={(e) => { if (isTauriRuntime()) { e.preventDefault(); void nativeDownload(m.url, `modelo-${m.entity}.csv`, m.label); } }}><FileSpreadsheet size={13} /> modelo-{m.entity}.csv</a></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
}
