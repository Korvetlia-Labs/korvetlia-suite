import { BrowserRouter, Link, Route, Routes } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, RefreshCw } from 'lucide-react';
import { api, errorMessage } from './api';
import { MetaContext } from './meta-context';
import type { MetaResponse } from './types';
import { Layout } from './components/Layout';
import { EntityPage } from './components/EntityPage';
import { DashboardPage } from './pages/DashboardPage';
import { CalculatorsPage } from './pages/CalculatorsPage';
import { TemplatesPage } from './pages/TemplatesPage';
import { KitsPage } from './pages/KitsPage';
import { KitDetailPage } from './pages/KitDetailPage';
import { ExecutionsPage } from './pages/ExecutionsPage';
import { ExecutionDetailPage } from './pages/ExecutionDetailPage';
import { LicensePage } from './pages/LicensePage';
import { BackupPage } from './pages/BackupPage';
import { UpdatesPage } from './pages/UpdatesPage';
import { AuditPage } from './pages/AuditPage';
import { WorkbookExportPage } from './pages/WorkbookExportPage';
import { WorkbookImportPage } from './pages/WorkbookImportPage';
import { DocumentsPage } from './pages/DocumentsPage';
import { HelpPage } from './pages/HelpPage';
import { SettingsPage } from './pages/SettingsPage';
import { ReportsPage } from './pages/ReportsPage';
import { ActivationPanel } from './components/ActivationPanel';
import { Card, EmptyState, Spinner } from './components/ui';
import type { LicenseStatus } from './types';
import logoSimbolo from './assets/logo-simbolo.png';

function NotFound() {
  return (
    <Card>
      <EmptyState
        title="Página não encontrada"
        hint="O endereço informado não existe neste aplicativo."
        action={<Link className="btn btn-primary" to="/">Voltar ao dashboard</Link>}
      />
    </Card>
  );
}

export default function App() {
  const qc = useQueryClient();
  const metaQuery = useQuery({
    queryKey: ['meta'],
    queryFn: () => api<MetaResponse>('/meta'),
    staleTime: Infinity,
    retry: 1,
  });
  const licenseQuery = useQuery({
    queryKey: ['license'],
    queryFn: () => api<LicenseStatus>('/license/status'),
    staleTime: 0,
    refetchOnMount: 'always',
    retry: 1,
  });

  if (metaQuery.isLoading || licenseQuery.isLoading) {
    return (
      <div className="boot-screen">
        <img src={logoSimbolo} alt="Korvetlia" />
        <strong>KORVETLIA SUITE</strong>
        <Spinner label="Carregando dados locais…" />
      </div>
    );
  }
  if (metaQuery.isError || !metaQuery.data) {
    return (
      <div className="boot-screen">
        <AlertTriangle size={30} />
        <strong>Não foi possível falar com o servidor local</strong>
        <p>{errorMessage(metaQuery.error)}</p>
        <button type="button" className="btn btn-primary" onClick={() => { qc.invalidateQueries({ queryKey: ['meta'] }); metaQuery.refetch(); }}>
          <RefreshCw size={15} /> Tentar novamente
        </button>
      </div>
    );
  }

  if (licenseQuery.isError || !licenseQuery.data) {
    return (
      <div className="boot-screen">
        <AlertTriangle size={30} />
        <strong>Não foi possível verificar a licença neste dispositivo</strong>
        <p>{errorMessage(licenseQuery.error)}</p>
        <button type="button" className="btn btn-primary" onClick={() => { qc.invalidateQueries({ queryKey: ['license'] }); licenseQuery.refetch(); }}>
          <RefreshCw size={15} /> Tentar novamente
        </button>
      </div>
    );
  }

  // Primeira execução / dispositivo não ativado: a ativação é feita exclusivamente por serial textual.
  if (!licenseQuery.data.valid) {
    return (
      <MetaContext.Provider value={metaQuery.data}>
        <ActivationPanel
          gate
          onActivated={() => {
            qc.invalidateQueries({ queryKey: ['license'] });
            qc.invalidateQueries({ queryKey: ['license-device'] });
          }}
        />
      </MetaContext.Provider>
    );
  }

  return (
    <MetaContext.Provider value={metaQuery.data}>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<DashboardPage />} />
            <Route path="dados/:entity" element={<EntityPage />} />
            <Route path="calculadoras" element={<CalculatorsPage />} />
            <Route path="calculadoras/:code" element={<CalculatorsPage />} />
            <Route path="templates" element={<TemplatesPage />} />
            <Route path="kits" element={<KitsPage />} />
            <Route path="kits/:id" element={<KitDetailPage />} />
            <Route path="execucoes" element={<ExecutionsPage />} />
            <Route path="execucoes/:id" element={<ExecutionDetailPage />} />
            <Route path="planilha/exportar" element={<WorkbookExportPage />} />
            <Route path="planilha/importar" element={<WorkbookImportPage />} />
            <Route path="licenca" element={<LicensePage />} />
            <Route path="backup" element={<BackupPage />} />
            <Route path="atualizacoes" element={<UpdatesPage />} />
            <Route path="auditoria" element={<AuditPage />} />
            <Route path="documentos" element={<DocumentsPage />} />
            <Route path="ajuda" element={<HelpPage />} />
            <Route path="relatorios" element={<ReportsPage />} />
            <Route path="configuracoes" element={<SettingsPage />} />
            <Route path="*" element={<NotFound />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </MetaContext.Provider>
  );
}
