#!/usr/bin/env python3
"""CERT-FIX8 maker probe on the r10 staging worker: 390x844 phone first,
then 1440x900 desk. Fresh Chromium profiles via the localhost forwarder.
Proves: (1) no "This is me" button in ANY state (fresh, taken — real tap
on Enter with alias Shawn; #fpThisIsMe null + zero text hits in the
rendered page); (2) certificate sizing preserved vs the r7 baseline
(full-size desk slab, collapsed phone); (3) agreement phone frame around
the edge on mobile (bezel, camera lens, home pill, royal frame whole
inside it), cover + LET'S GO + footer inside 100dvh; desktop unchanged.
"""
import os, json
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://portal-frontpage-fix-20261125-r10-staging.nayapower.workers.dev"
OLD = "https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev"
PROXY = {"server": "http://127.0.0.1:18080"}
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
OUT = {}

CERT_MEASURE = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      bottom: Math.round(b.bottom), right: Math.round(b.right), top: Math.round(b.top),
      display: cs.display, fontSize: cs.fontSize, borderRadius: cs.borderRadius}; };
  const plaque = document.getElementById('certPlaque');
  const face = document.querySelector('.identity-face');
  const enterBtn = document.getElementById('enterBtn');
  const infoBtn = document.getElementById('certInfoBtn');
  const note = document.getElementById('hubNote');
  const status = document.getElementById('aliasStatus');
  const bodyText = document.body.innerText;
  return {
    url: location.href,
    proCard: r('.identity-pro-card'), plaque: r('#certPlaque'),
    face: face ? {scrollTop: face.scrollTop, scrollH: face.scrollHeight, clientH: face.clientHeight,
      display: getComputedStyle(face).display, rect: r('.identity-face')} : null,
    plaqueScrollH: plaque ? plaque.scrollHeight : null, plaqueClientH: plaque ? plaque.clientHeight : null,
    seal: r('#certSeal'), sealImg: r('#certSealImg'), sealTopMinusPlaqueTop: (plaque && document.getElementById('certSeal')) ? Math.round(document.getElementById('certSeal').getBoundingClientRect().top - plaque.getBoundingClientRect().top) : null,
    enterBtn: r('#enterBtn'),
    infoBtn: r('#certInfoBtn'),
    infoBtnBelowEnter: (enterBtn && infoBtn) ? Math.round(infoBtn.getBoundingClientRect().top - enterBtn.getBoundingClientRect().bottom) : null,
    statusState: status ? status.getAttribute('data-state') : null,
    statusText: status ? status.textContent.trim() : null,
    noteText: note ? note.textContent.trim().slice(0, 200) : null,
    noteHidden: note ? note.hidden : null,
    noteGreen: note ? note.classList.contains('fp-taken-green') : null,
    fpThisIsMe: document.getElementById('fpThisIsMe'),
    fpClaimRetry: document.getElementById('fpClaimRetry'),
    thisIsMeInText: bodyText.includes('This is me'),
    jumpBackInText: bodyText.includes('Jump back in'),
    thisIsMeInHTML: document.documentElement.outerHTML.includes('This is me'),
    jumpBackInHTML: document.documentElement.outerHTML.includes('Jump back in'),
    imgsBroken: [...document.images].filter(im => !im.complete || im.naturalWidth === 0).map(im => (im.id || im.className || im.src || '').slice(0, 80)),
    scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
  };
}"""

AGR_MEASURE = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      bottom: Math.round(b.bottom), right: Math.round(b.right), top: Math.round(b.top),
      display: cs.display, borderWidth: cs.borderWidth, borderRadius: cs.borderRadius,
      borderColor: cs.borderColor, pointerEvents: cs.pointerEvents}; };
  const pf = document.querySelector('.phone-frame');
  const before = pf ? getComputedStyle(pf, '::before') : null;
  const after = pf ? getComputedStyle(pf, '::after') : null;
  const vf = document.querySelector('#videoFrame, .pm-art-frame');
  const vb = vf ? vf.getBoundingClientRect() : null;
  const letsGo = document.getElementById('btnStart');
  const lb = letsGo ? letsGo.getBoundingClientRect() : null;
  const legal = document.getElementById('legalToggle');
  const lgb = legal ? legal.getBoundingClientRect() : null;
  const stage = document.querySelector('.stage');
  const sb = stage ? stage.getBoundingClientRect() : null;
  const rf = document.querySelector('.royal-frame');
  const rfb = rf ? rf.getBoundingClientRect() : null;
  return {
    url: location.href,
    phoneFrame: r('.phone-frame'),
    phoneBefore: before ? {w: before.width, h: before.height, display: before.display} : null,
    phoneAfter: after ? {w: after.width, h: after.height, display: after.display} : null,
    royalFrame: rfb ? {x: Math.round(rfb.x), y: Math.round(rfb.y), w: Math.round(rfb.width), h: Math.round(rfb.height)} : null,
    stage: sb ? {x: Math.round(sb.x), y: Math.round(sb.y), w: Math.round(sb.width), h: Math.round(sb.height)} : null,
    stageMarginTop: stage ? getComputedStyle(stage).marginTop : null,
    scrollH: document.documentElement.scrollHeight, innerH: innerHeight,
    fitsNoScroll: document.documentElement.scrollHeight <= innerHeight,
    video: vb ? {w: Math.round(vb.width), h: Math.round(vb.height), ratio: Math.round(vb.width / vb.height * 1000) / 1000} : null,
    letsGo: lb ? {text: letsGo.textContent.trim(), y: Math.round(lb.y), bottom: Math.round(lb.bottom), inViewport: lb.bottom <= innerHeight} : null,
    footer: lgb ? {text: legal.textContent.trim(), y: Math.round(lgb.y), bottom: Math.round(lgb.bottom), inViewport: lgb.bottom <= innerHeight} : null,
    activeScreen: [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id),
    title: document.title,
  };
}"""

