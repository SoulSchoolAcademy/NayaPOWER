#!/usr/bin/env python3
"""CERT-FIX4 probe: real Chromium renders of the STAGED certificate at
390x844 (phone-first) + 1440x900 (desk). Measures + screenshots."""
import os, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev"
PROXY = {"server": "http://127.0.0.1:18080"}
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
LOG = {}

REST_JS = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      cx: Math.round(b.x + b.width/2), color: cs.color, fontSize: cs.fontSize,
      borderColor: cs.borderColor, display: cs.display}; };
  const sealImg = document.getElementById('certSealImg');
  const emblem = document.getElementById('certEmblem');
  return {
    liveDate: document.querySelectorAll('#certLiveDate').length,
    dtile: document.querySelectorAll('.dtile').length,
    certTitle: r('.cert-title'),
    seal: r('#certSeal'),
    sealImg: r('#certSealImg'),
    sealImgNatural: sealImg ? {w: sealImg.naturalWidth, h: sealImg.naturalHeight, complete: sealImg.complete} : null,
    sealImgAnim: sealImg ? {name: getComputedStyle(sealImg).animationName, dur: getComputedStyle(sealImg).animationDuration} : null,
    sealImgRatio: sealImg ? +(sealImg.getBoundingClientRect().width / document.getElementById('certSeal').getBoundingClientRect().width).toFixed(3) : null,
    emblem: r('#certEmblem'),
    emblemNatural: emblem ? {w: emblem.naturalWidth, h: emblem.naturalHeight, complete: emblem.complete} : null,
    sysClock: (document.getElementById('sysClock')||{}).textContent || '',
    enterBtn: r('#enterBtn'),
    aliasWrap: r('.alias-field-wrapper'),
    infoBtn: r('#certInfoBtn'),
    footRow: r('.cert-foot-row'),
    claimP: document.querySelectorAll('.cert-claim').length,
    benefitP: document.querySelectorAll('.cert-benefit').length,
    privacyP: document.querySelectorAll('.cert-privacy').length,
    privacyHidden: document.getElementById('certPrivacyView')?.hidden,
    scrollW: document.documentElement.scrollWidth, clientW: document.documentElement.clientWidth,
    faceText: (document.querySelector('.identity-face')||{}).innerText || '',
  };
}"""

TYPE_JS = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect();
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      cx: Math.round(b.x + b.width/2), text: (el.textContent||'').slice(0,60), hidden: !!el.hidden}; };
  const nameEl = document.getElementById('displayName');
  const sealEl = document.getElementById('certSeal'); const sealImgEl = document.getElementById('certSealImg');
  const sealB = sealEl.getBoundingClientRect(); const sealImgB = sealImgEl.getBoundingClientRect();
  const plaque = document.getElementById('certPlaque').getBoundingClientRect();
  return {
    displayName: r('#displayName'), nameText: nameEl?.textContent || '',
    sealTyping: {w: Math.round(sealB.width), h: Math.round(sealB.height)},
    sealImgTyping: {w: Math.round(sealImgB.width), h: Math.round(sealImgB.height)},
    nameVisible: nameEl && !nameEl.hidden,
    status: r('#aliasStatus'), linkLine: r('.link-line'), mailLine: r('.mail-line'),
    aliasWrap: r('.alias-field-wrapper'), enterBtn: r('#enterBtn'),
    plaque: {x: Math.round(plaque.x), y: Math.round(plaque.y), w: Math.round(plaque.width), h: Math.round(plaque.height)},
    viewport: {w: innerWidth, h: innerHeight},
  };
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=EXE, args=['--no-sandbox'], proxy=PROXY)
    for name, w, h in [('phone', 390, 844), ('desk', 1440, 900)]:
        pg = browser.new_page(viewport={'width': w, 'height': h})
        errs, fails = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: fails.append(r.url[:120]))
        pg.goto(BASE + '/identity.html', wait_until='networkidle', timeout=60000)
        pg.wait_for_timeout(1500)
        m = pg.evaluate(REST_JS)
        m['pageErrors'] = errs; m['failedReqs'] = fails
        LOG[name] = m
        t1 = pg.evaluate("() => getComputedStyle(document.getElementById('certSealImg')).transform")
        pg.wait_for_timeout(3000)
        t2 = pg.evaluate("() => getComputedStyle(document.getElementById('certSealImg')).transform")
        LOG[name]['sealSpin'] = {'t1': t1, 't2': t2, 'spinning': t1 != t2}
        pg.screenshot(path=os.path.join(HERE, f'cf4-{name}-rest.png'))
        pg.fill('#aliasInput', 'Shawn')
        pg.wait_for_timeout(1500)
        LOG[name]['typing'] = pg.evaluate(TYPE_JS)
        pg.screenshot(path=os.path.join(HERE, f'cf4-{name}-typing.png'))
        pg.click('#certInfoBtn')
        pg.wait_for_timeout(600)
        pv = pg.evaluate("""() => { const v = document.getElementById('certPrivacyView');
          const b = v.getBoundingClientRect();
          return {hidden: v.hidden, x: Math.round(b.x), y: Math.round(b.y),
            w: Math.round(b.width), h: Math.round(b.height), text: v.innerText.slice(0, 500)}; }""")
        LOG[name]['privacyOpen'] = pv
        pg.screenshot(path=os.path.join(HERE, f'cf4-{name}-privacy.png'))
        pg.click('#certPrivacyClose')
        pg.wait_for_timeout(400)
        LOG[name]['privacyClosedHidden'] = pg.evaluate("() => document.getElementById('certPrivacyView').hidden")
        pg.close()
    browser.close()
json.dump(LOG, open(os.path.join(HERE, 'cf4-probe-log.json'), 'w'), indent=2)
print(json.dumps(LOG, indent=2))
print('PROBE DONE')
