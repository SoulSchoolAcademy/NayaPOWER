# FIX7 focused D3 re-probe — corrects two probe-expectation errors in probe-fix7.py:
# (1) the "0 check pills at rest" check counted .bd-check rows inside the CLOSED
#     (hidden) panel; the page shows zero buttons at rest. Count VISIBLE rows.
# (2) filter "ro" matches BOTH Rock and Electronic (substring) — the page is
#     right; expect ["Rock", "Electronic"], and "rock" -> ["Rock"].
import json
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix7/maker/evidence/"
fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(extra)[:200] if extra != "" else ""), flush=True)
    if not ok: fails.append(name)
    return ok
def key(pp):
    return pp.evaluate("() => { const el = document.querySelector('#bdSingle .bd-phone'); return el ? el.getAttribute('data-key') : null; }")
def ball_click(pp):
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    pp.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)

with sync_playwright() as pw:
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    ctx = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
    pp = ctx.new_page()
    perrs = []
    pp.on("pageerror", lambda e: perrs.append(str(e)))
    pp.add_init_script("""
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
    """)
    pp.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_timeout(2000)
    for _ in range(6):
        k = key(pp)
        if k == "favorites": break
        ball_click(pp); pp.wait_for_timeout(500)
        for _ in range(10):
            if key(pp) != k: break
            pp.wait_for_timeout(250)
    check("reached favorites", key(pp) == "favorites", key(pp))
    rest = pp.evaluate("""() => {
      const panel = document.querySelector('#bdSingle .bd-multisel-panel');
      const vis = [...document.querySelectorAll('#bdSingle [data-mslist] .bd-check')].filter(r => r.offsetParent !== null).length;
      return {panelHidden: panel.hidden, visibleChecks: vis}; }""")
    print("AT REST:", rest)
    check("D3 no buttons visible at rest (panel closed, 0 visible check pills)", rest["panelHidden"] and rest["visibleChecks"] == 0, rest)
    pp.locator("#bdSingle [data-msbox='music']").click(); pp.wait_for_timeout(400)
    check("D3 music dropdown opens", pp.evaluate("() => !document.querySelector('#bdSingle .bd-multisel-panel').hidden"))
    pp.fill("#bdSingle [data-msf='music']", "ro"); pp.wait_for_timeout(300)
    vis = pp.evaluate("() => [...document.querySelectorAll('#bdSingle [data-mslist] .bd-check')].filter(r => r.style.display !== 'none').map(r => r.innerText)")
    print("filter 'ro' shows:", vis)
    check("D3 filter 'ro' matches Rock + Electronic (substring)", vis == ["Rock", "Electronic"], vis)
    pp.fill("#bdSingle [data-msf='music']", "rock"); pp.wait_for_timeout(300)
    vis2 = pp.evaluate("() => [...document.querySelectorAll('#bdSingle [data-mslist] .bd-check')].filter(r => r.style.display !== 'none').map(r => r.innerText)")
    check("D3 filter 'rock' narrows to Rock alone", vis2 == ["Rock"], vis2)
    pp.fill("#bdSingle [data-msf='music']", ""); pp.wait_for_timeout(200)
    pp.locator("#bdSingle [data-mslist] .bd-check", has_text="Rock").click(); pp.wait_for_timeout(300)
    pp.locator("#bdSingle [data-mslist] .bd-check", has_text="Jazz").click(); pp.wait_for_timeout(400)
    summ = pp.evaluate("() => document.querySelector('#bdSingle [data-msbox]').innerText")
    check("D3 multi-select Rock + Jazz, summary shows both", summ == "Rock, Jazz", summ)
    arts = pp.evaluate("""() => {
      const w = [...document.querySelectorAll('#bdSingle .bd-field')].find(x => (x.querySelector('label')||{}).innerText === 'Example artists');
      const sel = w.querySelector('select');
      return {hidden: w.classList.contains('bd-cascade-hidden'), opts: [...sel.options].map(o => o.text)}; }""")
    print("ARTISTS:", json.dumps(arts))
    check("D3 Example artists dropdown appears with Queen + Miles Davis", arts["hidden"] == False and "Queen" in arts["opts"] and "Miles Davis" in arts["opts"], arts)
    pp.select_option("#bdSingle [data-fid='artists']", "queen"); pp.wait_for_timeout(300)
    check("D3 artist selectable", pp.evaluate("() => document.querySelector('#bdSingle [data-fid=\"artists\"]').value === 'queen'"))
    pp.screenshot(path=OUT + "fix7-390-favorites-reprobe.png")
    check("0 page errors (D3 re-probe)", len(perrs) == 0, perrs)
    b.close()
print("FAILS:", fails if fails else "NONE")
