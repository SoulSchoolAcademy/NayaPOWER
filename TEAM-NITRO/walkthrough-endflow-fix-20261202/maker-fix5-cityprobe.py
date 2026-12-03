#!/usr/bin/env python3
"""TEAM3 FIX4 maker rendered proof — the city field, on the REACHED surface.
Fresh citizen, phone 390x844, Chromium via the proven forwarder route.
Drives entrance -> identity -> walk, picks country=Canada then
province=Ontario on the location board, and samples the rendered DOM
repeatedly: province value must PERSIST (the fix3 wipe) and a visible
city select with Toronto in its options must APPEAR. Then picks
city=Toronto and samples again. Screenshots are the proof."""
import sys, json, os
sys.path.insert(0, '/home/hatch/.local/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

URL = 'https://official-walkthrough-endflow-fix1.nayapower.workers.dev/'
OUT = '/home/hatch/workspace/team-nitro/walkthrough-endflow-fix-20261202/maker-fix5-evidence'
os.makedirs(OUT, exist_ok=True)
NAME = 'Endflow Fix5 Probe'; ALIAS = 'endflowfix5probe1203'

STATE_JS = """() => {
  const vis = e => !!(e.offsetParent !== null || e.getClientRects().length);
  const inputs = [...document.querySelectorAll('input,textarea,select')].filter(vis).map(e=>({fid:e.getAttribute('data-fid')||e.name||e.id||'', type:e.tagName==='SELECT'?'select':(e.type||e.tagName), val:(e.value||'').slice(0,40), opts:e.tagName==='SELECT'?[...e.options].map(o=>o.value):undefined}));
  const cityEl = document.querySelector('select[data-fid="city"]');
  const cityWrap = cityEl ? cityEl.closest('.bd-field') : null;
  return {text:(document.body.innerText||'').slice(0,700), inputs, url: location.href,
    city: cityEl ? {exists:true, visible: vis(cityEl), hidden: cityEl.hidden,
      wrapHidden: cityWrap ? cityWrap.classList.contains('bd-cascade-hidden') : null,
      opts:[...cityEl.options].map(o=>o.value), val: cityEl.value} : {exists:false}};
}"""
log = []
def L(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); log.append(s)

result = {'alias': ALIAS, 'samples_after_province': [], 'city_appears': False,
          'province_persists': False, 'city_chosen': False, 'errors': []}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',
                          args=['--no-sandbox', '--disable-gpu'],
                          proxy={'server': 'http://127.0.0.1:18080', 'bypass': '127.0.0.1,localhost'})
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, ignore_https_errors=True)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: result['errors'].append(str(e)[:160]))
    pg.goto(URL, wait_until='load', timeout=120000); pg.wait_for_timeout(6000)
    try:
        nm = pg.locator('input[placeholder*="name" i], input[name*=name i]').first
        if nm.count(): nm.fill(NAME); L('filled name entrance')
    except Exception as e: L('name fill err', str(e)[:120])
    try:
        pg.locator('text=/Enter NayaNET/i').first.click(timeout=8000, no_wait_after=True)
        pg.wait_for_timeout(5000)
        try: pg.wait_for_load_state('load', timeout=30000)
        except Exception: pass
        pg.wait_for_timeout(3000); L('clicked Enter NayaNET ->', pg.url)
    except Exception as e: L('enter click err', str(e)[:160])
    # identity: fill alias, ENTER
    try:
        al = pg.locator('[data-fid="aliasInput"], input[placeholder*="alias" i]').first
        if al.count(): al.fill(ALIAS); L('filled alias')
        pg.locator('text=/^ENTER$/').first.click(timeout=8000, no_wait_after=True)
        pg.wait_for_timeout(5000); L('identity ENTER ->', pg.url)
    except Exception as e: L('identity err', str(e)[:160])

    done = False
    for step in range(30):
        try: st = pg.evaluate(STATE_JS)
        except Exception:
            pg.wait_for_timeout(3000)
            try: st = pg.evaluate(STATE_JS)
            except Exception as e2: L('evaluate failed', str(e2)[:120]); break
        fids = {i['fid']: i for i in st['inputs']}
        L(f"--- STEP {step} fids={list(fids)} city={st['city']}")
        if 'country' in fids:
            if not fids['country']['val']:
                pg.locator('[data-fid="country"]').first.select_option('canada')
                pg.wait_for_timeout(1200); L('selected country canada'); continue
            if 'province' in fids and not fids['province']['val']:
                pg.locator('[data-fid="province"]').first.select_option('ontario')
                pg.wait_for_timeout(1000); L('selected province ontario')
                # THE PROOF: repeated rendered samples after province chosen
                for s in range(5):
                    ss = pg.evaluate(STATE_JS)
                    sf = {i['fid']: i for i in ss['inputs']}
                    rec = {'sample': s, 'province_val': (sf.get('province') or {}).get('val'),
                           'country_val': (sf.get('country') or {}).get('val'), 'city': ss['city']}
                    result['samples_after_province'].append(rec); L('SAMPLE', json.dumps(rec)[:400])
                    if s == 1:
                        pg.screenshot(path=f'{OUT}/maker-fix4-city-390.png'); L('screenshot maker-fix4-city-390.png')
                    pg.wait_for_timeout(900)
                good = [r for r in result['samples_after_province']
                        if r['city'].get('exists') and r['city'].get('visible')
                        and not r['city'].get('wrapHidden') and 'toronto' in (r['city'].get('opts') or [])]
                result['city_appears'] = len(good) >= 3
                result['province_persists'] = all(r['province_val'] == 'ontario' for r in result['samples_after_province'])
                if result['city_appears']:
                    pg.locator('[data-fid="city"]').first.select_option('toronto')
                    pg.wait_for_timeout(1000)
                    ss = pg.evaluate(STATE_JS)
                    sf = {i['fid']: i for i in ss['inputs']}
                    result['city_chosen'] = (sf.get('city') or {}).get('val') == 'toronto' and (sf.get('province') or {}).get('val') == 'ontario'
                    L('after city pick:', json.dumps({'city': (sf.get('city') or {}).get('val'), 'province': (sf.get('province') or {}).get('val')}))
                    pg.screenshot(path=f'{OUT}/maker-fix4-city-chosen-390.png'); L('screenshot maker-fix4-city-chosen-390.png')
                done = True; break
            if 'province' in fids and fids['province']['val'] and st['city'].get('exists'):
                done = True; break
        # advance welcome boards via the ball
        adv = False
        for sel in ['#fpCircleN', '.bd-ball', '[class*=ball]']:
            try:
                loc = pg.locator(sel).first
                if loc.count() and loc.is_visible():
                    loc.click(timeout=3000, no_wait_after=True); pg.wait_for_timeout(2200)
                    L('advanced via', sel); adv = True; break
            except Exception: pass
        if not adv: pg.wait_for_timeout(1200)
    result['reached_location_board'] = done
    json.dump(result, open(f'{OUT}/cityprobe.json', 'w'), indent=1)
    json.dump(log, open(f'{OUT}/cityprobe.log.json', 'w'), indent=1)
    b.close()
print('FIX4 CITY PROBE:', json.dumps({k: result[k] for k in ('city_appears', 'province_persists', 'city_chosen', 'reached_location_board')}))
print('pageerrors:', len(result['errors']), result['errors'][:3])
