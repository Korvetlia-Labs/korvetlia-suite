import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useMutation, useQuery } from '@tanstack/react-query';
import { AlertTriangle, BookOpen, Calculator as CalcIcon, Info, Play, Search, Sigma } from 'lucide-react';
import { api, errorMessage } from '../api';
import type { CalcResult, CalcValue, CalculatorMeta } from '../types';
import { brl, num, pct } from '../lib/format';
import { Badge, Card, EmptyState, ErrorBox, Spinner } from '../components/ui';

function formatCalcValue(v: unknown, fmt?: string | null, unit?: string | null): string {
  if (v === null || v === undefined || v === '') return '—';
  if (typeof v === 'boolean') return v ? 'Sim' : 'Não';
  if (typeof v === 'string') return v;
  const n = Number(v);
  if (!Number.isFinite(n)) return String(v);
  switch (fmt) {
    case 'money':
      return brl(n);
    case 'pct':
      return pct(n);
    case 'qty':
      return `${num(n, 4)}${unit && unit !== 'un' ? ` ${unit}` : ' un'}`;
    case 'int':
      return num(Math.round(n), 0);
    default:
      return unit === '%' ? `${num(n, 4)}%` : num(n, 4);
  }
}

function fmtUnit(unit?: string | null): string {
  if (!unit) return '';
  return unit === '%' ? '%' : unit;
}

export function CalculatorsPage() {
  const { code } = useParams();
  const navigate = useNavigate();
  const [filter, setFilter] = useState('');
  const listQuery = useQuery({
    queryKey: ['calculators'],
    queryFn: () => api<{ items: CalculatorMeta[]; total: number }>('/calculators'),
  });
  const all = listQuery.data?.items ?? [];
  const filtered = useMemo(() => {
    const t = filter.trim().toLowerCase();
    if (!t) return all;
    return all.filter((c) => `${c.code} ${c.title} ${c.category} ${c.objective ?? ''}`.toLowerCase().includes(t));
  }, [all, filter]);
  const grouped = useMemo(() => {
    const map = new Map<string, CalculatorMeta[]>();
    for (const c of filtered) {
      const arr = map.get(c.category) ?? [];
      arr.push(c);
      map.set(c.category, arr);
    }
    return Array.from(map.entries());
  }, [filtered]);

  const selected = all.find((c) => c.code === code) ?? null;
  useEffect(() => {
    if (!code && all.length > 0) navigate(`/calculadoras/${all[0].code}`, { replace: true });
  }, [code, all, navigate]);

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>45 calculadoras gerenciais</h2>
          <p>As mesmas fórmulas do schema oficial (C01–C14, F01–F16, E01–E10, T01–T05), avaliadas por um motor seguro em Rust — sem macros, sem eval e sem planilha. Memória de cálculo, interpretação, exemplo e avisos acompanham cada resultado.</p>
        </div>
        <div className="page-intro-actions">
          <Badge tone="success"><Sigma size={13} /> {all.length} de 45 carregadas</Badge>
        </div>
      </div>

      {listQuery.isError && <ErrorBox message={errorMessage(listQuery.error)} onRetry={() => listQuery.refetch()} />}

      <div className="calc-layout">
        <aside className="calc-list card">
          <div className="calc-search">
            <Search size={15} />
            <input value={filter} onChange={(e) => setFilter(e.target.value)} placeholder="Buscar calculadora…" aria-label="Buscar calculadora" />
          </div>
          <div className="calc-list-scroll">
            {listQuery.isLoading && <Spinner label="Carregando…" />}
            {grouped.map(([cat, items]) => (
              <div key={cat} className="calc-group">
                <div className="calc-group-title">{cat}</div>
                {items.map((c) => (
                  <button key={c.code} type="button" className={`calc-item ${selected?.code === c.code ? 'active' : ''}`} onClick={() => navigate(`/calculadoras/${c.code}`)}>
                    <span className="calc-code">{c.code}</span>
                    <span className="calc-name">{c.title}</span>
                  </button>
                ))}
              </div>
            ))}
            {!listQuery.isLoading && filtered.length === 0 && <p className="muted pad">Nenhuma calculadora encontrada.</p>}
          </div>
        </aside>

        <div className="calc-detail">
          {!selected ? (
            <Card>
              <EmptyState title="Selecione uma calculadora" hint="Escolha um item na lista ao lado para editar entradas e calcular." />
            </Card>
          ) : (
            <CalculatorDetail key={selected.code} calc={selected} />
          )}
        </div>
      </div>
    </div>
  );
}

