#!/usr/bin/env python3
"""FIX19-T3 fast geometry probe on FIX18T3 entrance (no long settle).
Measures every stack rect + computed margins + elementFromPoint grid over
the Enter button, to size the FIX19 nudge from numbers, not eyeballing."""
import json, time
from playwright.sync_api import sync_playwright

URL = "https://official-walkthrough-fix18t3.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/t3-fix18-goback/evidence-chk"
LOG = OUT + "/fix19-geo18t3-log.json"

log = {"url": URL, "events": [], "errors": []}
def ev(name, **kw):
    d = {"ev": name, "t": round(time.time(), 1), **kw}
    log["events"].append(d); print(json.dumps(d), flush=True)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--no-sandbox", "--disable-gpu"])
    ctx = br.new_context(viewport={"width": 390, "height": 844},
                         device_scale_factor=2, is_mobile=True, has_touch=True,
                         proxy={"server": "http://127.0.0.1:18080"})
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: (log["errors"].append(str(e)), print("PAGEERROR", e, flush=True)))
    t0 = time.time()
    pg.goto(URL, wait_until="domcontentloaded", timeout=180000)
    ev("domcontentloaded", secs=round(time.time() - t0, 1))
    for _ in range(75):
        try: st = pg.evaluate("document.readyState")
        except Exception as e: ev("poll_error", err=str(e)[:150]); break
        if st == "complete": break
        time.sleep(2)
    time.sleep(5)
    m = pg.evaluate("""() => {
      const r = s => { const el = document.querySelector(s); if (!el) return null;
        const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
        return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), w: Math.round(b.width), h: Math.round(b.height),
          mt: cs.marginTop, mb: cs.marginBottom, pt: cs.paddingTop, fs: cs.fontSize, lh: cs.lineHeight}; };
      const btn = document.querySelector('#entryForm .enter');
      const br = btn ? btn.getBoundingClientRect() : null;
      const grid = [];
      if (br) {
        const xs = [br.left + 4, br.left + br.width / 2, br.right - 4];
        const ys = [br.top + 4, br.top + br.height / 2, br.bottom - 4];
        for (const y of ys) for (const x of xs) {
          const el = document.elementFromPoint(x, y);
          grid.push({x: Math.round(x), y: Math.round(y),
            top: el ? (el.tagName + '.' + String(el.className && el.className.baseVal === undefined ? el.className : '').split(' ')[0]) : null});
        }
      }
      // circle chord: core centre/radius, chord half-width at a given y
      const core = document.querySelector('.portal .core');
      const cb = core.getBoundingClientRect();
      const cx = (cb.left + cb.right) / 2, cy = (cb.top + cb.bottom) / 2, rad = cb.width / 2;
      const chord = y => { const dy = Math.abs(y - cy); return dy >= rad ? 0 : Math.round(Math.sqrt(rad * rad - dy * dy)); };
      return {core: r('.portal .core'), content: r('.portal .core .content'),
        presence: r('.presence'), n: r('.fp-main-n'), input: r('#userName'),
        enter: r('#entryForm .enter'), form: r('#entryForm'),
        grid, chordAtEnterTop: br ? chord(br.top) : null,
        chordAtEnterMid: br ? chord(br.top + br.height / 2) : null,
        chordAtEnterBottom: br ? chord(br.bottom) : null,
        chordAtEnterTextC: br ? chord(br.top + br.height / 2) : null,
        circle: {cx: Math.round(cx), cy: Math.round(cy), r: Math.round(rad)}};
    }""")
    ev("geometry", **m)
    pg.screenshot(path=OUT + "/fix19-geo18t3-390.png", full_page=False)
    br.close()
json.dump(log, open(LOG, "w"), indent=1)
print("WROTE", LOG, flush=True)
