import { useQuery } from '@tanstack/react-query';
import { CheckCircle2, Info, KeyRound, RefreshCw, ShieldAlert, ShieldCheck, ShieldX } from 'lucide-react';
import { api, errorMessage } from '../api';
import type { LicenseStatus } from '../types';
import { dateTimeBR } from '../lib/format';
import logoCompleto from '../assets/logo-com-tipografia.png';
import { Badge, Card, ErrorBox, Spinner, type Tone } from '../components/ui';

function stateTone(state: string): Tone {
  if (state === 'ACTIVE') return 'success';
  if (state === 'AGENT_INDISPONIVEL') return 'warning';
  if (state === 'NOT_ACTIVATED') return 'info';
  return 'danger';
}

function stateLabel(state: string): string {
  const labels: Record<string, string> = {
    ACTIVE: 'Ativa e válida neste dispositivo',
    NOT_ACTIVATED: 'Produto não ativado neste dispositivo',
    AGENT_INDISPONIVEL: 'UOL Agent não encontrado — modo compatibilidade',
    INVALID: 'Licença inválida',
    EXPIRED: 'Licença expirada',
    SUSPENDED: 'Licença suspensa',
    REVOKED: 'Licença revogada',
    REPLACED: 'Licença substituída',
    CANCELLED: 'Licença cancelada',
    WRONG_DEVICE: 'Licença vinculada a outro dispositivo',
    UNKNOWN_KEY: 'Chave de assinatura desconhecida',
    ERROR: 'Erro ao consultar o UOL Agent',
  };
  return labels[state] ?? state;
}

