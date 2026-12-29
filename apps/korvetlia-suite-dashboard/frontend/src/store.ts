import { create } from 'zustand';

export type ToastKind = 'success' | 'error' | 'info';
export interface Toast {
  id: number;
  kind: ToastKind;
  title: string;
  message?: string;
}

interface UiState {
  sidebarCollapsed: boolean;
  drawerOpen: boolean;
  toasts: Toast[];
  toggleSidebar: () => void;
  setDrawer: (open: boolean) => void;
  toast: (kind: ToastKind, title: string, message?: string) => void;
  dismissToast: (id: number) => void;
}

let toastSeq = 1;

const storedCollapsed = (() => {
  try {
    return localStorage.getItem('kv.sidebarCollapsed') === '1';
  } catch {
    return false;
  }
})();

export const useUi = create<UiState>((set, get) => ({
  sidebarCollapsed: storedCollapsed,
  drawerOpen: false,
  toasts: [],
  toggleSidebar: () => {
    const next = !get().sidebarCollapsed;
    try {
      localStorage.setItem('kv.sidebarCollapsed', next ? '1' : '0');
    } catch {
      /* ignore */
    }
    set({ sidebarCollapsed: next });
  },
  setDrawer: (open) => set({ drawerOpen: open }),
  toast: (kind, title, message) => {
    const id = toastSeq++;
    set({ toasts: [...get().toasts, { id, kind, title, message }].slice(-4) });
    window.setTimeout(() => {
      const cur = get().toasts;
      if (cur.some((t) => t.id === id)) set({ toasts: cur.filter((t) => t.id !== id) });
    }, kind === 'error' ? 8000 : 4500);
  },
  dismissToast: (id) => set({ toasts: get().toasts.filter((t) => t.id !== id) }),
}));
