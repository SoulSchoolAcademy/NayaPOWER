#!/usr/bin/env python3
"""CERT-FIX8 taken-state retry: the first probe run hit the registry
'connection dropped' (unconfirmed) branch on all four attempts — the
r7 baseline hit it too, so it is the probe path (forwarder), not the
fix8 change. One focused retry: type Shawn, Enter, wait, and if the
lookup is still unconfirmed, tap the in-page 'Try again' retry (a
legitimate second claim attempt) and wait again. Proves the taken
state on r10 if the registry answers at all in this window."""
import os, json
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://portal-frontpage-fix-20261125-r10-staging.nayapower.workers.dev"
PROXY = {"server": "http://127.0.0.1:18080"}
EXE = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
OUT = {}

M = """() => {
  const r = (s) => { const el = document.querySelector(s); if (!el) return null;
    const b = el.getBoundingClientRect(); return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), bottom: Math.round(b.bottom), top: Math.round(b.top)}; };
  const plaque = document.getElementById('certPlaque');
  const face = document.querySelector('.identity-face');
  const enterBtn = document.getElementById('enterBtn');
  const infoBtn = document.getElementById('certInfoBtn');
  const note = document.getElementById('hubNote');
  const status = document.getElementById('aliasStatus');
  const bodyText = document.body.innerText;
  return {
    statusState: status ? status.getAttribute('data-state') : null,
    statusText: status ? status.textContent.trim() : null,
    noteText: note ? note.textContent.trim().slice(0, 200) : null,
    noteGreen: note ? note.classList.contains('fp-taken-green') : null,
    fpThisIsMe: document.getElementById('fpThisIsMe'),
    fpClaimRetry: document.getElementById('fpClaimRetry'),
    thisIsMeInText: bodyText.includes('This is me'),
    jumpBackInText: bodyText.includes('Jump back in'),
    thisIsMeInHTML: document.documentElement.outerHTML.includes('This is me'),
    sealTopMinusPlaqueTop: (plaque && document.getElementById('certSeal')) ? Math.round(document.getElementById('certSeal').getBoundingClientRect().top - plaque.getBoundingClientRect().top) : null,
    enterH: enterBtn ? Math.round(enterBtn.getBoundingClientRect().height) : null,
    infoBtnBelowEnter: (enterBtn && infoBtn) ? Math.round(infoBtn.getBoundingClientRect().top - enterBtn.getBoundingClientRect().bottom) : null,
    faceScrollTop: face ? face.scrollTop : null,
    faceScrollH: face ? face.scrollHeight : null, faceClientH: face ? face.clientHeight : null,
  };
}"""

def attempt(browser, width, height, tag):
    d = {}
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.goto(BASE + "/identity.html", wait_until="load", timeout=120000)
    pg.wait_for_timeout(3000)
    pg.click("#aliasInput", timeout=5000)
    pg.keyboard.type("Shawn", delay=90)
    pg.click("#enterBtn", timeout=5000)
    pg.wait_for_timeout(8000)
    d["try1"] = pg.evaluate(M)
    print(tag, "try1:", json.dumps(d["try1"]))
    if d["try1"]["statusState"] not in ("taken", "available", "own"):
        retry = pg.evaluate("() => !!document.getElementById('fpClaimRetry')")
        print(tag, "retry button present:", retry)
        if retry:
            pg.click("#fpClaimRetry", timeout=5000)
            pg.wait_for_timeout(8000)
            d["try2"] = pg.evaluate(M)
            print(tag, "try2:", json.dumps(d["try2"]))
    pg.screenshot(path=f"{HERE}/evidence/{tag}-taken-retry.png")
    ctx.close()
    return d

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=EXE, proxy=PROXY, args=["--no-sandbox"])
    try:
        OUT["phone"] = attempt(browser, 390, 844, "fix8-phone-cert")
    except Exception as e:
        print("phone FAILED:", type(e).__name__, str(e)[:200])
        OUT["phone"] = {"error": str(e)[:200]}
    try:
        OUT["desk"] = attempt(browser, 1440, 900, "fix8-desk-cert")
    except Exception as e:
        print("desk FAILED:", type(e).__name__, str(e)[:200])
        OUT["desk"] = {"error": str(e)[:200]}
    browser.close()
with open(f"{HERE}/evidence/probe-taken-retry.json", "w") as f:
    json.dump(OUT, f, indent=2, default=str)
print("RETRY DONE")
