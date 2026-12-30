import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { CheckCircle2, Download, FileSpreadsheet, FileText, Info, Loader2, ShieldAlert, ShieldCheck } from 'lucide-react';
import { api, downloadPost, errorMessage } from '../api';
import type { LicenseStatus, WorkbookInfo } from '../types';
import { bytesLabel } from '../lib/format';
import { useUi } from '../store';
import { Badge, Card, ErrorBox, Spinner } from '../components/ui';

export function WorkbookExportPage() {
  const toast = useUi((s) => s.toast);
  const [format, setFormat] = useState<'xlsx' | 'ods' | 'pdf'>('xlsx');
  const [mode, setMode] = useState<'with_data' | 'empty'>('with_data');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [last, setLast] = useState<{ filename: string; size: number; savedPath?: string } | null>(null);

  const infoQuery = useQuery({ queryKey: ['workbook-info'], queryFn: () => api<WorkbookInfo>('/workbook/info'), staleTime: 60_000 });
  const licenseQuery = useQuery({ queryKey: ['license'], queryFn: () => api<LicenseStatus>('/license/status'), staleTime: 0, refetchOnMount: 'always' });
  const info = infoQuery.data;
  const licensed = licenseQuery.data?.valid === true;
  // Em Android/iOS não há LibreOffice local: XLSX é o formato nativo completo
  // (139 abas/fórmulas/gráficos); ODS/PDF do workbook ficam para desktop.
  const mobileRuntime = typeof navigator !== 'undefined' && /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);

  const doExport = async () => {
    setBusy(true);
    setError(null);
    setLast(null);
    try {
      const res = await downloadPost('/export/workbook', { format, data_mode: mode }, `KORVETLIA-SUITE.${format}`);
      setLast(res);
      toast('success', 'Planilha completa exportada', `${res.filename} (${bytesLabel(res.size)}) — estrutura completa, fórmulas e gráficos preservados.`);
    } catch (e) {
      const msg = errorMessage(e);
      setError(msg);
      toast('error', 'Não foi possível exportar a planilha', msg);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Exportar planilha completa</h2>
          <p>
            <strong>EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE</strong> gera o sistema empresarial completo em ODS ou XLSX nativos:
            estrutura integral, fórmulas, gráficos, validações, formatação condicional, navegação e instruções — com os dados do Dashboard ou vazia, pronta para uso independente.
          </p>
        </div>
        <div className="page-intro-actions">
          <Link className="btn" to="/licenca"><ShieldCheck size={15} /> Minha Licença</Link>
        </div>
      </div>

      {licenseQuery.isLoading && <Spinner label="Verificando a licença…" />}
      {licenseQuery.isError && <ErrorBox message={errorMessage(licenseQuery.error)} onRetry={() => licenseQuery.refetch()} />}

      {licenseQuery.data && !licensed && (
        <div className="warn-box big">
          <ShieldAlert size={18} />
          <div>
            <strong>Licença ativa obrigatória para exportar a planilha completa.</strong>
            <p>A planilha é incluída gratuitamente na licença comercial do Korvetlia Suite, mas a exportação pelo Dashboard exige licença ativa neste dispositivo. A planilha exportada funciona offline e não exige segunda ativação.</p>
            <Link className="btn btn-primary" to="/licenca">Ativar licença</Link>
          </div>
        </div>
      )}

      {infoQuery.isLoading && <Spinner label="Lendo estrutura da planilha completa…" />}
      {infoQuery.isError && <ErrorBox message={errorMessage(infoQuery.error)} onRetry={() => infoQuery.refetch()} />}

      {info && (
        <>
          <Card title="Opções de exportação" subtitle="Escolha o formato nativo e o conteúdo. Nada é enviado para a internet.">
            <div className="export-grid">
              <div className="field">
                <label>Formato nativo</label>
                <div className="choice-row" role="radiogroup" aria-label="Formato da planilha">
                  <label className={`choice-card ${format === 'xlsx' ? 'selected' : ''}`}>
                    <input type="radio" name="format" value="xlsx" checked={format === 'xlsx'} onChange={() => setFormat('xlsx')} />
                    <span className="choice-title"><FileSpreadsheet size={16} /> XLSX</span>
                    <small>Excel / LibreOffice Calc / OnlyOffice. Formato nativo OOXML.</small>
                  </label>
                  <label className={`choice-card ${format === 'ods' ? 'selected' : ''}`} style={mobileRuntime ? { opacity: 0.5 } : undefined}>
                    <input type="radio" name="format" value="ods" checked={format === 'ods'} disabled={mobileRuntime} onChange={() => setFormat('ods')} />
                    <span className="choice-title"><FileSpreadsheet size={16} /> ODS</span>
                    <small>{mobileRuntime ? 'Indisponível no celular/tablet (requer LibreOffice em desktop). Exporte XLSX.' : 'OpenDocument nativo (LibreOffice Calc). Convertido via LibreOffice local, não é renomeação.'}</small>
                  </label>
                  <label className={`choice-card ${format === 'pdf' ? 'selected' : ''}`} style={mobileRuntime ? { opacity: 0.5 } : undefined}>
                    <input type="radio" name="format" value="pdf" checked={format === 'pdf'} disabled={mobileRuntime} onChange={() => setFormat('pdf')} />
                    <span className="choice-title"><FileText size={16} /> PDF completo</span>
                    <small>{mobileRuntime ? 'Indisponível no celular/tablet (requer LibreOffice em desktop). Use XLSX ou os relatórios em PDF nativo.' : 'PDF do workbook completo (139 abas) via LibreOffice local; pode demorar e ser grande.'}</small>
                  </label>
                </div>
                {(format === 'ods' || format === 'pdf') && !mobileRuntime && (
                  <p className="hint"><Info size={13} /> ODS/PDF requerem o LibreOffice (<code>soffice</code>) instalado localmente para conversão nativa. {info.ods_requires}</p>
                )}
                {mobileRuntime && (
                  <p className="hint"><Info size={13} /> Neste dispositivo móvel, o XLSX nativo contém as mesmas 139 abas, fórmulas e gráficos. ODS e PDF do workbook completo exigem LibreOffice em desktop; os relatórios gerenciais em PDF, CSV e backup funcionam no aparelho.</p>
                )}
              </div>

              <div className="field">
                <label>Conteúdo</label>
                <div className="choice-row" role="radiogroup" aria-label="Conteúdo da planilha">
                  <label className={`choice-card ${mode === 'with_data' ? 'selected' : ''}`}>
                    <input type="radio" name="mode" value="with_data" checked={mode === 'with_data'} onChange={() => setMode('with_data')} />
                    <span className="choice-title">Planilha completa com dados</span>
                    <small>Estrutura completa + registros reais do Dashboard nas abas mapeadas (CRM, vendas, compras, financeiro, estoque, biblioteca, etc.).</small>
                  </label>
                  <label className={`choice-card ${mode === 'empty' ? 'selected' : ''}`}>
                    <input type="radio" name="mode" value="empty" checked={mode === 'empty'} onChange={() => setMode('empty')} />
                    <span className="choice-title">Planilha completa vazia</span>
                    <small>Mesma estrutura funcional, sem registros empresariais. Pronta para uso independente.</small>
                  </label>
                </div>
              </div>
            </div>

            {error && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{error}</span></div>}
            {last && (
              <div className="success-box" role="status">
                <CheckCircle2 size={16} />
                <span>Arquivo gerado: <strong>{last.filename}</strong> ({bytesLabel(last.size)}). {last.savedPath ? <>Salvo em <code>{last.savedPath}</code>.</> : 'Verifique a pasta de downloads do navegador.'}</span>
              </div>
            )}

            <div className="export-actions">
              <button type="button" className="btn btn-primary btn-lg" onClick={doExport} disabled={busy || !licensed || !info.available} data-testid="export-workbook">
                {busy ? <Loader2 size={17} className="spin" /> : <Download size={17} />}
                {busy ? 'Gerando planilha completa…' : 'EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE'}
              </button>
              <span className="inline-note"><ShieldCheck size={14} /> A planilha é proprietária: PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.</span>
            </div>
          </Card>

          <div className="two-col">
            <Card title="O que a planilha completa contém" subtitle={`${info.template_sheets} abas no arquivo, ${info.mapped_sheets} abas mapeadas para dados do Dashboard`}>
              <ul className="check-notes">
                <li className="ok"><CheckCircle2 size={15} /> Módulos empresariais completos: CRM, pipeline, clientes, produtos e serviços, vendas, orçamentos, pedidos, compras, fornecedores, estoque, financeiro, contas a pagar/receber, fluxo de caixa, DRE gerencial e dashboards.</li>
                <li className="ok"><CheckCircle2 size={15} /> Calculadoras, agenda, ordens de serviço, produção, fichas técnicas/BOM, marketing, pessoas, comissões, documentos, fiscal gerencial, relatórios, projetos, tarefas, metas e configurações.</li>
                <li className="ok"><CheckCircle2 size={15} /> Biblioteca e operações: templates, instâncias, kits e componentes, execuções, formulários, checklists, POPs, briefings, roteiros, jornadas, planos de ação e manuais — com a aba <code>BIBLIOTECA</code> como índice.</li>
                <li className="ok"><CheckCircle2 size={15} /> Fórmulas, gráficos, validações, formatação condicional, estilos, proteção contra edição acidental e navegação preservados;</li>
                <li className="ok"><CheckCircle2 size={15} /> {info.mapped_entities} de {info.entities_in_app} entidades do Dashboard exportam registros para abas mapeadas (as demais permanecem na matriz de paridade como limitação documentada).</li>
              </ul>
            </Card>
            <Card title="Independência e licenciamento" subtitle="Sem segunda ativação, sem servidor, sem expiração">
              <ul className="warn-list">
                <li><ShieldCheck size={15} /> <span>Funciona offline e sem o Dashboard aberto; não depende de servidor nem de internet.</span></li>
                <li><ShieldCheck size={15} /> <span>Não exige serial próprio, nova ativação ou pagamento adicional — está incluída gratuitamente na licença do Korvetlia Suite.</span></li>
                <li><ShieldCheck size={15} /> <span>A planilha não é sincronizada automaticamente: alterações feitas nela exigem importação controlada no Dashboard ou nova exportação.</span></li>
                <li><ShieldAlert size={15} /> <span>O arquivo não é criptografado; a proteção de planilha não é criptografia. Guarde backups e controle o acesso.</span></li>
              </ul>
              <p className="hint">{info.note}</p>
              <div className="badge-row">
                {info.library_sheets.map((s) => <Badge key={s} tone="neutral">{s}</Badge>)}
              </div>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
