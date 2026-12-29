import { useQuery } from '@tanstack/react-query';
import { CheckCircle2, Clock, Info, RefreshCw, ShieldCheck, WifiOff } from 'lucide-react';
import { api, errorMessage } from '../api';
import type { UpdatesStatus } from '../types';
import { useUi } from '../store';
import { Badge, Card, ErrorBox, Spinner } from '../components/ui';

export function UpdatesPage() {
  const toast = useUi((s) => s.toast);
  const query = useQuery({ queryKey: ['updates'], queryFn: () => api<UpdatesStatus>('/updates/status'), staleTime: 0 });
  const s = query.data;

  const runCheck = async () => {
    const res = await query.refetch();
    const st = res.data;
    if (st) {
      toast(st.check.result === 'desativada' ? 'info' : 'info', 'Verificação executada', st.check.message ?? st.message);
    }
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Atualizações</h2>
          <p>Fundação do atualizador: modelo de manifesto assinado (Ed25519) com verificação de integridade SHA-256, modos de operação e verificação local. Nesta build não há cliente de rede nem download de artefatos.</p>
        </div>
        <div className="page-intro-actions">
          <button type="button" className="btn" onClick={runCheck} disabled={query.isFetching}>
            <RefreshCw size={15} className={query.isFetching ? 'spin' : ''} /> Verificar atualizações
          </button>
        </div>
      </div>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      {query.isLoading && !s && <Spinner label="Consultando status do atualizador…" />}

      {s && (
        <>
          <Card className="update-hero">
            <div className="update-hero-grid">
              <div>
                <span className="stat-label">Versão instalada</span>
                <div className="update-version">v{s.current_version}</div>
                <span className="muted">Produto <code>{s.product_id}</code> · build local</span>
              </div>
              <div>
                <span className="stat-label">Modo configurado</span>
                <div className="update-mode"><Badge tone={s.mode === 'desativada' ? 'neutral' : 'info'}>{s.mode}</Badge></div>
                <span className="muted">Origem: {s.mode_source === 'env' ? 'variável KORVETLIA_UPDATER_MODE' : 'padrão desta build (desativada)'}</span>
              </div>
              <div>
                <span className="stat-label">Rede</span>
                <div className="update-mode"><Badge tone="warning"><WifiOff size={12} /> sem rede nesta build</Badge></div>
                <span className="muted">Nenhuma chamada externa é feita ao abrir ou verificar.</span>
              </div>
            </div>
          </Card>

          <div className="warn-box big">
            <Info size={18} />
            <div>
              <strong>Verificação de atualizações ainda não habilitada nesta build.</strong>
              <p>
                O status atual é <code>{s.check.result}</code>: {s.check.message ?? s.message}
              </p>
              <p>
                O modo <code>desativada</code> não faz nenhuma verificação local ou remota. Os modos <code>assistida</code> e <code>manual</code> já são reconhecidos e validados, mas a integração com GitHub Releases / servidor de atualizações e o download de artefatos estão pendentes.
              </p>
            </div>
          </div>

          <div className="two-col">
            <Card title={<span><ShieldCheck size={17} /> Verificação de manifesto (implementada e testada)</span>} subtitle="Modelo de dados, canonicalização, SHA-256 e assinatura Ed25519">
              <ul className="check-notes">
                <li className="ok"><CheckCircle2 size={15} /> Manifesto assinado com produto, versão, canal, notas e artefatos por plataforma/arquitetura.</li>
                <li className="ok"><CheckCircle2 size={15} /> <code>payload_sha256</code> conferido contra o JSON canônico do payload.</li>
                <li className="ok"><CheckCircle2 size={15} /> Assinatura Ed25519 verificada com <code>key_id = key_ + 16 primeiros hex de SHA-256(chave pública)</code>.</li>
                <li className="ok"><CheckCircle2 size={15} /> Hash SHA-256 do artefato conferido contra o manifesto.</li>
                <li className="ok"><CheckCircle2 size={15} /> Testes cobrem manifesto válido, conteúdo adulterado, hash divergente, chave errada, artefato divergente e modo desativado.</li>
              </ul>
              <div className="verify-box">
                <div><span>SHA-256</span><Badge tone={s.verification.sha256 ? 'success' : 'danger'}>{s.verification.sha256 ? 'ativo' : 'inativo'}</Badge></div>
                <div><span>Ed25519</span><Badge tone={s.verification.ed25519 ? 'success' : 'danger'}>{s.verification.ed25519 ? 'ativo' : 'inativo'}</Badge></div>
                <div><span>Chave pública</span><code>{s.verification.public_key_id}</code></div>
                <div><span>Origem da chave</span><Badge tone={s.verification.public_key_source === 'dev' ? 'warning' : 'success'}>{s.verification.public_key_source === 'dev' ? 'desenvolvimento (testes)' : 'configurada por ambiente'}</Badge></div>
              </div>
              <p className="hint">{s.verification.note}</p>
            </Card>

            <Card title={<span><Clock size={17} /> Pendente para o atualizador completo</span>} subtitle="Itens ainda não implementados nesta build — sem promessas falsas">
              <ul className="pending-list">
                {s.pending.map((p, i) => (
                  <li key={i}><span className="pending-dot" /> {p}</li>
                ))}
              </ul>
              <div className="info-box subtle">
                <Info size={15} />
                <div>
                  Modos suportados: {s.supported_modes.map((m) => <code key={m}>{m}</code>).reduce<React.ReactNode[]>((acc, el, i) => (i === 0 ? [el] : [...acc, ' · ', el]), [])}.
                  Defina <code>KORVETLIA_UPDATER_MODE</code> para testar os modos; a chave pública pode ser fornecida em <code>KORVETLIA_UPDATER_PUBLIC_KEY</code> (hex, 32 bytes).
                </div>
              </div>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
