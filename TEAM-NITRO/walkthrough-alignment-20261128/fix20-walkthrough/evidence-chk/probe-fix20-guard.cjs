/* FIX20 GUARD re-test — early tap with rect-stability gating.
   The baseq early tap fired while the button was mid-slide (y=487 -> 447),
   so it may have missed the button entirely: no fallthrough proves nothing.
   This run waits until the Enter rect is STABLE for 1.5s while bdPhone is
   still false (animation done, late walk script not yet parsed), confirms
   elementFromPoint at the tap point IS the button, then taps. If the URL
   goes to /? -> fallthrough, guard MISSING. If it stays -> something guards. */
const { chromium } = require('/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/node_modules/playwright-core');
const fs = require('fs');
const OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix20-walkthrough/evidence-chk';
const BASE = 'https://official-walkthrough-fix20.nayapower.workers.dev/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const LOG = [];
const log = ev => { LOG.push(ev); console.log(JSON.stringify(ev)); fs.writeFileSync(`${OUT}/fix20-guard-log.json`, JSON.stringify(LOG, null, 1)); };

(async () => {
  const browser = await chromium.launch({ executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome', proxy: { server: 'http://127.0.0.1:18080' }, args: ['--no-sandbox', '--ignore-certificate-errors'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const p = await ctx.newPage();
  p.on('pageerror', e => LOG.push({ ev: 'guard_pageerror', msg: String(e).slice(0, 200) }));
  await p.goto(BASE, { waitUntil: 'commit', timeout: 120000 });
  // wait for a stable Enter rect with bdPhone still false
  let stable = null, last = null, stableSince = 0;
  for (let i = 0; i < 120; i++) {
    const st = await p.evaluate(() => {
      const b = [...document.querySelectorAll('button')].find(x => /enter nayanet/i.test(x.innerText || ''));
      if (!b || b.offsetParent === null) return null;
      const r = b.getBoundingClientRect();
      const el = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
      return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), top: Math.round(r.top), readyState: document.readyState, bdPhone: !!window.bdPhone, topIsEnter: el === b, topEl: el ? el.tagName + '.' + String(el.className).slice(0, 30) : null };
    });
    if (!st) { await sleep(300); continue; }
    if (last && st.top === last.top && st.x === last.x && st.y === last.y) {
      if (!stableSince) stableSince = Date.now();
      if (Date.now() - stableSince >= 1500) { stable = st; break; }
    } else { stableSince = 0; }
    last = st;
    if (st.bdPhone) { log({ ev: 'guard_booted_before_stable', ...st }); break; }
    await sleep(300);
  }
  log({ ev: 'guard_stable', ...stable });
  if (stable && !stable.bdPhone && stable.topIsEnter) {
    await p.touchscreen.tap(stable.x, stable.y);
    await sleep(3000);
    log({ ev: 'guard_after_tap_3s', url: p.url(), readyState: await p.evaluate(() => document.readyState), bdPhone: await p.evaluate(() => !!window.bdPhone), fallthrough: p.url() === BASE + '?' || /\/\?($|[^a-z])/.test(p.url()) });
    await sleep(7000);
    log({ ev: 'guard_after_tap_10s', url: p.url(), readyState: await p.evaluate(() => document.readyState), bdPhone: await p.evaluate(() => !!window.bdPhone), fallthrough: /\/\?($|[^a-z])/.test(p.url()) });
    await p.screenshot({ path: `${OUT}/fix20-guard-after.png` });
  } else {
    log({ ev: 'guard_could_not_test', reason: stable ? (stable.bdPhone ? 'booted before stable' : 'top element not Enter') : 'no stable rect in 36s' });
  }
  log({ ev: 'GUARD_DONE' });
  await browser.close();
})().catch(e => { console.log(JSON.stringify({ ev: 'GUARD_EXCEPTION', err: String(e).slice(0, 300) })); process.exit(1); });
