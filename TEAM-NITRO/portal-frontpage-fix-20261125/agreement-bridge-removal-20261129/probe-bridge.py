"""Agreement bridge-removal probe: staged r7 /agreement at 390x844 + 1440x900.
Fresh profiles, Chromium via the localhost forwarder (127.0.0.1:18080).
Measures first-screen content, fit, LET'S GO tap, footer toggle tap."""
import json, sys
from playwright.sync_api import sync_playwright

BASE = "https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev/agreement"
OUT = {}
BRIDGE = ["Welcome. Let's begin with trust", "Begin the visual story",
          "Read the agreement", "The Collective Agreement", "circular NAYA"]
VIDEO = ["PROMAX PLAYER", "NAYA", "WELCOME", "Watch Naya", "Let's Go",
         "the actual recording"]

def probe_page(page, label):
    r = {}
    page.goto(BASE, wait_until="load", timeout=120000)
    page.wait_for_timeout(4000)
    r["url"] = page.url
    r["title"] = page.title()
    body = page.evaluate("() => document.body.innerText.slice(0, 4000)")
    r["body_text_head"] = body
    r["bridge_strings_present"] = {s: (s in body) for s in BRIDGE}
    r["video_strings_present"] = {s: (s in body) for s in VIDEO}
    r["viewport"] = page.evaluate("() => ({w: innerWidth, h: innerHeight, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, cw: document.documentElement.clientWidth, ch: document.documentElement.clientHeight})")
    r["active_screen"] = page.evaluate("() => [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id)")
    r["screens"] = page.evaluate("() => [...document.querySelectorAll('.screen')].map(s => ({id: s.id, active: s.classList.contains('active'), vis: getComputedStyle(s).display}))")
    def box(sel):
        return page.evaluate("""(sel) => {
          const el = document.querySelector(sel);
          if (!el) return null;
          const b = el.getBoundingClientRect();
          const cs = getComputedStyle(el);
          return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
                  bottom: Math.round(b.bottom), right: Math.round(b.right),
                  visible: cs.visibility !== 'hidden' && cs.display !== 'none' && b.width > 0};
        }""", sel)
    r["boxes"] = {
        "cover": box("#screen-cover"), "deck": box("#deck"),
        "facade": box(".pm-facade"), "audio_panel": box(".pm-audio, .pm-side, .audio-panel"),
        "lets_go": box("#deck [data-go], .pm-go, button"),
    }
    # find LET'S GO button precisely by text
    r["lets_go_btn"] = page.evaluate("""() => {
      const b = [...document.querySelectorAll('button')].find(x => /let.?s go/i.test(x.textContent));
      if (!b) return null;
      const r = b.getBoundingClientRect();
      return {text: b.textContent.trim(), x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom), visible: r.width>0 && getComputedStyle(b).display!=='none'};
    }""")
    r["audio"] = page.evaluate("""() => {
      const a = document.querySelector('audio');
      if (!a) return {present: false};
      return {present: true, duration: a.duration, currentTime: a.currentTime, src_len: (a.currentSrc||'').length, paused: a.paused};
    }""")
    r["time_labels"] = page.evaluate("""() => {
      const els = [...document.querySelectorAll('.pm-time, .pm-cur, .pm-dur, [class*=time]')].map(e => e.textContent.trim());
      return els;
    }""")
    r["footer"] = page.evaluate("""() => {
      const t = document.getElementById('legalToggle');
      const n = document.getElementById('legalLinks');
      if (!t || !n) return {present: false};
      const tb = t.getBoundingClientRect();
      return {present: true, toggle_text: t.textContent.trim(),
              toggle_box: {x: Math.round(tb.x), y: Math.round(tb.y), w: Math.round(tb.width), h: Math.round(tb.height), bottom: Math.round(tb.bottom)},
              links_hidden: n.hidden, link_count: n.querySelectorAll('button').length,
              link_names: [...n.querySelectorAll('button')].map(b => b.textContent.trim())};
    }""")
    r["h_overflow"] = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth")
    page.screenshot(path=f"evidence/probe-{label}-cover.png", full_page=False)
    # tap LET'S GO
    go = page.query_selector("button:has-text(\"Let's Go\")")
    if go:
        go.click()
        page.wait_for_timeout(2500)
        r["after_lets_go"] = {
            "active_screen": page.evaluate("() => [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id)"),
            "body_head": page.evaluate("() => document.body.innerText.slice(0, 600)"),
            "viewport": page.evaluate("() => ({w: innerWidth, h: innerHeight, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight})"),
        }
        page.screenshot(path=f"evidence/probe-{label}-after-letsgo.png", full_page=False)
    else:
        r["after_lets_go"] = {"error": "no Let's Go button found"}
    # back to cover, tap footer toggle
    page.goto(BASE, wait_until="load", timeout=120000)
    page.wait_for_timeout(3000)
    tog = page.query_selector("#legalToggle")
    if tog:
        tog.click()
        page.wait_for_timeout(1200)
        r["after_footer_tap"] = page.evaluate("""() => {
          const n = document.getElementById('legalLinks');
          const t = document.getElementById('legalToggle');
          return {links_hidden: n.hidden, expanded: t.getAttribute('aria-expanded'),
                  visible_links: [...n.querySelectorAll('button')].filter(b => b.getBoundingClientRect().width > 0).map(b => b.textContent.trim()),
                  bar_bottom: Math.round(document.getElementById('legalBar').getBoundingClientRect().bottom)};
        }""")
        page.screenshot(path=f"evidence/probe-{label}-footer-open.png", full_page=False)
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

with open("evidence/probe-bridge-removal.json", "w") as f:
    json.dump(OUT, f, indent=2)
print("WROTE evidence/probe-bridge-removal.json")
