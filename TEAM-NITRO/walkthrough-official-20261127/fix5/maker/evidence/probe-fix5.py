# FIX5 live probe — picture-first flow, pink-out, dropdowns, splits, end
# sequence, pricing sheet, Info guide. Chromium via the localhost forwarder.
import json
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix5/maker/evidence/"
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(extra)[:240] if extra != "" else ""), flush=True)
    if not ok: fails.append(name)
    return ok
def ball_click(pp):
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    pp.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
def step_key(pp):
    return pp.evaluate("() => (document.querySelector('#bdSingle .bd-phone')||{}).getAttribute('data-key')")
def walk_text(pp):
    return pp.evaluate("() => document.getElementById('bdSingle').innerText + ' ' + document.getElementById('bdEndPhone').innerText")
with sync_playwright() as pw:
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    ctxP = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
    pp = ctxP.new_page()
    perrs, cerrs = [], []
    pp.on("pageerror", lambda e: perrs.append(str(e)))
    pp.on("console", lambda m: cerrs.append(m.text) if m.type == "error" else None)
    pp.add_init_script("""
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
      localStorage.setItem('nayanet_smart_identities', JSON.stringify([{alias:'shawn',name:'Shawn'},{alias:'friend',name:'Friend'}]));
    """)
    pp.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_timeout(2000)
    check("walk section visible", pp.evaluate("() => !document.getElementById('fpWalk').hidden"))
    check("ONE phone only, no trio", pp.evaluate("() => document.querySelectorAll('#bdSingle .bd-phone').length === 1 && !document.getElementById('bdTrio')"))
    check("step 1 is live", step_key(pp) == "live", step_key(pp))
    # --- item 1/2/3: pink out, removals, face, frame, battery ---
    t = walk_text(pp)
    check("no BLACK DIAMOND SERIES / ENTER label / YOUR WALKTHROUGH / counters / hint text",
          "BLACK DIAMOND SERIES" not in t and "ENTER" not in t and "Your walkthrough" not in t and " of 23" not in t and " of 25" not in t and "Type your answer" not in t, t[:160])
    check("her picture dead centre above the headline", pp.evaluate("() => { const f = document.querySelector('#bdSingle .bd-face'); if (!f) return false; const r = f.getBoundingClientRect(); const h = document.querySelector('#bdSingle .fp-walk-q').getBoundingClientRect(); return Math.abs((r.left + r.width / 2) - (h.left + h.width / 2)) < 4 && r.bottom <= h.top; }"))
    check("frame visible at phone width (not full-bleed)", pp.evaluate("() => { const r = document.querySelector('#bdSingle .bd-phone').getBoundingClientRect(); const cs = getComputedStyle(document.querySelector('#bdSingle .bd-phone')); return r.width < 390 && parseFloat(cs.borderRadius) > 20; }"))
    check("battery FULL green, no number", pp.evaluate("() => { const f = document.querySelector('#bdSingle .bd-batt-fill'); const cs = getComputedStyle(f); return cs.width === '100%' || parseFloat(cs.width) > 20; }") and pp.evaluate("() => !document.querySelector('#bdSingle .bd-batt-num')"))
    check("battery fill is green", pp.evaluate("() => getComputedStyle(document.querySelector('#bdSingle .bd-batt-fill')).backgroundColor === 'rgb(7, 146, 95)'"))
    check("phone is 393/852-shaped", pp.evaluate("() => { const r = document.querySelector('#bdSingle .bd-phone').getBoundingClientRect(); return Math.abs(r.width / r.height - 393 / 852) < 0.03; }"))
    check("ball carries the real marble image", pp.evaluate("() => (document.documentElement.style.getPropertyValue('--ball') || '').includes('data:image/webp;base64,')"))
    pp.screenshot(path=OUT + "fix5-390-step1.png")
    # --- item 4: cascade + lit sequence ---
    check("province hidden until country chosen", pp.evaluate("() => document.querySelector('[data-fid=\"province\"]').closest('.bd-field').classList.contains('bd-cascade-hidden')"))
    pp.select_option('[data-fid="country"]', "canada"); pp.wait_for_timeout(400)
    check("province revealed, Ontario present", pp.evaluate("() => !document.querySelector('[data-fid=\"province\"]').closest('.bd-field').classList.contains('bd-cascade-hidden') && [...document.querySelector('[data-fid=\"province\"]').options].some(o => o.value === 'ontario')"))
    pp.select_option('[data-fid="province"]', "ontario"); pp.wait_for_timeout(400)
    check("city revealed as SELECT with Toronto + many Ontario cities", pp.evaluate("() => { const c = document.querySelector('[data-fid=\"city\"]'); return c && c.tagName === 'SELECT' && [...c.options].some(o => o.value === 'toronto') && c.options.length > 10; }"))
    pp.select_option('[data-fid="city"]', "toronto"); pp.wait_for_timeout(400)
    lit = pp.evaluate("() => { const g = f => { const el = document.querySelector('[data-fid=\"' + f + '\"]'); return el ? getComputedStyle(el).borderColor : ''; }; return [g('country'), g('province'), g('city')]; }")
    check("lit sequence purple -> blue -> green", lit == ["rgb(142, 36, 170)", "rgb(15, 82, 186)", "rgb(7, 146, 95)"], lit)
    pp.screenshot(path=OUT + "fix5-390-cascade.png")
    # --- item 5: ball press (fix4 D1) ---
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pp.mouse.move(cx, cy); pp.mouse.down(); pp.wait_for_timeout(150)
    jewel_tf = pp.evaluate("() => getComputedStyle(document.querySelector('#bdSingle .bd-ball-jewel')).transform")
    pp.mouse.move(cx, cy - 200); pp.mouse.up()  # release OFF the ball: no click fires, no step advances
    check("ball jewel visibly depresses on press", jewel_tf not in ("none", "matrix(1, 0, 0, 1, 0, 0)"), jewel_tf)
    # --- walk on: age_lang ---
    ball_click(pp); pp.wait_for_timeout(600)
    check("step 2 is age_lang", step_key(pp) == "age_lang", step_key(pp))
    check("language is a dropdown with a type-in option", pp.evaluate("() => { const s = document.querySelector('[data-fid=\"language\"]'); return s && s.tagName === 'SELECT' && [...s.options].some(o => o.value === '__other'); }"))
    pp.select_option('[data-fid="age"]', "35-44"); pp.select_option('[data-fid="language"]', "english"); pp.wait_for_timeout(300)
    # --- gender: dropdowns, no (optional) ---
    ball_click(pp); pp.wait_for_timeout(600)
    check("step 3 is gender", step_key(pp) == "gender", step_key(pp))
    check("faith + ethnicity are dropdowns, no (optional) anywhere", pp.evaluate("() => { const w = document.getElementById('bdSingle').innerText; const f = document.querySelector('[data-fid=\"faith\"]'); const e = document.querySelector('[data-fid=\"ethnicity\"]'); return f && f.tagName === 'SELECT' && e && e.tagName === 'SELECT' && !w.includes('(optional)'); }"))
    pp.select_option('[data-fid="gender"]', "male"); pp.select_option('[data-fid="faith"]', "christianity"); pp.select_option('[data-fid="ethnicity"]', "mixed"); pp.wait_for_timeout(300)
    # --- favorites: brand dropdown, music multi-checks, hobby dropdown ---
    ball_click(pp); pp.wait_for_timeout(600)
    check("step 4 is favorites", step_key(pp) == "favorites", step_key(pp))
    check("music is multi-select checkboxes", pp.evaluate("() => document.querySelectorAll('[data-fid=\"music\"] input[type=checkbox]').length >= 8"))
    pp.select_option('[data-fid="brand"]', "nike")
    pp.locator('[data-fid="music"] input[value="Rock"]').check(force=True)
    pp.locator('[data-fid="music"] input[value="Jazz"]').check(force=True)
    pp.select_option('[data-fid="hobby"]', "gardening"); pp.wait_for_timeout(300)
    check("music multi-pick saved (Rock + Jazz)", pp.evaluate("() => { const S = JSON.parse(localStorage.getItem('naya_welcome_right_v1')); return (S.answers.music || []).includes('Rock') && (S.answers.music || []).includes('Jazz'); }"))
    # --- sports split ---
    ball_click(pp); pp.wait_for_timeout(600)
    check("step 5 is the sports split (sport + team, own slide)", step_key(pp) == "sports", step_key(pp))
    pp.select_option('[data-fid="sport"]', "soccer"); pp.select_option('[data-fid="team"]', "toronto-fc"); pp.wait_for_timeout(300)
    # --- skills: industry first, skills cascade ---
    ball_click(pp); pp.wait_for_timeout(600)
    check("step 6 is skills", step_key(pp) == "skills", step_key(pp))
    check("skills hidden until industry chosen", pp.evaluate("() => document.querySelector('[data-fid=\"skills\"]').closest('.bd-field').classList.contains('bd-cascade-hidden')"))
    pp.select_option('[data-fid="industry"]', "technology"); pp.wait_for_timeout(400)
    sk = pp.evaluate("() => [...document.querySelector('[data-fid=\"skills\"]').options].map(o => o.text)")
    check("skills dropdown shows ONLY technology skills", "AI" in sk and "Video editing" in sk and "Teaching" not in sk and "Baking" not in sk, sk)
    check("'or enter other skills' box at the bottom", pp.evaluate("() => { const l = [...document.querySelectorAll('#bdSingle .bd-field>label')].map(e => e.textContent); return l.includes('or enter other skills'); }"))
    pp.select_option('[data-fid="skills"]', "ai"); pp.fill('[data-fid="skillselse"]', "Prompt design"); pp.wait_for_timeout(300)
    # --- connect: picture FIRST, example, X, I guide, then enter ---
    ball_click(pp); pp.wait_for_timeout(700)
    check("step 7 is connect (own board, after skills)", step_key(pp) == "connect", step_key(pp))
    check("connect opens on the PICTURE alone (input hidden)", pp.evaluate("() => { const ph = document.querySelector('#bdSingle .bd-phone'); return ph.classList.contains('bd-phase-pic') && getComputedStyle(document.querySelector('#bdSingle .bd-input')).display === 'none' && parseFloat(getComputedStyle(document.querySelector('#bdSingle .bd-bgpic')).opacity) > 0.9; }"))
    pp.wait_for_timeout(2600)
    check("example rises over the picture after a couple of seconds", pp.evaluate("() => document.querySelector('#bdSingle .bd-phone').classList.contains('bd-revealed') && document.querySelector('#bdSingle .bd-reveal-ex').textContent.includes('People like me')"))
    pp.screenshot(path=OUT + "fix5-390-example.png")
    pp.locator("#bdSingle .bd-reveal-x").click(); pp.wait_for_timeout(400)
    check("X closes the example back to the picture", pp.evaluate("() => { const ph = document.querySelector('#bdSingle .bd-phone'); return !ph.classList.contains('bd-revealed') && ph.classList.contains('bd-phase-pic'); }"))
    pp.locator("#bdSingle .bd-info-btn").click(); pp.wait_for_timeout(400)
    check("I button opens the full-screen in-frame guide", pp.evaluate("() => { const g = document.querySelector('#bdSingle .bd-guide'); if (!g || g.hidden) return false; const r = g.getBoundingClientRect(); const p = document.querySelector('#bdSingle .bd-phone').getBoundingClientRect(); return r.top >= p.top - 2 && r.bottom <= p.bottom + 2 && g.innerText.includes('This is the easiest one:'); }"))
    check("guide shows simple steps first, then the example", pp.evaluate("() => { const g = document.querySelector('#bdSingle .bd-guide').innerText; return g.indexOf('1. Tap the ball') < g.indexOf('Our example:'); }"))
    pp.screenshot(path=OUT + "fix5-390-guide.png")
    pp.locator("#bdSingle .bd-guide-x").click(); pp.wait_for_timeout(300)
    ball_click(pp); pp.wait_for_timeout(500)
    check("ball takes you IN to enter (input phase)", pp.evaluate("() => document.querySelector('#bdSingle .bd-phone').classList.contains('bd-phase-input')"))
    check("connect fields: own words, dropdown, categories dropdown", pp.evaluate("() => { const c = document.querySelector('[data-fid=\"connect\"]'); const cat = document.querySelector('[data-fid=\"cats-pick\"]'); return !!document.querySelector('[data-fid=\"connectown\"]') && c && c.tagName === 'SELECT' && !!cat && cat.tagName === 'SELECT'; }"))
    pp.fill('[data-fid="connectown"]', "Builders in Toronto")
    pp.select_option('[data-fid="connect"]', "people-like-me")
    pp.select_option('[data-fid="cats-pick"]', "music"); pp.wait_for_timeout(400)
    check("category picked from dropdown, subs appear", pp.evaluate("() => { const chips = document.querySelectorAll('[data-fid=\"cats\"] input[data-cat]'); const subs = document.querySelectorAll('input[data-sub]'); return chips.length === 1 && subs.length === 4; }"))
    pp.locator('input[data-sub="playing"]').check(force=True); pp.wait_for_timeout(300)
    # --- motto: picture-first again, then enter ---
    ball_click(pp); pp.wait_for_timeout(400)
    check("step 8 is motto", step_key(pp) == "motto", step_key(pp))
    pp.wait_for_timeout(2600)
    check("motto example rises (own clean board)", pp.evaluate("() => document.querySelector('#bdSingle .bd-phone').classList.contains('bd-revealed')"))
    ball_click(pp); pp.wait_for_timeout(500)
    pp.fill("#bdSingle .bd-answer", "Create, learn and grow — together."); pp.wait_for_timeout(200)
    # --- walk the rest with ball taps (pic steps: tap in -> tap on) ---
    def advance_all(pp):
        for _ in range(30):
            k = step_key(pp)
            if k is None: return "end"
            ball_click(pp); pp.wait_for_timeout(450)
            k2 = step_key(pp)
            if k2 == k:
                ball_click(pp); pp.wait_for_timeout(450)
            if step_key(pp) is None: return "end"
            if step_key(pp) == "values_stand":
                pp.fill('[data-fid="values"]', "Do no harm."); pp.fill('[data-fid="stand"]', "Wisdom first."); pp.wait_for_timeout(200)
                ball_click(pp); pp.wait_for_timeout(450)
                if step_key(pp) == "values_stand":
                    ball_click(pp); pp.wait_for_timeout(450)
        return step_key(pp)
    # gift + education headlines on the way
    seen = []
    for _ in range(20):
        k = step_key(pp)
        if k is None: break
        seen.append(k)
        if k == "gift":
            check("gift headline is 'What is your gift?'", pp.evaluate("() => document.querySelector('#bdSingle .fp-walk-q').textContent.includes('What is your gift?')"))
        if k == "education":
            check("education headline is 'What is your education?'", pp.evaluate("() => document.querySelector('#bdSingle .fp-walk-q').textContent.includes('What is your education?')"))
        if k == "values_stand":
            # pic phase -> input phase: tap until the input is actually visible
            for _try in range(3):
                vis = pp.evaluate("() => { const el = document.querySelector('[data-fid=\"values\"]'); return !!el && el.offsetParent !== null; }")
                if vis: break
                ball_click(pp); pp.wait_for_timeout(500)
            check("values_stand input reached (pic -> input phase)", pp.evaluate("() => { const el = document.querySelector('[data-fid=\"values\"]'); return !!el && el.offsetParent !== null; }"))
            pp.fill('[data-fid="values"]', "Do no harm."); pp.fill('[data-fid="stand"]', "Wisdom first."); pp.wait_for_timeout(200)
            ball_click(pp); pp.wait_for_timeout(450)
        else:
            ball_click(pp); pp.wait_for_timeout(450)
            if step_key(pp) == k:
                ball_click(pp); pp.wait_for_timeout(450)
        if step_key(pp) in ("nayanet1", "nayanet2"): break
    check("walked vision..values_stand in order, no video step", "video" not in seen and seen == ["motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","education","experience","achievements","values_stand"], seen)
    check("step 24 is nayanet1", step_key(pp) == "nayanet1", step_key(pp))
    check("nayanet1: Naya Nano node, simplest words", pp.evaluate("() => document.querySelector('#bdSingle .bd-info-text').textContent.includes('Naya Nano node') && document.querySelector('#bdSingle .bd-info-text').textContent.includes(\"We don't sell your data\")"))
    ball_click(pp); pp.wait_for_timeout(600)
    check("step 25 is nayanet2", step_key(pp) == "nayanet2", step_key(pp))
    check("nayanet2: Naya IS the AI net, nine-day trial, no Neo", pp.evaluate("() => { const t = document.querySelector('#bdSingle .bd-info-text').textContent; return t.includes('Naya IS the AI net') && t.includes('nine-day free trial') && !t.includes('Neo'); }"))
    ball_click(pp)
    # --- end: complete() then the hired screen ---
    try:
        pp.wait_for_selector("#fpWalkEnd:not([hidden])", timeout=20000)
        end_ok = True
    except Exception as e:
        end_ok = False
    check("end screen reached (complete() verified)", end_ok)
    pp.wait_for_timeout(800)
    et = pp.evaluate("() => document.getElementById('fpWalkEnd').innerText")
    check("end title is 'Congratulations, you're hired'", "Congratulations, you" in et and "hired" in et, et[:120])
    check("hired message on screen: 50%, free forever", "50% of the revenue" in et and "free for everybody, forever" in et)
    check("See my world visible without scrolling (grid above the fold)", pp.evaluate("() => { const w = document.getElementById('fpWalkWorld').getBoundingClientRect(); const f = document.querySelector('#bdEndPhone .bd-foot').getBoundingClientRect(); const p = document.querySelector('#bdEndPhone .bd-phone').getBoundingClientRect(); return w.bottom <= f.top && w.top >= p.top && w.bottom <= p.bottom; }"))
    check("affiliate note on screen", "synced to your profile" in et)
    check("link + share-plus button, NO copy buttons", pp.evaluate("() => !!document.getElementById('fpWalkShare') && !document.getElementById('fpWalkCopy') && !document.getElementById('fpWalkCopyAll') && !document.getElementById('fpWalkBiz') && !document.getElementById('fpWalkSpace')"))
    check("Smart Hub UNDER Choose plan in DOM order", pp.evaluate("() => { const ids = [...document.querySelectorAll('#fpWalkEndGrid button, .fp-walk-endgrid button')].map(b => b.id); return ids.indexOf('fpWalkPricing') < ids.indexOf('fpWalkHub'); }"))
    nkeys = pp.evaluate("() => { const S = JSON.parse(localStorage.getItem('naya_welcome_right_v1')); return Object.keys(S.answers || {}).length; }")
    check("answers saved (many keys)", nkeys >= 20, nkeys)
    pp.screenshot(path=OUT + "fix5-390-end.png")
    # --- pricing sheet jumps up on See my world ---
    pp.locator("#fpWalkWorld").click(); pp.wait_for_timeout(500)
    check("pricing page jumps up IN FRAME on 'See my world'", pp.evaluate("() => { const s = document.getElementById('fpWalkPricingSheet'); if (!s || s.hidden) return false; const r = s.getBoundingClientRect(); const p = document.querySelector('#bdEndPhone .bd-phone').getBoundingClientRect(); return r.top >= p.top - 2 && r.bottom <= p.bottom + 2 && s.textContent.toLowerCase().includes('choose your plan'); }"))
    pp.screenshot(path=OUT + "fix5-390-pricing.png")
    pp.locator("#fpWalkSheetX").click(); pp.wait_for_timeout(300)
    check("pricing sheet closes with X", pp.evaluate("() => document.getElementById('fpWalkPricingSheet').hidden"))
    pp.locator("#fpWalkInfoBtn").click(); pp.wait_for_timeout(400)
    check("end Info button opens the in-frame guide", pp.evaluate("() => { const g = document.getElementById('fpWalkEndGuide'); return g && !g.hidden && g.innerText.includes('50% of the revenue'); }"))
    check("Info guide carries the full hired message (Bugatti, nine-day trial)", pp.evaluate("() => { const g = document.getElementById('fpWalkEndGuide').innerText; return g.includes('Bugatti') && g.includes('nine-day free trial'); }"))
    pp.locator("#fpWalkEndGuideX").click(); pp.wait_for_timeout(300)
    check("0 page errors at 390", len(perrs) == 0, perrs[:3])
    print("console errors at 390:", len([c for c in cerrs]), cerrs[:5])
    pp.screenshot(path=OUT + "fix5-390-end2.png")
    # --- 1440: fast-walk with the next arrow ---
    ctx2 = b.new_context(viewport={"width": 1440, "height": 900}, ignore_https_errors=True)
    p2 = ctx2.new_page()
    perrs2 = []
    p2.on("pageerror", lambda e: perrs2.append(str(e)))
    p2.add_init_script("""
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
      localStorage.setItem('nayanet_smart_identities', JSON.stringify([{alias:'shawn',name:'Shawn'},{alias:'friend',name:'Friend'}]));
    """)
    p2.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    p2.wait_for_timeout(2000)
    for _ in range(30):
        if p2.evaluate("() => !document.getElementById('fpWalkEnd').hidden"): break
        try:
            p2.locator("#bdSingle #fpWalkNext").click(timeout=2000)
        except Exception:
            break
        p2.wait_for_timeout(300)
    try:
        p2.wait_for_selector("#fpWalkEnd:not([hidden])", timeout=20000)
        end2 = True
    except Exception:
        end2 = False
    check("end reached at 1440 (arrow walk)", end2)
    check("0 page errors at 1440", len(perrs2) == 0, perrs2[:3])
    p2.screenshot(path=OUT + "fix5-1440-end.png")
    b.close()
print("FAILS:", fails)
