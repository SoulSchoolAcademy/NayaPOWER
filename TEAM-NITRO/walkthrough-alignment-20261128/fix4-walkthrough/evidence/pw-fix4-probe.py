"""FIX4 quick visual probe — leak / marble ball / dropdown mics, 390x844 + 1440x900.
No walk completion, no cert claim: loads ?walk=1 directly (walk UI needs no cert).
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-staging.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix4-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

async def measure(page, tag):
    return await page.evaluate("""() => {
      const ph = document.querySelector('#bdSingle .bd-phone');
      if (!ph) return {phone:false};
      const ball = ph.querySelector('.bd-ball .orb');
      const br = ball ? ball.getBoundingClientRect().toJSON() : null;
      const cs = ball ? getComputedStyle(ball) : null;
      const marble = ph.querySelector('.bd-ball .orb .marble');
      const mcs = marble ? getComputedStyle(marble) : null;
      const mics = [...ph.querySelectorAll('.bd-micbtn')].map(m => ({
        vis: m.offsetParent !== null,
        inField: !!(m.closest('.bd-field')),
        fieldType: (() => { const f = m.closest('.bd-field'); if (!f) return 'answer-row';
          const inp = f.querySelector('input[type=text]:not([data-fid$="-other"])');
          const sel = f.querySelector('select'); const ms = f.querySelector('.bd-multisel');
          if (ms) return 'multisel'; if (sel) return 'select'; if (inp) return 'text'; return 'other'; })(),
        label: (() => { const f = m.closest('.bd-field'); const l = f ? f.querySelector('label') : null; return l ? l.textContent : 'answer-box'; })()
      }));
      const leak = document.body.innerText.includes('FAMILY ORB + BUTTON');
      const leakCSS = (document.body.innerText.match(/NayaNET ELEMENT FAMILY/g)||[]).length;
      return {phone:true, key: ph.getAttribute('data-key'), step: ph.getAttribute('data-step'), phase: ph.className,
        ballRect: br, ballW: cs ? cs.width : null, ballH: cs ? cs.height : null,
        marbleBg: mcs ? mcs.backgroundImage.slice(0, 80) : null, marbleW: marble ? marble.getBoundingClientRect().width : null,
        mics: mics, leakVisible: leak, leakMentions: leakCSS,
        phoneRect: ph.getBoundingClientRect().toJSON()};
    }""")

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"}, args=["--no-sandbox"])
        # --- 390x844 phone ---
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(BASE + "?walk=1&name=Probe&alias=fix4probe", wait_until="commit", timeout=300000)
        vis = False
        for _ in range(120):
            await page.wait_for_timeout(2000)
            vis = await page.evaluate("() => { const w=document.getElementById('fpWalk'); const b=document.getElementById('bdSingle'); return w ? (!w.hidden && b && b.childElementCount>0) : false; }")
            if vis:
                break
        log(ev="walk_visible", vis=vis, url=page.url)
        await page.wait_for_timeout(1500)
        # step 1 = live (3 dropdowns)
        m = await measure(page, "live")
        log(ev="measure", step="live", m=m)
        await page.screenshot(path=f"{OUT}/pw-fix4-390-live.png")
        # fill live -> age_lang
        for fid, val in (("country", "canada"), ("province", "ontario"), ("city", "toronto")):
            try:
                await page.locator(f'#bdSingle [data-fid="{fid}"]').first.select_option(val, timeout=5000)
                await page.wait_for_timeout(300)
            except Exception as e:
                log(ev="fill_err", fid=fid, err=str(e)[:120])
        await page.locator('#bdSingle .bd-ball').first.click(timeout=5000, force=True)
        await page.wait_for_timeout(900)
        m = await measure(page, "age_lang")
        log(ev="measure", step="age_lang", m=m)
        await page.screenshot(path=f"{OUT}/pw-fix4-390-agelang.png")
        # fill age_lang -> gender
        for fid, val in (("age", "25-34"), ("language", "english")):
            try:
                await page.locator(f'#bdSingle [data-fid="{fid}"]').first.select_option(val, timeout=5000)
                await page.wait_for_timeout(300)
            except Exception as e:
                log(ev="fill_err", fid=fid, err=str(e)[:120])
        await page.locator('#bdSingle .bd-ball').first.click(timeout=5000, force=True)
        await page.wait_for_timeout(900)
        m = await measure(page, "gender")
        log(ev="measure", step="gender", m=m)
        await page.screenshot(path=f"{OUT}/pw-fix4-390-gender.png")
        # fill gender -> favorites (has the one text field loveelse)
        for fid, val in (("gender", "male"), ("faith", "christianity"), ("ethnicity", "white")):
            try:
                await page.locator(f'#bdSingle [data-fid="{fid}"]').first.select_option(val, timeout=5000)
                await page.wait_for_timeout(300)
            except Exception as e:
                log(ev="fill_err", fid=fid, err=str(e)[:120])
        await page.locator('#bdSingle .bd-ball').first.click(timeout=5000, force=True)
        await page.wait_for_timeout(900)
        m = await measure(page, "favorites")
        log(ev="measure", step="favorites", m=m)
        await page.screenshot(path=f"{OUT}/pw-fix4-390-favorites.png")
        log(ev="page_errors_390", errors=errs[:10])
        await ctx.close()
        # --- 1440x900 desktop ---
        ctx2 = await browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page2 = await ctx2.new_page()
        await page2.goto(BASE, wait_until="commit", timeout=300000)
        await page2.wait_for_timeout(8000)
        leak2 = await page2.evaluate("() => ({leak: document.body.innerText.includes('FAMILY ORB + BUTTON'), mentions: (document.body.innerText.match(/NayaNET ELEMENT FAMILY/g)||[]).length, scrolled: document.body.innerText.includes('FAMILY ORB')})")
        log(ev="desktop_entrance", leak=leak2)
        await page2.screenshot(path=f"{OUT}/pw-fix4-1440-entrance.png")
        await page2.goto(BASE + "?walk=1&name=Probe&alias=fix4probe", wait_until="commit", timeout=300000)
        vis2 = False
        for _ in range(120):
            await page2.wait_for_timeout(2000)
            vis2 = await page2.evaluate("() => { const w=document.getElementById('fpWalk'); const b=document.getElementById('bdSingle'); return w ? (!w.hidden && b && b.childElementCount>0) : false; }")
            if vis2:
                break
        log(ev="desktop_walk_visible", vis=vis2)
        await page2.wait_for_timeout(1500)
        m2 = await measure(page2, "live-desktop")
        log(ev="measure", step="live-desktop", m=m2)
        await page2.screenshot(path=f"{OUT}/pw-fix4-1440-live.png")
        # scroll to very bottom of the page: leak text would sit below the phone
        await page2.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
        await page2.wait_for_timeout(1200)
        leak3 = await page2.evaluate("() => ({leak: document.body.innerText.includes('FAMILY ORB + BUTTON')})")
        log(ev="desktop_bottom", leak=leak3)
        await page2.screenshot(path=f"{OUT}/pw-fix4-1440-bottom.png")
        await browser.close()
        with open(f"{OUT}/pw-fix4-probe-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        log(ev="done")

asyncio.run(main())
