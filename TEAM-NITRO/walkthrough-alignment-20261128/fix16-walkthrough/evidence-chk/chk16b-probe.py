"""FIX16 follow-up probe (compact) — sections C/D/E only; the full walk (B)
already landed in chk16-probe.py (26/26, Vault 22 rows, end 390/751, reload).
C: end screen -> See my world (real tap) -> Hub About 18-answer search;
   pricing tap. D: identity certified state at 750px. E: I-guide open + X-close.
Fresh browser, same staged fix16 link, identity fix16chk1 (completed walk).
"""
import asyncio, json, time
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix16.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix16-walkthrough/evidence-chk"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

async def goto_retry(page, url, tag):
    for a in range(4):
        try:
            resp = await page.goto(url, wait_until="commit", timeout=120000)
            if resp and resp.status == 200: return 200
        except Exception as e:
            log(ev="goto_retry", tag=tag, attempt=a, err=str(e)[:120])
        await page.wait_for_timeout(5000)
    return None

async def wait_end(page, tries=15):
    for _ in range(tries):
        await page.wait_for_timeout(5000)
        if await page.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"):
            return True
    return False

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ---------- C: Hub handoff + pricing ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(pg, BASE + "?walk=1&alias=fix16chk1", "end-reload")
        ok = await wait_end(pg)
        log(ev="C_end_ready", ready=ok)
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            if b:
                await pg.mouse.click(b["x"], b["y"])
                await pg.wait_for_timeout(9000)
                log(ev="C_hub", url=pg.url[:300])
                hubtext = await pg.evaluate("() => document.body.innerText.slice(0, 800)")
                log(ev="C_hub_text", text=hubtext)
                # About
                how = None; err = None
                try:
                    await pg.locator("text=About").first.click(timeout=8000); how = "normal-click"
                except Exception as e1:
                    try:
                        await pg.locator("text=About").first.click(timeout=8000, force=True); how = "force-click"
                    except Exception as e2:
                        try:
                            await pg.evaluate("""() => { const els=[...document.querySelectorAll('button')].filter(x => (x.textContent||'').trim().includes('About')); if (els[0]) els[0].click(); else throw new Error('no button About'); }""")
                            how = "js-click"
                        except Exception as e3:
                            err = f"normal:{str(e1)[:80]} force:{str(e2)[:80]} js:{str(e3)[:80]}"
                await pg.wait_for_timeout(5000)
                about = await pg.evaluate("() => document.body.innerText")
                log(ev="C_hub_about", how=how, err=err, text=about[:4000])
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
                log(ev="C_hub_about_answers", found=found, nFound=sum(found.values()), nTotal=len(found))
        except Exception as e:
            log(ev="C_ERR", err=str(e)[:200])
        try:
            await pg.goto(BASE + "?walk=1&alias=fix16chk1", wait_until="commit", timeout=120000)
            ok2 = await wait_end(pg)
            b2 = await pg.evaluate("() => { const e=document.getElementById('fpWalkPricing'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            if b2:
                await pg.mouse.click(b2["x"], b2["y"])
                await pg.wait_for_timeout(8000)
                log(ev="C_pricing", ready=ok2, url=pg.url[:300])
        except Exception as e:
            log(ev="C_pricing_ERR", err=str(e)[:200])
        log(ev="C_errors", pageerrors=errs[:10])
        await ctx.close()
        # ---------- D: identity certified state at 750px ----------
        try:
            ctx4 = await browser.new_context(viewport={"width": 750, "height": 844}, device_scale_factor=1)
            pg4 = await ctx4.new_page()
            errs4 = []
            pg4.on("pageerror", lambda e: errs4.append(str(e)[:200]))
            await goto_retry(pg4, BASE + "identity.html?name=Checker%20Sixteen&alias=fix16chk1", "identity-750")
            await pg4.wait_for_timeout(10000)
            idm = await pg4.evaluate("""() => {
              const find = (txt) => { const els=[...document.querySelectorAll('body *')].filter(e => e.children.length===0 && (e.textContent||'').includes(txt)); return els.map(e=>e.textContent.trim().slice(0,60)); };
              return {nameEls: find('Checker Sixteen'), aliasEls: find('fix16chk1'),
                certifies: find('This certifies that').length,
                certNo: (document.body.innerText.match(/No\\.\\s*\\d{3,}/)||[null])[0],
                txtHead: document.body.innerText.slice(0, 600)}; }""")
            log(ev="D_identity_750", **idm, pageerrors=errs4[:5])
            await ctx4.close()
        except Exception as e:
            log(ev="D_identity_ERR", err=str(e)[:200])
        # ---------- E: I-guide ----------
        try:
            ctx5 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg5 = await ctx5.new_page()
            await goto_retry(pg5, BASE + "?walk=1&name=Checker%20Sixteen%20C&alias=fix16chk3", "iguide")
            await pg5.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            await pg5.wait_for_timeout(3000)
            s5 = await pg5.evaluate("""() => { const b=document.querySelector('#bdSingle .bd-info-btn, #bdSingle [class*=info-btn]'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height}; }""")
            log(ev="E_i_button", btn=s5)
            if s5: await pg5.mouse.click(s5["x"], s5["y"])
            await pg5.wait_for_timeout(1500)
            g = await pg5.evaluate("""() => { const els=[...document.querySelectorAll('#bdSingle *')].filter(e=>e.offsetParent!==null && (e.textContent||'').includes('HOW THIS ONE WORKS')); return {guideVisible: els.length}; }""")
            log(ev="E_i_guide_open", **g)
            x = await pg5.evaluate("""() => { const b=[...document.querySelectorAll('#bdSingle button')].find(x => (x.textContent||'').trim() === '\\u00d7' || (x.getAttribute('aria-label')||'').toLowerCase().includes('close')); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }""")
            log(ev="E_i_guide_x", x=x)
            if x: await pg5.mouse.click(x["x"], x["y"])
            await pg5.wait_for_timeout(1200)
            g2 = await pg5.evaluate("() => { const ph=document.querySelector('#bdSingle .bd-phone'); const els=[...document.querySelectorAll('#bdSingle *')].filter(e=>e.offsetParent!==null && (e.textContent||'').includes('HOW THIS ONE WORKS')); return {key: ph ? ph.getAttribute('data-key') : null, guideStillVisible: els.length}; }")
            log(ev="E_i_guide_closed", **g2)
            await ctx5.close()
        except Exception as e:
            log(ev="E_i_guide_ERR", err=str(e)[:200])
        await browser.close()
        with open(f"{OUT}/chk16b-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