def probe_cert_b(browser, base, tag, width, height):
    d = {}
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.goto(base + "/identity.html", wait_until="load", timeout=120000)
    pg.wait_for_timeout(3000)
    d["rest"] = pg.evaluate(CERT_MEASURE)
    pg.screenshot(path=f"{HERE}/evidence/{tag}-rest.png")
    # I panel: open + close (D1 line check)
    pg.click("#certInfoBtn", timeout=5000)
    pg.wait_for_timeout(800)
    d["privacy"] = pg.evaluate("() => ({visible: !document.getElementById('certPrivacyView').hidden, d1: document.getElementById('certPrivacyView').innerText.includes('Naya is a truly private, secure intelligence network')})")
    pg.click("#certPrivacyClose", timeout=5000)
    pg.wait_for_timeout(500)
    # Taken state: type Shawn, tap Enter (live registry lookup, as fix7 did)
    pg.click("#aliasInput", timeout=5000)
    pg.keyboard.type("Shawn", delay=90)
    pg.wait_for_timeout(500)
    try:
        pg.click("#enterBtn", timeout=5000)
    except Exception as e:
        d["enter_click_error"] = str(e)[:200]
    pg.wait_for_timeout(4000)
    d["afterEnter"] = pg.evaluate(CERT_MEASURE)
    pg.screenshot(path=f"{HERE}/evidence/{tag}-after-enter.png")
    # Second try if the lookup had not settled (fix7 checker pattern)
    if d["afterEnter"]["statusState"] not in ("taken", "available", "own"):
        pg.click("#aliasInput", timeout=5000)
        pg.keyboard.type("Shawn", delay=90)
        pg.wait_for_timeout(1000)
        try:
            pg.click("#enterBtn", timeout=5000)
        except Exception:
            pass
        pg.wait_for_timeout(4000)
        d["afterEnterRetry"] = pg.evaluate(CERT_MEASURE)
        pg.screenshot(path=f"{HERE}/evidence/{tag}-after-enter-retry.png")
    ctx.close()
    return d

def probe_agr_b(browser, base, tag, width, height):
    d = {}
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.goto(base + "/agreement", wait_until="load", timeout=120000)
    pg.wait_for_timeout(4000)
    d["cover"] = pg.evaluate(AGR_MEASURE)
    pg.screenshot(path=f"{HERE}/evidence/{tag}-agreement-cover.png")
    pg.click("#btnStart", timeout=8000)
    pg.wait_for_timeout(1500)
    d["afterLetsGo"] = pg.evaluate("() => ({active: [...document.querySelectorAll('.screen')].filter(s => s.classList.contains('active')).map(s => s.id), scrollH: document.documentElement.scrollHeight, innerH: innerHeight})")
    pg.screenshot(path=f"{HERE}/evidence/{tag}-agreement-after-letsgo.png")
    ctx.close()
    return d

