#!/usr/bin/env python3
"""CERT-FIX5 probe: real Chromium renders of the STAGED certificate at
390x844 (phone-first) + 1440x900 (desk). FRESH browser profile each width
(no saved alias) so the fresh claim form is what gets probed. Measures the
six eye-walk items + timed spin evidence + a certified-layout simulation
(DOM-mirrored welcome-back state, registry not involved) to check the big
emblem fits the certified document."""
import os, json, math
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev"
PROXY = {"server": "http://127.0.0.1:18080"}
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
LOG = {}

def angle_from_matrix(t):
    # 'matrix(a, b, c, d, e, f)' -> rotation degrees of the element
    if not t or t == 'none':
        return None
    try:
        parts = t[t.index('(') + 1:t.index(')')].split(',')
        a, b = float(parts[0]), float(parts[1])
        return round(math.degrees(math.atan2(b, a)), 1)
    except Exception:
        return None

REST_JS = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      cx: Math.round(b.x + b.width/2), cy: Math.round(b.y + b.height/2),
      color: cs.color, fontSize: cs.fontSize, borderColor: cs.borderColor,
      display: cs.display, flexDirection: cs.flexDirection}; };
  const sealImg = document.getElementById('certSealImg');
  const orbit = document.querySelector('.cert-seal-orbit');
  const emblem = document.getElementById('certEmblem');
  const faceText = (document.querySelector('.identity-face')||{}).innerText || '';
  const months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  return {
    sysClock: document.querySelectorAll('#sysClock, .sys-clock').length,
    clockDot: document.querySelectorAll('.clock-dot').length,
    dateWordsInFace: months.filter(m => faceText.includes(m)),
    utcInFace: faceText.includes('UTC'),
    timeInFace: /\\d{1,2}:\\d{2}/.test(faceText),
    certTitle: r('.cert-title'),
    seal: r('#certSeal'), sealWrap: r('.cert-seal-wrap'),
    sealImg: r('#certSealImg'),
    sealImgNatural: sealImg ? {w: sealImg.naturalWidth, h: sealImg.naturalHeight, complete: sealImg.complete} : null,
    sealImgTransform: sealImg ? getComputedStyle(sealImg).transform : null,
    sealImgAnim: sealImg ? {name: getComputedStyle(sealImg).animationName, dur: getComputedStyle(sealImg).animationDuration} : null,
    orbit: r('.cert-seal-orbit'),
    orbitAnim: orbit ? {name: getComputedStyle(orbit).animationName, dur: getComputedStyle(orbit).animationDuration} : null,
    orbitTransform: orbit ? getComputedStyle(orbit).transform : null,
    emblem: r('#certEmblem'),
    emblemNatural: emblem ? {w: emblem.naturalWidth, h: emblem.naturalHeight, complete: emblem.complete} : null,
    infoBtn: r('#certInfoBtn'), footRow: r('.cert-foot-row'),
    frameStone: document.querySelectorAll('.frame-stone').length,
    footerBar: document.querySelectorAll('.bottom-system-bar').length,
    enterBtn: r('#enterBtn'),
    aliasWrap: r('.alias-field-wrapper'),
    aliasInputVisible: (() => { const el = document.getElementById('aliasInput'); if (!el) return false;
      const b = el.getBoundingClientRect(); const cs = getComputedStyle(el);
      return b.width > 0 && cs.display !== 'none' && cs.visibility !== 'hidden'; })(),
    localStorageKeys: Object.keys(localStorage),
    scrollW: document.documentElement.scrollWidth, clientW: document.documentElement.clientWidth,
    faceText: faceText.slice(0, 400),
  };
}"""

TYPE_JS = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect();
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      cx: Math.round(b.x + b.width/2), text: (el.textContent||'').slice(0,60), hidden: !!el.hidden}; };
  const nameEl = document.getElementById('displayName');
  const plaque = document.getElementById('certPlaque').getBoundingClientRect();
  const aliasInput = document.getElementById('aliasInput');
  return {
    displayName: r('#displayName'), nameText: nameEl?.textContent || '',
    nameVisible: nameEl && !nameEl.hidden,
    nameScrollW: nameEl ? nameEl.scrollWidth : null, nameClientW: nameEl ? nameEl.clientWidth : null,
    aliasInputValue: aliasInput ? aliasInput.value : null,
    status: r('#aliasStatus'), linkLine: r('.link-line'), mailLine: r('.mail-line'),
    aliasWrap: r('.alias-field-wrapper'), enterBtn: r('#enterBtn'),
    enterBorder: (() => { const el = document.getElementById('enterBtn');
      return el ? getComputedStyle(el).borderColor : null; })(),
    plaque: {x: Math.round(plaque.x), y: Math.round(plaque.y), w: Math.round(plaque.width), h: Math.round(plaque.height)},
    viewport: {w: innerWidth, h: innerHeight},
  };
}"""

