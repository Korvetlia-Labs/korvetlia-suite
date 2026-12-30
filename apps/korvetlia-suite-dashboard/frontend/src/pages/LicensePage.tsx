import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { CheckCircle2, Copy, Check, Info, KeyRound, RefreshCw, ShieldCheck, ShieldAlert, ShieldX, BadgeCheck, CalendarOff, CreditCard, RefreshCcw } from 'lucide-react';
import { api, errorMessage } from '../api';
import type { LicenseStatus, UpdatesStatus } from '../types';
import { dateTimeBR } from '../lib/format';
import { useMeta } from '../meta-context';
import logoCompleto from '../assets/logo-com-tipografia.png';
import { Badge, Card, ErrorBox, Spinner, type Tone } from '../components/ui';
import { ActivationPanel } from '../components/ActivationPanel';

function stateTone(state: string): Tone {
  if (state === 'ACTIVE') return 'success';
  if (state === 'AGENT_INDISPONIVEL') return 'warning';
  if (state === 'NOT_ACTIVATED') return 'info';
  return 'danger';
}

function stateLabel(state: string): string {
  const labels: Record<string, string> = {
    ACTIVE: 'Ativa e válida em todos os dispositivos do titular',
    NOT_ACTIVATED: 'Produto não ativado neste dispositivo',
    AGENT_INDISPONIVEL: 'Aguardando ativação por serial',
    INVALID: 'Licença inválida',
    EXPIRED: 'Licença expirada',
    SUSPENDED: 'Licença suspensa',
    REVOKED: 'Licença revogada',
    REPLACED: 'Licença substituída',
    CANCELLED: 'Licença cancelada',
    WRONG_DEVICE: 'Estado legado de dispositivo (não bloqueia a licença do titular)',
    UNKNOWN_KEY: 'Chave de assinatura desconhecida',
    ERROR: 'Erro ao verificar a licença',
  };
  return labels[state] ?? state;
}

