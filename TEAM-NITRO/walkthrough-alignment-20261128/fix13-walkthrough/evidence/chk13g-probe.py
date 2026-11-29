"""FIX13g focused probe — staged fix13 link only, build f2c1ec76.
G1 guard, done right: on motto, the moment the input phase appears,
    tap the ball twice 250ms apart WITHOUT filling -> must stay on
    motto in input phase; then fill + tap -> advances to vision.
G2 full walk (alias fix13g1) -> saved state read (fix12 pattern):
    all 23 input steps save a non-empty answer; 3 info keys present.
G3 desktop reveal first paint (alias fix13g2, 1440x900): poll every
    500ms after each render; example text bottom inside the phone.
G4 identity at 750x700 + 768x800: certifies vs date-digit rects,
    alias box vs heading; screenshots.
G5 values_stand placeholder: stand ph is "In your own words" and
    renders whole at 390x844 (screenshot).
"""
import asyncio, json
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix13.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix13-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

STEP_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
  const ph = document.querySelector('#bdSingle .bd-phone');
  const rev = ph ? ph.querySelector('.bd-reveal-card') : null;
  const revEx = ph ? ph.querySelector('.bd-reveal-ex') : null;
  return {
    key: ph ? ph.getAttribute('data-key') : null,
    revealed: ph ? ph.classList.contains('bd-revealed') : false,
    phaseInput: ph ? ph.classList.contains('bd-phase-input') : false,
    phoneRect: ph ? r(ph) : null,
    reveal: rev && ph.classList.contains('bd-revealed') ? {rect: r(rev), exBottom: revEx ? Math.round(revEx.getBoundingClientRect().bottom) : null, exWholeInPhone: !!(ph && revEx && revEx.getBoundingClientRect().bottom <= ph.getBoundingClientRect().bottom - 1)} : null,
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
            try: await ins.nth(i).fill("Fix13g answer", timeout=3000)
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
        # ---------- G1+G2+G5: full walk, alias fix13g1, 390x844 ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(page, BASE + "?walk=1&name=Fix%20Thirteen%20G&alias=fix13g1", "walk-g")
        try:
            await page.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
        except Exception:
            log(ev="G_phone_NEVER")
            with open(f"{OUT}/chk13g-log.json", "w") as f: json.dump(LOG, f, indent=1)
            print("PROBE G DONE (no phone)"); return
        seen = []
        guard_done = False
        for it in range(80):
            s = await page.evaluate(STEP_JS)
            if s["endVisible"]:
                log(ev="G_walk_end_visible", it=it); break
            key = s.get("key")
            if not key:
                await page.wait_for_timeout(1000); continue
            if not seen or seen[-1] != key:
                seen.append(key)
            # G1: guard test on motto, the instant input phase appears
            if key == "motto" and not guard_done:
                for _ in range(30):
                    s_g = await page.evaluate(STEP_JS)
                    if s_g.get("phaseInput") and s_g.get("key") == "motto":
                        break
                    await page.wait_for_timeout(200)
                bc = await ball_xy(page)
                if bc:
                    await page.mouse.click(bc["x"], bc["y"])
                    await page.wait_for_timeout(250)
                    await page.mouse.click(bc["x"], bc["y"])
                    await page.wait_for_timeout(900)
                    s_g2 = await page.evaluate(STEP_JS)
                    log(ev="G1_guard", still_on_motto=(s_g2.get("key") == "motto"),
                        still_input_phase=s_g2.get("phaseInput"), key_after=s_g2.get("key"))
                    guard_done = True
                    await fill_step(page)
                    bc2 = await ball_xy(page)
                    if bc2:
                        await page.mouse.click(bc2["x"], bc2["y"])
                    await page.wait_for_timeout(1200)
                    s_g3 = await page.evaluate(STEP_JS)
                    log(ev="G1_after_fill_tap", key=s_g3.get("key"), advanced=(s_g3.get("key") == "vision"))
                    continue
            # G5: values_stand placeholder screenshot
            if key == "values_stand" and s.get("phaseInput"):
                vs = await page.evaluate("() => [...document.querySelectorAll('#bdSingle input[type=text]')].map(i => i.getAttribute('placeholder'))")
                log(ev="G5_placeholders", placeholders=vs)
                await page.screenshot(path=f"{OUT}/chk13g-values-stand-390.png")
            await page.wait_for_timeout(2600)
            await fill_step(page)
            bc = await ball_xy(page)
            if bc:
                await page.mouse.click(bc["x"], bc["y"])
            await page.wait_for_timeout(1200)
        log(ev="G_walk_done", keys_seen=seen, n_keys=len(seen))
        try:
            ans = await page.evaluate("() => { const k = Object.keys(localStorage).filter(x => x.includes('fix13g1')); return k.map(x => ({k: x, v: (localStorage.getItem(x)||'').slice(0, 3000)})); }")
            log(ev="G2_saved_answers", entries=ans)
        except Exception as e:
            log(ev="G2_saved_answers_ERR", err=str(e)[:150])
        for _ in range(30):
            await page.wait_for_timeout(2000)
            if await page.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        log(ev="G_end", endVisible=await page.evaluate("() => { const e=document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"))
        log(ev="G_errors", pageerrors=errs[:10])
        await ctx.close()
        # ---------- G3: desktop reveal sampling, alias fix13g2 ----------
        ctx3 = await browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg3 = await ctx3.new_page()
        await goto_retry(pg3, BASE + "?walk=1&name=Fix%20Thirteen%20G&alias=fix13g2", "desktop-reveal-g")
        try:
            await pg3.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
        except Exception:
            log(ev="G3_desktop_phone_NEVER")
        for step_no in range(3):
            # poll every 500ms for 6s after this step renders
            rev_seen = None
            for _ in range(12):
                s = await pg3.evaluate(STEP_JS)
                if s.get("revealed"):
                    rev_seen = s
                    log(ev="G3_desktop_reveal", step_no=step_no, key=s.get("key"), reveal=s.get("reveal"), phoneRect=s.get("phoneRect"))
                    await pg3.screenshot(path=f"{OUT}/chk13g-{s.get('key')}-reveal-1440.png")
                    break
                if s.get("phaseInput"):
                    break
                await pg3.wait_for_timeout(500)
            if rev_seen is None:
                log(ev="G3_desktop_reveal_MISSED", step_no=step_no)
            # advance this step: wait for input, fill, tap
            for _ in range(20):
                s = await pg3.evaluate(STEP_JS)
                if s.get("phaseInput") or s.get("endVisible"):
                    break
                await pg3.wait_for_timeout(500)
            await fill_step(pg3)
            bc = await ball_xy(pg3)
            if bc: await pg3.mouse.click(bc["x"], bc["y"])
            await pg3.wait_for_timeout(1200)
        await ctx3.close()
        # ---------- G4: identity at 750x700 + 768x800 ----------
        for (w, h) in [(750, 700), (768, 800)]:
            ctx4 = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg4 = await ctx4.new_page()
            await goto_retry(pg4, BASE + "identity.html?name=Fix%20Thirteen%20G&alias=fix13g1", f"identity-{w}x{h}")
            await pg4.wait_for_timeout(8000)
            idm = await pg4.evaluate("""() => {
                const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right), w: Math.round(x.width), h: Math.round(x.height)}; };
                const cert = [...document.querySelectorAll('.cert-certifies')].map(e => ({text: (e.textContent||'').trim(), rect: r(e)}));
                const heads = [...document.querySelectorAll('h1,h2,h3')].map(e => ({tag: e.tagName, text: (e.textContent||'').trim().slice(0,50), rect: r(e)}));
                const aliasBox = [...document.querySelectorAll('input')].map(e => ({ph: e.getAttribute('placeholder'), value: e.value, rect: r(e)}));
                const dateBits = [...document.querySelectorAll('.cert-date *, .cert-date')].slice(0, 12).map(e => ({cls: (e.className||'').toString().slice(0,40), text: (e.textContent||'').trim().slice(0,20), rect: r(e)}));
                return {cert, heads, aliasBox, dateBits,
                        overlapCertDate: cert.length && dateBits.length ? cert.some(c => dateBits.some(d => !(d.rect.bottom <= c.rect.top || d.rect.top >= c.rect.bottom) && !(d.rect.right <= c.rect.left || d.rect.left >= c.rect.right))) : null};
            }""")
            log(ev="G4_identity", viewport=f"{w}x{h}", **idm)
            await pg4.screenshot(path=f"{OUT}/chk13g-identity-{w}x{h}.png")
            await ctx4.close()
        await browser.close()
        with open(f"{OUT}/chk13g-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE G DONE")

asyncio.run(main())
