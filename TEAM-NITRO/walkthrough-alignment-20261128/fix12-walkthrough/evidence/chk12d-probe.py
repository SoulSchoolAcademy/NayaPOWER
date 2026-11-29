"""FIX12d follow-up probe — two leftovers from chk12c.
D-country: country select edge settled (wait 1.5s after choosing, past the
  300ms border-color transition) + screenshot. Fresh alias fix12d1, step 1 only.
C-hub: About/Settings inner content via force click (chk12c's normal click
  timed out: the Hub buttons breathe, so Playwright's stability check never
  passes) with a JS-click fallback; capture the frame's inner text.
"""
import asyncio, json
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix12.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix12-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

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
        # ---------- D: country edge, settled ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(pg, BASE + "?walk=1&name=Fix%20Twelve%20D&alias=fix12d1", "country")
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
        except Exception:
            log(ev="D_phone_NEVER", errors=errs[:5]); return
        await pg.wait_for_timeout(2000)
        rest = await pg.evaluate("() => { const s=document.querySelector('#bdSingle .bd-field select'); if(!s) return null; const cs=getComputedStyle(s); return {border: cs.borderColor, shadow: cs.boxShadow.slice(0,120), chosen: s.closest('.bd-field').classList.contains('bd-chosen')}; }")
        log(ev="D_country_rest", **(rest or {}))
        try:
            await pg.locator('#bdSingle .bd-field select').first.select_option(index=1, timeout=10000)
        except Exception as e:
            log(ev="D_select_ERR", err=str(e)[:150])
        await pg.wait_for_timeout(1500)
        lit = await pg.evaluate("() => { const s=document.querySelector('#bdSingle .bd-field select'); if(!s) return null; const cs=getComputedStyle(s); return {border: cs.borderColor, shadow: cs.boxShadow.slice(0,200), chosen: s.closest('.bd-field').classList.contains('bd-chosen'), val: s.value}; }")
        log(ev="D_country_lit_settled", **(lit or {}))
        await pg.screenshot(path=f"{OUT}/chk12d-country-lit-390.png")
        log(ev="D_errors", pageerrors=errs[:5])
        await ctx.close()
        # ---------- C: hub About/Settings via force click ----------
        ctx2 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg2 = await ctx2.new_page()
        errs2 = []
        pg2.on("pageerror", lambda e: errs2.append(str(e)[:200]))
        await goto_retry(pg2, BASE + "?walk=1&name=Fix%20Twelve%20C&alias=fix12c1", "hub-returning")
        for _ in range(15):
            await pg2.wait_for_timeout(5000)
            if await pg2.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"): break
        b = await pg2.evaluate("() => { const e=document.getElementById('fpWalkWorld'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
        if not b:
            log(ev="C_no_world_btn"); return
        await pg2.mouse.click(b["x"], b["y"])
        await pg2.wait_for_timeout(8000)
        log(ev="C_hub", url=pg2.url[:300])
        await pg2.screenshot(path=f"{OUT}/chk12d-hub-390.png")
        for label in ("About", "Settings"):
            try:
                target = None
                for fr in pg2.frames:
                    try:
                        if await fr.locator(f"text={label}").first.count():
                            target = fr; break
                    except Exception: pass
                if target is None:
                    log(ev="C_hub_inner_ERR", label=label, err="no frame contains the label"); continue
                how = "force-click"
                try:
                    await target.locator(f"text={label}").first.click(timeout=8000, force=True)
                except Exception as e:
                    how = "js-click-fallback"
                    await target.evaluate("""(lbl) => {
                        const els=[...document.querySelectorAll('button')].filter(x => (x.textContent||'').trim().includes(lbl));
                        if (els[0]) els[0].click(); else throw new Error('no button with text ' + lbl);
                    }""", label)
                await pg2.wait_for_timeout(4000)
                txt = await target.evaluate("() => document.body.innerText.slice(0, 900)")
                log(ev="C_hub_inner", label=label, how=how, text=txt)
                await pg2.screenshot(path=f"{OUT}/chk12d-hub-{label.lower()}-390.png")
                await pg2.go_back(timeout=15000)
                await pg2.wait_for_timeout(4000)
            except Exception as e:
                log(ev="C_hub_inner_ERR", label=label, err=str(e)[:300])
        log(ev="C_errors", pageerrors=errs2[:5])
        await ctx2.close()
        await browser.close()
        with open(f"{OUT}/chk12d-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
