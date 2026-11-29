"""FIX3 CERTIFICATE — baseline measurement on the CURRENT staged bytes (fix2 base).
Reproduces the taken state exactly as in Shawn's screenshot (typed alias + taken)
and the certified state via class-driven DOM state (same CSS the stamp uses).
Measures: name rect vs plaque/dtile rects, privacy vs plaque bottom, stone/crest
overlap, cert number / Smart Link / ID wholeness. No identities created, no claims.
"""
import json, sys
from playwright.sync_api import sync_playwright

BASE = 'https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev'
OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix3-certificate/evidence'

MEASURE_JS = """() => {
  const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
    return {x: Math.round(b.x*10)/10, y: Math.round(b.y*10)/10, w: Math.round(b.width*10)/10,
            h: Math.round(b.height*10)/10, bottom: Math.round(b.bottom*10)/10, right: Math.round(b.right*10)/10}; };
  const inter = (a, b) => { if (!a || !b) return null;
    const x = Math.max(0, Math.min(a.right, b.right) - Math.max(a.x, b.x));
    const y = Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.y, b.y));
    return {w: Math.round(x*10)/10, h: Math.round(y*10)/10, area: Math.round(x*y*10)/10}; };
  const q = (s) => document.querySelector(s);
  const qa = (s) => Array.from(document.querySelectorAll(s));
  const name = r(q('#displayName'));
  const plaque = r(q('#certLiveDate'));
  const dtiles = qa('#certLiveDate .dtile').map(r);
  const input = r(q('#aliasInput'));
  const card = r(q('#certPlaque'));
  const face = r(q('.identity-face'));
  const privacy = r(q('.cert-privacy'));
  const benefit = r(q('.cert-benefit'));
  const claim = r(q('.cert-claim'));
  const stone = r(q('.frame-stone'));
  const crests = qa('.corner-crest').map(r);
  const regalia = r(q('#certRegalia'));
  const certNo = (q('#certNoValue')||{textContent:null}).textContent;
  const link = (q('#displayLink')||{textContent:null}).textContent;
  const mail = (q('#displayMail')||{textContent:null}).textContent;
  const status = q('#aliasStatus');
  const vis = (el) => { if (!el) return false; const cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && el.getBoundingClientRect().height > 0; };
  return {
    viewport: {w: innerWidth, h: innerHeight},
    docScroll: {scrollH: document.documentElement.scrollHeight, scrollW: document.documentElement.scrollWidth,
                clientH: document.documentElement.clientHeight},
    faceScroll: {scrollH: face ? (q('.identity-face').scrollHeight) : null, clientH: face ? q('.identity-face').clientHeight : null},
    name, nameVisible: vis(q('#displayName')), nameText: (q('#displayName')||{textContent:''}).textContent,
    plaque, dtiles, input, card, face, privacy, benefit, claim, stone, crests, regalia,
    certNo, link, mail, statusText: status ? status.textContent : null, statusState: status ? status.getAttribute('data-state') : null,
    nameVsPlaque: inter(name, plaque),
    nameVsTiles: dtiles.map(t => inter(name, t)),
    privacyInsideCard: card && privacy ? Math.round((card.bottom - privacy.bottom)*10)/10 : null,
    privacyVsStone: inter(privacy, stone),
    privacyVsCrests: crests.map(c => inter(privacy, c)),
    benefitVsCrests: crests.map(c => inter(benefit, c)),
    claimVsCrests: crests.map(c => inter(claim, c)),
    nameFontPx: q('#displayName') ? getComputedStyle(q('#displayName')).fontSize : null,
    seal: r(q('#certSeal')), jewels: r(q('.cert-jewels')), title: r(q('.cert-title')),
    certifies: r(q('.cert-certifies')), headZone: r(q('.face-head')), centerZone: r(q('.face-center')),
    footZone: r(q('.face-foot')), status: r(q('#aliasStatus')), enterBtn: r(q('#enterBtn')),
    lines: r(q('.cert-lines')), lineLink: r(q('.link-line')), lineMail: r(q('.mail-line')),
    linkOverflow: (() => { const el = q('#displayLink'); return el ? (el.scrollWidth > el.clientWidth) : null; })(),
    mailOverflow: (() => { const el = document.querySelector('#displayMail'); return el ? (el.scrollWidth > el.clientWidth) : null; })(),
    nameLines: (() => { const el = q('#displayName'); if (!el) return null; const cs = getComputedStyle(el); return {h: el.getBoundingClientRect().height, fontPx: parseFloat(cs.fontSize), lineH: parseFloat(cs.lineHeight)}; })(),
    plaqueBottomToNameTop: (plaque && name) ? Math.round((name.y - plaque.bottom)*10)/10 : null,
    plaqueBottomToInputTop: (plaque && input) ? Math.round((input.y - plaque.bottom)*10)/10 : null,
    privacyFontPx: q('.cert-privacy') ? getComputedStyle(q('.cert-privacy')).fontSize : null,
    pageErrors: window.__pageErrors || []
  };
}"""

