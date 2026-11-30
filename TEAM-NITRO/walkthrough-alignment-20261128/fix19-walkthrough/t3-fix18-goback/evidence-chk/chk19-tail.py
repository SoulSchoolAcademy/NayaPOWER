"""FIX19-T3 MAKER probe TAIL-ONLY re-run (B->E; S+A already proven) — fresh identities fix19chk1t3 (full walk) / fix19chk1t3 (skip) / fix19chk1t3 (I-guide).
Adapted from the fix17 maker probe (chk18-probe.py). Runs on the fix18-walk
staged bytes (entrance nudge 0px + certDatetime spacing). Fixes the fix17
probe bugs: skills-log None guard, I-guide X via .bd-guide-x, city pick
with a wait after province. Same-context throughout (hired state is
same-browser): walk -> end screen -> Hub door -> About -> pricing ->
identity cert, then I-guide open+close in its own fresh context.
S: skip-block test (fresh ctx, ?walk=1, early Enter taps).
A: entrance (main N 120x120, circle N upright, name restore).
B: full 26-Q walk with distinct per-key answers, music dropdown by real taps,
   province/city + skills driven by hand, Q15 promise input+reveal measured,
   10-star span + zoom crop, I-guide 48x48, unique, final-tap timing.
C: end screen (exactly two buttons), reload hired, Hub About (real tap,
   all 18 answers searched), pricing.
D: identity certified state at 750px after the walk.
E: I-guide in its own fresh context, close via the X.
"""
import asyncio, json, time
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix19t3.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/t3-fix18-goback/evidence-chk"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)
    try:
        with open(f"{OUT}/chk19-tail-log.json", "w") as f: json.dump(LOG, f, indent=1)
    except Exception: pass

