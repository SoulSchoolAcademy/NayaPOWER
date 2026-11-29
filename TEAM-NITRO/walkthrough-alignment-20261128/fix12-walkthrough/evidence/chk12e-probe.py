"""FIX12e — Hub About/Settings inner content, direct navigation.
The See-my-world TAP itself is already proven twice (chk12 + chk12c C_hub:
lands on Hub R23 with the walk params). What remains is the PANELS: chk12c's
normal Playwright click timed out (the Hub buttons breathe, so the stability
check never passes) and chk12d's run never left the walk (fresh context has
no localStorage, so the completed walk restarted at step 1 — probe error,
not a page defect). This probe navigates DIRECTLY to the exact Hub URL the
tap builds (same base + same params, minus loves/goal which the truncated
logs did not preserve), then force-clicks About/Settings in the Hub frame
and captures the panel text. No walk state needed: the Hub reads the URL.
"""
import asyncio, json
from playwright.async_api import async_playwright

HUB = ("https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html"
       "&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd"
       "&name=Fix&alias=fix12c1&country=Canada&age=Under%2018&gender=Male&faith=Christianity&ethnicity=Black&language=English"
       "&skills=Technology%2C%20Fix12%20answer")
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix12-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto(HUB, wait_until="commit", timeout=300000)
        await pg.wait_for_timeout(10000)
        log(ev="E_hub_loaded", url=pg.url[:200], frames=[f.url[:120] for f in pg.frames])
        await pg.screenshot(path=f"{OUT}/chk12e-hub-390.png")
        for label in ("About", "Settings"):
            try:
                target = None
                for fr in pg.frames:
                    try:
                        if await fr.locator(f"text={label}").first.count():
                            target = fr; break
                    except Exception: pass
                if target is None:
                    log(ev="E_hub_inner_ERR", label=label, err="no frame contains the label"); continue
                how = "force-click"
                try:
                    await target.locator(f"text={label}").first.click(timeout=8000, force=True)
                except Exception as e:
                    how = "js-click-fallback"
                    await target.evaluate("""(lbl) => {
                        const els=[...document.querySelectorAll('button')].filter(x => (x.textContent||'').trim().includes(lbl));
                        if (els[0]) els[0].click(); else throw new Error('no button with text ' + lbl);
                    }""", label)
                await pg.wait_for_timeout(4000)
                txt = await target.evaluate("() => document.body.innerText.slice(0, 1200)")
                log(ev="E_hub_inner", label=label, how=how, text=txt)
                await pg.screenshot(path=f"{OUT}/chk12e-hub-{label.lower()}-390.png")
                await pg.go_back(timeout=15000)
                await pg.wait_for_timeout(4000)
            except Exception as e:
                log(ev="E_hub_inner_ERR", label=label, err=str(e)[:300])
        log(ev="E_errors", pageerrors=errs[:5])
        await ctx.close()
        await browser.close()
        with open(f"{OUT}/chk12e-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