export function LicensePage() {
  const query = useQuery({ queryKey: ['license'], queryFn: () => api<LicenseStatus>('/license/status'), staleTime: 0, refetchOnMount: 'always' });
  const s = query.data;

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Licenciamento UOL (Universal Offline Licensing)</h2>
          <p>Consulta local ao <code>uol-agent</code> usando o mesmo produto <code>korvetlia-suite</code> e o mesmo contrato offline da suíte. O dashboard apenas lê o status: não ativa, não emite licenças e não embarca chaves privadas.</p>
        </div>
        <div className="page-intro-actions">
          <button type="button" className="btn" onClick={() => query.refetch()} disabled={query.isFetching}>
            <RefreshCw size={15} className={query.isFetching ? 'spin' : ''} /> Atualizar status
          </button>
        </div>
      </div>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      {query.isLoading && !s && <Spinner label="Consultando o UOL Agent…" />}

      {s && (
        <>
          <Card className={`license-card license-${stateTone(s.state)}`}>
            <div className="license-top">
              <img src={logoCompleto} alt="Korvetlia Suite" className="license-logo" />
              <div className="license-state">
                {s.state === 'ACTIVE' ? <ShieldCheck size={34} /> : s.state === 'NOT_ACTIVATED' || s.state === 'AGENT_INDISPONIVEL' ? <ShieldAlert size={34} /> : <ShieldX size={34} />}
                <div>
                  <div className="tpl-card-top">
                    <Badge tone={stateTone(s.state)}>{s.state}</Badge>
                    <Badge tone={s.mode === 'compatibilidade' ? 'warning' : 'info'}>{s.mode === 'compatibilidade' ? 'Modo compatibilidade' : 'UOL Agent'}</Badge>
                    <Badge tone={s.valid ? 'success' : 'neutral'}>{s.valid ? 'válida' : 'não verificada como válida'}</Badge>
                  </div>
                  <h3>{stateLabel(s.state)}</h3>
                  <p>{s.message}</p>
                </div>
              </div>
            </div>
            <dl className="detail-grid">
              <div><dt>Produto</dt><dd>{s.product_name} <code>{s.product_id}</code></dd></div>
              <div><dt>Licença</dt><dd>{s.license_id ?? '—'}</dd></div>
              <div><dt>Titular</dt><dd>{s.holder_name ?? '—'}</dd></div>
              <div><dt>E-mail do titular</dt><dd>{s.holder_email ?? '—'}</dd></div>
              <div><dt>Validade</dt><dd>{s.expires_at ?? (s.state === 'ACTIVE' ? 'Perpétua' : '—')}</dd></div>
              <div><dt>Chave (key_id)</dt><dd className="mono">{s.key_id ?? '—'}</dd></div>
              <div><dt>Fingerprint do dispositivo</dt><dd className="mono break">{s.device_fingerprint ?? '—'}</dd></div>
              <div><dt>Verificado em</dt><dd>{dateTimeBR(s.checked_at)}</dd></div>
              <div><dt>Origem do agente</dt><dd>{s.agent_available ? <><code>{s.agent_path}</code> ({s.agent_source})</> : 'não encontrado (env KORVETLIA_UOL_AGENT ou PATH)'}</dd></div>
              <div><dt>Código de saída</dt><dd>{s.exit_code ?? '—'}</dd></div>
            </dl>
          </Card>

          {s.mode === 'compatibilidade' && (
            <Card title={<span><Info size={17} /> Modo compatibilidade — o que isso significa</span>} subtitle="O painel é apenas informativo enquanto o UOL Agent não está disponível nesta máquina">
              <ul className="warn-list">
                {(s.limitations ?? []).map((l, i) => (
                  <li key={i}><Info size={15} /> <span>{l}</span></li>
                ))}
              </ul>
              <div className="info-box subtle">
                <KeyRound size={16} />
                <div>
                  Para verificar a licença, instale o <code>uol-agent</code> no PATH ou defina <code>KORVETLIA_UOL_AGENT=/caminho/para/uol-agent</code> antes de iniciar o dashboard.
                  A ativação continua sendo feita exclusivamente pelo agente (<code>uol-agent request</code> / <code>uol-agent activate</code>), com o mesmo <code>product_id</code> <strong>korvetlia-suite</strong> — nenhuma licença nova é criada por este aplicativo.
                </div>
              </div>
            </Card>
          )}

          <div className="two-col">
            <Card title="Limites honestos desta integração" subtitle="O que este build faz e o que não faz">
              <ul className="check-notes">
                <li className="ok"><CheckCircle2 size={15} /> Consulta <code>uol-agent status --product korvetlia-suite --json</code> quando o binário está disponível.</li>
                <li className="ok"><CheckCircle2 size={15} /> Exibe estado real retornado pelo agente (ACTIVE, NOT_ACTIVATED, EXPIRED, etc.), titular, validade, chave e fingerprint.</li>
                <li className="ok"><CheckCircle2 size={15} /> Em ausência do agente, informa claramente o modo compatibilidade — sem simular licença ativa.</li>
                <li className="no"><ShieldX size={15} /> Não ativa, não gera <code>.uolreq</code>, não importa <code>.uollic</code> e não faz verificação criptográfica própria.</li>
                <li className="no"><ShieldX size={15} /> Não contém chave privada, keyring de produção nem código do License Manager (produto privado).</li>
                <li className="no"><ShieldX size={15} /> Não bloqueia funcionalidades do dashboard quando a licença não está ativa (decisão desta build; ver docs/desktop-mobile/LICENSING.md).</li>
              </ul>
            </Card>
            <Card title="Privacidade e segurança" subtitle="Sem rede, sem telemetria">
              <ul className="warn-list">
                <li><ShieldCheck size={15} /> <span>A consulta é 100% local: o dashboard executa apenas o binário do agente e lê a saída JSON.</span></li>
                <li><ShieldCheck size={15} /> <span>Nenhum dado de licença é enviado para servidores ou serviços de terceiros.</span></li>
                <li><ShieldCheck size={15} /> <span>O fingerprint exibido é o hash calculado pelo agente; identificadores brutos de hardware não são lidos pelo dashboard.</span></li>
                <li><ShieldAlert size={15} /> <span>O agente é executado sem shell intermediário (sem interpretação de comandos).</span></li>
              </ul>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
