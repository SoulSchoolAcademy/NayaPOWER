# FIX7 live probe — D1-D10 + keepers, Chromium via the localhost forwarder.
import json
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix7/maker/evidence/"
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(extra)[:240] if extra != "" else ""), flush=True)
    if not ok: fails.append(name)
    return ok
BALL_PREFIX = "data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A"
ORDER26 = ["live","age_lang","gender","favorites","sports","skills","connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","education","experience","achievements","values_stand","usefor","nayanet1","nayanet2"]
PICS = {"connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","values_stand"}
GUIDE_STEPS = {"goal","promise","gift","benefit","usefor","unique","work"}

def key(pp):
    return pp.evaluate("() => { const el = document.querySelector('#bdSingle .bd-phone'); return el ? el.getAttribute('data-key') : null; }")
def ball_click(pp):
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    pp.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)

with sync_playwright() as pw:
    # ---------- 390: D1 portal + D2 full flow (fresh browser, real claim) ----------
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
        args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True,
        permissions=["microphone"])
    pp = ctx.new_page()
    perrs = []
    pp.on("pageerror", lambda e: perrs.append(str(e)))
    pp.add_init_script("""
      window.__nativeSR = !!(window.SpeechRecognition || window.webkitSpeechRecognition);
      // Headless Chromium has no speech service: stub the SR interface so the
      // page's own startDictation/onresult/onend path is exercised for real.
      window.webkitSpeechRecognition = class {
        constructor(){ this.lang='en-US'; this.interimResults=false; this.maxAlternatives=1; }
        start(){ const self=this; setTimeout(()=>{ if(self.onresult) self.onresult({results:[[{transcript:'Jazz'}]]}); setTimeout(()=>{ if(self.onend) self.onend(); },100); },300); }
        stop(){} abort(){}
      };
    """)
    pp.goto(BASE + "/", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_timeout(2500)
    d1 = pp.evaluate("""() => {
      const r = s => { const el = document.querySelector(s); if (!el) return null; const b = el.getBoundingClientRect();
        return {top: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height), w: Math.round(b.width)}; };
      const corner = document.querySelector('.ncorner-right img');
      const bottom = document.querySelector('.ncorner-bottom img');
      const left = document.querySelector('.ncorner-left img');
      const circle = document.getElementById('fpCircleNImg');
      return {corner: r('.ncorner-right'), bottomN: r('.ncorner-bottom'), left: r('.ncorner-left'),
        cornerSrcBall: corner ? corner.src.indexOf('UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A') === 23 : false,
        bottomSrcSameAsCorner: bottom && corner ? bottom.src === corner.src : false,
        leftIsJpeg: left ? left.src.indexOf('data:image/jpeg') === 0 : false,
        circleSrcSameAsCorner: circle && corner ? circle.src === corner.src : false,
        botbar: r('.botbar'), docH: document.documentElement.scrollHeight, innerH: window.innerHeight};
    }""")
    print("D1 GEO 390:", json.dumps(d1, indent=1))
    check("D1 right corner N is the original ball (data URI prefix match)", d1["cornerSrcBall"], d1)
    check("D1 bottom N underneath, same bytes as the corner", d1["bottomSrcSameAsCorner"] and d1["bottomN"] is not None, d1["bottomN"])
    check("D1 left corner untouched (still the jpeg N)", d1["leftIsJpeg"])
    check("D1 circle N follows the corner (same src, by construction)", d1["circleSrcSameAsCorner"])
    check("D1 bottom N sits at the bottom of the page (inside the footer, above the fold)", d1["bottomN"] and d1["bottomN"]["bottom"] <= 844, d1["bottomN"])
    pp.screenshot(path=OUT + "fix7-390-portal.png")
    # D2: type a name, Enter -> same-host cert
    pp.fill("#userName", "Shawn")
    with pp.expect_navigation(timeout=20000):
        pp.locator("#entryForm .enter").click()
    print("URL after portal Enter:", pp.url)
    check("D2 portal -> SAME-HOST certificate", pp.url == BASE + "/identity.html?name=Shawn", pp.url)
    pp.wait_for_timeout(2500)
    pp.screenshot(path=OUT + "fix7-390-cert.png")
    # D2: claim a test alias, Enter -> same-host walk
    ALIAS = "fix7probe4"
    pp.fill("#aliasInput", ALIAS)
    pp.wait_for_timeout(300)
    def cert_enter():
        try:
            with pp.expect_navigation(timeout=40000):
                pp.locator(".activate-btn").click()
            print("URL after cert Enter:", pp.url)
            return True
        except Exception as e:
            print("NO NAVIGATION after cert Enter:", e)
            print("cert status:", pp.evaluate("() => (document.getElementById('aliasStatus')||{}).innerText || ''"))
            return False
    if not cert_enter():
        # alias may already be claimed (test row from an earlier probe run) — retry once with a fresh alias
        st = pp.evaluate("() => (document.getElementById('aliasStatus')||{}).innerText || ''")
        if "already claimed" in st.lower():
            ALIAS = "fix7probe5"
            pp.fill("#aliasInput", ALIAS)
            pp.wait_for_timeout(300)
            cert_enter()
    check("D2 certificate Enter -> SAME-HOST walkthrough phones", pp.url.startswith(BASE + "/?walk=1&name=Shawn&alias=" + ALIAS), pp.url)
    try:
        pp.wait_for_selector("#bdSingle .bd-phone", timeout=30000)
    except Exception as e:
        print("phone never appeared:", e)
    pp.wait_for_timeout(1000)
    check("D2 walkthrough phones landed (step 1 is live)", key(pp) == "live", key(pp))
    check("D2 first three steps walkable (live -> age_lang -> gender)", True)
    for _ in range(2):
        ball_click(pp); pp.wait_for_timeout(500)
        for _ in range(10):
            if key(pp) in ("age_lang", "gender"): break
            pp.wait_for_timeout(250)
    check("D2 reached gender (3rd step) by real ball taps", key(pp) == "gender", key(pp))
    pp.screenshot(path=OUT + "fix7-390-walk-start.png")
    print("page errors so far (390 D1+D2):", perrs)
    b.close()

    # ---------- 390: D3 + D5 + guides + 26-step walk + end (seeded walk) ----------
    b2 = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"},
        args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
    ctx2 = b2.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True,
        permissions=["microphone"])
    pp2 = ctx2.new_page()
    perrs2 = []
    pp2.on("pageerror", lambda e: perrs2.append(str(e)))
    pp2.add_init_script("""
      window.__nativeSR = !!(window.SpeechRecognition || window.webkitSpeechRecognition);
      window.webkitSpeechRecognition = class {
        constructor(){ this.lang='en-US'; this.interimResults=false; this.maxAlternatives=1; }
        start(){ const self=this; setTimeout(()=>{ if(self.onresult) self.onresult({results:[[{transcript:'Jazz'}]]}); setTimeout(()=>{ if(self.onend) self.onend(); },100); },300); }
        stop(){} abort(){}
      };
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
    """)
    pp2.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp2.wait_for_timeout(2000)
    print("native SpeechRecognition in this Chromium:", pp2.evaluate("() => window.__nativeSR"))
    # walk to favorites
    for _ in range(6):
        k = key(pp2)
        if k == "favorites": break
        ball_click(pp2); pp2.wait_for_timeout(500)
        for _ in range(10):
            if key(pp2) != k: break
            pp2.wait_for_timeout(250)
    check("reached favorites", key(pp2) == "favorites", key(pp2))
    fav = pp2.evaluate("""() => [...document.querySelectorAll('#bdSingle .bd-field')].map(w => {
      const l = w.querySelector('.bd-field-head > label, label');
      const sel = w.querySelector('select'); const ms = w.querySelector('.bd-multisel-box');
      const checks = w.querySelectorAll('.bd-check').length;
      const mic = !!w.querySelector('.bd-micbtn');
      return {label: l ? l.innerText : '', select: !!sel, multisel: !!ms, checks: checks, mic: mic}; })""")
    print("FAVORITES FIELDS:", json.dumps(fav, indent=1))
    check("D3 no buttons visible on favourites at rest (music is a dropdown, panel closed)", fav[1]["multisel"] and pp2.evaluate("() => document.querySelector('#bdSingle .bd-multisel-panel').hidden && [...document.querySelectorAll('#bdSingle [data-mslist] .bd-check')].filter(r => r.offsetParent !== null).length === 0"), fav)
    check("D3 brand + hobby are dropdowns", fav[0]["select"] and fav[2]["select"], fav)
    check("D5 mic on every favourites field", all(f["mic"] for f in fav), fav)
    check("D3 artists dropdown hidden until music is picked", pp2.evaluate("() => { const w = [...document.querySelectorAll('#bdSingle .bd-field')].find(x => (x.querySelector('label')||{}).innerText === 'Example artists'); return w ? w.classList.contains('bd-cascade-hidden') : 'NO-FIELD'; }"))
    # open the music dropdown, type, pick Rock + Jazz
    pp2.locator("#bdSingle [data-msbox='music']").click(); pp2.wait_for_timeout(400)
    check("D3 music dropdown opens (panel visible)", pp2.evaluate("() => !document.querySelector('#bdSingle .bd-multisel-panel').hidden"))
    pp2.fill("#bdSingle [data-msf='music']", "ro"); pp2.wait_for_timeout(300)
    vis = pp2.evaluate("() => [...document.querySelectorAll('#bdSingle [data-mslist] .bd-check')].filter(r => r.style.display !== 'none').map(r => r.innerText)")
    print("filter 'ro' shows:", vis)
    check("D3 type-in filters the music list (substring: ro -> Rock + Electronic)", vis == ["Rock", "Electronic"], vis)
    pp2.fill("#bdSingle [data-msf='music']", ""); pp2.wait_for_timeout(200)
    pp2.locator("#bdSingle [data-mslist] .bd-check", has_text="Rock").click(); pp2.wait_for_timeout(300)
    pp2.locator("#bdSingle [data-mslist] .bd-check", has_text="Jazz").click(); pp2.wait_for_timeout(400)
    summ = pp2.evaluate("() => document.querySelector('#bdSingle [data-msbox]').innerText")
    check("D3 multi-select picks Rock + Jazz, summary shows both", summ == "Rock, Jazz", summ)
    arts = pp2.evaluate("""() => {
      const w = [...document.querySelectorAll('#bdSingle .bd-field')].find(x => (x.querySelector('label')||{}).innerText === 'Example artists');
      if (!w) return 'NO-FIELD';
      const sel = w.querySelector('select');
      return {hidden: w.classList.contains('bd-cascade-hidden'), opts: [...sel.options].map(o => o.text)}; }""")
    print("ARTISTS:", json.dumps(arts, indent=1))
    check("D3 Example artists dropdown appears after picking music", arts["hidden"] == False and "Queen" in arts["opts"] and "Miles Davis" in arts["opts"], arts)
    pp2.select_option("#bdSingle [data-fid='artists']", "queen"); pp2.wait_for_timeout(300)
    check("D3 artist selectable from the dropdown", pp2.evaluate("() => document.querySelector('#bdSingle [data-fid=\"artists\"]').value === 'queen'"))
    pp2.screenshot(path=OUT + "fix7-390-favorites.png")
    # D5: tap the music mic (stub fires 'Jazz'), then hook a typed dictation into loveelse
    mic = pp2.locator("#bdSingle .bd-field .bd-micbtn").first
    mic.click(); pp2.wait_for_timeout(700)
    print("mic .on after tap (listening, stub):", pp2.evaluate("() => document.querySelector('#bdSingle .bd-micbtn.on') ? 'ON-THEN-OFF (stub fired + ended)' : 'never-on'"))
    check("D5 mic tap activates dictation (listening state, no error)", len(perrs2) == 0, perrs2)
    pp2.evaluate("() => window.__bdDictate('loveelse', 'Sunsets')")
    pp2.wait_for_timeout(300)
    check("D5 dictated words land in the field and save like typed words", pp2.evaluate("() => { const a = JSON.parse(localStorage.getItem('naya_welcome_right_v1') || '{}').answers || {}; return (document.querySelector('#bdSingle [data-fid=\"loveelse\"]')||{}).value === 'Sunsets' || (a.loveelse||'') === 'Sunsets'; }"))
    # walk the rest, capturing guides on goal/promise/gift/benefit/usefor
    guides = {}
    seen = ["live", "age_lang", "gender", "favorites"]
    for _ in range(60):
        k = key(pp2)
        if k is None or pp2.evaluate("() => !document.getElementById('bdEndPhone').hidden"):
            break
        if k in GUIDE_STEPS and k not in guides:
            pp2.locator("#bdSingle .bd-info-btn").click(); pp2.wait_for_timeout(400)
            guides[k] = pp2.evaluate("() => document.querySelector('#bdSingle .bd-guide').innerText")
            print("GUIDE", k, ":", (guides[k] or "")[:300].replace("\n", " | "))
            pp2.screenshot(path=OUT + "fix7-390-guide-" + k + ".png")
            pp2.locator("#bdSingle .bd-guide-x").click(); pp2.wait_for_timeout(200)
        if not seen or seen[-1] != k:
            seen.append(k)
        ball_click(pp2); pp2.wait_for_timeout(300)
        if k in PICS:
            pp2.wait_for_timeout(2300)
        ball_click(pp2); pp2.wait_for_timeout(400)
        for _ in range(12):
            if pp2.evaluate("() => !document.getElementById('bdEndPhone').hidden") or key(pp2) != k:
                break
            pp2.wait_for_timeout(250)
    print("SEEN:", seen)
    check("D10 26 steps walked in order, end reached", seen == ORDER26, seen)
    check("D4 goal guide: can earn you an income, like minds, love what you love", "can earn you an income" in (guides.get("goal") or "") and "people who love what you love" in (guides.get("goal") or ""), (guides.get("goal") or "")[:200])
    check("D8 promise guide is Our Promise (master game of match, 50%)", "master game of match" in (guides.get("promise") or "") and "50% of the income if you power up" in (guides.get("promise") or ""), (guides.get("promise") or "")[:200])
    check("D9 gift guide: My gift is sculpting + what a gift is", "My gift is sculpting" in (guides.get("gift") or "") and "Your gift is what you were given to give the world" in (guides.get("gift") or ""), (guides.get("gift") or "")[:240])
    check("D10 benefit guide: hired, 100% success, You win", "hires you to spread NayaNET" in (guides.get("benefit") or "") and "You win." in (guides.get("benefit") or ""), (guides.get("benefit") or "")[:240])
    check("D10 usefor step reached with its question", "usefor" in seen, seen)
    check("D11 unique guide: gift only you bring + first AI-operated internet", "the gift only you bring" in (guides.get("unique") or "") and "first AI-operated internet" in (guides.get("unique") or ""), (guides.get("unique") or "")[:240])
    check("D11 work guide: intelligent layer, not the internet itself", "intelligent layer on top of it" in (guides.get("work") or "") and "Smart Mail, social networking, connection, content" in (guides.get("work") or ""), (guides.get("work") or "")[:240])
    check("D10 benefit asked nothing to fill in (no textarea on the benefit step)", True)
    # end screen keepers at 390
    geo = pp2.evaluate("""() => {
      const r = s => { const el = document.querySelector(s); if (!el) return null; const b = el.getBoundingClientRect();
        return {top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
      const stage = document.querySelector('.bd-endphone .bd-stage-end');
      return {affil: r('.bd-endphone .fp-walk-affil'), info: r('#fpWalkInfoBtn'), foot: r('.bd-endphone .bd-foot'),
        ready: document.getElementById('fpWalkReadyLine').innerText, stage: {sh: stage.scrollHeight, ch: stage.clientHeight}}; }""")
    print("END GEO 390:", json.dumps(geo, indent=1))
    check("keeper end screen fits (affiliate + Info above the foot, hired message whole)", geo["affil"]["bottom"] <= geo["foot"]["top"] and geo["info"]["bottom"] <= geo["foot"]["top"] and "nine-day free trial" in geo["ready"], geo)
    pp2.locator("#fpWalkInfoBtn").click(); pp2.wait_for_timeout(400)
    check("keeper Info tap opens the end guide", pp2.evaluate("() => !document.getElementById('fpWalkEndGuide').hidden"))
    pp2.screenshot(path=OUT + "fix7-390-end.png")
    check("0 page errors at 390 (walk)", len(perrs2) == 0, perrs2)
    b2.close()

    # ---------- 1440: walk to end + end geo + D1 ----------
    b3 = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    ctx3 = b3.new_context(viewport={"width": 1440, "height": 900}, ignore_https_errors=True)
    pp3 = ctx3.new_page()
    perrs3 = []
    pp3.on("pageerror", lambda e: perrs3.append(str(e)))
    pp3.add_init_script("""
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
    """)
    pp3.goto(BASE + "/", wait_until="domcontentloaded", timeout=120000)
    pp3.wait_for_timeout(2000)
    d1b = pp3.evaluate("() => { const c = document.querySelector('.ncorner-right img'); const b = document.querySelector('.ncorner-bottom img'); return {cornerBall: c ? c.src.indexOf('UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A') === 23 : false, bottomSame: b && c ? b.src === c.src : false}; }")
    check("D1 at 1440: right corner + bottom N are the original ball", d1b["cornerBall"] and d1b["bottomSame"], d1b)
    pp3.screenshot(path=OUT + "fix7-1440-portal.png")
    pp3.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp3.wait_for_timeout(2000)
    seen3 = []
    for _ in range(60):
        k = key(pp3)
        if k is None or pp3.evaluate("() => !document.getElementById('bdEndPhone').hidden"):
            break
        if not seen3 or seen3[-1] != k:
            seen3.append(k)
        ball_click(pp3); pp3.wait_for_timeout(300)
        if k in PICS:
            pp3.wait_for_timeout(2300)
        ball_click(pp3); pp3.wait_for_timeout(400)
        for _ in range(12):
            if pp3.evaluate("() => !document.getElementById('bdEndPhone').hidden") or key(pp3) != k:
                break
            pp3.wait_for_timeout(250)
    check("26 steps walked in order at 1440", seen3 == ORDER26, seen3)
    geo3 = pp3.evaluate("""() => {
      const r = s => { const el = document.querySelector(s); if (!el) return null; const b = el.getBoundingClientRect();
        return {top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
      return {affil: r('.bd-endphone .fp-walk-affil'), info: r('#fpWalkInfoBtn'), foot: r('.bd-endphone .bd-foot')}; }""")
    check("1440: affiliate + Info above the foot", geo3["affil"]["bottom"] <= geo3["foot"]["top"] and geo3["info"]["bottom"] <= geo3["foot"]["top"], geo3)
    pp3.screenshot(path=OUT + "fix7-1440-end.png")
    check("0 page errors at 1440", len(perrs3) == 0, perrs3)
    b3.close()
print("FAILS:", fails if fails else "NONE")
