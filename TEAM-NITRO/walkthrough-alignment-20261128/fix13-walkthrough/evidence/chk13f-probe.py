"""FIX13f maker probe — eye-walk defects, staged fix13 link only.
Fresh alias fix13f1 / name "Fix Thirteen F".
F1 skip test: starting note + Enter disabled + returning view hidden
   in the pre-parse window; walk presents (never skipped).
F2 per-key proof: all 26 keys render; 23 input steps show input phase
   AND save a non-empty answer; 3 info steps render (empty is correct).
F3 double-tap: on unique, two ball taps 250ms apart in input phase must
   NOT advance; a later tap does.
F4 final tap: nayanet2 ball tap -> end phone visible in <1s with the
   finishing line, then the real ready/fail line.
F5 portrait at first paint: face img complete + naturalWidth>0 when the
   phone first paints (steps 1-2).
F6 reveal first paint at 390x844 + 1440x900: example text bottom inside
   the phone viewport; promise answer box in view in input phase.
F7 values_stand placeholder clip (Q22/Q23 in the eye's count): input
   rects + placeholder text + screenshot.
F8 identity at 750px: URL name/alias win over a stored different
   identity; alias box vs cert heading + "This certifies that" vs date
   line overlap measured.
F9 end buttons: computed style (raised/lit or flat).
"""
import asyncio, json
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix13.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix13-walkthrough/evidence"
NAME = "Fix Thirteen F"
ALIAS = "fix13f1"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

STEP_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
  const vis = e => !!e && e.offsetParent !== null;
  const ph = document.querySelector('#bdSingle .bd-phone');
  const card = ph ? ph.querySelector('.bd-card') : null;
  const face = ph ? ph.querySelector('.bd-stage-face') : null;
  const ta = ph ? ph.querySelector('.bd-answer') : null;
  const rev = ph ? ph.querySelector('.bd-reveal-card') : null;
  const revEx = ph ? ph.querySelector('.bd-reveal-ex') : null;
  const phoneRect = ph ? r(ph) : null;
  return {
    key: ph ? ph.getAttribute('data-key') : null,
    step: ph ? ph.getAttribute('data-step') : null,
    revealed: ph ? ph.classList.contains('bd-revealed') : false,
    phaseInput: ph ? ph.classList.contains('bd-phase-input') : false,
    phoneRect,
    face: face ? {rect: r(face), visible: vis(face), complete: face.complete, natW: face.naturalWidth, src: (face.getAttribute('src')||'').split('/').pop()} : null,
    card: card ? {rect: r(card), scrollH: card.scrollHeight, clientH: card.clientHeight} : null,
    ta: ta ? {visible: vis(ta), rect: vis(ta) ? r(ta) : null, wholeInCard: !!(card && vis(ta) && ta.getBoundingClientRect().bottom <= card.getBoundingClientRect().bottom - 1), wholeInPhone: !!(ph && vis(ta) && ta.getBoundingClientRect().bottom <= ph.getBoundingClientRect().bottom - 1)} : null,
    reveal: rev && ph.classList.contains('bd-revealed') ? {rect: r(rev), exBottom: revEx ? Math.round(revEx.getBoundingClientRect().bottom) : null, exWholeInPhone: !!(ph && revEx && revEx.getBoundingClientRect().bottom <= ph.getBoundingClientRect().bottom - 1), exText: revEx ? (revEx.textContent||'').slice(0, 100) : null} : null,
    endVisible: (() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; })(),
  };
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

async def fill_step(page):
    try:
        sels = page.locator('#bdSingle select:visible')
        for i in range(await sels.count()):
            try: await sels.nth(i).select_option(index=1, timeout=3000)
            except Exception: pass
    except Exception: pass
    try:
        ins = page.locator('#bdSingle input[type="text"]:visible, #bdSingle textarea:visible')
        for i in range(await ins.count()):
            try: await ins.nth(i).fill("Fix13f answer", timeout=3000)
            except Exception: pass
    except Exception: pass
    try:
        chips = page.locator('#bdSingle .bd-check input[type=checkbox]')
        if await chips.count():
            await chips.first.check(timeout=3000, force=True)
    except Exception: pass

