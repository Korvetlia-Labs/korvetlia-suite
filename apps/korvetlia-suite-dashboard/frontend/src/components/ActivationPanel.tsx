import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, CheckCircle2, Copy, Download, FileKey2, KeyRound, Laptop, Loader2, LockKeyhole, Share2, ShieldCheck, ShieldAlert, Upload } from 'lucide-react';
import { ApiError, api, errorMessage, saveTextNative } from '../api';
import type { DeviceInfo, InstallationInfo, KvrResponse, LicenseStatus } from '../types';
import { Badge, Card, Spinner } from './ui';
import logoCompleto from '../assets/logo-com-tipografia.png';

async function copyText(text: string): Promise<boolean> {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {
    /* tenta fallback abaixo */
  }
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
    const d = err.details as { code?: string; keyring_source?: string };
    if (d.code) return `${base} (código: ${d.code})`;
  }
  return base;
}

/** Detecta colagens comuns de identificadores administrativos no lugar do serial KVS2. */
export function serialPastedIdHint(value: string): string | null {
  const cleaned = value.trim().replace(/\s+/g, '');
  if (!cleaned) return null;
  if (/^KVS1\./i.test(cleaned)) {
    return 'Serial KVS1 legado não é aceito na versão 0.5.0 (permitia instalações ilimitadas). Peça ao License Manager um serial KVS2 assinado pela chave ativa.';
  }
  if (/^(ACT|LIC|REQ|KVR|KVA)-/i.test(cleaned)) {
    return 'Você colou um identificador administrativo (ACT-/LIC-/REQ-/KVR-/KVA-), que não é o serial comercial. O serial correto começa com KVS2. No License Manager, abra Licenças → Detalhes → Serial KVS2.';
  }
  if (cleaned.startsWith('KVS2.') && cleaned.split('.').length !== 3) {
    return 'Serial KVS2 incompleto: copie o texto completo com 3 segmentos (KVS2.<payload>.<assinatura>) pelo botão Serial KVS2 no License Manager.';
  }
  return null;
}

