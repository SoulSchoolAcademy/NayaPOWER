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
  const orb = document.getElementById('certOrb');
  const footOrb = document.querySelector('.cert-foot-row .orb');
  return {
    liveDate: document.querySelectorAll('#certLiveDate').length,
    dtile: document.querySelectorAll('.dtile').length,
    certTitle: r('.cert-title'),
    seal: r('#certSeal'),
    orbKids: orb ? orb.children.length : -1,
    orbGlyph: orb ? (orb.querySelector('.glyph') ? orb.querySelector('.glyph').textContent : '') : '',
    orbRim: !!orb?.querySelector('.rim'),
    orbMarble: !!orb?.querySelector('.marble'),
    orbFlow: !!orb?.querySelector('.ring-outer .comet-head'),
    orbS: orb ? getComputedStyle(orb).getPropertyValue('--s') : '',
    sysClock: (document.getElementById('sysClock')||{}).textContent || '',
    enterBtn: r('#enterBtn'),
    aliasWrap: r('.alias-field-wrapper'),
    infoBtn: r('#certInfoBtn'),
    footRow: r('.cert-foot-row'),
    footOrb: footOrb ? {w: Math.round(footOrb.getBoundingClientRect().width), kids: footOrb.children.length} : null,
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
  const sealEl = document.getElementById('certSeal'); const orbEl = document.getElementById('certOrb');
  const sealB = sealEl.getBoundingClientRect();
  const plaque = document.getElementById('certPlaque').getBoundingClientRect();
  return {
    displayName: r('#displayName'), nameText: nameEl?.textContent || '',
    sealTyping: {w: Math.round(sealB.width), h: Math.round(sealB.height)},
    orbSTyping: orbEl ? getComputedStyle(orbEl).getPropertyValue('--s') : '',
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
