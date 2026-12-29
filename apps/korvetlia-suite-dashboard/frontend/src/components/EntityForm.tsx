import { useMemo, useState, type FormEvent } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../api';
import type { EntityDef, FieldDef, OptionItem, Rec } from '../types';
import { fracToPctInput, pctInputToFrac, parsePtNumber } from '../lib/format';

type FormVal = string | boolean;

function initialValue(field: FieldDef, record: Rec | null): FormVal {
  if (field.type === 'boolean') {
    if (record) return Boolean(record[field.key]);
    return Boolean(field.default ?? false);
  }
  if (record) {
    const v = record[field.key];
    if (v === null || v === undefined) return '';
    if (field.type === 'percent') return fracToPctInput(v);
    if (field.type === 'json') return typeof v === 'string' ? v : JSON.stringify(v, null, 2);
    if (field.type === 'money' || field.type === 'number' || field.type === 'integer') return String(v);
    return String(v);
  }
  if (field.default !== undefined && field.default !== null) {
    if (field.type === 'percent') return fracToPctInput(field.default);
    if (field.type === 'json') return JSON.stringify(field.default, null, 2);
    return String(field.default);
  }
  return '';
}

function RefSelect({ field, value, onChange, id }: { field: FieldDef; value: string; onChange: (v: string) => void; id: string }) {
  const ref = field.ref as string;
  const q = useQuery({
    queryKey: ['options', ref],
    queryFn: () => api<{ items: OptionItem[] }>(`/options/${ref}?limit=1000`),
    enabled: !!ref,
    staleTime: 20_000,
  });
  const items = q.data?.items ?? [];
  const has = items.some((i) => i.id === value);
  return (
    <select id={id} value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="">{q.isLoading ? 'Carregando…' : '— selecione —'}</option>
      {value && !has && <option value={value}>{value} (atual)</option>}
      {items.map((i) => (
        <option key={i.id} value={i.id}>
          {i.label}
        </option>
      ))}
    </select>
  );
}

