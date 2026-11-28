# FIX8 maker probe B — D3 favourites + city gold + mic, direct walk URL (alias shawn).
import sys
from playwright.sync_api import sync_playwright
BASE = "https://official-walkthrough-staging.nayapower.workers.dev"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/evidence/"
results = []
def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""), flush=True)
def key(pp):
    return pp.evaluate("() => { const el = document.querySelector('#bdSingle .bd-phone'); return el ? el.getAttribute('data-key') : null; }")
def end_visible(pp):
    return pp.evaluate("() => { const e=document.getElementById('bdEndPhone'); return e ? !e.hidden : false; }")
def ball(pp):
    box = pp.locator("#bdSingle .bd-ball").bounding_box()
    if not box: return False
    pp.mouse.click(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
    return True
def wait_key_change(pp, k0, timeout_ms=9000):
    for _ in range(int(timeout_ms/250)):
        if end_visible(pp) or key(pp) != k0: return True
        pp.wait_for_timeout(250)
    return False
def advance(pp):
    k0 = key(pp)
    if not ball(pp): return key(pp)
    pp.wait_for_timeout(600)
    if wait_key_change(pp, k0): return 'END' if end_visible(pp) else key(pp)
    if not ball(pp): return key(pp)
    pp.wait_for_timeout(600)
    wait_key_change(pp, k0)
    return 'END' if end_visible(pp) else key(pp)
def goto_step(pp, target):
    for _ in range(60):
        if end_visible(pp): return key(pp) == target
        if key(pp) == target: return True
        if advance(pp) == 'END': return False
    return key(pp) == target

with sync_playwright() as pw:
    b = pw.chromium.launch(proxy={"server": "http://127.0.0.1:18080"})
    errs = []
    ctx = b.new_context(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
    pp = ctx.new_page()
    pp.on("pageerror", lambda e: errs.append(str(e)))
    pp.add_init_script("localStorage.setItem('nayanet_smart_alias','shawn'); localStorage.setItem('nayanet_smart_name','Shawn');")
    pp.goto(BASE + "/?walk=1&name=Shawn&alias=shawn", wait_until="domcontentloaded", timeout=120000)
    pp.wait_for_selector("#bdSingle .bd-phone[data-key]", timeout=15000)
    pp.wait_for_timeout(1000)
    # ---- City gold on the live step ----
    check("at live step", key(pp) == "live", key(pp))
    pp.wait_for_timeout(2600)  # let pic reveal settle; input phase via ball
    ball(pp); pp.wait_for_timeout(800)
    # country -> Canada
    pp.select_option("#bdSingle select#country, #bdSingle [data-fid='country'] select", "canada") if False else None
    # generic: find selects in order on the live step and set by label
    sel = pp.evaluate("""() => {
      const sels=[...document.querySelectorAll('#bdSingle select')];
      return sels.map(s=>({id:s.id, name:s.name, fid:s.closest('[data-fid]')?s.closest('[data-fid]').dataset.fid:null,
        opts:[...s.options].map(o=>o.value).slice(0,6)})); }""")
    print("LIVE SELECTS:", sel, flush=True)
    def pick(fid, value):
        pp.evaluate("""([fid, value]) => {
          const host=document.querySelector('#bdSingle [data-fid="'+fid+'"]');
          const s=host?host.querySelector('select'):null;
          if(!s) return false; s.value=value; s.dispatchEvent(new Event('change',{bubbles:true})); s.dispatchEvent(new Event('input',{bubbles:true})); return true; }""", [fid, value])
        pp.wait_for_timeout(500)
    pick("country", "canada")
    pick("province", "ontario")
    # city: choose Other... then type
    city = pp.evaluate("""() => {
      const host=document.querySelector('#bdSingle [data-fid="city"]');
      const s=host?host.querySelector('select'):null;
      if(!s) return null;
      const other=[...s.options].find(o=>/other/i.test(o.text));
      if(other){ s.value=other.value; s.dispatchEvent(new Event('change',{bubbles:true})); }
      return {val:s.value, other:other?other.value:null}; }""")
    print("CITY:", city, flush=True)
    pp.wait_for_timeout(600)
    lit = pp.evaluate("""() => {
      const host=document.querySelector('#bdSingle [data-fid="city"]');
      const inp=host?host.querySelector('input'):null;
      if(!inp) return {found:false};
      const cs=getComputedStyle(inp);
      return {found:true, lit:getComputedStyle(host).getPropertyValue('--lit') || getComputedStyle(inp).getPropertyValue('--lit'),
        border:cs.borderColor, boxShadow:cs.boxShadow.slice(0,80)}; }""")
    print("CITY LIT:", lit, flush=True)
    check("City type-in lights GOLD", (lit.get("lit") or "").strip() in ("#d4a017", "rgb(212, 160, 23)"), lit)
    pp.screenshot(path=OUT+"fix8-390-city-gold.png")
    # ---- D3 favourites ----
    check("reached favorites", goto_step(pp, "favorites"), key(pp))
    # get into the INPUT phase: tap the ball until the input phase shows
    for _ in range(4):
        if pp.evaluate("() => document.querySelector('#bdSingle .bd-phone').classList.contains('bd-phase-input')"): break
        ball(pp); pp.wait_for_timeout(900)
    print("FAV PHASE:", pp.evaluate("() => document.querySelector('#bdSingle .bd-phone').className"), flush=True)
    pp.wait_for_selector("#bdSingle [data-msbox='music']", state="visible", timeout=10000)
    pills = pp.evaluate("() => [...document.querySelectorAll('#bdSingle .bd-check')].filter(e=>e.offsetParent!==null).length")
    check("D3 at rest: 0 visible check pills", pills == 0, f"visible={pills}")
    brand = pp.evaluate("() => { const h=document.querySelector('#bdSingle [data-fid=\"brand\"]'); return h?h.querySelector('select')?'select':'other':'missing'; }")
    hobby = pp.evaluate("() => { const h=document.querySelector('#bdSingle [data-fid=\"hobby\"]'); return h?h.querySelector('select')?'select':'other':'missing'; }")
    check("D3 brand + hobby are native selects", brand == "select" and hobby == "select", f"brand={brand} hobby={hobby}")
    pp.locator("#bdSingle [data-msbox='music']").click(); pp.wait_for_timeout(500)
    pp.fill("#bdSingle [data-msf='music']", "ro"); pp.wait_for_timeout(400)
    vis = pp.evaluate("() => [...document.querySelectorAll('#bdSingle [data-mslist] .bd-check')].filter(e=>e.offsetParent!==null).map(e=>e.innerText.trim())")
    check("D3 filter 'ro' -> Rock + Electronic", set(vis) == {"Rock", "Electronic"}, vis)
    pp.fill("#bdSingle [data-msf='music']", "rock"); pp.wait_for_timeout(400)
    vis = pp.evaluate("() => [...document.querySelectorAll('#bdSingle [data-mslist] .bd-check')].filter(e=>e.offsetParent!==null).map(e=>e.innerText.trim())")
    check("D3 filter 'rock' -> Rock alone", vis == ["Rock"], vis)
    pp.fill("#bdSingle [data-msf='music']", ""); pp.wait_for_timeout(300)
    pp.locator("#bdSingle [data-mslist] .bd-check", has_text="Rock").click(); pp.wait_for_timeout(300)
    pp.locator("#bdSingle [data-mslist] .bd-check", has_text="Jazz").click(); pp.wait_for_timeout(400)
    summ = pp.evaluate("() => { const b=document.querySelector('#bdSingle [data-msbox=\"music\"]'); return b?b.innerText:''; }")
    check("D3 Rock+Jazz multi-select summary", "Rock, Jazz" in summ, summ)
    artists = pp.evaluate("() => { const h=document.querySelector('#bdSingle [data-fid=\"artists\"]'); if(!h) return null; const s=h.querySelector('select'); return s?[...s.options].map(o=>o.text):null; }")
    print("ARTISTS:", artists, flush=True)
    check("D3 artists cascade has Queen + Miles Davis", artists and "Queen" in artists and "Miles Davis" in artists, artists)
    pp.screenshot(path=OUT+"fix8-390-favorites.png")
    # mic on favourites fields
    mics = pp.evaluate("() => document.querySelectorAll('#bdSingle .bd-micbtn').length")
    check("D5 mic buttons present on favourites (5 fields)", mics >= 5, f"mics={mics}")
    check("0 page errors (probe B)", len(errs) == 0, errs[:3])
    b.close()
print("TOTAL B: %d PASS / %d FAIL" % (sum(1 for _, ok, _ in results if ok), sum(1 for _, ok, _ in results if not ok)), flush=True)
sys.exit(0 if all(ok for _, ok, _ in results) else 1)
