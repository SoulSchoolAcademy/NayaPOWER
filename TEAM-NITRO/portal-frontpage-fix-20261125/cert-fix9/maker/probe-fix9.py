#!/usr/bin/env python3
"""CERT-FIX9 maker probe on the r11 staging worker: 390x844 phone first,
then 1440x900 desk, then certified state at 750px. Fresh Chromium profiles
via the localhost forwarder.
Proves by real taps: (1) D5 N renders, centred, letter upright over time;
(2) header white/bigger/centred; (3) ENTER pill "Enter NayaNET" green edge,
pushes; (4) bottom JUST the I, centred alone, opens the privacy panel with
Shawn's words, X closes; (5) no "This is me" / "Jump back in" / middle date
in ANY state (rest + taken, real ENTER tap on alias shawn); (6) corner jewel
hue sampled from pixels; (7) sizing vs live (full-size desk / collapsed
phone); (8) certified state at 750px via the real stampCertificate path.
"""
import os, json, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(os.path.dirname(HERE), 'evidence')
os.makedirs(EV, exist_ok=True)
BASE = "https://portal-frontpage-fix-20261125-r11-staging.nayapower.workers.dev"
PROXY = {"server": "http://127.0.0.1:18080"}
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
OUT = {}

MEASURE = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      bottom: Math.round(b.bottom), top: Math.round(b.top), display: cs.display,
      fontSize: cs.fontSize, color: cs.color, borderColor: cs.borderColor,
      textAlign: cs.textAlign, background: cs.background.slice(0,120)}; };
  const plaque = document.getElementById('certPlaque');
  const seal = document.getElementById('certSeal');
  const orb = document.getElementById('certSealOrb');
  const nLetter = document.querySelector('#certSealOrb .n-letter');
  const marble = document.querySelector('#certSealOrb .marble');
  const enterBtn = document.getElementById('enterBtn');
  const infoBtn = document.getElementById('certInfoBtn');
  const note = document.getElementById('hubNote');
  const status = document.getElementById('aliasStatus');
  const regalia = document.getElementById('certRegalia');
  const pv = document.getElementById('certPrivacyView');
  const bodyText = document.body.innerText;
  const stones = [...document.querySelectorAll('.stone-amethyst')].map(el => { const b = el.getBoundingClientRect(); return {x: Math.round(b.x + b.width/2), y: Math.round(b.y + b.height/2), w: Math.round(b.width), h: Math.round(b.height)}; });
  return {
    url: location.href,
    title: (() => { const el = document.querySelector('.cert-title'); return el ? {text: el.textContent.trim(), ...r('.cert-title')} : null; })(),
    plaque: r('#certPlaque'), proCard: r('.identity-pro-card'),
    seal: r('#certSeal'),
    sealCentered: (plaque && seal) ? Math.round(seal.getBoundingClientRect().left + seal.getBoundingClientRect().width/2 - (plaque.getBoundingClientRect().left + plaque.getBoundingClientRect().width/2)) : null,
    orbClass: orb ? orb.className : null,
    nLetterTransform: nLetter ? getComputedStyle(nLetter).transform : null,
    nLetterVisible: nLetter ? (nLetter.getBoundingClientRect().width > 0) : null,
    marbleTransform: marble ? getComputedStyle(marble).transform : null,
    enterBtn: r('#enterBtn'),
    enterLabel: enterBtn ? enterBtn.textContent.trim() : null,
    enterBorder: enterBtn ? getComputedStyle(enterBtn).borderColor : null,
    enterBorderWidth: enterBtn ? getComputedStyle(enterBtn).borderWidth : null,
    enterRadius: enterBtn ? getComputedStyle(enterBtn).borderRadius : null,
    infoBtn: r('#certInfoBtn'),
    infoBtnCentered: (plaque && infoBtn) ? Math.round(infoBtn.getBoundingClientRect().left + infoBtn.getBoundingClientRect().width/2 - (plaque.getBoundingClientRect().left + plaque.getBoundingClientRect().width/2)) : null,
    enterToInfoGap: (enterBtn && infoBtn) ? Math.round(infoBtn.getBoundingClientRect().top - enterBtn.getBoundingClientRect().bottom) : null,
    footRow: r('.cert-foot-row'),
    statusState: status ? status.getAttribute('data-state') : null,
    statusText: status ? status.textContent.trim() : null,
    noteText: note ? note.textContent.trim().slice(0, 300) : null,
    noteHidden: note ? note.hidden : null,
    noteGreen: note ? note.classList.contains('fp-taken-green') : null,
    regaliaHidden: regalia ? regalia.hidden : null,
    regaliaText: regalia ? regalia.textContent.trim() : null,
    certDateEl: document.getElementById('certDate'),
    privacyHidden: pv ? pv.hidden : null,
    privacyText: pv ? pv.innerText.slice(0, 600) : null,
    fpThisIsMe: document.getElementById('fpThisIsMe'),
    fpClaimRetry: document.getElementById('fpClaimRetry'),
    thisIsMeInText: bodyText.includes('This is me'),
    jumpBackInText: bodyText.includes('Jump back in'),
    middleDate: bodyText.includes('Certified ·'),
    stones: stones,
    sysClock: (() => { const el = document.getElementById('sysClock'); return el ? {display: getComputedStyle(el).display, text: el.textContent.trim().slice(0,80)} : null; })(),
    imgsBroken: [...document.images].filter(im => !im.complete || im.naturalWidth === 0).map(im => (im.id || im.className || (im.src||'')).slice(0, 80)),
    scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
    consoleErrors: window.__errs || [],
  };
}"""

def hue_of(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == mn: return 0
    d = mx - mn
    if mx == r: h = (60 * ((g - b) / d) + 360) % 360
    elif mx == g: h = 60 * ((b - r) / d) + 120
    else: h = 60 * ((r - g) / d) + 240
    return round(h)

def sample_stones(png_path, stones):
    try:
        from PIL import Image
    except Exception as e:
        return {"pil": "missing: " + str(e)}
    im = Image.open(png_path).convert("RGB")
    out = []
    for s in stones:
        px = []
        for dx in (-2, 0, 2):
            for dy in (-2, 0, 2):
                x, y = min(max(s["x"] + dx, 0), im.width - 1), min(max(s["y"] + dy, 0), im.height - 1)
                px.append(im.getpixel((x, y)))
        avg = tuple(round(sum(c[i] for c in px) / len(px)) for i in range(3))
        out.append({"at": [s["x"], s["y"]], "avgRGB": avg, "hueDeg": hue_of(avg)})
    return out

def dismiss_veil(pg):
    try:
        if pg.evaluate("() => { const v = document.getElementById('installVeil'); return v ? !v.hidden : false; }"):
            pg.click("#installLater")
            pg.wait_for_timeout(600)
    except Exception:
        pass

def run_probe(pw, label, width, height, alias_tap):
    ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY, args=["--no-sandbox"]).new_context(
        viewport={"width": width, "height": height}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.add_init_script("window.__errs=[]; window.addEventListener('error', e => window.__errs.push(String(e.message).slice(0,200)));")
    # The Install App veil is a separate system, not under test: pre-dismiss it
    # exactly as a returning user has it (the page's own localStorage flag).
    pg.add_init_script("try { localStorage.setItem('nayanet_install_dismissed','1'); } catch(e){}")
    pg.goto(BASE + "/identity.html", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(1500)
    dismiss_veil(pg)
    m0 = pg.evaluate(MEASURE)
    m0["nLetterTransformT2"] = pg.evaluate("() => { const el = document.querySelector('#certSealOrb .n-letter'); return el ? getComputedStyle(el).transform : null; }")
    pg.wait_for_timeout(2000)
    m0["nLetterTransformT4"] = pg.evaluate("() => { const el = document.querySelector('#certSealOrb .n-letter'); return el ? getComputedStyle(el).transform : null; }")
    m0["marbleTransformT4"] = pg.evaluate("() => { const el = document.querySelector('#certSealOrb .marble'); return el ? getComputedStyle(el).transform : null; }")
    shot_rest = os.path.join(EV, f"fix9-{label}-cert-rest.png")
    pg.screenshot(path=shot_rest)
    m0["jewels"] = sample_stones(shot_rest, m0.get("stones") or [])
    OUT[label + "-rest"] = m0
    # I panel FIRST (before any ENTER tap, which may navigate away).
    if alias_tap:
        dismiss_veil(pg)
        pg.click("#certInfoBtn")
        pg.wait_for_timeout(800)
        m_panel = pg.evaluate(MEASURE)
        shot_panel = os.path.join(EV, f"fix9-{label}-cert-privacy.png")
        pg.screenshot(path=shot_panel)
        OUT[label + "-privacy-open"] = m_panel
        pg.click(".cert-privacy-close")
        pg.wait_for_timeout(500)
        m_closed = pg.evaluate(MEASURE)
        OUT[label + "-privacy-closed"] = m_closed
        with open(os.path.join(EV, "probe-fix9.json"), "w") as f:
            json.dump(OUT, f, indent=2, default=str)
        # Taken-state attempt LAST: type shawn, tap ENTER for real, record
        # whatever happens (registry may never answer from this VM — fix8's
        # open item; the tap itself is the proof attempt).
        pg.fill("#aliasInput", "shawn")
        pg.wait_for_timeout(6000)
        m_typed = pg.evaluate(MEASURE)
        OUT[label + "-typed-shawn"] = m_typed
        dismiss_veil(pg)
        try:
            pg.click("#enterBtn", timeout=10000)
        except Exception as e:
            OUT[label + "-enter-click-error"] = str(e)[:300]
        pg.wait_for_timeout(4000)
        try:
            m_after = pg.evaluate(MEASURE)
            m_after["urlAfterEnter"] = pg.url
        except Exception as e:
            m_after = {"urlAfterEnter": pg.url, "evaluateError": str(e)[:300]}
        shot_after = os.path.join(EV, f"fix9-{label}-cert-after-enter.png")
        try:
            pg.screenshot(path=shot_after)
        except Exception:
            pass
        OUT[label + "-after-enter"] = m_after
        with open(os.path.join(EV, "probe-fix9.json"), "w") as f:
            json.dump(OUT, f, indent=2, default=str)
    ctx.close()
    return m0

with sync_playwright() as pw:
    run_probe(pw, "phone", 390, 844, True)
    run_probe(pw, "desk", 1440, 900, True)
    # Certified state at ~750px via the real stampCertificate path (same function the claim flow calls).
    ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY, args=["--no-sandbox"]).new_context(
        viewport={"width": 750, "height": 900}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.add_init_script("try { localStorage.setItem('nayanet_install_dismissed','1'); } catch(e){}")
    pg.goto(BASE + "/identity.html", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(1200)
    dismiss_veil(pg)
    pg.evaluate("""() => {
      try { localStorage.setItem('nayanet_smart_name', 'Shawn Test'); localStorage.setItem('nayanet_smart_alias', 'shawntest'); } catch(e){}
      window.stampCertificate('2026-11-30T02:00:00Z', 424242);
    }""")
    pg.wait_for_timeout(1500)
    m_cert = pg.evaluate(MEASURE)
    pg.screenshot(path=os.path.join(EV, "fix9-750-certified.png"))
    OUT["certified-750"] = m_cert
    ctx.close()

with open(os.path.join(EV, "probe-fix9.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=str)
print("PROBE DONE")
for k, v in OUT.items():
    print(f"--- {k}: title={ (v.get('title') or {}).get('text') } enter={v.get('enterLabel')} border={v.get('enterBorder')} infoCentered={v.get('infoBtnCentered')} status={v.get('statusState')}/{str(v.get('statusText'))[:60]} noteHidden={v.get('noteHidden')} noteGreen={v.get('noteGreen')} thisIsMe={v.get('thisIsMeInText')} jump={v.get('jumpBackInText')} midDate={v.get('middleDate')} regalia={v.get('regaliaHidden')}/{str(v.get('regaliaText'))[:60]} privacyHidden={v.get('privacyHidden')} errs={v.get('consoleErrors')}")