export function EntityForm({
  def, entityName, record, busy, serverError, onSubmit, onCancel,
}: {
  def: EntityDef;
  entityName: string;
  record: Rec | null;
  busy: boolean;
  serverError?: string | null;
  onSubmit: (payload: Record<string, unknown>) => void;
  onCancel: () => void;
}) {
  const isEdit = !!record;
  const editable = useMemo(
    () => def.fields.filter((f) => f.type !== 'id' && !f.computed && !f.readonly && !f.auto),
    [def],
  );
  const idField = def.fields.find((f) => f.type === 'id');
  const showIdInput = !isEdit && !!def.id_editable && entityName !== 'settings';
  const [values, setValues] = useState<Record<string, FormVal>>(() => {
    const v: Record<string, FormVal> = {};
    for (const f of editable) v[f.key] = initialValue(f, record);
    if (def.id_editable && idField) v.id = record ? String(record.id ?? '') : initialValue(idField, null);
    return v;
  });
  const [errors, setErrors] = useState<Record<string, string>>({});

  const setVal = (key: string, v: FormVal) => {
    setValues((prev) => ({ ...prev, [key]: v }));
    setErrors((prev) => {
      if (!prev[key]) return prev;
      const n = { ...prev };
      delete n[key];
      return n;
    });
  };

  const submit = (e: FormEvent) => {
    e.preventDefault();
    const errs: Record<string, string> = {};
    const payload: Record<string, unknown> = {};
    if (showIdInput) {
      const idv = String(values.id ?? '').trim();
      if (idv) payload.id = idv;
    }
    for (const f of editable) {
      const raw = values[f.key];
      if (f.type === 'boolean') {
        payload[f.key] = Boolean(raw);
        continue;
      }
      const s = String(raw ?? '').trim();
      if (s === '') {
        if (f.required) errs[f.key] = 'Campo obrigatório.';
        else payload[f.key] = f.type === 'text' || f.type === 'textarea' ? '' : null;
        continue;
      }
      switch (f.type) {
        case 'percent': {
          const frac = pctInputToFrac(s);
          if (frac === null) errs[f.key] = 'Informe um percentual válido (ex.: 12,5).';
          else payload[f.key] = frac;
          break;
        }
        case 'money':
        case 'number':
        case 'integer': {
          const n = parsePtNumber(s);
          if (n === null) {
            errs[f.key] = 'Informe um número válido.';
          } else if (f.type === 'integer' && Math.abs(n - Math.round(n)) > 1e-9) {
            errs[f.key] = 'Informe um número inteiro.';
          } else if (f.type === 'integer' && f.min !== undefined && f.min !== null && n < f.min) {
            errs[f.key] = `Valor mínimo: ${f.min}.`;
          } else if (f.type === 'integer' && f.max !== undefined && f.max !== null && n > f.max) {
            errs[f.key] = `Valor máximo: ${f.max}.`;
          } else {
            payload[f.key] = n;
          }
          break;
        }
        case 'json': {
          try {
            payload[f.key] = JSON.parse(s);
          } catch {
            errs[f.key] = 'JSON inválido. Verifique chaves, aspas e vírgulas.';
          }
          break;
        }
        default:
          payload[f.key] = s;
      }
    }
    setErrors(errs);
    if (Object.keys(errs).length > 0) return;
    onSubmit(payload);
  };

  const computed = (def.computed ?? []).concat(def.fields.filter((f) => f.computed));

  return (
    <form className="entity-form" onSubmit={submit} noValidate>
      {serverError && <div className="error-box" role="alert">{serverError}</div>}
      {def.help && <p className="hint">{def.help}</p>}
      <div className="form-grid">
        {showIdInput && (
          <div className="field">
            <label htmlFor="f-id">Chave (ID)</label>
            <input id="f-id" value={String(values.id ?? '')} onChange={(e) => setVal('id', e.target.value)} placeholder="ex.: CFG_MINHA_CHAVE" autoComplete="off" />
            <small>Identificador único. Letras, números, hífen, sublinhado, ponto ou dois-pontos.</small>
          </div>
        )}
        {isEdit && (
          <div className="field">
            <label>ID</label>
            <input value={record.id} readOnly className="readonly" />
            <small>O ID é estável e não pode ser alterado.</small>
          </div>
        )}
        {editable.map((f) => {
          const id = `f-${f.key}`;
          const val = values[f.key];
          const err = errors[f.key];
          const wide = f.type === 'textarea' || f.type === 'json';
          const common = {
            id,
            name: f.key,
            'aria-invalid': err ? true : undefined,
            'aria-required': f.required ? true : undefined,
          } as const;
          return (
            <div key={f.key} className={`field ${wide ? 'field-wide' : ''} ${err ? 'has-error' : ''}`}>
              <label htmlFor={id}>
                {f.label} {f.required && <span className="req">*</span>}
                {f.type === 'percent' && <em className="unit">%</em>}
                {f.type === 'money' && <em className="unit">R$</em>}
                {f.suggest && f.suggest.length > 0 && <em className="unit">texto livre</em>}
              </label>
              {f.type === 'textarea' && <textarea {...common} rows={3} value={String(val ?? '')} onChange={(e) => setVal(f.key, e.target.value)} />}
              {f.type === 'json' && (
                <textarea {...common} rows={6} className="mono" value={String(val ?? '')} onChange={(e) => setVal(f.key, e.target.value)} placeholder="{} ou []" spellCheck={false} />
              )}
              {f.type === 'select' && (
                <select {...common} value={String(val ?? '')} onChange={(e) => setVal(f.key, e.target.value)}>
                  {!f.required && <option value="">—</option>}
                  {(f.options ?? []).map((o) => (
                    <option key={o} value={o}>
                      {o}
                    </option>
                  ))}
                </select>
              )}
              {f.type === 'ref' && <RefSelect field={f} value={String(val ?? '')} onChange={(v) => setVal(f.key, v)} id={id} />}
              {f.type === 'boolean' && (
                <label className="checkline" htmlFor={id}>
                  <input {...common} type="checkbox" checked={Boolean(val)} onChange={(e) => setVal(f.key, e.target.checked)} />
                  <span>Sim</span>
                </label>
              )}
              {(f.type === 'text' || f.type === 'date' || f.type === 'datetime' || f.type === 'id') && (
                <>
                  <input
                    {...common}
                    type={f.type === 'date' ? 'date' : 'text'}
                    value={String(val ?? '')}
                    onChange={(e) => setVal(f.key, e.target.value)}
                    list={f.suggest && f.suggest.length > 0 ? `dl-${f.key}` : undefined}
                    placeholder={f.type === 'date' ? 'AAAA-MM-DD' : undefined}
                    autoComplete="off"
                  />
                  {f.suggest && f.suggest.length > 0 && (
                    <datalist id={`dl-${f.key}`}>
                      {f.suggest.map((o) => (
                        <option key={o} value={o} />
                      ))}
                    </datalist>
                  )}
                </>
              )}
              {(f.type === 'number' || f.type === 'integer' || f.type === 'money' || f.type === 'percent') && (
                <input
                  {...common}
                  type="text"
                  inputMode="decimal"
                  value={String(val ?? '')}
                  onChange={(e) => setVal(f.key, e.target.value)}
                  placeholder={f.type === 'percent' ? 'ex.: 12,5' : f.type === 'money' ? 'ex.: 1.250,00' : 'ex.: 10'}
                  autoComplete="off"
                />
              )}
              {err && <span className="field-error">{err}</span>}
              {f.help && <small>{f.help}</small>}
            </div>
          );
        })}
      </div>

      {isEdit && computed.length > 0 && (
        <div className="computed-grid">
          <div className="computed-title">Valores derivados (calculados pelo backend — não editáveis)</div>
          {computed.map((c) => {
            const v = record?.[c.key];
            let display: string;
            if (v === null || v === undefined) display = '—';
            else if (c.type === 'money') display = displayMoney(v);
            else if (c.type === 'percent') display = displayPct(v);
            else if (c.type === 'boolean') display = v ? 'Sim' : 'Não';
            else display = String(v);
            return (
              <div key={c.key} className="computed-item">
                <span>{c.label}</span>
                <strong>{display}</strong>
              </div>
            );
          })}
        </div>
      )}

      <div className="form-actions">
        <button type="button" className="btn" onClick={onCancel} disabled={busy}>
          Cancelar
        </button>
        <button type="submit" className="btn btn-primary" disabled={busy}>
          {busy ? 'Salvando…' : isEdit ? 'Salvar alterações' : 'Criar registro'}
        </button>
      </div>
    </form>
  );
}

function displayMoney(v: unknown): string {
  const n = Number(v);
  return Number.isFinite(n) ? n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' }) : '—';
}
function displayPct(v: unknown): string {
  const n = Number(v);
  return Number.isFinite(n) ? n.toLocaleString('pt-BR', { style: 'percent', maximumFractionDigits: 2 }) : '—';
}
