"""FIX12f — Hub About/Settings inner content, direct navigation, main frame.
Findings from chk12e: the Hub is NOT iframed — the proof-host page IS the
main frame (plus two about:blank frames). chk12c's click timeout was never a
frame problem: the Hub buttons breathe forever, so Playwright's stability
check never passes. Fix: force-click in the main frame. Screenshots use
animations="disabled" and are wrapped — chk12e died on a screenshot that
waited 30s on fonts.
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

async def shot(pg, path):
    try:
        await pg.screenshot(path=path, timeout=20000, animations="disabled")
        return True
    except Exception as e:
        log(ev="shot_ERR", path=path.split('/')[-1], err=str(e)[:120]); return False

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
        base_text = await pg.evaluate("() => document.body.innerText.slice(0, 500)")
        log(ev="F_hub_loaded", base=base_text)
        await shot(pg, f"{OUT}/chk12f-hub-390.png")
        for label in ("About", "Settings"):
            try:
                btn = pg.locator(f"#aboutbtn" if label == "About" else f"text={label}").first
                n = await pg.locator(f"text={label}").count()
                log(ev="F_btn_found", label=label, text_matches=n)
                how = "force-click"
                try:
                    await pg.locator(f"text={label}").first.click(timeout=8000, force=True)
                except Exception as e:
                    how = "js-click-fallback"
                    await pg.evaluate("""(lbl) => {
                        const els=[...document.querySelectorAll('button')].filter(x => (x.textContent||'').trim().includes(lbl));
                        if (els[0]) els[0].click(); else throw new Error('no button with text ' + lbl);
                    }""", label)
                await pg.wait_for_timeout(4000)
                txt = await pg.evaluate("() => document.body.innerText.slice(0, 1500)")
                log(ev="F_hub_inner", label=label, how=how, url=pg.url[:200], text=txt)
                await shot(pg, f"{OUT}/chk12f-hub-{label.lower()}-390.png")
                await pg.go_back(timeout=15000)
                await pg.wait_for_timeout(4000)
            except Exception as e:
                log(ev="F_hub_inner_ERR", label=label, err=str(e)[:300])
        log(ev="F_errors", pageerrors=errs[:5])
        await ctx.close()
        await browser.close()
        with open(f"{OUT}/chk12f-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
