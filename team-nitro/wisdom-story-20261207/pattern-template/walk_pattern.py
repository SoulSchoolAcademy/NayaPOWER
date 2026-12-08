import json, re, sys, threading, urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright

S = Path.home() / "workspace/team-nitro/wisdom-story-20261207"
FILE = sys.argv[1] if len(sys.argv) > 1 else "story-of-wisdom-final-form.html"
BASE = sys.argv[2] if len(sys.argv) > 2 else None  # if set, walk this URL instead of local file
OUT = S / "pattern-template"
EXE = '/home/hatch/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell'
PORT = 8947

if not BASE:
    class H(SimpleHTTPRequestHandler):
        def translate_path(self, path): return str(S / urllib.parse.urlparse(path).path.lstrip('/'))
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = f'http://127.0.0.1:{PORT}/{FILE}'

SNAP = """() => {
  const vis = e => { if(!e) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const board = id => {
    const e = document.getElementById(id);
    if (!e) return {missing: true};
    const img = e.querySelector('img.ib-img-el');
    const p = e.querySelector('.ib-layer-body p');
    return { visible: vis(e), kind: img ? 'IMG' : (e.querySelector('.ib-layer') ? 'TEXT' : 'EMPTY'),
             imgSrc: img ? (img.getAttribute('src') || '').slice(0, 30) : null,
             text: p ? p.textContent.trim().slice(0, 70) : '' };
  };
  const tc = document.getElementById('slideTextCenter');
  const tcImg = tc ? tc.querySelector('img.ib-img-el') : null;
  const tcP = tc ? tc.querySelector('.ib-layer-body p') : null;
  const si = document.getElementById('slideImg');
  const main = document.getElementById('slideMain');
  return {
    current: (typeof current !== 'undefined' ? current : null),
    station: (document.getElementById('slideStation') || {}).textContent || '',
    mainClass: main ? main.className : '',
    A: board('slideBoardsA'), B: board('slideBoardsB'),
    centre: { hidden: tc ? tc.hidden : null, visible: vis(tc),
              kind: tcImg ? 'IMG' : (tcP ? 'TEXT' : 'NONE'),
              imgSrc: tcImg ? (tcImg.getAttribute('src') || '').slice(0, 30) : null,
              text: tcP ? tcP.textContent.trim().slice(0, 70) : '' },
    frameImg: { visible: vis(si), src: si && si.getAttribute('src') ? si.getAttribute('src').slice(0, 30) : null },
    announce: !!document.querySelector('.uf-announce-body'),
    mainText: main ? main.innerText.slice(0, 200) : ''
  };
}"""

res = {"url": BASE, "stations": []}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE, args=["--no-sandbox", "--disable-gpu"])
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE, wait_until="load", timeout=300000)
    pg.wait_for_timeout(5000)
    res["landing"] = pg.evaluate(SNAP)
    try:
        pg.locator("#btnForwardCover").click(timeout=5000); pg.wait_for_timeout(1000)
    except Exception as e:
        res["coverClick"] = f"fail:{str(e)[:100]}"
    seen = {}
    for step in range(14):
        s = pg.evaluate(SNAP)
        c = s["current"]
        if c is not None and c not in seen:
            seen[c] = s; res["stations"].append(s)
        if c is not None and c >= 10: break
        try:
            pg.locator("#btnForward").click(timeout=3000)
        except Exception:
            break
        pg.wait_for_timeout(450)
    res["pageerrors"] = errs
    # screenshots of the pattern frames
    pg2 = ctx.new_page()
    pg2.goto(BASE, wait_until="load", timeout=300000); pg2.wait_for_timeout(4000)
    try: pg2.locator("#btnForwardCover").click(timeout=5000); pg2.wait_for_timeout(800)
    except Exception: pass
    targets = {2: "shot-390-F1.png", 3: "shot-390-F2.png", 4: "shot-390-F3.png", 8: "shot-390-closing.png"}
    for step in range(10):
        c = pg2.evaluate("() => (typeof current !== 'undefined' ? current : null)")
        if c in targets:
            pg2.screenshot(path=str(OUT / targets[c]))
        if c is not None and c >= 8: break
        try: pg2.locator("#btnForward").click(timeout=3000)
        except Exception: break
        pg2.wait_for_timeout(450)
    ctx.close()
    # desktop geometry at F1 (current=2): A board vs centre art widths
    ctx2 = b.new_context(viewport={"width": 1440, "height": 900})
    pgd = ctx2.new_page()
    derrs = []
    pgd.on("pageerror", lambda e: derrs.append(str(e)[:160]))
    pgd.goto(BASE, wait_until="load", timeout=300000); pgd.wait_for_timeout(4000)
    try: pgd.locator("#btnForwardCover").click(timeout=5000); pgd.wait_for_timeout(800)
    except Exception: pass
    for step in range(4):
        c = pgd.evaluate("() => (typeof current !== 'undefined' ? current : null)")
        if c == 2: break
        try: pgd.locator("#btnForward").click(timeout=3000)
        except Exception: break
        pgd.wait_for_timeout(450)
    res["desktopF1"] = pgd.evaluate("""() => {
      const r = id => { const e = document.getElementById(id); if (!e) return null; const b = e.getBoundingClientRect(); return {w: Math.round(b.width), display: getComputedStyle(e).display}; };
      const art = document.querySelector('#slideMain .pm-art');
      return { current: (typeof current !== 'undefined' ? current : null),
               A: r('slideBoardsA'), B: r('slideBoardsB'),
               artW: art ? Math.round(art.getBoundingClientRect().width) : null,
               mainClass: document.getElementById('slideMain').className };
    }""")
    res["desktopPageerrors"] = derrs
    ctx2.close(); b.close()

annot = re.compile(r'\(\d+ words? / \d+ characters?\)')
res["annotStations"] = [s["current"] for s in res["stations"] if annot.search(s.get("mainText") or "")]
print(json.dumps(res, ensure_ascii=False, indent=1)[:9000])
(OUT / "walk-result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
