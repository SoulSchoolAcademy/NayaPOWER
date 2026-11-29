"""FIX12c maker re-probe (targets only) — fresh staged link only.
A: entrance geometry (N2) + name restore x3 reloads (N4).
B: full 26-Q walk, fresh alias fix12c1: D12/D13 input+reveal whole at first
   paint (vision/goal/nayanet2), D14 Q7 match text, country edge, clock,
   end screen (N3 affil line, buttons), 751x445 (D17), reload completed
   walk -> hired (N5).
C: See-my-world -> Hub, About + Settings inner content.
"""
import asyncio, json
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix12.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix12-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

ENT_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
  const core = document.querySelector('.core');
  const btn = document.querySelector('#entryForm .enter');
  const n = document.getElementById('userName');
  const circleN = document.getElementById('fpCircleNImg');
  const mainN = document.querySelector('.fp-main-n img');
  const deed = document.getElementById('fpDeedSentence');
  const portal = document.querySelector('.portal');
  return {
    core: core ? r(core) : null, portal: portal ? r(portal) : null,
    enterBtn: btn ? r(btn) : null,
    enterWholeInCore: !!(core && btn && btn.getBoundingClientRect().bottom <= core.getBoundingClientRect().bottom - 1),
    enterOverlapPx: (core && btn) ? Math.round(btn.getBoundingClientRect().bottom - core.getBoundingClientRect().bottom) : null,
    nameVal: n ? n.value : null,
    circleN: circleN ? r(circleN) : null,
    circleNInCore: !!(core && circleN && circleN.getBoundingClientRect().bottom <= core.getBoundingClientRect().bottom),
    deedParent: deed ? (deed.parentElement ? deed.parentElement.className : null) : null,
    deedInStageFlow: !!(deed && deed.parentElement && deed.parentElement.classList.contains('stage')),
    mainN: mainN ? r(mainN) : null,
    balls: [...document.querySelectorAll('.fp-login .orb, body > .orb')].length,
  };
}"""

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
  const stage = ph ? ph.querySelector('.bd-stage') : null;
  const clocks = [...document.querySelectorAll('#bdSingle .bd-clock')].map(c => c.textContent);
  const d = new Date();
  const liveClock = (d.getHours()%12||12) + ':' + ('0'+d.getMinutes()).slice(-2);
  // country edge: chosen select computed border colour
  let countryEdge = null;
  const sel = ph ? ph.querySelector('.bd-field.bd-chosen select, .bd-field select') : null;
  if (sel) { const cs = getComputedStyle(sel); countryEdge = {border: cs.borderColor, boxShadow: cs.boxShadow.slice(0,60)}; }
  return {
    key: ph ? ph.getAttribute('data-key') : null,
    step: ph ? ph.getAttribute('data-step') : null,
    revealed: ph ? ph.classList.contains('bd-revealed') : false,
    phaseInput: ph ? ph.classList.contains('bd-phase-input') : false,
    longEx: ph ? ph.classList.contains('bd-long-ex') : false,
    longInfo: ph ? ph.classList.contains('bd-long-info') : false,
    face: face ? {rect: r(face), visible: vis(face), src: (face.getAttribute('src')||'').split('/').pop()} : null,
    card: card ? {rect: r(card), scrollH: card.scrollHeight, clientH: card.clientHeight, scrollable: card.scrollHeight > card.clientHeight + 1} : null,
    infoText: infoEl && vis(infoEl) ? {rect: r(infoEl), bottom: Math.round(infoEl.getBoundingClientRect().bottom), text: (infoEl.textContent||'').slice(0,120), tail: (infoEl.textContent||'').slice(-80)} : null,
    infoWholeInCard: !!(card && infoEl && vis(infoEl) && infoEl.getBoundingClientRect().bottom <= card.getBoundingClientRect().bottom - 1),
    ta: ta ? {visible: vis(ta), rect: vis(ta) ? r(ta) : null, placeholder: ta.getAttribute('placeholder')} : null,
    taWholeInCard: !!(card && ta && vis(ta) && ta.getBoundingClientRect().bottom <= card.getBoundingClientRect().bottom - 1),
    reveal: rev && ph.classList.contains('bd-revealed') ? {rect: r(rev), scrollH: rev.scrollHeight, clientH: rev.clientHeight, scrollable: rev.scrollHeight > rev.clientHeight + 1, exTail: revEx ? (revEx.textContent||'').slice(-120) : null} : null,
    clocks, liveClock,
    countryEdge,
    endVisible: (() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; })(),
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
  const q = document.getElementById('fpWalkQ');
  const ready = document.getElementById('fpWalkReadyLine');
  const fail = document.getElementById('fpWalkFailLine');
  return {
    endVisible: endPh ? !endPh.hidden : false,
    title: q ? q.textContent : '',
    readyHidden: ready ? ready.hidden : null,
    failHidden: fail ? fail.hidden : null,
    failText: fail ? (fail.textContent||'').slice(0,200) : '',
    endFace: face ? {rect: r(face), src: (face.getAttribute('src')||'').split('/').pop()} : null,
    stage: stage ? {rect: r(stage), scrollH: stage.scrollHeight, clientH: stage.clientHeight} : null,
    footTop: foot ? Math.round(foot.getBoundingClientRect().top) : null,
    affil: affil ? {rect: r(affil), text: (affil.textContent||'').slice(0,120), wholeAboveFoot: !!(foot && affil.getBoundingClientRect().bottom <= foot.getBoundingClientRect().top - 1), wholeInStage: !!(stage && affil.getBoundingClientRect().bottom <= stage.getBoundingClientRect().bottom - 1)} : null,
    world: world ? {rect: r(world), visible: vis(world)} : null,
    pricing: pricing ? {rect: r(pricing), visible: vis(pricing)} : null,
    docScrollH: document.documentElement.scrollHeight,
    scrollable: document.documentElement.scrollHeight > window.innerHeight + 1,
    viewport: {w: window.innerWidth, h: window.innerHeight},
    url: location.href,
  };
}"""

