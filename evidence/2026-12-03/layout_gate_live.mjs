#!/usr/bin/env node
/* layout_gate_live.mjs — layout + self-containment gate for a LIVE http(s) page.
 * Derived from render_check_claim_verifier.mjs (raw CDP, no npm deps).
 */
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, openSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const URLX = process.argv[2];
const OUT = process.argv[3] || '/tmp/live-gate';
const WIDTHS = [
  { name: 'phone', w: 390, h: 844, mobile: true },
  { name: 'desktop', w: 1440, h: 900, mobile: false },
];
const results = [];
const check = (label, ok, detail = '') => {
  results.push({ label, ok });
  console.log(`  [${ok ? 'PASS' : 'FAIL'}] ${label}${detail ? ' — ' + detail : ''}`);
};
function chrome() {
  const port = 9800 + (process.pid % 300);
  const udd = mkdtempSync(path.join(tmpdir(), 'cdp-'));
  const p = spawn('/usr/bin/google-chrome', [
    '--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${udd}`,
    '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--hide-scrollbars', 'about:blank',
  ], { stdio: ['ignore', 'ignore', openSync('/tmp/gate-chrome.log', 'a')] });
  return { p, port };
}
async function waitPort(port, tries = 120) {
  for (let i = 0; i < tries; i++) {
    try { const r = await fetch(`http://127.0.0.1:${port}/json/version`); if (r.ok) return await r.json(); }
    catch (_) {}
    await new Promise(r => setTimeout(r, 120));
  }
  throw new Error('chrome did not expose CDP');
}
let msgId = 0;
const main = async () => {
  const { p, port } = chrome();
  const ver = await waitPort(port);
  const ws = new WebSocket(ver.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.addEventListener('open', res); ws.addEventListener('error', rej); });
  const rpc = (sessionId) => (method, params = {}) => {
    const id = ++msgId;
    return new Promise((resolve, reject) => {
      const onMsg = ev => {
        let d; try { d = JSON.parse(ev.data); } catch (_) { return; }
        if (d.id === id) { ws.removeEventListener('message', onMsg); d.error ? reject(new Error(d.error.message)) : resolve(d.result); }
      };
      ws.addEventListener('message', onMsg);
      const msg = { id, method, params };
      if (sessionId) msg.sessionId = sessionId;
      ws.send(JSON.stringify(msg));
    });
  };
  const send = rpc(null);
  const targets = await send('Target.getTargets');
  const page = targets.targetInfos.find(t => t.type === 'page');
  const { sessionId } = await send('Target.attachToTarget', { targetId: page.targetId, flatten: true });
  const sess = rpc(sessionId);
  await sess('Page.enable'); await sess('Runtime.enable'); await sess('Network.enable');
  const offOrigin = [], consoleErrors = [];
  const ORIGIN = new globalThis.URL(URLX).origin;
  ws.addEventListener('message', ev => {
    let d; try { d = JSON.parse(ev.data); } catch (_) { return; }
    if (d.sessionId !== sessionId) return;
    if (d.method === 'Network.requestWillBeSent' && /^https?:/i.test(d.params.request.url)
        && new globalThis.URL(d.params.request.url).origin !== ORIGIN) offOrigin.push(d.params.request.url);
    if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error')
      consoleErrors.push((d.params.args || []).map(a => a.value).join(' '));
  });
  for (const vp of WIDTHS) {
    await sess('Emulation.setDeviceMetricsOverride', { width: vp.w, height: vp.h, deviceScaleFactor: 1, mobile: vp.mobile });
    const before = offOrigin.length, cerrBefore = consoleErrors.length;
    await sess('Page.navigate', { url: URLX });
    await new Promise(r => setTimeout(r, 1600));
    const { result } = await sess('Runtime.evaluate', {
      returnByValue: true,
      expression: `(() => {
        const de = document.documentElement, vw = de.clientWidth;
        const all = [...document.querySelectorAll('*')];
        const inScrollBox = el => { let a = el.parentElement;
          while (a && a !== document.documentElement) {
            const ox = getComputedStyle(a).overflowX;
            if (ox === 'auto' || ox === 'scroll' || ox === 'hidden') return true;
            a = a.parentElement; }
          return false; };
        const overflowing = all.filter(el => { if (inScrollBox(el)) return false;
          const r = el.getBoundingClientRect();
          return r.width > 0 && (r.right > vw + 0.5 || r.left < -0.5); })
          .slice(0,6).map(el => el.tagName + '.' + String(el.className||'').slice(0,28) + '[right=' + Math.round(el.getBoundingClientRect().right) + ']');
        const fonts = all.filter(el => el.textContent && el.textContent.trim())
          .map(el => parseFloat(getComputedStyle(el).fontSize)).filter(n => n > 0);
        const tables = [...document.querySelectorAll('table')].map(t => ({ sw: t.scrollWidth, cw: t.clientWidth, parentOverflowX: getComputedStyle(t.parentElement).overflowX }));
        return { title: document.title, scrollW: de.scrollWidth, clientW: de.clientWidth,
                 overflowing, minFont: fonts.length ? Math.min(...fonts) : 0, tables };
      })()`,
    });
    const r = result.value;
    console.log(`\n--- ${vp.name} ${vp.w}x${vp.h} ---`);
    check(`${vp.name}: title present`, r.title.length > 10, r.title);
    check(`${vp.name}: no page-level horizontal overflow`, r.scrollW <= r.clientW + 1, `${r.scrollW} <= ${r.clientW}`);
    check(`${vp.name}: no non-scrolling element passes the viewport`, r.overflowing.length === 0, r.overflowing.join(', ') || 'none');
    check(`${vp.name}: smallest font >= 10px`, r.minFont >= 10, `${r.minFont}px`);
    check(`${vp.name}: no console errors`, consoleErrors.length === cerrBefore, `${consoleErrors.length - cerrBefore}`);
    const fired = offOrigin.slice(before);
    check(`${vp.name}: zero off-origin requests fired`, fired.length === 0, fired.join(', ') || 'none');
    console.log(`  tables: ${JSON.stringify(r.tables)}`);
    const fullH = (await sess('Runtime.evaluate', { returnByValue: true, expression: 'document.documentElement.scrollHeight' })).result.value;
    const shot = await sess('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true,
      clip: { x: 0, y: 0, width: vp.w, height: fullH, scale: 1 } });
    writeFileSync(`${OUT}-${vp.name}.png`, Buffer.from(shot.data, 'base64'));
    console.log(`  shot: ${OUT}-${vp.name}.png (${vp.w}x${Math.round(fullH)})`);
  }
  ws.close(); p.kill('SIGKILL');
  const failed = results.filter(x => !x.ok);
  console.log(`\n${results.length - failed.length} PASS / ${failed.length} FAIL`);
  process.exit(failed.length ? 1 : 0);
};
main().catch(e => { console.error(e); process.exit(2); });
