#!/usr/bin/env python3.12
"""Walk the standalone CHAPTER-PATTERN-TEMPLATE.html: stations 0..8 at 390,
screenshots of the cover (0), F1 (2) and closing (8); then the ENDING-BLOCK
page at 390 + desktop."""
import json, threading, urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright

EXE = "/home/hatch/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"
STORY = "/home/hatch/workspace/team-nitro/wisdom-story-20261207"
LANE = STORY + "/pattern-template"

SNAP = """() => {
  const vis = e => { if(!e) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const board = id => {
    const e = document.getElementById(id);
    if (!e) return {missing: true};
    const img = e.querySelector('img.ib-img-el');
    const p = e.querySelector('.ib-layer-body p');
    return { visible: vis(e), kind: img ? 'IMG' : (e.querySelector('.ib-layer') ? 'TEXT' : 'EMPTY'),
             text: p ? p.textContent.trim().slice(0, 60) : '' };
  };
  const tc = document.getElementById('slideTextCenter');
  const tcImg = tc ? tc.querySelector('img.ib-img-el') : null;
  const tcP = tc ? tc.querySelector('.ib-layer-body p') : null;
  const main = document.getElementById('slideMain');
  return { current: (typeof current !== 'undefined' ? current : null),
           station: (document.getElementById('slideStation') || {}).textContent || '',
           mainClass: main ? main.className : '',
           A: board('slideBoardsA'), B: board('slideBoardsB'),
           centre: { kind: tcImg ? 'IMG' : (tcP ? 'TEXT' : 'NONE'), text: tcP ? tcP.textContent.trim().slice(0, 60) : '' },
           announce: !!document.querySelector('.uf-announce-body') };
}"""

handler = partial(SimpleHTTPRequestHandler, directory=STORY)
srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{port}/"

res = {"stations": []}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=EXE, args=["--no-sandbox", "--disable-gpu"])
    pg = b.new_page(viewport={"width": 390, "height": 844})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.goto(base + "CHAPTER-PATTERN-TEMPLATE.html", wait_until="load", timeout=300000)
    pg.wait_for_timeout(5000)
    pg.screenshot(path=LANE + "/shot-390-template-cover.png")  # the cover screen, pre-navigation
    shots = {2: "shot-390-template-F1.png", 8: "shot-390-template-closing.png"}
    seen = {}
    last = None; stall = 0
    for step in range(16):
        s = pg.evaluate(SNAP)
        c = s["current"]
        if c is not None and c not in seen:
            seen[c] = s; res["stations"].append(s)
            if c in shots:
                pg.screenshot(path=LANE + "/" + shots[c])
        if c == last:
            stall += 1
            if stall >= 2: break
        else:
            stall = 0; last = c
        try: pg.locator("#btnForward").click(timeout=3000)
        except Exception:
            try: pg.locator("#btnForwardCover").click(timeout=3000)
            except Exception: break
        pg.wait_for_timeout(500)
    res["stationCount"] = len(seen)
    res["pageerrors"] = errs
    pg.close()
    # ending block page
    pg2 = b.new_page(viewport={"width": 390, "height": 844})
    errs2 = []
    pg2.on("pageerror", lambda e: errs2.append(str(e)[:160]))
    pg2.goto(base + "pattern-template/ENDING-BLOCK.html", wait_until="load", timeout=60000)
    pg2.wait_for_timeout(1200)
    pg2.screenshot(path=LANE + "/shot-390-ending.png", full_page=True)
    res["ending"] = pg2.evaluate("""() => Array.from(document.querySelectorAll('.ending-block')).map(e => ({
        size: e.getAttribute('data-size'), line: e.getAttribute('data-line'),
        label: e.getAttribute('data-button-label'), link: e.getAttribute('data-link'),
        w: Math.round(e.getBoundingClientRect().width) }))""")
    res["endingPageerrors"] = errs2
    pg2.close()
    pg3 = b.new_page(viewport={"width": 1440, "height": 900})
    pg3.goto(base + "pattern-template/ENDING-BLOCK.html", wait_until="load", timeout=60000)
    pg3.wait_for_timeout(1200)
    pg3.screenshot(path=LANE + "/shot-desktop-ending.png", full_page=True)
    pg3.close()
    b.close()
srv.shutdown()
print(json.dumps(res, ensure_ascii=False, indent=1))
open(LANE + "/walk-template-result.json", "w").write(json.dumps(res, ensure_ascii=False, indent=1))
