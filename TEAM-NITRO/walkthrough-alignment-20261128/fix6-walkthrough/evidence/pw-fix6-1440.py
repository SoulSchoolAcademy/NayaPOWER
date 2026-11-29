import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-staging.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix6-walkthrough/evidence"
TAG = "fix6-1440"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

GEOM = """() => {
  const q = (x) => document.querySelector(x);
  const rr = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), w: Math.round(b.width), h: Math.round(b.height)}; };
  const walkPh = q('#bdSingle .bd-phone');
  const endPh = q('#bdEndPhone .bd-phone');
  const ph = (walkPh && walkPh.offsetParent !== null) ? walkPh : endPh;
  if (!ph || ph.offsetParent === null) return {phone:false};
  const inner = ph.querySelector('.bd-inner');
  const foot = ph.querySelector('.bd-foot');
  const ball = ph.querySelector('.bd-ball .orb');
  const ics = inner ? getComputedStyle(inner) : null;
  const innerPadBottom = inner ? Math.round(inner.getBoundingClientRect().bottom - parseFloat(ics.borderBottomWidth)) : null;
  const br = ball ? ball.getBoundingClientRect() : null;
  const vh = window.innerHeight, vw = window.innerWidth;
  return {phone:true, which: walkPh && walkPh.offsetParent !== null ? 'walk' : 'end', key: ph.getAttribute('data-key'), vw: {w: vw, h: vh}, scrollY: Math.round(window.scrollY),
    phoneRect: rr(ph), innerRect: rr(inner), innerPadBottom: innerPadBottom, footRect: rr(foot), ballRect: rr(ball),
    wholeInViewport: br ? (br.top >= 0 && br.bottom <= vh && br.left >= 0 && br.right <= vw) : null,
    wholeInInner: br ? (br.bottom <= innerPadBottom) : null};
}"""

CARD = """() => {
  const ph = document.querySelector('#bdSingle .bd-phone');
  if (!ph) return {phone:false};
  const card = ph.querySelector('.bd-card');
  const cr = card.getBoundingClientRect();
  const fields = [...ph.querySelectorAll('.bd-field')].map((f) => {
    const lab = f.querySelector('label');
    const inp = f.querySelector('select, input[type=text]');
    const other = f.querySelector('input[data-fid$="-other"]');
    const lr = lab ? lab.getBoundingClientRect() : null;
    const ir = inp ? inp.getBoundingClientRect() : null;
    return {label: lab ? lab.textContent.slice(0,44) : '', hidden: f.classList.contains('bd-cascade-hidden'),
      labelRect: lr ? {top: Math.round(lr.top), bottom: Math.round(lr.bottom)} : null,
      inputRect: ir ? {top: Math.round(ir.top), bottom: Math.round(ir.bottom)} : null,
      otherVisible: other ? other.offsetParent !== null : null, otherVal: other ? other.value : null};
  });
  return {cardRect: {top: Math.round(cr.top), bottom: Math.round(cr.bottom)}, scrollH: card.scrollHeight, clientH: card.clientHeight, scrollTop: card.scrollTop, fields: fields};
}"""

async def shot(page, name):
    try:
        await page.screenshot(path=f"{OUT}/pw-{TAG}-{name}.png")
        return True
    except Exception as e:
        log(ev="shot_timeout", name=name, err=str(e)[:120]); return False

