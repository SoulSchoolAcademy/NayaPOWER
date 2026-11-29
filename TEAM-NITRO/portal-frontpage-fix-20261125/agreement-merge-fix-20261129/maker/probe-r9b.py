"""FIX4b focused re-probe on r9 staging: 390x844 + 1440x900.
Fresh profiles, Chromium via the localhost forwarder. Proves the moved
facade: its rect == the video frame rect (play button IN the video),
LET'S GO centre is NOT covered by the facade, play tap loads the YT
iframe in-frame, cover still fits, Ns are the seal. Skips the r7/r8
baselines (unchanged, already proven in probe-r9-merge-fix.json)."""
import json
from playwright.sync_api import sync_playwright

R9 = "https://portal-frontpage-fix-20261125-r9-staging.nayapower.workers.dev/agreement"
OUT = {}
BRIDGE = ["Welcome. Let's begin with trust", "Begin the visual story", "Read the agreement"]

def probe_page(page, label):
    r = {}
    page.goto(R9, wait_until="load", timeout=120000)
    page.wait_for_timeout(4000)
    r["viewport"] = page.evaluate("() => ({w: innerWidth, h: innerHeight, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight})")
    r["fits_no_scroll"] = page.evaluate("() => document.documentElement.scrollHeight <= innerHeight")
    r["video"] = page.evaluate("""() => {
      const r = s => { const e = document.querySelector(s); if (!e) return null;
        const b = e.getBoundingClientRect(); const cs = getComputedStyle(e);
        return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
                ratio: +(b.width / b.height).toFixed(3), position: cs.position, display: cs.display,
                objectFit: cs.objectFit || null, top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
      const frame = r('#videoFrame'), poster = r('#videoPoster'), facade = r('#videoFacade');
      const disc = (() => { const e = document.querySelector('.pm-play-disc'); if (!e) return null;
        const b = e.getBoundingClientRect();
        return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
                cx: Math.round(b.x + b.width / 2), cy: Math.round(b.y + b.height / 2)}; })();
      const discInFrame = disc && frame ? (disc.x >= frame.x && disc.y >= frame.y &&
        (disc.x + disc.w) <= (frame.x + frame.w) && (disc.y + disc.h) <= (frame.y + frame.h)) : false;
      const facadeEqFrame = facade && frame ? (Math.abs(facade.x - frame.x) <= 1 && Math.abs(facade.y - frame.y) <= 1 &&
        Math.abs(facade.w - frame.w) <= 1 && Math.abs(facade.h - frame.h) <= 1) : false;
      const lg = document.getElementById('btnStart').getBoundingClientRect();
      const lgCx = Math.round(lg.x + lg.width / 2), lgCy = Math.round(lg.y + lg.height / 2);
      const elAtLg = document.elementFromPoint(lgCx, lgCy);
      return {frame, poster, facade, disc, disc_in_frame: discInFrame, facade_eq_frame: facadeEqFrame,
              poster_fills_frame: poster && frame ? (poster.w === frame.w && poster.h === frame.h) : false,
              facade_is_below_frame: facade && frame ? facade.top >= frame.bottom - 1 : null,
              lets_go_centre: {x: lgCx, y: lgCy},
              element_at_lets_go_centre: elAtLg ? (elAtLg.id || elAtLg.className || elAtLg.tagName) : null,
              facade_covers_lets_go: elAtLg ? !!elAtLg.closest('#videoFacade') : null};
    }""")
    r["ns"] = page.evaluate("""() => {
      const info = id => { const e = document.getElementById(id); if (!e) return null;
        return {alt: e.getAttribute('alt'), nw: e.naturalWidth, nh: e.naturalHeight,
                src_head: (e.currentSrc || '').slice(0, 90), transform: getComputedStyle(e).transform}; };
      return {coverN: info('coverN'), jewelN: info('jewelN'),
              jewel_ring_before_display: getComputedStyle(document.querySelector('.orb-wrap.jewel'), '::before').display,
              red_alt_present: [...document.querySelectorAll('img')].some(i => (i.getAttribute('alt') || '').includes('red N'))};
    }""")
    body = page.evaluate("() => document.body.innerText")
    r["bridge_present"] = {s: (s in body) for s in BRIDGE}
    r["lets_go"] = page.evaluate("""() => { const b = document.getElementById('btnStart'); const rr = b.getBoundingClientRect();
      return {text: b.textContent.trim(), bottom: Math.round(rr.bottom), in_viewport: rr.bottom <= innerHeight}; }""")
    r["footer"] = page.evaluate("""() => { const t = document.getElementById('legalToggle'); const b = t.getBoundingClientRect();
      return {text: t.textContent.trim(), bottom: Math.round(b.bottom), in_viewport: b.bottom <= innerHeight,
              link_count: document.getElementById('legalLinks').querySelectorAll('button').length}; }""")
    page.screenshot(path=f"evidence/probe-r9b-{label}-cover.png", full_page=False)
    page.click("#videoFacade")
    page.wait_for_timeout(4000)
    r["after_play"] = page.evaluate("""() => {
      const f = document.querySelector('#videoShell iframe');
      const frame = document.getElementById('videoFrame');
      const fb = frame.getBoundingClientRect();
      const ib = f ? f.getBoundingClientRect() : null;
      return {iframe_present: !!f, frame_playing_class: frame.classList.contains('playing'),
              facade_display: getComputedStyle(document.getElementById('videoFacade')).display,
              iframe_fills_frame: ib ? (Math.round(ib.width) === Math.round(fb.width) && Math.round(ib.height) === Math.round(fb.height)) : false,
              iframe_src_head: f ? f.src.slice(0, 90) : null,
              deck_status: document.querySelector('.deck-status') ? document.querySelector('.deck-status').textContent.trim() : null};
    }""")
    page.screenshot(path=f"evidence/probe-r9b-{label}-after-play.png", full_page=False)
    page.click("#btnStart")
    page.wait_for_timeout(2500)
    r["after_lets_go"] = {
        "active_screen": page.evaluate("() => [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id)"),
        "slide_station": page.evaluate("() => { const el = document.getElementById('slideStation'); return el ? el.textContent.trim() : null; }"),
    }
    page.screenshot(path=f"evidence/probe-r9b-{label}-after-letsgo.png", full_page=False)
    page.goto(R9, wait_until="load", timeout=120000)
    page.wait_for_timeout(3000)
    page.click("#legalToggle")
    page.wait_for_timeout(1200)
    r["after_footer_tap"] = page.evaluate("""() => { const n = document.getElementById('legalLinks');
      return {expanded: document.getElementById('legalToggle').getAttribute('aria-expanded'),
              visible_links: [...n.querySelectorAll('button')].filter(b => b.getBoundingClientRect().width > 0).map(b => b.textContent.trim())}; }""")
    page.screenshot(path=f"evidence/probe-r9b-{label}-footer-open.png", full_page=False)
    return r

with sync_playwright() as p:
    browser = p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"}, args=["--no-sandbox"])
    for label, w, h in [("phone", 390, 844), ("desk", 1440, 900)]:
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
        page = ctx.new_page()
        try:
            OUT[label] = probe_page(page, label)
            print(label, "OK")
        except Exception as e:
            OUT[label] = {"error": repr(e)}
            print(label, "ERROR", e)
        ctx.close()
    browser.close()

with open("evidence/probe-r9b-merge-fix.json", "w") as f:
    json.dump(OUT, f, indent=2)
print("WROTE evidence/probe-r9b-merge-fix.json")
