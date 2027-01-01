#!/usr/bin/env node
// Smoke test real da UI com Chrome headless via CDP (sem dependências externas).
// Uso: node scripts/ui-smoke.mjs <baseUrl> <outDir>
// Verifica renderização, textos-chave, erros de console/exceções e overflow horizontal,
// e grava screenshots reais (desktop e mobile).
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const BASE = process.argv[2] ?? 'http://127.0.0.1:7900';
const OUT = process.argv[3] ?? 'screenshots';
const CHROME = process.env.CHROME_BIN ?? 'google-chrome';
const port = 9300 + Math.floor(Math.random() * 300);
const profile = mkdtempSync(join(tmpdir(), 'kv-chrome-'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

mkdirSync(OUT, { recursive: true });

const chrome = spawn(
  CHROME,
  [
    '--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--no-sandbox', '--disable-gpu',
    '--hide-scrollbars', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking',
    '--force-device-scale-factor=1', 'about:blank',
  ],
  { stdio: ['ignore', 'ignore', 'pipe'] },
);

async function waitForVersion() {
  for (let i = 0; i < 80; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${port}/json/version`);
      if (r.ok) return await r.json();
    } catch {
      /* ainda subindo */
    }
    await sleep(150);
  }
  throw new Error('Chrome não respondeu ao CDP');
}

async function main() {
  await waitForVersion();
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent('about:blank')}`, { method: 'PUT' })).json();
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => {
    ws.onopen = res;
    ws.onerror = rej;
  });
  let seq = 0;
  const pending = new Map();
  const events = [];
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { res, rej } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) rej(new Error(JSON.stringify(msg.error)));
      else res(msg.result);
    } else if (msg.method) {
      events.push(msg);
    }
  };
  const send = (method, params = {}) =>
    new Promise((res, rej) => {
      const id = ++seq;
      pending.set(id, { res, rej });
      ws.send(JSON.stringify({ id, method, params }));
    });

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Log.enable');

  const shots = [
    // Desktop
    { name: '01-dashboard-desktop.png', route: '/', width: 1440, height: 1000, mobile: false, expect: ['Visão executiva', 'Receita líquida', 'Funil comercial'] },
    { name: '02-calculadora-c01-desktop.png', route: '/calculadoras/C01', width: 1440, height: 1000, mobile: false, expect: ['Markup', 'Resultados', 'R$ 140,00', 'Memória de cálculo'] },
    { name: '03-templates-desktop.png', route: '/templates', width: 1440, height: 1000, mobile: false, expect: ['Biblioteca de templates', 'Instalar'] },
    { name: '04-kit-detalhe-desktop.png', route: '/kits/KIT-MEI-ABERTURA', width: 1440, height: 1000, mobile: false, expect: ['Abertura e organização de MEI', 'Componentes do kit', 'Iniciar execução'] },
    { name: '05-execucoes-desktop.png', route: '/execucoes', width: 1440, height: 1000, mobile: false, expect: ['Execuções de kits', 'EXE-0001'] },
    { name: '06-execucao-detalhe-desktop.png', route: '/execucoes/EXE-0001', width: 1440, height: 1100, mobile: false, expect: ['Componentes da execução', 'Checklist', 'Salvar nova versão da resposta'] },
    { name: '07-clientes-desktop.png', route: '/dados/clients', width: 1440, height: 1000, mobile: false, expect: ['Clientes', 'Papelaria Central', 'Novo'] },
    { name: '08-pedidos-desktop.png', route: '/dados/orders', width: 1440, height: 1000, mobile: false, expect: ['Pedidos de venda', 'PED-0001', 'Receita líquida'] },
    { name: '09-licenca-desktop.png', route: '/licenca', width: 1440, height: 1000, mobile: false, expect: ['Minha Licença', 'Autorização KVA individual', 'Pagamento único', 'Sem expiração', 'Atualizações vitalícias gratuitas', 'Limite de instalações'] },
    { name: '10-backup-desktop.png', route: '/backup', width: 1440, height: 1000, mobile: false, expect: ['Backup e restauração', 'Criar backup agora'] },
    { name: '11-atualizacoes-desktop.png', route: '/atualizacoes', width: 1440, height: 1000, mobile: false, expect: ['Atualizações', 'Atualizações desativadas'] },
    { name: '17-exportar-planilha-desktop.png', route: '/planilha/exportar', width: 1440, height: 1000, mobile: false, expect: ['Exportar planilha completa', 'EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE', 'Planilha completa vazia'] },
    { name: '18-importar-planilha-desktop.png', route: '/planilha/importar', width: 1440, height: 1000, mobile: false, expect: ['Importar planilha', 'Analisar e pré-visualizar', 'Importação controlada'] },
    { name: '19-documentos-desktop.png', route: '/documentos', width: 1440, height: 1000, mobile: false, expect: ['Documentos e manuais', 'Licenciamento e ativação'] },
    { name: '20-ajuda-desktop.png', route: '/ajuda', width: 1440, height: 1000, mobile: false, expect: ['Ajuda e guia rápido', 'KVS2', 'KVR', 'KVA'] },
    { name: '21-configuracoes-desktop.png', route: '/configuracoes', width: 1440, height: 1000, mobile: false, expect: ['Configurações', 'Computer ID'] },
    { name: '25-relatorios-desktop.png', route: '/relatorios', width: 1440, height: 1000, mobile: false, expect: ['Relatórios e modelos CSV', 'Relatório de vendas', 'Modelos CSV por entidade'] },
    // Mobile
    { name: '12-dashboard-mobile.png', route: '/', width: 390, height: 844, mobile: true, expect: ['Visão executiva', 'Receita líquida'] },
    { name: '13-clientes-mobile.png', route: '/dados/clients', width: 390, height: 844, mobile: true, expect: ['Clientes', 'Novo'] },
    { name: '14-calculadora-mobile.png', route: '/calculadoras/C06', width: 390, height: 844, mobile: true, expect: ['Preço mínimo', 'Resultados'] },
    { name: '15-execucao-mobile.png', route: '/execucoes/EXE-0001', width: 390, height: 844, mobile: true, expect: ['EXE-0001', 'Componentes da execução'] },
    { name: '16-kits-mobile.png', route: '/kits', width: 390, height: 844, mobile: true, expect: ['Kits operacionais', 'Novo kit'] },
    { name: '22-licenca-mobile.png', route: '/licenca', width: 390, height: 844, mobile: true, expect: ['Minha Licença', 'Pagamento único', 'Autorização KVA'] },
    { name: '23-exportar-planilha-mobile.png', route: '/planilha/exportar', width: 390, height: 844, mobile: true, expect: ['Exportar planilha completa', 'EXPORTAR PLANILHA COMPLETA KORVETLIA SUITE'] },
    { name: '24-ajuda-mobile.png', route: '/ajuda', width: 390, height: 844, mobile: true, expect: ['Ajuda e guia rápido', 'KVS2', 'KVR', 'KVA'] },
  ];

  // Uma navegação inicial para estabelecer a origem e habilitar storage.
  await send('Page.navigate', { url: `${BASE}/` });
  await sleep(1200);

  const results = [];
  for (const s of shots) {
    await send('Emulation.setDeviceMetricsOverride', { width: s.width, height: s.height, deviceScaleFactor: 1, mobile: s.mobile });
    if (s.mobile) await send('Emulation.setTouchEmulationEnabled', { enabled: true });
    const startEvent = events.length;
    await send('Page.navigate', { url: `${BASE}${s.route}` });
    // Aguarda o React montar e os dados locais chegarem (poll de texto esperado).
    let text = '';
    let ok = false;
    for (let i = 0; i < 30; i++) {
      await sleep(350);
      const r = await send('Runtime.evaluate', { expression: 'document.body ? document.body.innerText : ""', returnByValue: true });
      text = r.result?.value ?? '';
      const lower = text.toLowerCase();
      if (s.expect.every((e) => lower.includes(e.toLowerCase()))) {
        ok = true;
        break;
      }
    }
    await sleep(700); // gráficos e transições
    const overflowRes = await send('Runtime.evaluate', {
      expression: '({sw: document.documentElement.scrollWidth, iw: window.innerWidth, title: document.title})',
      returnByValue: true,
    });
    const overflow = overflowRes.result?.value ?? {};
    const slice = events.slice(startEvent);
    const errs = [];
    for (const ev of slice) {
      if (ev.method === 'Runtime.exceptionThrown') errs.push(`exception: ${ev.params.exceptionDetails?.text ?? ''} ${ev.params.exceptionDetails?.exception?.description ?? ''}`.trim());
      if (ev.method === 'Runtime.consoleAPICalled' && ev.params.type === 'error') errs.push(`console.error: ${(ev.params.args ?? []).map((a) => a.value ?? a.description ?? '').join(' ')}`);
      if (ev.method === 'Log.entryAdded' && ev.params.entry?.level === 'error') errs.push(`log: ${ev.params.entry.text}`);
    }
    // Captura de página inteira (limitada a 2600px de altura) para documentação.
    let shot;
    if (s.mobile) {
      // No mobile capturamos apenas o viewport (a barra inferior fixa aparece no rodapé real).
      shot = await send('Page.captureScreenshot', { format: 'png' });
    } else {
      const metrics = await send('Page.getLayoutMetrics');
      const content = metrics.cssContentSize ?? metrics.contentSize ?? { width: s.width, height: s.height };
      const clip = { x: 0, y: 0, width: Math.max(s.width, Math.ceil(content.width)), height: Math.min(2600, Math.max(s.height, Math.ceil(content.height))), scale: 1 };
      shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip });
    }
    const file = join(OUT, s.name);
    writeFileSync(file, Buffer.from(shot.data, 'base64'));
    const horizontalOverflow = (overflow.sw ?? 0) > (overflow.iw ?? 0) + 2;
    results.push({ shot: s.name, route: s.route, viewport: `${s.width}x${s.height}`, rendered: ok, expected: s.expect, missing: s.expect.filter((e) => !text.toLowerCase().includes(e.toLowerCase())), textLength: text.length, consoleErrors: errs, horizontalOverflow, screenshot: file });
  }

  writeFileSync(join(OUT, 'ui-smoke-report.json'), JSON.stringify({ base: BASE, generatedAt: new Date().toISOString(), results }, null, 2));
  const failed = results.filter((r) => !r.rendered || r.consoleErrors.length > 0 || r.horizontalOverflow);
  for (const r of results) {
    console.log(`${r.rendered && r.consoleErrors.length === 0 && !r.horizontalOverflow ? 'OK ' : 'ERR'} ${r.shot} [${r.viewport}] rendered=${r.rendered} errors=${r.consoleErrors.length} overflow=${r.horizontalOverflow}${r.missing.length ? ` missing=${JSON.stringify(r.missing)}` : ''}`);
    for (const e of r.consoleErrors) console.log(`    ${e}`);
  }
  console.log(`\n${results.length - failed.length}/${results.length} telas OK. Relatório: ${join(OUT, 'ui-smoke-report.json')}`);
  ws.close();
  chrome.kill('SIGKILL');
  process.exit(failed.length > 0 ? 1 : 0);
}

main().catch((e) => {
  console.error('Falha no smoke de UI:', e);
  try {
    chrome.kill('SIGKILL');
  } catch {
    /* ignore */
  }
  process.exit(1);
});