async def sel(page, fid, val):
    loc = page.locator(f'#bdSingle [data-fid="{fid}"]').first
    try:
        await loc.select_option(val, timeout=12000)
    except Exception:
        await page.wait_for_timeout(3000)
        await loc.select_option(val, timeout=12000)
    await page.wait_for_timeout(350)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"}, args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        # entrance
        await page.goto(BASE, wait_until="commit", timeout=180000)
        await page.wait_for_timeout(5000)
        await shot(page, "entrance")
        log(ev="entrance", url=page.url)
        # seed fresh walk state for fix6nova2, open step 1
        await page.evaluate("""() => { localStorage.setItem('naya_welcome_right_v1', JSON.stringify({alias:'fix6nova2', idx:0, answers:{}, topics:[], reveal:null})); return true; }""")
        await page.goto(BASE + "?walk=1&name=Fix6nova2&alias=fix6nova2", wait_until="commit", timeout=180000)
        for _ in range(30):
            await page.wait_for_timeout(2000)
            if await page.evaluate("() => { const b=document.getElementById('bdSingle'); return b && b.childElementCount>0; }"):
                break
        await page.wait_for_timeout(1000)
        g = await page.evaluate(GEOM)
        log(ev="geom1440", step="live", geom=g)
        await shot(page, "step-live")
        # fill live -> age_lang -> gender -> favorites
        await sel(page, "country", "canada"); await sel(page, "province", "ontario"); await sel(page, "city", "toronto")
        await page.locator('#bdSingle .bd-ball').first.click(timeout=5000, force=True); await page.wait_for_timeout(800)
        await sel(page, "age", "25-34"); await sel(page, "language", "english")
        await page.locator('#bdSingle .bd-ball').first.click(timeout=5000, force=True); await page.wait_for_timeout(800)
        await sel(page, "gender", "male"); await sel(page, "faith", "christianity"); await sel(page, "ethnicity", "white")
        await page.locator('#bdSingle .bd-ball').first.click(timeout=5000, force=True); await page.wait_for_timeout(800)
        st = await page.evaluate("() => { const ph=document.querySelector('#bdSingle .bd-phone'); return {key: ph ? ph.getAttribute('data-key') : null}; }")
        log(ev="at_favorites_1440", st=st)
        g = await page.evaluate(GEOM)
        log(ev="geom1440", step="favorites-arrival", geom=g)
        await sel(page, "brand", "nike")
        try:
            await page.locator('#bdSingle .bd-multisel[data-fid="music"] [data-msbox]').first.click(timeout=3000, force=True)
            await page.wait_for_timeout(500)
        except Exception as e:
            log(ev="msbox_ERR", err=str(e)[:100])
        for v in ("Rock", "Jazz"):
            try:
                await page.locator(f'#bdSingle [data-mslist="music"] input[value="{v}"]').first.check(timeout=3000, force=True)
            except Exception as e:
                log(ev="mscheck_ERR", v=v, err=str(e)[:100])
        try:
            await page.locator('#bdSingle [data-fid="artists"]').first.select_option("queen", timeout=4000)
        except Exception as e:
            log(ev="artists_ERR", err=str(e)[:100])
        await page.wait_for_timeout(350)
        await sel(page, "hobby", "gardening")
        try:
            await page.locator('#bdSingle [data-fid="loveelse"]').first.fill("sunsets and good books", timeout=4000)
        except Exception as e:
            log(ev="loveelse_ERR", err=str(e)[:100])
        g = await page.evaluate(GEOM)
        log(ev="geom1440", step="favorites-filled", geom=g)
        c = await page.evaluate(CARD)
        log(ev="card1440_filled", card=c)
        await shot(page, "favorites-filled")
        # reload -> resume at favorites
        await page.reload(wait_until="commit", timeout=180000)
        for _ in range(30):
            await page.wait_for_timeout(2000)
            if await page.evaluate("() => { const b=document.getElementById('bdSingle'); return b && b.childElementCount>0; }"):
                break
        await page.wait_for_timeout(1000)
        st = await page.evaluate("() => { const ph=document.querySelector('#bdSingle .bd-phone'); return {key: ph ? ph.getAttribute('data-key') : null}; }")
        g = await page.evaluate(GEOM)
        c = await page.evaluate(CARD)
        log(ev="resume1440", st=st, geom=g, card=c)
        await shot(page, "favorites-resume")
        # end screen at 1440 via seeded completed state for fix6nova (cert 000946, completed server-side)
        await page.evaluate("""() => { localStorage.setItem('naya_welcome_right_v1', JSON.stringify({alias:'fix6nova', idx:25, answers:{}, topics:[], reveal:{cert_no:'000946', ambassador_link:'https://fix6nova.nayanet.app/joinus?ref=fix6nova'}})); return true; }""")
        await page.goto(BASE + "?walk=1&name=Fix6nova&alias=fix6nova&cert=000946", wait_until="commit", timeout=180000)
        for _ in range(30):
            await page.wait_for_timeout(2000)
            if await page.evaluate("() => { const e=document.getElementById('bdEndPhone'); return e ? e.offsetParent!==null : false; }"):
                break
        await page.wait_for_timeout(3000)
        end = await page.evaluate("""() => { const e=document.getElementById('bdEndPhone'); const q=document.getElementById('fpWalkQ'); const c=document.getElementById('fpWalkCertLine'); const f=document.getElementById('fpWalkFailLine'); return {endVis: e?e.offsetParent!==null:false, title: q?q.innerText:'', certText: c?c.innerText:'', failHidden: f?f.hidden:true, failText: f?f.innerText:''}; }""")
        g = await page.evaluate(GEOM)
        log(ev="end1440", end=end, geom=g)
        await shot(page, "end-settled")
        await page.wait_for_timeout(10000)
        end2 = await page.evaluate("""() => { const c=document.getElementById('fpWalkCertLine'); const l=document.getElementById('fpWalkLink'); return {certText: c?c.innerText:'', link: l?l.innerText:''}; }""")
        g2 = await page.evaluate(GEOM)
        log(ev="end1440_settled", end=end2, geom=g2)
        await shot(page, "end-settled2")
        log(ev="page_errors", errors=errs[:10])
        with open(f"{OUT}/pw-{TAG}-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        await browser.close()

asyncio.run(main())
