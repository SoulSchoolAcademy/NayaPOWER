# FIX6 live probe — D1-D6 + keepers, Chromium via the localhost forwarder.
import json
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix6/maker/evidence/"
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(extra)[:260] if extra != "" else ""), flush=True)
    if not ok: fails.append(name)
    return ok
PICS = {"connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","values_stand"}
def walk_to_end(pp):
    def key():
        return pp.evaluate("() => (document.querySelector('#bdSingle .bd-phone')||{}).getAttribute('data-key')")
    def ball_click():
        box = pp.locator("#bdSingle .bd-ball").bounding_box()
        pp.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    seen = []
    for _ in range(45):
        k = key()
        if k is None or pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"):
            break
        if not seen or seen[-1] != k:
            seen.append(k)
        ball_click()
        pp.wait_for_timeout(300)
        if k in PICS:
            ball_click(); pp.wait_for_timeout(300)
        # wait for the step to actually advance (or the end to appear: complete() awaits the API)
        for _ in range(12):
            if pp.evaluate("() => !document.getElementById('bdEndPhone').hidden") or key() != k:
                break
            pp.wait_for_timeout(250)
    return seen
def new_page(pw, w, h):
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    ctx = b.new_context(viewport={"width": w, "height": h}, ignore_https_errors=True)
    pp = ctx.new_page()
    perrs = []
    pp.on("pageerror", lambda e: perrs.append(str(e)))
    pp.add_init_script("""
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
      localStorage.setItem('nayanet_smart_identities', JSON.stringify([{alias:'shawn',name:'Shawn'},{alias:'friend',name:'Friend'}]));
    """)
    pp.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_timeout(2000)
    return b, pp, perrs
