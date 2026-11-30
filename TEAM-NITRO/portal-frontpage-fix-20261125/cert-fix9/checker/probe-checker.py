#!/usr/bin/env python3
"""CERT-FIX9 CHECKER (independent role, fresh script, fresh profiles).
Re-proves from scratch on the r11 staging worker — nothing on the maker's word:
1. Staged bytes re-fetched independently (urllib via env proxy) and sha-checked
   against the lane file + the maker's claimed shas.
2. Phone 390x844 first, then desk: fresh measurements (independent JS),
   fresh screenshots, N upright over time, I panel open/close by real tap.
3. Taken-state re-attempt: real ENTER tap on alias shawn; registry behaviour
   recorded independently (REQ vs RES, status over time).
4. D2: Install App modal opened by real tap (desk) — logo must load from the
   re-pointed brand-mark source.
5. Certified state at 750px via the real stampCertificate path.
6. Jewel hue by eye (screenshots) — pixel sampling already known-blocked.
Writes CHECKER-VERDICT-FIX9.md evidence JSON + PNGs under checker/evidence/.
"""
import os, json, hashlib, subprocess, tempfile

def fetch_bytes(path):
    with tempfile.NamedTemporaryFile(delete=False) as tf:
        tmp = tf.name
    r = subprocess.run(["curl", "-s", "-o", tmp, "-w", "%{http_code}",
                        "-A", "Mozilla/5.0", BASE + path],
                       capture_output=True, text=True, timeout=180)
    if r.stdout.strip() != "200":
        raise RuntimeError(path + " HTTP " + r.stdout.strip())
    body = open(tmp, "rb").read()
    os.unlink(tmp)
    return body
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(HERE, 'evidence')
os.makedirs(EV, exist_ok=True)
BASE = "https://portal-frontpage-fix-20261125-r11-staging.nayapower.workers.dev"
LANE = "/home/hatch/workspace/team-nitro/portal-frontpage-fix-20261125/cert-fix9/maker/identity.html"
PROXY = {"server": "http://127.0.0.1:18080"}
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
OUT = {"bytes": {}, "probe": {}}

def sha(b): return hashlib.sha256(b).hexdigest()

# 1. Independent byte re-fetch.
for path, expect_len, expect_sha in [
    ("/identity.html", 352919, "e53ce9268fc493a25698a948fac9229dc0d3b0ff0a5e5d0fbcff277c3c1e8d9c"),
    ("/", 13978933, "6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489"),
    ("/agreement", 23412751, "000f9c1951f9d44dcc6f50047d8eb51189399394c42ab55bdd21811f250d9b5a"),
]:
    body = fetch_bytes(path)
    OUT["bytes"][path] = {"len": len(body), "sha": sha(body),
                          "len_ok": len(body) == expect_len, "sha_ok": sha(body) == expect_sha}
lane = open(LANE, "rb").read()
OUT["bytes"]["lane_identity"] = {"len": len(lane), "sha": sha(lane)}
print("BYTES:", json.dumps(OUT["bytes"], indent=1))

M = """() => {
  const q = s => document.querySelector(s);
  const b = el => { if (!el) return null; const r = el.getBoundingClientRect(); const c = getComputedStyle(el);
    return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), display: c.display, fontSize: c.fontSize, color: c.color, borderColor: c.borderColor}; };
  const t = document.body.innerText;
  const plaque = q('#certPlaque'), seal = q('#certSeal'), enter = q('#enterBtn'), info = q('#certInfoBtn');
  return {
    header: (q('.cert-title')||{}).textContent?.trim(),
    headerStyle: b(q('.cert-title')),
    seal: b(q('#certSeal')),
    sealDx: (plaque && seal) ? Math.round(seal.getBoundingClientRect().left + seal.getBoundingClientRect().width/2 - (plaque.getBoundingClientRect().left + plaque.getBoundingClientRect().width/2)) : null,
    nLetter: (() => { const el = q('#certSealOrb .n-letter'); return el ? {transform: getComputedStyle(el).transform, w: Math.round(el.getBoundingClientRect().width)} : null; })(),
    enter: b(q('#enterBtn')), enterText: enter ? enter.textContent.trim() : null,
    info: b(q('#certInfoBtn')),
    infoDx: (plaque && info) ? Math.round(info.getBoundingClientRect().left + info.getBoundingClientRect().width/2 - (plaque.getBoundingClientRect().left + plaque.getBoundingClientRect().width/2)) : null,
    gapEnterInfo: (enter && info) ? Math.round(info.getBoundingClientRect().top - enter.getBoundingClientRect().bottom) : null,
    status: (() => { const s = q('#aliasStatus'); return s ? {state: s.getAttribute('data-state'), text: s.textContent.trim()} : null; })(),
    note: (() => { const n = q('#hubNote'); return n ? {hidden: n.hidden, green: n.classList.contains('fp-taken-green'), text: n.textContent.trim().slice(0,160)} : null; })(),
    regalia: (() => { const g = q('#certRegalia'); return g ? {hidden: g.hidden, text: g.textContent.trim()} : null; })(),
    privacyHidden: (q('#certPrivacyView')||{}).hidden,
    privacyText: (q('#certPrivacyView')||{innerText:''}).innerText.slice(0, 500),
    hasThisIsMe: t.includes('This is me'), hasJump: t.includes('Jump back in'), hasMidDate: t.includes('Certified ·'),
    hasCertDateEl: !!document.getElementById('certDate'),
    fpThisIsMe: !!document.getElementById('fpThisIsMe'),
    errors: window.__errs || [],
  };
}"""

