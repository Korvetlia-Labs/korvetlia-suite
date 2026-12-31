import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, CheckCircle2, Copy, KeyRound, Laptop, Loader2, LockKeyhole, Mail, ShieldCheck, ShieldAlert } from 'lucide-react';
import { ApiError, api, errorMessage } from '../api';
import type { DeviceInfo, LicenseStatus } from '../types';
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

/** Detecta colagens comuns de identificadores administrativos no lugar do serial KVS1. */
export function serialPastedIdHint(value: string): string | null {
  const cleaned = value.trim().replace(/\s+/g, '');
  if (!cleaned) return null;
  if (/^ACT-/i.test(cleaned)) {
    return 'Você colou um ID de ativação (ACT-...), que não é o serial de licença. O serial correto começa com KVS1. e é longo (payload + assinatura). No Korvetlia Suite License Manager, abra Licenças > Detalhes da licença > Copiar serial KVS1.';
  }
  if (/^LIC-/i.test(cleaned)) {
    return 'Você colou um ID de licença (LIC-...), que não é o serial de ativação. O serial correto começa com KVS1. e é longo (payload + assinatura). No Korvetlia Suite License Manager, abra Licenças > Detalhes da licença > Copiar serial KVS1.';
  }
  if (/^REQ-/i.test(cleaned)) {
    return 'Você colou um ID de solicitação (REQ-...), que não é o serial de licença. Use o serial KVS1 obtido em Licenças > Detalhes da licença > Copiar serial KVS1.';
  }
  if (cleaned.startsWith('KVS1.') && cleaned.split('.').length !== 3) {
    return 'Serial KVS1 incompleto: copie o texto completo com 3 segmentos (KVS1.<payload>.<assinatura>) pelo botão Copiar serial KVS1 no License Manager.';
  }
  return null;
}

