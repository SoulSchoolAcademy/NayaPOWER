# Portal returning-view probe (fix3): "This is me" is now visible (fix2
# checker defect 2). Seed the fix2 eye identity, reload, and measure:
# scrollH == viewport, greeting + "This is me" + Jump all in frame,
# "This is me" tap lands on staged /identity.html.
import sys, json
from playwright.sync_api import sync_playwright
URL = 'https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/'
OUT = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix3-certificate/evidence'
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = int(sys.argv[2]) if len(sys.argv) > 2 else 844
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--ignore-certificate-errors'],
                          proxy={'server': 'http://127.0.0.1:18080'})
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2,
                        is_mobile=(W <= 480), has_touch=(W <= 480))
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL, timeout=60000, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { localStorage.setItem('nayanet_smart_alias','eyewalk1129'); localStorage.setItem('nayanet_smart_name','eyewalk1129'); localStorage.setItem('nayanet_smart_cert','000932'); }")
    pg.reload(timeout=60000, wait_until='load')
    pg.wait_for_timeout(2500)
    info = pg.evaluate("""() => {
      const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        return {x:+b.x.toFixed(1), y:+b.y.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1),
          bottom:+b.bottom.toFixed(1), right:+b.right.toFixed(1),
          visible: b.width > 0 && b.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden'}; };
      const thisIsMe = document.getElementById('thisIsMeLine');
      const jump = document.getElementById('jumpBackIn');
      const greet = document.getElementById('returningGreet');
      const agree = Array.from(document.querySelectorAll('a')).find(a => (a.textContent||'').includes('Read the agreement'));
      return {
        vw: window.innerWidth, vh: window.innerHeight,
        scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
        bodyClass: document.body.className,
        greet: greet ? {text: greet.textContent.trim(), rect: r(greet)} : null,
        thisIsMe: thisIsMe ? {text: thisIsMe.textContent.trim().slice(0,80), rect: r(thisIsMe),
          href: thisIsMe.tagName === 'A' ? thisIsMe.href : (thisIsMe.querySelector('a')||{}).href || null} : null,
        jump: jump ? {text: (jump.textContent||'').trim().slice(0,60), rect: r(jump)} : null,
        agreeLink: agree ? {text: agree.textContent.trim().slice(0,60), rect: r(agree), href: agree.href} : null,
      };
    }""")
    print(json.dumps(info, indent=1))
    print('ERRORS:', errs)
    pg.screenshot(path=f'{OUT}/fix3c-portal-{W}x{H}-returning.png', full_page=False)
    # Tap "This is me" and record where it lands.
    try:
        pg.click('#thisIsMeLine', timeout=5000)
        pg.wait_for_timeout(2500)
        print('AFTER TAP url:', pg.url)
        pg.screenshot(path=f'{OUT}/fix3c-portal-{W}x{H}-after-thisisme.png', full_page=False)
    except Exception as e:
        print('TAP FAILED:', e)
    b.close()
print('DONE portal returning', W, H)
