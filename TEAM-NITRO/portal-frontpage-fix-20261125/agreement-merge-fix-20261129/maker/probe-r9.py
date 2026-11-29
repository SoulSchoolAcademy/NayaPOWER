"""Agreement MERGE-FIX (FIX4) probe on r9 staging: 390x844 + 1440x900.
Fresh profiles, Chromium via the localhost forwarder (127.0.0.1:18080).
Proves: video restored (frame 16/9, poster cover full-width, facade
overlay IN the video, no below-video button, play tap loads the YT
iframe in-frame), both red Ns gone / official N present, bridge gone,
cover fits, LET'S GO -> THE OLD WAY, footer 1 -> 12. Also measures the
r7 + r8 frame geometry as the baseline that proves FIX3 did not squish
the video (the squish predates r8: 6e/6f/FIX2 overrides)."""
import json
from playwright.sync_api import sync_playwright

R9 = "https://portal-frontpage-fix-20261125-r9-staging.nayapower.workers.dev/agreement"
R8 = "https://portal-frontpage-fix-20261125-r8-staging.nayapower.workers.dev/agreement"
R7 = "https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev/agreement"
OUT = {}
BRIDGE = ["Welcome. Let's begin with trust", "Begin the visual story", "Read the agreement"]
SEAL_B64_HEAD = "iVBORw0KGgoAAAANSUhEUgAAAFwAAABcCAYAAADj79JYAAAABGdBTUEAALGPC/xhBQAAAAFzUkdCAK7OHOkAAAAgY0h"

def geo(page, url):
    page.goto(url, wait_until="load", timeout=120000)
    page.wait_for_timeout(4000)
    return page.evaluate("""() => {
      const r = s => { const e = document.querySelector(s); if (!e) return null;
        const b = e.getBoundingClientRect(); const cs = getComputedStyle(e);
        return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
                ratio: +(b.width / b.height).toFixed(3), position: cs.position, display: cs.display,
                objectFit: cs.objectFit || null}; };
      return {viewport: {w: innerWidth, h: innerHeight, sh: document.documentElement.scrollHeight, sw: document.documentElement.scrollWidth},
        frame: r('#videoFrame'), poster: r('#videoPoster'), facade: r('#videoFacade'),
        art: r('.pm-art'), side: r('.pm-side')};
    }""")