async def fill_step(page):
    done = []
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
                await ins.nth(i).fill("Fix12 answer", timeout=3000); done.append(f"text#{i}")
            except Exception as e: done.append(f"text#{i} ERR {str(e)[:50]}")
    except Exception: pass
    try:
        chips = page.locator('#bdSingle .bd-check input[type=checkbox]')
        n = await chips.count()
        if n:
            await chips.first.check(timeout=3000, force=True); done.append("chip checked")
    except Exception as e: done.append(f"chip ERR {str(e)[:50]}")
    return done

async def goto_retry(page, url, tag):
    for a in range(4):
        try:
            resp = await page.goto(url, wait_until="commit", timeout=300000)
            if resp and resp.status == 200: return 200
        except Exception as e:
            log(ev="goto_retry", tag=tag, attempt=a, err=str(e)[:120])
        await page.wait_for_timeout(5000)
    return None

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ---------- A: entrance + restore x3 ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(page, BASE, "entrance")
        for _ in range(18):
            await page.wait_for_timeout(5000)
            if await page.evaluate("() => !!window.bdPhone"): break
        ent = await page.evaluate(ENT_JS)
        log(ev="A_entrance", **ent)
        await page.screenshot(path=f"{OUT}/chk12c-entrance-390.png")
        try:
            await page.locator('#userName').click(timeout=5000)
            await page.keyboard.type("Fix Twelve C", delay=60)
            await page.wait_for_timeout(1200)
            log(ev="A_typed", saved=await page.evaluate("() => localStorage.getItem('nayanet_smart_name')"))
        except Exception as e:
            log(ev="A_type_ERR", err=str(e)[:150])
        for k in range(1, 4):
            await page.reload(wait_until="commit", timeout=120000)
            await page.wait_for_timeout(15000)
            st = await page.evaluate("() => { const n=document.getElementById('userName'); return {value: n ? n.value : null, saved: localStorage.getItem('nayanet_smart_name')}; }")
            log(ev="A_restore", attempt=k, **st)
        await page.screenshot(path=f"{OUT}/chk12c-entrance-restore-390.png")
        log(ev="A_errors", pageerrors=errs[:10])
        # desktop entrance (same browser, fresh viewport)
        await page.set_viewport_size({"width": 1440, "height": 900})
        await page.reload(wait_until="commit", timeout=120000)
        for _ in range(18):
            await page.wait_for_timeout(5000)
            if await page.evaluate("() => !!window.bdPhone"): break
        ent1440 = await page.evaluate(ENT_JS)
        log(ev="A_entrance_1440", **ent1440)
        await page.screenshot(path=f"{OUT}/chk12c-entrance-1440.png")
        await ctx.close()
        # ---------- B: full walk ----------
        ctx2 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx2.new_page()
        errs2, net2 = [], []
        pg.on("pageerror", lambda e: errs2.append(str(e)[:200]))
        pg.on("response", lambda r: net2.append(f"RESP {r.status} {r.url[:140]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        await goto_retry(pg, BASE + "?walk=1&name=Fix%20Twelve&alias=fix12c1", "walk-fresh")
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
        except Exception:
            await pg.screenshot(path=f"{OUT}/chk12c-nophone-390.png")
            log(ev="B_phone_NEVER_RENDERED", errors=errs2[:10])
            with open(f"{OUT}/chk12c-log.json", "w") as f: json.dump(LOG, f, indent=1)
            print("PROBE DONE (no phone)"); return
        seen = []
        measured = set()
        for it in range(70):
            s = await pg.evaluate(STEP_JS)
            if s["endVisible"]:
                log(ev="B_walk_end_visible", it=it); break
            key = s.get("key")
            if key and (not seen or seen[-1] != key): seen.append(key)
            # measure long-example steps in input phase (after reveal/enter)
            if key in ("vision", "goal", "nayanet2") and s.get("phaseInput") and key not in measured:
                measured.add(key)
                log(ev="B_example_input", it=it, **s)
                await pg.screenshot(path=f"{OUT}/chk12c-step-{key}-390.png")
            if key == "connect" and s.get("revealed"):
                ex = await pg.evaluate("() => { const e=document.querySelector('#bdSingle .bd-reveal-ex'); const c=document.querySelector('#bdSingle .bd-match-connect'); return {exText: e ? e.textContent : null, conn: c ? c.textContent.trim() : null}; }")
                log(ev="B_connect_match", it=it, **ex)
                await pg.screenshot(path=f"{OUT}/chk12c-step-connect-390.png")
            if key in ("vision", "goal", "nayanet2") and s.get("revealed") and (key + "_rev") not in measured:
                measured.add(key + "_rev")
                log(ev="B_example_reveal", it=it, **s)
            await pg.wait_for_timeout(2600)
            s2 = await pg.evaluate(STEP_JS)
            if key in ("vision", "goal", "nayanet2") and s2.get("revealed") and (key + "_rev") not in measured:
                measured.add(key + "_rev")
                log(ev="B_example_reveal", it=it, **s2)
            if key == "connect" and s2.get("revealed") and "connect_match" not in measured:
                measured.add("connect_match")
                ex2 = await pg.evaluate("() => { const e=document.querySelector('#bdSingle .bd-reveal-ex'); const c=document.querySelector('#bdSingle .bd-match-connect'); return {exText: e ? e.textContent : null, conn: c ? c.textContent.trim() : null}; }")
                log(ev="B_connect_match", it=it, when="after-wait", **ex2)
            if key in ("vision", "goal", "nayanet2") and s2.get("phaseInput") and (key + "_in2") not in measured:
                measured.add(key + "_in2")
                log(ev="B_example_input2", it=it, **s2)
            if key == "live" and "country_rest" not in measured:
                measured.add("country_rest")
                log(ev="B_country_rest", it=it, **s)
            filled = await fill_step(pg)
            if key == "live" and "country_lit" not in measured:
                measured.add("country_lit")
                s_lit = await pg.evaluate(STEP_JS)
                log(ev="B_country_lit", it=it, **s_lit)
            bc = None
            try:
                bc = await pg.evaluate("() => { const b=document.querySelector('#bdSingle .bd-ball'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            except Exception: pass
            if bc:
                await pg.mouse.click(bc["x"], bc["y"])
            await pg.wait_for_timeout(1200)
        log(ev="B_walk_done", questions_seen=seen, n=len(seen))
        try:
            ans = await pg.evaluate("() => { const k = Object.keys(localStorage).filter(x => x.includes('fix12c1')); return k.map(x => ({k: x, v: (localStorage.getItem(x)||'').slice(0, 1500)})); }")
            log(ev="B_saved_answers", entries=ans)
        except Exception as e:
            log(ev="B_saved_answers_ERR", err=str(e)[:150])
        for _ in range(30):
            await pg.wait_for_timeout(2000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        m = await pg.evaluate(END_JS)
        log(ev="B_end_390", **m)
        await pg.screenshot(path=f"{OUT}/chk12c-end-390.png")
        log(ev="B_errors", pageerrors=errs2[:15], net=net2)
        # D17: short viewport in-session
        await pg.set_viewport_size({"width": 751, "height": 445})
        await pg.wait_for_timeout(3000)
        m751 = await pg.evaluate(END_JS)
        log(ev="B_end_751", **m751)
        await pg.screenshot(path=f"{OUT}/chk12c-end-751.png")
        # scroll to the buttons and tap See-my-world if reachable
        try:
            sc = await pg.evaluate("() => { const b=document.getElementById('fpWalkWorld'); if(!b) return null; b.scrollIntoView({block:'center'}); return true; }")
            await pg.wait_for_timeout(1500)
            m751b = await pg.evaluate(END_JS)
            log(ev="B_end_751_scrolled", scrolled=sc, **m751b)
        except Exception as e:
            log(ev="B_751_scroll_ERR", err=str(e)[:150])
        # N5: reload completed walk -> hired?
        await pg.set_viewport_size({"width": 390, "height": 844})
        await pg.reload(wait_until="commit", timeout=120000)
        for _ in range(15):
            await pg.wait_for_timeout(5000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        n5 = await pg.evaluate(END_JS)
        log(ev="B_reload_hired", **n5)
        await pg.screenshot(path=f"{OUT}/chk12c-reload-hired-390.png")
        # Desktop 1440x900: completed walk reloads to hired; measure end geometry
        await pg.set_viewport_size({"width": 1440, "height": 900})
        await pg.reload(wait_until="commit", timeout=120000)
        for _ in range(15):
            await pg.wait_for_timeout(5000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        mdesk = await pg.evaluate(END_JS)
        log(ev="B_end_1440", **mdesk)
        await pg.screenshot(path=f"{OUT}/chk12c-end-1440.png")
        await pg.set_viewport_size({"width": 390, "height": 844})
        await pg.reload(wait_until="commit", timeout=120000)
        for _ in range(15):
            await pg.wait_for_timeout(5000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        # C: See my world -> Hub -> About/Settings (fresh page, same context storage)
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            if b:
                await pg.mouse.click(b["x"], b["y"])
                await pg.wait_for_timeout(8000)
                log(ev="C_hub", url=pg.url[:300])
                await pg.screenshot(path=f"{OUT}/chk12c-hub-390.png")
                for label in ("About", "Settings"):
                    try:
                        target = None
                        for fr in pg.frames:
                            try:
                                if await fr.locator(f"text={label}").first.count():
                                    target = fr; break
                            except Exception: pass
                        if target is None:
                            log(ev="C_hub_inner_ERR", label=label, err="no frame contains the label")
                            continue
                        await target.locator(f"text={label}").first.click(timeout=8000)
                        await pg.wait_for_timeout(4000)
                        txt = await target.evaluate("() => document.body.innerText.slice(0, 800)")
                        log(ev="C_hub_inner", label=label, url=pg.url[:200], text=txt)
                        await pg.screenshot(path=f"{OUT}/chk12c-hub-{label.lower()}-390.png")
                        await pg.go_back(timeout=15000)
                        await pg.wait_for_timeout(4000)
                    except Exception as e:
                        log(ev="C_hub_inner_ERR", label=label, err=str(e)[:200])
        except Exception as e:
            log(ev="C_ERR", err=str(e)[:200])
        await ctx2.close()
        await browser.close()
        with open(f"{OUT}/chk12c-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
