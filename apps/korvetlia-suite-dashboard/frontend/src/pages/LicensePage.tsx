import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { CheckCircle2, Copy, Check, Info, RefreshCw, ShieldCheck, ShieldAlert, ShieldX, BadgeCheck, CalendarOff, CreditCard, RefreshCcw, Upload } from 'lucide-react';
import { api, errorMessage } from '../api';
import type { LicenseStatus, UpdatesStatus } from '../types';
import { dateTimeBR } from '../lib/format';
import { useMeta } from '../meta-context';
import logoCompleto from '../assets/logo-com-tipografia.png';
import { Badge, Card, ErrorBox, Spinner, type Tone } from '../components/ui';
import { ActivationPanel, errorWithCode } from '../components/ActivationPanel';

function stateTone(state: string): Tone {
  if (state === 'ACTIVE') return 'success';
  if (state === 'NOT_ACTIVATED') return 'info';
  return 'danger';
}

function stateLabel(state: string): string {
  const labels: Record<string, string> = {
    ACTIVE: 'Autorização KVA ativa neste dispositivo',
    NOT_ACTIVATED: 'Produto não ativado neste dispositivo',
    INVALID: 'Autorização/licença inválida',
    EXPIRED: 'Licença expirada',
    SUSPENDED: 'Licença suspensa',
    REVOKED: 'Licença/autorização revogada',
    REPLACED: 'Licença substituída',
    CANCELLED: 'Licença cancelada',
    WRONG_DEVICE: 'Autorização vinculada a outra instalação/dispositivo',
    UNKNOWN_KEY: 'Chave de assinatura desconhecida',
    ERROR: 'Erro ao verificar a licença',
  };
  return labels[state] ?? state;
}

