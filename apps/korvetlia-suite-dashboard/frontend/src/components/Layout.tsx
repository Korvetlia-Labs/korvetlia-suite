import { useEffect, useMemo, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import {
  BookOpenText, Calculator, CheckCircle2, ChevronDown, ChevronRight, Database, FileDown, FileSpreadsheet, FileText, FileUp,
  HardDriveDownload, HelpCircle, Info, KeyRound, LayoutDashboard, LayoutTemplate, ListChecks, Menu, PackageOpen,
  PanelLeftClose, PanelLeftOpen, RefreshCw, ScrollText, Settings, X, XCircle,
} from 'lucide-react';
import logoSimbolo from '../assets/logo-simbolo.png';
import { useMeta } from '../meta-context';
import { useUi } from '../store';

const PRINCIPAL = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/calculadoras', label: 'Calculadoras', icon: Calculator },
  { to: '/templates', label: 'Templates', icon: LayoutTemplate },
  { to: '/kits', label: 'Kits & Operações', icon: PackageOpen },
  { to: '/execucoes', label: 'Execuções', icon: ListChecks },
  { to: '/relatorios', label: 'Relatórios', icon: ScrollText },
];

const PLANILHA = [
  { to: '/planilha/exportar', label: 'Exportar planilha', icon: FileDown },
  { to: '/planilha/importar', label: 'Importar planilha', icon: FileUp },
];

const SISTEMA = [
  { to: '/licenca', label: 'Minha Licença', icon: KeyRound },
  { to: '/backup', label: 'Backup e restauração', icon: HardDriveDownload },
  { to: '/atualizacoes', label: 'Atualizações', icon: RefreshCw },
  { to: '/documentos', label: 'Documentos', icon: FileText },
  { to: '/ajuda', label: 'Ajuda', icon: HelpCircle },
  { to: '/configuracoes', label: 'Configurações', icon: Settings },
  { to: '/auditoria', label: 'Auditoria', icon: ScrollText },
  { to: '/dados/settings', label: 'Parâmetros (CFG_*)', icon: BookOpenText },
];

function Toasts() {
  const toasts = useUi((s) => s.toasts);
  const dismiss = useUi((s) => s.dismissToast);
  if (toasts.length === 0) return null;
  return (
    <div className="toast-host" aria-live="polite">
      {toasts.map((t) => (
        <div key={t.id} className={`toast toast-${t.kind}`} role="status">
          {t.kind === 'success' && <CheckCircle2 size={18} />}
          {t.kind === 'error' && <XCircle size={18} />}
          {t.kind === 'info' && <Info size={18} />}
          <div className="toast-body">
            <strong>{t.title}</strong>
            {t.message && <span>{t.message}</span>}
          </div>
          <button className="icon-btn" onClick={() => dismiss(t.id)} aria-label="Fechar aviso">
            <X size={14} />
          </button>
        </div>
      ))}
    </div>
  );
}

