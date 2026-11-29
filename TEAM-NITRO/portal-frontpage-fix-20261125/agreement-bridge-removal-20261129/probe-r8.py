"""Agreement bridge-removal FINAL probe on r8 staging: 390x844 + 1440x900.
Fresh profiles, Chromium via the localhost forwarder (127.0.0.1:18080).
Proves: direct video-page landing, cover+footer inside 100dvh, ticker
scrolling at rest on phone, LET'S GO tap -> slide screen, footer toggle -> 12 links."""
import json
from playwright.sync_api import sync_playwright

BASE = "https://portal-frontpage-fix-20261125-r8-staging.nayapower.workers.dev/agreement"
OUT = {}
BRIDGE = ["Welcome. Let's begin with trust", "Begin the visual story", "Read the agreement"]

def probe_page(page, label):
    r = {}
    page.goto(BASE, wait_until="load", timeout=120000)
    page.wait_for_timeout(4000)
    r["url"] = page.url
    body = page.evaluate("() => document.body.innerText.slice(0, 2000)")
    r["bridge_present"] = {s: (s in body) for s in BRIDGE}
    r["viewport"] = page.evaluate("() => ({w: innerWidth, h: innerHeight, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight})")
    r["fits_no_scroll"] = page.evaluate("() => document.documentElement.scrollHeight <= innerHeight")
    r["active_screen"] = page.evaluate("() => [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id)")
    r["cover_box"] = page.evaluate("() => { const b = document.querySelector('#screen-cover').getBoundingClientRect(); return {y: Math.round(b.y), bottom: Math.round(b.bottom), h: Math.round(b.height)}; }")
    r["footer"] = page.evaluate("""() => {
      const t = document.getElementById('legalToggle');
      const b = t.getBoundingClientRect();
      return {text: t.textContent.trim(), y: Math.round(b.y), bottom: Math.round(b.bottom),
              in_viewport: b.bottom <= innerHeight,
              links_hidden: document.getElementById('legalLinks').hidden,
              link_count: document.getElementById('legalLinks').querySelectorAll('button').length};
    }""")
    r["lets_go"] = page.evaluate("""() => {
      const b = document.getElementById('btnStart');
      if (!b) return null;
      const r = b.getBoundingClientRect();
      return {text: b.textContent.trim(), y: Math.round(r.y), bottom: Math.round(r.bottom), in_viewport: r.bottom <= innerHeight};
    }""")
    r["audio"] = page.evaluate("""() => { const a = document.querySelector('audio'); return a ? {duration: a.duration} : null; }""")
    r["ticker"] = page.evaluate("""() => {
      const tk = document.getElementById('ticker');
      const tr = document.getElementById('tickTrack');
      const cs = getComputedStyle(tr);
      const x0 = tr.getBoundingClientRect().x;
      return new Promise(res => setTimeout(() => {
        res({scroll_class: tk.classList.contains('scroll'),
             play_state: cs.animationPlayState,
             anim_name: cs.animationName,
             moved_px: Math.round(x0 - tr.getBoundingClientRect().x),
             track_w: Math.round(tr.scrollWidth), ticker_w: Math.round(tk.clientWidth)});
      }, 3000));
    }""")
    r["h_overflow"] = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth")
    page.screenshot(path=f"evidence/probe-r8-{label}-cover.png", full_page=False)
    # LET'S GO tap via the real button id
    page.click("#btnStart")
    page.wait_for_timeout(2500)
    r["after_lets_go"] = {
        "active_screen": page.evaluate("() => [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id)"),
        "slide_station": page.evaluate("() => { const el = document.getElementById('slideStation'); return el ? el.textContent.trim() : null; }"),
        "body_head": page.evaluate("() => document.body.innerText.slice(0, 400)"),
    }
    page.screenshot(path=f"evidence/probe-r8-{label}-after-letsgo.png", full_page=False)
    # footer toggle tap (fresh load back to cover)
    page.goto(BASE, wait_until="load", timeout=120000)
    page.wait_for_timeout(3000)
    page.click("#legalToggle")
    page.wait_for_timeout(1200)
    r["after_footer_tap"] = page.evaluate("""() => {
      const n = document.getElementById('legalLinks');
      return {links_hidden: n.hidden,
              expanded: document.getElementById('legalToggle').getAttribute('aria-expanded'),
              visible_links: [...n.querySelectorAll('button')].filter(b => b.getBoundingClientRect().width > 0).map(b => b.textContent.trim())};
    }""")
    page.screenshot(path=f"evidence/probe-r8-{label}-footer-open.png", full_page=False)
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

with open("evidence/probe-r8-bridge-removal.json", "w") as f:
    json.dump(OUT, f, indent=2)
print("WROTE evidence/probe-r8-bridge-removal.json")
