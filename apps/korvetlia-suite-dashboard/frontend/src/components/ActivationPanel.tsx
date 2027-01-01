import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import {
  ArrowLeft, ArrowRight, Check, CheckCircle2, Copy, Download, FileKey2, KeyRound,
  Laptop, Loader2, LockKeyhole, Share2, ShieldCheck, ShieldAlert, Upload,
} from 'lucide-react';
import { ApiError, api, errorMessage, saveTextNative } from '../api';

type PanelError = string | Error;
import type { DeviceInfo, InstallationInfo, KvaPreview, KvrResponse, LicenseStatus } from '../types';
import { Badge, Card, Spinner } from './ui';
import logoCompleto from '../assets/logo-com-tipografia.png';

async function copyText(text: string): Promise<boolean> {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch { /* tenta fallback */ }
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    ta.remove();
    return ok;
  } catch {
    return false;
  }
}

export function errorWithCode(err: unknown): string {
  const base = errorMessage(err);
  if (err instanceof ApiError && err.details && typeof err.details === 'object') {
    const d = err.details as { code?: string };
    if (d.code) return `${base} (código técnico: ${d.code})`;
  }
  return base;
}

function errorGuidance(err: unknown): string | null {
  if (!(err instanceof ApiError) || !err.details || typeof err.details !== 'object') return null;
  const code = (err.details as { code?: string }).code;
  const map: Record<string, string> = {
    UNKNOWN_KEY: 'Atualize o aplicativo para a versão mais recente ou solicite ao suporte uma licença emitida com a chave ativa atual.',
    REVOKED_KEY: 'Esta chave foi revogada por segurança. Solicite uma nova licença ao suporte.',
    BAD_SIGNATURE: 'O arquivo foi alterado ou está corrompido. Peça ao administrador uma nova autorização e importe o arquivo original.',
    FORMAT: 'Verifique se selecionou o arquivo correto (.kvr ou .kva) e se ele foi copiado por completo.',
    LEGACY_FORMAT: 'Solicite ao administrador um serial comercial KVS2 e uma autorização KVA emitidos pela versão atual.',
    WRONG_INSTALLATION: 'Esta autorização pertence a outra instalação. Gere uma nova solicitação KVR neste dispositivo e peça uma nova KVA ao administrador.',
    WRONG_DEVICE: 'A autorização foi emitida para outro dispositivo ou hardware incompatível. Gere uma nova solicitação KVR neste dispositivo e peça uma nova KVA.',
    NO_INSTALLATION: 'Gere primeiro a solicitação KVR neste dispositivo (etapa 3) antes de importar a KVA.',
    EXPIRED: 'A licença expirou. Solicite uma nova licença ao administrador.',
    REVOKED: 'Esta licença ou autorização foi revogada pela lista KRL importada. Solicite uma nova autorização ao administrador.',
    CORRUPT: 'O arquivo está danificado. Solicite uma nova cópia ao administrador.',
    KRL_ROLLBACK: 'A lista de revogação importada é mais antiga que a já instalada. Use a KRL mais recente exportada pelo License Manager.',
  };
  return code && map[code] ? map[code] : null;
}

/** Detecta colagens comuns de identificadores administrativos no lugar do serial KVS2. */
export function serialPastedIdHint(value: string): string | null {
  const cleaned = value.trim().replace(/\s+/g, '');
  if (!cleaned) return null;
  if (/^KVS1\./i.test(cleaned)) {
    return 'Serial KVS1 legado não é aceito na versão atual (permitia instalações ilimitadas). Peça ao administrador um serial KVS2 assinado pela chave ativa.';
  }
  if (/^(ACT|LIC|REQ|KVR|KVA)-/i.test(cleaned)) {
    return 'Você colou um identificador administrativo (ACT-/LIC-/REQ-/KVR-/KVA-), que não é o serial comercial. O serial correto começa com KVS2. No License Manager, abra Licenças → Detalhes → Serial KVS2.';
  }
  if (cleaned.startsWith('KVS2.') && cleaned.split('.').length !== 3) {
    return 'Serial KVS2 incompleto: copie o texto completo com 3 segmentos (KVS2.<payload>.<assinatura>) pelo botão Serial KVS2 no License Manager.';
  }
  return null;
}