def set_taken(pg):
    pg.fill('#aliasInput', 'shawn', timeout=15000)
    pg.wait_for_timeout(2500)  # let the (failing) registry check settle to unknown
    pg.evaluate("() => { setAliasState('taken', 'shawn'); }")
    pg.wait_for_timeout(600)

def set_available(pg):
    pg.fill('#aliasInput', 'fix3probe1', timeout=15000)
    pg.wait_for_timeout(2500)
    pg.evaluate("() => { setAliasState('available', 'fix3probe1'); }")
    pg.wait_for_timeout(600)

def set_certified(pg):
    pg.evaluate("""() => {
      const plaque = document.getElementById('certPlaque');
      plaque.classList.add('is-certified');
      const nm = document.getElementById('displayName');
      nm.textContent = 'Shawn'; nm.hidden = false;
      const ln = document.querySelector('.cert-lines'); ln.hidden = false;
      document.getElementById('displayLink').textContent = 'shawn.nayanet.app';
      document.getElementById('displayMail').textContent = 'shawn';
      const wrap = document.getElementById('certRegalia'); wrap.hidden = false;
      document.getElementById('certNoValue').textContent = '000932';
      document.getElementById('certDate').textContent = 'Certified \\u00b7 November 28, 2026';
    }""")
    pg.wait_for_timeout(600)

def set_taken_long(pg):
    pg.fill('#aliasInput', 'alexanderthegreat', timeout=15000)
    pg.wait_for_timeout(2500)
    pg.evaluate("() => { setAliasState('taken', 'alexanderthegreat'); }")
    pg.wait_for_timeout(600)

SETTERS = {'taken': set_taken, 'available': set_available, 'certified': set_certified, 'taken-long': set_taken_long}

def run(pg, width, height, state, tag):
    ctx = pg.context
    pg.set_viewport_size({'width': width, 'height': height})
    pg.goto(BASE + '/identity.html', timeout=120000, wait_until='domcontentloaded')
    pg.wait_for_timeout(4000)
    SETTERS[state](pg)
    m = pg.evaluate(MEASURE_JS)
    m['state'] = state; m['tag'] = tag
    pg.screenshot(path=f'{OUT}/fix3c-{tag}-{state}.png')
    print(f"--- {tag} {state} {width}x{height} ---")
    print(' name:', m['name'], 'visible:', m['nameVisible'], 'font:', m['nameFontPx'])
    print(' plaque:', m['plaque'])
    print(' nameVsPlaque:', m['nameVsPlaque'], ' nameVsTiles:', m['nameVsTiles'])
    print(' privacy bottom vs card bottom (inside +):', m['privacyInsideCard'], ' privacy:', m['privacy'])
    print(' privacyVsStone:', m['privacyVsStone'])
    print(' privacyVsCrests:', m['privacyVsCrests'], ' benefitVsCrests:', m['benefitVsCrests'])
    print(' docScrollH:', m['docScroll']['scrollH'], 'clientH:', m['docScroll']['clientH'],
          ' faceScrollH:', m['faceScroll']['scrollH'], 'faceClientH:', m['faceScroll']['clientH'])
    print(' certNo:', m['certNo'], 'link:', m['link'], 'mail:', m['mail'], 'status:', m['statusState'], repr(m['statusText']))
    print(' plaqueBottom->nameTop:', m.get('plaqueBottomToNameTop'), ' plaqueBottom->inputTop:', m.get('plaqueBottomToInputTop'), ' seal:', m.get('seal'), ' headZone:', m.get('headZone'))
    print(' nameLines:', m.get('nameLines'), ' linkOverflow:', m.get('linkOverflow'), ' mailOverflow:', m.get('mailOverflow'))
    print(' enterBtn:', m.get('enterBtn'), ' lines:', m.get('lines'))
    print(' errors:', m['pageErrors'])
    return m

results = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--ignore-certificate-errors'],
                          proxy={'server': 'http://127.0.0.1:18080'})
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: pg.evaluate(f"() => {{ (window.__pageErrors = window.__pageErrors || []).push(String({json.dumps(str(e))})); }}"))
    for (w, h, tag) in [(390, 844, '390x844'), (1440, 900, '1440x900'), (390, 700, '390x700'),
                        (1440, 800, '1440x800'), (1868, 900, '1868x900'), (1440, 750, '1440x750')]:
        for state in ['taken', 'available', 'certified', 'taken-long']:
            results.append(run(pg, w, h, state, tag))
    ctx.close(); b.close()
json.dump(results, open(f'{OUT}/fix3c-measure.json', 'w'), indent=1)
print('DONE fix3 measurement')