STEP_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
  const vis = e => !!e && e.offsetParent !== null;
  const ph = document.querySelector('#bdSingle .bd-phone');
  const card = ph ? ph.querySelector('.bd-card') : null;
  const infoEl = ph ? ph.querySelector('.bd-info-text') : null;
  const ta = ph ? ph.querySelector('.bd-answer') : null;
  const rev = ph ? ph.querySelector('.bd-reveal-card') : null;
  const revEx = ph ? ph.querySelector('.bd-reveal-ex') : null;
  const face = ph ? ph.querySelector('.bd-stage-face') : null;
  const ibtn = document.querySelector('#bdSingle .bd-info-btn, #bdSingle [class*=info-btn]');
  const iorb = ibtn ? ibtn.querySelector('.orb') : null;
  const ball = document.querySelector('#bdSingle .bd-ball');
  const ms = ph ? ph.querySelector('.bd-multisel') : null;
  let music = null;
  if (ms) {
    const rows = [...ms.querySelectorAll('.bd-check span')].map(sp => { const c = getComputedStyle(sp); const inp = sp.parentElement.querySelector('input'); return {label: sp.textContent.trim(), radius: c.borderRadius, w: Math.round(sp.getBoundingClientRect().width), bg: c.backgroundColor, border: c.borderColor, fontSize: c.fontSize, boxShadow: (c.boxShadow||'').slice(0,120), checked: inp ? inp.checked : null}; });
    const panel = ms.querySelector('.bd-multisel-panel');
    music = {boxText: (ms.querySelector('.bd-multisel-box')||{}).textContent || null, panelHidden: panel ? panel.hidden : null, nRows: rows.length, pillRows: rows.filter(x => x.radius === '999px').length, rows: rows};
  }
  const tenSpans = ph ? [...ph.querySelectorAll('.bd-ten')].map(s => { const c = getComputedStyle(s); const b = s.getBoundingClientRect(); return {text: s.textContent, font: c.fontFamily.slice(0,40), weight: c.fontWeight, size: c.fontSize, rect: r(s)}; }) : [];
  return {
    key: ph ? ph.getAttribute('data-key') : null,
    step: ph ? ph.getAttribute('data-step') : null,
    revealed: ph ? ph.classList.contains('bd-revealed') : false,
    phaseInput: ph ? ph.classList.contains('bd-phase-input') : false,
    face: face ? {rect: r(face), visible: vis(face), complete: face.complete, natW: face.naturalWidth, src: (face.getAttribute('src')||'').split('/').pop()} : null,
    card: card ? {rect: r(card), scrollH: card.scrollHeight, clientH: card.clientHeight, scrollable: card.scrollHeight > card.clientHeight + 1} : null,
    infoText: infoEl && vis(infoEl) ? {rect: r(infoEl), bottom: Math.round(infoEl.getBoundingClientRect().bottom), tail: (infoEl.textContent||'').slice(-90), htmlHasTenSpan: infoEl.innerHTML.includes('bd-ten')} : null,
    infoWholeInCard: !!(card && infoEl && vis(infoEl) && infoEl.getBoundingClientRect().bottom <= card.getBoundingClientRect().bottom - 1),
    ta: ta ? {visible: vis(ta), rect: vis(ta) ? r(ta) : null, placeholder: ta.getAttribute('placeholder')} : null,
    taWholeInCard: !!(card && ta && vis(ta) && ta.getBoundingClientRect().bottom <= card.getBoundingClientRect().bottom - 1),
    reveal: rev && ph.classList.contains('bd-revealed') ? {rect: r(rev), scrollH: rev.scrollHeight, clientH: rev.clientHeight, scrollable: rev.scrollHeight > rev.clientHeight + 1, exTail: revEx ? (revEx.textContent||'').slice(-120) : null, exHead: revEx ? (revEx.textContent||'').slice(0,120) : null} : null,
    revealExWholeInCard: !!(card && revEx && ph.classList.contains('bd-revealed') && revEx.getBoundingClientRect().bottom <= card.getBoundingClientRect().bottom - 1),
    clocks: [...document.querySelectorAll('#bdSingle .bd-clock')].map(c => c.textContent),
    iBtn: ibtn ? {rect: r(ibtn), centreX: Math.round(ibtn.getBoundingClientRect().left + ibtn.getBoundingClientRect().width/2), text: (ibtn.textContent||'').trim().slice(0,20)} : null,
    iOrb: iorb ? {rect: r(iorb), glyph: (iorb.textContent||'').trim().slice(0,10)} : null,
    ball: ball ? r(ball) : null,
    arrowsInDom: document.querySelectorAll('[id*=arrow i], [class*=arrow i]').length,
    mics: ph ? ph.querySelectorAll('.bd-micbtn').length : null,
    music,
    tenSpans,
    endVisible: (() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; })(),
    selects: ph ? [...ph.querySelectorAll('select')].map(s => ({name: s.name || s.id || '', value: s.value, nOpts: s.options.length, opts: [...s.options].map(o=>o.text).slice(0,12)})) : [],
    inputs: ph ? [...ph.querySelectorAll('input[type=text], textarea')].map(i => ({ph: i.getAttribute('placeholder'), val: i.value.slice(0,40)})) : [],
    fieldsOnSlide: ph ? ph.querySelectorAll('input, select, textarea').length : null,
  };
}"""

END_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
  const vis = e => !!e && e.offsetParent !== null;
  const endPh = document.getElementById('bdEndPhone');
  const stage = endPh ? endPh.querySelector('.bd-stage-end') : null;
  const foot = endPh ? endPh.querySelector('.bd-foot') : null;
  const affil = document.querySelector('.fp-walk-affil');
  const world = document.getElementById('fpWalkWorld');
  const pricing = document.getElementById('fpWalkPricing');
  const face = document.getElementById('fpWalkEndPic');
  const fail = document.getElementById('fpWalkFailLine');
  const ball = endPh ? endPh.querySelector('.bd-ball, .fp-ball, [class*=ball]') : null;
  const labelled = [...document.querySelectorAll('#bdEndPhone button')].filter(b => (b.textContent||'').trim().length > 0).map(b => { const c = getComputedStyle(b); return {text: b.textContent.trim().slice(0,40), rect: r(b), bg: c.backgroundColor, boxShadow: (c.boxShadow||'').slice(0,140), borderTop: c.borderTopColor}; });
  return {
    endVisible: endPh ? !endPh.hidden : false,
    failHidden: fail ? fail.hidden : null,
    endFace: face ? {rect: r(face), src: (face.getAttribute('src')||'').split('/').pop()} : null,
    stage: stage ? {rect: r(stage), scrollH: stage.scrollHeight, clientH: stage.clientHeight} : null,
    footTop: foot ? Math.round(foot.getBoundingClientRect().top) : null,
    affil: affil ? {rect: r(affil), text: (affil.textContent||'').slice(0,140), wholeAboveFoot: !!(foot && affil.getBoundingClientRect().bottom <= foot.getBoundingClientRect().top - 1)} : null,
    world: world ? {rect: r(world), visible: vis(world)} : null,
    pricing: pricing ? {rect: r(pricing), visible: vis(pricing)} : null,
    labelledButtons: labelled,
    ball: ball ? r(ball) : null,
    docScrollH: document.documentElement.scrollHeight,
    viewport: {w: window.innerWidth, h: window.innerHeight},
    url: location.href,
  };
}"""