export function Layout() {
  const meta = useMeta();
  const location = useLocation();
  const collapsed = useUi((s) => s.sidebarCollapsed);
  const toggleSidebar = useUi((s) => s.toggleSidebar);
  const drawerOpen = useUi((s) => s.drawerOpen);
  const setDrawer = useUi((s) => s.setDrawer);

  const activeEntity = location.pathname.startsWith('/dados/') ? location.pathname.split('/')[2] ?? '' : '';
  const activeModule = activeEntity ? meta.entities[activeEntity]?.module ?? '' : '';
  const [openGroups, setOpenGroups] = useState<Record<string, boolean>>(() => ({ [activeModule]: true }));

  useEffect(() => {
    setDrawer(false);
    if (activeModule) setOpenGroups((prev) => ({ ...prev, [activeModule]: true }));
  }, [location.pathname, activeModule, setDrawer]);

  const title = useMemo(() => {
    const p = location.pathname;
    if (p === '/') return 'Dashboard executivo';
    if (p.startsWith('/calculadoras')) return 'Calculadoras';
    if (p.startsWith('/templates')) return 'Biblioteca de templates';
    if (p.startsWith('/kits/')) return 'Detalhe do kit';
    if (p.startsWith('/kits')) return 'Kits operacionais';
    if (p.startsWith('/execucoes/')) return 'Execução de kit';
    if (p.startsWith('/execucoes')) return 'Execuções de kits';
    if (p.startsWith('/planilha/exportar')) return 'Exportar planilha completa';
    if (p.startsWith('/planilha/importar')) return 'Importar planilha';
    if (p.startsWith('/licenca')) return 'Minha Licença';
    if (p.startsWith('/relatorios')) return 'Relatórios e modelos CSV';
    if (p.startsWith('/backup')) return 'Backup e restauração';
    if (p.startsWith('/atualizacoes')) return 'Atualizações';
    if (p.startsWith('/documentos')) return 'Documentos e manuais';
    if (p.startsWith('/ajuda')) return 'Ajuda';
    if (p.startsWith('/configuracoes')) return 'Configurações';
    if (p.startsWith('/auditoria')) return 'Trilha de auditoria';
    if (p.startsWith('/dados/')) return meta.entities[activeEntity]?.label ?? 'Cadastros';
    return 'Korvetlia Suite Dashboard';
  }, [location.pathname, meta, activeEntity]);

  const toggleGroup = (id: string) => setOpenGroups((prev) => ({ ...prev, [id]: !prev[id] }));

  return (
    <div className={`app-shell ${collapsed ? 'sidebar-collapsed' : ''}`}>
      <div className={`drawer-overlay ${drawerOpen ? 'show' : ''}`} onClick={() => setDrawer(false)} />
      <aside className={`sidebar ${drawerOpen ? 'drawer-open' : ''}`}>
        <div className="brand">
          <img src={logoSimbolo} alt="Korvetlia" className="brand-logo" />
          {!collapsed && (
            <div className="brand-text">
              <strong>KORVETLIA</strong>
              <span>SUITE · DASHBOARD</span>
            </div>
          )}
          <button className="icon-btn drawer-close" onClick={() => setDrawer(false)} aria-label="Fechar menu">
            <X size={18} />
          </button>
        </div>

        <nav className="nav" aria-label="Navegação principal">
          <div className="nav-section">Principal</div>
          {PRINCIPAL.map((item) =>
            collapsed && !drawerOpen ? null : (
              <NavLink key={item.to} to={item.to} end={item.end} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                <item.icon size={17} />
                <span>{item.label}</span>
              </NavLink>
            ),
          )}
          {collapsed && !drawerOpen && (
            <div className="nav-collapsed-icons">
              {PRINCIPAL.map((item) => (
                <NavLink key={item.to} to={item.to} end={item.end} title={item.label} className={({ isActive }) => `nav-icon ${isActive ? 'active' : ''}`}>
                  <item.icon size={18} />
                </NavLink>
              ))}
            </div>
          )}

          {(!collapsed || drawerOpen) && (
            <>
              <div className="nav-section">
                <Database size={13} /> Dados (CRM · ERP)
              </div>
              {meta.modules.map((mod) => {
                const open = !!openGroups[mod.id];
                return (
                  <div key={mod.id} className={`nav-group ${open ? 'open' : ''}`}>
                    <button type="button" className="nav-group-btn" onClick={() => toggleGroup(mod.id)} aria-expanded={open}>
                      {open ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                      <span>{mod.label}</span>
                      <em>{mod.entities.length}</em>
                    </button>
                    {open && (
                      <div className="nav-group-items">
                        {mod.entities.map(({ name }) => (
                          <NavLink key={name} to={`/dados/${name}`} className={({ isActive }) => `nav-sublink ${isActive ? 'active' : ''}`}>
                            {meta.entities[name]?.label ?? name}
                          </NavLink>
                        ))}
                      </div>
                    )}
                  </div>
                );
              })}
              <div className="nav-section"><FileSpreadsheet size={13} /> Planilha completa</div>
              {PLANILHA.map((item) => (
                <NavLink key={item.to} to={item.to} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                  <item.icon size={17} />
                  <span>{item.label}</span>
                </NavLink>
              ))}
              <div className="nav-section">Sistema</div>
              {SISTEMA.map((item) => (
                <NavLink key={item.to} to={item.to} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                  <item.icon size={17} />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </>
          )}
        </nav>
        <div className="sidebar-foot">
          {(!collapsed || drawerOpen) && (
            <>
              <span>v{meta.app_version} · 100% local</span>
              <span>Sem telemetria · dados na sua máquina</span>
            </>
          )}
        </div>
      </aside>

      <div className="main">
        <header className="topbar">
          <button className="icon-btn only-mobile" onClick={() => setDrawer(true)} aria-label="Abrir menu">
            <Menu size={20} />
          </button>
          <button className="icon-btn only-desktop" onClick={toggleSidebar} aria-label="Recolher ou expandir menu">
            {collapsed ? <PanelLeftOpen size={19} /> : <PanelLeftClose size={19} />}
          </button>
          <h1 className="topbar-title">{title}</h1>
          <div className="topbar-right">
            <span className="pill pill-live">
              <span className="dot" /> Local · 127.0.0.1
            </span>
          </div>
        </header>
        <main className="content">
          <Outlet />
        </main>
      </div>

      <nav className="bottom-nav" aria-label="Navegação rápida">
        <NavLink to="/" end className={({ isActive }) => `bn-item ${isActive ? 'active' : ''}`}>
          <LayoutDashboard size={19} />
          <span>Início</span>
        </NavLink>
        <NavLink to="/dados/clients" className={({ isActive }) => `bn-item ${isActive ? 'active' : ''}`}>
          <Database size={19} />
          <span>Dados</span>
        </NavLink>
        <NavLink to="/calculadoras" className={({ isActive }) => `bn-item ${isActive ? 'active' : ''}`}>
          <Calculator size={19} />
          <span>Calc.</span>
        </NavLink>
        <NavLink to="/kits" className={({ isActive }) => `bn-item ${isActive ? 'active' : ''}`}>
          <PackageOpen size={19} />
          <span>Kits</span>
        </NavLink>
        <button type="button" className="bn-item" onClick={() => setDrawer(true)}>
          <Menu size={19} />
          <span>Mais</span>
        </button>
      </nav>
      <Toasts />
    </div>
  );
}