async def ball_xy(page):
    return await page.evaluate("() => { const b=document.querySelector('#bdSingle .bd-ball'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ---------- F1: skip test (fresh context, 390x844) ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(page, BASE + "?walk=1&name=Fix%20Thirteen%20F&alias=fix13f1", "skip-test")
        early = []
        for _ in range(40):
            st = await page.evaluate("""() => {
                const n = document.getElementById('fpWalkStarting');
                const ent = document.querySelector('#entryForm .enter');
                const view = document.getElementById('returningView');
                const walk = document.getElementById('fpWalk');
                const ph = document.querySelector('#bdSingle .bd-phone');
                return {note: n ? n.textContent : null, enterDisabled: ent ? ent.disabled : null,
                        returningHidden: view ? view.hidden : null, returningVisible: view ? view.offsetParent !== null : null,
                        walkHidden: walk ? walk.hidden : null, phone: !!ph, bdPhone: !!window.bdPhone};
            }""")
            early.append(st)
            if st["phone"]:
                break
            await page.wait_for_timeout(500)
        note_seen = any(e["note"] for e in early)
        enter_disabled_early = any(e["enterDisabled"] for e in early)
        returning_ever_visible = any(e["returningVisible"] for e in early)
        log(ev="F1_skip_window", note_seen=note_seen, enter_disabled_early=enter_disabled_early,
            returning_ever_visible=returning_ever_visible, polls=len(early),
            first=early[0] if early else None, last=early[-1] if early else None)
        await page.screenshot(path=f"{OUT}/chk13f-walk-start-390.png")
        # F5: portrait at first paint — the phone just appeared; measure now
        s0 = await page.evaluate(STEP_JS)
        log(ev="F5_portrait_first_paint", step=s0.get("step"), key=s0.get("key"), face=s0.get("face"))
        # ---------- F2/F3/F4/F6/F7: full walk with per-key tracking ----------
        seen_keys = []
        input_seen = set()
        revealed_seen = set()
        face_first = {}
        dt_tested = False
        for it in range(80):
            s = await page.evaluate(STEP_JS)
            if s["endVisible"]:
                log(ev="F_walk_end_visible", it=it); break
            key = s.get("key")
            if not key:
                await page.wait_for_timeout(1000); continue
            if not seen_keys or seen_keys[-1] != key:
                seen_keys.append(key)
                log(ev="F_step", it=it, key=key, step=s.get("step"), face=s.get("face"))
                if key not in face_first:
                    face_first[key] = s.get("face")
            if s.get("revealed") and key not in revealed_seen:
                revealed_seen.add(key)
                log(ev="F_reveal_first_paint", it=it, key=key, reveal=s.get("reveal"), phoneRect=s.get("phoneRect"))
                if key == "promise":
                    await page.screenshot(path=f"{OUT}/chk13f-promise-reveal-390.png")
            if s.get("phaseInput") and key not in input_seen:
                input_seen.add(key)
                log(ev="F_input_first", it=it, key=key, ta=s.get("ta"), card=s.get("card"))
                if key == "promise":
                    await page.screenshot(path=f"{OUT}/chk13f-promise-input-390.png")
                if key == "values_stand":
                    vs = await page.evaluate("""() => [...document.querySelectorAll('#bdSingle input[type=text]')].map(i => { const r=i.getBoundingClientRect(); const cs=getComputedStyle(i); return {ph: i.getAttribute('placeholder'), rect: {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), w: Math.round(r.width)}, font: cs.fontSize + ' ' + cs.fontFamily.slice(0,30), scrollW: i.scrollWidth, clientW: i.clientWidth}; })""")
                    log(ev="F7_values_placeholders", inputs=vs)
                    await page.screenshot(path=f"{OUT}/chk13f-values-stand-390.png")
                if key == "achievements":
                    await page.screenshot(path=f"{OUT}/chk13f-achievements-390.png")
                # F3: double-tap test on unique only
                if key == "unique" and not dt_tested:
                    dt_tested = True
                    bc = await ball_xy(page)
                    if bc:
                        await page.mouse.click(bc["x"], bc["y"])
                        await page.wait_for_timeout(250)
                        await page.mouse.click(bc["x"], bc["y"])
                        await page.wait_for_timeout(900)
                        s_dt = await page.evaluate(STEP_JS)
                        log(ev="F3_double_tap", still_on_unique=(s_dt.get("key") == "unique"),
                            still_input_phase=s_dt.get("phaseInput"), key_after=s_dt.get("key"))
                        await fill_step(page)
                        bc2 = await ball_xy(page)
                        if bc2:
                            await page.mouse.click(bc2["x"], bc2["y"])
                        await page.wait_for_timeout(1200)
                        s_dt2 = await page.evaluate(STEP_JS)
                        log(ev="F3_after_deliberate_tap", key=s_dt2.get("key"), advanced=(s_dt2.get("key") != "unique"))
                        continue
            await page.wait_for_timeout(2600)
            await fill_step(page)
            # F4: final tap timing on nayanet2
            if key == "nayanet2" and s.get("phaseInput"):
                import time
                bc = await ball_xy(page)
                t0 = time.monotonic()
                if bc:
                    await page.mouse.click(bc["x"], bc["y"])
                end_at = None; ready_first = None
                for _ in range(25):
                    chk = await page.evaluate("""() => { const e=document.getElementById('bdEndPhone'); const r=document.getElementById('fpWalkReadyLine'); const f=document.getElementById('fpWalkFailLine'); return {vis: e ? !e.hidden : false, ready: r ? r.textContent : null, readyHidden: r ? r.hidden : null, failHidden: f ? f.hidden : null}; }""")
                    if chk["vis"]:
                        end_at = time.monotonic() - t0; ready_first = chk; break
                    await page.wait_for_timeout(200)
                log(ev="F4_final_tap", end_visible_after_s=(round(end_at, 2) if end_at is not None else None),
                    ready_first=ready_first)
                await page.wait_for_timeout(12000)
                fin = await page.evaluate("""() => { const r=document.getElementById('fpWalkReadyLine'); const f=document.getElementById('fpWalkFailLine'); const q=document.getElementById('fpWalkQ'); return {ready: r ? r.textContent.slice(0,200) : null, readyHidden: r ? r.hidden : null, failHidden: f ? f.hidden : null, fail: f ? f.textContent.slice(0,200) : null, title: q ? q.textContent : null}; }""")
                log(ev="F4_finish_settled", **fin)
                await page.screenshot(path=f"{OUT}/chk13f-end-390.png")
                break
            bc = await ball_xy(page)
            if bc:
                await page.mouse.click(bc["x"], bc["y"])
            await page.wait_for_timeout(1200)
        log(ev="F_walk_done", keys_seen=seen_keys, n_keys=len(seen_keys),
            input_seen=sorted(input_seen), n_input=len(input_seen),
            revealed_seen=sorted(revealed_seen))
        try:
            ans = await page.evaluate("() => { const out={}; for (const k of Object.keys(localStorage)) { if (k.includes('fix13f1')) { try { out[k]=JSON.parse(localStorage.getItem(k)); } catch(e){ out[k]=localStorage.getItem(k); } } return out; }")
            log(ev="F_saved_state", state=ans)
        except Exception as e:
            log(ev="F_saved_state_ERR", err=str(e)[:150])
        # F9: end buttons computed style
        try:
            eb = await page.evaluate("""() => { const out={}; for (const id of ['fpWalkWorld','fpWalkPricing']) { const e=document.getElementById(id); if(!e) { out[id]=null; continue; } const cs=getComputedStyle(e); const r=e.getBoundingClientRect(); out[id]={text:(e.textContent||'').trim().slice(0,40), rect:{top:Math.round(r.top),bottom:Math.round(r.bottom),left:Math.round(r.left),right:Math.round(r.right),w:Math.round(r.width),h:Math.round(r.height)}, bg: cs.backgroundImage.slice(0,120), bgColor: cs.backgroundColor, shadow: cs.boxShadow.slice(0,160), color: cs.color, border: cs.border.slice(0,80)}; } return out; }""")
            log(ev="F9_end_buttons", **eb)
        except Exception as e:
            log(ev="F9_ERR", err=str(e)[:150])
        log(ev="F_errors", pageerrors=errs[:15])
        # N5: reload completed walk -> hired?
        await page.reload(wait_until="commit", timeout=120000)
        for _ in range(15):
            await page.wait_for_timeout(5000)
            if await page.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        n5 = await page.evaluate("() => { const e=document.getElementById('bdEndPhone'); const q=document.getElementById('fpWalkQ'); return {endVisible: e ? !e.hidden : false, title: q ? q.textContent : null}; }")
        log(ev="F_reload_hired", **n5)
        await ctx.close()
        # ---------- F6 desktop reveal: fresh alias, first 3 steps at 1440x900 ----------
        ctx3 = await browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg3 = await ctx3.new_page()
        pg3.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(pg3, BASE + "?walk=1&name=Fix%20Thirteen%20F&alias=fix13f2", "desktop-reveal")
        try:
            await pg3.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
        except Exception:
            log(ev="F6_desktop_phone_NEVER")
        for it in range(12):
            s = await pg3.evaluate(STEP_JS)
            key = s.get("key")
            if s.get("revealed") and key:
                log(ev="F6_desktop_reveal", it=it, key=key, reveal=s.get("reveal"), phoneRect=s.get("phoneRect"))
                await pg3.screenshot(path=f"{OUT}/chk13f-{key}-reveal-1440.png")
            if s.get("phaseInput") and key:
                log(ev="F6_desktop_input", it=it, key=key, ta=s.get("ta"))
                break
            await pg3.wait_for_timeout(2600)
            await fill_step(pg3)
            bc = await ball_xy(pg3)
            if bc: await pg3.mouse.click(bc["x"], bc["y"])
            await pg3.wait_for_timeout(1200)
            if key == "gender":
                break
        await ctx3.close()
        # ---------- F8: identity at 750px, stale stored identity vs URL ----------
        ctx4 = await browser.new_context(viewport={"width": 750, "height": 844}, device_scale_factor=1)
        pg4 = await ctx4.new_page()
        await goto_retry(pg4, BASE, "identity-seed")
        await pg4.wait_for_timeout(8000)
        await pg4.evaluate("() => { try { localStorage.setItem('nayanet_smart_name', 'Walker Two'); localStorage.setItem('nayanet_smart_alias', 'walkertwo'); } catch(e){} }")
        await goto_retry(pg4, BASE + "identity.html?name=Fix%20Thirteen%20F&alias=fix13f1", "identity-750")
        await pg4.wait_for_timeout(8000)
        idm = await pg4.evaluate("""() => {
            const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
            const all = [...document.querySelectorAll('body *')].filter(e => e.children.length === 0 && (e.textContent||'').trim());
            const find = (txt) => all.filter(e => (e.textContent||'').includes(txt)).map(e => ({tag: e.tagName, cls: (e.className||'').toString().slice(0,60), text: (e.textContent||'').trim().slice(0,80), rect: r(e)}));
            const nameEls = find('Fix Thirteen F');
            const walkerEls = find('Walker Two');
            const certifies = find('This certifies that');
            // alias box: element containing the alias text fix13f1
            const aliasEls = find('fix13f1');
            // heading candidates: largest text near top
            const heads = [...document.querySelectorAll('h1,h2,h3')].map(e => ({tag: e.tagName, text: (e.textContent||'').trim().slice(0,60), rect: r(e)}));
            return {nameEls, walkerEls, certifies, aliasEls, heads,
                    bodyText: (document.body.innerText||'').slice(0, 600)};
        }""")
        log(ev="F8_identity_750", **idm)
        await pg4.screenshot(path=f"{OUT}/chk13f-identity-750.png")
        await ctx4.close()
        await browser.close()
        with open(f"{OUT}/chk13f-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE F DONE")

asyncio.run(main())