export function ActivationPanel({ gate = false, onActivated }: { gate?: boolean; onActivated?: () => void }) {
  const qc = useQueryClient();
  const [serial, setSerial] = useState('');
  const [kvr, setKvr] = useState<KvrResponse | null>(null);
  const [kvaText, setKvaText] = useState('');
  const [busyRequest, setBusyRequest] = useState(false);
  const [busyActivate, setBusyActivate] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activateError, setActivateError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [copied, setCopied] = useState(false);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);
  const [krlText, setKrlText] = useState('');
  const [krlMsg, setKrlMsg] = useState<string | null>(null);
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
    if (!ok) setError('Não foi possível copiar automaticamente. Selecione o código e copie manualmente.');
    window.setTimeout(() => setCopied(false), 2500);
  };

  const generateRequest = async () => {
    const value = serial.trim();
    if (!value) {
      setError('Cole o serial comercial KVS2 recebido.');
      return;
    }
    const pastedHint = serialPastedIdHint(value);
    if (pastedHint) {
      setError(pastedHint);
      return;
    }
    setBusyRequest(true);
    setError(null);
    setSuccess(false);
    setKvr(null);
    try {
      const res = await api<KvrResponse>('/license/request', { method: 'POST', body: { serial: value } });
      setKvr(res);
      void qc.invalidateQueries({ queryKey: ['license-installation'] });
      void qc.invalidateQueries({ queryKey: ['license-device'] });
    } catch (e) {
      setError(errorWithCode(e));
    } finally {
      setBusyRequest(false);
    }
  };

  const activate = async () => {
    const value = kvaText.trim();
    if (!value) {
      setActivateError('Importe o arquivo .kva ou cole a autorização KVA recebida do License Manager.');
      return;
    }
    setBusyActivate(true);
    setActivateError(null);
    setSuccess(false);
    try {
      const st = await api<LicenseStatus>('/license/activate-kva', { method: 'POST', body: { kva: value } });
      if (!st.valid) {
        setActivateError(st.message || 'A autorização KVA não liberou a licença neste dispositivo.');
        return;
      }
      setSuccess(true);
      setKvaText('');
      await qc.invalidateQueries({ queryKey: ['license'] });
      await qc.invalidateQueries({ queryKey: ['license-device'] });
      onActivated?.();
    } catch (e) {
      setActivateError(errorWithCode(e));
    } finally {
      setBusyActivate(false);
    }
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

  const readFileInto = async (file: File | undefined, setter: (v: string) => void) => {
    if (!file) return;
    try {
      setter(await file.text());
    } catch {
      setActivateError('Não foi possível ler o arquivo selecionado.');
    }
  };

  return (
    <div className={gate ? 'activation-gate' : 'page'}>
      <Card className="activation-card">
        <div className="activation-head">
          <img src={logoCompleto} alt="Korvetlia Suite" className="license-logo" />
          <div>
            <span className="eyebrow">KORVETLIA SUITE · ATIVAÇÃO OFFLINE POR INSTALAÇÃO</span>
            <h2>Ativar Korvetlia Suite</h2>
            <p>
              A licença comercial <strong>KVS2</strong> identifica o titular e o limite de instalações. Este Dashboard gera uma
              <strong> solicitação KVR</strong> exclusiva desta instalação; o administrador do License Manager aprova e emite uma
              <strong> autorização KVA</strong> individual assinada com Ed25519. Tudo funciona offline, sem servidor, conta ou telemetria.
            </p>
          </div>
          <Badge tone="success"><ShieldCheck size={13} /> Offline-first · KVS2 → KVR → KVA</Badge>
        </div>

        <div className="activation-steps">
          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">1</span>
              <h3><Laptop size={17} /> Identificação desta instalação</h3>
            </div>
            <p className="hint">
              Identidade exclusiva da instalação (chave Ed25519 local + fingerprint <code>uol-hw-v1</code>, sem IP/MAC).
              Ela vincula a autorização KVA a este dispositivo e impede reutilização em outra instalação.
            </p>
            {deviceQuery.isLoading ? (
              <Spinner label="Calculando o código do dispositivo…" />
            ) : deviceQuery.isError ? (
              <div className="error-box" role="alert"><ShieldAlert size={16} /> {errorMessage(deviceQuery.error)}</div>
            ) : device && !device.ok ? (
              <div className="error-box" role="alert"><ShieldAlert size={16} /> {device.error || 'Não foi possível calcular o código do dispositivo.'}</div>
            ) : (
              <>
                <div className="device-code-row">
                  <code className="device-code" data-testid="device-code">{code || '—'}</code>
                  <button type="button" className="btn btn-sm" onClick={copyDeviceCode} disabled={!code}>
                    {copied ? <Check size={14} /> : <Copy size={14} />} {copied ? 'Código copiado' : 'COPIAR COMPUTER ID'}
                  </button>
                </div>
                {installQuery.data?.installation_id && (
                  <p className="hint">ID da instalação: <code className="mono">{installQuery.data.installation_id}</code></p>
                )}
              </>
            )}
          </section>

          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">2</span>
              <h3><KeyRound size={17} /> Serial comercial KVS2 → solicitação KVR</h3>
            </div>
            <div className="field">
              <label htmlFor="serial-input">Serial comercial (formato KVS2…)</label>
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
              <small id="serial-help">Obtenha o <strong>Serial KVS2</strong> em <strong>License Manager → Licenças → Detalhes → Serial KVS2</strong>. Ele identifica a licença e a cota, mas <strong>não ativa sozinho</strong>: clique em GERAR SOLICITAÇÃO KVR e envie o arquivo .kvr ao administrador. Seriais KVS1 antigos são rejeitados.</small>
              {serialPastedHint && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{serialPastedHint}</span></div>}
            </div>
            {error && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{error}</span></div>}
            <div className="activation-actions">
              <button type="button" className="btn btn-primary btn-lg" onClick={generateRequest} disabled={busyRequest || !serial.trim()}>
                {busyRequest ? <Loader2 size={17} className="spin" /> : <Share2 size={17} />} {busyRequest ? 'Validando KVS2…' : 'GERAR SOLICITAÇÃO KVR'}
              </button>
              <span className="inline-note"><ShieldCheck size={14} /> Nenhum dado sai da máquina</span>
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
                  </div>
                  {savedMsg && <p className="hint">{savedMsg}</p>}
                </div>
              </div>
            )}
          </section>

          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">3</span>
              <h3><LockKeyhole size={17} /> Autorização KVA individual → ativar</h3>
            </div>
            <p className="hint">
              O administrador importa o KVR no License Manager, verifica a licença e a cota, e emite o arquivo <code>.kva</code> assinado.
              Importe-o aqui: o Dashboard valida assinatura Ed25519, produto, licença, identificação da instalação, hardware (tolerância controlada), expiração, integridade e revogação local.
            </p>
            <div className="field">
              <label htmlFor="kva-file">Arquivo de autorização (.kva)</label>
              <input id="kva-file" className="input" type="file" accept=".kva,application/json" onChange={(e) => { setActivateError(null); void readFileInto(e.target.files?.[0], setKvaText); }} />
              <label htmlFor="kva-input">ou cole o conteúdo da autorização KVA</label>
              <textarea
                id="kva-input"
                className="serial-input"
                value={kvaText}
                onChange={(e) => { setKvaText(e.target.value); setActivateError(null); }}
                placeholder='{ "format": "kva-authorization", "version": 2, ... }'
                rows={4}
                spellCheck={false}
                disabled={busyActivate}
                aria-describedby="kva-help"
              />
              <small id="kva-help">A KVA é vinculada a esta instalação/identificação de hardware. Copiá-la para outro computador ou reutilizá-la após reinstalação não ativa a licença; nesses casos gere um novo KVR e peça uma nova KVA (o administrador revoga a anterior).</small>
            </div>
            {activateError && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{activateError}</span></div>}
            {success && <div className="success-box" role="status"><CheckCircle2 size={16} /> Licença ativada por autorização KVA e registrada localmente neste dispositivo.</div>}
            <div className="activation-actions">
              <button type="button" className="btn btn-primary btn-lg" onClick={activate} disabled={busyActivate || !kvaText.trim()}>
                {busyActivate ? <Loader2 size={17} className="spin" /> : <LockKeyhole size={17} />} {busyActivate ? 'Validando KVA…' : 'ATIVAR COM KVA'}
              </button>
              <span className="inline-note"><ShieldCheck size={14} /> Funciona offline após a ativação</span>
            </div>
          </section>
        </div>

        <details className="ajuda" style={{ marginTop: 14 }}>
          <summary><Upload size={14} /> Importar lista de revogação offline (KRL) — opcional</summary>
          <div className="field" style={{ marginTop: 10 }}>
            <label htmlFor="krl-file">Arquivo KRL assinado pelo License Manager</label>
            <input id="krl-file" className="input" type="file" accept=".json,application/json" onChange={(e) => { void readFileInto(e.target.files?.[0], setKrlText); }} />
            <textarea id="krl-input" className="serial-input" value={krlText} onChange={(e) => setKrlText(e.target.value)} placeholder='{ "format": "kvr-revocation-list-file", ... }' rows={3} spellCheck={false} />
            <div className="activation-actions">
              <button type="button" className="btn btn-sm" onClick={importKrl} disabled={!krlText.trim()}>Importar KRL</button>
              {krlMsg && <span className="hint">{krlMsg}</span>}
            </div>
            <small className="hint">A revogação offline não é instantânea: ela passa a valer neste dispositivo somente após a importação de uma KRL assinada mais recente. Listas antigas (rollback) são rejeitadas.</small>
          </div>
        </details>

        <div className="activation-foot">
          <div>
            <strong><ShieldCheck size={15} /> Segurança offline real</strong>
            <span>Somente chaves públicas ficam no Dashboard. A chave privada administrativa existe apenas no License Manager. Cópia de arquivos locais ou alteração do binário pelo próprio usuário não são impedidas por criptografia — o objetivo é impedir forjar autorizações e reutilizar uma KVA em instalações diferentes.</span>
          </div>
          <div>
            <strong>Pagamento único · Licença do titular</strong>
            <span>Cada licença tem limite finito e configurável de instalações autorizadas. Transferência/troca de dispositivo exige revogar a KVA antiga e emitir uma nova.</span>
          </div>
          <div className="proprietary-note">PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.</div>
        </div>
      </Card>
      {gate && (
        <p className="activation-gate-note">
          <ShieldAlert size={14} /> É necessário ter uma autorização KVA ativa neste dispositivo para utilizar o Dashboard e exportar a planilha. Reinstalação ou troca de equipamento exige nova solicitação KVR e nova KVA emitida pelo administrador.
        </p>
      )}
    </div>
  );
}
