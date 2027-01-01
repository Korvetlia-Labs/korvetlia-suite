// Cliente HTTP local: fala apenas com o backend embutido em /api (mesma origem).
// Em builds Tauri (desktop/mobile), downloads usam os diálogos/FS nativos para
// funcionar também em Android (content URI) e iOS (file:// URI) sem depender do
// comportamento de download do WebView.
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

/** Detecta o runtime Tauri (desktop ou mobile) sem exigir empacotamento adicional. */
export function isTauriRuntime(): boolean {
  return typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window;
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

function filenameFromDisposition(disposition: string, fallback: string): string {
  const match = /filename\*?=(?:UTF-8''|")?([^";]+)/i.exec(disposition);
  return match ? decodeURIComponent(match[1].replace(/"/g, '').trim()) : fallback;
}

/** Salva bytes usando o diálogo nativo do Tauri (Android SAF, iOS Files, desktop). */
async function saveBytesNative(filename: string, blob: Blob): Promise<string> {
  const [{ save }, { writeFile }] = await Promise.all([
    import('@tauri-apps/plugin-dialog'),
    import('@tauri-apps/plugin-fs'),
  ]);
  const path = await save({ defaultPath: filename });
  if (!path) throw new ApiError('Operação cancelada pelo usuário.', 499);
  const bytes = new Uint8Array(await blob.arrayBuffer());
  await writeFile(path, bytes);
  return path;
}

/** Salva texto (KVR/KVA/KRL) pelo seletor nativo no Tauri ou download no navegador. */
export async function saveTextNative(filename: string, text: string, mime = 'application/json'): Promise<{ filename: string; savedPath?: string }> {
  const blob = new Blob([text], { type: `${mime};charset=utf-8` });
  if (isTauriRuntime()) {
    try {
      const savedPath = await saveBytesNative(filename, blob);
      return { filename, savedPath };
    } catch (e) {
      if (e instanceof ApiError) throw e;
      throw new ApiError(`Não foi possível salvar o arquivo pelo seletor nativo: ${e instanceof Error ? e.message : String(e)}`, 500);
    }
  }
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30_000);
  return { filename };
}

async function deliverBlob(filename: string, blob: Blob): Promise<{ filename: string; size: number; savedPath?: string }> {
  if (isTauriRuntime()) {
    try {
      const savedPath = await saveBytesNative(filename, blob);
      return { filename, size: blob.size, savedPath };
    } catch (e) {
      if (e instanceof ApiError) throw e;
      throw new ApiError(`Não foi possível salvar o arquivo pelo seletor nativo: ${e instanceof Error ? e.message : String(e)}`, 500);
    }
  }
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

async function errorFromResponse(res: Response): Promise<ApiError> {
  let data: unknown = null;
  const text = await res.text();
  if (text) {
    try { data = JSON.parse(text); } catch { data = null; }
  }
  const obj = (data ?? {}) as { error?: string; details?: unknown };
  return new ApiError(obj.error || `Erro ${res.status}`, res.status, obj.details);
}

/** POST que baixa um arquivo binário (planilha XLSX/ODS/PDF etc.) e salva no dispositivo. */
export async function downloadPost(path: string, body: unknown, fallbackFilename: string): Promise<{ filename: string; size: number; savedPath?: string }> {
  const res = await fetch(`/api${path}`, {
    method: 'POST',
    headers: localAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(body),
    credentials: 'same-origin',
    cache: 'no-store',
  });
  if (!res.ok) throw await errorFromResponse(res);
  const filename = filenameFromDisposition(res.headers.get('Content-Disposition') ?? '', fallbackFilename);
  const blob = await res.blob();
  return deliverBlob(filename, blob);
}

/** GET autenticado que baixa um arquivo e salva no dispositivo (nativo ou navegador). */
export async function downloadGet(path: string, fallbackFilename: string): Promise<{ filename: string; size: number; savedPath?: string }> {
  const normalized = path.startsWith('/api') ? path : `/api${path.startsWith('/') ? path : `/${path}`}`;
  const res = await fetch(normalized, {
    method: 'GET',
    headers: localAuthHeaders(),
    credentials: 'same-origin',
    cache: 'no-store',
  });
  if (!res.ok) throw await errorFromResponse(res);
  const filename = filenameFromDisposition(res.headers.get('Content-Disposition') ?? '', fallbackFilename);
  const blob = await res.blob();
  return deliverBlob(filename, blob);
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

export function bytesToBase64(bytes: Uint8Array): string {
  let out = '';
  const chunk = 0x6000; // múltiplo de 3 para concatenar blocos base64 sem padding intermediário
  for (let i = 0; i < bytes.length; i += chunk) {
    let bin = '';
    const end = Math.min(i + chunk, bytes.length);
    for (let j = i; j < end; j++) bin += String.fromCharCode(bytes[j]);
    out += btoa(bin);
  }
  return out;
}

/** Abre o seletor nativo (Android/iOS/desktop) e lê o arquivo via plugin FS. */
export async function pickWorkbookNative(): Promise<{ name: string; size: number; base64: string } | null> {
  const [{ open }, { readFile }] = await Promise.all([
    import('@tauri-apps/plugin-dialog'),
    import('@tauri-apps/plugin-fs'),
  ]);
  const selected = await open({
    multiple: false,
    directory: false,
    filters: [{ name: 'Planilha Korvetlia (XLSX/ODS)', extensions: ['xlsx', 'ods'] }],
  });
  if (!selected || Array.isArray(selected)) return null;
  const bytes = await readFile(selected);
  let name = selected.split(/[\\/]/).pop() || 'planilha';
  try { name = decodeURIComponent(name); } catch { /* mantém nome bruto */ }
  if (!/\.(xlsx|ods)$/i.test(name)) name = `${name}.xlsx`;
  return { name, size: bytes.length, base64: bytesToBase64(bytes) };
}