CERT_SIM_JS = """() => {
  // Mirror the page's own 'own' (welcome-back) DOM: certified plaque, name
  // seated, entry retired, link/mail lines + regalia shown. Registry not involved.
  const plaque = document.getElementById('certPlaque');
  const seal = document.getElementById('certSeal');
  const nameEl = document.getElementById('displayName');
  const wrap = document.querySelector('.alias-field-wrapper');
  const lines = document.querySelector('.cert-lines');
  const reg = document.getElementById('certRegalia');
  const noEl = document.getElementById('certNoValue');
  const cd = document.getElementById('certDate');
  if (seal) seal.classList.add('stamped');
  if (plaque) plaque.classList.add('is-certified');
  if (nameEl) { nameEl.textContent = 'Shawn'; nameEl.hidden = false; }
  if (wrap) wrap.style.display = 'none';
  if (lines) lines.hidden = false;
  const link = document.getElementById('displayLink'); if (link) link.textContent = 'shawn.nayanet.app';
  const mail = document.getElementById('displayMail'); if (mail) mail.textContent = 'shawn@nayanet.app';
  if (reg) reg.hidden = false;
  if (noEl) noEl.textContent = '000927';
  if (cd) cd.textContent = 'Certified';
  const st = document.getElementById('aliasStatus');
  if (st) { st.setAttribute('data-state', 'own'); st.textContent = 'This Smart Name is yours — welcome back.'; }
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect();
    return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height),
      cx: Math.round(b.x + b.width/2), bottom: Math.round(b.bottom)}; };
  const plaqueB = plaque.getBoundingClientRect();
  return {
    regaliaText: reg ? reg.innerText : null,
    emblem: r('#certEmblem'), infoBtn: r('#certInfoBtn'), footRow: r('.cert-foot-row'),
    enterBtn: r('#enterBtn'), name: r('#displayName'), status: r('#aliasStatus'),
    plaque: {w: Math.round(plaqueB.width), h: Math.round(plaqueB.height), bottom: Math.round(plaqueB.bottom)},
    viewportH: innerHeight,
    scrollW: document.documentElement.scrollWidth, clientW: document.documentElement.clientWidth,
    docScrollH: document.documentElement.scrollHeight,
  };
}"""

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=EXE, args=['--no-sandbox'], proxy=PROXY)
    for name, w, h in [('phone', 390, 844), ('desk', 1440, 900)]:
        ctx = browser.new_context(viewport={'width': w, 'height': h})
        pg = ctx.new_page()
        errs, fails = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: fails.append(r.url[:120]))
        pg.goto(BASE + '/identity.html', wait_until='networkidle', timeout=60000)
        pg.wait_for_timeout(1500)
        m = pg.evaluate(REST_JS)
        m['pageErrors'] = errs; m['failedReqs'] = fails
        LOG[name] = m
        # --- timed spin evidence: orbit angle at t=0, +10s, +20s; seal clips ---
        orbit_t = {}
        seal_box = pg.evaluate("() => { const b = document.querySelector('.cert-seal-wrap').getBoundingClientRect(); return {x: b.x, y: b.y, width: b.width, height: b.height}; }")
        clip = {'x': max(0, seal_box['x'] - 30), 'y': max(0, seal_box['y'] - 30),
                'width': seal_box['width'] + 60, 'height': seal_box['height'] + 60}
        for label, wait in [('t0', 0), ('t10', 10000), ('t20', 10000)]:
            if wait:
                pg.wait_for_timeout(wait)
            tr = pg.evaluate("() => getComputedStyle(document.querySelector('.cert-seal-orbit')).transform")
            img_tr = pg.evaluate("() => getComputedStyle(document.getElementById('certSealImg')).transform")
            orbit_t[label] = {'orbitAngle': angle_from_matrix(tr), 'orbitTransform': tr,
                              'imgAngle': angle_from_matrix(img_tr), 'imgUpright': angle_from_matrix(img_tr) == 0.0}
            pg.screenshot(path=os.path.join(HERE, f'cf5-{name}-seal-{label}.png'), clip=clip)
        m['orbitTimed'] = orbit_t
        m['orbitSpinning'] = (orbit_t['t0']['orbitAngle'] != orbit_t['t10']['orbitAngle']
                              and orbit_t['t10']['orbitAngle'] != orbit_t['t20']['orbitAngle'])
        pg.screenshot(path=os.path.join(HERE, f'cf5-{name}-rest.png'))
        # --- fresh claim form: type Shawn ---
        pg.fill('#aliasInput', 'Shawn')
        pg.wait_for_timeout(1500)
        LOG[name]['typing'] = pg.evaluate(TYPE_JS)
        pg.screenshot(path=os.path.join(HERE, f'cf5-{name}-typing.png'))
        # --- privacy panel ---
        pg.click('#certInfoBtn')
        pg.wait_for_timeout(600)
        pv = pg.evaluate("""() => { const v = document.getElementById('certPrivacyView');
          const b = v.getBoundingClientRect();
          return {hidden: v.hidden, x: Math.round(b.x), y: Math.round(b.y),
            w: Math.round(b.width), h: Math.round(b.height), text: v.innerText.slice(0, 500)}; }""")
        LOG[name]['privacyOpen'] = pv
        pg.screenshot(path=os.path.join(HERE, f'cf5-{name}-privacy.png'))
        pg.click('#certPrivacyClose')
        pg.wait_for_timeout(400)
        LOG[name]['privacyClosedHidden'] = pg.evaluate("() => document.getElementById('certPrivacyView').hidden")
        # --- certified-layout simulation (welcome-back shape, big emblem fit) ---
        LOG[name]['certSim'] = pg.evaluate(CERT_SIM_JS)
        pg.screenshot(path=os.path.join(HERE, f'cf5-{name}-certsim.png'))
        pg.close(); ctx.close()
    browser.close()
json.dump(LOG, open(os.path.join(HERE, 'cf5-probe-log.json'), 'w'), indent=2)
print(json.dumps(LOG, indent=2))
print('PROBE DONE')
