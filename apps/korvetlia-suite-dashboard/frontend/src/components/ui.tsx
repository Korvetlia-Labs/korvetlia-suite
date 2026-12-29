import type { ReactNode } from 'react';
import { AlertTriangle, Inbox, Loader2, RefreshCw } from 'lucide-react';

export type Tone = 'neutral' | 'success' | 'warning' | 'danger' | 'info' | 'accent';

export function Badge({ children, tone = 'neutral' }: { children: ReactNode; tone?: Tone }) {
  return <span className={`badge badge-${tone}`}>{children}</span>;
}

export function statusTone(status: string): Tone {
  const s = (status || '').toLowerCase();
  if (['ativo', 'recebido', 'pago', 'concluído', 'concluida', 'concluída', 'entregue', 'faturado', 'recebida', 'publicado', 'ok', 'sim', 'vigente', 'liquidado', 'ganho'].some((x) => s === x || s.startsWith(x))) return 'success';
  if (['cancelado', 'cancelada', 'perdido', 'descartado', 'vencido', 'erro', 'error', 'arquivado', 'inativo', 'recusado'].some((x) => s === x)) return 'danger';
  if (['vencido', 'atrasada', 'atrasado', 'acima do orçamento', 'parcial', 'a vencer', 'excesso', 'sem estoque'].some((x) => s.includes(x))) return 'warning';
  if (['em andamento', 'em aberto', 'aberto', 'orçamento', 'rascunho', 'qualificado', 'planejado', 'planejada', 'solicitada', 'aprovada', 'aberta', 'em execução', 'em separação', 'aguardando aprovação', 'pausado', 'pausada', 'no limite'].some((x) => s.includes(x))) return 'info';
  return 'neutral';
}

export function Spinner({ label }: { label?: string }) {
  return (
    <div className="spinner-wrap">
      <Loader2 size={20} className="spin" />
      {label && <span>{label}</span>}
    </div>
  );
}

export function ErrorBox({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="error-box" role="alert">
      <AlertTriangle size={18} />
      <div className="grow">{message}</div>
      {onRetry && (
        <button className="btn btn-sm" onClick={onRetry}>
          <RefreshCw size={14} /> Tentar novamente
        </button>
      )}
    </div>
  );
}

export function EmptyState({ title, hint, action }: { title: string; hint?: string; action?: ReactNode }) {
  return (
    <div className="empty-state">
      <Inbox size={28} />
      <strong>{title}</strong>
      {hint && <span>{hint}</span>}
      {action}
    </div>
  );
}

export function StatCard({
  label, value, hint, tone = 'neutral', icon, footer,
}: { label: string; value: ReactNode; hint?: ReactNode; tone?: Tone; icon?: ReactNode; footer?: ReactNode }) {
  return (
    <div className={`stat-card stat-${tone}`}>
      <div className="stat-head">
        <span className="stat-label">{label}</span>
        {icon && <span className="stat-icon">{icon}</span>}
      </div>
      <div className="stat-value">{value}</div>
      {hint && <div className="stat-hint">{hint}</div>}
      {footer}
    </div>
  );
}

export function ProgressBar({ value, tone = 'accent', label }: { value: number; tone?: Tone; label?: string }) {
  const pctv = Math.max(0, Math.min(1, Number.isFinite(value) ? value : 0));
  return (
    <div className="progress" title={label ?? `${Math.round(pctv * 100)}%`}>
      <div className={`progress-fill progress-${tone}`} style={{ width: `${pctv * 100}%` }} />
    </div>
  );
}

export function Card({ title, subtitle, actions, children, className = '' }: { title?: ReactNode; subtitle?: ReactNode; actions?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`card ${className}`}>
      {(title || actions) && (
        <header className="card-head">
          <div>
            {title && <h2 className="card-title">{title}</h2>}
            {subtitle && <p className="card-subtitle">{subtitle}</p>}
          </div>
          {actions && <div className="card-actions">{actions}</div>}
        </header>
      )}
      <div className="card-body">{children}</div>
    </section>
  );
}
