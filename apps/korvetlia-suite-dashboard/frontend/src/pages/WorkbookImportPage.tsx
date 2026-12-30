import { useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, CheckCircle2, DatabaseBackup, FileSpreadsheet, Info, Loader2, ShieldAlert, Upload } from 'lucide-react';
import { api, errorMessage, fileToBase64, isTauriRuntime, pickWorkbookNative } from '../api';
import type { ImportApplied, ImportPreview, LicenseStatus } from '../types';
import { useUi } from '../store';
import { Badge, Card, ErrorBox, Spinner } from '../components/ui';

export function WorkbookImportPage() {
  const toast = useUi((s) => s.toast);
  const qc = useQueryClient();
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [file, setFile] = useState<{ name: string; size: number; file?: File; base64?: string } | null>(null);
  const [picking, setPicking] = useState(false);
  const [preview, setPreview] = useState<ImportPreview | null>(null);
  const [applied, setApplied] = useState<ImportApplied | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<'preview' | 'apply' | null>(null);
  const [confirmed, setConfirmed] = useState(false);

  const licenseQuery = useQuery({ queryKey: ['license'], queryFn: () => api<LicenseStatus>('/license/status'), staleTime: 0, refetchOnMount: 'always' });
  const licensed = licenseQuery.data?.valid === true;
  const hasChanges = !!preview && preview.totals.creates + preview.totals.updates > 0;

  const pickSheet = (f: { name: string; size: number; file?: File; base64?: string } | null) => {
    setFile(f);
    setPreview(null);
    setApplied(null);
    setError(null);
    setConfirmed(false);
  };
  const pickFile = (f: File | null) => pickSheet(f ? { name: f.name, size: f.size, file: f } : null);
  const pickNative = async () => {
    setPicking(true);
    setError(null);
    try {
      const picked = await pickWorkbookNative();
      if (picked) pickSheet(picked);
    } catch (e) {
      const msg = e instanceof Error ? e.message : String(e);
      setError(`Não foi possível abrir o seletor nativo: ${msg}`);
      toast('error', 'Seleção de arquivo falhou', msg);
    } finally {
      setPicking(false);
    }
  };

  const doPreview = async () => {
    if (!file) {
      setError('Selecione uma planilha XLSX ou ODS exportada pelo Korvetlia Suite.');
      return;
    }
    setBusy('preview');
    setError(null);
    setApplied(null);
    setConfirmed(false);
    try {
      const base64 = file.base64 ?? await fileToBase64(file.file as File);
      const rep = await api<ImportPreview>('/workbook/import/preview', { method: 'POST', body: { file_base64: base64 } });
      setPreview(rep);
      toast(rep.ok ? 'success' : 'error', 'Pré-visualização concluída', `${rep.totals.creates} criação(ões), ${rep.totals.updates} atualização(ões), ${rep.totals.unchanged} sem alteração, ${rep.totals.errors} erro(s). Nada foi gravado.`);
    } catch (e) {
      const msg = errorMessage(e);
      setError(msg);
      toast('error', 'Não foi possível analisar a planilha', msg);
    } finally {
      setBusy(null);
    }
  };

  const doApply = async () => {
    if (!file || !preview || !preview.ok || !confirmed) return;
    setBusy('apply');
    setError(null);
    try {
      const base64 = file.base64 ?? await fileToBase64(file.file as File);
      const rep = await api<ImportApplied>('/workbook/import/apply', { method: 'POST', body: { file_base64: base64, confirm: true } });
      setApplied(rep);
      setPreview(null);
      setConfirmed(false);
      toast('success', 'Importação aplicada', `${rep.totals.creates} criado(s), ${rep.totals.updates} atualizado(s), ${rep.totals.unchanged} sem alteração. Backup automático: ${rep.backup_id ?? rep.backup?.id ?? '—'}.`);
      await qc.invalidateQueries({ queryKey: ['backups'] });
    } catch (e) {
      const msg = errorMessage(e);
      setError(msg);
      toast('error', 'Importação não aplicada', msg);
    } finally {
      setBusy(null);
    }
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Importar planilha</h2>
          <p>
            Importação controlada de alterações feitas na planilha completa (XLSX ou ODS) para o Dashboard. Nada é gravado durante a pré-visualização:
            você revisa duplicidades, conflitos e alterações por entidade, confirma explicitamente e só então o Dashboard cria um backup automático e aplica tudo em transação.
          </p>
        </div>
        <div className="page-intro-actions">
          <Link className="btn" to="/planilha/exportar"><FileSpreadsheet size={15} /> Exportar planilha</Link>
        </div>
      </div>

      {licenseQuery.isLoading && <Spinner label="Verificando a licença…" />}
      {licenseQuery.isError && <ErrorBox message={errorMessage(licenseQuery.error)} onRetry={() => licenseQuery.refetch()} />}
      {licenseQuery.data && !licensed && (
        <div className="warn-box big">
          <ShieldAlert size={18} />
          <div>
            <strong>Licença ativa obrigatória para importar alterações.</strong>
            <p>Ative o Korvetlia Suite neste dispositivo para importar dados da planilha. A planilha em si continua funcionando offline sem segunda ativação.</p>
            <Link className="btn btn-primary" to="/licenca">Ativar licença</Link>
          </div>
        </div>
      )}

      <Card title="1. Selecionar planilha" subtitle="Arquivo .xlsx ou .ods exportado pelo Korvetlia Suite (com ou sem alterações)">
        <div className="import-picker">
          {isTauriRuntime() ? (
            <button type="button" className="btn" onClick={() => void pickNative()} disabled={!licensed || busy !== null || picking}>
              {picking ? <Loader2 size={15} className="spin" /> : <Upload size={15} />} {picking ? 'Abrindo seletor…' : 'Selecionar planilha (seletor nativo)'}
            </button>
          ) : (
            <input
              ref={inputRef}
              id="workbook-file"
              type="file"
              accept=".xlsx,.ods,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.oasis.opendocument.spreadsheet"
              onChange={(e) => pickFile(e.target.files?.[0] ?? null)}
              disabled={!licensed || busy !== null}
            />
          )}
          <span className="hint">
            {file ? <>Arquivo selecionado: <strong>{file.name}</strong> ({Math.max(1, Math.round(file.size / 1024))} KiB)</> : 'Nenhum arquivo selecionado. O formato é identificado automaticamente; o esquema e o produto são validados antes de qualquer alteração.'}
          </span>
          <button type="button" className="btn btn-primary" onClick={doPreview} disabled={!licensed || !file || busy !== null}>
            {busy === 'preview' ? <Loader2 size={16} className="spin" /> : <Upload size={16} />} {busy === 'preview' ? 'Analisando planilha…' : 'Analisar e pré-visualizar'}
          </button>
        </div>
        {error && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{error}</span></div>}
        <p className="hint">
          <Info size={13} /> A importação lê apenas os registros das abas mapeadas (IDs estáveis, mesmas colunas da exportação). IDs duplicados na planilha ou valores inválidos bloqueiam a aplicação. Registros existentes só são atualizados nos campos alterados; nenhum registro é excluído.
        </p>
      </Card>

      {preview && (
        <Card
          title="2. Pré-visualização (nada foi gravado)"
          subtitle={`Produto ${preview.product_id ?? 'korvetlia-suite'} · gerado em ${preview.generated_at ?? '—'}`}
          actions={<Badge tone={preview.ok ? 'success' : 'danger'}>{preview.ok ? 'válida para aplicar' : 'contém erros'}</Badge>}
        >
          <div className="report-stats">
            <div><span>Criações</span><strong>{preview.totals.creates}</strong></div>
            <div><span>Atualizações</span><strong>{preview.totals.updates}</strong></div>
            <div><span>Sem alteração</span><strong>{preview.totals.unchanged}</strong></div>
            <div><span>Erros</span><strong>{preview.totals.errors}</strong></div>
          </div>

          {preview.errors.length > 0 && (
            <div className="import-errors">
              <h4><AlertTriangle size={15} /> Erros encontrados ({preview.errors.length})</h4>
              <ul>
                {preview.errors.slice(0, 50).map((e, i) => (
                  <li key={i}>
                    <code>{e.entity ?? '—'}{e.sheet ? `/${e.sheet}` : ''}{e.row ? ` · linha ${e.row}` : ''}{e.id ? ` · ${e.id}` : ''}</code> — {e.message}
                  </li>
                ))}
              </ul>
              {preview.errors.length > 50 && <p className="hint">Exibindo os primeiros 50 erros de {preview.errors.length}.</p>}
            </div>
          )}

          {preview.entities.length > 0 && (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr><th>Entidade</th><th>Criações</th><th>Atualizações</th><th>Sem alteração</th><th>Erros</th></tr>
                </thead>
                <tbody>
                  {preview.entities.filter((e) => e.creates + e.updates + e.unchanged + (e.errors ?? 0) > 0).map((e) => (
                    <tr key={e.entity}>
                      <td>{e.label ?? e.entity} <code>{e.entity}</code></td>
                      <td>{e.creates}</td>
                      <td>{e.updates}</td>
                      <td>{e.unchanged}</td>
                      <td>{e.errors ?? 0}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {preview.warnings && preview.warnings.length > 0 && (
            <div className="warn-box">
              {preview.warnings.map((w, i) => <span key={i}>{w}</span>)}
            </div>
          )}

          {preview.ok && (
            <div className="import-confirm">
              {!hasChanges ? (
                <div className="info-box subtle"><Info size={16} /> Não há criações nem atualizações a aplicar: a planilha está igual aos dados atuais do Dashboard.</div>
              ) : (
                <>
                  <div className="info-box subtle">
                    <DatabaseBackup size={16} />
                    <div>Ao confirmar, o Dashboard cria automaticamente um backup local antes de gravar e aplica as alterações em uma única transação. Se algo falhar, nada é alterado.</div>
                  </div>
                  <label className="checkline confirm-line">
                    <input type="checkbox" checked={confirmed} onChange={(e) => setConfirmed(e.target.checked)} disabled={busy !== null} />
                    <span>Revisei a pré-visualização e confirmo a aplicação de {preview.totals.creates} criação(ões) e {preview.totals.updates} atualização(ões) no banco local.</span>
                  </label>
                  <button type="button" className="btn btn-primary" onClick={doApply} disabled={!confirmed || busy !== null}>
                    {busy === 'apply' ? <Loader2 size={16} className="spin" /> : <CheckCircle2 size={16} />} {busy === 'apply' ? 'Aplicando importação…' : 'Confirmar e aplicar importação'}
                  </button>
                </>
              )}
            </div>
          )}
        </Card>
      )}

      {applied && applied.applied && (
        <Card title="3. Importação aplicada" subtitle={applied.note} actions={<Badge tone="success">concluída</Badge>}>
          <div className="success-box" role="status">
            <CheckCircle2 size={16} />
            <span>Importação concluída em transação. Backup automático criado antes da gravação: <strong>{applied.backup_id ?? applied.backup?.id ?? '—'}</strong>.</span>
          </div>
          <div className="report-stats">
            <div><span>Criados</span><strong>{applied.totals.creates}</strong></div>
            <div><span>Atualizados</span><strong>{applied.totals.updates}</strong></div>
            <div><span>Sem alteração</span><strong>{applied.totals.unchanged}</strong></div>
          </div>
          <div className="table-wrap">
            <table className="table">
              <thead><tr><th>Entidade</th><th>Criados</th><th>Atualizados</th><th>Sem alteração</th></tr></thead>
              <tbody>
                {applied.entities.filter((e) => e.creates + e.updates + e.unchanged > 0).map((e) => (
                  <tr key={e.entity}><td>{e.label ?? e.entity} <code>{e.entity}</code></td><td>{e.creates}</td><td>{e.updates}</td><td>{e.unchanged}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="import-actions">
            <Link className="btn" to="/backup">Ver backups</Link>
            <Link className="btn" to="/dados/clients">Ver clientes</Link>
          </div>
        </Card>
      )}

      <Card title="Como funciona a importação controlada" subtitle="Etapas executadas pelo Dashboard">
        <ol className="steps-list">
          <li><FileSpreadsheet size={15} /> Seleção do arquivo e identificação do formato XLSX/ODS.</li>
          <li><ShieldAlert size={15} /> Validação do esquema, produto e células; detecção de IDs duplicados e valores inválidos.</li>
          <li><Info size={15} /> Pré-visualização por entidade com criações, atualizações, registros inalterados, conflitos e erros — sem gravar nada.</li>
          <li><DatabaseBackup size={15} /> Confirmação explícita e backup automático do banco local.</li>
          <li><CheckCircle2 size={15} /> Aplicação transacional com preservação de relacionamentos por IDs estáveis e relatório final.</li>
        </ol>
      </Card>
    </div>
  );
}
