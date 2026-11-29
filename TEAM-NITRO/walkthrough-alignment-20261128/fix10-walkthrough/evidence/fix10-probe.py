"""FIX10 MAKER probe — phone-first fresh walk + D9 stale return + Try again
+ example cards + Q7 match + helpers + Q26 + per-user + desktop/short + identity.
Real mouse taps only. Proxy forwarder on 127.0.0.1:18080 (already running).
"""
import asyncio, json, datetime
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-staging.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix10-walkthrough/evidence"
LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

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


async def wait_phone(page, tag, timeout=90000):
    try:
        await page.wait_for_selector('#bdSingle .bd-phone', timeout=timeout)
        await page.wait_for_timeout(2000)
        return True
    except Exception as e:
        log(ev="phone_timeout", tag=tag, err=str(e)[:100])
        return False

async def ball_center(page):
    return await page.evaluate("() => { const b = document.querySelector('#bdSingle .bd-ball'); if (!b) return null; const r = b.getBoundingClientRect(); return {x: r.x + r.width/2, y: r.y + r.height/2}; }")

async def state(page):
    return await page.evaluate("""() => ({
      endVisible: (document.getElementById('bdEndPhone')||{}).hidden === false,
      title: (document.getElementById('fpWalkQ')||{}).textContent || '',
      key: (() => { const ph = document.querySelector('#bdSingle .bd-phone'); return ph ? ph.getAttribute('data-key') : ''; })(),
      phase: (document.body.className.match(/bd-phase-[a-z]+/) || [null])[0],
      failHidden: (document.getElementById('fpWalkFailLine')||{}).hidden,
      failText: (document.getElementById('fpWalkFailLine')||{}).textContent || '',
      readyHidden: (document.getElementById('fpWalkReadyLine')||{}).hidden,
    })""")