export function LicensePage() {
  const meta = useMeta();
  const qc = useQueryClient();
  const [copied, setCopied] = useState(false);
  const [krlText, setKrlText] = useState('');
  const [krlMsg, setKrlMsg] = useState<string | null>(null);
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

  const importKrl = async () => {
    if (!krlText.trim()) {
      setKrlMsg('Selecione o arquivo KRL ou cole o conteúdo JSON assinado.');
      return;
    }
    try {
      const res = await api<{ message: string; license_state: string }>('/license/import-revocation-list', { method: 'POST', body: { content: krlText } });
      setKrlMsg(res.message);
      setKrlText('');
      await qc.invalidateQueries({ queryKey: ['license'] });
    } catch (e) {
      setKrlMsg(errorWithCode(e));
    }
  };

  return (
    <div className="page">
      <div className="page-intro">
        <div>
          <h2>Minha Licença</h2>
          <p>
            Licenciamento offline <strong>KVS2 → KVR → KVA</strong> do Korvetlia Suite (<code>product_id korvetlia-suite</code>).
            O serial comercial identifica a licença e o limite de instalações; cada instalação recebe uma autorização
            <strong> KVA</strong> individual assinada com Ed25519 pelo License Manager. Nada exige internet.
          </p>
        </div>
        <div className="page-intro-actions">
          <button type="button" className="btn" onClick={() => query.refetch()} disabled={query.isFetching}>
            <RefreshCw size={15} className={query.isFetching ? 'spin' : ''} /> Atualizar status
          </button>
        </div>
      </div>

      {query.isError && <ErrorBox message={errorMessage(query.error)} onRetry={() => query.refetch()} />}
      {query.isLoading && !s && <Spinner label="Verificando a autorização KVA neste dispositivo…" />}

      {s && !s.valid && (
        <>
          <div className="warn-box big">
            <ShieldAlert size={18} />
            <div>
              <strong>{stateLabel(s.state)}</strong>
              <p>{s.message}</p>
              <p>
                Gere uma solicitação <strong>KVR</strong> com o serial comercial <strong>KVS2</strong>, importe-a no License Manager
                (Autorizações KVA) e importe aqui o arquivo <strong>.kva</strong> emitido pelo administrador.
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
                    <Badge tone="info">Autorização KVA individual</Badge>
                    <Badge tone="success">Verificada offline (Ed25519)</Badge>
                  </div>
                  <h3>{stateLabel(s.state)}</h3>
                  <p>{s.message}</p>
                </div>
              </div>
            </div>

            <dl className="detail-grid license-detail-grid">
              <div><dt>Produto</dt><dd>{s.product_name}</dd></div>
              <div><dt>Status</dt><dd><Badge tone="success">{s.state}</Badge> ativa neste dispositivo</dd></div>
              <div><dt>Titular</dt><dd>{s.holder_name || '—'}{s.holder_email ? <><br /><span className="muted">{s.holder_email}</span></> : null}</dd></div>
              <div><dt>Número de licença</dt><dd className="mono">{s.license_id ?? '—'}</dd></div>
              <div><dt>Modalidade</dt><dd><strong>{s.modality ?? (s.license_type === 'TEMPORARY' ? 'Temporária' : 'Vitalícia')}</strong></dd></div>
              <div><dt>Validade</dt><dd><CalendarOff size={14} /> {s.expires_at ?? s.expiration_label ?? 'Sem expiração'}</dd></div>
              <div><dt>Pagamento</dt><dd><CreditCard size={14} /> {s.payment_policy ?? 'Pagamento único'}</dd></div>
              <div><dt>Atualizações</dt><dd><RefreshCcw size={14} /> {s.updates_policy ?? 'Atualizações vitalícias gratuitas do mesmo produto'}</dd></div>
              <div><dt>Limite de instalações da licença</dt><dd><strong>{s.max_installations ?? '—'}</strong> instalação(ões) autorizada(s) simultaneamente</dd></div>
              <div><dt>Ativada neste dispositivo em</dt><dd>{s.activated_at ? dateTimeBR(s.activated_at) : '—'}</dd></div>
              <div><dt>Versão instalada</dt><dd>v{meta.app_version}</dd></div>
              <div className="detail-wide"><dt>O que está incluído</dt><dd>{(s.components && s.components.length > 0) ? (
                <ul className="license-list">{s.components.map((c, i) => <li key={i}><CheckCircle2 size={13} /> {c}</li>)}</ul>
              ) : (s.features && s.features.length > 0) ? (
                <span>{s.features.join(' · ')}</span>
              ) : (
                <span>Licença korvetlia-suite</span>
              )}</dd></div>
            </dl>

            <details className="ajuda">
              <summary>Detalhes técnicos para suporte (identificadores e verificação)</summary>
              <dl className="detail-grid license-detail-grid" style={{ marginTop: 12 }}>
                <div className="detail-wide">
                  <dt>Computer ID / hardware</dt>
                  <dd>
                    <div className="device-code-row compact">
                      <code className="device-code">{s.device_fingerprint ?? deviceCode ?? '—'}</code>
                      <button type="button" className="btn btn-sm" onClick={copyCode} disabled={!deviceCode}>
                        {copied ? <Check size={14} /> : <Copy size={14} />} {copied ? 'Copiado' : 'Copiar'}
                      </button>
                    </div>
                    <span className="muted">Fingerprint {s.fingerprint_algorithm ?? 'uol-hw-v1'} · sem IP/MAC · tolerância controlada a 1 componente de hardware{s.hardware_tolerance_used ? ' (tolerância aplicada nesta verificação)' : ''}</span>
                  </dd>
                </div>
                <div><dt>ID da autorização (KVA)</dt><dd className="mono break">{s.authorization_id ?? s.activation_id ?? '—'}</dd></div>
                <div><dt>ID da instalação</dt><dd className="mono break">{s.installation_id ?? '—'}</dd></div>
                <div><dt>Chave de assinatura (key_id)</dt><dd className="mono">{s.key_id ?? '—'}</dd></div>
                <div><dt>Emitida em</dt><dd>{s.issued_at ? dateTimeBR(s.issued_at) : '—'}</dd></div>
                <div><dt>Lista de revogação (KRL)</dt><dd>{s.revocation_list_loaded ? 'KRL importada e verificada' : 'Nenhuma KRL importada'}</dd></div>
                <div><dt>Última verificação</dt><dd>{dateTimeBR(s.checked_at)}</dd></div>
                <div><dt>Versão disponível</dt><dd>{updates.data?.current_version ? `v${updates.data.current_version}` : 'Não verificada'}</dd></div>
              </dl>
            </details>

            <div className="info-box subtle">
              <Info size={16} />
              <div>
                Uma licença = um titular = limite finito e configurável de instalações. A autorização KVA é individual:
                copiá-la para outro dispositivo ou reutilizá-la após reinstalação não ativa a licença. Para trocar de equipamento,
                solicite ao administrador a revogação da KVA antiga e a emissão de uma nova.
              </div>
            </div>
          </Card>

          <div className="two-col">
            <Card title="Como usar sua licença" subtitle="Sua ativação está concluída e protegida neste dispositivo">
              <ol className="steps-list help-steps">
                <li><span className="step-num">1</span> Use o Dashboard normalmente; os dados ficam somente neste computador.</li>
                <li><span className="step-num">2</span> Para transferir a planilha, use <strong>Planilha → Exportar</strong>; a planilha incluída não pede segunda ativação.</li>
                <li><span className="step-num">3</span> Guarde sua autorização <code>.kva</code> em local seguro para recuperação.</li>
                <li><span className="step-num">4</span> Em caso de troca de computador ou erro, fale com o suporte oficial: jonathandebritolabs@gmail.com.</li>
              </ol>
              <ul className="check-notes">
                <li className="ok"><CheckCircle2 size={15} /> Assinatura Ed25519, produto, licença, identificação da instalação, fingerprint, integridade e expiração são validados localmente com chave pública embutida.</li>
                <li className="ok"><CheckCircle2 size={15} /> A ativação local fica em <code>license/activation.json</code> (0600) e <strong>não guarda o serial comercial KVS2</strong> nem qualquer chave privada administrativa.</li>
                <li className="ok"><CheckCircle2 size={15} /> A chave privada da instalação (Ed25519) é exclusiva deste dispositivo e assina o vínculo local da ativação.</li>
                <li className="ok"><CheckCircle2 size={15} /> Revogação offline: importe a lista assinada <strong>KRL</strong> exportada pelo License Manager (listas antigas/rollback são rejeitadas).</li>
                <li className="no"><ShieldX size={15} /> Revogação não é instantânea: sem internet, ela só vale após a KRL ser entregue e importada. Quem controla o computador local pode manipular arquivos locais ou o próprio binário — a criptografia impede forjar autorizações, não proteger contra administrador local.</li>
              </ul>
            </Card>
            <Card title="Revogação offline (KRL) e privacidade" subtitle="Offline-first, dados locais">
              <div className="field">
                <label htmlFor="krl-active-file">Importar lista de revogação assinada (.json)</label>
                <input id="krl-active-file" className="input" type="file" accept=".json,application/json" onChange={async (e) => { const f = e.target.files?.[0]; if (f) { try { setKrlText(await f.text()); } catch { setKrlMsg('Não foi possível ler o arquivo.'); } } }} />
                <textarea id="krl-active-input" className="serial-input" value={krlText} onChange={(e) => setKrlText(e.target.value)} placeholder='{ "format": "kvr-revocation-list-file", ... }' rows={3} spellCheck={false} aria-label="Conteúdo KRL" />
                <div className="activation-actions">
                  <button type="button" className="btn btn-sm" onClick={importKrl} disabled={!krlText.trim()}><Upload size={14} /> Importar KRL</button>
                </div>
                {krlMsg && <p className="hint">{krlMsg}</p>}
              </div>
              <ul className="warn-list">
                <li><ShieldCheck size={15} /> <span>O fingerprint usa SHA-256 versionado (<code>uol-hw-v1</code>), sem IP ou endereço MAC.</span></li>
                <li><ShieldCheck size={15} /> <span>Os dados empresariais e a licença permanecem na sua máquina; nenhuma telemetria é enviada.</span></li>
                <li><ShieldAlert size={15} /> <span>Guarde a KVA e o serial KVS2 em local seguro. A KVA é vinculada a esta instalação e não deve ser compartilhada.</span></li>
              </ul>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