def probe_page(page, label):
    r = {}
    page.goto(R9, wait_until="load", timeout=120000)
    page.wait_for_timeout(4000)
    r["url"] = page.url
    body = page.evaluate("() => document.body.innerText")
    r["bridge_present"] = {s: (s in body) for s in BRIDGE}
    full_html = page.evaluate("() => document.documentElement.outerHTML")
    r["bridge_in_full_html"] = {s: (s in full_html) for s in BRIDGE}
    r["viewport"] = page.evaluate("() => ({w: innerWidth, h: innerHeight, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight})")
    r["fits_no_scroll"] = page.evaluate("() => document.documentElement.scrollHeight <= innerHeight")
    r["h_overflow"] = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth")
    r["active_screen"] = page.evaluate("() => [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id)")
    r["video"] = page.evaluate("""() => {
      const r = s => { const e = document.querySelector(s); if (!e) return null;
        const b = e.getBoundingClientRect(); const cs = getComputedStyle(e);
        return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
                ratio: +(b.width / b.height).toFixed(3), position: cs.position, display: cs.display,
                objectFit: cs.objectFit || null, top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
      const frame = r('#videoFrame'), poster = r('#videoPoster'), facade = r('#videoFacade');
      const inside = facade && frame ? (facade.top >= frame.top - 1 && facade.bottom <= frame.bottom + 1 && facade.x >= frame.x - 1 && (facade.x + facade.w) <= (frame.x + frame.w) + 1) : false;
      const posterFills = poster && frame ? (poster.w === frame.w && poster.h === frame.h) : false;
      return {frame, poster, facade, facade_inside_frame: inside, poster_fills_frame: posterFills,
              facade_is_below_frame: facade && frame ? facade.top >= frame.bottom - 1 : null};
    }""")
    r["ns"] = page.evaluate("""() => {
      const info = id => { const e = document.getElementById(id); if (!e) return null;
        const cs = getComputedStyle(e);
        return {alt: e.getAttribute('alt'), nw: e.naturalWidth, nh: e.naturalHeight,
                src_is_seal: e.currentSrc.indexOf('iVBORw0KGgoAAAANSUhEUgAAAFwAAABcCAYAAADj79JYAAAABGdBTUEAALGPC/xhBQAAAAFzUkdCAK7OHOkAAAAgY0h') !== -1,
                transform: cs.transform, anim: cs.animationName}; };
      const jewel = document.querySelector('.orb-wrap.jewel');
      const jewelBefore = jewel ? getComputedStyle(jewel, '::before').display : null;
      return {coverN: info('coverN'), jewelN: info('jewelN'),
              jewel_ring_before_display: jewelBefore,
              red_alt_present: [...document.querySelectorAll('img')].some(i => (i.getAttribute('alt') || '').includes('red N')),
              body_red_n_text: document.body.innerText.includes('red N')};
    }""")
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
      const rr = b.getBoundingClientRect();
      return {text: b.textContent.trim(), y: Math.round(rr.y), bottom: Math.round(rr.bottom), in_viewport: rr.bottom <= innerHeight};
    }""")
    r["audio"] = page.evaluate("""() => { const a = document.querySelector('audio'); return a ? {duration: a.duration, src_is_data: (a.currentSrc || '').startsWith('data:')} : null; }""")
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
    page.screenshot(path=f"evidence/probe-r9-{label}-cover.png", full_page=False)
    # PLAY tap on the in-frame facade -> iframe must load IN the frame
    page.click("#videoFacade")
    page.wait_for_timeout(4000)
    r["after_play"] = page.evaluate("""() => {
      const shell = document.getElementById('videoShell');
      const f = document.querySelector('#videoShell iframe');
      const frame = document.getElementById('videoFrame');
      const fb = frame.getBoundingClientRect();
      const ib = f ? f.getBoundingClientRect() : null;
      return {shell_hidden: shell.hidden, iframe_present: !!f,
              iframe_src: f ? f.src.slice(0, 120) : null,
              frame_playing_class: frame.classList.contains('playing'),
              facade_display: getComputedStyle(document.getElementById('videoFacade')).display,
              iframe_fills_frame: ib ? (Math.round(ib.width) === Math.round(fb.width) && Math.round(ib.height) === Math.round(fb.height)) : false,
              deck_status: document.querySelector('.deck-status') ? document.querySelector('.deck-status').textContent.trim() : null};
    }""")
    page.screenshot(path=f"evidence/probe-r9-{label}-after-play.png", full_page=False)
    # LET'S GO tap via the real button id
    page.click("#btnStart")
    page.wait_for_timeout(2500)
    r["after_lets_go"] = {
        "active_screen": page.evaluate("() => [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id)"),
        "slide_station": page.evaluate("() => { const el = document.getElementById('slideStation'); return el ? el.textContent.trim() : null; }"),
        "body_head": page.evaluate("() => document.body.innerText.slice(0, 400)"),
    }
    page.screenshot(path=f"evidence/probe-r9-{label}-after-letsgo.png", full_page=False)
    # footer toggle tap (fresh load back to cover)
    page.goto(R9, wait_until="load", timeout=120000)
    page.wait_for_timeout(3000)
    page.click("#legalToggle")
    page.wait_for_timeout(1200)
    r["after_footer_tap"] = page.evaluate("""() => {
      const n = document.getElementById('legalLinks');
      return {links_hidden: n.hidden,
              expanded: document.getElementById('legalToggle').getAttribute('aria-expanded'),
              visible_links: [...n.querySelectorAll('button')].filter(b => b.getBoundingClientRect().width > 0).map(b => b.textContent.trim())};
    }""")
    page.screenshot(path=f"evidence/probe-r9-{label}-footer-open.png", full_page=False)
    return r

with sync_playwright() as p:
    browser = p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"}, args=["--no-sandbox"])
    # baseline geometry: r7 + r8 (proves FIX3 did not squish the video)
    for tag, url in [("r7", R7), ("r8", R8)]:
        for label, w, h in [("phone", 390, 844), ("desk", 1440, 900)]:
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
            page = ctx.new_page()
            try:
                OUT[f"baseline_{tag}_{label}"] = geo(page, url)
                print(f"baseline {tag} {label} OK")
            except Exception as e:
                OUT[f"baseline_{tag}_{label}"] = {"error": repr(e)}
                print(f"baseline {tag} {label} ERROR", e)
            ctx.close()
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

with open("evidence/probe-r9-merge-fix.json", "w") as f:
    json.dump(OUT, f, indent=2)
print("WROTE evidence/probe-r9-merge-fix.json")
