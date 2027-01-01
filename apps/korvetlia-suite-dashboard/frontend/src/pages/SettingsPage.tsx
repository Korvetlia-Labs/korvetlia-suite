import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { BookOpenText, DatabaseBackup, HardDrive, Info, KeyRound, MapPin, RefreshCw, Settings, ShieldCheck } from 'lucide-react';
import { api } from '../api';
import type { DeviceInfo } from '../types';
import { useMeta } from '../meta-context';
import { Card } from '../components/ui';

export function SettingsPage() {
  const meta = useMeta();
  const device = useQuery({ queryKey: ['license-device'], queryFn: () => api<DeviceInfo>('/license/device'), staleTime: 0 });

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Configurações</h2>
          <p>Configurações do aplicativo, do dispositivo local e atalhos para parâmetros empresariais, licença, backup e atualizações. Todas as configurações ficam no banco SQLite local.</p>
        </div>
      </div>

      <div className="two-col">
        <Card title={<span><Settings size={17} /> Aplicativo</span>} subtitle="Build instalada">
          <dl className="detail-grid">
            <div><dt>Produto</dt><dd>{meta.product} <code>{meta.product_id}</code></dd></div>
            <div><dt>Versão instalada</dt><dd>v{meta.app_version}</dd></div>
            <div><dt>Schema de dados</dt><dd>v{meta.schema_version}</dd></div>
            <div><dt>Entidades cadastradas</dt><dd>{Object.keys(meta.entities).length} entidades em {meta.modules.length} módulos</dd></div>
            <div><dt>Calculadoras</dt><dd>{meta.supported_calculators} calculadoras validadas</dd></div>
            <div><dt>Idioma</dt><dd>Português do Brasil (pt-BR)</dd></div>
            <div><dt>Modo de operação</dt><dd>Local-first · offline · sem telemetria</dd></div>
            <div><dt>Diretório de dados</dt><dd>Gerenciado pelo servidor local (SQLite + backups)</dd></div>
          </dl>
        </Card>

        <Card title={<span><MapPin size={17} /> Este dispositivo</span>} subtitle="Computer ID e identidade da instalação (KVR/KVA)">
          {device.isLoading && <p className="hint">Calculando…</p>}
          {device.data && device.data.ok ? (
            <>
              <div className="device-code-row">
                <code className="device-code">{device.data.device_code}</code>
              </div>
              <dl className="detail-grid">
                <div><dt>Plataforma</dt><dd>{device.data.platform ?? '—'}</dd></div>
                <div><dt>Algoritmo</dt><dd><code>{device.data.fingerprint_algorithm ?? 'uol-hw-v1'}</code></dd></div>
                <div><dt>Machine ID disponível</dt><dd>{device.data.warnings && device.data.warnings.length === 0 ? 'sim' : 'ver avisos'}</dd></div>
              </dl>
            </>
          ) : (
            <p className="hint">{device.data?.error ?? 'Não foi possível calcular o código do dispositivo.'}</p>
          )}
        </Card>

        <Card title={<span><BookOpenText size={17} /> Parâmetros empresariais</span>} subtitle="Empresa, filiais, centros de custo, categorias, contas e formas de pagamento">
          <p>Os parâmetros ficam editáveis nas entidades do módulo Administrativo/Configurações. A planilha completa também possui a aba <code>00_CONFIG</code> com os parâmetros de cálculo.</p>
          <div className="quick-links">
            <Link className="btn btn-primary" to="/dados/settings">Abrir parâmetros (CFG_*)</Link>
            <Link className="btn" to="/dados/documents">Documentos cadastrados</Link>
            <Link className="btn" to="/auditoria">Trilha de auditoria</Link>
          </div>
        </Card>

        <Card title={<span><ShieldCheck size={17} /> Licença, backup e atualizações</span>} subtitle="Acesso rápido">
          <div className="quick-links">
            <Link className="btn" to="/licenca"><KeyRound size={15} /> Minha Licença / Ativar</Link>
            <Link className="btn" to="/backup"><DatabaseBackup size={15} /> Backup e restauração</Link>
            <Link className="btn" to="/atualizacoes"><RefreshCw size={15} /> Atualizações</Link>
            <Link className="btn" to="/planilha/exportar"><HardDrive size={15} /> Exportar planilha completa</Link>
          </div>
          <div className="info-box subtle">
            <Info size={16} />
            <div>Os dados do cliente ficam separados dos arquivos de instalação. Atualizações futuras não devem apagar bancos ou documentos; faça backup antes de atualizar. Nesta build o atualizador ainda não baixa releases pela rede.</div>
          </div>
        </Card>
      </div>
    </div>
  );
}
