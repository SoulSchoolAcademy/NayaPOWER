/* FIX20 BASE-QUESTION probe — settled entrance on the CURRENT staged fix20
   (living-orb lineage, bc529aee). Two decisive tests, both by real tap:
   (a) EARLY TAP (guard): tap Enter the moment the button exists, before the
       late walk script parses. Fallthrough = reload to /? (guard missing);
       no-op/navigate = guarded or late handler already attached (record
       readyState + bdPhone at tap time to tell which).
   (b) SETTLED NUDGE: wait for complete, measure core/Enter/N rects,
       clearance, chord half-width at the text centre (circle geometry +
       elementFromPoint grid), settled screenshot for the eye. */
const { chromium } = require('/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/node_modules/playwright-core');
const fs = require('fs');
const OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix20-walkthrough/evidence-chk';
const BASE = 'https://official-walkthrough-fix20.nayapower.workers.dev/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const LOG = [];
const log = ev => { LOG.push(ev); console.log(JSON.stringify(ev)); fs.writeFileSync(`${OUT}/fix20-baseq-log.json`, JSON.stringify(LOG, null, 1)); };

(async () => {
  const browser = await chromium.launch({ executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome', proxy: { server: 'http://127.0.0.1:18080' }, args: ['--no-sandbox', '--ignore-certificate-errors'] });
  // ---- (a) EARLY TAP ----
  const ctxA = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const pA = await ctxA.newPage();
  pA.on('pageerror', e => LOG.push({ ev: 'early_pageerror', msg: String(e).slice(0, 200) }));
  await pA.goto(BASE, { waitUntil: 'commit', timeout: 120000 });
  // tap Enter as soon as the button is in the DOM and visible — before boot
  let early = null;
  for (let i = 0; i < 40; i++) {
    const st = await pA.evaluate(() => {
      const b = [...document.querySelectorAll('button')].find(x => /enter nayanet/i.test(x.innerText || ''));
      if (!b || b.offsetParent === null) return null;
      const r = b.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height / 2, readyState: document.readyState, bdPhone: !!window.bdPhone };
    });
    if (st) { early = st; break; }
    await sleep(500);
  }
  log({ ev: 'early_found', ...early });
  if (early) {
    await pA.touchscreen.tap(early.x, early.y);
    await sleep(3000);
    const after1 = await pA.evaluate(() => ({ url: location.href, readyState: document.readyState, bdPhone: !!window.bdPhone }));
    log({ ev: 'early_after_tap_3s', ...after1, fallthrough: /\/\?($|[^a-z])/.test(after1.url) });
    await sleep(7000);
    const after2 = await pA.evaluate(() => ({ url: location.href, readyState: document.readyState }));
    log({ ev: 'early_after_tap_10s', ...after2, fallthrough: /\/\?($|[^a-z])/.test(after2.url) });
    await pA.screenshot({ path: `${OUT}/fix20-baseq-early-after.png` });
  }
  await ctxA.close();
  // ---- (b) SETTLED ----
  const ctxB = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const pB = await ctxB.newPage();
  await pB.goto(BASE, { waitUntil: 'commit', timeout: 120000 });
  for (let i = 0; i < 14; i++) { await sleep(5000); if (await pB.evaluate(() => !!window.bdPhone)) break; }
  for (let i = 0; i < 24; i++) { await sleep(5000); if (await pB.evaluate(() => document.readyState === 'complete')) break; }
  await sleep(8000);
  const settled = await pB.evaluate(() => {
    const core = document.querySelector('.portal .core') || document.querySelector('.core');
    const enterBtn = [...document.querySelectorAll('button')].find(b => /enter nayanet/i.test(b.innerText || ''));
    const inp = document.querySelector('#userName');
    const nImg = document.querySelector('.portal .core .content .fp-main-n img') || document.querySelector('.fp-main-n img');
    const cs = e => e ? getComputedStyle(e).fontSize : null;
    const cr = core ? core.getBoundingClientRect() : null;
    const er = enterBtn ? enterBtn.getBoundingClientRect() : null;
    const out = { readyState: document.readyState, bdPhone: !!window.bdPhone,
      core: cr ? { top: Math.round(cr.top), bottom: Math.round(cr.bottom), left: Math.round(cr.left), right: Math.round(cr.right), w: Math.round(cr.width), h: Math.round(cr.height) } : null,
      enter: enterBtn ? { text: (enterBtn.innerText || '').trim(), top: Math.round(er.top), bottom: Math.round(er.bottom), left: Math.round(er.left), right: Math.round(er.right), fontSize: cs(enterBtn) } : null,
      inputFontSize: inp ? cs(inp) : null,
      nImg: nImg ? { h: Math.round(nImg.getBoundingClientRect().height), w: Math.round(nImg.getBoundingClientRect().width) } : null,
      clearance: (cr && er) ? Math.round(cr.bottom - er.bottom) : null };
    if (cr && er) {
      // text centre row + chord: core is a circle; chord half-width at the
      // text centre y from circle geometry, plus elementFromPoint grid.
      const cx = cr.left + cr.width / 2, cy = cr.top + cr.height / 2, r = cr.width / 2;
      const textY = er.top + er.height / 2;
      const dy = textY - cy;
      out.textCentreY = Math.round(textY);
      out.chordHalfWidth = Math.round(Math.sqrt(Math.max(0, r * r - dy * dy)));
      // measure the label's own width via a range over the button text
      const range = document.createRange();
      range.selectNodeContents(enterBtn);
      const tr = range.getBoundingClientRect();
      out.textRect = { left: Math.round(tr.left), right: Math.round(tr.right), w: Math.round(tr.width) };
      out.textHalfWidth = Math.round(tr.width / 2);
      // elementFromPoint grid across the text row
      const grid = [];
      for (let x = Math.round(tr.left) - 10; x <= Math.round(tr.right) + 10; x += 20) {
        const el = document.elementFromPoint(x, Math.round(textY));
        grid.push({ x, top: el ? (el.tagName + '.' + String(el.className).slice(0, 30)) : null, isEnter: el === enterBtn });
      }
      out.grid = grid;
    }
    return out;
  });
  log({ ev: 'settled_entrance_390', ...settled });
  await pB.screenshot({ path: `${OUT}/fix20-baseq-entrance-settled-390.png` });
  // crop the Enter button row for the eye (clip via screenshot clip)
  if (settled.enter) {
    await pB.screenshot({ path: `${OUT}/fix20-baseq-enter-crop-390.png`, clip: { x: 0, y: Math.max(0, settled.enter.top - 60), width: 390, height: 180 } });
  }
  // settled Enter tap (guard behaviour at settle, for contrast)
  const eb = await pB.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => /enter nayanet/i.test(x.innerText || '')); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
  if (eb) {
    await pB.evaluate(() => { const inp = document.querySelector('#userName'); if (inp) inp.focus(); });
    await pB.keyboard.type('Base Question', { delay: 30 });
    await sleep(800);
    await pB.touchscreen.tap(eb.x, eb.y);
    await sleep(6000);
    log({ ev: 'settled_enter_tap', url: pB.url(), navigated: /identity\.html/.test(pB.url()), fallthrough: pB.url() === BASE });
  }
  log({ ev: 'BASEQ_DONE' });
  await browser.close();
})().catch(e => { console.log(JSON.stringify({ ev: 'BASEQ_EXCEPTION', err: String(e).slice(0, 300) })); process.exit(1); });
