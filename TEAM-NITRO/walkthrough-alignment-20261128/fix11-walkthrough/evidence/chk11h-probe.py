"""FIX11 probe 3g — D13 component proof: invoke window.bdPhone.reveal() with
the verbatim Q26 def (the reveal never fires in normal flow — step.pic is
never set on any step, so the pic-phase timer gate never runs; see maker
report). Measure the reveal card + last line whole after scrolling to bottom.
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


Q26DEF = "Simply put, plug in your AI to NayaNET and have her operate it for you. How powerful is a computer not connected to the internet? How powerful is an AI not connected to AI net? Naya IS the AI net. She is designed to give you 10-star service, and a collective intelligence network you're part of \u00e2\u0080\u0094 everybody can be part of it for free. The mother brain is free, but if you want to plug in your AI there's a monthly charge, with the nine-day free trial."

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await pg.goto(BASE + "?walk=1&name=D%20Nine&alias=fix11d9", wait_until="commit", timeout=300000)
        try:
            await pg.locator('#bdSingle .bd-phone').first.wait_for(timeout=120000)
            log(ev="H_phone_rendered")
        except Exception:
            log(ev="H_phone_NEVER_RENDERED")
            print("PROBE3h DONE (no phone)")
            return
        r = await pg.evaluate("""(def) => {
          const phone = document.querySelector('#bdSingle .bd-phone');
          if (!phone) return {phone: false};
          window.bdPhone.reveal(phone, 'Naya is the AI net.', '', def, 'Tap the ball to go in and enter.', 'nayanet2');
          return {phone: true, revealed: phone.classList.contains('bd-revealed')};
        }""", Q26DEF)
        log(ev="H_reveal_invoked", **r)
        await pg.wait_for_timeout(1500)
        m = await pg.evaluate("""() => {
          const phone = document.querySelector('#bdSingle .bd-phone');
          const card = phone.querySelector('.bd-reveal-card');
          const a = phone.querySelector('.bd-reveal-ex');
          const cr = card.getBoundingClientRect();
          const txt = a ? (a.innerText || '') : '';
          return {revealed: phone.classList.contains('bd-revealed'),
                  cardRect: {x: cr.x, y: cr.y, w: cr.width, h: cr.height, top: cr.top, bottom: cr.bottom},
                  scrollH: card.scrollHeight, clientH: card.clientHeight,
                  tail: txt.slice(-140), hasTrial: txt.includes('nine-day free trial')};
        }""")
        log(ev="H_reveal_open", **m)
        await pg.screenshot(path=f"{OUT}/chk11h-reveal-q26-top-390.png")
        m2 = await pg.evaluate("""() => {
          const phone = document.querySelector('#bdSingle .bd-phone');
          const card = phone.querySelector('.bd-reveal-card');
          const a = phone.querySelector('.bd-reveal-ex');
          card.scrollTop = card.scrollHeight;
          const cr = card.getBoundingClientRect();
          const txt = a ? (a.innerText || '') : '';
          const leafs = Array.from(a.querySelectorAll('*')).filter(e => e.childElementCount === 0);
          const pool = leafs.length ? leafs : [a];
          let lastRect = null;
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
          return {cardBottom: cr.bottom, cardTop: cr.top, scrollH: card.scrollHeight, clientH: card.clientHeight, scrollTop: card.scrollTop,
                  lastRect, fullyVisible: lastRect ? (lastRect.bottom <= cr.bottom + 1 && lastRect.top >= cr.top - 1) : null,
                  tail: txt.slice(-100), hasTrial: txt.includes('nine-day free trial')};
        }""")
        log(ev="H_reveal_scrolled_bottom", **m2)
        await pg.screenshot(path=f"{OUT}/chk11h-reveal-q26-bottom-390.png")
        log(ev="H_errors", pageerrors=errs[:10])
        await ctx.close()
        await browser.close()
        with open(f"{OUT}/chk11h-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("PROBE3h DONE")

asyncio.run(main())
