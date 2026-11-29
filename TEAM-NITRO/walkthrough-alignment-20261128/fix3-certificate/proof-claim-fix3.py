# Real claim end-to-end (fix3): fresh alias fix3claim1 at 390x844.
# Flow from fix2 proof-cert6: goto identity?name=&alias=, fill, click
# ENTER, wait for the walkthrough redirect, come back to the identity
# page, and read the stored cert + the CERTIFIED paint. Then measure
# the real certified layout: name rect vs plaque rect (must be 0).
import json
from playwright.sync_api import sync_playwright
BASE = 'https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev'
ALIAS = 'fix3claim1'
OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix3-certificate/evidence'
R = {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--ignore-certificate-errors'],
                          proxy={'server': 'http://127.0.0.1:18080'})
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + f'/identity.html?name={ALIAS}&alias={ALIAS}', timeout=120000, wait_until='domcontentloaded')
    pg.wait_for_timeout(5000)
    pg.fill('#aliasInput', ALIAS, timeout=15000)
    pg.wait_for_timeout(3000)
    R['status-before-enter'] = pg.evaluate("() => (document.querySelector('.alias-status')||{textContent:''}).textContent.trim()")
    pg.click('#enterBtn', timeout=15000)
    dest = None
    for _ in range(60):
        pg.wait_for_timeout(1500)
        if 'walkthrough' in pg.url:
            dest = pg.url
            break
    R['destination'] = dest
    print('DESTINATION:', dest)
    pg.goto(BASE + f'/identity.html?name={ALIAS}&alias={ALIAS}', timeout=120000, wait_until='domcontentloaded')
    pg.wait_for_timeout(6000)
    R['cert-after-back'] = pg.evaluate("""() => {
      const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
        return {x:+b.x.toFixed(1), y:+b.y.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1), bottom:+b.bottom.toFixed(1)}; };
      const inter = (a, b) => { if (!a || !b) return 0;
        const w = Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x));
        const h = Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
        return +(w * h).toFixed(1); };
      const name = r(document.getElementById('displayName'));
      const plaque = r(document.getElementById('certLiveDate'));
      const tiles = Array.from(document.querySelectorAll('.dtile, [class*=dtile]')).map(r).filter(Boolean);
      return {
        url: location.href,
        storedCert: localStorage.getItem('nayanet_smart_cert'),
        storedName: localStorage.getItem('nayanet_smart_name'),
        storedAlias: localStorage.getItem('nayanet_smart_alias'),
        certNoShown: (document.getElementById('certNoValue') || {textContent: null}).textContent,
        regaliaHidden: (document.getElementById('certRegalia') || {hidden: null}).hidden,
        heroName: (document.getElementById('displayName') || {textContent: null}).textContent,
        plaqueClass: (document.getElementById('certLiveDate') || {className: ''}).className,
        nameRect: name, plaqueRect: plaque,
        nameVsPlaque: inter(name, plaque),
        nameVsTiles: tiles.map(t => inter(name, t)),
        privacyInsideCard: (() => { const pr = r(document.querySelector('.cert-privacy'));
          const cd = r(document.querySelector('.identity-pro-card'));
          return (pr && cd) ? +(cd.bottom - pr.bottom).toFixed(1) : null; })(),
      };
    }""")
    print('CERT-AFTER-BACK:'); print(json.dumps(R['cert-after-back'], indent=1))
    print('ERRORS:', errs)
    pg.screenshot(path=f'{OUT}/fix3c-cert-390-claimed.png', full_page=False)
    json.dump(R, open(f'{OUT}/proof-claim-fix3.json', 'w'), indent=1)
    ctx.close()
    b.close()
print('DONE proof-claim-fix3')
