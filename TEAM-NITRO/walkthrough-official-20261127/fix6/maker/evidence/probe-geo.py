# FIX6 geometry probe — walk to the end fast, dump end-screen geometry at 390.
import json
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix6/maker/evidence/"
with sync_playwright() as pw:
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    ctx = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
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
    def key():
        return pp.evaluate("() => (document.querySelector('#bdSingle .bd-phone')||{}).getAttribute('data-key')")
    def ball_click():
        box = pp.locator("#bdSingle .bd-ball").bounding_box()
        pp.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    pics = {"connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","values_stand"}
    for i in range(40):
        k = key()
        if k is None:
            break
        if pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"):
            break
        ball_click(); pp.wait_for_timeout(250)
        if k in pics:
            # second tap: in input phase now, advances
            ball_click(); pp.wait_for_timeout(250)
        if pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"):
            break
    print("end visible:", pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"))
    print("page errors:", perrs)
    geo = pp.evaluate("""() => {
      const r = s => { const el = document.querySelector(s); if (!el) return null;
        const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
        return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), h: Math.round(b.height), w: Math.round(b.width), sh: el.scrollHeight, ch: el.clientHeight, st: el.scrollTop, ov: cs.overflowY, disp: cs.display}; };
      const out = {};
      ['.bd-phone', '.bd-inner', '.bd-stage-end', '#fpWalkEnd', '#fpWalkQ', '#fpWalkReadyLine', '#fpWalkLinkRow', '.fp-walk-endgrid', '#fpWalkWorld', '#fpWalkPricing', '#fpWalkHub', '#fpWalkDash', '.fp-walk-affil', '#fpWalkInfoBtn', '.bd-foot', '#fpWalkEnter', '.bd-walkhead', '.bd-statusbar'].forEach(s => out[s] = r(s));
      // children of #fpWalkEnd in order
      out.endChildren = [...document.querySelector('#fpWalkEnd').children].map(el => { const b = el.getBoundingClientRect(); return {tag: el.tagName, cls: el.className, id: el.id, top: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height)}; });
      out.vp = {w: innerWidth, h: innerHeight};
      return out;
    }""")
    print(json.dumps(geo, indent=1))
    pp.screenshot(path=OUT + "fix6-geo-end390.png")
    b.close()
print("DONE")
