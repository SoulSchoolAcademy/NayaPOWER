"""FIX16 probe C2 — close the Hub-door + pricing re-prove gap left by chk16b.
chk16b used a FRESH context for C, so localStorage held no saved walk and the
end screen never restored (probe artifact, not a page failure — the main probe
proved reload-restores-hired in-context, B_reload_hired_390). This probe seeds
the REAL saved state from the fix16chk1 walk (fix16chk1-saved-state.json,
taken verbatim from B_saved_answers) via add_init_script, then: real tap
"See my world" -> Hub About 18-answer search + cert no; real tap "Choose
plan" -> pricing URL. Plus one I-guide retry (E).
"""
import asyncio, json, time
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix16.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix16-walkthrough/evidence-chk"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

async def wait_end(page, tries=15):
    for _ in range(tries):
        await page.wait_for_timeout(5000)
        if await page.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"):
            return True
    return False

async def main():
    saved = open(f"{OUT}/fix16chk1-saved-state.json").read()
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        await ctx.add_init_script(f"try {{ localStorage.setItem('naya_welcome_right_v1:fix16chk1', {json.dumps(saved)}); }} catch(e){{}}")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto(BASE + "?walk=1&alias=fix16chk1", wait_until="commit", timeout=120000)
        ok = await wait_end(pg)
        log(ev="C2_end_ready", ready=ok)
        if ok:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            if b:
                await pg.mouse.click(b["x"], b["y"])
                await pg.wait_for_timeout(9000)
                log(ev="C2_hub", url=pg.url[:300])
                about = await pg.evaluate("() => document.body.innerText")
                log(ev="C2_hub_text", text=about[:3000])
                answers = {
                    "motto": "Fix16 motto answer", "vision": "Fix16 vision answer",
                    "mission": "Fix16 mission answer", "promise": "Fix16 promise answer",
                    "gift": "Fix16 gift answer", "unique": "Fix16 unique answer",
                    "work": "Fix16 work answer", "education": "Fix16 education answer",
                    "experience": "Fix16 experience answer", "achievements": "Fix16 achievements answer",
                    "values": "Fix16 values_stand answer", "usefor": "Fix16 usefor answer",
                    "connect": "Fix16 connect answer", "dontlove": "Fix16 dontlove answer",
                    "thing": "Fix16 thing answer", "sport": "Fix16 favorites answer",
                    "city": "Toronto", "province": "Ontario",
                }
                found = {k: (v in about) for k, v in answers.items()}
                m = __import__("re").search(r"Certificate[^\\n]*", about)
                log(ev="C2_hub_about_answers", found=found, nFound=sum(found.values()), nTotal=len(found),
                    certLine=m.group(0) if m else None)
        await pg.goto(BASE + "?walk=1&alias=fix16chk1", wait_until="commit", timeout=120000)
        ok2 = await wait_end(pg)
        b2 = await pg.evaluate("() => { const e=document.getElementById('fpWalkPricing'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
        if b2:
            await pg.mouse.click(b2["x"], b2["y"])
            await pg.wait_for_timeout(8000)
            log(ev="C2_pricing", ready=ok2, url=pg.url[:300])
        log(ev="C2_errors", pageerrors=errs[:10])
        await ctx.close()
        # E retry: I-guide in its own fresh context
        try:
            ctx5 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg5 = await ctx5.new_page()
            await pg5.goto(BASE + "?walk=1&name=Checker%20Sixteen%20C&alias=fix16chk3", wait_until="commit", timeout=120000)
            await pg5.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            await pg5.wait_for_timeout(3000)
            for attempt in (1, 2):
                s5 = await pg5.evaluate("""() => { const b=document.querySelector('#bdSingle .bd-info-btn, #bdSingle [class*=info-btn]'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height}; }""")
                if s5: await pg5.mouse.click(s5["x"], s5["y"])
                await pg5.wait_for_timeout(2000)
                g = await pg5.evaluate("""() => { const els=[...document.querySelectorAll('#bdSingle *')].filter(e=>e.offsetParent!==null && (e.textContent||'').includes('HOW THIS ONE WORKS')); return els.length; }""")
                log(ev="E2_i_guide_open", attempt=attempt, guideVisible=g)
                if g: break
            x = await pg5.evaluate("""() => { const b=[...document.querySelectorAll('#bdSingle button')].find(x => (x.textContent||'').trim() === '\\u00d7' || (x.getAttribute('aria-label')||'').toLowerCase().includes('close')); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height}; }""")
            log(ev="E2_i_guide_x", x=x)
            if x and x.get("w"): await pg5.mouse.click(x["x"], x["y"])
            await pg5.wait_for_timeout(1200)
            g2 = await pg5.evaluate("() => { const ph=document.querySelector('#bdSingle .bd-phone'); const els=[...document.querySelectorAll('#bdSingle *')].filter(e=>e.offsetParent!==null && (e.textContent||'').includes('HOW THIS ONE WORKS')); return {key: ph ? ph.getAttribute('data-key') : null, guideStillVisible: els.length}; }")
            log(ev="E2_i_guide_closed", **g2)
            await ctx5.close()
        except Exception as e:
            log(ev="E2_i_guide_ERR", err=str(e)[:200])
        await browser.close()
        with open(f"{OUT}/chk16c-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
