// Cliente HTTP local: fala apenas com o backend embutido em /api (mesma origem).
export class ApiError extends Error {
  status: number;
  details?: unknown;
  constructor(message: string, status: number, details?: unknown) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.details = details;
  }
}

export function fieldErrors(err: unknown): Record<string, string> {
  const out: Record<string, string> = {};
  if (err instanceof ApiError && Array.isArray(err.details)) {
    for (const d of err.details as { field?: string; error?: string }[]) {
      if (d && typeof d.field === 'string' && typeof d.error === 'string' && !out[d.field]) {
        out[d.field] = d.error;
      }
    }
  }
  return out;
}

export function errorMessage(err: unknown): string {
  if (err instanceof ApiError) {
    const fe = fieldErrors(err);
    const keys = Object.keys(fe);
    if (keys.length > 0) {
      return `${err.message} ${keys.map((k) => `${k}: ${fe[k]}`).join('; ')}`;
    }
    return err.message;
  }
  if (err instanceof Error) return err.message;
  return 'Erro inesperado.';
}

export async function api<T>(path: string, opts?: { method?: string; body?: unknown; signal?: AbortSignal }): Promise<T> {
  const method = opts?.method ?? (opts?.body !== undefined ? 'POST' : 'GET');
  const res = await fetch(`/api${path}`, {
    method,
    headers: opts?.body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
    body: opts?.body !== undefined ? JSON.stringify(opts.body) : undefined,
    signal: opts?.signal,
    credentials: 'same-origin',
    cache: 'no-store',
  });
  const text = await res.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }
  if (!res.ok) {
    const obj = (data ?? {}) as { error?: string; details?: unknown };
    throw new ApiError(obj.error || `Erro ${res.status}`, res.status, obj.details);
  }
  return data as T;
}

export function qs(params: Record<string, string | number | undefined | null>): string {
  const sp = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== '') sp.set(k, String(v));
  }
  const s = sp.toString();
  return s ? `?${s}` : '';
}

export function exportUrl(entity: string, format: 'csv' | 'json'): string {
  return `/api/entities/${encodeURIComponent(entity)}/export?format=${format}`;
}
