/* FIX20 MAKER baseline probe — staged fix20 (current bytes, R44 door + FIX19
   face/X layers already in source). Fresh identity fix20chk2t3 (fix20chk1 is
   taken by the prior fix20 seat's walk — same collision rule as fix19t3).
   Covers: D-A computed sizes 390+1440, D-C real X tap (1s/3s/5s + 2nd tap),
   D-19-1 face on connect/motto, W-1 favorites 2nd pick panel-state-aware,
   W-5 end screen 751x445 scroll-to-reach, skills cascade Technology->AI,
   walk 26/26, end screen buttons, pricing + Hub R44 taps, I-guide, Vault
   flag, pageerrors WITH stack (W-2 trace). */
const { chromium } = require('/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/node_modules/playwright-core');
const fs = require('fs');
const OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix20-walkthrough/evidence-chk';
const BASE = 'https://official-walkthrough-fix20.nayapower.workers.dev/';
const ALIAS = 'fix20chk2t3';
const NAME = 'Fix Twenty T3';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const LOG = [];
const log = ev => { LOG.push(ev); console.log(JSON.stringify(ev)); fs.writeFileSync(`${OUT}/fix20-verify-log.json`, JSON.stringify(LOG, null, 1)); };

(async () => {
  const browser = await chromium.launch({ executablePath: '/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome', proxy: { server: 'http://127.0.0.1:18080' }, args: ['--no-sandbox', '--ignore-certificate-errors'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push({ msg: String(e).slice(0, 300), stack: (e.stack || '').slice(0, 800) }));
  page.on('console', m => { if (m.type() === 'error') errs.push({ msg: 'console: ' + m.text().slice(0, 200), stack: '' }); });
  const key = () => page.evaluate(() => { const ph = document.querySelector('#bdSingle .bd-phone'); return ph ? ph.getAttribute('data-key') : null; });
  const endVisible = () => page.evaluate(() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; });
  const ballTap = async () => { const r = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-ball'); if (!b || b.offsetParent === null) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }); if (!r) return false; await page.touchscreen.tap(r.x, r.y); return true; };

  // ---------- PHASE A: entrance, settled 390 ----------
  await page.goto(BASE, { waitUntil: 'commit', timeout: 120000 });
  for (let i = 0; i < 14; i++) { await sleep(5000); if (await page.evaluate(() => !!window.bdPhone)) break; }
  // Settled, not just bdPhone: the 47 MB portal streams slowly and the
  // entrance is still unfolding at 'interactive' (early frame shows the
  // Enter label mid-slide, cut by the rim). Wait for complete, like the eye.
  for (let i = 0; i < 24; i++) { await sleep(5000); if (await page.evaluate(() => document.readyState === 'complete')) break; }
  await sleep(8000);
  const ent = await page.evaluate(() => {
    const core = document.querySelector('.portal .core') || document.querySelector('.core');
    const enterBtn = [...document.querySelectorAll('button')].find(b => /enter nayanet/i.test(b.innerText || ''));
    const inp = document.querySelector('#userName') || document.querySelector('.portal input');
    const cs = e => e ? getComputedStyle(e).fontSize : null;
    const cr = core ? core.getBoundingClientRect() : null;
    const er = enterBtn ? enterBtn.getBoundingClientRect() : null;
    return { bdPhone: !!window.bdPhone, readyState: document.readyState,
      core: cr ? { top: Math.round(cr.top), bottom: Math.round(cr.bottom) } : null,
      enter: enterBtn ? { text: (enterBtn.innerText || '').trim(), top: Math.round(er.top), bottom: Math.round(er.bottom), left: Math.round(er.left), right: Math.round(er.right), fontSize: cs(enterBtn), visible: enterBtn.offsetParent !== null } : null,
      clearance: (cr && er) ? Math.round(cr.bottom - er.bottom) : null,
      inputFontSize: inp ? cs(inp) : null, inputId: inp ? inp.id : null };
  });
  log({ ev: 'A_entrance_390', ...ent });
  await page.screenshot({ path: `${OUT}/fix20-entrance-390.png` });

  // ---------- PHASE B: Enter guard + identity ----------
  await page.evaluate(() => { const inp = document.querySelector('#userName') || document.querySelector('.portal input'); if (inp) inp.focus(); });
  await page.keyboard.type(NAME, { delay: 30 });
  await sleep(800);
  log({ ev: 'B_name_typed', saved: await page.evaluate(() => localStorage.getItem('nayanet_smart_name')) });
  const eb = await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => /enter nayanet/i.test(x.innerText || '')); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
  if (eb) await page.touchscreen.tap(eb.x, eb.y);
  await sleep(6000);
  log({ ev: 'B_enter_tap', after: page.url(), navigated: /identity\.html/.test(page.url()), fallthrough: page.url() === BASE });
  await page.screenshot({ path: `${OUT}/fix20-after-enter-390.png` });
  const cert = await page.evaluate(() => { const el = document.querySelector('#certDatetime'); return el ? { certText: el.textContent, nSep: (el.innerHTML.match(/cert-dt-sep/g) || []).length } : { certText: null }; });
  log({ ev: 'B_cert', ...cert });
  const ag = await page.evaluate(() => { const b = document.querySelector('#enterBtn'); return b ? { id: b.id, text: (b.innerText || '').slice(0, 40) } : null; });
  if (ag) {
    const r = await page.evaluate(() => { const b = document.querySelector('#enterBtn'); const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
    await page.touchscreen.tap(r.x, r.y); await sleep(5000);
    const aliasPrompt = await page.evaluate(() => /enter alias/i.test(document.body.innerText));
    log({ ev: 'B_alias_prompt', present: aliasPrompt });
    if (aliasPrompt) {
      await page.evaluate(() => { const i = [...document.querySelectorAll('input')].find(x => x.offsetParent !== null); if (i) i.focus(); });
      await page.keyboard.type(ALIAS, { delay: 30 }); await sleep(600);
      const btn = await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => x.offsetParent !== null && /continue|enter|start/i.test(x.innerText || '')); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
      if (btn) await page.touchscreen.tap(btn.x, btn.y);
      await sleep(6000);
      log({ ev: 'B_after_alias', url: page.url() });
    }
  }

  // ---------- PHASE C: walk ----------
  await page.goto(BASE + '?walk=1&name=' + encodeURIComponent(NAME) + '&alias=' + ALIAS, { waitUntil: 'commit', timeout: 120000 });
  for (let i = 0; i < 14; i++) { await sleep(5000); if (await page.evaluate(() => !!window.bdPhone)) break; }
  log({ ev: 'C_loaded', bdPhone: await page.evaluate(() => !!window.bdPhone), key: await key() });
  const seen = [];
  const done = new Set();
  let guideDone = false;
  for (let it = 0; it < 80; it++) {
    if (await endVisible()) { log({ ev: 'C_walk_end_visible', it }); break; }
    const k = await key();
    if (!k) { log({ ev: 'C_no_phone', it }); break; }
    if (!seen.length || seen[seen.length - 1] !== k) seen.push(k);
    if (k === 'vision' && !guideDone) {
      guideDone = true;
      const g = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-info-btn'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
      if (g) {
        await page.touchscreen.tap(g.x, g.y); await sleep(1500);
        const open = await page.evaluate(() => { const gd = document.querySelector('#bdSingle .bd-guide'); return gd ? { visible: gd.offsetParent !== null, text: (gd.innerText || '').slice(0, 120) } : null; });
        log({ ev: 'C_iguide_open', ...open });
        await page.screenshot({ path: `${OUT}/fix20-i-guide-390.png` });
        const x = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-guide-x'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
        if (x) { await page.touchscreen.tap(x.x, x.y); await sleep(1200); }
        const closed = await page.evaluate(() => { const gd = document.querySelector('#bdSingle .bd-guide'); return gd ? gd.offsetParent === null : null; });
        log({ ev: 'C_iguide_closed', closed });
        await page.screenshot({ path: `${OUT}/fix20-i-guide-closed-390.png` });
      }
    }
    if ((k === 'connect' || k === 'motto') && !done.has('d19_' + k)) {
      done.add('d19_' + k);
      const fs = await page.evaluate(() => { const ph = document.querySelector('#bdSingle .bd-phone'); const face = document.querySelector('#bdSingle .bd-stage-face'); const bg = document.querySelector('#bdSingle .bd-bgpic'); return { key: ph ? ph.getAttribute('data-key') : null, faceInDom: !!face, faceVisible: face ? (getComputedStyle(face).display !== 'none' && face.getBoundingClientRect().width > 0) : false, bgOpacity: bg ? getComputedStyle(bg).opacity : null }; });
      log({ ev: 'C_D19_1_' + k, ...fs });
    }
    if (k === 'live' && !done.has('live')) {
      done.add('live');
      await page.evaluate(() => { const s = [...document.querySelectorAll('#bdSingle select')].find(x => [...x.options].some(o => o.text === 'Canada')); if (s) { s.value = [...s.options].find(o => o.text === 'Canada').value; s.dispatchEvent(new Event('change', { bubbles: true })); } });
      await sleep(2500);
      const pc = await page.evaluate(() => {
        const out = {};
        const pick = (idx, txt) => { const sels = [...document.querySelectorAll('#bdSingle select')]; const s = sels[idx]; if (!s) return 'no-select-' + idx; const o = [...s.options].find(o => o.text === txt); if (!o) return 'no-opt:' + [...s.options].map(o => o.text).join('|'); s.value = o.value; s.dispatchEvent(new Event('change', { bubbles: true })); return 'picked:' + o.text; };
        out.province = pick(1, 'Ontario'); out.city = pick(2, 'Toronto');
        return out;
      });
      log({ ev: 'C_live_prov_city', ...pc });
    }
    // W-1: favorites, panel-state-aware driver
    if (k === 'favorites' && !done.has('fav')) {
      done.add('fav');
      await sleep(1500);
      const openPanel = async () => {
        const st = await page.evaluate(() => { const p = document.querySelector('#bdSingle .bd-multisel-panel'); return p ? p.hidden : null; });
        if (st === true) {
          const bx = await page.evaluate(() => { const b = document.querySelector('#bdSingle .bd-multisel-box'); if (!b) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
          if (bx) { await page.touchscreen.tap(bx.x, bx.y); await sleep(900); }
        }
        return await page.evaluate(() => { const p = document.querySelector('#bdSingle .bd-multisel-panel'); return p ? !p.hidden : null; });
      };
      const pickOne = async (lab) => {
        // Scroll-aware pick (W-1 finding): a row below the panel's visible
        // window is covered by stage/foot, so a direct tap closes the panel
        // instead of picking. A citizen scrolls the panel first — so does
        // this driver: scrollIntoView, re-measure, confirm the row is the
        // top element, then tap.
        const scrolled = await page.evaluate(l => {
          const rows = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')];
          const row = rows.find(r => (r.textContent || '').trim().startsWith(l));
          if (!row) return null;
          row.scrollIntoView({ block: 'center' });
          return true;
        }, lab);
        if (!scrolled) return { lab, found: false };
        await sleep(600);
        const el = await page.evaluate(l => {
          const rows = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')];
          const row = rows.find(r => (r.textContent || '').trim().startsWith(l));
          if (!row) return null;
          const cb = row.querySelector('input[type=checkbox]');
          const t = cb || row;
          const r = t.getBoundingClientRect();
          const topEl = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
          return { x: r.x + r.width / 2, y: r.y + r.height / 2, wasChecked: cb ? cb.checked : null, panelOpen: !document.querySelector('#bdSingle .bd-multisel-panel').hidden, topIsRow: topEl === t || row.contains(topEl), topEl: topEl ? topEl.tagName + '.' + String(topEl.className).slice(0, 30) : null };
        }, lab);
        if (!el) return { lab, found: false };
        await page.touchscreen.tap(el.x, el.y); await sleep(700);
        const after = await page.evaluate(l => {
          const rows = [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')];
          const row = rows.find(r => (r.textContent || '').trim().startsWith(l));
          const cb = row ? row.querySelector('input[type=checkbox]') : null;
          const box = document.querySelector('#bdSingle .bd-multisel-box');
          return { checked: cb ? cb.checked : null, panelOpen: !document.querySelector('#bdSingle .bd-multisel-panel').hidden, boxText: box ? box.textContent.trim().slice(0, 120) : null };
        }, lab);
        return { lab, tapAt: { x: Math.round(el.x), y: Math.round(el.y) }, wasChecked: el.wasChecked, panelWasOpen: el.panelOpen, ...after };
      };
      log({ ev: 'W1_panel_before', open: await openPanel() });
      log({ ev: 'W1_pick1', ...(await pickOne('Rock')) });
      log({ ev: 'W1_panel_between', open: await openPanel() });
      log({ ev: 'W1_pick2', ...(await pickOne('Jazz')) });
      const box = await page.evaluate(() => { const ms = document.querySelector('#bdSingle .bd-multisel-box'); return ms ? ms.textContent.trim().slice(0, 120) : null; });
      log({ ev: 'W1_box_after', box });
      await page.screenshot({ path: `${OUT}/fix20-favorites-390.png` });
    }
    // Skills cascade: Industry Technology -> Skills AI
    if (k === 'skills' && !done.has('skills')) {
      done.add('skills');
      await sleep(1500);
      const cas = await page.evaluate(async () => {
        const sels = [...document.querySelectorAll('#bdSingle select')].filter(s => s.offsetParent !== null);
        const out = { nSelects: sels.length, opts0: sels[0] ? [...sels[0].options].map(o => o.text).slice(0, 12) : [] };
        if (sels[0]) { const o = [...sels[0].options].find(x => x.text === 'Technology'); if (o) { sels[0].value = o.value; sels[0].dispatchEvent(new Event('change', { bubbles: true })); out.indPicked = 'Technology'; } }
        return out;
      });
      await sleep(2500);
      const cas2 = await page.evaluate(() => {
        const sels = [...document.querySelectorAll('#bdSingle select')].filter(s => s.offsetParent !== null);
        const out = { nSelects: sels.length, opts1: sels[1] ? [...sels[1].options].map(o => o.text).slice(0, 14) : [] };
        if (sels[1]) { const o = [...sels[1].options].find(x => x.text === 'AI'); if (o) { sels[1].value = o.value; sels[1].dispatchEvent(new Event('change', { bubbles: true })); out.skillPicked = 'AI'; } }
        return out;
      });
      log({ ev: 'C_skills_cascade', ...cas, ...cas2 });
    }
    // D-C: motto X real tap
    if (k === 'motto' && !done.has('d19x')) {
      done.add('d19x');
      let revealed = false;
      for (let i = 0; i < 10; i++) { await sleep(1000); revealed = await page.evaluate(() => !!document.querySelector('#bdSingle .bd-phone.bd-revealed')); if (revealed) break; }
      log({ ev: 'C_D19_2_reveal', revealed });
      await page.screenshot({ path: `${OUT}/fix20-motto-revealed-390.png` });
      if (revealed) {
        const topEl = await page.evaluate(() => { const x = document.querySelector('#bdSingle .bd-reveal-x'); if (!x) return null; const r = x.getBoundingClientRect(); const el = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return { rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }, top: el ? (el.tagName + '.' + String(el.className).slice(0, 50)) : null, topIsX: el === x }; });
        log({ ev: 'C_D19_2_before_tap', ...topEl });
        const xr = await page.evaluate(() => { const x = document.querySelector('#bdSingle .bd-reveal-x'); if (!x) return null; const r = x.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
        if (xr) await page.touchscreen.tap(xr.x, xr.y);
        for (const t of [1000, 3000, 5000]) {
          await sleep(t === 1000 ? 1000 : 2000);
          const after = await page.evaluate(() => { const ph = document.querySelector('#bdSingle .bd-phone'); const rev = document.querySelector('#bdSingle .bd-reveal'); return { atMs: null, revealed: ph ? ph.classList.contains('bd-revealed') : null, revealDisplay: rev ? getComputedStyle(rev).display : null }; });
          log({ ev: 'C_D19_2_after_tap_' + t + 'ms', ...after });
        }
        const still = await page.evaluate(() => !!document.querySelector('#bdSingle .bd-phone.bd-revealed'));
        if (still) {
          const xr2 = await page.evaluate(() => { const x = document.querySelector('#bdSingle .bd-reveal-x'); if (!x) return null; const r = x.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
          if (xr2) { await page.touchscreen.tap(xr2.x, xr2.y); await sleep(3000); }
          log({ ev: 'C_D19_2_second_tap', ...(await page.evaluate(() => { const ph = document.querySelector('#bdSingle .bd-phone'); const rev = document.querySelector('#bdSingle .bd-reveal'); return { revealed: ph ? ph.classList.contains('bd-revealed') : null, revealDisplay: rev ? getComputedStyle(rev).display : null }; })) });
        }
        await page.screenshot({ path: `${OUT}/fix20-after-X-390.png` });
      }
    }
    // fill_step
    const filled = await page.evaluate(kk => {
      const out = [];
      const txt = 'Fix Twenty T3 ' + kk + ' answer';
      [...document.querySelectorAll('#bdSingle select')].filter(s => s.offsetParent !== null).forEach((s, i) => { if (s.selectedIndex === 0 && s.options[1]) { s.value = s.options[1].value; s.dispatchEvent(new Event('change', { bubbles: true })); out.push('sel#' + i); } });
      [...document.querySelectorAll('#bdSingle input[type="text"], #bdSingle textarea')].filter(e => e.offsetParent !== null && !e.value).forEach(e => {
        const proto = Object.getPrototypeOf(e);
        const desc = Object.getOwnPropertyDescriptor(proto, 'value') || Object.getOwnPropertyDescriptor(Object.getPrototypeOf(proto), 'value');
        if (desc && desc.set) desc.set.call(e, txt); else e.value = txt;
        e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true }));
        out.push('text:' + (e.placeholder || e.tagName));
      });
      return out;
    }, k);
    if (filled.length) log({ ev: 'C_filled', k, filled });
    await sleep(1200);
    const tapped = await ballTap();
    if (!tapped) log({ ev: 'C_no_ball', k, it });
    if (k === 'nayanet2') {
      for (let i = 0; i < 20; i++) { await sleep(500); if (await endVisible()) break; }
      const fin = await page.evaluate(() => { const t = document.body.innerText; return { hasFinishing: t.includes('Finishing your world'), hasHired: t.includes("you're hired") || t.includes('Congratulations'), endVisible: (() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; })() }; });
      log({ ev: 'C_final_tap', ...fin });
    }
    await sleep(1200);
  }
  log({ ev: 'C_walk_done', questions_seen: seen, n: seen.length });
  const ans = await page.evaluate((alias) => { const ks = Object.keys(localStorage).filter(x => x.includes(alias)); return ks.map(x => ({ k: x, v: (localStorage.getItem(x) || '').slice(0, 3000) })); }, ALIAS);
  log({ ev: 'C_saved_answers', entries: ans });
  const vaultFlag = await page.evaluate(() => window.__vaultSave || null);
  log({ ev: 'C_vault_flag', vaultFlag });
  // end screen 390
  const end = await page.evaluate(() => {
    const endPh = document.getElementById('bdEndPhone');
    const all = [...document.querySelectorAll('#bdEndPhone button')].map(b => ({ t: (b.textContent || '').trim().slice(0, 40), vis: b.offsetParent !== null, hidden: b.hidden }));
    return { endVisible: endPh ? !endPh.hidden : false, buttons: all, visibleLabelled: all.filter(b => b.vis && b.t.length > 0).map(b => b.t) };
  });
  log({ ev: 'D_end_390', ...end });
  await page.screenshot({ path: `${OUT}/fix20-end-390.png` });
  // W-5: 751x445 scroll-to-reach
  await page.setViewportSize({ width: 751, height: 445 }); await sleep(2500);
  const w5a = await page.evaluate(() => {
    const btns = [...document.querySelectorAll('#bdEndPhone button')].filter(b => (b.textContent || '').trim().length > 0 && b.offsetParent !== null);
    return { scrollY: Math.round(window.scrollY), scrollH: document.documentElement.scrollHeight, innerH: window.innerHeight,
      btns: btns.map(b => { const r = b.getBoundingClientRect(); return { t: (b.textContent || '').trim().slice(0, 30), top: Math.round(r.top), bottom: Math.round(r.bottom), inView: r.top >= 0 && r.bottom <= window.innerHeight }; }) };
  });
  log({ ev: 'W5_end_751_before_scroll', ...w5a });
  await page.screenshot({ path: `${OUT}/fix20-end-751.png` });
  const w5b = await page.evaluate(() => {
    const b = [...document.querySelectorAll('#bdEndPhone button')].find(x => /see my world/i.test(x.innerText || ''));
    if (b) b.scrollIntoView({ block: 'center' });
    return !!b;
  });
  await sleep(1500);
  const w5c = await page.evaluate(() => {
    const btns = [...document.querySelectorAll('#bdEndPhone button')].filter(b => (b.textContent || '').trim().length > 0 && b.offsetParent !== null);
    return { scrollY: Math.round(window.scrollY),
      btns: btns.map(b => { const r = b.getBoundingClientRect(); return { t: (b.textContent || '').trim().slice(0, 30), top: Math.round(r.top), bottom: Math.round(r.bottom), inView: r.top >= 0 && r.bottom <= window.innerHeight }; }) };
  });
  log({ ev: 'W5_end_751_after_scroll', scrolled: w5b, ...w5c });
  await page.screenshot({ path: `${OUT}/fix20-end-751-scrolled.png` });
  await page.setViewportSize({ width: 1440, height: 900 }); await sleep(2500);
  log({ ev: 'D_end_1440', ...(await page.evaluate(() => ({ visibleLabelled: [...document.querySelectorAll('#bdEndPhone button')].filter(b => (b.textContent || '').trim().length > 0 && b.offsetParent !== null).map(b => (b.textContent || '').trim().slice(0, 40)) }))) });
  await page.screenshot({ path: `${OUT}/fix20-end-1440.png` });
  await page.setViewportSize({ width: 390, height: 844 }); await sleep(1500);
  const priceBtn = await page.evaluate(() => { const b = document.getElementById('fpWalkPricing') || [...document.querySelectorAll('#bdEndPhone button')].find(x => /choose plan|pricing/i.test(x.innerText || '')); if (!b || b.offsetParent === null) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, t: (b.innerText || '').slice(0, 40) }; });
  if (priceBtn) { await page.touchscreen.tap(priceBtn.x, priceBtn.y); await sleep(4000); log({ ev: 'D_pricing_tapped', btn: priceBtn.t, url: page.url() }); await page.screenshot({ path: `${OUT}/fix20-pricing-390.png` }); await page.goBack().catch(() => {}); await sleep(3000); }
  else log({ ev: 'D_pricing_no_button' });
  const hubBtn = await page.evaluate(() => { const b = document.getElementById('fpWalkWorld') || [...document.querySelectorAll('#bdEndPhone button')].find(x => /see my world/i.test(x.innerText || '')); if (!b || b.offsetParent === null) return null; const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, t: (b.innerText || '').slice(0, 40) }; });
  if (hubBtn) { await page.touchscreen.tap(hubBtn.x, hubBtn.y); await sleep(5000); log({ ev: 'D_hub_tapped', btn: hubBtn.t, url: page.url() }); await page.screenshot({ path: `${OUT}/fix20-hub-390.png` });
    const hubAbout = await page.evaluate(() => { const t = document.body.innerText; return { len: t.length, hasAbout: /About/i.test(t), hasName: /Fix Twenty/i.test(t), head: t.slice(0, 300) }; });
    log({ ev: 'D_hub_about', ...hubAbout });
  } else log({ ev: 'D_hub_no_button' });
  log({ ev: 'PROBE_DONE', pageerrors: errs.slice(0, 12) });

  // ---------- PHASE E: desktop 1440 entrance ----------
  const ctx2 = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  const p2 = await ctx2.newPage();
  p2.on('pageerror', e => errs.push({ msg: 'desk: ' + String(e).slice(0, 200), stack: (e.stack || '').slice(0, 500) }));
  await p2.goto(BASE, { waitUntil: 'commit', timeout: 120000 });
  for (let i = 0; i < 14; i++) { await sleep(5000); if (await p2.evaluate(() => !!window.bdPhone)) break; }
  for (let i = 0; i < 24; i++) { await sleep(5000); if (await p2.evaluate(() => document.readyState === 'complete')) break; }
  await sleep(8000);
  const ent1440 = await p2.evaluate(() => {
    const core = document.querySelector('.portal .core') || document.querySelector('.core');
    const enterBtn = [...document.querySelectorAll('button')].find(b => /enter nayanet/i.test(b.innerText || ''));
    const inp = document.querySelector('#userName') || document.querySelector('.portal input');
    const cs = e => e ? getComputedStyle(e).fontSize : null;
    const cr = core ? core.getBoundingClientRect() : null;
    const er = enterBtn ? enterBtn.getBoundingClientRect() : null;
    return { enterFontSize: enterBtn ? cs(enterBtn) : null, inputFontSize: inp ? cs(inp) : null,
      enterText: enterBtn ? (enterBtn.innerText || '').trim() : null,
      clearance: (cr && er) ? Math.round(cr.bottom - er.bottom) : null };
  });
  log({ ev: 'E_entrance_1440', ...ent1440 });
  await p2.screenshot({ path: `${OUT}/fix20-entrance-1440.png` });
  log({ ev: 'PROBE_ALL_DONE', pageerrorsTotal: errs.length, pageerrors: errs.slice(0, 12) });
  await browser.close();
})().catch(e => { console.log(JSON.stringify({ ev: 'PROBE_EXCEPTION', err: String(e).slice(0, 300) })); process.exit(1); });