ENT_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
  const core = document.querySelector('.core');
  const btn = document.querySelector('#entryForm .enter');
  const n = document.getElementById('userName');
  const mainN = document.querySelector('.fp-main-n img');
  const circ = document.getElementById('fpCircleNImg');
  const nbOrbs = [...document.querySelectorAll('.orb.nb-official')].length;
  const nbOrbsAll = [...document.querySelectorAll('#bdSingle .orb.nb-official, .fp-circle-n .orb.nb-official')].length;
  const circAnim = circ ? getComputedStyle(circ).animationName + ' / ' + getComputedStyle(circ).animationDuration : null;
  const circNat = circ ? {natW: circ.naturalWidth, natH: circ.naturalHeight, complete: circ.complete} : null;
  const circSrc = circ ? (circ.getAttribute('src')||'').slice(0,30) : null;
  return { core: core ? r(core) : null, enterBtn: btn ? r(btn) : null,
    enterWholeInCore: !!(core && btn && btn.getBoundingClientRect().bottom <= core.getBoundingClientRect().bottom - 1),
    enterClearancePx: (core && btn) ? Math.round(core.getBoundingClientRect().bottom - btn.getBoundingClientRect().bottom) : null,
    enterText: btn ? btn.textContent.trim() : null,
    enterDisabled: btn ? btn.disabled : null,
    nameVal: n ? n.value : null,
    mainN: mainN ? r(mainN) : null,
    mainNSrc: mainN ? (mainN.getAttribute('src')||'').slice(0,80) : null,
    mainNCentreX: mainN ? Math.round(mainN.getBoundingClientRect().left + mainN.getBoundingClientRect().width/2) : null,
    circAnim, circNat, circSrc, nbOrbs, nbOrbsAll,
    readyState: document.readyState };
}"""

async def goto_retry(page, url, tag):
    for a in range(4):
        try:
            resp = await page.goto(url, wait_until="commit", timeout=300000)
            if resp and resp.status == 200: return 200
        except Exception as e:
            log(ev="goto_retry", tag=tag, attempt=a, err=str(e)[:120])
        await page.wait_for_timeout(5000)
    return None

async def shot(pg, path):
    try:
        await pg.screenshot(path=path, timeout=20000, animations="disabled"); return True
    except Exception as e:
        log(ev="shot_ERR", path=path.split('/')[-1], err=str(e)[:120]); return False

async def fill_step(page, key):
    done = []
    txt = f"Chk19 {key} answer"
    try:
        sels = page.locator('#bdSingle select:visible')
        for i in range(await sels.count()):
            try:
                await sels.nth(i).select_option(index=1, timeout=3000); done.append(f"sel#{i}")
            except Exception as e: done.append(f"sel#{i} ERR {str(e)[:50]}")
    except Exception: pass
    try:
        ins = page.locator('#bdSingle input[type="text"]:visible, #bdSingle textarea:visible')
        for i in range(await ins.count()):
            try:
                await ins.nth(i).fill(txt, timeout=3000); done.append(f"text#{i}={txt}")
            except Exception as e: done.append(f"text#{i} ERR {str(e)[:50]}")
    except Exception: pass
    try:
        chips = page.locator('#bdSingle .bd-check input[type=checkbox]')
        n = await chips.count()
        if n:
            await chips.first.check(timeout=3000, force=True); done.append("chip checked")
    except Exception as e: done.append(f"chip ERR {str(e)[:50]}")
    return done

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ---------- B: full walk ----------
        ctx2 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx2.new_page()
        errs2, net2 = [], []
        pg.on("pageerror", lambda e: errs2.append(str(e)[:200]))
        pg.on("response", lambda r: net2.append(f"RESP {r.status} {r.url[:140]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url or "hub_smart_notes" in r.url) else None)
        # ---------- A19: entrance on fix19 bytes (nudge + ENTER GUARD) ----------
        await goto_retry(pg, BASE, "entrance")
        try:
            await pg.wait_for_load_state("load", timeout=120000)
        except Exception as e:
            log(ev="A19_load_timeout", err=str(e)[:120])
        await pg.wait_for_timeout(5000)
        geo = await pg.evaluate("""() => {
          const r = s => { const el = document.querySelector(s); if (!el) return null;
            const b = el.getBoundingClientRect();
            return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), w: Math.round(b.width), h: Math.round(b.height)}; };
          const core = document.querySelector('.portal .core'); const btn = document.querySelector('#entryForm .enter');
          const cb = core ? core.getBoundingClientRect() : null;
          const bb = btn ? btn.getBoundingClientRect() : null;
          const cx = cb ? (cb.left + cb.right) / 2 : 0, cy = cb ? (cb.top + cb.bottom) / 2 : 0, rad = cb ? cb.width / 2 : 0;
          const chord = y => { const dy = Math.abs(y - cy); return dy >= rad ? 0 : Math.round(Math.sqrt(rad * rad - dy * dy)); };
          const grid = [];
          if (bb) { const xs = [bb.left + 4, bb.left + bb.width / 2, bb.right - 4]; const ys = [bb.top + 4, bb.top + bb.height / 2, bb.bottom - 4];
            for (const y of ys) for (const x of xs) { const el = document.elementFromPoint(x, y);
              grid.push({x: Math.round(x), y: Math.round(y), top: el ? (el.tagName + '.' + String(el.className && el.className.baseVal === undefined ? el.className : '').split(' ')[0]) : null}); } }
          return {core: r('.portal .core'), n: r('.fp-main-n'), input: r('#userName'), enter: r('#entryForm .enter'),
            clearance: (cb && bb) ? Math.round(cb.bottom - bb.bottom) : null,
            chordAtEnterMid: bb ? chord(bb.top + bb.height / 2) : null, grid,
            guardInDom: document.documentElement.innerHTML.includes('FIX19 ENTER GUARD'),
            nudgeInDom: document.documentElement.innerHTML.includes('FIX19 NUDGE'),
            readyState: document.readyState};
        }""")
        log(ev="A19_entrance_settled", **geo)
        await shot(pg, f"{OUT}/chk19-entrance-390.png")
        try:
            await pg.locator('#userName').click(timeout=10000)
            await pg.keyboard.type("Fix Nineteen", delay=40)
        except Exception as e:
            log(ev="A19_type_ERR", err=str(e)[:150])
        navigated, taps, fallthrough = False, 0, False
        for attempt in range(3):
            try:
                await pg.locator('#entryForm .enter').click(timeout=10000)
                taps += 1
            except Exception as e:
                log(ev="A19_tap_ERR", attempt=attempt, err=str(e)[:150]); break
            for _ in range(10):
                await pg.wait_for_timeout(1000)
                if "identity.html" in pg.url:
                    navigated = True; break
            if navigated: break
            u = pg.url
            if ("?" in u and "walk" not in u and "identity" not in u):
                fallthrough = True
        log(ev="A19_enter_tap", navigated=navigated, taps=taps, fallthrough=fallthrough, url=pg.url[:160],
            saved=await pg.evaluate("() => { try { return localStorage.getItem('nayanet_smart_name'); } catch(e){ return 'ERR:'+e; } }"))
        # continue to the walk in the SAME context via the proven ?walk=1 entry
        await goto_retry(pg, BASE + "?walk=1&name=Fix%20Nineteen&alias=fix19chk1t3", "walk-fresh")
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
        except Exception:
            log(ev="B_phone_NEVER_RENDERED", errors=errs2[:10])
            with open(f"{OUT}/chk19-tail-log.json", "w") as f: json.dump(LOG, f, indent=1)
            print("PROBE DONE (no phone)"); return
        seen, faces, measured = [], [], set()
        for it in range(80):
            s = await pg.evaluate(STEP_JS)
            if s["endVisible"]:
                log(ev="B_walk_end_visible", it=it); break
            key = s.get("key")
            if key and (not seen or seen[-1] != key): seen.append(key)
            if s.get("face") and s["face"].get("src"):
                faces.append((key, s["face"]["src"], s["face"]["complete"], s["face"]["natW"]))
            if key in ("vision", "goal", "nayanet2") and s.get("phaseInput") and key not in measured:
                measured.add(key)
                log(ev="B_example_input", it=it, **s)
                await shot(pg, f"{OUT}/chk19-step-{key}-390.png")
            if key in ("vision", "goal", "nayanet2") and s.get("revealed") and (key+"_rev") not in measured:
                measured.add(key+"_rev")
                log(ev="B_example_reveal", it=it, **s)
            if key == "promise" and s.get("phaseInput") and "promise_in" not in measured:
                measured.add("promise_in")
                log(ev="B_promise_input", it=it, **s)
                await shot(pg, f"{OUT}/chk19-step-promise-390.png")
                # 10-star zoom: element screenshot of the info text (2x DSF = 2x pixels)
                try:
                    el = pg.locator('#bdSingle .bd-info-text').first
                    await el.screenshot(path=f"{OUT}/chk19-promise-10star-crop.png", timeout=15000)
                    log(ev="B_promise_10star_crop", saved=True)
                except Exception as e:
                    log(ev="B_promise_10star_crop_ERR", err=str(e)[:150])
            if key == "promise" and s.get("revealed") and "promise_rev" not in measured:
                measured.add("promise_rev")
                log(ev="B_promise_reveal", it=it, **s)
                try:
                    el = pg.locator('#bdSingle .bd-reveal-ex').first
                    await el.screenshot(path=f"{OUT}/chk19-promise-reveal-10star-crop.png", timeout=15000)
                except Exception as e:
                    log(ev="B_promise_reveal_crop_ERR", err=str(e)[:150])
            if key == "unique" and "unique_seen" not in measured:
                measured.add("unique_seen")
                log(ev="B_unique_seen", it=it, **s)
            if key == "connect" and s.get("revealed") and "connect_match" not in measured:
                measured.add("connect_match")
                ex = await pg.evaluate("() => { const e=document.querySelector('#bdSingle .bd-reveal-ex'); const c=document.querySelector('#bdSingle .bd-match-connect'); return {exText: e ? e.textContent : null, conn: c ? c.textContent.trim() : null}; }")
                log(ev="B_connect_match", it=it, **ex)
            if key == "favorites" and "music14" not in measured:
                measured.add("music14")
                log(ev="B_music_closed", it=it, **s)
                await shot(pg, f"{OUT}/chk19-music-closed-390.png")
                try:
                    bx = await pg.evaluate("() => { const b=document.querySelector('#bdSingle .bd-multisel-box'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
                    if bx: await pg.mouse.click(bx["x"], bx["y"])
                    await pg.wait_for_timeout(1200)
                    m1 = await pg.evaluate(STEP_JS)
                    log(ev="B_music_open", it=it, **m1)
                    await shot(pg, f"{OUT}/chk19-music-open-390.png")
                    for label in ("Rock", "Jazz"):
                        el = pg.locator('#bdSingle .bd-multisel-panel .bd-check span', has_text=label).first
                        await el.click(timeout=5000)
                        await pg.wait_for_timeout(600)
                    flt = pg.locator('#bdSingle .bd-multisel-filter').first
                    await flt.fill("jaz")
                    await pg.wait_for_timeout(800)
                    vis = await pg.evaluate("() => [...document.querySelectorAll('#bdSingle .bd-multisel-panel .bd-check')].filter(l => l.style.display !== 'none').map(l => l.textContent.trim())")
                    log(ev="B_music_filter_jaz", visible=vis)
                    await flt.fill("")
                    other = pg.locator('#bdSingle input[data-fid="music-other"]').first
                    await other.fill("Klezmer")
                    await pg.wait_for_timeout(800)
                    m3 = await pg.evaluate(STEP_JS)
                    log(ev="B_music_picked", it=it, **m3)
                    await shot(pg, f"{OUT}/chk19-music-picked-390.png")
                except Exception as e:
                    log(ev="B_music_ERR", err=str(e)[:200])
            if key == "live" and "live_driven" not in measured:
                measured.add("live_driven")
                try:
                    drv = await pg.evaluate("""() => {
                      const out = [];
                      const sels = [...document.querySelectorAll('#bdSingle select')];
                      for (const s of sels) { out.push({name: s.name||s.id, opts: [...s.options].map(o=>o.text)}); }
                      return out; }""")
                    log(ev="B_live_selects", selects=drv)
                    res = await pg.evaluate("""() => {
                      const out = {};
                      const pick = (re, txt) => { const s=[...document.querySelectorAll('#bdSingle select')].find(x => (x.name||x.id||'').match(re) || [...x.options].some(o=>o.text===txt)); if(!s) return 'no-select'; const o=[...s.options].find(o=>o.text===txt || o.value===txt); if(!o) return 'no-opt:'+[...s.options].map(o=>o.text).join('|'); s.value=o.value; s.dispatchEvent(new Event('change',{bubbles:true})); return 'picked:'+o.text; };
                      out.country = pick(/country/i,'Canada');
                      return out; }""")
                    log(ev="B_live_country_pick", **res)
                    await pg.wait_for_timeout(1500)
                    await pg.wait_for_timeout(2500)
                    res2 = await pg.evaluate("""() => {
                      const out = {};
                      const pick = (re, txt) => { const s=[...document.querySelectorAll('#bdSingle select')].find(x => (x.name||x.id||'').match(re)); if(!s) return 'no-select'; const o=[...s.options].find(o=>o.text===txt || o.value===txt); if(!o) return 'no-opt:'+[...s.options].map(o=>o.text).join('|'); s.value=o.value; s.dispatchEvent(new Event('change',{bubbles:true})); return 'picked:'+o.text; };
                      out.province = pick(/prov/i,'Ontario');
                      out.city = pick(/city/i,'Toronto');
                      out.all = [...document.querySelectorAll('#bdSingle select')].map(s=>({n:s.name||s.id, v:s.value}));
                      return out; }""")
                    log(ev="B_live_prov_city", **res2)
                    try:
                        cin = pg.locator('#bdSingle input[placeholder*="city" i]').first
                        await cin.fill("Toronto", timeout=5000)
                        await pg.wait_for_timeout(800)
                        log(ev="B_live_city_filled", val=await cin.input_value())
                    except Exception as e:
                        log(ev="B_live_city_ERR", err=str(e)[:150])
                except Exception as e:
                    log(ev="B_live_drive_ERR", err=str(e)[:200])
            if key == "skills" and "skills_driven" not in measured:
                measured.add("skills_driven")
                try:
                    sk = await pg.evaluate("() => { const ms=document.querySelector('#bdSingle .bd-multisel'); return ms ? {box: (ms.querySelector('.bd-multisel-box')||{}).textContent, nRows: ms.querySelectorAll('.bd-check').length, labels: [...ms.querySelectorAll('.bd-check span')].map(x=>x.textContent.trim()).slice(0,10)} : null; }")
                    log(ev="B_skills_multisel", **(sk or {}))
                    bx = await pg.evaluate("() => { const b=document.querySelector('#bdSingle .bd-multisel-box'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
                    if bx: await pg.mouse.click(bx["x"], bx["y"])
                    await pg.wait_for_timeout(1000)
                    el = pg.locator('#bdSingle .bd-multisel-panel .bd-check span', has_text="Technology").first
                    await el.click(timeout=5000)
                    await pg.wait_for_timeout(600)
                    sk2 = await pg.evaluate(STEP_JS)
                    log(ev="B_skills_picked", it=it, **sk2)
                except Exception as e:
                    log(ev="B_skills_ERR", err=str(e)[:200])
                    try:
                        st = await pg.evaluate("() => { const ms=document.querySelector('#bdSingle .bd-multisel'); if(!ms) return null; const p=ms.querySelector('.bd-multisel-panel'); return {box:(ms.querySelector('.bd-multisel-box')||{}).textContent, panelHidden: p ? p.hidden : null, panelRows: p ? p.querySelectorAll('.bd-check').length : null, labels: [...ms.querySelectorAll('.bd-check span')].map(x=>x.textContent.trim()).slice(0,12)}; }")
                        log(ev="B_skills_panel_state", **(st or {}))
                        await pg.evaluate("() => { const b=document.querySelector('#bdSingle .bd-multisel-box'); if(b) b.click(); }")
                        await pg.wait_for_timeout(2000)
                        el2 = pg.locator('#bdSingle .bd-multisel-panel .bd-check span', has_text="Technology").first
                        await el2.click(timeout=10000)
                        await pg.wait_for_timeout(600)
                        sk3 = await pg.evaluate(STEP_JS)
                        log(ev="B_skills_retry_picked", it=it, **sk3)
                    except Exception as e2:
                        log(ev="B_skills_retry_ERR", err=str(e2)[:200])
            await pg.wait_for_timeout(2600)
            s2 = await pg.evaluate(STEP_JS)
            if key in ("vision", "goal", "nayanet2") and s2.get("revealed") and (key+"_rev") not in measured:
                measured.add(key+"_rev")
                log(ev="B_example_reveal", it=it, **s2)
            if key == "promise" and s2.get("revealed") and "promise_rev" not in measured:
                measured.add("promise_rev")
                log(ev="B_promise_reveal", it=it, **s2)
            if key == "connect" and s2.get("revealed") and "connect_match" not in measured:
                measured.add("connect_match")
                ex2 = await pg.evaluate("() => { const e=document.querySelector('#bdSingle .bd-reveal-ex'); const c=document.querySelector('#bdSingle .bd-match-connect'); return {exText: e ? e.textContent : null, conn: c ? c.textContent.trim() : null}; }")
                log(ev="B_connect_match", it=it, when="after-wait", **ex2)
            filled = await fill_step(pg, key)
            is_last = key == "nayanet2"
            t_tap = time.time()
            bc = None
            try:
                bc = await pg.evaluate("() => { const b=document.querySelector('#bdSingle .bd-ball'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            except Exception: pass
            if bc:
                await pg.mouse.click(bc["x"], bc["y"])
            if is_last:
                for _ in range(20):
                    await pg.wait_for_timeout(500)
                    if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"):
                        break
                log(ev="B_final_tap_timing", seconds=round(time.time()-t_tap, 2))
                fin = await pg.evaluate("() => { const t=document.body.innerText; return {hasFinishing: t.includes('Finishing your world'), hasHired: t.includes(\"you're hired\") || t.includes('Congratulations')}; }")
                log(ev="B_final_tap_text", **fin)
            await pg.wait_for_timeout(1200)
        log(ev="B_walk_done", questions_seen=seen, n=len(seen), faces=faces)
        try:
            ans = await pg.evaluate("() => { const k = Object.keys(localStorage).filter(x => x.includes('fix19chk1t3')); return k.map(x => ({k: x, v: (localStorage.getItem(x)||'').slice(0, 2000)})); }")
            log(ev="B_saved_answers", entries=ans)
        except Exception as e:
            log(ev="B_saved_answers_ERR", err=str(e)[:150])
        try:
            w = await pg.evaluate("""() => { const out={}; for (const k of Object.keys(localStorage)) { if (k.includes('welcome_right') || k.includes('fix19chk1t3')) { try { out[k]=JSON.parse(localStorage.getItem(k)); } catch(e){ out[k]=(localStorage.getItem(k)||'').slice(0,300); } } } return out; }""")
            log(ev="B_welcome_right_v1", keys=list(w.keys()), nAnswers=(len(w.get('naya_welcome_right_v1:fix19chk1t3',{})) if isinstance(w.get('naya_welcome_right_v1:fix19chk1t3'),dict) else None), raw=w)
        except Exception as e:
            log(ev="B_welcome_right_v1_ERR", err=str(e)[:150])
        for _ in range(30):
            await pg.wait_for_timeout(2000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        try:
            vs = await pg.evaluate("() => { let ls=null; try { ls = localStorage.getItem('naya_vault_save_fix17'); } catch(e){} return {flag: window.__vaultSave || null, ls: ls}; }")
            log(ev="B_vault_save_flag", **vs)
        except Exception as e:
            log(ev="B_vault_save_flag_ERR", err=str(e)[:150])
        m = await pg.evaluate(END_JS)
        log(ev="B_end_390", **m)
        await shot(pg, f"{OUT}/chk18-end-390.png")
        log(ev="B_errors", pageerrors=errs2[:15], net=net2)
        await pg.set_viewport_size({"width": 751, "height": 445})
        await pg.wait_for_timeout(3000)
        m751 = await pg.evaluate(END_JS)
        log(ev="B_end_751", **m751)
        await shot(pg, f"{OUT}/chk18-end-751.png")
        try:
            await pg.evaluate("() => { const b=document.getElementById('fpWalkWorld'); if(b) b.scrollIntoView({block:'center'}); }")
            await pg.wait_for_timeout(1500)
            m751b = await pg.evaluate(END_JS)
            log(ev="B_end_751_scrolled", **m751b)
            await shot(pg, f"{OUT}/chk18-end-751-scrolled.png")
        except Exception as e:
            log(ev="B_751_scroll_ERR", err=str(e)[:150])
        await pg.set_viewport_size({"width": 390, "height": 844})
        await pg.reload(wait_until="commit", timeout=120000)
        for _ in range(15):
            await pg.wait_for_timeout(5000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        n5 = await pg.evaluate(END_JS)
        log(ev="B_reload_hired_390", **n5)
        try:
            vs5 = await pg.evaluate("() => { let ls=null; try { ls = localStorage.getItem('naya_vault_save_fix17'); } catch(e){} return {flag: window.__vaultSave || null, ls: ls}; }")
            log(ev="B_vault_flag_after_reload_390", **vs5)
        except Exception as e:
            log(ev="B_vault_flag_after_reload_390_ERR", err=str(e)[:150])
        await shot(pg, f"{OUT}/chk18-reload-hired-390.png")
        await pg.set_viewport_size({"width": 1440, "height": 900})
        await pg.reload(wait_until="commit", timeout=120000)
        for _ in range(15):
            await pg.wait_for_timeout(5000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        mdesk = await pg.evaluate(END_JS)
        log(ev="B_end_1440", **mdesk)
        try:
            vs6 = await pg.evaluate("() => { let ls=null; try { ls = localStorage.getItem('naya_vault_save_fix17'); } catch(e){} return {flag: window.__vaultSave || null, ls: ls}; }")
            log(ev="B_vault_flag_after_reload_1440", **vs6)
        except Exception as e:
            log(ev="B_vault_flag_after_reload_1440_ERR", err=str(e)[:150])
        await shot(pg, f"{OUT}/chk18-end-1440.png")
        # C: See-my-world real tap -> Hub; About inner; search all 18 answers
        await pg.set_viewport_size({"width": 390, "height": 844})
        await pg.reload(wait_until="commit", timeout=120000)
        for _ in range(15):
            await pg.wait_for_timeout(5000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            if b:
                await pg.mouse.click(b["x"], b["y"])
                await pg.wait_for_timeout(9000)
                log(ev="C_hub", url=pg.url[:300])
                await shot(pg, f"{OUT}/chk18-hub-390.png")
                hubtext = await pg.evaluate("() => document.body.innerText.slice(0, 800)")
                log(ev="C_hub_text", text=hubtext)
                for label in ("About", "Settings"):
                    how = None; txt = None; err = None
                    try:
                        await pg.locator(f"text={label}").first.click(timeout=8000)
                        how = "normal-click"
                    except Exception as e1:
                        try:
                            await pg.locator(f"text={label}").first.click(timeout=8000, force=True)
                            how = "force-click"
                        except Exception as e2:
                            try:
                                await pg.evaluate("""(lbl) => { const els=[...document.querySelectorAll('button')].filter(x => (x.textContent||'').trim().includes(lbl)); if (els[0]) els[0].click(); else throw new Error('no button ' + lbl); }""", label)
                                how = "js-click"
                            except Exception as e3:
                                err = f"normal:{str(e1)[:80]} force:{str(e2)[:80]} js:{str(e3)[:80]}"
                    await pg.wait_for_timeout(5000)
                    try:
                        txt = await pg.evaluate("() => document.body.innerText.slice(0, 4000)")
                    except Exception as e:
                        err = (err or "") + f" read:{str(e)[:80]}"
                    log(ev="C_hub_inner", label=label, how=how, err=err, text=txt)
                    await shot(pg, f"{OUT}/chk18-hub-{label.lower()}-390.png")
                    if label == "About":
                        try:
                            about = await pg.evaluate("() => document.body.innerText")
                            answers = {
                                "motto": "Chk19 motto answer", "vision": "Chk19 vision answer",
                                "mission": "Chk19 mission answer", "promise": "Chk19 promise answer",
                                "gift": "Chk19 gift answer", "unique": "Chk19 unique answer",
                                "work": "Chk19 work answer", "education": "Chk19 education answer",
                                "experience": "Chk19 experience answer", "achievements": "Chk19 achievements answer",
                                "values": "Chk19 values_stand answer", "usefor": "Chk19 usefor answer",
                                "connect": "Chk19 connect answer", "dontlove": "Chk19 dontlove answer",
                                "thing": "Chk19 thing answer", "sport": "Chk19 favorites answer",
                                "city": "Toronto", "province": "Ontario",
                            }
                            found = {k: (v in about) for k, v in answers.items()}
                            log(ev="C_hub_about_answers", found=found, nFound=sum(found.values()), nTotal=len(found))
                        except Exception as e:
                            log(ev="C_hub_about_answers_ERR", err=str(e)[:150])
                    try:
                        await pg.go_back(timeout=10000); await pg.wait_for_timeout(4000)
                    except Exception: pass
        except Exception as e:
            log(ev="C_ERR", err=str(e)[:200])
        try:
            await pg.goto(BASE + "?walk=1&alias=fix19chk1t3", wait_until="commit", timeout=120000)
            for _ in range(15):
                await pg.wait_for_timeout(5000)
                if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
            b2 = await pg.evaluate("() => { const e=document.getElementById('fpWalkPricing'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            if b2:
                await pg.mouse.click(b2["x"], b2["y"])
                await pg.wait_for_timeout(8000)
                log(ev="C_pricing", url=pg.url[:300])
                await shot(pg, f"{OUT}/chk18-pricing-390.png")
        except Exception as e:
            log(ev="C_pricing_ERR", err=str(e)[:200])
        # D: identity certified state at 750px
        try:
            ctx4 = await browser.new_context(viewport={"width": 750, "height": 844}, device_scale_factor=1)
            pg4 = await ctx4.new_page()
            errs4 = []
            pg4.on("pageerror", lambda e: errs4.append(str(e)[:200]))
            await goto_retry(pg4, BASE + "identity.html?name=Fix%20Nineteen&alias=fix19chk1t3", "identity-750")
            await pg4.wait_for_timeout(10000)
            idm = await pg4.evaluate("""() => {
              const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
              const find = (txt) => { const els=[...document.querySelectorAll('body *')].filter(e => e.children.length===0 && (e.textContent||'').includes(txt)); return els.map(e=>({t:e.textContent.trim().slice(0,60), rect:r(e)})); };
              const heads = [...document.querySelectorAll('h1,h2')].map(h=>({t:h.textContent.trim().slice(0,60), rect:r(h)}));
              const certifies = find('This certifies that');
              const aliasEls = find('fix19chk1t3');
              const nameEls = find('Fix Nineteen');
              const dateEl = document.getElementById('certDatetime');
              return {nameEls, aliasEls, certifies, heads, certDatetime: dateEl ? dateEl.textContent : null,
                certDatetimeHTML: dateEl ? dateEl.innerHTML.slice(0, 400) : null,
                bodyHasCertified: document.body.innerText.includes('certifies'),
                txtHead: document.body.innerText.slice(0, 900)}; }""")
            log(ev="D_identity_750_certified", **idm, pageerrors=errs4[:5])
            await shot(pg4, f"{OUT}/chk18-identity-750.png")
            await ctx4.close()
        except Exception as e:
            log(ev="D_identity_ERR", err=str(e)[:200])
        # E: I-guide in its own fresh context (alias fix19chk1t3), close via the X
        try:
            ctx5 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg5 = await ctx5.new_page()
            await goto_retry(pg5, BASE + "?walk=1&name=Fix%20Nineteen%20C&alias=fix19chk1t3", "iguide")
            await pg5.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            await pg5.wait_for_timeout(3000)
            s5 = await pg5.evaluate(STEP_JS)
            log(ev="E_i_button", **s5)
            ib = s5["iBtn"]["rect"]
            await pg5.mouse.click(ib["left"]+ib["w"]/2, ib["top"]+ib["h"]/2)
            await pg5.wait_for_timeout(1500)
            g = await pg5.evaluate("""() => { const els=[...document.querySelectorAll('#bdSingle *')].filter(e=>e.offsetParent!==null && (e.textContent||'').includes('How this one works')); return {guideVisible: els.length, sample: els.length ? els[0].textContent.slice(0,300) : null}; }""")
            log(ev="E_i_guide_open", **g)
            await shot(pg5, f"{OUT}/chk18-i-guide-390.png")
            x = await pg5.evaluate("""() => { const b=document.querySelector('#bdSingle .bd-guide-x'); if(!b) return null; const r=b.getBoundingClientRect(); const card=b.closest('.bd-guide-card'); const cr=card?card.getBoundingClientRect():null; return {x:r.x+r.width/2, y:r.y+r.height/2, rect:{top:Math.round(r.top),left:Math.round(r.left),w:Math.round(r.width),h:Math.round(r.height)}, aria:b.getAttribute('aria-label'), inCard: !!card, cardTopRight: cr?{top:Math.round(cr.top),right:Math.round(cr.right)}:null}; }""")
            log(ev="E_i_guide_x", x=x)
            if x: await pg5.mouse.click(x["x"], x["y"])
            await pg5.wait_for_timeout(1200)
            g2 = await pg5.evaluate("() => { const ph=document.querySelector('#bdSingle .bd-phone'); const els=[...document.querySelectorAll('#bdSingle *')].filter(e=>e.offsetParent!==null && (e.textContent||'').includes('How this one works')); return {key: ph ? ph.getAttribute('data-key') : null, guideStillVisible: els.length}; }")
            log(ev="E_i_guide_closed", **g2)
            await shot(pg5, f"{OUT}/chk18-i-guide-closed-390.png")
            await ctx5.close()
        except Exception as e:
            log(ev="E_i_guide_ERR", err=str(e)[:200])
        log(ev="ALL_errors_walk", pageerrors=errs2[:15])
        await ctx2.close()
        await browser.close()
        with open(f"{OUT}/chk19-tail-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
