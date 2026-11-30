#!/usr/bin/env python3
"""FIX19-T3 entrance probe on FIX18T3 bytes (the corrected base).
Loads the fix18t3 staged entrance at 390x844, waits for SETTLED state
(readyState complete + 40s), measures core/Enter geometry, screenshots.
Writes evidence-chk/fix19-entrance18t3-log.json + fix19-entrance18t3-390.png.
"""
import json, sys, time
from playwright.sync_api import sync_playwright

URL = "https://official-walkthrough-fix18t3.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/t3-fix18-goback/evidence-chk"
LOG = OUT + "/fix19-entrance18t3-log.json"
SHOT = OUT + "/fix19-entrance18t3-390.png"

log = {"url": URL, "events": [], "errors": []}
def ev(name, **kw):
    d = {"ev": name, "t": round(time.time(), 1), **kw}
    log["events"].append(d)
    print(json.dumps(d), flush=True)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--no-sandbox", "--disable-gpu"])
    ctx = br.new_context(viewport={"width": 390, "height": 844},
                         device_scale_factor=2, is_mobile=True, has_touch=True,
                         proxy={"server": "http://127.0.0.1:18080"})
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: (log["errors"].append(str(e)), print("PAGEERROR", e, flush=True)))
    t0 = time.time()
    try:
        pg.goto(URL, wait_until="domcontentloaded", timeout=180000)
    except Exception as e:
        ev("goto_error", err=str(e)[:200])
        raise
    ev("domcontentloaded", secs=round(time.time() - t0, 1))
    # wait for complete, up to 150s
    complete_at = None
    for i in range(75):
        try:
            st = pg.evaluate("document.readyState")
        except Exception as e:
            ev("poll_error", err=str(e)[:200]); break
        if st == "complete":
            complete_at = round(time.time() - t0, 1); break
        time.sleep(2)
    ev("readyState", state=st if 'st' in dir() else '?', complete_at=complete_at)
    # settle 40s like the scorer's settled screenshot
    time.sleep(40)
    m = pg.evaluate("""() => {
      const core = document.querySelector('.portal .core') || document.querySelector('.core');
      const btn = document.querySelector('#entryForm .enter');
      const n = document.querySelector('.fp-main-n');
      const seam18 = !!document.querySelector('style') && document.documentElement.innerHTML.includes('FIX18 NUDGE');
      const r = el => { if (!el) return null; const b = el.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), w: Math.round(b.width), h: Math.round(b.height)}; };
      const cr = r(core), br = r(btn);
      // what sits at the Enter button's tail (right end, vertical centre)?
      let tailTop = null;
      if (br) { const x = br.right - 6, y = (br.top + br.bottom) / 2; const el = document.elementFromPoint(x, y); tailTop = el ? (el.tagName + '.' + (el.className && el.className.baseVal === undefined ? String(el.className).split(' ')[0] : '')) : null; }
      return {core: cr, enter: br, n: r(n),
        clearance: (cr && br) ? cr.bottom - br.bottom : null,
        enterText: btn ? btn.innerText : null,
        seam18inDom: document.documentElement.innerHTML.includes('FIX18 NUDGE'),
        tailTopEl: tailTop,
        readyState: document.readyState,
        hasFx18orb: !!document.querySelector('.__fx18, [class*=fx18]'),
        livingBtns: document.querySelectorAll('.enter').length};
    }""")
    ev("settled_measure", **m)
    pg.screenshot(path=SHOT, full_page=False)
    ev("screenshot", path=SHOT)
    # second confirmation shot 10s later
    time.sleep(10)
    m2 = pg.evaluate("""() => {
      const core = document.querySelector('.portal .core') || document.querySelector('.core');
      const btn = document.querySelector('#entryForm .enter');
      const r = el => { if (!el) return null; const b = el.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
      const cr = r(core), br = r(btn);
      return {core: cr, enter: br, clearance: (cr && br) ? cr.bottom - br.bottom : null, readyState: document.readyState};
    }""")
    ev("settled_measure_2", **m2)
    pg.screenshot(path=OUT + "/fix19-entrance18t3-390-b.png", full_page=False)
    br.close()

json.dump(log, open(LOG, "w"), indent=1)
print("WROTE", LOG, flush=True)