async def fill_inputs(page):
    """Fill every visible select/text input in the walk phone with a sane answer."""
    return await page.evaluate("""() => {
      const out = [];
      const ph = document.querySelector('#bdSingle .bd-phone');
      if (!ph) return out;
      for (const el of ph.querySelectorAll('select, input[type=text], textarea')) {
        if (el.offsetParent === null) continue;
        if (el.tagName === 'SELECT') {
          const opts = [...el.options].filter(o => o.value !== '' && !/select|choose/i.test(o.text));
          if (!opts.length) continue;
          // prefer Canada / Technology / Coding where offered
          const pref = opts.find(o => /canada/i.test(o.text)) || opts.find(o => /technology/i.test(o.text)) || opts.find(o => /coding/i.test(o.text)) || opts[0];
          el.value = pref.value;
          el.dispatchEvent(new Event('change', {bubbles: true}));
          out.push('select:' + (el.name || el.id || '') + '=' + pref.text);
        } else {
          el.value = 'Maker test answer';
          el.dispatchEvent(new Event('input', {bubbles: true}));
          out.push('text:' + (el.name || el.id || ''));
        }
      }
      return out;
    }""")

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
                                          args=["--no-sandbox", "--ignore-certificate-errors"])
        # ============ A: entrance (390x844) ============
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        await goto_retry(page, BASE, "A-entrance")
        await page.wait_for_timeout(4000)
        ent = await page.evaluate("""() => {
          const img = document.getElementById('fpCircleNImg');
          const main = document.getElementById('fp-main-n') || document.querySelector('.fp-main-n');
          const sb = document.querySelector('.bd-clock');
          const nm = document.getElementById('userName');
          return {
            nImgSrc: img ? (img.getAttribute('src') || '').slice(0, 60) : null,
            nImgNatural: img ? img.naturalWidth + 'x' + img.naturalHeight : null,
            nImgRect: img ? (() => { const r = img.getBoundingClientRect(); return Math.round(r.width) + 'x' + Math.round(r.height); })() : null,
            mainN: main ? (() => { const r = main.getBoundingClientRect(); return Math.round(r.width) + 'x' + Math.round(r.height); })() : null,
            clock: sb ? sb.textContent : null,
            nameField: !!nm,
          };
        }""")
        log(ev="entrance", **ent)
        await page.screenshot(path=f"{OUT}/fix10-entrance-390.png")
        # name persist: type, reload, poll up to 30s (the 47MB script executes late)
        try:
            # the 47MB page's scripts attach the save listener late; wait for
            # the page to be ready, and retry the fill if nothing was stored.
            await page.wait_for_timeout(20000)
            for _try in range(2):
                await page.fill("#userName", "Fix10 Maker One")
                await page.wait_for_timeout(1200)
                _st = await page.evaluate("() => localStorage.getItem('nayanet_smart_name') || ''")
                if _st:
                    break
                await page.wait_for_timeout(10000)
            await page.reload(wait_until="commit", timeout=120000)
            nv = {"val": "", "stored": ""}
            for _ in range(15):
                await page.wait_for_timeout(2000)
                nv = await page.evaluate("() => ({val: (document.getElementById('userName')||{}).value || '', stored: localStorage.getItem('nayanet_smart_name') || ''})")
                if nv["val"]:
                    break
            log(ev="entrance_name_persist", **nv)
        except Exception as e:
            log(ev="entrance_name_persist", err=str(e)[:120])
        await ctx.close()

        # ============ B: fresh full walk (390x844) ============
        ctxB = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pageB = await ctxB.new_page()
        netB = []
        pageB.on("response", lambda r: netB.append(f"{r.status} {r.url[:140]}") if "welcome/complete" in r.url else None)
        await goto_retry(pageB, BASE + "?walk=1&name=Fix10m1&alias=fix10m1", "B-fresh")
        await wait_phone(pageB, "B-fresh")
        c0 = await pageB.evaluate("() => { const c = document.querySelector('.bd-clock'); return c ? c.textContent : null; }")
        await pageB.wait_for_timeout(17000)
        c1 = await pageB.evaluate("() => { const c = document.querySelector('.bd-clock'); return c ? c.textContent : null; }")
        log(ev="clock_live", t0=c0, t1=c1, changed=(c0 != c1))
        hired = False
        for step in range(45):
            st = await state(pageB)
            if st["endVisible"]:
                hired = True
                log(ev="fresh_walk_hired", steps=step, title=st["title"])
                break
            log(ev="fresh_walk_step", n=step, key=st["key"], phase=st["phase"], title=(st["title"] or "")[:60])
            if step in (0, 7, 8, 14, 18, 25):
                await pageB.screenshot(path=f"{OUT}/fix10-walk-step{step}-{st['key'] or 'na'}-390.png")
            filled = await fill_inputs(pageB)
            if filled:
                log(ev="fresh_walk_filled", n=step, filled=filled)
            c = await ball_center(pageB)
            if not c:
                log(ev="fresh_walk_NO_BALL", n=step); break
            await pageB.mouse.click(c["x"], c["y"])
            await pageB.wait_for_timeout(4500)
        if not hired:
            st = await state(pageB)
            log(ev="fresh_walk_NOT_HIRED", **st)
        await pageB.screenshot(path=f"{OUT}/fix10-walk-end-390.png")
        endbtns = await pageB.evaluate("""() => {
          const g = document.querySelector('.fp-walk-endgrid');
          if (!g) return null;
          return [...g.querySelectorAll('button, a')].map(b => ({t: b.textContent.trim().slice(0,40), vis: b.offsetParent !== null,
            r: (() => { const x = b.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom)}; })()}));
        }""")
        log(ev="end_buttons_390", buttons=endbtns, net_complete=[n for n in netB if "complete" in n])
        await ctxB.close()

        # ============ C: returning stale vault (D9) + Try again via aborted POST ============
        ctxC = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pageC = await ctxC.new_page()
        netC = []
        pageC.on("request", lambda r: netC.append(f"{r.method} {r.url[:140]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        pageC.on("response", lambda r: netC.append(f"RESP {r.status} {r.url[:140]}") if ("welcome/complete" in r.url or "nayanet_identities" in r.url) else None)
        await goto_retry(pageC, BASE + "?walk=1&name=Fix9chk1&alias=fix9chk1", "C-stale")
        await pageC.wait_for_timeout(3000)
        ANS = {k: "Maker answer for " + k for k in ["live","age_lang","gender","favorites","sports","skills","connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","education","experience","achievements","values_stand","usefor","nayanet1","nayanet2"]}
        await pageC.evaluate("""(args) => {
          const [alias, name, idx, answers, vault] = args;
          localStorage.setItem('naya_welcome_right_v1:' + alias, JSON.stringify({alias, answers, topics: [], reveal: null, idx}));
          localStorage.setItem('nayanet_smart_name', name);
          localStorage.setItem('nayanet_smart_alias', alias);
          if (vault) localStorage.setItem('nayanet_vault_key', vault);
        }""", ["fix9chk1", "Fix9chk1", 25, ANS, "stale-vault-key-checker"])
        await pageC.reload(wait_until="commit", timeout=120000)
        await wait_phone(pageC, "C-stale")
        for attempt in range(4):
            st = await state(pageC)
            if st["endVisible"]:
                break
            c = await ball_center(pageC)
            if c:
                await pageC.mouse.click(c["x"], c["y"])
            await pageC.wait_for_timeout(8000)
        st = await state(pageC)
        log(ev="returning_stale_vault", **st, net=netC)
        await pageC.screenshot(path=f"{OUT}/fix10-stalevault-390.png")
        await ctxC.close()

        # ============ C2: Try again — abort the first complete POST ============
        ctxC2 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pageC2 = await ctxC2.new_page()
        netC2 = []
        pageC2.on("response", lambda r: netC2.append(f"RESP {r.status} {r.url[:140]}") if "welcome/complete" in r.url else None)
        await goto_retry(pageC2, BASE + "?walk=1&name=Fix10m2&alias=fix10m2", "C2-tryagain")
        await pageC2.wait_for_timeout(3000)
        await pageC2.evaluate("""(args) => {
          const [alias, name, idx, answers] = args;
          localStorage.setItem('naya_welcome_right_v1:' + alias, JSON.stringify({alias, answers, topics: [], reveal: null, idx}));
          localStorage.setItem('nayanet_smart_name', name);
          localStorage.setItem('nayanet_smart_alias', alias);
          localStorage.removeItem('nayanet_vault_key');
        }""", ["fix10m2", "Fix10m2", 25, ANS])
        await pageC2.reload(wait_until="commit", timeout=120000)
        await wait_phone(pageC2, "C2-tryagain")
        aborted = {"n": 0}
        async def abort_complete(route):
            aborted["n"] += 1
            await route.abort()
        await pageC2.route("**/api/welcome/complete", abort_complete)
        for attempt in range(4):
            st = await state(pageC2)
            if st["endVisible"]:
                break
            c = await ball_center(pageC2)
            if c:
                await pageC2.mouse.click(c["x"], c["y"])
            await pageC2.wait_for_timeout(8000)
        st = await state(pageC2)
        retry_vis = await pageC2.evaluate("() => { const b = document.getElementById('fpWalkRetry'); return b ? b.offsetParent !== null : null; }")
        log(ev="tryagain_fail_screen", **st, retryVisible=retry_vis, aborted=aborted["n"], net=netC2)
        await pageC2.screenshot(path=f"{OUT}/fix10-tryagain-fail-390.png")
        if retry_vis:
            await pageC2.unroute("**/api/welcome/complete")
            c = await pageC2.evaluate("() => { const e = document.getElementById('fpWalkRetry'); if (!e) return null; const r = e.getBoundingClientRect(); return {x: r.x + r.width/2, y: r.y + r.height/2}; }")
            if c:
                await pageC2.mouse.click(c["x"], c["y"])
                await pageC2.wait_for_timeout(9000)
                st2 = await state(pageC2)
                log(ev="tryagain_after_retry", **st2, net=netC2)
                await pageC2.screenshot(path=f"{OUT}/fix10-tryagain-after-390.png")
        await ctxC2.close()

        # ============ D: example cards + Q7 + helpers + Q26 (390x844) ============
        ctxD = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pageD = await ctxD.new_page()
        await goto_retry(pageD, BASE + "?walk=1&name=Fix10m4&alias=fix10m4", "D-cards")
        await pageD.wait_for_timeout(3000)
        CARD_JS = """() => {
          const r = e => { const x = e.getBoundingClientRect(); return {top: Math.round(x.top), bottom: Math.round(x.bottom), h: Math.round(x.height)}; };
          const vis = e => e && e.offsetParent !== null;
          let best = null;
          for (const e of document.querySelectorAll('#bdSingle *')) {
            if (!vis(e)) continue;
            if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.includes('OUR EXAMPLE'))) continue;
            if (!best || e.getBoundingClientRect().height < best.getBoundingClientRect().height) best = e;
          }
          const ph = document.querySelector('#bdSingle .bd-phone');
          const foot = ph ? ph.querySelector('.bd-foot') : null;
          const out = {key: ph ? ph.getAttribute('data-key') : null, phase: (document.body.className.match(/bd-phase-[a-z]+/) || [null])[0],
                       footTop: foot ? Math.round(foot.getBoundingClientRect().top) : null};
          if (best) { out.card = r(best); out.scrollH = best.scrollHeight; out.clientH = best.clientHeight; out.overflowY = getComputedStyle(best).overflowY; out.tail = best.innerText.slice(-120); }
          return out;
        }"""
        IDX = {"motto": 7, "vision": 8, "promise": 14, "gift": 15, "work": 18, "education": 19, "experience": 20, "achievements": 21, "usefor": 23, "nayanet2": 25}
        for key, idx in IDX.items():
            await pageD.evaluate("""(args) => {
              const [alias, name, idx, answers] = args;
              localStorage.setItem('naya_welcome_right_v1:' + alias, JSON.stringify({alias, answers, topics: [], reveal: null, idx}));
              localStorage.setItem('nayanet_smart_name', name);
            }""", ["fix10m4", "Fix10m4", idx, ANS])
            await pageD.reload(wait_until="commit", timeout=120000)
            await wait_phone(pageD, "D-card-" + key)
            # tap ball to reach reveal phase if needed
            for _ in range(2):
                m0 = await pageD.evaluate(CARD_JS)
                if m0.get("card"):
                    break
                c = await ball_center(pageD)
                if c:
                    await pageD.mouse.click(c["x"], c["y"])
                await pageD.wait_for_timeout(3500)
            m = await pageD.evaluate(CARD_JS)
            log(ev="example_card", step=key, **{k: v for k, v in m.items() if k != "key"})
            if key in ("vision", "promise", "nayanet2"):
                await pageD.screenshot(path=f"{OUT}/fix10-card-{key}-390.png")
        # Q7 connect match
        ANS7 = dict(ANS); ANS7.update({"live": "Canada", "favorites": "Technology", "skills": "Coding", "connect": "Coding"})
        await pageD.evaluate("""(args) => {
          const [alias, name, idx, answers] = args;
          localStorage.setItem('naya_welcome_right_v1:' + alias, JSON.stringify({alias, answers, topics: [], reveal: null, idx}));
        }""", ["fix10m4", "Fix10m4", 6, ANS7])
        await pageD.reload(wait_until="commit", timeout=120000)
        await wait_phone(pageD, "D-q7")
        for _ in range(2):
            m0 = await pageD.evaluate(CARD_JS)
            if m0.get("card"):
                break
            c = await ball_center(pageD)
            if c:
                await pageD.mouse.click(c["x"], c["y"])
            await pageD.wait_for_timeout(3500)
        q7 = await pageD.evaluate("""() => {
          const ph = document.querySelector('#bdSingle .bd-phone');
          const txt = ph ? ph.innerText : '';
          const btn = [...document.querySelectorAll('#bdSingle button')].find(b => /CONNECT/i.test(b.textContent));
          return {key: ph ? ph.getAttribute('data-key') : null,
                  hasCanada: /Canada/i.test(txt), hasCoding: /Coding/i.test(txt),
                  hasSofia: /Sofia/i.test(txt), hasBeirut: /Beirut/i.test(txt),
                  connectBtnClass: btn ? btn.className : null,
                  connectBtnBg: btn ? getComputedStyle(btn).backgroundColor : null,
                  tail: txt.slice(0, 400)};
        }""")
        log(ev="q7_match", **q7)
        await pageD.screenshot(path=f"{OUT}/fix10-q7-390.png")
        # D18 isolation: load as a different alias, confirm fresh start
        await pageD.evaluate("""() => {
          localStorage.setItem('naya_welcome_right_v1:fix10m1', JSON.stringify({alias: 'fix10m1', answers: {live: 'Canada'}, topics: [], reveal: null, idx: 25}));
        }""")
        await goto_retry(pageD, BASE + "?walk=1&name=Fix10m5&alias=fix10m5", "D-isolation")
        await pageD.wait_for_timeout(3500)
        iso = await pageD.evaluate("""() => {
          const ph = document.querySelector('#bdSingle .bd-phone');
          return {key: ph ? ph.getAttribute('data-key') : null,
                  storedM1: localStorage.getItem('naya_welcome_right_v1:fix10m1') ? JSON.parse(localStorage.getItem('naya_welcome_right_v1:fix10m1')).idx : null,
                  storedM5: localStorage.getItem('naya_welcome_right_v1:fix10m5')};
        }""")
        log(ev="peruser_isolation", **iso)
        await ctxD.close()

        # ============ E: desktop + short viewport end screens ============
        for (w, h, tag) in [(1440, 900, "1440"), (751, 445, "751x445")]:
            ctxE = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
            pageE = await ctxE.new_page()
            await goto_retry(pageE, BASE + "?walk=1&name=Fix10m1&alias=fix10m1", f"E-{tag}")
            await pageE.wait_for_timeout(3000)
            await pageE.evaluate("""(args) => {
              const [alias, name, idx, answers] = args;
              localStorage.setItem('naya_welcome_right_v1:' + alias, JSON.stringify({alias, answers, topics: [], reveal: null, idx}));
              localStorage.setItem('nayanet_smart_name', name);
            }""", ["fix10m1", "Fix10m1", 25, ANS])
            await pageE.reload(wait_until="commit", timeout=120000)
            await wait_phone(pageE, "E-" + tag)
            for attempt in range(4):
                st = await state(pageE)
                if st["endVisible"]:
                    break
                c = await ball_center(pageE)
                if c:
                    await pageE.mouse.click(c["x"], c["y"])
                await pageE.wait_for_timeout(8000)
            st = await state(pageE)
            geo = await pageE.evaluate("""(vw, vh) => {
              const g = document.querySelector('.fp-walk-endgrid');
              const foot = document.querySelector('#bdEndPhone .bd-foot');
              const ball = document.querySelector('#bdEndPhone .bd-ball');
              const out = {vw, vh, endVisible: (document.getElementById('bdEndPhone')||{}).hidden === false,
                           scrollH: document.documentElement.scrollHeight, canScroll: document.documentElement.scrollHeight > vh};
              if (g) out.btns = [...g.querySelectorAll('button, a')].map(b => { const r = b.getBoundingClientRect(); return {t: b.textContent.trim().slice(0,30), top: Math.round(r.top), bottom: Math.round(r.bottom), inView: r.top >= 0 && r.bottom <= vh}; });
              if (foot) { const r = foot.getBoundingClientRect(); out.foot = {top: Math.round(r.top), bottom: Math.round(r.bottom)}; }
              if (ball) { const r = ball.getBoundingClientRect(); out.ball = {top: Math.round(r.top), bottom: Math.round(r.bottom)}; }
              return out;
            }""", w, h)
            log(ev="end_viewport", tag=tag, **st, **geo)
            await pageE.screenshot(path=f"{OUT}/fix10-end-{tag}.png")
            # tap See my world at desktop
            if tag == "1440":
                see = await pageE.evaluate("() => { const b = [...document.querySelectorAll('.fp-walk-endgrid button, .fp-walk-endgrid a')].find(x => /see my world/i.test(x.textContent)); if (!b) return null; const r = b.getBoundingClientRect(); return {x: r.x + r.width/2, y: r.y + r.height/2}; }")
                if see:
                    await pageE.mouse.click(see["x"], see["y"])
                    await pageE.wait_for_timeout(6000)
                    log(ev="see_my_world_1440", url=pageE.url[:160])
                    await pageE.screenshot(path=f"{OUT}/fix10-seemyworld-1440.png")
            await ctxE.close()

        # ============ F: identity page — name field + live cert date ============
        ctxF = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pageF = await ctxF.new_page()
        await goto_retry(pageF, BASE + "identity.html?name=Fix10m1&alias=fix10m1", "F-identity")
        await pageF.wait_for_timeout(4000)
        ident = await pageF.evaluate("""() => {
          const ni = document.getElementById('nameInput');
          const body = document.body.innerText;
          return {nameField: !!ni, nameVal: ni ? ni.value : null,
                  hasOct20: /20 OCT 2026/i.test(body),
                  certDateSnippet: (body.match(/(SUNDAY|MONDAY|TUESDAY|WEDNESDAY|THURSDAY|FRIDAY|SATURDAY)[^\\n]{0,40}/i) || [null])[0],
                  today: new Date().toDateString()};
        }""")
        log(ev="identity", **ident)
        await pageF.screenshot(path=f"{OUT}/fix10-identity-390.png")
        await ctxF.close()

        await browser.close()
        with open(f"{OUT}/fix10-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        print("FIX10 PROBE DONE")

asyncio.run(main())