def dismiss(pg):
    try:
        if pg.evaluate("() => { const v = document.getElementById('installVeil'); return v ? !v.hidden : false; }"):
            pg.click("#installLater"); pg.wait_for_timeout(500)
    except Exception: pass

with sync_playwright() as pw:
    for label, w, h in (("phone", 390, 844), ("desk", 1440, 900)):
        ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY, args=["--no-sandbox"]).new_context(viewport={"width": w, "height": h})
        pg = ctx.new_page()
        pg.add_init_script("window.__errs=[]; window.addEventListener('error', e => window.__errs.push(String(e.message).slice(0,200)));")
        pg.add_init_script("try { localStorage.setItem('nayanet_install_dismissed','1'); } catch(e){}")
        pg.goto(BASE + "/identity.html", wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(1500); dismiss(pg)
        m = pg.evaluate(M)
        m["nLetterT3"] = pg.evaluate("() => { const el = document.querySelector('#certSealOrb .n-letter'); return el ? getComputedStyle(el).transform : null; }")
        pg.wait_for_timeout(3000)
        m["nLetterT6"] = pg.evaluate("() => { const el = document.querySelector('#certSealOrb .n-letter'); return el ? getComputedStyle(el).transform : null; }")
        pg.screenshot(path=os.path.join(EV, f"check-{label}-rest.png"))
        # I panel by real tap.
        dismiss(pg); pg.click("#certInfoBtn"); pg.wait_for_timeout(700)
        m2 = pg.evaluate(M)
        pg.screenshot(path=os.path.join(EV, f"check-{label}-privacy.png"))
        pg.click(".cert-privacy-close"); pg.wait_for_timeout(400)
        m3 = pg.evaluate(M)
        # Taken re-attempt: type shawn, watch status, real ENTER tap.
        reqs, ress = [], []
        pg.on("request", lambda r: reqs.append(r.url) if "supabase" in r.url else None)
        pg.on("response", lambda r: ress.append((r.status, r.url)) if "supabase" in r.url else None)
        pg.fill("#aliasInput", "shawn")
        states = []
        for _ in range(6):
            pg.wait_for_timeout(1000)
            states.append(pg.evaluate("() => { const s = document.getElementById('aliasStatus'); return s ? s.getAttribute('data-state') : null; }"))
        dismiss(pg)
        pg.click("#enterBtn", timeout=10000)
        pg.wait_for_timeout(4000)
        OUT["probe"][label] = {"rest": m, "privacyOpen": m2, "privacyClosed": m3,
                               "typedStates": states, "supabaseReqs": reqs, "supabaseRes": ress,
                               "urlAfterEnter": pg.url}
        pg.screenshot(path=os.path.join(EV, f"check-{label}-after-enter.png"))
        ctx.close()
    # D2: install modal on desk — real tap on Install App, logo must load.
    ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY, args=["--no-sandbox"]).new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.goto(BASE + "/identity.html", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(1500)
    pg.click("#installCornerBtn")
    pg.wait_for_timeout(1200)
    OUT["probe"]["installModal"] = pg.evaluate("""() => { const v = document.getElementById('installVeil'); const logo = document.getElementById('installLogo'); const brand = document.querySelector('.brand-mark');
      return {veilHidden: v ? v.hidden : null, logoSrcSet: !!(logo && logo.src), logoComplete: logo ? logo.complete : null, logoNatural: logo ? logo.naturalWidth : null,
              logoSrcIsBrand: !!(logo && brand && logo.src === brand.src), brandSrcPrefix: brand ? brand.src.slice(0, 40) : null}; }""")
    pg.screenshot(path=os.path.join(EV, "check-desk-install-modal.png"))
    ctx.close()
    # Certified at 750px.
    ctx = pw.chromium.launch(executable_path=EXE, proxy=PROXY, args=["--no-sandbox"]).new_context(viewport={"width": 750, "height": 900})
    pg = ctx.new_page()
    pg.add_init_script("try { localStorage.setItem('nayanet_install_dismissed','1'); } catch(e){}")
    pg.goto(BASE + "/identity.html", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { try { localStorage.setItem('nayanet_smart_name', 'Shawn Test'); localStorage.setItem('nayanet_smart_alias', 'shawntest'); } catch(e){} window.stampCertificate('2026-11-30T02:00:00Z', 424242); }")
    pg.wait_for_timeout(1500)
    OUT["probe"]["certified750"] = pg.evaluate(M)
    pg.screenshot(path=os.path.join(EV, "check-750-certified.png"))
    ctx.close()

with open(os.path.join(EV, "probe-checker.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=str)
print("CHECKER PROBE DONE")
print(json.dumps(OUT["probe"], indent=1, default=str)[:4000])
