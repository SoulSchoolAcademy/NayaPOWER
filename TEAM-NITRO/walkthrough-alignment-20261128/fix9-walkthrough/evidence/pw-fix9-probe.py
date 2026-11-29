"""FIX9 probe: end screen at 390x844, real taps, fresh + taken aliases.
Run A (fresh alias fix9nova): seed a completed-but-uncertified walk at the
last step, tap the ball -> complete() 404s -> self-certify -> retry ->
hired screen. Two buttons only, ball whole in its board, orb beside label.
Run B (taken alias eyewalk1129): complete() 404s, certify 409-taken ->
fail screen geometry (the screen Shawn saw).
Usage: python3 pw-fix9-probe.py
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-staging.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix9-walkthrough/evidence"
KEYS = ["live","age_lang","gender","favorites","sports","skills","connect","motto",
        "vision","goal","mission","love","dontlove","thing","promise","gift","benefit",
        "unique","work","education","experience","achievements","values_stand",
        "usefor","nayanet1","nayanet2"]
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

MEASURE_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {x: Math.round(x.x), y: Math.round(x.y), w: Math.round(x.width), h: Math.round(x.height), top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right)}; };
  const vis = e => !!e && e.offsetParent !== null;
  const endPh = document.getElementById('bdEndPhone');
  const inner = endPh ? endPh.querySelector('.bd-inner') : null;
  const foot = endPh ? endPh.querySelector('.bd-foot') : null;
  const ball = document.getElementById('fpWalkEnter');
  const orb = ball ? ball.querySelector('.orb') : null;
  function btn(id){
    const b = document.getElementById(id);
    if (!b) return {id, exists: false};
    const o = b.querySelector('.orb');
    let labelRect = null, overlap = null;
    try {
      const tn = [...b.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
      if (tn && o) {
        const range = document.createRange(); range.selectNodeContents(tn);
        labelRect = r({getBoundingClientRect: () => range.getBoundingClientRect()});
        const or = o.getBoundingClientRect();
        overlap = !(or.right <= range.getBoundingClientRect().left + 1);
      }
    } catch(e){}
    return {id, exists: true, visible: vis(b), rect: r(b), text: (b.textContent||'').trim(),
            orbRect: o ? r(o) : null, labelRect, orbOverlapsLabel: overlap};
  }
  const q = document.getElementById('fpWalkQ');
  const ready = document.getElementById('fpWalkReadyLine');
  const fail = document.getElementById('fpWalkFailLine');
  const cert = document.getElementById('fpWalkCertLine');
  const linkRow = document.getElementById('fpWalkLinkRow');
  const link = document.getElementById('fpWalkLink');
  let saved = null; try { saved = JSON.parse(localStorage.getItem('naya_welcome_right_v1')||'null'); } catch(e){}
  return {
    endVisible: endPh ? !endPh.hidden : false,
    endInView: endPh ? vis(endPh) : false,
    title: q ? q.textContent : '',
    readyHidden: ready ? ready.hidden : null,
    readyText: ready ? (ready.textContent||'').slice(0,120) : '',
    failHidden: fail ? fail.hidden : null,
    failText: fail ? (fail.textContent||'').slice(0,160) : '',
    certHidden: cert ? cert.hidden : null, certText: cert ? cert.textContent : '',
    linkRowHidden: linkRow ? linkRow.hidden : null, linkText: link ? link.textContent : '',
    buttons: ['fpWalkWorld','fpWalkPricing','fpWalkRetry','fpWalkHub','fpWalkDash','fpWalkInfoBtn'].map(btn),
    ballRect: ball ? r(ball) : null, orbRect: orb ? r(orb) : null,
    footRect: foot ? r(foot) : null, innerRect: inner ? r(inner) : null,
    ballInFoot: !!(orb && foot && orb.getBoundingClientRect().top >= foot.getBoundingClientRect().top - 1 && orb.getBoundingClientRect().bottom <= foot.getBoundingClientRect().bottom + 1 && orb.getBoundingClientRect().left >= foot.getBoundingClientRect().left - 1 && orb.getBoundingClientRect().right <= foot.getBoundingClientRect().right + 1),
    ballInInner: !!(orb && inner && orb.getBoundingClientRect().top >= inner.getBoundingClientRect().top - 1 && orb.getBoundingClientRect().bottom <= inner.getBoundingClientRect().bottom + 1),
    savedKeys: saved && saved.answers ? Object.keys(saved.answers).length : 0,
    reveal: !!(saved && saved.reveal),
    url: location.href,
  };
}"""