function CalculatorDetail({ calc }: { calc: CalculatorMeta }) {
  const [values, setValues] = useState<Record<string, string>>(() => {
    const v: Record<string, string> = {};
    for (const i of calc.inputs) {
      const d = i.default;
      v[i.key] = d === null || d === undefined ? '' : String(d);
    }
    return v;
  });

  const mutation = useMutation({
    mutationFn: (inputs: Record<string, number | null>) => api<CalcResult>(`/calculators/${calc.code}/evaluate`, { method: 'POST', body: { inputs } }),
  });
  const { mutate, reset } = mutation;

  const run = () => {
    const inputs: Record<string, number | null> = {};
    for (const i of calc.inputs) {
      const raw = (values[i.key] ?? '').trim();
      if (raw === '') {
        inputs[i.key] = null;
      } else {
        const norm = raw.includes(',') && raw.includes('.') ? raw.replace(/\./g, '').replace(',', '.') : raw.replace(',', '.');
        const n = Number(norm);
        if (Number.isFinite(n)) inputs[i.key] = n;
      }
    }
    mutate(inputs);
  };

  useEffect(() => {
    reset();
    mutate({});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [calc.code]);

  const res = mutation.data;

  return (
    <div className="calc-detail-inner">
      <Card
        title={<span><span className="calc-code-inline">{calc.code}</span> {calc.title}</span>}
        subtitle={calc.objective}
        actions={<Badge tone="neutral">{calc.category}</Badge>}
      >
        {calc.example && (
          <div className="info-box">
            <BookOpen size={16} />
            <div><strong>Exemplo de referência:</strong> {calc.example}</div>
          </div>
        )}
        <div className="calc-form">
          <div className="section-label">Entradas</div>
          <div className="form-grid">
            {calc.inputs.map((i) => (
              <div className="field" key={i.key}>
                <label htmlFor={`in-${i.key}`}>
                  {i.label} {i.unit && <em className="unit">{fmtUnit(i.unit)}</em>}
                </label>
                <input
                  id={`in-${i.key}`}
                  type="text"
                  inputMode="decimal"
                  value={values[i.key] ?? ''}
                  onChange={(e) => setValues((p) => ({ ...p, [i.key]: e.target.value }))}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') run();
                  }}
                  autoComplete="off"
                />
                {i.desc && <small>{i.desc}</small>}
              </div>
            ))}
          </div>
          <div className="calc-actions">
            <button type="button" className="btn btn-primary" onClick={run} disabled={mutation.isPending}>
              <Play size={15} /> {mutation.isPending ? 'Calculando…' : 'Calcular'}
            </button>
            <button
              type="button"
              className="btn"
              onClick={() => {
                const v: Record<string, string> = {};
                for (const i of calc.inputs) v[i.key] = i.default === null || i.default === undefined ? '' : String(i.default);
                setValues(v);
                reset();
                mutate({});
              }}
            >
              Restaurar padrão
            </button>
          </div>
        </div>
        {mutation.isError && <ErrorBox message={errorMessage(mutation.error)} />}
      </Card>

      {res && (
        <>
          <Card title="Resultados" subtitle="Valores calculados pelo backend com as entradas informadas">
            <div className="result-grid">
              {res.outputs.map((o: CalcValue) => (
                <div key={o.key} className={`result-card ${o.bold ? 'result-bold' : ''}`}>
                  <span className="result-label">{o.label}</span>
                  <strong className="result-value">{formatCalcValue(o.value, o.fmt, o.unit)}</strong>
                  {o.formula_text && <small>{o.formula_text}</small>}
                </div>
              ))}
            </div>
            {res.interpretation && (
              <div className="interpretation">
                <CalcIcon size={17} />
                <p>{res.interpretation}</p>
              </div>
            )}
          </Card>

          <div className="two-col">
            <Card title="Memória de cálculo" subtitle="Passos intermediários da fórmula">
              <div className="table-wrap">
                <table className="data-table compact">
                  <thead><tr><th>Etapa</th><th className="num">Valor</th></tr></thead>
                  <tbody>
                    {res.memory.map((m) => (
                      <tr key={m.key}>
                        <td>{m.label}</td>
                        <td className="num mono">{formatCalcValue(m.value, m.fmt, m.unit)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
            <Card title="Avisos e observações" subtitle="Boas práticas para interpretar o resultado">
              <ul className="warn-list">
                {res.warnings.map((w, i) => (
                  <li key={i}><AlertTriangle size={15} /> <span>{w}</span></li>
                ))}
              </ul>
              <div className="info-box subtle">
                <Info size={15} />
                <div>Calculadora portada do schema 1.0.0. Fórmula original: <code>{calc.sheet}</code>.</div>
              </div>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
