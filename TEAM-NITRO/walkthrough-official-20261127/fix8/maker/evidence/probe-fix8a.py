# FIX8 maker probe — R1/R2/R3 + keepers, on the DEPLOYED staged bytes.
# Chromium via the localhost forwarder (127.0.0.1:18080). Own script, own taps.
import json, sys
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/evidence/"
D7 = "I am Naya. I am intelligence. Therefore I think before I act and I choose to do the best for you, in every action that I take."
results = []
def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""), flush=True)

def key(pp):
    return pp.evaluate("() => { const el = document.querySelector('#bdSingle .bd-phone'); return el ? el.getAttribute('data-key') : null; }")
def end_visible(pp):
    return pp.evaluate("() => { const e=document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }")
def ball(pp):
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    if not box: return False
    pp.mouse.click(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
    return True
def wait_key_change(pp, k0, timeout_ms=9000):
    for _ in range(int(timeout_ms/250)):
        if end_visible(pp) or key(pp) != k0: return True
        pp.wait_for_timeout(250)
    return False
def advance(pp):
    """One ball tap, then wait for step change or end. Returns new key or 'END'."""
    k0 = key(pp)
    if not ball(pp): return key(pp)
    pp.wait_for_timeout(600)
    if wait_key_change(pp, k0): return 'END' if end_visible(pp) else key(pp)
    # second tap (pic phase -> input phase -> advance needs two taps sometimes)
    if not ball(pp): return key(pp)
    pp.wait_for_timeout(600)
    wait_key_change(pp, k0)
    return 'END' if end_visible(pp) else key(pp)
def wait_reveal(pp, timeout_ms=6000):
    for _ in range(int(timeout_ms/250)):
        if pp.evaluate("() => !!document.querySelector('#bdSingle .bd-phone.bd-revealed')"): return True
        pp.wait_for_timeout(250)
    return False
def reveal_geo(pp):
    return pp.evaluate("""() => {
      const r = el => { if(!el) return null; const b=el.getBoundingClientRect();
        return {top:Math.round(b.top), bottom:Math.round(b.bottom), h:Math.round(b.height)}; };
      const card=document.querySelector('#bdSingle .bd-reveal-card');
      const q=document.querySelector('#bdSingle .bd-reveal-q');
      const ex=document.querySelector('#bdSingle .bd-reveal-ex');
      const kicker=document.querySelector('#bdSingle .bd-reveal-kicker');
      const note=document.querySelector('#bdSingle .bd-reveal-note');
      const cs = card?getComputedStyle(card):null;
      return {card:r(card), q:r(q), ex:r(ex), kicker:r(kicker), note:r(note),
        scrollTop: card?card.scrollTop:null, scrollH: card?card.scrollHeight:null,
        clientH: card?card.clientHeight:null,
        display: cs?cs.display:null, justify: cs?cs.justifyContent:null,
        qText: q?q.innerText:'', exText: ex?ex.innerText:''}; }""")
def guide_text(pp):
    pp.locator("#bdSingle .bd-info-btn").click(); pp.wait_for_timeout(600)
    t = pp.evaluate("() => { const g=document.querySelector('#bdSingle .bd-guide-card'); return g?g.innerText:''; }")
    pp.locator("#bdSingle .bd-guide-x").click(); pp.wait_for_timeout(400)
    return t

with sync_playwright() as pw:
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    errs = []; failed_urls = []
    ctx = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
    pp = ctx.new_page()
    pp.on("pageerror", lambda e: errs.append(str(e)))
    pp.on("response", lambda r: failed_urls.append((r.status, r.url)) if r.status >= 400 else None)

    # ---- D2: portal -> cert -> walk by real taps (fresh test alias fix8probe2) ----
    pp.goto(BASE + "/", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_timeout(1500)
    pp.screenshot(path=OUT+"fix8-390-portal.png")
    pp.locator("#fpWalkEnter, #entryName").first  # warm
    # type name on portal entry
    name_input = pp.locator("input[name='name'], #entryName, input[placeholder*='name' i]").first
    try:
        name_input.fill("Shawn")
    except Exception as e:
        print("name fill issue:", e, flush=True)
    pp.wait_for_timeout(500)
    pp.screenshot(path=OUT+"fix8-390-portal-nametyped.png")
    # submit the portal form (Enter key or submit button)
    pp.keyboard.press("Enter")
    pp.wait_for_timeout(2500)
    url1 = pp.url
    check("D2 portal -> same-host cert", url1.startswith(BASE + "/identity.html"), url1)
    pp.screenshot(path=OUT+"fix8-390-cert.png")
    # claim fresh test alias fix8probe2 on the cert
    alias_input = pp.locator("input[name='alias'], #aliasInput, input[placeholder*='alias' i]").first
    try:
        alias_input.fill("fix8probe2")
        pp.wait_for_timeout(400)
    except Exception as e:
        print("alias fill issue:", e, flush=True)
    # click ENTER on the cert
    entered = False
    for sel in ["#fpWalkEnter", "button:has-text('ENTER')", "button:has-text('Enter')"]:
        try:
            pp.locator(sel).first.click(timeout=3000); entered = True; break
        except Exception:
            pass
    pp.wait_for_timeout(3000)
    url2 = pp.url
    check("D2 cert Enter -> same-host walk", "/?walk=1" in url2 and url2.startswith(BASE), url2)
    try:
        pp.wait_for_selector("#bdSingle .bd-phone[data-key]", timeout=15000)
    except Exception as e:
        print("walk phone never built:", e, flush=True)
    pp.wait_for_timeout(1000)
    check("D2 walk step 1 is live", key(pp) == "live", key(pp))
    pp.screenshot(path=OUT+"fix8-390-walk-start.png")

    # ---- Walk all 26 steps, measuring reveals at goal/promise/gift/benefit/unique/work ----
    order = []
    seen = {}
    k = key(pp)
    if k: order.append(k)
    for _ in range(80):
        if end_visible(pp): break
        k = key(pp)
        if not k:
            pp.wait_for_timeout(1500)
            k = key(pp)
            if not k: break
        if k in ("goal", "promise", "gift", "benefit", "unique", "work") and k not in seen:
            wait_reveal(pp)
            pp.wait_for_timeout(1200)  # let rise animation settle
            g = reveal_geo(pp)
            seen[k] = g
            pp.screenshot(path=OUT+f"fix8-390-reveal-{k}.png")
            # scroll card to bottom: tail must become visible inside the card
            pp.evaluate("() => { const c=document.querySelector('#bdSingle .bd-reveal-card'); if(c) c.scrollTop=c.scrollHeight; }")
            pp.wait_for_timeout(400)
            g2 = reveal_geo(pp)
            seen[k+"_bottom"] = g2
            pp.screenshot(path=OUT+f"fix8-390-reveal-{k}-bottom.png")
            pp.evaluate("() => { const c=document.querySelector('#bdSingle .bd-reveal-card'); if(c) c.scrollTop=0; }")
            pp.wait_for_timeout(300)
            if k == "goal":
                gt = guide_text(pp)
                seen["goal_guide"] = gt
                pp.screenshot(path=OUT+"fix8-390-guide-goal.png")
        nk = advance(pp)
        if nk == 'END': break
        if nk and (not order or order[-1] != nk): order.append(nk)
        if len(order) >= 26 and end_visible(pp): break
    print("ORDER:", order, flush=True)
    check("D10 26 steps in order", order == ["live","age_lang","gender","favorites","sports","skills","connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","education","experience","achievements","values_stand","usefor","nayanet1","nayanet2"], f"n={len(order)}")
    check("D10 usefor index 23", order.index("usefor") == 23 if "usefor" in order else False, order.index("usefor") if "usefor" in order else "absent")

    # ---- R1 geometry on the measured reveals ----
    for step in ("promise", "unique", "benefit"):
        g = seen.get(step)
        if not g:
            check(f"R1 {step} reveal measured", False, "never captured"); continue
        check(f"R1 {step} card block layout (no flex centring)", g["display"] in ("block",) or g["justify"] in ("normal", "flex-start", ""), f"display={g['display']} justify={g['justify']}")
        check(f"R1 {step} kicker top >= card top", g["kicker"] and g["card"] and g["kicker"]["top"] >= g["card"]["top"], f"kicker={g['kicker']} card={g['card']}")
        check(f"R1 {step} heading fully inside card at scrollTop 0", g["q"] and g["card"] and g["q"]["top"] >= g["card"]["top"] and g["q"]["bottom"] <= g["card"]["bottom"], f"q={g['q']} card={g['card']}")
        check(f"R1 {step} scrollTop 0 on reveal", g["scrollTop"] == 0, f"scrollTop={g['scrollTop']}")
        g2 = seen.get(step+"_bottom")
        if g2:
            check(f"R1 {step} tail reachable: ex bottom <= card bottom at max scroll", g2["ex"] and g2["card"] and g2["ex"]["bottom"] <= g2["card"]["bottom"] + 1, f"ex_bottom={g2['ex']['bottom']} card_bottom={g2['card']['bottom']}")
            check(f"R1 {step} last line above the Tap-the-ball note", g2["ex"] and g2["note"] and g2["ex"]["bottom"] <= g2["note"]["top"], f"ex_bottom={g2['ex']['bottom']} note_top={g2['note']['top']}")
    # R1 short texts stay clean
    for step in ("goal", "gift", "work"):
        g = seen.get(step)
        if g:
            check(f"R1 {step} short text clean (heading inside card)", g["q"] and g["card"] and g["q"]["top"] >= g["card"]["top"], f"q={g['q']} card={g['card']}")
    # R1 promise full text + benefit last line present in reveal text
    pg = seen.get("promise", {})
    check("R1 promise full example text present", "Our promise: we're building the new internet" in pg.get("exText","") and "you earn 50% of the income if you power up" in pg.get("exText",""), pg.get("exText","")[-80:])
    bg = seen.get("benefit", {})
    check("R1 benefit last line present", "That's the whole point. You win." in bg.get("exText",""), bg.get("exText","")[-60:])
    ug = seen.get("unique", {})
    check("R1 unique heading + tail present", "What makes you unique?" in ug.get("qText","") and "major parts of the internet in one" in ug.get("exText",""), ug.get("qText",""))

    # ---- R2/R3 goal both spots ----
    gg = seen.get("goal", {})
    check("R2 goal reveal: into what you're into", "people who are into what you're into" in gg.get("exText",""), "")
    check("R2 goal reveal: old phrase gone", "people who love what you love" not in gg.get("exText",""), "")
    check("R3 goal reveal: D7 line present", D7 in gg.get("exText",""), "")
    check("R3 old false line gone from goal", "I do the most intelligent thing every time, for you." not in gg.get("exText",""), "")
    gt = seen.get("goal_guide", "")
    check("R2 goal guide: into what you're into", "people who are into what you're into" in gt, "")
    check("R3 goal guide: D7 line present", D7 in gt, "")
    check("R3 goal guide: old false line gone", "I do the most intelligent thing every time, for you." not in gt, "")

    # ---- End screen (already reached?) ----
    if end_visible(pp):
        pp.wait_for_timeout(800)
        pp.screenshot(path=OUT+"fix8-390-end.png")
        e = pp.evaluate("""() => { const r = el => { if(!el) return null; const b=el.getBoundingClientRect();
            return {top:Math.round(b.top), bottom:Math.round(b.bottom)}; };
          const t=[...document.querySelectorAll('#bdEndPhone *')].find(x=>/Congratulations, you/.test(x.textContent||'') && x.children.length===0);
          const aff=[...document.querySelectorAll('#bdEndPhone *')].find(x=>/synced to your profile/.test(x.textContent||''));
          const foot=document.querySelector('#bdEndPhone .bd-foot');
          return {hired: t?r(t):null, aff: aff?r(aff):null, foot: r(foot),
            hiredText: t?t.innerText.slice(0,80):'', affText: aff?aff.innerText.slice(0,80):''}; }""")
        print("END:", json.dumps(e), flush=True)
        check("Keeper end screen hired visible above foot", e["hired"] and e["foot"] and e["hired"]["bottom"] <= e["foot"]["top"], f"hired={e['hired']} foot={e['foot']}")
        check("Keeper end screen affiliate visible above foot", e["aff"] and e["foot"] and e["aff"]["bottom"] <= e["foot"]["top"], f"aff={e['aff']} foot={e['foot']}")
    else:
        check("Keeper end screen reached", False, f"key={key(pp)} order_n={len(order)}")

    check("0 page errors at 390", len(errs) == 0, errs[:3])
    print("FAILED RESPONSES 390:", failed_urls[:10], flush=True)
    check("No video in walk DOM at 390", pp.evaluate("() => document.querySelectorAll('#bdSingle video, video').length") == 0, "")
    ctx.close()

    # ---- 1440: order + errors + end screen ----
    errs2 = []; failed2 = []
    ctx2 = b.new_context(viewport={"width": 1440, "height": 900}, ignore_https_errors=True)
    p2 = ctx2.new_page()
    p2.on("pageerror", lambda e: errs2.append(str(e)))
    p2.on("response", lambda r: failed2.append((r.status, r.url)) if r.status >= 400 else None)
    p2.add_init_script("localStorage.setItem('nayanet_smart_alias','shawn'); localStorage.setItem('nayanet_smart_name','Shawn');")
    p2.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    p2.wait_for_timeout(2000)
    order2 = []
    k = key(p2)
    if k: order2.append(k)
    for _ in range(60):
        if end_visible(p2): break
        nk = advance(p2)
        if nk == 'END': break
        if nk and (not order2 or order2[-1] != nk): order2.append(nk)
    print("ORDER1440:", order2, flush=True)
    check("1440 26 steps in order", order2 == ["live","age_lang","gender","favorites","sports","skills","connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","education","experience","achievements","values_stand","usefor","nayanet1","nayanet2"], f"n={len(order2)}")
    if end_visible(p2):
        p2.wait_for_timeout(800)
        p2.screenshot(path=OUT+"fix8-1440-end.png")
    check("0 page errors at 1440", len(errs2) == 0, errs2[:3])
    print("FAILED RESPONSES 1440:", failed2[:10], flush=True)
    check("No video in walk DOM at 1440", p2.evaluate("() => document.querySelectorAll('#bdSingle video, video').length") == 0, "")
    b.close()

print("TOTAL: %d PASS / %d FAIL" % (sum(1 for _, ok, _ in results if ok), sum(1 for _, ok, _ in results if not ok)), flush=True)
sys.exit(0 if all(ok for _, ok, _ in results) else 1)
