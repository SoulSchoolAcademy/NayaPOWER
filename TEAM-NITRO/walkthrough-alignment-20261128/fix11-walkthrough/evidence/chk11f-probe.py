"""FIX11 probe 3f — close D13/D7/D17: poll the pic-phase reveal window every
250ms (the reveal only lives between the pic timeout and enterInput), measure
the Q26 last line whole after scrolling the card to its bottom; D17 short
viewport on the end screen BEFORE any tap; pricing tap first, then back,
then See my world with navigation-safe Hub capture.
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


REVEAL_JS = """() => {
  const phone = document.querySelector('#bdSingle .bd-phone');
  if (!phone) return {phone: false};
  const card = phone.querySelector('.bd-reveal-card');
  const a = phone.querySelector('.bd-reveal-a');
  const revealed = phone.classList.contains('bd-revealed');
  if (!card) return {phone: true, revealed, card: false};
  const cr = card.getBoundingClientRect();
  const txt = a ? (a.innerText || '') : '';
  let lastRect = null;
  if (a) {
    const leafs = a.childElementCount === 0 ? [a] : Array.from(a.querySelectorAll('*')).filter(e => e.childElementCount === 0);
    for (const el of leafs) {
      if ((el.textContent || '').includes('nine-day free trial')) {
        const b = el.getBoundingClientRect();
        lastRect = {x: b.x, y: b.y, w: b.width, h: b.height, top: b.top, bottom: b.bottom};
      }
    }
    if (!lastRect && leafs.length) {
      const b = leafs[leafs.length - 1].getBoundingClientRect();
      lastRect = {x: b.x, y: b.y, w: b.width, h: b.height, top: b.top, bottom: b.bottom, lastLeafText: (leafs[leafs.length-1].textContent||'').slice(-60)};
    }
  }
  return {phone: true, revealed, card: true,
          cardRect: {x: cr.x, y: cr.y, w: cr.width, h: cr.height, top: cr.top, bottom: cr.bottom},
          scrollH: card.scrollHeight, clientH: card.clientHeight, scrollTop: card.scrollTop,
          tail: txt.slice(-120), hasTrial: txt.includes('nine-day free trial'), lastRect};
}"""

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
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await goto_retry(pg, BASE + "?walk=1&name=D%20Nine&alias=fix11d9", "f-walk")
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            log(ev="F_phone_rendered")
        except Exception:
            log(ev="F_phone_NEVER_RENDERED")
            with open(f"{OUT}/chk11f-log.json", "w") as f: json.dump(LOG, f, indent=1)
            print("PROBE3f DONE (no phone)")
            return
        seen = []
        for it in range(60):
            s = await pg.evaluate(STEP_JS)
            if s["endVisible"]:
                log(ev="F_walk_end_visible", it=it)
                break
            key = s.get("key")
            if key and (not seen or seen[-1] != key):
                seen.append(key)
            reveal_seen = None
            lastr = None
            for _ in range(20):
                r = await pg.evaluate(REVEAL_JS)
                if r.get("revealed") and r.get("card") and r.get("scrollH", 0) > 0:
                    reveal_seen = r
                    break
                lastr = r
                await pg.wait_for_timeout(250)
            if key in ("nayanet2", "nayanet1", "usefor") and reveal_seen:
                r2 = await pg.evaluate("""() => {
                  const phone = document.querySelector('#bdSingle .bd-phone');
                  const card = phone.querySelector('.bd-reveal-card');
                  const a = phone.querySelector('.bd-reveal-a');
                  card.scrollTop = card.scrollHeight;
                  const cr = card.getBoundingClientRect();
                  const txt = a ? (a.innerText || '') : '';
                  let lastRect = null;
                  const leafs = Array.from(a.querySelectorAll('*')).filter(e => e.childElementCount === 0);
                  const pool = leafs.length ? leafs : [a];
                  for (const el of pool) {
                    if ((el.textContent || '').includes('nine-day free trial')) {
                      const b = el.getBoundingClientRect();
                      lastRect = {x: b.x, y: b.y, w: b.width, h: b.height, top: b.top, bottom: b.bottom};
                    }
                  }
                  if (!lastRect) {
                    const b = pool[pool.length-1].getBoundingClientRect();
                    lastRect = {x: b.x, y: b.y, w: b.width, h: b.height, top: b.top, bottom: b.bottom, lastLeafText: (pool[pool.length-1].textContent||'').slice(-60)};
                  }
                  return {cardBottom: cr.bottom, cardTop: cr.top, scrollH: card.scrollHeight, clientH: card.clientHeight,
                          lastRect, fullyVisible: lastRect ? (lastRect.bottom <= cr.bottom + 1 && lastRect.top >= cr.top - 1) : null,
                          tail: txt.slice(-100), hasTrial: txt.includes('nine-day free trial')};
                }""")
                log(ev="F_reveal_scrolled", key=key, first=reveal_seen, scrolled=r2)
                await pg.screenshot(path=f"{OUT}/chk11f-reveal-{key}-390.png")
            elif key in ("nayanet2", "nayanet1", "usefor"):
                log(ev="F_reveal_NOT_SEEN", key=key, last=lastr)
            filled = await fill_step(pg)
            s2 = await pg.evaluate(STEP_JS)
            bc = s2.get("ballCenter") or s.get("ballCenter")
            if bc:
                await pg.mouse.click(bc["x"], bc["y"])
            else:
                log(ev="F_ball_NO_CENTER", it=it, key=key)
            await pg.wait_for_timeout(1300)
        log(ev="F_walk_done", questions_seen=seen, n=len(seen))
        for _ in range(45):
            await pg.wait_for_timeout(2000)
            if await pg.evaluate("() => { const e = document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }"):
                break
        m = await pg.evaluate(END_JS)
        log(ev="F_end", alias="fix11d9", title=m.get("title"), readyHidden=m.get("readyHidden"), failHidden=m.get("failHidden"),
            buttons=[{k: b.get(k) for k in ("id","visible","text")} for b in m.get("buttons", [])])
        await pg.screenshot(path=f"{OUT}/chk11f-end-390.png")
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
                      world: wr ? {x: wr.x, y: wr.y, w: wr.width, h: wr.height, right: wr.right, bottom: wr.bottom, visible: wr.width>0} : null,
                      pricing: pr ? {x: pr.x, y: pr.y, w: pr.width, h: pr.height, right: pr.right, bottom: pr.bottom, visible: pr.width>0} : null,
                      vw: innerWidth, vh: innerHeight,
                      scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
                      endFace: (() => { const f=document.getElementById('fpWalkEndPic'); if(!f) return null; const r=f.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height}; })()};
            }""")
            log(ev="F_short_viewport_end", **st)
            await pg.screenshot(path=f"{OUT}/chk11f-end-751x445.png")
            await pg.set_viewport_size({"width": 390, "height": 844})
            await pg.wait_for_timeout(2000)
        except Exception as e:
            log(ev="F_short_ERR", err=str(e)[:200])
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkPricing'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            await pg.mouse.click(b["x"], b["y"])
            await pg.wait_for_timeout(5000)
            log(ev="F_pricing_tap", url=pg.url[:200])
            await pg.screenshot(path=f"{OUT}/chk11f-pricing-390.png")
            await pg.go_back()
            await pg.wait_for_timeout(5000)
            log(ev="F_back_to_walk", url=pg.url[:200])
        except Exception as e:
            log(ev="F_pricing_ERR", err=str(e)[:200])
        try:
            b = await pg.evaluate("() => { const e=document.getElementById('fpWalkWorld'); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }")
            async with pg.expect_navigation(wait_until="commit", timeout=30000):
                await pg.mouse.click(b["x"], b["y"])
            await pg.wait_for_timeout(8000)
            hub = await pg.evaluate("""() => {
              const els = Array.from(document.querySelectorAll('*')).filter(e => e.childElementCount===0 && (e.textContent||'').trim()==='See my world');
              let pill = null;
              if (els.length) { const r = els[0].getBoundingClientRect(); pill = {n: els.length, rect: {x: r.x, y: r.y, w: r.width, h: r.height, bottom: r.bottom}}; }
              return {url: location.href.slice(0, 300), title: document.title, seePill: pill, scrollW: document.documentElement.scrollWidth, vw: innerWidth};
            }""")
            log(ev="F_world_tap", **hub)
            await pg.screenshot(path=f"{OUT}/chk11f-hub-390.png")
        except Exception as e:
            log(ev="F_world_tap_ERR", err=str(e)[:250], url=pg.url[:200])
        log(ev="F_errors", pageerrors=errs[:20])
        await ctx.close()
        await browser.close()
        with open(f"{OUT}/chk11f-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE3f DONE")

asyncio.run(main())
