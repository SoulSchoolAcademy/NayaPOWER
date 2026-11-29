"""FIX10 D9 retest — returning fix9chk1 with a stale vault key.
Logs EVERY response (status + url + body preview for the identities GET)
and the vault key after, to settle whether the adoption recovers.
"""
import asyncio, json
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-staging.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix10-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

ANS = {k: "Maker answer for " + k for k in ["live","age_lang","gender","favorites","sports","skills","connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","education","experience","achievements","values_stand","usefor","nayanet1","nayanet2"]}

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        net = []
        async def on_resp(resp):
            u = resp.url
            if "welcome/complete" in u or "nayanet_identities" in u:
                body = ""
                if "nayanet_identities" in u and resp.request.method == "GET":
                    try:
                        body = (await resp.text())[:300]
                    except Exception as e:
                        body = "BODY_READ_ERR " + str(e)[:80]
                net.append({"m": resp.request.method, "status": resp.status, "url": u[:160], "body": body})
                log(ev="net", **net[-1])
        page.on("response", on_resp)
        await page.goto(BASE + "?walk=1&name=Fix9chk1&alias=fix9chk1", wait_until="commit", timeout=120000)
        await page.wait_for_selector('#bdSingle .bd-phone', timeout=90000)
        await page.wait_for_timeout(2000)
        await page.evaluate("""(args) => {
          const [alias, name, idx, answers, vault] = args;
          localStorage.setItem('naya_welcome_right_v1:' + alias, JSON.stringify({alias, answers, topics: [], reveal: null, idx}));
          localStorage.setItem('nayanet_smart_name', name);
          localStorage.setItem('nayanet_smart_alias', alias);
          if (vault) localStorage.setItem('nayanet_vault_key', vault);
        }""", ["fix9chk1", "Fix9chk1", 25, ANS, "stale-vault-key-checker"])
        await page.reload(wait_until="commit", timeout=120000)
        await page.wait_for_selector('#bdSingle .bd-phone', timeout=90000)
        await page.wait_for_timeout(2000)
        for attempt in range(5):
            end_vis = await page.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }")
            if end_vis:
                break
            c = await page.evaluate("() => { const b = document.querySelector('#bdSingle .bd-ball'); if (!b) return null; const r = b.getBoundingClientRect(); return {x: r.x + r.width/2, y: r.y + r.height/2}; }")
            if c:
                await page.mouse.click(c["x"], c["y"])
            await page.wait_for_timeout(9000)
        st = await page.evaluate("""() => ({
          endVisible: (document.getElementById('bdEndPhone')||{}).hidden === false,
          title: (document.getElementById('fpWalkQ')||{}).textContent || '',
          failHidden: (document.getElementById('fpWalkFailLine')||{}).hidden,
          failText: (document.getElementById('fpWalkFailLine')||{}).textContent || '',
          readyHidden: (document.getElementById('fpWalkReadyLine')||{}).hidden,
          vaultKey: localStorage.getItem('nayanet_vault_key') || '',
        })""")
        log(ev="d9_retest_result", **st)
        await page.screenshot(path=f"{OUT}/fix10-d9-retest-390.png")
        await ctx.close()
        await browser.close()
        with open(f"{OUT}/fix10-d9-retest-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("D9 RETEST DONE")

asyncio.run(main())
