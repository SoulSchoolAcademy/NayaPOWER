# Debug: why the pricing sheet does not jump up on See-my-world.
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
with sync_playwright() as pw:
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    ctx = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
    pp = ctx.new_page()
    errs = []
    pp.on("pageerror", lambda e: errs.append(str(e)))
    pp.add_init_script("""
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
      localStorage.setItem('nayanet_smart_identities', JSON.stringify([{alias:'shawn',name:'Shawn'},{alias:'friend',name:'Friend'}]));
    """)
    pp.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_timeout(2000)
    for _ in range(30):
        if pp.evaluate("() => !document.getElementById('fpWalkEnd').hidden"):
            break
        try:
            pp.locator("#bdSingle #fpWalkNext").click(timeout=2000)
        except Exception:
            break
        pp.wait_for_timeout(250)
    pp.wait_for_selector("#fpWalkEnd:not([hidden])", timeout=20000)
    print("end reached; showPricing type:", pp.evaluate("() => typeof (window.bdPhone && window.bdPhone.showPricing)"))
    print("sheet hidden before:", pp.evaluate("() => document.getElementById('fpWalkPricingSheet').hidden"))
    print("world btn rect:", pp.evaluate("() => { const r = document.getElementById('fpWalkWorld').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }"))
    pp.locator("#fpWalkWorld").click()
    pp.wait_for_timeout(600)
    print("sheet hidden after click:", pp.evaluate("() => document.getElementById('fpWalkPricingSheet').hidden"))
    print("sheet rect:", pp.evaluate("() => { const r = document.getElementById('fpWalkPricingSheet').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }"))
    print("phone rect:", pp.evaluate("() => { const r = document.querySelector('#bdEndPhone .bd-phone').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }"))
    print('sheet innerText:', repr(pp.evaluate("() => document.getElementById('fpWalkPricingSheet').innerText")))
    print("direct showPricing() call:")
    pp.evaluate("() => window.bdPhone.showPricing()")
    pp.wait_for_timeout(300)
    print("sheet hidden after direct call:", pp.evaluate("() => document.getElementById('fpWalkPricingSheet').hidden"))
    print("pageerrors:", errs)
    pp.screenshot(path="/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix5/maker/evidence/debug-fix5-sheet.png")
    b.close()
