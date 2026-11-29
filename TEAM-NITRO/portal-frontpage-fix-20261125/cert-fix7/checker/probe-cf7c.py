#!/usr/bin/env python3
"""Independent FIX7 checker probe v2 (Gate 2 full re-probe).
Fresh Chromium profiles, 390x844 phone first, then 1440x900 desk.
Covers D1/D2/D3 + Gate-2 list (a)-(r) on identity, plus /agreement and /
cold-load checks at phone width.
"""
import os, json, math
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev"
OLD_BASE = "https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev"
PROXY = {"server": "http://127.0.0.1:18080"}
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
OUT = {}

def angle(t):
    if not t or t == 'none':
        return None
    try:
        p = t[t.index('(')+1:t.index(')')].split(',')
        return round(math.degrees(math.atan2(float(p[1]), float(p[0]))), 1)
    except Exception:
        return None

MEASURE = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      cx: Math.round(b.x+b.width/2), cy: Math.round(b.y+b.height/2), bottom: Math.round(b.bottom),
      right: Math.round(b.right), top: Math.round(b.top), color: cs.color, fontSize: cs.fontSize,
      fontFamily: cs.fontFamily.slice(0,60), textTransform: cs.textTransform,
      backgroundImage: cs.backgroundImage.slice(0,120), borderColor: cs.borderColor,
      borderWidth: cs.borderWidth, borderRadius: cs.borderRadius,
      boxShadow: cs.boxShadow.slice(0,200), display: cs.display, opacity: cs.opacity}; };
  const face = document.querySelector('.identity-face');
  const plaque = document.getElementById('certPlaque');
  const faceText = face ? face.innerText : '';
  const months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const footRow = document.querySelector('.cert-foot-row');
  const infoBtn = document.getElementById('certInfoBtn');
  const enterBtn = document.getElementById('enterBtn');
  const nameEl = document.getElementById('displayName');
  const alias = document.getElementById('aliasInput');
  const sealImg = document.getElementById('certSealImg');
  const orbit = document.querySelector('.cert-seal-orbit');
  const aura = document.querySelector('.cert-seal-aura');
  const pv = document.getElementById('certPrivacyView');
  const inter = (a, b) => { if (!a || !b) return null;
    const x1 = Math.max(a.x, b.x), y1 = Math.max(a.y, b.y);
    const x2 = Math.min(a.x+a.w, b.x+b.w), y2 = Math.min(a.y+a.h, b.y+b.h);
    return (x2 > x1 && y2 > y1) ? {w: Math.round(x2-x1), h: Math.round(y2-y1)} : null; };
  const stones = [...document.querySelectorAll('.corner-crest')].map(e => { const b = e.getBoundingClientRect(); return {cls: e.className, x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height)}; });
  const jewels = [...document.querySelectorAll('.cert-jewels > *')].map(e => { const b = e.getBoundingClientRect(); const cs = getComputedStyle(e); return {cls: e.className, x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), bg: cs.backgroundImage.slice(0,80)}; });
  const d = {
    url: location.href, title: document.title,
    sysClock: document.querySelectorAll('#sysClock, .sys-clock').length,
    dateWordsInFace: months.filter(m => faceText.includes(m)),
    utcInFace: faceText.includes('UTC'), timeInFace: /\\d{1,2}:\\d{2}/.test(faceText),
    faceText: faceText,
    scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
    innerW: innerWidth, innerH: innerHeight,
    faceScrollH: face ? face.scrollHeight : null, faceClientH: face ? face.clientHeight : null,
    faceScrollTop: face ? face.scrollTop : null, faceDisplay: face ? getComputedStyle(face).display : null,
    faceOverflowY: face ? getComputedStyle(face).overflowY : null,
    plaque: plaque ? {...r('#certPlaque'), scrollH: plaque.scrollHeight, clientH: plaque.clientHeight} : null,
    faceRect: r('.identity-face'), certTitle: r('.cert-title'),
    titleText: (document.querySelector('.cert-title')||{}).innerText || null,
    sealWrap: r('.cert-seal-wrap'), seal: r('#certSeal'), sealImgRect: r('#certSealImg'),
    sealImgTransform: sealImg ? getComputedStyle(sealImg).transform : null,
    sealImgAnim: sealImg ? {name: getComputedStyle(sealImg).animationName, dur: getComputedStyle(sealImg).animationDuration} : null,
    sealImgNatural: sealImg ? {w: sealImg.naturalWidth, h: sealImg.naturalHeight, complete: sealImg.complete} : null,
    orbitTransform: orbit ? getComputedStyle(orbit).transform : null,
    orbitAnim: orbit ? {name: getComputedStyle(orbit).animationName, dur: getComputedStyle(orbit).animationDuration} : null,
    orbitRect: r('.cert-seal-orbit'),
    aura: aura ? {...r('.cert-seal-aura'), backgroundImage: getComputedStyle(aura).backgroundImage.slice(0,200),
      filter: getComputedStyle(aura).filter, animationName: getComputedStyle(aura).animationName,
      animationDuration: getComputedStyle(aura).animationDuration, zIndex: getComputedStyle(aura).zIndex,
      opacity: getComputedStyle(aura).opacity} : null,
    sealZ: (() => { const s = document.getElementById('certSeal'); return s ? getComputedStyle(s).zIndex : null; })(),
    orbitZ: orbit ? getComputedStyle(orbit).zIndex : null,
    footRowChildren: footRow ? footRow.children.length : null,
    footRowChildTags: footRow ? [...footRow.children].map(c => c.tagName + '.' + c.className + '#' + c.id) : null,
    footRow: r('.cert-foot-row'), infoBtn: r('#certInfoBtn'),
    infoBtnText: infoBtn ? infoBtn.innerText : null,
    infoBtnBelowEnter: (enterBtn && infoBtn) ? Math.round(infoBtn.getBoundingClientRect().top - enterBtn.getBoundingClientRect().bottom) : null,
    infoBtnToPlaqueBottom: (plaque && infoBtn) ? Math.round(plaque.getBoundingClientRect().bottom - infoBtn.getBoundingClientRect().bottom) : null,
    enterBtn: r('#enterBtn'),
    enterLabel: (document.querySelector('.activate-btn .ab-title')||{}).innerText || null,
    enterTitleTransform: (() => { const el = document.querySelector('.activate-btn .ab-title'); return el ? getComputedStyle(el).textTransform : null; })(),
    enterDisabled: enterBtn ? enterBtn.disabled : null,
    aliasInput: r('#aliasInput'), aliasWrapper: r('.alias-field-wrapper'),
    cardRect: r('.identity-pro-card'),
    aliasValue: alias ? alias.value : null,
    aliasPlaceholder: alias ? alias.placeholder : null,
    displayName: r('#displayName'), nameText: nameEl ? nameEl.innerText : null,
    nameHidden: nameEl ? nameEl.hidden : null,
    nameScrollW: nameEl ? nameEl.scrollWidth : null, nameClientW: nameEl ? nameEl.clientWidth : null,
    nameFontFamily: nameEl ? getComputedStyle(nameEl).fontFamily.slice(0,80) : null,
    aliasStatus: (document.getElementById('aliasStatus')||{}).innerText || '',
    statusState: (document.getElementById('aliasStatus')||{}).getAttribute ? document.getElementById('aliasStatus').getAttribute('data-state') : null,
    statusRect: r('#aliasStatus'),
    regaliaHidden: (document.getElementById('certRegalia')||{}).hidden,
    regaliaText: (document.getElementById('certRegalia')||{}).innerText || '',
    certDateText: (document.getElementById('certDate')||{}).innerText || '',
    privacyHidden: pv ? pv.hidden : null,
    privacyCard: r('.cert-privacy-card'),
    privacyHead: (document.querySelector('.cert-privacy-head')||{}).innerText || null,
    privacyText: (document.querySelector('.cert-privacy-text')||{}).innerText || null,
    privacyClose: r('#certPrivacyClose'),
    topBar: r('.top-system-bar'),
    hubNote: r('#hubNote'), hubNoteText: (document.getElementById('hubNote')||{}).innerText || '',
    hubNoteHidden: (document.getElementById('hubNote')||{}).hidden,
    thisIsMe: r('#fpThisIsMe'), thisIsMeText: (document.getElementById('fpThisIsMe')||{}).innerText || null,
    certLines: r('.cert-lines'), linkLine: r('.link-line'), mailLine: r('.mail-line'),
    certifies: r('.cert-certifies'), jewelsRow: r('.cert-jewels'), jewels: jewels,
    frameStones: stones,
    emblemEls: document.querySelectorAll('[id*="mblem"], [class*="mblem"]').length,
    localStorageKeys: Object.keys(localStorage),
    imgsBroken: [...document.querySelectorAll('img')].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.id || i.className),
  };
  d.statusVsInput = inter(d.statusRect, d.aliasInput);
  d.statusVsWrapper = inter(d.statusRect, d.aliasWrapper);
  d.nameVsTitle = inter(d.displayName, d.certTitle);
  d.nameVsCertifies = inter(d.displayName, d.certifies);
  d.nameTopMinusTitleBottom = (d.displayName && d.certTitle) ? d.displayName.y - (d.certTitle.y + d.certTitle.h) : null;
  d.nameTopMinusCertifiesBottom = (d.displayName && d.certifies) ? d.displayName.y - (d.certifies.y + d.certifies.h) : null;
  d.faceTopMinusPlaqueTop = (d.faceRect && d.plaque) ? d.faceRect.top - d.plaque.top : null;
  d.cardTopMinusPlaqueTop = (d.cardRect && d.plaque) ? d.cardRect.top - d.plaque.top : null;
  d.sealTopMinusPlaqueTop = (d.sealWrap && d.plaque) ? d.sealWrap.top - d.plaque.top : null;
  d.sealImgTopMinusPlaqueTop = (d.sealImgRect && d.plaque) ? d.sealImgRect.top - d.plaque.top : null;
  d.noteBottomMinusPlaqueBottom = (d.hubNote && d.plaque) ? d.hubNote.bottom - d.plaque.bottom : null;
  d.timBottomMinusPlaqueBottom = (d.thisIsMe && d.plaque) ? d.thisIsMe.bottom - d.plaque.bottom : null;
  d.textUnderStones = stones.map(s => ({stone: s, overlapsTitle: !!inter(s, d.certTitle), overlapsName: !!inter(s, d.displayName), overlapsEnter: !!inter(s, d.enterBtn)}));
  return d;
}"""

def run_width(pw, w, h, tag):
    ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY,
        args=["--no-sandbox"]).new_context(viewport={"width": w, "height": h},
        device_scale_factor=2, ignore_https_errors=True)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.on("console", lambda m: errs.append("console." + m.type + ": " + m.text[:200]) if m.type in ("error",) else None)
    pg.goto(BASE + "/identity.html", wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    d = {"rest": pg.evaluate(MEASURE), "consoleErrors": errs}
    pg.screenshot(path=f"{HERE}/evidence/{tag}-rest.png", full_page=False)
    pg.locator(".cert-seal-wrap").screenshot(path=f"{HERE}/evidence/{tag}-seal-closeup-rest.png")
    seal = []
    for i, wait in enumerate([0, 10000, 10000]):
        if wait:
            pg.wait_for_timeout(wait)
        m = pg.evaluate("""() => {
          const img = document.getElementById('certSealImg');
          const orb = document.querySelector('.cert-seal-orbit');
          return {imgT: img ? getComputedStyle(img).transform : null,
                  orbT: orb ? getComputedStyle(orb).transform : null,
                  imgAnim: img ? getComputedStyle(img).animationName : null,
                  orbAnim: orb ? getComputedStyle(orb).animationName : null}; }""")
        m["orbitAngle"] = angle(m["orbT"])
        m["imgAngle"] = angle(m["imgT"])
        seal.append(m)
        pg.locator(".cert-seal-wrap").screenshot(path=f"{HERE}/evidence/{tag}-seal-t{i*10}.png")
    d["sealTimed"] = seal
    pg.click("#aliasInput")
    pg.keyboard.type("Shawn", delay=90)
    pg.wait_for_timeout(1200)
    d["typing"] = pg.evaluate(MEASURE)
    pg.screenshot(path=f"{HERE}/evidence/{tag}-typing.png", full_page=False)
    pg.click("#certInfoBtn")
    pg.wait_for_timeout(1500)
    d["privacy"] = pg.evaluate(MEASURE)
    pg.screenshot(path=f"{HERE}/evidence/{tag}-privacy.png", full_page=False)
    pg.click("#certPrivacyClose")
    pg.wait_for_timeout(800)
    d["afterClose"] = pg.evaluate("""() => ({hidden: document.getElementById('certPrivacyView').hidden,
        faceText: (document.querySelector('.identity-face')||{}).innerText || ''})""")
    pg.screenshot(path=f"{HERE}/evidence/{tag}-after-close.png", full_page=False)
    # ENTER (taken flow) — retry once on a fresh page if the lookup errors out
    for attempt in (1, 2):
        try:
            pg.click("#enterBtn", timeout=5000)
        except Exception as e:
            d["enterClickError"] = str(e)[:200]
        pg.wait_for_timeout(3500)
        after = pg.evaluate(MEASURE)
        d["afterEnter"] = after
        if after["statusState"] == "taken":
            break
        if attempt == 1:
            pg.goto(BASE + "/identity.html", wait_until="load", timeout=60000)
            pg.wait_for_timeout(2000)
            pg.click("#aliasInput"); pg.keyboard.type("Shawn", delay=90); pg.wait_for_timeout(1000)
            d["afterEnterRetry"] = True
    pg.screenshot(path=f"{HERE}/evidence/{tag}-after-enter.png", full_page=False)
    pg.locator(".cert-seal-wrap").screenshot(path=f"{HERE}/evidence/{tag}-seal-closeup-after-enter.png")
    d["enterClick"] = {"label": after["enterLabel"], "status": after["aliasStatus"],
        "state": after["statusState"], "disabled": after["enterDisabled"],
        "note": after["hubNoteText"][:160], "tim": after["thisIsMeText"]}
    ctx.close()
    return d

def probe_other(pw):
    out = {}
    # /agreement at phone width
    ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY,
        args=["--no-sandbox"]).new_context(viewport={"width": 390, "height": 844},
        device_scale_factor=2, ignore_https_errors=True)
    pg = ctx.new_page()
    pg.goto(BASE + "/agreement", wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    out["agreement"] = pg.evaluate("""() => {
      const links = [...document.querySelectorAll('a')].map(a => { const b = a.getBoundingClientRect();
        return {text: (a.innerText||'').slice(0,60), href: (a.getAttribute('href')||'').slice(0,80),
          x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
          bottom: Math.round(b.bottom), fontSize: getComputedStyle(a).fontSize}; });
      return {scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
        scrollH: document.documentElement.scrollHeight, innerH: innerHeight,
        links: links, title: document.title,
        imgsBroken: [...document.querySelectorAll('img')].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.id || i.className || i.src.slice(0,60))}; }""")
    pg.screenshot(path=f"{HERE}/evidence/cf7c-phone-agreement.png", full_page=False)
    ctx.close()
    # / (portal) cold load at phone width
    ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY,
        args=["--no-sandbox"]).new_context(viewport={"width": 390, "height": 844},
        device_scale_factor=2, ignore_https_errors=True)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.on("console", lambda m: errs.append("console." + m.type + ": " + m.text[:200]) if m.type == "error" else None)
    pg.goto(BASE + "/", wait_until="load", timeout=60000)
    pg.wait_for_timeout(3000)
    out["portal"] = pg.evaluate("""() => ({
      title: document.title, scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
      videos: [...document.querySelectorAll('video')].map(v => ({currentTime: v.currentTime, duration: v.duration, readyState: v.readyState, poster: (v.poster||'').slice(0,80), paused: v.paused})),
      imgsBroken: [...document.querySelectorAll('img')].filter(i => i.getAttribute('src') && i.complete && i.naturalWidth === 0).map(i => (i.id || i.className || i.src || '').slice(0,80)),
      imgsNoSrc: [...document.querySelectorAll('img')].filter(i => !i.getAttribute('src')).map(i => i.id || i.className || 'img'),
      imgsLazyPending: [...document.querySelectorAll('img')].filter(i => i.getAttribute('src') && !i.complete).map(i => (i.id || i.className || i.src || '').slice(0,80)),
      bodyText: (document.body.innerText || '').slice(0, 300),
      readAgmt: (() => { const a = document.querySelector('.fp-read-agreement'); if (!a) return null;
        const b = a.getBoundingClientRect(); return {fontSize: getComputedStyle(a).fontSize, x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), bottom: Math.round(b.bottom), innerH: innerHeight}; })()} )""")
    out["portal"]["consoleErrors"] = errs
    pg.screenshot(path=f"{HERE}/evidence/cf7c-phone-portal.png", full_page=False)
    ctx.close()
    return out

with sync_playwright() as pw:
    OUT["phone"] = run_width(pw, 390, 844, "cf7c-phone")
    OUT["desk"] = run_width(pw, 1440, 900, "cf7c-desk")
    OUT.update(probe_other(pw))
json.dump(OUT, open(f"{HERE}/cf7c-probe.json", "w"), indent=1)
NEW = "Naya is a truly private, secure intelligence network \u2014 a collective intelligence network."
OLD = "This is a truly private, secure collective intelligence network."
for tag in ("phone", "desk"):
    d = OUT[tag]
    pt = d["privacy"]["privacyText"] or ""
    print(f"== {tag} D1 new={NEW in pt} old={OLD in pt}")
    a = d["afterEnter"]
    print(f"== {tag} D2 state={a['statusState']} status={a['aliasStatus']!r} sealTop-plaqueTop={a['sealTopMinusPlaqueTop']} sealImgTop-plaqueTop={a['sealImgTopMinusPlaqueTop']} statusVsInput={a['statusVsInput']} statusVsWrapper={a['statusVsWrapper']} nameVsTitle={a['nameVsTitle']} nameVsCertifies={a['nameVsCertifies']} nameTop-certifiesBottom={a['nameTopMinusCertifiesBottom']} enterH rest={d['rest']['enterBtn']['h']} after={a['enterBtn']['h']} iGap={a['infoBtnBelowEnter']} faceScrollTop={a['faceScrollTop']} faceScrollH={a['faceScrollH']} faceClientH={a['faceClientH']} faceDisplay={a['faceDisplay']} faceTop-plaqueTop={a['faceTopMinusPlaqueTop']} cardTop-plaqueTop={a['cardTopMinusPlaqueTop']} noteBottom-plaque={a['noteBottomMinusPlaqueBottom']} tim={a['thisIsMeText']!r} timBottom-plaque={a['timBottomMinusPlaqueBottom']}")
    print(f"== {tag} D3 aura={json.dumps(a['aura'])} sealZ={a['sealZ']} orbitZ={a['orbitZ']}")
    print(f"== {tag} sealTimed={[(s['imgAngle'], s['orbitAngle']) for s in d['sealTimed']]} rest sysClock={d['rest']['sysClock']} scrollW={d['rest']['scrollW']} title={d['rest']['certTitle']['fontSize']} enter={d['rest']['enterLabel']!r} footChildren={d['rest']['footRowChildren']} emblem={d['rest']['emblemEls']} nameFont={d['typing']['nameFontFamily']!r}")
print("agreement links:", json.dumps(OUT["agreement"]["links"][:12], indent=1))
print("portal:", json.dumps(OUT["portal"], indent=1)[:1500])
print("DONE")