export function ActivationPanel({ gate = false, onActivated }: { gate?: boolean; onActivated?: () => void }) {
  const qc = useQueryClient();
  const [serial, setSerial] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [copied, setCopied] = useState(false);
  const serialPastedHint = serialPastedIdHint(serial);

  const deviceQuery = useQuery({
    queryKey: ['license-device'],
    queryFn: () => api<DeviceInfo>('/license/device'),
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

  const activate = async () => {
    const value = serial.trim();
    if (!value) {
      setError('Cole o serial recebido para ativar a licença.');
      return;
    }
    const pastedHint = serialPastedIdHint(value);
    if (pastedHint) {
      setError(pastedHint);
      return;
    }
    setBusy(true);
    setError(null);
    setSuccess(false);
    try {
      const st = await api<LicenseStatus>('/license/activate-serial', { method: 'POST', body: { serial: value } });
      if (!st.valid) {
        setError(st.message || 'O serial não liberou a licença neste dispositivo.');
        return;
      }
      setSuccess(true);
      setSerial('');
      await qc.invalidateQueries({ queryKey: ['license'] });
      await qc.invalidateQueries({ queryKey: ['license-device'] });
      onActivated?.();
    } catch (e) {
      setError(errorWithCode(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className={gate ? 'activation-gate' : 'page'}>
      <Card className="activation-card">
        <div className="activation-head">
          <img src={logoCompleto} alt="Korvetlia Suite" className="license-logo" />
          <div>
            <span className="eyebrow">KORVETLIA SUITE · ATIVAÇÃO OFFLINE</span>
            <h2>Ativar Korvetlia Suite</h2>
            <p>
              A ativação é feita exclusivamente neste Dashboard, digitando o serial textual fornecido pelo suporte oficial.
              Nenhum arquivo precisa ser importado. A verificação é criptográfica (Ed25519) e ocorre localmente, sem exigir internet permanente.
            </p>
          </div>
          <Badge tone="success"><ShieldCheck size={13} /> Licença vitalícia · pagamento único</Badge>
        </div>

        <div className="activation-steps">
          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">1</span>
              <h3><Laptop size={17} /> Identificação local (opcional)</h3>
            </div>
            <p className="hint">
              Este é o Computer ID local (fingerprint <code>uol-hw-v1</code>; não usa IP nem MAC), usado apenas para identificação e suporte. Ele não é obrigatório para ativar: a licença é única do titular e funciona em todos os dispositivos e plataformas, sem limite quantitativo.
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
                    {copied ? <Check size={14} /> : <Copy size={14} />} {copied ? 'Código copiado' : 'COPIAR CÓDIGO DO DISPOSITIVO'}
                  </button>
                </div>
                {device?.warnings && device.warnings.length > 0 && (
                  <p className="field-error">Avisos: {device.warnings.join(' ')}</p>
                )}
                <p className="hint">
                  Envie o código por e-mail ou WhatsApp ao contato oficial: <strong>jonathandebritolabs@gmail.com</strong>. Se precisar de suporte, envie este código ao contato oficial. O serial é único do titular e vale em todos os seus dispositivos (Windows, Linux, macOS, Android e iOS/iPadOS).
                </p>
              </>
            )}
          </section>

          <section className="activation-step">
            <div className="activation-step-head">
              <span className="step-num">2</span>
              <h3><KeyRound size={17} /> Digite o serial recebido</h3>
            </div>
            <div className="field">
              <label htmlFor="serial-input">Serial de ativação (formato KVS1…)</label>
              <textarea
                id="serial-input"
                className="serial-input"
                value={serial}
                onChange={(e) => { setSerial(e.target.value); setError(null); }}
                placeholder="KVS1.… (não é ACT-… nem LIC-…)"
                rows={3}
                spellCheck={false}
                autoCapitalize="off"
                autoCorrect="off"
                disabled={busy}
                aria-describedby="serial-help"
                aria-invalid={Boolean(serialPastedHint)}
              />
              <small id="serial-help">Cole o serial exatamente como recebido. Ele começa com <strong>KVS1.</strong> e é longo (payload + assinatura); <strong>não use</strong> o ID de ativação (ACT-…) nem o ID da licença (LIC-…) exibidos no License Manager. No License Manager, abra <strong>Licenças → Detalhes da licença → Copiar serial KVS1</strong>. Espaços e quebras de linha acidentais são ignorados. O serial é único do titular e funciona em todos os dispositivos e plataformas compatíveis com o Korvetlia Suite, sem limite quantitativo. A licença é individual e não pode ser compartilhada, revendida ou sublicenciada.</small>
              {serialPastedHint && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{serialPastedHint}</span></div>}
            </div>
            {error && <div className="error-box" role="alert"><ShieldAlert size={16} /> <span>{error}</span></div>}
            {success && <div className="success-box" role="status"><CheckCircle2 size={16} /> Licença ativada e registrada localmente neste dispositivo.</div>}
            <div className="activation-actions">
              <button type="button" className="btn btn-primary btn-lg" onClick={activate} disabled={busy || !serial.trim()}>
                {busy ? <Loader2 size={17} className="spin" /> : <LockKeyhole size={17} />} {busy ? 'Validando serial…' : 'ATIVAR LICENÇA'}
              </button>
              <span className="inline-note"><ShieldCheck size={14} /> Funciona offline após a ativação</span>
            </div>
          </section>
        </div>

        <div className="activation-foot">
          <div>
            <strong><Mail size={15} /> Suporte oficial</strong>
            <span>jonathandebritolabs@gmail.com · Korvetlia-Labs</span>
          </div>
          <div>
            <strong>Pagamento único · Licença vitalícia</strong>
            <span>Atualizações e novas releases do mesmo produto gratuitas durante toda a vida da licença. Planilha completa ODS/XLSX incluída gratuitamente.</span>
          </div>
          <div className="proprietary-note">
            PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED.
          </div>
        </div>

        {!gate && (
          <p className="hint activation-gate-hint">
            A planilha completa exportada funciona offline e de forma independente, sem exigir segunda ativação nem serial próprio.
          </p>
        )}
      </Card>
      {gate && (
        <p className="activation-gate-note">
          <ShieldAlert size={14} /> É necessário ativar a licença neste dispositivo para utilizar o Dashboard e exportar a planilha. Use o mesmo serial único do titular nos demais dispositivos; reinstalação ou limpeza de dados exige apenas reativar o mesmo serial.
        </p>
      )}
    </div>
  );
}
