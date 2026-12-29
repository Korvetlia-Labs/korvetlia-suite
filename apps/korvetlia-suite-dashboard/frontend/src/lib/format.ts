const brlFmt = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
const numFmts: Record<number, Intl.NumberFormat> = {};
for (const d of [0, 1, 2, 3, 4]) numFmts[d] = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: d });
const pctFmt = new Intl.NumberFormat('pt-BR', { style: 'percent', minimumFractionDigits: 0, maximumFractionDigits: 2 });

export function brl(v: unknown): string {
  const n = typeof v === 'number' ? v : Number(v);
  return Number.isFinite(n) ? brlFmt.format(n) : '—';
}

export function num(v: unknown, digits: 0 | 1 | 2 | 3 | 4 = 2): string {
  const n = typeof v === 'number' ? v : Number(v);
  if (!Number.isFinite(n)) return '—';
  return (numFmts[digits] ?? numFmts[2]).format(n);
}

/** Fração (0.2857) -> "28,57%" */
export function pct(v: unknown): string {
  const n = typeof v === 'number' ? v : Number(v);
  return Number.isFinite(n) ? pctFmt.format(n) : '—';
}

/** Fração -> valor em pontos percentuais (ex.: 0.2857 -> 28.57) para inputs de formulário */
export function fracToPctInput(v: unknown): string {
  const n = typeof v === 'number' ? v : Number(v);
  return Number.isFinite(n) ? String(Math.round(n * 100 * 1e6) / 1e6) : '';
}

export function pctInputToFrac(s: string): number | null {
  const n = parsePtNumber(s);
  return n === null ? null : Math.round((n / 100) * 1e6) / 1e6;
}

/** Converte texto numérico pt-BR ("1.234,56" ou "12,5") em número. */
export function parsePtNumber(s: string): number | null {
  const t = s.trim();
  if (t === '') return null;
  let norm = t;
  if (t.includes(',') && t.includes('.')) norm = t.replace(/\./g, '').replace(',', '.');
  else if (t.includes(',')) norm = t.replace(',', '.');
  const n = Number(norm);
  return Number.isFinite(n) ? n : null;
}

export function dateBR(iso: unknown): string {
  if (typeof iso !== 'string' || !iso) return '—';
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
  if (!m) return iso;
  return `${m[3]}/${m[2]}/${m[1]}`;
}

export function dateTimeBR(s: unknown): string {
  if (typeof s !== 'string' || !s) return '—';
  const m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/.exec(s);
  if (!m) return s;
  return `${m[3]}/${m[2]}/${m[1]} ${m[4]}:${m[5]}`;
}

export function todayISO(): string {
  const d = new Date();
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  return `${d.getFullYear()}-${mm}-${dd}`;
}

export function monthLabel(mk: string): string {
  const [y, m] = mk.split('-').map(Number);
  const nomes = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  if (!y || !m || m < 1 || m > 12) return mk;
  return `${nomes[m - 1]}/${String(y).slice(2)}`;
}

export function bytesLabel(n: unknown): string {
  const v = typeof n === 'number' ? n : Number(n);
  if (!Number.isFinite(v)) return '—';
  if (v < 1024) return `${v} B`;
  if (v < 1024 * 1024) return `${num(v / 1024)} KB`;
  return `${num(v / 1024 / 1024)} MB`;
}

export function truncate(s: unknown, max = 60): string {
  const t = typeof s === 'string' ? s : s === null || s === undefined ? '' : String(s);
  return t.length > max ? `${t.slice(0, max - 1)}…` : t;
}
