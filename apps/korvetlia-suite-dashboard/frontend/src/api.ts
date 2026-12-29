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

function localAuthHeaders(extra?: Record<string, string>): Record<string, string> | undefined {
  const token = typeof document !== 'undefined' ? document.querySelector('meta[name="korvetlia-token"]')?.getAttribute('content') ?? '' : '';
  const headers: Record<string, string> = { ...(extra ?? {}) };
  if (token) headers['X-Korvetlia-Token'] = token;
  return Object.keys(headers).length > 0 ? headers : undefined;
}

export async function api<T>(path: string, opts?: { method?: string; body?: unknown; signal?: AbortSignal }): Promise<T> {
  const method = opts?.method ?? (opts?.body !== undefined ? 'POST' : 'GET');
  const res = await fetch(`/api${path}`, {
    method,
    headers: localAuthHeaders(opts?.body !== undefined ? { 'Content-Type': 'application/json' } : undefined),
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

/** POST que baixa um arquivo binário (planilha XLSX/ODS) e dispara o download no navegador. */
export async function downloadPost(path: string, body: unknown, fallbackFilename: string): Promise<{ filename: string; size: number }> {
  const res = await fetch(`/api${path}`, {
    method: 'POST',
    headers: localAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(body),
    credentials: 'same-origin',
    cache: 'no-store',
  });
  if (!res.ok) {
    let data: unknown = null;
    const text = await res.text();
    if (text) {
      try { data = JSON.parse(text); } catch { data = null; }
    }
    const obj = (data ?? {}) as { error?: string; details?: unknown };
    throw new ApiError(obj.error || `Erro ${res.status}`, res.status, obj.details);
  }
  const disposition = res.headers.get('Content-Disposition') ?? '';
  const match = /filename\*?=(?:UTF-8''|")?([^";]+)/i.exec(disposition);
  const filename = match ? decodeURIComponent(match[1].replace(/"/g, '').trim()) : fallbackFilename;
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30_000);
  return { filename, size: blob.size };
}

export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error('Não foi possível ler o arquivo selecionado.'));
    reader.onload = () => {
      const result = String(reader.result ?? '');
      const comma = result.indexOf(',');
      resolve(comma >= 0 ? result.slice(comma + 1) : result);
    };
    reader.readAsDataURL(file);
  });
}
