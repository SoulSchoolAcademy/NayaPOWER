/* FIX20 W-1 scroll test — can a citizen reach Jazz by scrolling the panel?
   Diag proved rows 3+ are covered at their unscrolled rects (topAt =
   bd-stage/bd-foot, tap closes the panel). Test the human path: scroll the
   panel (panel.scrollTop) so Jazz sits in the visible window, then real-tap.
   Fresh identity fix20diag2. */
const { chromium } = require('/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/node_modules/playwright-core');
const fs = require('fs');
const OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix20-walkthrough/evidence-chk';
const BASE = 'https://official-walkthrough-fix20.nayapower.workers.dev/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const LOG = [];
const log = ev => { LOG.push(ev); console.log(JSON.stringify(ev)); fs.writeFileSync(`${OUT}/fix20-w1scroll-log.json`, JSON.stringify(LOG, null, 1)); };

(async () => {
  const browser = await chromium.launch({ executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome', proxy: { server: 'http://127.0.0.1:18080' }, args: ['--no-sandbox', '--ignore-certificate-errors'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  page.on('pageerror', e => LOG.push({ ev: 'pageerror', msg: String(e).slice(0, 200) }));
  const key = () => page.evaluate(() => { const ph = document.querySelector('#bdSingle .bd-phone'); return ph ? ph.getAttribute('data-key') : null; });
  const ballTap = async () => { const r = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-ball'); if (!b || b.offsetParent === null) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }); if (!r) return false; await page.touchscreen.tap(r.x, r.y); return true; };
  await page.goto(BASE + '?walk=1&name=Diag%20Two&alias=fix20diag2', { waitUntil: 'commit', timeout: 120000 });
  for (let i = 0; i < 14; i++) { await sleep(5000); if (await page.evaluate(() => !!window.bdPhone)) break; }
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
  log({ ev: 'scroll_at', key: await key() });
  const bx = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-multisel-box'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
  if (bx) { await page.touchscreen.tap(bx.x, bx.y); await sleep(1000); }
  // pick Rock first (visible row), then scroll panel to Jazz and tap it
  const rock = await page.evaluate(() => { const row = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')].find(r => (r.textContent || '').trim().startsWith('Rock')); if (!row) return null; const cb = row.querySelector('input[type=checkbox]'); const r = (cb || row).getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
  if (rock) { await page.touchscreen.tap(rock.x, rock.y); await sleep(800); }
  log({ ev: 'scroll_after_rock', ...(await page.evaluate(() => { const box = document.querySelector('#bdSingle .bd-multisel-box'); return { boxText: box ? box.textContent.trim() : null }; })) });
  // scroll the panel so Jazz is in its visible window, then probe topAt + tap
  const scrolled = await page.evaluate(() => {
    const panel = document.querySelector('#bdSingle .bd-multisel-panel');
    const jazzRow = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')].find(r => (r.textContent || '').trim().startsWith('Jazz'));
    if (!panel || !jazzRow) return null;
    const cb = jazzRow.querySelector('input[type=checkbox]');
    // scroll the panel's own scroll container (panel or inner list)
    const list = panel.querySelector('[data-mslist]') || panel;
    const before = { panelScrollTop: panel.scrollTop, listScrollTop: list.scrollTop, panelH: panel.getBoundingClientRect().height };
    jazzRow.scrollIntoView({ block: 'center' });
    const cr = (cb || jazzRow).getBoundingClientRect();
    const cx = Math.round(cr.x + cr.width / 2), cy = Math.round(cr.y + cr.height / 2);
    const el = document.elementFromPoint(cx, cy);
    return { ...before, panelScrollTopAfter: panel.scrollTop, listScrollTopAfter: list.scrollTop,
      jazz: { cx, cy, topAt: el ? (el.tagName + '.' + String(el.className).slice(0, 60)) : null } };
  });
  log({ ev: 'scroll_to_jazz', ...scrolled });
  await page.screenshot({ path: `${OUT}/fix20-w1scroll-panel-scrolled.png` });
  if (scrolled && scrolled.jazz) {
    await page.touchscreen.tap(scrolled.jazz.cx, scrolled.jazz.cy); await sleep(800);
    log({ ev: 'scroll_after_jazz_tap', ...(await page.evaluate(() => {
      const box = document.querySelector('#bdSingle .bd-multisel-box');
      const panel = document.querySelector('#bdSingle .bd-multisel-panel');
      const rows = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')];
      return { panelHidden: panel ? panel.hidden : null, boxText: box ? box.textContent.trim() : null,
        checked: rows.filter(r => { const cb = r.querySelector('input[type=checkbox]'); return cb && cb.checked; }).map(r => (r.textContent || '').trim().slice(0, 20)) };
    })) });
    await page.screenshot({ path: `${OUT}/fix20-w1scroll-after-jazz.png` });
  }
  log({ ev: 'SCROLL_DONE' });
  await browser.close();
})().catch(e => { console.log(JSON.stringify({ ev: 'SCROLL_EXCEPTION', err: String(e).slice(0, 300) })); process.exit(1); });