def save():
    with open(f"{HERE}/evidence/probe-fix8.json", "w") as f:
        json.dump(OUT, f, indent=2, default=str)

def run_safe(fn, *args):
    try:
        return fn(*args)
    except Exception as e:
        print(f"RETRY after {type(e).__name__}: {str(e)[:160]}")
        try:
            return fn(*args)
        except Exception as e2:
            print(f"FAILED {args[2] if len(args) > 2 else ''}: {type(e2).__name__}: {str(e2)[:200]}")
            return {"error": f"{type(e2).__name__}: {str(e2)[:200]}"}

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=EXE, proxy=PROXY, args=["--no-sandbox"])
    # probe_cert / probe_agr take the shared browser via closure: rebind below
    OUT["cert_phone_r10"] = run_safe(probe_cert_b, browser, BASE, "fix8-phone-cert", 390, 844); save()
    OUT["cert_desk_r10"] = run_safe(probe_cert_b, browser, BASE, "fix8-desk-cert", 1440, 900); save()
    OUT["cert_phone_r7"] = run_safe(probe_cert_b, browser, OLD, "fix7-phone-cert", 390, 844); save()
    OUT["cert_desk_r7"] = run_safe(probe_cert_b, browser, OLD, "fix7-desk-cert", 1440, 900); save()
    OUT["agr_phone_r10"] = run_safe(probe_agr_b, browser, BASE, "fix8-phone", 390, 844); save()
    OUT["agr_desk_r10"] = run_safe(probe_agr_b, browser, BASE, "fix8-desk", 1440, 900); save()
    browser.close()

def summ(tag, d):
    a = d.get("afterEnter") or {}
    r = d.get("rest") or {}
    print(f"== {tag} rest proCard={r.get('proCard')} plaque={r.get('plaque')} enterH={ (r.get('enterBtn') or {}).get('h') }")
    print(f"== {tag} afterEnter state={a.get('statusState')} status={a.get('statusText')!r} noteGreen={a.get('noteGreen')} note={a.get('noteText')!r}")
    print(f"== {tag} afterEnter fpThisIsMe={a.get('fpThisIsMe')} thisIsMeText={a.get('thisIsMeInText')} jumpBackText={a.get('jumpBackInText')} thisIsMeHTML={a.get('thisIsMeInHTML')} jumpBackHTML={a.get('jumpBackInHTML')}")
    print(f"== {tag} afterEnter sealTop-plaqueTop={a.get('sealTopMinusPlaqueTop')} enterH={ (a.get('enterBtn') or {}).get('h') } iGap={a.get('infoBtnBelowEnter')} faceScrollTop={(a.get('face') or {}).get('scrollTop')} faceScrollH={(a.get('face') or {}).get('scrollH')} faceClientH={(a.get('face') or {}).get('clientH')}")
    print(f"== {tag} privacy={d.get('privacy')} imgsBroken={a.get('imgsBroken')}")

for tag in ["cert_phone_r10", "cert_desk_r10", "cert_phone_r7", "cert_desk_r7"]:
    summ(tag, OUT[tag])
for tag in ["agr_phone_r10", "agr_desk_r10"]:
    c = OUT[tag]["cover"]
    print(f"== {tag} phoneFrame={c.get('phoneFrame')} before={c.get('phoneBefore')} after={c.get('phoneAfter')}")
    print(f"== {tag} royalFrame={c.get('royalFrame')} stage={c.get('stage')} stageMarginTop={c.get('stageMarginTop')}")
    print(f"== {tag} fits={c.get('fitsNoScroll')} scrollH={c.get('scrollH')} innerH={c.get('innerH')} video={c.get('video')} letsGo={c.get('letsGo')} footer={c.get('footer')} active={c.get('activeScreen')}")
    print(f"== {tag} afterLetsGo={OUT[tag]['afterLetsGo']}")
print("PROBE DONE")
