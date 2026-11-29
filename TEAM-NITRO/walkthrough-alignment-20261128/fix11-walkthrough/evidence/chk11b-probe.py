"""FIX11 probe 2 — FRESH contexts only (probe 1 stalled on a reused page after
the claim redirect). A: entrance save/restore with a 30s script-settle wait.
B: full 26-Q walk from a direct ?walk=1 goto, phone wait 120s, end screen,
hover/press, Hub + pricing taps, Q26 reveal tail.
"""
import asyncio, json
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-fix11.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix11-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

STEP_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {x: Math.round(x.x), y: Math.round(x.y), w: Math.round(x.width), h: Math.round(x.height), top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right)}; };
  const vis = e => !!e && e.offsetParent !== null;
  const ph = document.querySelector('#bdSingle .bd-phone');
  const face = document.querySelector('#bdSingle .bd-stage-face');
  const endFace = document.getElementById('fpWalkEndPic');
  const info = document.querySelector('#bdSingle .bd-info-btn');
  const foot = ph ? ph.querySelector('.bd-foot') : null;
  const card = ph ? ph.querySelector('.bd-card') : null;
  const ball = document.querySelector('#bdSingle .bd-ball');
  const br = ball ? ball.getBoundingClientRect() : null;
  const clocks = [...document.querySelectorAll('#bdSingle .bd-clock')].map(c => c.textContent);
  const d = new Date();
  const liveClock = (d.getHours()%12||12) + ':' + ('0'+d.getMinutes()).slice(-2);
  // mics
  const mics = [...document.querySelectorAll('#bdSingle [class*=mic], #bdSingle button[aria-label*=ictat], #bdSingle button[aria-label*=ic]')].filter(vis).map(e => ({cls: e.className.slice(0,60), label: (e.getAttribute('aria-label')||'').slice(0,40), rect: r(e)}));
  // example card: smallest visible element containing OUR EXAMPLE
  let cardEl = null;
  for (const e of document.querySelectorAll('#bdSingle *')) {
    if (!vis(e)) continue;
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.includes('OUR EXAMPLE'))) {
      if (!cardEl || e.getBoundingClientRect().height < cardEl.getBoundingClientRect().height) cardEl = e;
    }
  }
  // info text (free-text helper / Q26)
  let infoText = null;
  const infoEls = [...document.querySelectorAll('#bdSingle .bd-info-text, #bdSingle [class*=info-text]')].filter(vis);
  if (infoEls.length) { const e = infoEls[0]; infoText = {rect: r(e), text: (e.textContent||'').slice(0,300), tail: (e.textContent||'').slice(-120)}; }
  // textarea / placeholder
  const ta = document.querySelector('#bdSingle textarea');
  // board empty space: card bottom vs last visible child bottom
  let boardEmpty = null;
  if (card) {
    const kids = [...card.querySelectorAll('*')].filter(vis);
    if (kids.length) { const lastB = Math.max(...kids.map(k => k.getBoundingClientRect().bottom)); boardEmpty = Math.round(card.getBoundingClientRect().bottom - lastB); }
  }
  // poster
  const bg = ph ? ph.querySelector('.bd-bgpic') : null;
  // CONNECT button
  const conn = document.querySelector('#bdSingle .bd-match-connect');
  // example full text (reveal card text)
  let exText = null;
  if (cardEl) exText = {rect: r(cardEl), scrollH: cardEl.scrollHeight, clientH: cardEl.clientHeight, overflowY: getComputedStyle(cardEl).overflowY, tail: (cardEl.innerText||'').slice(-200)};
  return {
    key: ph ? ph.getAttribute('data-key') : null,
    step: ph ? ph.getAttribute('data-step') : null,
    phase: (document.body.className.match(/bd-phase-[a-z]+/) || [null])[0],
    face: face ? {src: (face.getAttribute('src')||'').split('/').pop().split('?')[0], nw: face.naturalWidth, rect: r(face), centreX: Math.round(face.getBoundingClientRect().left + face.getBoundingClientRect().width/2)} : null,
    endFace: endFace ? {src: (endFace.getAttribute('src')||'').split('/').pop().split('?')[0], nw: endFace.naturalWidth, rect: r(endFace)} : null,
    infoBtn: info ? {rect: r(info), visible: vis(info), centreX: Math.round(info.getBoundingClientRect().left + info.getBoundingClientRect().width/2)} : null,
    backExists: !!document.getElementById('fpWalkBack'),
    nextExists: !!document.getElementById('fpWalkNext'),
    backVis: (() => { const e = document.getElementById('fpWalkBack'); return e ? vis(e) : false; })(),
    nextVis: (() => { const e = document.getElementById('fpWalkNext'); return e ? vis(e) : false; })(),
    arrowsInDom: [...document.querySelectorAll('#bdSingle .bd-arrow')].filter(vis).length,
    mics, micCount: mics.length,
    clocks, liveClock,
    cardRect: card ? r(card) : null, boardEmpty,
    footTop: foot ? Math.round(foot.getBoundingClientRect().top) : null,
    bgBottom: bg ? Math.round(bg.getBoundingClientRect().bottom) : null,
    bgVisible: bg ? vis(bg) : false,
    ballCenter: br ? {x: br.x + br.width/2, y: br.y + br.height/2} : null,
    ballRect: br ? r({getBoundingClientRect: () => br}) : null,
    infoText, exText,
    ta: ta ? {visible: vis(ta), placeholder: ta.getAttribute('placeholder'), value: (ta.value||'').slice(0,40)} : null,
    connBtn: conn ? {text: (conn.textContent||'').trim(), cls: conn.className, rect: r(conn), bg: getComputedStyle(conn).background.slice(0,80)} : null,
    endVisible: (() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; })(),
    bodyTextHas: {nineDay: document.body.innerText.includes('nine-day free trial'), sofia: document.body.innerText.includes('Sofia'), beirut: document.body.innerText.includes('Beirut')},
    viewport: {w: window.innerWidth, h: window.innerHeight},
  };
}"""

END_JS = """() => {
  const r = e => { const x = e.getBoundingClientRect(); return {x: Math.round(x.x), y: Math.round(x.y), w: Math.round(x.width), h: Math.round(x.height), top: Math.round(x.top), bottom: Math.round(x.bottom), left: Math.round(x.left), right: Math.round(x.right)}; };
  const vis = e => !!e && e.offsetParent !== null;
  const endPh = document.getElementById('bdEndPhone');
  const foot = endPh ? endPh.querySelector('.bd-foot') : null;
  const inner = endPh ? endPh.querySelector('.bd-inner') : null;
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
        const lr = range.getBoundingClientRect();
        labelRect = {left: Math.round(lr.left), right: Math.round(lr.right)};
        overlap = !(o.getBoundingClientRect().right <= lr.left + 1);
      }
    } catch(e){}
    const cs = getComputedStyle(b);
    return {id, exists: true, visible: vis(b), rect: r(b), text: (b.textContent||'').trim(),
            orbRect: o ? r(o) : null, labelRect, orbOverlapsLabel: overlap,
            bg: (cs.background||'').slice(0,80), color: cs.color};
  }
  const q = document.getElementById('fpWalkQ');
  const ready = document.getElementById('fpWalkReadyLine');
  const fail = document.getElementById('fpWalkFailLine');
  const endFace = document.getElementById('fpWalkEndPic');
  return {
    endVisible: endPh ? !endPh.hidden : false,
    title: q ? q.textContent : '',
    readyHidden: ready ? ready.hidden : null,
    readyText: ready ? (ready.textContent||'').slice(0,250) : '',
    failHidden: fail ? fail.hidden : null,
    failText: fail ? (fail.textContent||'').slice(0,300) : '',
    buttons: ['fpWalkWorld','fpWalkPricing','fpWalkRetry','fpWalkHub','fpWalkDash','fpWalkInfoBtn'].map(btn),
    allEndButtons: [...(endPh ? endPh.querySelectorAll('button') : [])].filter(vis).map(b => ({id: b.id, text: (b.textContent||'').trim().slice(0,30)})),
    endFace: endFace ? {src: (endFace.getAttribute('src')||'').split('/').pop().split('?')[0], nw: endFace.naturalWidth, rect: r(endFace), centreX: Math.round(endFace.getBoundingClientRect().left + endFace.getBoundingClientRect().width/2)} : null,
    ballRect: ball ? r(ball) : null, orbRect: orb ? r(orb) : null,
    footRect: foot ? r(foot) : null, innerRect: inner ? r(inner) : null,
    ballInFoot: !!(orb && foot && orb.getBoundingClientRect().top >= foot.getBoundingClientRect().top - 1 && orb.getBoundingClientRect().bottom <= foot.getBoundingClientRect().bottom + 1),
    ballInInner: !!(orb && inner && orb.getBoundingClientRect().top >= inner.getBoundingClientRect().top - 1 && orb.getBoundingClientRect().bottom <= inner.getBoundingClientRect().bottom + 1),
    scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
    url: location.href,
  };
}"""

async def fill_step(page):
    done = []
    try:
        sels = page.locator('#bdSingle select:visible')
        n = await sels.count()
        for i in range(n):
            try:
                await sels.nth(i).select_option(index=1, timeout=3000)
                done.append(f"select#{i}->opt1")
            except Exception as e:
                done.append(f"select#{i} ERR {str(e)[:60]}")
    except Exception as e:
        done.append(f"sels ERR {str(e)[:60]}")
    try:
        ins = page.locator('#bdSingle input[type="text"]:visible, #bdSingle input:not([type]):visible, #bdSingle textarea:visible')
        n = await ins.count()
        for i in range(n):
            try:
                await ins.nth(i).fill("Checker answer", timeout=3000)
                done.append(f"text#{i} filled")
            except Exception as e:
                done.append(f"text#{i} ERR {str(e)[:60]}")
    except Exception:
        pass
    try:
        chips = page.locator('#bdSingle [data-opt]:visible, #bdSingle .bd-chip:visible')
        n = await chips.count()
        if n:
            try:
                await chips.first.click(timeout=3000)
                done.append(f"chip tapped (of {n})")
            except Exception as e:
                done.append(f"chip ERR {str(e)[:60]}")
    except Exception:
        pass
    return done


async def goto_retry(page, url, tag):
    for a in range(4):
        try:
            resp = await page.goto(url, wait_until="commit", timeout=300000)
            if resp and resp.status == 200:
                return 200
        except Exception as e:
            log(ev="goto_retry", tag=tag, attempt=a, err=str(e)[:120])
        await page.wait_for_timeout(5000)
    return None

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ---------- A: entrance save/restore, settled ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(page, BASE, "entrance-settled")
        # wait until the entrance wiring has run: poll for the delegated listener
        # by checking that script 7 has executed — bdPhone becomes an object
        # only after the big scripts parse; wait up to 90s for it.
        settled = False
        for _ in range(18):
            await page.wait_for_timeout(5000)
            if await page.evaluate("() => !!window.bdPhone && typeof window.bdPhone === 'object'"):
                settled = True
                break
        log(ev="A_settled", settled=settled, bdPhone=await page.evaluate("() => typeof window.bdPhone"))
        try:
            await page.locator('#userName').click(timeout=5000)
            await page.keyboard.type("Fix Eleven", delay=60)
            await page.wait_for_timeout(1500)
            saved1 = await page.evaluate("() => { try { return localStorage.getItem('nayanet_smart_name'); } catch(e){ return 'ERR'; } }")
            log(ev="A_name_typed_settled", saved_after_type=saved1)
            await page.reload(wait_until="commit", timeout=120000)
            await page.wait_for_timeout(30000)
            st = await page.evaluate("() => { const n=document.getElementById('userName'); return {value: n ? n.value : null, saved: (() => { try { return localStorage.getItem('nayanet_smart_name'); } catch(e){ return 'ERR'; } })()}; }")
            log(ev="A_name_after_reload_settled", **st)
            await page.screenshot(path=f"{OUT}/chk11b-entrance-restore-390.png")
        except Exception as e:
            log(ev="A_ERR", err=str(e)[:200])
        await ctx.close()
        # ---------- B: fresh full walk ----------
        ctx2 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx2.new_page()
        errs2, net2 = [], []
        pg.on("pageerror", lambda e: errs2.append(str(e)[:200]))
        pg.on("request", lambda r: net2.append(f"{r.method} {r.url[:150]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        pg.on("response", lambda r: net2.append(f"RESP {r.status} {r.url[:150]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        await goto_retry(pg, BASE + "?walk=1&name=Fix%20Eleven&alias=fix11id1", "walk-fresh")
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            log(ev="B_phone_rendered", bdPhone=await pg.evaluate("() => typeof window.bdPhone"))
        except Exception:
            await pg.screenshot(path=f"{OUT}/chk11b-nophone-390.png")
            log(ev="B_phone_NEVER_RENDERED")
            log(ev="B_errors", pageerrors=errs2[:20], net=net2)
            with open(f"{OUT}/chk11b-log.json", "w") as f: json.dump(LOG, f, indent=1)
            print("PROBE2 DONE (no phone)")
            return
        seen_keys = []
        shot_steps = {"live", "skills", "connect", "motto", "vision", "goal", "education", "nayanet2"}
        for it in range(60):
            s = await pg.evaluate(STEP_JS)
            if s["endVisible"]:
                log(ev="B_walk_end_visible", it=it)
                break
            key = s.get("key")
            if key and (not seen_keys or seen_keys[-1] != key):
                seen_keys.append(key)
            await pg.wait_for_timeout(2600)
            s2 = await pg.evaluate(STEP_JS)
            s2["it"] = it
            log(ev="B_walk_step", **s2)
            if key == "nayanet2":
                q26 = await pg.evaluate("""() => {
                  const card = document.querySelector('#bdSingle .bd-reveal-card');
                  if (!card) return {card: false};
                  const before = {scrollH: card.scrollHeight, clientH: card.clientHeight, tail: (card.innerText||'').slice(-160)};
                  card.scrollTop = card.scrollHeight;
                  return {card: true, before, afterTail: (card.innerText||'').slice(-160)};
                }""")
                log(ev="B_q26_reveal", **q26)
                await pg.screenshot(path=f"{OUT}/chk11b-q26-390.png")
            if key in shot_steps:
                try: await pg.screenshot(path=f"{OUT}/chk11b-step-{key}-390.png")
                except Exception: pass
            filled = await fill_step(pg)
            log(ev="B_walk_filled", it=it, key=key, filled=filled)
            bc = s2.get("ballCenter") or s.get("ballCenter")
            if bc:
                await pg.mouse.click(bc["x"], bc["y"])
                log(ev="B_ball_tapped", it=it, key=key)
            else:
                log(ev="B_ball_NO_CENTER", it=it, key=key)
            await pg.wait_for_timeout(1300)
        log(ev="B_walk_done", questions_seen=seen_keys, n=len(seen_keys))
        for _ in range(30):
            await pg.wait_for_timeout(2000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"):
                break
        m = await pg.evaluate(END_JS)
        log(ev="B_end", alias="fix11id1", **m)
        await pg.screenshot(path=f"{OUT}/chk11b-end-390.png")
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            await pg.mouse.move(b["x"], b["y"]); await pg.wait_for_timeout(500)
            hover_t = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); const cs=getComputedStyle(e); return {transform: cs.transform, shadow: cs.boxShadow.slice(0,120)}; }")
            await pg.mouse.down(); await pg.wait_for_timeout(300)
            press_t = await pg.evaluate("() => getComputedStyle(document.getElementById('fpWalkWorld')).transform")
            await pg.mouse.up()
            log(ev="B_press_test", hover=hover_t, press_transform=press_t)
        except Exception as e:
            log(ev="B_press_ERR", err=str(e)[:150])
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            await pg.mouse.click(b["x"], b["y"])
            await pg.wait_for_timeout(6000)
            log(ev="B_world_tap", url=pg.url[:300])
            await pg.screenshot(path=f"{OUT}/chk11b-hub-390.png")
        except Exception as e:
            log(ev="B_world_tap_ERR", err=str(e)[:200])
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkPricing'); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            if b:
                await pg.mouse.click(b["x"], b["y"])
                await pg.wait_for_timeout(5000)
                log(ev="B_pricing_tap", url=pg.url[:300])
                await pg.screenshot(path=f"{OUT}/chk11b-pricing-390.png")
            else:
                log(ev="B_pricing_NO_BTN")
        except Exception as e:
            log(ev="B_pricing_ERR", err=str(e)[:200])
        log(ev="B_errors", pageerrors=errs2[:20], net=net2)
        await ctx2.close()
        await browser.close()
        with open(f"{OUT}/chk11b-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE2 DONE")

asyncio.run(main())