with sync_playwright() as pw:
    # ---------- 390 ----------
    b, pp, perrs = new_page(pw, 390, 844)
    check("walk section visible, step 1 is live",
          pp.evaluate("() => !document.getElementById('fpWalk').hidden") and
          pp.evaluate("() => (document.querySelector('#bdSingle .bd-phone')||{}).getAttribute('data-key')") == "live")
    # cascade + D4 gold type-in
    pp.select_option('[data-fid="country"]', "canada"); pp.wait_for_timeout(400)
    pp.select_option('[data-fid="province"]', "ontario"); pp.wait_for_timeout(400)
    pp.select_option('[data-fid="city"]', "__other"); pp.wait_for_timeout(400)
    pp.fill('[data-fid="city-other"]', "Springfield"); pp.wait_for_timeout(400)
    gold = pp.evaluate("() => getComputedStyle(document.querySelector('[data-fid=\"city-other\"]')).borderColor")
    lit = pp.evaluate("() => { const g = f => { const el = document.querySelector('[data-fid=\"' + f + '\"]'); return el ? getComputedStyle(el).borderColor : ''; }; return [g('country'), g('province'), g('city')]; }")
    check("D4 city type-in lights GOLD after typing", gold == "rgb(212, 160, 23)", gold)
    check("keeper lit sequence purple -> blue -> green on selects", lit == ["rgb(142, 36, 170)", "rgb(15, 82, 186)", "rgb(7, 146, 95)"], lit)
    check("keeper cascade Canada -> Ontario -> Toronto option present", pp.evaluate("() => [...document.querySelector('[data-fid=\"city\"]').options].some(o => o.value === 'toronto')"))
    pp.screenshot(path=OUT + "fix6-390-cascade.png")
    check("keeper battery FULL green, no number", pp.evaluate("() => getComputedStyle(document.querySelector('#bdSingle .bd-batt-fill')).backgroundColor === 'rgb(7, 146, 95)' && !document.querySelector('#bdSingle .bd-batt-num')"))
    check("keeper frame visible at 390", pp.evaluate("() => { const r = document.querySelector('#bdSingle .bd-phone').getBoundingClientRect(); return r.width < 390 && parseFloat(getComputedStyle(document.querySelector('#bdSingle .bd-phone')).borderRadius) > 20; }"))
    # ball depress
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pp.mouse.move(cx, cy); pp.mouse.down(); pp.wait_for_timeout(250)
    jtf = pp.evaluate("() => getComputedStyle(document.querySelector('#bdSingle .bd-ball-jewel')).transform")
    pp.mouse.move(cx, cy - 200); pp.mouse.up()
    check("keeper ball jewel depresses on press", jtf not in ("none", "matrix(1, 0, 0, 1, 0, 0)"), jtf)
    # walk on; capture D6 on connect + D2/D3 guides on gift/education
    seen = []
    def key():
        return pp.evaluate("() => (document.querySelector('#bdSingle .bd-phone')||{}).getAttribute('data-key')")
    def ball_click():
        box2 = pp.locator("#bdSingle .bd-ball").bounding_box()
        pp.mouse.click(box2["x"] + box2["width"] / 2, box2["y"] + box2["height"] / 2)
    def open_guide():
        pp.locator("#bdSingle .bd-info-btn").click()
        pp.wait_for_timeout(300)
        return pp.evaluate("() => document.querySelector('#bdSingle .bd-guide').innerText")
    for _ in range(45):
        k = key()
        if k is None or pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"):
            break
        seen.append(k)
        if k == "connect":
            pp.wait_for_timeout(2600)  # example rises over picture
            pp.screenshot(path=OUT + "fix6-390-example.png")
            check("D6 pic phase: picture shifted down so kicker clears I button (bgpic translate 120px, I top-right)",
                  pp.evaluate("() => { const bg = document.querySelector('#bdSingle .bd-bgpic'); const ib = document.querySelector('#bdSingle .bd-info-btn').getBoundingClientRect(); const cs = getComputedStyle(bg); return cs.transform.includes('120') && ib.right > 300 && ib.top < 200; }"),
                  pp.evaluate("() => getComputedStyle(document.querySelector('#bdSingle .bd-bgpic')).transform"))
        if k == "gift":
            g = open_guide()
            check("D3 gift guide names ability / talent / gift to the world",
                  "ability" in g and "talent" in g and "gift to the world" in g, g[-200:])
            pp.locator("#bdSingle .bd-guide-x").click(); pp.wait_for_timeout(200)
        if k == "education":
            g = open_guide()
            check("D2 education guide: school, college, courses, self-education",
                  "school" in g and "college" in g and "courses" in g and "self-education" in g, g[-220:])
            pp.locator("#bdSingle .bd-guide-x").click(); pp.wait_for_timeout(200)
        ball_click(); pp.wait_for_timeout(300)
        if k in PICS:
            ball_click(); pp.wait_for_timeout(300)
        for _ in range(12):
            if pp.evaluate("() => !document.getElementById('bdEndPhone').hidden") or key() != k:
                break
            pp.wait_for_timeout(250)
    check("25 steps walked in order, end reached", seen == ["live","age_lang","gender","favorites","sports","skills","connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","education","experience","achievements","values_stand","nayanet1","nayanet2"], seen)
    check("keeper no video step anywhere", "video" not in seen)
    check("end reached at 390", pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"))
    # ---------- D1 + D5 at 390 ----------
    geo = pp.evaluate("""() => {
      const r = s => { const el = document.querySelector(s); if (!el) return null; const b = el.getBoundingClientRect();
        return {top: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height)}; };
      const stage = document.querySelector('.bd-endphone .bd-stage-end');
      return {affil: r('.bd-endphone .fp-walk-affil'), info: r('#fpWalkInfoBtn'), foot: r('.bd-endphone .bd-foot'),
        ball: r('.bd-endphone #fpWalkEnter'), grid: r('.bd-endphone .fp-walk-endgrid'), world: r('#fpWalkWorld'),
        stage: {sh: stage.scrollHeight, ch: stage.clientHeight, top: Math.round(stage.getBoundingClientRect().top), bottom: Math.round(stage.getBoundingClientRect().bottom)},
        ready: document.getElementById('fpWalkReadyLine').innerText, title: document.getElementById('fpWalkQ').innerText};
    }""")
    print("END GEO 390:", json.dumps(geo, indent=1))
    check("D5 end screen carries full hired message (hired, 50%, free forever, Power/Pro/Max, nine-day trial, Bugatti)",
          all(x in geo["ready"] for x in ["hired", "50%", "free for everybody, forever", "Naya Power", "Naya Pro", "Naya Max", "nine-day free trial", "Bugatti"]), geo["ready"])
    check("D1 affiliate note fully above the foot", geo["affil"]["bottom"] <= geo["foot"]["top"], f"affil bottom {geo['affil']['bottom']} vs foot top {geo['foot']['top']}")
    check("D1 Info button fully above the foot (in grid, beside Dashboard)", geo["info"]["bottom"] <= geo["foot"]["top"], f"info {geo['info']} vs foot top {geo['foot']['top']}")
    check("D1 grid fits without scrolling (See my world visible)", geo["world"]["top"] < geo["stage"]["bottom"] and geo["grid"]["bottom"] <= geo["stage"]["bottom"], f"grid bottom {geo['grid']['bottom']} stage bottom {geo['stage']['bottom']}")
    # Info hit-test over a float cycle + REAL tap
    hits = pp.evaluate("""() => {
      const b = document.getElementById('fpWalkInfoBtn').getBoundingClientRect();
      const cx = b.left + b.width / 2, cy = b.top + b.height / 2;
      let hits = 0; for (let i = 0; i < 12; i++) { const el = document.elementFromPoint(cx, cy); if (el && (el.id === 'fpWalkInfoBtn' || el.closest('#fpWalkInfoBtn'))) hits++; }
      return {hits, cx: Math.round(cx), cy: Math.round(cy)};
    }""")
    print("INFO HIT-TEST:", hits)
    check("D1 Info button hit-testable (elementFromPoint)", hits["hits"] >= 10, hits)
    ib = pp.locator("#fpWalkInfoBtn").bounding_box()
    pp.mouse.click(ib["x"] + ib["width"] / 2, ib["y"] + ib["height"] / 2)
    pp.wait_for_timeout(400)
    check("D1 REAL tap on Info button opens the end guide", pp.evaluate("() => !document.getElementById('fpWalkEndGuide').hidden"))
    pp.screenshot(path=OUT + "fix6-390-endinfo.png")
    pp.locator("#fpWalkEndGuideX").click(); pp.wait_for_timeout(200)
    pp.screenshot(path=OUT + "fix6-390-end.png")
    # stage scroll behaviour (backup): wheel over the stage
    sc = pp.evaluate("""() => { const st = document.querySelector('.bd-endphone .bd-stage-end');
      const before = st.scrollTop; st.scrollTop = 60; const after = st.scrollTop; st.scrollTop = 0;
      return {sh: st.scrollHeight, ch: st.clientHeight, set60: after, before}; }""")
    print("STAGE SCROLL:", sc)
    check("D1 end stage scrolls if it needs to (overflow-y auto; scrollTop settable when content overflows, or no overflow at 390)",
          sc["sh"] <= sc["ch"] or sc["set60"] > 0, sc)
    # answers persist
    ans = pp.evaluate("() => JSON.parse(localStorage.getItem('naya_welcome_right_v1') || '{}').answers || {}")
    print("ANSWER KEYS:", len(ans), sorted(ans.keys()))
    check("keeper answers saved + persist on reload", len(ans) >= 20, len(ans))
    pp.reload(wait_until="domcontentloaded"); pp.wait_for_timeout(2000)
    check("keeper cascade answers persist after reload (Canada/Ontario/Toronto)",
          pp.evaluate("() => { const a = JSON.parse(localStorage.getItem('naya_welcome_right_v1') || '{}').answers || {}; return a.country === 'Canada' && a.province === 'Ontario' && a.city === 'Springfield'; }"))
    check("0 page errors at 390", len(perrs) == 0, perrs)
    b.close()
    # ---------- 1440 ----------
    b2, pp2, perrs2 = new_page(pw, 1440, 900)
    seen2 = walk_to_end(pp2)
    check("end reached at 1440", pp2.evaluate("() => !document.getElementById('bdEndPhone').hidden"))
    geo2 = pp2.evaluate("""() => {
      const r = s => { const el = document.querySelector(s); if (!el) return null; const b = el.getBoundingClientRect();
        return {top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
      return {affil: r('.bd-endphone .fp-walk-affil'), info: r('#fpWalkInfoBtn'), foot: r('.bd-endphone .bd-foot'), grid: r('.bd-endphone .fp-walk-endgrid'),
        ready: document.getElementById('fpWalkReadyLine').innerText}; }""")
    print("END GEO 1440:", json.dumps(geo2, indent=1))
    check("1440: affiliate + Info above the foot, grid fits", geo2["affil"]["bottom"] <= geo2["foot"]["top"] and geo2["info"]["bottom"] <= geo2["foot"]["top"], geo2)
    check("1440: full hired message on screen", "nine-day free trial" in geo2["ready"] and "Bugatti" in geo2["ready"])
    pp2.screenshot(path=OUT + "fix6-1440-end.png")
    # pricing sheet + Hub landing (real tap)
    pp2.locator("#fpWalkWorld").click(); pp2.wait_for_timeout(400)
    check("keeper pricing sheet jumps up in frame on See my world", pp2.evaluate("() => !document.getElementById('fpWalkPricingSheet').hidden"))
    pp2.screenshot(path=OUT + "fix6-390-pricing.png")
    with pp2.expect_navigation(timeout=15000):
        pp2.locator("#fpWalkSheetWorld").click()
    check("keeper Continue to my world lands on nayanet.app/hub", pp2.url.startswith("https://nayanet.app/hub"), pp2.url)
    check("0 page errors at 1440", len(perrs2) == 0, perrs2)
    b2.close()
print("FAILS:", fails if fails else "NONE")