async def seed_and_finish(page, alias, name):
    answers = {k: "Test answer for " + k for k in KEYS}
    # the 47MB staging worker 503s the document transiently on cold start;
    # retry the load until it answers 200, then seed
    last_status = None
    for attempt in range(4):
        try:
            resp = await page.goto(BASE + f"?walk=1&name={name}&alias={alias}", wait_until="commit", timeout=300000)
            last_status = resp.status if resp else None
            if resp and resp.status == 200:
                break
            log(ev="goto_retry", alias=alias, attempt=attempt, status=last_status)
        except Exception as e:
            log(ev="goto_retry", alias=alias, attempt=attempt, err=str(e)[:120])
        await page.wait_for_timeout(5000)
    if last_status != 200:
        log(ev="goto_failed", alias=alias, status=last_status)
        return None
    await page.wait_for_timeout(4000)
    try:
        await page.locator('#bdSingle .bd-phone').first.wait_for(timeout=60000)
    except Exception:
        await page.screenshot(path=f"{OUT}/pw-{alias}-nophone-390.png")
        log(ev="no_phone_after_load", alias=alias, url=page.url[:200])
    await page.evaluate("""(args) => {
      const [alias, name, answers] = args;
      try {
        localStorage.setItem('naya_welcome_right_v1', JSON.stringify({alias, answers, topics: [], reveal: null, idx: 25}));
        localStorage.setItem('nayanet_smart_name', name);
        localStorage.setItem('nayanet_smart_alias', alias);
        localStorage.removeItem('nayanet_vault_key');
      } catch(e){}
    }""", [alias, name, answers])
    last_status = None
    for attempt in range(3):
        try:
            resp = await page.reload(wait_until="commit", timeout=300000)
            last_status = resp.status if resp else None
            if resp and resp.status == 200:
                break
            log(ev="reload_retry", alias=alias, attempt=attempt, status=last_status)
        except Exception as e:
            log(ev="reload_retry", alias=alias, attempt=attempt, err=str(e)[:120])
        await page.wait_for_timeout(5000)
    if last_status != 200:
        log(ev="reload_failed", alias=alias, status=last_status)
        return None
    await page.wait_for_timeout(5000)
    try:
        await page.locator('#bdSingle .bd-phone').first.wait_for(timeout=60000)
    except Exception:
        await page.screenshot(path=f"{OUT}/pw-{alias}-nophone-resume-390.png")
        log(ev="no_phone_after_resume", alias=alias, url=page.url[:200])
    st = await page.evaluate("() => { const ph = document.querySelector('#bdSingle .bd-phone'); return ph ? {key: ph.getAttribute('data-key'), step: ph.getAttribute('data-step')} : {key: null}; }")
    log(ev="resumed", alias=alias, **st)
    # tap the ball on the last step -> advance() -> complete()
    tapped = False
    try:
        await page.locator('#bdSingle .bd-ball').first.click(timeout=5000)
        log(ev="ball_tapped", alias=alias)
        tapped = True
    except Exception as e:
        log(ev="ball_tap_ERR", alias=alias, err=str(e)[:200])
    if not tapped:
        try:
            await page.locator('#fpWalkNext').first.click(timeout=5000)
            log(ev="next_arrow_tapped", alias=alias)
        except Exception as e2:
            log(ev="next_tap_ERR", alias=alias, err=str(e2)[:200])
    for _ in range(30):
        await page.wait_for_timeout(2000)
        m = await page.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }")
        if m:
            break
    return await page.evaluate(MEASURE_JS)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ---- Run A: fresh alias, self-certify path ----
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs, badresp, net = [], [], []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        page.on("console", lambda m: errs.append("console.error: " + m.text[:200]) if m.type == "error" else None)
        page.on("response", lambda r: badresp.append(f"{r.status} {r.url[:160]}") if r.status >= 400 else None)
        page.on("request", lambda r: net.append(f"{r.method} {r.url[:160]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        page.on("response", lambda r: net.append(f"RESP {r.status} {r.url[:160]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        mA = await seed_and_finish(page, "fix9nova2", "Fix9nova2")
        log(ev="runA_end", **mA)
        await page.screenshot(path=f"{OUT}/pw-fix9nova2-end-390.png")
        # real taps: See my world -> staged Hub; back; Choose plan -> pricing
        try:
            async with page.expect_navigation(timeout=30000):
                await page.locator('#fpWalkWorld').click(timeout=5000)
            log(ev="runA_world_tap", url=page.url[:300])
            await page.wait_for_timeout(4000)
            await page.screenshot(path=f"{OUT}/pw-fix9nova2-hub-390.png")
            await page.go_back(wait_until="commit", timeout=30000)
            await page.wait_for_timeout(6000)
            mA2 = await page.evaluate(MEASURE_JS)
            log(ev="runA_back_end", **mA2)
        except Exception as e:
            log(ev="runA_world_tap_ERR", err=str(e)[:200])
        try:
            async with page.expect_navigation(timeout=30000):
                await page.locator('#fpWalkPricing').click(timeout=5000)
            log(ev="runA_pricing_tap", url=page.url[:300])
        except Exception as e:
            log(ev="runA_pricing_tap_ERR", err=str(e)[:200])
        log(ev="runA_errors", pageerrors=errs, badresp=badresp, net=net)
        await ctx.close()
        # ---- Run B: taken alias, fail screen ----
        ctx2 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page2 = await ctx2.new_page()
        errs2, badresp2, net2 = [], [], []
        page2.on("pageerror", lambda e: errs2.append(str(e)[:200]))
        page2.on("console", lambda m: errs2.append("console.error: " + m.text[:200]) if m.type == "error" else None)
        page2.on("response", lambda r: badresp2.append(f"{r.status} {r.url[:160]}") if r.status >= 400 else None)
        page2.on("request", lambda r: net2.append(f"{r.method} {r.url[:160]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        page2.on("response", lambda r: net2.append(f"RESP {r.status} {r.url[:160]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        mB = await seed_and_finish(page2, "eyewalk1129", "Fix9eye")
        log(ev="runB_end", **mB)
        await page2.screenshot(path=f"{OUT}/pw-fix9eye-fail-390.png")
        log(ev="runB_errors", pageerrors=errs2, badresp=badresp2, net=net2)
        await ctx2.close()
        await browser.close()
        with open(f"{OUT}/pw-fix9-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE DONE")

asyncio.run(main())