const STEP_LABELS = ['Boas-vindas', 'Obter licença', 'Solicitação KVR', 'Importar KVA', 'Conferir e ativar', 'Concluído'];

export function ActivationPanel({ gate = false, onActivated }: { gate?: boolean; onActivated?: () => void }) {
  const qc = useQueryClient();
  const [step, setStep] = useState(0);
  const [serial, setSerial] = useState('');
  const [kvr, setKvr] = useState<KvrResponse | null>(null);
  const [kvaText, setKvaText] = useState('');
  const [preview, setPreview] = useState<KvaPreview | null>(null);
  const [busyRequest, setBusyRequest] = useState(false);
  const [busyPreview, setBusyPreview] = useState(false);
  const [busyActivate, setBusyActivate] = useState(false);
  const [error, setError] = useState<PanelError | null>(null);
  const [activateError, setActivateError] = useState<PanelError | null>(null);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);
  const [krlText, setKrlText] = useState('');
  const [krlMsg, setKrlMsg] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const serialPastedHint = serialPastedIdHint(serial);

  const deviceQuery = useQuery({
    queryKey: ['license-device'],
    queryFn: () => api<DeviceInfo>('/license/device'),
    staleTime: 0,
    refetchOnMount: 'always',
  });
  const installQuery = useQuery({
    queryKey: ['license-installation'],
    queryFn: () => api<InstallationInfo>('/license/installation'),
    staleTime: 0,
    refetchOnMount: 'always',
  });
  const device = deviceQuery.data;
  const code = device?.device_code ?? '';

  const copyDeviceCode = async () => {
    if (!code) return;
    const ok = await copyText(code);
    setCopied(ok);
    window.setTimeout(() => setCopied(false), 2500);
  };

  const generateRequest = async () => {
    const value = serial.trim();
    if (!value) {
      setError('Cole o serial comercial KVS2 recebido do administrador.');
      return;
    }
    const pastedHint = serialPastedIdHint(value);
    if (pastedHint) {
      setError(pastedHint);
      return;
    }
    setBusyRequest(true);
    setError(null);
    setKvr(null);
    try {
      const res = await api<KvrResponse>('/license/request', { method: 'POST', body: { serial: value } });
      setKvr(res);
      void qc.invalidateQueries({ queryKey: ['license-installation'] });
      void qc.invalidateQueries({ queryKey: ['license-device'] });
    } catch (e) {
      setError(e instanceof Error ? e : String(e));
    } finally {
      setBusyRequest(false);
    }
  };

  const previewKva = async () => {
    const value = kvaText.trim();
    if (!value) {
      setActivateError('Selecione o arquivo .kva ou cole o conteúdo da autorização recebida do administrador.');
      return;
    }
    setBusyPreview(true);
    setActivateError(null);
    setPreview(null);
    try {
      const res = await api<KvaPreview>('/license/preview-kva', { method: 'POST', body: { kva: value } });
      setPreview(res);
      setStep(4);
    } catch (e) {
      setActivateError(e instanceof Error ? e : String(e));
    } finally {
      setBusyPreview(false);
    }
  };

  const activate = async () => {
    const value = kvaText.trim();
    if (!value) {
      setActivateError('Importe a autorização KVA antes de ativar.');
      return;
    }
    setBusyActivate(true);
    setActivateError(null);
    try {
      const st = await api<LicenseStatus>('/license/activate-kva', { method: 'POST', body: { kva: value } });
      if (!st.valid) {
        setActivateError(st.message || 'A autorização KVA não liberou a licença neste dispositivo.');
        return;
      }
      setStep(5);
      await qc.invalidateQueries({ queryKey: ['license'] });
      await qc.invalidateQueries({ queryKey: ['license-device'] });
    } catch (e) {
      setActivateError(e instanceof Error ? e : String(e));
    } finally {
      setBusyActivate(false);
    }
  };

  const finish = () => {
    onActivated?.();
  };

  const importKrl = async () => {
    const value = krlText.trim();
    if (!value) {
      setKrlMsg('Importe o arquivo KRL ou cole a lista de revogação assinada.');
      return;
    }
    try {
      const res = await api<{ message: string; license_state: string }>('/license/import-revocation-list', { method: 'POST', body: { content: value } });
      setKrlMsg(res.message);
      setKrlText('');
      await qc.invalidateQueries({ queryKey: ['license'] });
    } catch (e) {
      setKrlMsg(errorWithCode(e));
    }
  };

  const readFileInto = async (file: File | undefined, setter: (v: string) => void, setErr: (v: PanelError | null) => void) => {
    if (!file) return;
    try {
      setter(await file.text());
      setErr(null);
    } catch {
      setErr('Não foi possível ler o arquivo selecionado. Verifique a permissão e tente novamente.');
    }
  };

  const ErrorWithGuidance = ({ err }: { err: PanelError | null }) => {
    if (!err) return null;
    const text = typeof err === 'string' ? err : errorWithCode(err);
    const guidance = typeof err === 'string' ? null : errorGuidance(err);
    return (
      <div className="error-box" role="alert">
        <ShieldAlert size={16} />
        <div>
          <strong>{text}</strong>
          {guidance && <p>{guidance}</p>}
        </div>
      </div>
    );
  };

  return (
    <div className={gate ? 'activation-gate' : 'page'}>
      <Card className="activation-card">
        <div className="activation-head">
          <img src={logoCompleto} alt="Korvetlia Suite" className="license-logo" />
          <div>
            <span className="eyebrow">KORVETLIA SUITE · ATIVAÇÃO OFFLINE GUIADA</span>
            <h2>{step === 5 ? 'Licença ativada com sucesso' : 'Ativar o Korvetlia Suite'}</h2>
            <p>
              A ativação é feita em poucos passos, sem internet, usando uma autorização individual para este dispositivo.
              Você não precisa entender criptografia: siga as orientações de cada etapa.
            </p>
          </div>
          <Badge tone="success"><ShieldCheck size={13} /> 100% offline · KVS2 → KVR → KVA</Badge>
        </div>

        <ol className="activation-progress" aria-label="Etapas da ativação">
          {STEP_LABELS.map((label, i) => (
            <li key={label} className={i === step ? 'is-current' : i < step ? 'is-done' : ''} aria-current={i === step ? 'step' : undefined}>
              <span className="step-num">{i < step ? '✓' : i + 1}</span>
              <span>{label}</span>
            </li>
          ))}
        </ol>

        {step === 0 && (
          <section className="activation-step">
            <div className="activation-step-head">
              <h3><ShieldCheck size={17} /> Por que preciso ativar?</h3>
            </div>
            <p className="hint">
              O Korvetlia Suite é um software licenciado. A licença é emitida pelo administrador no
              <strong> Korvetlia Suite License Manager</strong> e vinculada a esta instalação. A verificação acontece
              totalmente no seu computador, sem conta online, telemetria ou envio de dados.
            </p>
            <div className="info-box subtle">
              <InfoIcon />
              <div>
                <strong>O que você vai precisar:</strong>
                <ol className="steps-list">
                  <li>O <strong>serial comercial KVS2</strong> enviado pelo administrador (começa com <code>KVS2.</code>).</li>
                  <li>Enviar ao administrador a <strong>solicitação KVR</strong> gerada por este aplicativo.</li>
                  <li>Receber e importar a <strong>autorização KVA</strong> individual (arquivo <code>.kva</code>) emitida para este dispositivo.</li>
                </ol>
                <p>O mesmo serial KVS2 pode gerar solicitações, mas cada instalação só é ativada com sua própria KVA, respeitado o limite de instalações da licença.</p>
              </div>
            </div>
            <div className="activation-actions">
              <button type="button" className="btn btn-primary btn-lg" onClick={() => setStep(1)}>
                Começar ativação <ArrowRight size={17} />
              </button>
              <span className="inline-note"><ShieldCheck size={14} /> Leva menos de 2 minutos</span>
            </div>
          </section>
        )}

        {step === 1 && (
          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">2</span>
              <h3><KeyRound size={17} /> Obtenha o serial e a autorização</h3>
            </div>
            <p className="hint">
              Entre em contato com quem administra a licença (suporte oficial: <strong>jonathandebritolabs@gmail.com</strong>)
              e informe que precisa ativar o Korvetlia Suite neste computador. Você receberá:
            </p>
            <ul className="check-notes">
              <li className="ok"><CheckCircle2 size={15} /> Um <strong>serial comercial KVS2</strong> (texto longo que começa com <code>KVS2.</code>) — identifica a licença e o limite de instalações.</li>
              <li className="ok"><CheckCircle2 size={15} /> Após você enviar a solicitação KVR gerada na próxima etapa, uma <strong>autorização KVA</strong> (arquivo <code>.kva</code>) exclusiva deste dispositivo.</li>
            </ul>
            <div className="info-box subtle">
              <ShieldAlert size={16} />
              <div>Não use arquivos de versões antigas (KVS1) ou identificadores <code>ACT-…</code>, <code>LIC-…</code>, <code>REQ-…</code>: eles não ativam esta versão. Se você já tem a autorização KVA em mãos, pode ir direto para a etapa 4 — mas gere a solicitação KVR neste dispositivo se ainda não o fez.</div>
            </div>
            <div className="activation-actions">
              <button type="button" className="btn" onClick={() => setStep(0)}><ArrowLeft size={16} /> Voltar</button>
              <button type="button" className="btn btn-primary btn-lg" onClick={() => setStep(2)}>
                Tenho o serial KVS2 <ArrowRight size={17} />
              </button>
              <button type="button" className="btn btn-sm" onClick={() => setStep(3)}>
                Já tenho a autorização KVA
              </button>
            </div>
          </section>
        )}

        {step === 2 && (
          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">3</span>
              <h3><Laptop size={17} /> Identificação e solicitação KVR</h3>
            </div>
            <p className="hint">
              Confira a identificação desta instalação. O Computer ID e a chave local são usados para vincular a
              autorização a este dispositivo e impedir reutilização em outro computador.
            </p>
            {deviceQuery.isLoading ? (
              <Spinner label="Calculando a identificação do dispositivo…" />
            ) : deviceQuery.isError ? (
              <ErrorWithGuidance err={deviceQuery.error} />
            ) : device && !device.ok ? (
              <div className="error-box" role="alert"><ShieldAlert size={16} /> {device.error || 'Não foi possível calcular o código do dispositivo.'}</div>
            ) : (
              <>
                <div className="device-code-row">
                  <code className="device-code" data-testid="device-code">{code || '—'}</code>
                  <button type="button" className="btn btn-sm" onClick={copyDeviceCode} disabled={!code}>
                    {copied ? <Check size={14} /> : <Copy size={14} />} {copied ? 'Copiado' : 'Copiar Computer ID'}
                  </button>
                </div>
                {installQuery.data?.installation_id && (
                  <p className="hint">ID da instalação: <code className="mono">{installQuery.data.installation_id}</code></p>
                )}
              </>
            )}
            <div className="field">
              <label htmlFor="serial-input">Serial comercial KVS2 <span className="obrigatorio">*</span></label>
              <textarea
                id="serial-input"
                className="serial-input"
                value={serial}
                onChange={(e) => { setSerial(e.target.value); setError(null); }}
                placeholder="KVS2.… (não é ACT-…, LIC-… nem KVS1 legado)"
                rows={3}
                spellCheck={false}
                autoCapitalize="off"
                autoCorrect="off"
                disabled={busyRequest}
                aria-describedby="serial-help"
                aria-invalid={Boolean(serialPastedHint)}
              />
              <small id="serial-help">Cole o serial exatamente como recebido. Ele identifica a licença e a cota, mas não ativa sozinho: clique em Gerar solicitação KVR e envie o arquivo .kvr ao administrador.</small>
              {serialPastedHint && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{serialPastedHint}</span></div>}
            </div>
            <ErrorWithGuidance err={error} />
            <div className="activation-actions">
              <button type="button" className="btn" onClick={() => setStep(1)}><ArrowLeft size={16} /> Voltar</button>
              <button type="button" className="btn btn-primary btn-lg" onClick={generateRequest} disabled={busyRequest || !serial.trim()}>
                {busyRequest ? <Loader2 size={17} className="spin" /> : <Share2 size={17} />} {busyRequest ? 'Validando KVS2…' : 'GERAR SOLICITAÇÃO KVR'}
              </button>
            </div>
            {kvr && (
              <div className="info-box subtle" style={{ marginTop: 12 }}>
                <FileKey2 size={16} />
                <div style={{ width: '100%' }}>
                  <strong>Solicitação KVR gerada: <code className="mono">{kvr.request_id}</code></strong>
                  <p>Licença <code className="mono">{kvr.license_id}</code> · {kvr.holder_name} · limite de {kvr.max_installations} instalação(ões). {kvr.instructions}</p>
                  <textarea className="serial-input" readOnly value={kvr.request} rows={4} spellCheck={false} aria-label="Conteúdo da solicitação KVR" />
                  <div className="activation-actions">
                    <button type="button" className="btn btn-sm" onClick={async () => { const ok = await copyText(kvr.request); setSavedMsg(ok ? 'Solicitação KVR copiada.' : 'Não foi possível copiar; selecione o texto.'); }}><Copy size={14} /> Copiar KVR</button>
                    <button type="button" className="btn btn-sm" onClick={async () => { const r = await saveTextNative(kvr.filename.endsWith('.kvr') ? kvr.filename : `${kvr.filename}.kvr`, kvr.request); setSavedMsg(`KVR salva em ${r.savedPath || r.filename}`); }}><Download size={14} /> Baixar .kvr</button>
                    <button type="button" className="btn btn-primary" onClick={() => setStep(3)}>Já enviei, tenho a KVA <ArrowRight size={16} /></button>
                  </div>
                  {savedMsg && <p className="hint">{savedMsg}</p>}
                </div>
              </div>
            )}
          </section>
        )}

        {step === 3 && (
          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">4</span>
              <h3><Upload size={17} /> Importe a autorização KVA</h3>
            </div>
            <p className="hint">
              Selecione o arquivo <code>.kva</code> recebido do administrador (ou cole o texto completo). Antes de ativar,
              o aplicativo confere a assinatura, o produto, a licença, a vinculação a esta instalação e a validade.
            </p>
            <div className="field">
              <label htmlFor="kva-file">Arquivo de autorização (.kva)</label>
              <input
                id="kva-file"
                className="input"
                type="file"
                accept=".kva,application/json"
                onChange={(e) => { void readFileInto(e.target.files?.[0], setKvaText, setActivateError); }}
              />
              <label htmlFor="kva-input">ou cole o conteúdo da autorização KVA</label>
              <textarea
                id="kva-input"
                className="serial-input"
                value={kvaText}
                onChange={(e) => { setKvaText(e.target.value); setActivateError(null); setPreview(null); }}
                placeholder='{ "format": "kva-authorization", "version": 2, ... }'
                rows={5}
                spellCheck={false}
                disabled={busyPreview}
                aria-describedby="kva-help"
              />
              <small id="kva-help">A KVA é individual: copiá-la para outro computador ou reutilizá-la após reinstalação não ativa a licença. Se precisar trocar de equipamento, peça nova KVA ao administrador.</small>
            </div>
            <ErrorWithGuidance err={activateError} />
            <div className="activation-actions">
              <button type="button" className="btn" onClick={() => setStep(2)}><ArrowLeft size={16} /> Voltar</button>
              <button type="button" className="btn btn-primary btn-lg" onClick={previewKva} disabled={busyPreview || !kvaText.trim()}>
                {busyPreview ? <Loader2 size={17} className="spin" /> : <LockKeyhole size={17} />} {busyPreview ? 'Conferindo licença…' : 'Conferir licença'}
              </button>
            </div>
          </section>
        )}

        {step === 4 && preview && (
          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">5</span>
              <h3><CheckCircle2 size={17} /> Confira os dados antes de ativar</h3>
            </div>
            {activateError && <ErrorWithGuidance err={activateError} />}
            <dl className="detail-grid license-detail-grid">
              <div><dt>Produto</dt><dd>{preview.product_name}</dd></div>
              <div><dt>Titular</dt><dd>{preview.holder_name}<br /><span className="muted">{preview.holder_email}</span></dd></div>
              <div><dt>Licença</dt><dd className="mono">{preview.license_id}</dd></div>
              <div><dt>Modalidade</dt><dd>{preview.modality}</dd></div>
              <div><dt>Validade</dt><dd>{preview.license_expires_at ?? 'Sem expiração'}</dd></div>
              <div><dt>Limite de instalações</dt><dd>{preview.max_installations} instalação(ões) autorizada(s) na licença</dd></div>
              <div className="detail-wide"><dt>Recursos incluídos</dt><dd>{preview.features.join(' · ')}</dd></div>
              <div><dt>Autorização</dt><dd className="mono">{preview.authorization_id}</dd></div>
              <div><dt>Emitida em</dt><dd>{preview.issued_at}</dd></div>
            </dl>
            <div className="info-box subtle">
              <ShieldCheck size={16} />
              <div>Esta autorização está válida e vinculada a este dispositivo. Ao ativar, o registro será gravado localmente e o Dashboard funcionará offline.</div>
            </div>
            <div className="activation-actions">
              <button type="button" className="btn" onClick={() => { setStep(3); setPreview(null); }}><ArrowLeft size={16} /> Trocar arquivo</button>
              <button type="button" className="btn btn-primary btn-lg" onClick={activate} disabled={busyActivate}>
                {busyActivate ? <Loader2 size={17} className="spin" /> : <LockKeyhole size={17} />} {busyActivate ? 'Ativando…' : 'ATIVAR LICENÇA'}
              </button>
            </div>
          </section>
        )}

        {step === 5 && (
          <section className="activation-step activation-success" role="status">
            <CheckCircle2 size={44} />
            <h3>Licença ativada com sucesso!</h3>
            <p>O Korvetlia Suite está ativado e funcionará offline neste dispositivo. A partir de agora você pode usar o Dashboard, exportar a planilha completa e acessar <strong>Minha Licença</strong> quando quiser.</p>
            <div className="activation-actions">
              <button type="button" className="btn btn-primary btn-lg" onClick={finish}>Ir para o Dashboard <ArrowRight size={17} /></button>
            </div>
          </section>
        )}

        <details className="ajuda" style={{ marginTop: 14 }}>
          <summary><Upload size={14} /> Importar lista de revogação offline (KRL) — opcional</summary>
          <div className="field" style={{ marginTop: 10 }}>
            <label htmlFor="krl-file">Arquivo KRL assinado pelo License Manager</label>
            <input id="krl-file" className="input" type="file" accept=".json,application/json" onChange={(e) => { void readFileInto(e.target.files?.[0], setKrlText, () => setKrlMsg('Não foi possível ler o arquivo.')); }} />
            <textarea id="krl-input" className="serial-input" value={krlText} onChange={(e) => setKrlText(e.target.value)} placeholder='{ "format": "kvr-revocation-list-file", ... }' rows={3} spellCheck={false} />
            <div className="activation-actions">
              <button type="button" className="btn btn-sm" onClick={importKrl} disabled={!krlText.trim()}>Importar KRL</button>
              {krlMsg && <span className="hint">{krlMsg}</span>}
            </div>
            <small className="hint">A revogação offline não é instantânea: passa a valer neste dispositivo somente após importar uma KRL assinada mais recente. Listas antigas (rollback) são rejeitadas.</small>
          </div>
        </details>

        <div className="activation-foot">
          <div>
            <strong><ShieldCheck size={15} /> Sua privacidade</strong>
            <span>Somente chaves públicas ficam no Dashboard. O serial comercial não é gravado na ativação. Nenhum dado é enviado à internet.</span>
          </div>
          <div>
            <strong>Precisa de ajuda?</strong>
            <span>Suporte oficial: jonathandebritolabs@gmail.com · informe o Computer ID e o código técnico exibido em caso de erro.</span>
          </div>
          <div className="proprietary-note">PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.</div>
        </div>
      </Card>
      {gate && step < 5 && (
        <p className="activation-gate-note">
          <ShieldAlert size={14} /> É necessário concluir a ativação para usar o Dashboard. Se já ativou antes e o aplicativo pedir ativação novamente, verifique se o arquivo de licença está corrompido ou entre em contato com o suporte.
        </p>
      )}
    </div>
  );
}

function InfoIcon() {
  return <ShieldCheck size={16} />;
}
