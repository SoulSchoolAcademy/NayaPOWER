/* FIX20 W-1 diagnostic — favorites second pick.
   Baseline reproduced: Rock picks, Jazz tap lands nowhere (checked stays
   false, panel closes). Diagnose: elementFromPoint at the Jazz checkbox
   centre, panel/foot rects, clip ancestors. Fresh identity fix20diag1. */
const { chromium } = require('/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/node_modules/playwright-core');
const fs = require('fs');
const OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix20-walkthrough/evidence-chk';
const BASE = 'https://official-walkthrough-fix20.nayapower.workers.dev/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const LOG = [];
const log = ev => { LOG.push(ev); console.log(JSON.stringify(ev)); fs.writeFileSync(`${OUT}/fix20-w1diag-log.json`, JSON.stringify(LOG, null, 1)); };

(async () => {
  const browser = await chromium.launch({ executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome', proxy: { server: 'http://127.0.0.1:18080' }, args: ['--no-sandbox', '--ignore-certificate-errors'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push({ msg: String(e).slice(0, 300), stack: (e.stack || '').slice(0, 800) }));
  const key = () => page.evaluate(() => { const ph = document.querySelector('#bdSingle .bd-phone'); return ph ? ph.getAttribute('data-key') : null; });
  const ballTap = async () => { const r = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-ball'); if (!b || b.offsetParent === null) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }); if (!r) return false; await page.touchscreen.tap(r.x, r.y); return true; };
  await page.goto(BASE + '?walk=1&name=Diag%20One&alias=fix20diag1', { waitUntil: 'commit', timeout: 120000 });
  for (let i = 0; i < 14; i++) { await sleep(5000); if (await page.evaluate(() => !!window.bdPhone)) break; }
  // drive to favorites: live (country) -> age_lang -> gender -> favorites
  for (let it = 0; it < 20; it++) {
    const k = await key();
    if (!k) break;
    if (k === 'favorites') break;
    if (k === 'live') {
      await page.evaluate(() => { const s = [...document.querySelectorAll('#bdSingle select')].find(x => [...x.options].some(o => o.text === 'Canada')); if (s) { s.value = [...s.options].find(o => o.text === 'Canada').value; s.dispatchEvent(new Event('change', { bubbles: true })); } });
      await sleep(1500);
    }
    await page.evaluate(() => {
      [...document.querySelectorAll('#bdSingle select')].filter(s => s.offsetParent !== null).forEach(s => { if (s.selectedIndex === 0 && s.options[1]) { s.value = s.options[1].value; s.dispatchEvent(new Event('change', { bubbles: true })); } });
      [...document.querySelectorAll('#bdSingle input[type="text"], #bdSingle textarea')].filter(e => e.offsetParent !== null && !e.value).forEach(e => { const d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e), 'value'); if (d && d.set) d.set.call(e, 'diag'); else e.value = 'diag'; e.dispatchEvent(new Event('input', { bubbles: true })); });
    });
    await sleep(1000);
    await ballTap();
    await sleep(1500);
  }
  log({ ev: 'diag_at', key: await key() });
  await sleep(1500);
  // open the music panel
  const bx = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-multisel-box'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
  if (bx) { await page.touchscreen.tap(bx.x, bx.y); await sleep(1000); }
  const diag = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')];
    const panel = document.querySelector('#bdSingle .bd-multisel-panel');
    const foot = document.querySelector('#bdSingle .bd-foot');
    const stage = document.querySelector('#bdSingle .bd-stage');
    const phone = document.querySelector('#bdSingle .bd-phone');
    const rect = el => { if (!el) return null; const r = el.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom) }; };
    const topAt = (x, y) => { const el = document.elementFromPoint(x, y); return el ? (el.tagName + '.' + String(el.className).slice(0, 60) + ' id=' + (el.id || '')) : null; };
    return {
      viewportH: window.innerHeight, scrollY: Math.round(window.scrollY),
      panel: rect(panel), panelHidden: panel ? panel.hidden : null,
      panelStyle: panel ? { maxHeight: getComputedStyle(panel).maxHeight, overflowY: getComputedStyle(panel).overflowY, position: getComputedStyle(panel).position, zIndex: getComputedStyle(panel).zIndex } : null,
      foot: rect(foot), stage: rect(stage), phone: rect(phone),
      rows: rows.map(r => {
        const cb = r.querySelector('input[type=checkbox]');
        const cr = cb ? cb.getBoundingClientRect() : r.getBoundingClientRect();
        const cx = Math.round(cr.x + cr.width / 2), cy = Math.round(cr.y + cr.height / 2);
        return { label: (r.textContent || '').trim().slice(0, 20), cx, cy, topAt: topAt(cx, cy), checked: cb ? cb.checked : null };
      })
    };
  });
  log({ ev: 'diag_panel', ...diag });
  await page.screenshot({ path: `${OUT}/fix20-w1diag-panel-open.png` });
  // tap Rock by real tap, then re-diagnose Jazz
  const rock = diag.rows.find(r => r.label.startsWith('Rock'));
  if (rock) { await page.touchscreen.tap(rock.cx, rock.cy); await sleep(800); }
  const diag2 = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')];
    const panel = document.querySelector('#bdSingle .bd-multisel-panel');
    const topAt = (x, y) => { const el = document.elementFromPoint(x, y); return el ? (el.tagName + '.' + String(el.className).slice(0, 60) + ' id=' + (el.id || '')) : null; };
    return { panelHidden: panel ? panel.hidden : null,
      rows: rows.map(r => {
        const cb = r.querySelector('input[type=checkbox]');
        const cr = cb ? cb.getBoundingClientRect() : r.getBoundingClientRect();
        const cx = Math.round(cr.x + cr.width / 2), cy = Math.round(cr.y + cr.height / 2);
        return { label: (r.textContent || '').trim().slice(0, 20), cx, cy, topAt: topAt(cx, cy), checked: cb ? cb.checked : null };
      }) };
  });
  log({ ev: 'diag_after_rock', ...diag2 });
  const jazz = diag2.rows.find(r => r.label.startsWith('Jazz'));
  if (jazz) { await page.touchscreen.tap(jazz.cx, jazz.cy); await sleep(800); }
  const diag3 = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')];
    const panel = document.querySelector('#bdSingle .bd-multisel-panel');
    const box = document.querySelector('#bdSingle .bd-multisel-box');
    return { panelHidden: panel ? panel.hidden : null, boxText: box ? box.textContent.trim() : null,
      checked: rows.filter(r => { const cb = r.querySelector('input[type=checkbox]'); return cb && cb.checked; }).map(r => (r.textContent || '').trim().slice(0, 20)) };
  });
  log({ ev: 'diag_after_jazz_tap', ...diag3 });
  await page.screenshot({ path: `${OUT}/fix20-w1diag-after-jazz.png` });
  log({ ev: 'DIAG_DONE', pageerrors: errs.slice(0, 6) });
  await browser.close();
})().catch(e => { console.log(JSON.stringify({ ev: 'DIAG_EXCEPTION', err: String(e).slice(0, 300) })); process.exit(1); });
