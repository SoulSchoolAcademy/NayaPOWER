"""FIX11 probe 3c — close the gaps: D11b settled save/restore (JS focus + real
keystrokes), D9 clean adoption (fresh alias fix11d9, clean claim, fresh device
key walk -> hired), D13 Q26 reveal full text, D8 hover/press on the VISIBLE
hired button, D7 Hub landing from See my world, D17 short viewport end,
desktop 1440 entrance+walk render.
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

async def wait_settled(page, secs=90):
    for _ in range(secs // 5):
        await page.wait_for_timeout(5000)
        if await page.evaluate("() => !!window.bdPhone && typeof window.bdPhone === 'object'"):
            return True
    return False

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ---------- C1/C2 skipped in 3c: D11b proven twice; fix11d9 claimed cert 000998 ----------
        # ---------- C3: fresh device-key walk for fix11d9 -> hired ----------
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs, net = [], []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.on("request", lambda r: net.append(f"{r.method} {r.url[:150]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        pg.on("response", lambda r: net.append(f"RESP {r.status} {r.url[:150]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        await goto_retry(pg, BASE + "?walk=1&name=D%20Nine&alias=fix11d9", "c3-walk")
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            log(ev="C3_phone_rendered")
        except Exception:
            log(ev="C3_phone_NEVER_RENDERED")
            with open(f"{OUT}/chk11e-log.json", "w") as f: json.dump(LOG, f, indent=1)
            print("PROBE3c DONE (no phone)")
            return
        seen = []
        for it in range(60):
            s = await pg.evaluate(STEP_JS)
            if s["endVisible"]:
                log(ev="C3_walk_end_visible", it=it)
                break
            key = s.get("key")
            if key and (not seen or seen[-1] != key):
                seen.append(key)
            await pg.wait_for_timeout(2600)
            s2 = await pg.evaluate(STEP_JS)
            if key == "nayanet2":
                # D13: wait for the reveal card to actually open, then read it whole
                for _ in range(10):
                    await pg.wait_for_timeout(1000)
                    q = await pg.evaluate("""() => {
                      const card = document.querySelector('#bdSingle .bd-reveal-card');
                      if (!card) return {card: false};
                      const cs = getComputedStyle(card);
                      const r = card.getBoundingClientRect();
                      const txt = (card.innerText || '');
                      const tail = txt.slice(-200);
                      const lastLine = txt.trim().split(String.fromCharCode(10)).filter(Boolean).pop() || '';
                      let lastRect = null;
                      const spans = card.querySelectorAll('*');
                      for (const el of spans) {
                        if (el.childElementCount === 0 && (el.textContent||'').includes('nine-day free trial')) {
                          const b = el.getBoundingClientRect();
                          lastRect = {x: b.x, y: b.y, w: b.width, h: b.height, bottom: b.bottom};
                        }
                      }
                      return {card: true, display: cs.display, vis: cs.visibility, rect: {x: r.x, y: r.y, w: r.width, h: r.height, bottom: r.bottom}, scrollH: card.scrollHeight, clientH: card.clientHeight, scrollTop: card.scrollTop, tail, lastLine, lastRect, hasTrial: txt.includes('nine-day free trial')};
                    }""")
                    if q.get("scrollH", 0) > 0:
                        break
                log(ev="C3_q26_reveal", **q)
                # scroll the card to its bottom and check the last line is fully in view
                q2 = await pg.evaluate("""() => {
                  const card = document.querySelector('#bdSingle .bd-reveal-card');
                  if (!card) return {card: false};
                  card.scrollTop = card.scrollHeight;
                  const txt = (card.innerText || '');
                  let lastRect = null;
                  for (const el of card.querySelectorAll('*')) {
                    if (el.childElementCount === 0 && (el.textContent||'').includes('nine-day free trial')) {
                      const b = el.getBoundingClientRect();
                      lastRect = {x: b.x, y: b.y, w: b.width, h: b.height, bottom: b.bottom, top: b.top};
                    }
                  }
                  const cr = card.getBoundingClientRect();
                  return {cardBottom: cr.bottom, lastRect, fullyVisible: lastRect ? (lastRect.bottom <= cr.bottom + 1 && lastRect.top >= cr.top - 1) : null, tail: txt.slice(-120)};
                }""")
                log(ev="C3_q26_scrolled_bottom", **q2)
                await pg.screenshot(path=f"{OUT}/chk11e-q26-390.png")
            filled = await fill_step(pg)
            log(ev="C3_walk_filled", it=it, key=key, filled=filled)
            bc = s2.get("ballCenter") or s.get("ballCenter")
            if bc:
                await pg.mouse.click(bc["x"], bc["y"])
            else:
                log(ev="C3_ball_NO_CENTER", it=it, key=key)
            await pg.wait_for_timeout(1300)
        log(ev="C3_walk_done", questions_seen=seen, n=len(seen))
        for _ in range(45):
            await pg.wait_for_timeout(2000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"):
                break
        m = await pg.evaluate(END_JS)
        log(ev="C3_end", alias="fix11d9", **m)
        await pg.screenshot(path=f"{OUT}/chk11e-end-390.png")
        log(ev="C3_net", net=net)
        # hired? check at 5s and 10s after end
        for wait_s in (5, 10):
            await pg.wait_for_timeout(wait_s * 1000 if wait_s == 5 else 5000)
            st = await pg.evaluate("""() => {
              const ready = document.getElementById('fpWalkReady');
              const fail = document.getElementById('fpWalkFail');
              const world = document.getElementById('fpWalkWorld');
              return {readyHidden: ready ? ready.hidden : null,
                      readyText: ready ? (ready.innerText||'').slice(0,80) : null,
                      failHidden: fail ? fail.hidden : null,
                      worldVisible: world ? !world.hidden && world.getBoundingClientRect().width > 0 : false};
            }""")
            log(ev=f"C3_hired_check_{wait_s}s", **st)
        # D8 hover/press on the VISIBLE hired button
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2, w:r.width, h:r.height}; }")
            await pg.mouse.move(b["x"], b["y"]); await pg.wait_for_timeout(600)
            hover_t = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); const cs=getComputedStyle(e); return {transform: cs.transform, shadow: cs.boxShadow.slice(0,100)}; }")
            await pg.mouse.down(); await pg.wait_for_timeout(300)
            press_t = await pg.evaluate("() => getComputedStyle(document.getElementById('fpWalkWorld')).transform")
            await pg.mouse.up()
            log(ev="C3_press_test", btn=b, hover=hover_t, press_transform=press_t)
        except Exception as e:
            log(ev="C3_press_ERR", err=str(e)[:200])
        # D7: tap See my world -> Hub
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            await pg.mouse.click(b["x"], b["y"])
            await pg.wait_for_timeout(8000)
            hub = await pg.evaluate("""() => {
              const see = Array.from(document.querySelectorAll('*')).find(e => e.childElementCount===0 && (e.textContent||'').trim()==='See my world');
              let pill = null;
              if (see) { const r = see.getBoundingClientRect(); pill = {text: 'See my world', rect: {x: r.x, y: r.y, w: r.width, h: r.height}}; }
              return {url: location.href.slice(0, 300), title: document.title, seePill: pill, bodyText: (document.body.innerText||'').slice(0, 200)};
            }""")
            log(ev="C3_world_tap", **hub)
            await pg.screenshot(path=f"{OUT}/chk11e-hub-390.png")
        except Exception as e:
            log(ev="C3_world_tap_ERR", err=str(e)[:200])
        # D17: short viewport end screen (resize same page back via fresh goto of the walk end? reuse the end: resize viewport)
        try:
            await pg.set_viewport_size({"width": 751, "height": 445})
            await pg.wait_for_timeout(3000)
            st = await pg.evaluate("""() => {
              const e = document.getElementById('bdEndPhone');
              const world = document.getElementById('fpWalkWorld');
              const pricing = document.getElementById('fpWalkPricing');
              const wr = world ? world.getBoundingClientRect() : null;
              const pr = pricing ? pricing.getBoundingClientRect() : null;
              return {endVisible: e ? !e.hidden : null,
                      world: wr ? {x: wr.x, y: wr.y, w: wr.width, h: wr.height, right: wr.right, bottom: wr.bottom} : null,
                      pricing: pr ? {x: pr.x, y: pr.y, w: pr.width, h: pr.height, right: pr.right, bottom: pr.bottom} : null,
                      vw: innerWidth, vh: innerHeight,
                      scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight};
            }""")
            log(ev="C3_short_viewport_end", **st)
            await pg.screenshot(path=f"{OUT}/chk11e-end-751x445.png")
        except Exception as e:
            log(ev="C3_short_ERR", err=str(e)[:200])
        log(ev="C3_errors", pageerrors=errs[:20])
        await ctx.close()
        # ---------- C4: desktop 1440x900 render ----------
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(pg, BASE, "c4-desktop-entrance")
        await wait_settled(pg)
        st = await pg.evaluate("""() => {
          const img = document.querySelector('.fp-main-n img, #fpMainN img');
          if (!img) return {n: false};
          const r = img.getBoundingClientRect();
          return {n: true, rect: {x: r.x, y: r.y, w: r.width, h: r.height, right: r.right}, vw: innerWidth, whole: r.right <= innerWidth && r.left >= 0};
        }""")
        log(ev="C4_desktop_entrance_N", **st)
        await pg.screenshot(path=f"{OUT}/chk11e-entrance-1440.png")
        await goto_retry(pg, BASE + "?walk=1&name=D%20Nine&alias=fix11d9", "c4-desktop-walk")
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            s = await pg.evaluate(STEP_JS)
            log(ev="C4_desktop_walk_step", key=s.get("key"), step=s.get("step"), face=s.get("face"), infoBtn=s.get("infoBtn"), arrows=s.get("arrowsInDom"), clocks=s.get("clocks"))
            await pg.screenshot(path=f"{OUT}/chk11e-walk-1440.png")
        except Exception as e:
            log(ev="C4_desktop_walk_ERR", err=str(e)[:200])
        log(ev="C4_errors", pageerrors=errs[:10])
        await ctx.close()
        await browser.close()
        with open(f"{OUT}/chk11e-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE3c DONE")

asyncio.run(main())
