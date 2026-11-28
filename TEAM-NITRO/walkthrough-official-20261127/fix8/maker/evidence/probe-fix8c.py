# FIX8 probe C — city gold (live step, pic-less: NO ball tap first) + favourites field structure.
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
    check("at live step", key(pp) == "live", key(pp))
    print("LIVE PHASE:", pp.evaluate("() => document.querySelector('#bdSingle .bd-phone').className"), flush=True)
    sels = pp.evaluate("() => [...document.querySelectorAll('#bdSingle .bd-input select')].map(s=>({fid:s.closest('[data-fid]')?s.closest('[data-fid]').dataset.fid:(s.id||s.name||'?'), n:s.options.length}))")
    print("LIVE SELECTS:", sels, flush=True)
    # pick by position: country=0, province=1, city=2
    pp.evaluate("""() => {
      const ss=[...document.querySelectorAll('#bdSingle .bd-input select')];
      const set=(i,v)=>{ const s=ss[i]; if(!s) return; s.value=v; s.dispatchEvent(new Event('change',{bubbles:true})); s.dispatchEvent(new Event('input',{bubbles:true})); };
      set(0,'canada'); }""")
    pp.wait_for_timeout(600)
    pp.evaluate("""() => {
      const ss=[...document.querySelectorAll('#bdSingle .bd-input select')];
      const set=(i,v)=>{ const s=ss[i]; if(!s) return; s.value=v; s.dispatchEvent(new Event('change',{bubbles:true})); s.dispatchEvent(new Event('input',{bubbles:true})); };
      set(1,'ontario'); }""")
    pp.wait_for_timeout(600)
    city = pp.evaluate("""() => {
      const ss=[...document.querySelectorAll('#bdSingle .bd-input select')];
      const s=ss[2]; if(!s) return null;
      const other=[...s.options].find(o=>/other/i.test(o.text));
      if(other){ s.value=other.value; s.dispatchEvent(new Event('change',{bubbles:true})); s.dispatchEvent(new Event('input',{bubbles:true})); }
      return {val:s.value, other:other?other.value:null, opts:[...s.options].map(o=>o.value).slice(0,4)}; }""")
    print("CITY:", city, flush=True)
    pp.wait_for_timeout(600)
    lit = pp.evaluate("""() => {
      const ss=[...document.querySelectorAll('#bdSingle .bd-input select')];
      const host=ss[2]?ss[2].closest('[data-fid]')||ss[2].parentElement:null;
      const inp=host?host.querySelector('input'):document.querySelector('#bdSingle .bd-input input[type="text"]');
      if(!inp) return {found:false};
      let el=inp, v='';
      while(el && !v){ v=getComputedStyle(el).getPropertyValue('--lit').trim(); el=el.parentElement; }
      return {found:true, lit:v, border:getComputedStyle(inp).borderColor}; }""")
    print("CITY LIT:", lit, flush=True)
    check("City type-in lights GOLD", lit.get("lit") in ("#d4a017", "rgb(212, 160, 23)"), lit)
    pp.screenshot(path=OUT+"fix8-390-city-gold.png")
    # favourites structure
    for _ in range(60):
        if end_visible(pp) or key(pp) == "favorites": break
        advance(pp)
    check("reached favorites", key(pp) == "favorites", key(pp))
    for _ in range(4):
        if pp.evaluate("() => document.querySelector('#bdSingle .bd-phone').classList.contains('bd-phase-input')"): break
        ball(pp); pp.wait_for_timeout(900)
    fields = pp.evaluate("() => [...document.querySelectorAll('#bdSingle .bd-input [data-fid]')].map(e=>e.dataset.fid+':'+(e.querySelector('select')?'select':e.querySelector('input')?'input':e.querySelector('[data-msbox]')?'msbox':'?'))")
    print("FAV FIELDS:", fields, flush=True)
    check("D3 brand + hobby are native selects", "brand:select" in fields and "hobby:select" in fields, fields)
    pp.locator("#bdSingle [data-msbox='music']").click(); pp.wait_for_timeout(500)
    pp.fill("#bdSingle [data-msf='music']", ""); pp.wait_for_timeout(300)
    pp.locator("#bdSingle [data-mslist] .bd-check", has_text="Rock").click(); pp.wait_for_timeout(300)
    pp.locator("#bdSingle [data-mslist] .bd-check", has_text="Jazz").click(); pp.wait_for_timeout(500)
    artists = pp.evaluate("() => { const h=document.querySelector('#bdSingle .bd-input [data-fid=\"artists\"]'); if(!h) return null; const s=h.querySelector('select'); return s?[...s.options].map(o=>o.text):'no-select'; }")
    print("ARTISTS:", artists, flush=True)
    check("D3 artists cascade has Queen + Miles Davis", artists and "Queen" in artists and "Miles Davis" in artists, artists)
    pp.screenshot(path=OUT+"fix8-390-favorites.png")
    check("0 page errors (probe C)", len(errs) == 0, errs[:3])
    b.close()
print("TOTAL C: %d PASS / %d FAIL" % (sum(1 for _, ok, _ in results if ok), sum(1 for _, ok, _ in results if not ok)), flush=True)
sys.exit(0 if all(ok for _, ok, _ in results) else 1)