export function LicensePage() {
  const meta = useMeta();
  const [showSerialForm, setShowSerialForm] = useState(false);
  const [copied, setCopied] = useState(false);
  const query = useQuery({ queryKey: ['license'], queryFn: () => api<LicenseStatus>('/license/status'), staleTime: 0, refetchOnMount: 'always' });
  const updates = useQuery({ queryKey: ['updates'], queryFn: () => api<UpdatesStatus>('/updates/status'), staleTime: 30_000 });
  const s = query.data;

  const deviceCode = s?.device_code ?? s?.device_fingerprint ?? '';
  const copyCode = async () => {
    if (!deviceCode) return;
    try {
      await navigator.clipboard.writeText(deviceCode);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2500);
    } catch {
      setCopied(false);
    }
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Minha Licença</h2>
          <p>
            Licença vitalícia do Korvetlia Suite (<code>product_id korvetlia-suite</code>). A ativação é feita exclusivamente neste Dashboard
            pela digitação de um serial textual emitido pelo License Manager. Não há importação de arquivos de licença e não há prazo de expiração.
          </p>
        </div>
        <div className="page-intro-actions">
          <button type="button" className="btn" onClick={() => query.refetch()} disabled={query.isFetching}>
            <RefreshCw size={15} className={query.isFetching ? 'spin' : ''} /> Atualizar status
          </button>
        </div>
      </div>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      {query.isLoading && !s && <Spinner label="Verificando a licença neste dispositivo…" />}

      {s && !s.valid && (
        <>
          <div className="warn-box big">
            <ShieldAlert size={18} />
            <div>
              <strong>{stateLabel(s.state)}</strong>
              <p>{s.message}</p>
              <p>
                A exportação e a importação da planilha completa exigem licença ativa. Ative digitando o serial único do titular no painel abaixo; o mesmo serial vale para os demais dispositivos e plataformas do titular.
              </p>
            </div>
          </div>
          <ActivationPanel onActivated={() => { void query.refetch(); }} />
        </>
      )}

      {s && s.valid && (
        <>
          <Card className={`license-card license-${stateTone(s.state)}`}>
            <div className="license-top">
              <img src={logoCompleto} alt="Korvetlia Suite" className="license-logo" />
              <div className="license-state">
                <ShieldCheck size={34} />
                <div>
                  <div className="tpl-card-top">
                    <Badge tone="success"><BadgeCheck size={12} /> ATIVA</Badge>
                    <Badge tone="info">Licença vitalícia</Badge>
                    <Badge tone={s.mode === 'serial' ? 'success' : 'warning'}>
                      {s.mode === 'serial' ? 'Ativada por serial local (Ed25519)' : 'Status legado via UOL Agent'}
                    </Badge>
                  </div>
                  <h3>{stateLabel(s.state)}</h3>
                  <p>{s.message}</p>
                </div>
              </div>
            </div>

            <dl className="detail-grid license-detail-grid">
              <div><dt>Produto</dt><dd>{s.product_name} <code>{s.product_id}</code></dd></div>
              <div><dt>Status</dt><dd><Badge tone="success">{s.state}</Badge> válida em todos os dispositivos do titular</dd></div>
              <div><dt>Titular</dt><dd>{s.holder_name || '—'}{s.holder_email ? <><br /><span className="muted">{s.holder_email}</span></> : null}</dd></div>
              <div><dt>Número de licença</dt><dd className="mono">{s.license_id ?? '—'}</dd></div>
              <div><dt>Modalidade</dt><dd><strong>{s.modality ?? (s.license_type === 'PERPETUAL' || s.valid ? 'Vitalícia' : '—')}</strong></dd></div>
              <div><dt>Expiração</dt><dd><CalendarOff size={14} /> {s.expires_at ?? s.expiration_label ?? 'Sem expiração'}</dd></div>
              <div><dt>Pagamento</dt><dd><CreditCard size={14} /> {s.payment_policy ?? 'Pagamento único'}</dd></div>
              <div><dt>Atualizações</dt><dd><RefreshCcw size={14} /> {s.updates_policy ?? 'Atualizações vitalícias gratuitas do mesmo produto'}</dd></div>
              <div className="detail-wide"><dt>Componentes autorizados</dt><dd>{(s.components && s.components.length > 0) ? (
                <ul className="license-list">{s.components.map((c, i) => <li key={i}><CheckCircle2 size={13} /> {c}</li>)}</ul>
              ) : (s.features && s.features.length > 0) ? (
                <span>{s.features.join(' · ')}</span>
              ) : (
                <span>Licença única do produto korvetlia-suite</span>
              )}</dd></div>
              <div className="detail-wide">
                <dt>Computador autorizado (Computer ID)</dt>
                <dd>
                  <div className="device-code-row compact">
                    <code className="device-code">{s.device_fingerprint ?? deviceCode ?? '—'}</code>
                    <button type="button" className="btn btn-sm" onClick={copyCode} disabled={!deviceCode}>
                      {copied ? <Check size={14} /> : <Copy size={14} />} {copied ? 'Copiado' : 'Copiar'}
                    </button>
                  </div>
                  <span className="muted">Fingerprint {s.fingerprint_algorithm ?? 'uol-hw-v1'} · sem IP/MAC · validado localmente</span>
                </dd>
              </div>
              <div><dt>Data de ativação</dt><dd>{s.activated_at ? dateTimeBR(s.activated_at) : 'Ativada anteriormente neste dispositivo'}</dd></div>
              <div><dt>Versão instalada</dt><dd>v{meta.app_version}</dd></div>
              <div><dt>Versão disponível</dt><dd>{updates.data?.current_version ? `v${updates.data.current_version} (verificação de rede pendente nesta build)` : 'Não verificada (sem rede nesta build)'}</dd></div>
              <div><dt>Chave de assinatura (key_id)</dt><dd className="mono">{s.key_id ?? '—'}</dd></div>
              <div><dt>ID da ativação</dt><dd className="mono break">{s.activation_id ?? '—'}</dd></div>
              <div><dt>Emitida em</dt><dd>{s.issued_at ? dateTimeBR(s.issued_at) : '—'}</dd></div>
              <div><dt>Verificada em</dt><dd>{dateTimeBR(s.checked_at)}</dd></div>
            </dl>

            <div className="info-box subtle">
              <Info size={16} />
              <div>
                Não há avisos de renovação: sua licença é vitalícia e as novas releases oficiais do mesmo produto são gratuitas durante toda a vida da licença.
                A planilha completa ODS/XLSX está incluída gratuitamente e funciona de forma independente, sem segunda ativação.
              </div>
            </div>
          </Card>

          <div className="two-col">
            <Card title="Ativação offline e recuperação" subtitle="Como a licença é protegida neste dispositivo">
              <ul className="check-notes">
                <li className="ok"><CheckCircle2 size={15} /> O serial é verificado localmente com Ed25519, identifica o titular e vale para todos os dispositivos do titular (Windows, Linux, macOS, Android e iOS/iPadOS), sem limite quantitativo.</li>
                <li className="ok"><CheckCircle2 size={15} /> A ativação fica registrada no diretório de dados local com permissão restrita (Unix 0600).</li>
                <li className="ok"><CheckCircle2 size={15} /> O Dashboard não contém chave privada, não valida licenças de terceiros e não envia telemetria.</li>
                <li className="ok"><CheckCircle2 size={15} /> O mesmo serial pode ser reutilizado em outros dispositivos do titular e após reinstalação/limpeza de dados, sem novo pagamento ou novo serial.</li>
                <li className="no"><ShieldX size={15} /> Em ambiente sem internet, uma revogação administrativa posterior não chega automaticamente ao dispositivo.</li>
              </ul>
              {s.mode !== 'serial' && (
                <div className="info-box subtle">
                  <KeyRound size={16} />
                  <div>
                    Este dispositivo está usando o status legado do UOL Agent. Você também pode ativar por serial textual no Dashboard:{' '}
                    <button type="button" className="btn btn-sm" onClick={() => setShowSerialForm((v) => !v)}>
                      <KeyRound size={13} /> {showSerialForm ? 'Ocultar ativação por serial' : 'Ativar por serial neste dispositivo'}
                    </button>
                  </div>
                </div>
              )}
            </Card>
            <Card title="Privacidade e segurança" subtitle="Offline-first, dados locais">
              <ul className="warn-list">
                <li><ShieldCheck size={15} /> <span>O Computer ID usa fingerprint SHA-256 versionado (<code>uol-hw-v1</code>), sem IP ou endereço MAC.</span></li>
                <li><ShieldCheck size={15} /> <span>Os dados empresariais e a licença permanecem na sua máquina; nenhum dado é enviado a servidores.</span></li>
                <li><ShieldCheck size={15} /> <span>O serial completo não é exibido nem gravado na trilha de auditoria do License Manager (apenas SHA-256).</span></li>
                <li><ShieldAlert size={15} /> <span>Guarde o serial em local seguro. Ele é único do titular e do produto, funciona em todos os dispositivos do titular e não pode ser compartilhado, revendido ou sublicenciado a terceiros.</span></li>
              </ul>
            </Card>
          </div>

          {showSerialForm && s.mode !== 'serial' && (
            <ActivationPanel onActivated={() => { setShowSerialForm(false); void query.refetch(); }} />
          )}
        </>
      )}
    </div>
  );
}
