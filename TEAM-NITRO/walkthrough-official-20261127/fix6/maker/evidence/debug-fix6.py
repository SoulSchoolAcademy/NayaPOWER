# FIX6 debug probe — ball depress + step order, against current staging.
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
PICS = {"connect","motto","vision","goal","mission","love","dontlove","thing","promise","gift","benefit","unique","work","values_stand"}
with sync_playwright() as pw:
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    ctx = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
    pp = ctx.new_page()
    pp.add_init_script("""
      localStorage.setItem('nayanet_smart_alias', 'shawn');
      localStorage.setItem('nayanet_smart_name', 'Shawn');
      localStorage.setItem('nayanet_smart_identities', JSON.stringify([{alias:'shawn',name:'Shawn'},{alias:'friend',name:'Friend'}]));
    """)
    pp.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_timeout(2000)
    # replicate probe-fix6 pre-steps exactly: cascade + type-in + reads + screenshot
    pp.select_option('[data-fid="country"]', "canada"); pp.wait_for_timeout(400)
    pp.select_option('[data-fid="province"]', "ontario"); pp.wait_for_timeout(400)
    pp.select_option('[data-fid="city"]', "__other"); pp.wait_for_timeout(400)
    pp.fill('[data-fid="city-other"]', "Springfield"); pp.wait_for_timeout(400)
    print("gold:", pp.evaluate("() => getComputedStyle(document.querySelector('[data-fid=\"city-other\"]')).borderColor"))
    pp.screenshot(path="dbg-cascade.png")
    # --- ball depress debug ---
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    print("ball box:", box, "centre:", cx, cy)
    print("elementFromPoint at centre:", pp.evaluate("() => { const el = document.elementFromPoint(%d, %d); return el ? (el.tagName + '.' + el.className + '#' + el.id) : 'null'; }" % (cx, cy)))
    pp.mouse.move(cx, cy); pp.wait_for_timeout(100)
    pp.mouse.down(); pp.wait_for_timeout(200)
    print("while down: ball :active =", pp.evaluate("() => document.querySelector('#bdSingle .bd-ball').matches(':active')"))
    print("while down: jewel transform =", pp.evaluate("() => getComputedStyle(document.querySelector('#bdSingle .bd-ball-jewel')).transform"))
    print("while down: activeElement =", pp.evaluate("() => document.activeElement ? document.activeElement.tagName + '.' + document.activeElement.className : 'null'"))
    pp.mouse.up()
    print("after up: jewel transform =", pp.evaluate("() => getComputedStyle(document.querySelector('#bdSingle .bd-ball-jewel')).transform"))
    # --- step order debug ---
    def key():
        return pp.evaluate("() => (document.querySelector('#bdSingle .bd-phone')||{}).getAttribute('data-key')")
    def ball_click():
        box2 = pp.locator("#bdSingle .bd-ball").bounding_box()
        if not box2:
            return False
        pp.mouse.click(box2["x"] + box2["width"] / 2, box2["y"] + box2["height"] / 2)
        return True
    seen = []
    for i in range(50):
        k = key()
        if k is None or pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"):
            break
        seen.append(k)
        if not ball_click():
            print("ball gone at step", k); break
        pp.wait_for_timeout(250)
        if k in PICS:
            if not ball_click():
                print("ball gone at pic step", k, "second tap"); break
            pp.wait_for_timeout(250)
    print("seen (%d):" % len(seen), seen)
    print("end visible:", pp.evaluate("() => !document.getElementById('bdEndPhone').hidden"))
    b.close()
print("DONE")
