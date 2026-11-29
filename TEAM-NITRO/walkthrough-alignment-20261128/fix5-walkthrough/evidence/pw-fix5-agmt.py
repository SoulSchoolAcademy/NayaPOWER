# FIX5: do the 4x 503 agmt images end up broken in the DOM, or did they recover?
# Loads the walk as fix5nova (already certified, cert 000942), waits, dumps every
# img whose src contains 'agmt-' with complete/naturalWidth, plus a repeat
# bad-response tally per URL (to see if a 200 followed the 503).
import asyncio, json, os, sys
from playwright.async_api import async_playwright

OUT = os.path.dirname(os.path.abspath(__file__))
URL = "https://official-walkthrough-staging.nayapower.workers.dev/?walk=1&name=Fix5nova&alias=fix5nova&cert=000942"

async def main():
    seen = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844})
        page = await ctx.new_page()
        page.on("response", lambda r: seen.__setitem__(r.url.split("/")[-1], seen.get(r.url.split("/")[-1], []) + [r.status]) if "agmt-" in r.url else None)
        await page.goto(URL, wait_until="commit", timeout=300000)
        # seed the vault key the cert page would have stored, then reload so the walk verifies
        await page.evaluate("() => { try { localStorage.setItem('nayanet_vault_key','nayanet_key_fix5drv1'); localStorage.setItem('nayanet_smart_alias','fix5nova'); localStorage.setItem('nayanet_smart_name','Fix5nova'); return true; } catch(e){ return false; } }")
        await page.reload(wait_until="commit", timeout=300000)
        await page.wait_for_timeout(25000)
        imgs = await page.evaluate("""() => [...document.querySelectorAll('img')].filter(i => (i.src||'').includes('agmt-')).map(i => ({src: i.src.split('/').pop(), complete: i.complete, natW: i.naturalWidth}))""")
        print(json.dumps({"agmt_imgs": imgs, "statuses_by_file": seen}, indent=1))
        await browser.close()

asyncio.run(main())
