import asyncio, json, sys, os
from playwright.async_api import async_playwright

BASE = "https://official-walkthrough-staging.nayapower.workers.dev/"
OUT = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix6-walkthrough/evidence"
CERT = sys.argv[1] if len(sys.argv) > 1 else ""   # e.g. 000932 or ""
TAG = sys.argv[2] if len(sys.argv) > 2 else "chk5c"
FULL_XTEST = (len(sys.argv) > 3 and sys.argv[3] == "fullx")

LOG = []
def log(**kw):
    LOG.append(kw); print(json.dumps(kw), flush=True)

async def _shot(page, path):
    try:
        await page.screenshot(path=path)
        return True
    except Exception as e:
        log(ev="shot_timeout", tag="chk5c", path=path.split("/")[-1], err=str(e)[:120])
        return False

async def phone_state(page):
    return await page.evaluate("""() => {
      const ph = document.querySelector('#bdSingle .bd-phone');
      if (!ph) return {phone:false};
      const r = ph.getBoundingClientRect();
      const rev = ph.querySelector('.bd-reveal');
      const revX = ph.querySelector('.bd-reveal-x');
      const xr = revX ? revX.getBoundingClientRect() : null;
      const img = ph.querySelector('.bd-bgpic img');
      const ir = img ? img.getBoundingClientRect() : null;
      const fields = [...ph.querySelectorAll('.bd-fields [data-fid], .bd-fields input, .bd-fields select, .bd-fields textarea')].map(e=>({fid:e.getAttribute('data-fid'), tag:e.tagName, type:e.type||'', vis:e.offsetParent!==null, rect:e.getBoundingClientRect().toJSON()}));
      const lastField = fields.length ? fields[fields.length-1] : null;
      const ans = ph.querySelector('.bd-answer');
      return {phone:true, key: ph.getAttribute('data-key'), step: ph.getAttribute('data-step'),
        phoneRect: r.toJSON(), phase: ph.className,
        revealed: ph.classList.contains('bd-revealed'),
        revVisible: rev ? rev.offsetParent!==null : false,
        revX: xr ? {x:xr.x,y:xr.y,w:xr.width,h:xr.height, vis: revX.offsetParent!==null, inPhone: xr.top>=r.top && xr.bottom<=r.bottom && xr.left>=r.left && xr.right<=r.right} : null,
        img: img ? {src:(img.src||'').slice(0,60), complete: img.complete, natW: img.naturalWidth, natH: img.naturalHeight, fit: getComputedStyle(img).objectFit, rect: ir.toJSON(), inPhone: ir.top>=r.top-1 && ir.bottom<=r.bottom+1 && ir.left>=r.left-1 && ir.right<=r.right+1} : null,
        imgsBroken: [...ph.querySelectorAll('img')].filter(i=>!i.complete||i.naturalWidth===0).map(i=>(i.src||'').slice(0,80)),
        fields: fields, lastField: lastField,
        answerVisible: ans ? ans.offsetParent!==null : false,
        saved: (()=>{try{return JSON.parse(localStorage.getItem('naya_welcome_right_v1')||'null')}catch(e){return 'ERR'}})()};
    }""")

async def fill_step(page, key):
    # returns dict of what was filled
    done = {}
    async def sel(fid, val):
        loc = page.locator(f'#bdSingle [data-fid="{fid}"]').first
        try:
            await loc.select_option(val, timeout=12000)
            done[fid] = val
            await page.wait_for_timeout(350)
        except Exception as e:
            try:
                await page.wait_for_timeout(3000)
                await loc.select_option(val, timeout=12000)
                done[fid] = val + " (retry)"
            except Exception as e2:
                done[fid] = f"ERR {e2}".split('\n')[0]
    async def txt(fid, val):
        loc = page.locator(f'#bdSingle [data-fid="{fid}"]').first
        try:
            await loc.fill(val, timeout=4000); done[fid] = val
        except Exception as e:
            done[fid] = f"ERR {e}".split('\n')[0]
    if key == "live":
        await sel("country", "canada"); await sel("province", "ontario"); await sel("city", "toronto")
    elif key == "age_lang":
        await sel("age", "25-34"); await sel("language", "english")
    elif key == "gender":
        await sel("gender", "male"); await sel("faith", "christianity"); await sel("ethnicity", "white")
    elif key == "favorites":
        await sel("brand", "nike")
        try:
            await page.locator('#bdSingle .bd-multisel[data-fid="music"] [data-msbox]').first.click(timeout=3000, force=True)
            await page.wait_for_timeout(500)
        except Exception as e:
            done["msbox"] = "ERR"
        for v in ("Rock", "Jazz"):
            try:
                await page.locator(f'#bdSingle [data-mslist="music"] input[value="{v}"]').first.check(timeout=3000, force=True); done[f"music_{v}"] = "checked"
            except Exception as e:
                done[f"music_{v}"] = "ERR " + str(e)[:80]
        try:
            await page.locator('#bdSingle [data-fid="artists"]').first.select_option("queen", timeout=4000); done["artists"] = "Queen"
        except Exception as e:
            done["artists"] = "ERR " + str(e)[:100]
        await page.wait_for_timeout(350)
        await sel("hobby", "gardening"); await txt("loveelse", "sunsets and good books")
    elif key == "sports":
        await sel("sport", "soccer"); await sel("team", "toronto-fc")
    elif key == "skills":
        await sel("industry", "technology"); await sel("skills", "ai")
    elif key == "connect":
        await txt("connectown", "People like me")
        await sel("connect", "people-like-me")
        try:
            await page.locator('#bdSingle [data-fid="cats-pick"]').first.select_option("music", timeout=3000); done["cats"] = "music-picked"
        except Exception as e:
            done["cats"] = "ERR " + str(e)[:80]
    elif key == "values_stand":
        await txt("values", "Do no harm"); await txt("stand", "Wisdom first")
    else:
        # free-text steps: fill the answer box if visible
        try:
            ta = page.locator('#bdSingle .bd-answer').first
            if await ta.is_visible(timeout=2000):
                val = {"goal": "Build the new internet", "motto": "Create, learn and grow together",
                       "vision": "Everybody wins", "mission": "Create heaven on earth",
                       "education": "Self-taught, every day", "experience": "Building with Naya",
                       "achievements": "A system where everybody wins", "usefor": "Build my world and meet my people"}.get(key, "Yes — this is my answer.")
                await ta.fill(val, timeout=3000); done["answer"] = val
        except Exception as e:
            done["answer"] = "ERR/skip"
    return done

async def main():
    ALIAS = "fix6nova2"; NAME = "Fix6nova2"
    WALK_ONLY = bool(os.environ.get("FIX5_WALK_ONLY"))
    CERT_NO = CERT  # argv[1], e.g. 000940
    VAULT_KEY = os.environ.get("FIX5_VAULT_KEY", "")
    async with async_playwright() as p:
        browser = await p.chromium.launch(proxy={"server": "http://127.0.0.1:18080"}, args=["--no-sandbox", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = await ctx.new_page()
        errs = []
        badresp = []
        reqfail = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("requestfailed", lambda r: reqfail.append(str(r.url)[:200] + " :: " + str(r.failure)[:100]))
        page.on("response", lambda r: badresp.append(str(r.status) + " " + str(r.url)[:200]) if r.status >= 400 else None)
        page.on("console", lambda m: errs.append("console.error: " + m.text[:200]) if m.type == "error" else None)
        if WALK_ONLY and CERT_NO:
            # walk-only run: alias already certified (curl claim, page-exact POST); seed the device key the cert page would have stored
            url = BASE + f"?walk=1&name={NAME}&alias={ALIAS}&cert={CERT_NO}"
            await page.goto(url, wait_until="commit", timeout=300000)
            if VAULT_KEY:
                seed = await page.evaluate(f"() => {{ try {{ localStorage.setItem('nayanet_vault_key', '{VAULT_KEY}'); return localStorage.getItem('nayanet_vault_key'); }} catch(e){{ return 'ERR'; }} }}")
                log(ev="vault_key_seeded", tag=TAG, seed=seed)
        else:
            # FIX4 cert-claim RETRY: FIX3's browser claim stalled on the proxy (availability stayed "unknown", no handoff in 90s). Long waits + request diagnostics this time.
            await page.goto(BASE + "identity.html", wait_until="commit", timeout=300000)
            await page.wait_for_timeout(6000)
            await _shot(page, f"{OUT}/pw-{TAG}-cert.png")
            try:
                await page.locator("#aliasInput").first.fill(ALIAS, timeout=10000)
            except Exception as e:
                log(ev="cert_fill_ERR", tag=TAG, err=str(e)[:200])
            cert_state = {}
            for _ in range(90):
                await page.wait_for_timeout(2000)
                cert_state = await page.evaluate("() => { const st=document.getElementById('aliasStatus'); const b=document.getElementById('enterBtn'); return {status: st?st.textContent:'', state: st?(st.getAttribute('data-state')||''):'', enterDisabled: b?b.disabled:false}; }")
                if cert_state.get("state") not in ("", "unknown"):
                    break
            log(ev="cert_typed", tag=TAG, st=cert_state)
            try:
                await page.locator("#enterBtn").first.click(timeout=10000)
                log(ev="cert_enter_clicked", tag=TAG)
            except Exception as e:
                log(ev="cert_enter_ERR", tag=TAG, err=str(e)[:200])
            arrived = False
            _retries = 0
            for _ in range(150):
                await page.wait_for_timeout(2000)
                if "walk=1" in page.url:
                    arrived = True; break
                # the page offers retry on a dropped claim (Try again button) — take it, up to 3 times, as a citizen would
                if _retries < 3:
                    try:
                        _rb = await page.evaluate("() => { const b=document.getElementById('fpClaimRetry'); if (b && b.offsetParent!==null) { b.click(); return true; } return false; }")
                    except Exception:
                        _rb = False  # navigation destroyed the context = the handoff happened; the URL check above catches it next round
                    if _rb:
                        _retries += 1
                        log(ev="cert_retry_clicked", tag=TAG, n=_retries)
            _st2 = await page.evaluate("() => { const st=document.getElementById('aliasStatus'); return {url: location.href, status: st?st.textContent:'', vault: (()=>{try{return !!localStorage.getItem('nayanet_vault_key')}catch(e){return false}})()}; }")
            log(ev="cert_handoff", tag=TAG, arrived=arrived, state=_st2, reqfail=reqfail[:10])
            if not arrived:
                log(ev="cert_claim_failed", tag=TAG, note="claim did not hand off in 300s; do the curl-claim fallback and re-run with FIX5_WALK_ONLY=1 CERT=<cert> FIX5_VAULT_KEY=<key>")
                await browser.close(); return
            url = page.url
        walk_vis = False
        for _ in range(120):
            await page.wait_for_timeout(2000)
            walk_vis = await page.evaluate("() => { const w=document.getElementById('fpWalk'); const b=document.getElementById('bdSingle'); return w ? (!w.hidden && b && b.childElementCount>0) : false; }")
            if walk_vis:
                break
        log(ev="walk_open_attempt", tag=TAG, attempt=0, visible=walk_vis)
        log(ev="loaded", tag=TAG, url=page.url)
        await _shot(page, f"{OUT}/pw-{TAG}-00-portal.png")
        log(ev="walk_visible_on_walk1", tag=TAG, visible=walk_vis)
        RESUMED = False
        steps_seen = []
        for i in range(45):
            st = await phone_state(page)
            # FIX4: the walk is DONE when the end phone shows (bdSingle hidden) — break instead of clicking a hidden ball (FIX3 defect 1 was this driver loop).
            _endchk = await page.evaluate("() => { const e=document.getElementById('bdEndPhone'); const s=document.getElementById('bdSingle'); return {endVis: e?e.offsetParent!==null:false, singleHidden: s?s.hidden:true}; }")
            if _endchk.get("endVis") or _endchk.get("singleHidden"):
                log(ev="end_detected_in_loop", tag=TAG, iter=i, end=_endchk)
                break
            if not st.get("phone"):
                # maybe finished -> end screen
                end = await page.evaluate("""() => { const e=document.getElementById('bdEndPhone'); const q=document.getElementById('fpWalkQ'); const c=document.getElementById('fpWalkCertLine'); return {endHidden: e?e.hidden:'no-el', endVis: e?e.offsetParent!==null:false, title: q?q.innerText:'', certHidden: c?c.hidden:'?', certText: c?c.innerText:''}; }""")
                log(ev="no_phone", tag=TAG, iter=i, end=end)
                break
            key, step = st["key"], st["step"]
            steps_seen.append(key)
            has_pic = st.get("img") is not None and st["img"]["src"] != ""
            log(ev="step", tag=TAG, iter=i, key=key, step=step, phase=st["phase"], has_pic=has_pic,
                img=st.get("img"), revX=st.get("revX"), imgsBroken=st.get("imgsBroken"))
            _audit = await page.evaluate("""() => {
              const txt = document.body.innerText || '';
              const leak = ['/*','*/','font-family:','background:','#bd-','.bd-'].filter(x => txt.includes(x));
              const ball = document.querySelector('#bdSingle .bd-ball .orb');
              const marble = document.querySelector('#bdSingle .bd-ball .orb .marble');
              const br = ball ? ball.getBoundingClientRect().toJSON() : null;
              const nEl = ball ? ball.querySelector('.bd-ball-n, .n, [class*=ball-n]') : null;
              return {leak: leak, docScrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
                hOverflow: document.documentElement.scrollWidth > window.innerWidth + 1,
                ball: br, ballW: ball ? getComputedStyle(ball).width : null,
                marbleBg: marble ? (getComputedStyle(marble).backgroundImage||'').slice(0,80) : null,
                marbleBgImg: marble ? (getComputedStyle(marble).backgroundImage||'').slice(0,120) : null,
                ballText: ball ? (ball.textContent||'').trim().slice(0,20) : null,
                ballHTMLlen: ball ? ball.innerHTML.length : 0,
                mics: [...document.querySelectorAll('#bdSingle .bd-micbtn')].map(m=>{ const f=m.closest('.bd-field');
                  return {vis: m.offsetParent!==null, type: f ? (f.querySelector('.bd-multisel')?'multisel':f.querySelector('select')?'select':f.querySelector('input[type=text]')?'text':f.querySelector('textarea')?'textarea':'other') : 'answer-row',
                    label: f ? ((f.querySelector('label')||{}).textContent||'').slice(0,40) : 'answer-box'}; })};
            }""")
            log(ev="chk_audit", tag=TAG, key=key, audit=_audit)
            _geom = await page.evaluate("""() => {
  const q = (x) => document.querySelector(x);
  const rr = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), w: Math.round(b.width), h: Math.round(b.height)}; };
  const ph = q('#bdSingle .bd-phone');
  if (!ph) return {phone:false};
  const inner = ph.querySelector('.bd-inner');
  const foot = ph.querySelector('.bd-foot');
  const ball = ph.querySelector('.bd-ball .orb');
  const ics = inner ? getComputedStyle(inner) : null;
  const innerPadTop = inner ? Math.round(inner.getBoundingClientRect().top + parseFloat(ics.borderTopWidth)) : null;
  const innerPadBottom = inner ? Math.round(inner.getBoundingClientRect().bottom - parseFloat(ics.borderBottomWidth)) : null;
  const br = ball ? ball.getBoundingClientRect() : null;
  const vh = window.innerHeight, vw = window.innerWidth;
  return {phone:true, key: ph.getAttribute('data-key'), vw: {w: vw, h: vh}, scrollY: Math.round(window.scrollY),
    phoneRect: rr(ph), innerRect: rr(inner), innerPadTop: innerPadTop, innerPadBottom: innerPadBottom,
    footRect: rr(foot), ballRect: rr(ball),
    wholeInViewport: br ? (br.top >= 0 && br.bottom <= vh && br.left >= 0 && br.right <= vw) : null,
    wholeInInner: br ? (br.top >= innerPadTop && br.bottom <= innerPadBottom) : null,
    clipBy: br ? (br.bottom > innerPadBottom ? 'bd-inner-overflow-hidden' : (br.bottom > vh ? 'viewport' : 'none')) : null};
}""")
            log(ev="geom", tag=TAG, key=key, geom=_geom)
            await _shot(page, f"{OUT}/pw-{TAG}-step-{i:02d}-{key}.png")
            # Q4 measurement (favorites) in input phase, + reload-retention probe once
            if key == "favorites" and "bd-phase-input" in st["phase"] and st.get("lastField"):
                lf = st["lastField"]; pr = st["phoneRect"]
                fully = lf["rect"]["top"] >= pr["top"] and lf["rect"]["bottom"] <= pr["bottom"]
                log(ev="q4_last_field", tag=TAG, fully_in_view=fully, field_bottom=lf["rect"]["bottom"], phone_bottom=pr["bottom"], field_top=lf["rect"]["top"], phone_top=pr["top"], fid=lf["fid"])
                await _shot(page, f"{OUT}/pw-{TAG}-q4.png")
            # pic steps: wait for reveal, test X (full mode: every pic step; fast mode: first 2 only)
            if has_pic and FULL_XTEST:
                await page.wait_for_timeout(2600)
                st2 = await phone_state(page)
                log(ev="reveal", tag=TAG, key=key, revealed=st2.get("revealed"), revX=st2.get("revX"))
                if i in (0, 1, 2):
                    await _shot(page, f"{OUT}/pw-{TAG}-reveal-{key}.png")
                # click X
                try:
                    await page.locator('#bdSingle .bd-reveal-x').first.click(timeout=3000, force=True)
                    await page.wait_for_timeout(600)
                    st3 = await phone_state(page)
                    log(ev="x_click", tag=TAG, key=key, step_before=step, step_after=st3.get("step"), revealed_after=st3.get("revealed"), exited=(st3.get("step")==step and not st3.get("revealed")))
                    await page.wait_for_timeout(2500)
                    st4 = await phone_state(page)
                    log(ev="x_after_2.5s", tag=TAG, key=key, step=st4.get("step"), revealed=st4.get("revealed"))
                except Exception as e:
                    log(ev="x_click_ERR", tag=TAG, key=key, err=str(e)[:200])
            elif has_pic:
                await page.wait_for_timeout(300)
            # advance this step: input-phase steps are filled FIRST, then ball advances;
            # pic-phase steps: ball enters input, fill, ball advances. Info steps: ball advances.
            async def tap_ball():
                try:
                    await page.locator('#bdSingle .bd-ball').first.click(timeout=5000, force=True)
                    await page.wait_for_timeout(700)
                    return True
                except Exception as e:
                    log(ev="ball_click_end_or_err", tag=TAG, key=key, err=str(e)[:120])
                    return False
            async def q4_measure(evname):
                st6 = await phone_state(page)
                if st6.get("lastField"):
                    lf = st6["lastField"]; pr = st6["phoneRect"]
                    fully = lf["rect"]["top"] >= pr["top"] and lf["rect"]["bottom"] <= pr["bottom"]
                    log(ev=evname, tag=TAG, fully_in_view=fully, field_bottom=lf["rect"]["bottom"], phone_bottom=pr["bottom"], field_top=lf["rect"]["top"], fid=lf["fid"])
                    return fully
                return None
            if "bd-phase-input" in st["phase"]:
                filled = await fill_step(page, key)
                log(ev="filled", tag=TAG, key=key, filled=filled)
                if True:  # CHECKER: mic audit on every input step
                    mic = await page.evaluate("""() => { const ph=document.querySelector('#bdSingle .bd-phone'); if(!ph) return null;
                      return [...ph.querySelectorAll('.bd-micbtn')].map(m=>{ const f=m.closest('.bd-field');
                        return {vis: m.offsetParent!==null, inField: !!f,
                          type: f ? (f.querySelector('.bd-multisel')?'multisel':f.querySelector('select')?'select':f.querySelector('input[type=text]')?'text':'other') : 'answer-row',
                          label: f ? (f.querySelector('label')||{}).textContent||'' : 'answer-box'}; }); }""")
                    log(ev="mic_audit", tag=TAG, key=key, mics=mic)
                if key == "favorites":
                    await q4_measure("q4_last_field_after_fill")
                    await _shot(page, f"{OUT}/pw-{TAG}-q4.png")
                    log(ev="reload_probe_skipped_final_run", tag=TAG, note="proven in earlier run: answers retained, resumes at step 1")
                if key == "favorites" and not RESUMED:
                    RESUMED = True
                    await page.reload(wait_until="commit", timeout=300000)
                    for _ in range(120):
                        await page.wait_for_timeout(2000)
                        _rv = await page.evaluate("() => { const b=document.getElementById('bdSingle'); return b && b.childElementCount>0; }")
                        if _rv: break
                    _rst = await phone_state(page)
                    _ret = await page.evaluate("() => { const g=(fid)=>{const e=document.querySelector('#bdSingle [data-fid=\"'+fid+'\"]'); return e?e.value:null;}; return {brand:g('brand'), hobby:g('hobby'), loveelse:g('loveelse')}; }")
                    log(ev="resume_probe", tag=TAG, key=_rst.get("key"), step=_rst.get("step"), retained=_ret)
                    await _shot(page, f"{OUT}/pw-{TAG}-resume.png")
                    _card = await page.evaluate("""() => {
  const ph = document.querySelector('#bdSingle .bd-phone');
  if (!ph) return {phone:false};
  const card = ph.querySelector('.bd-card');
  const cr = card.getBoundingClientRect();
  const fields = [...ph.querySelectorAll('.bd-field')].map((f) => {
    const lab = f.querySelector('label');
    const inp = f.querySelector('select, input[type=text]');
    const other = f.querySelector('input[data-fid$="-other"]');
    const lr = lab ? lab.getBoundingClientRect() : null;
    const ir = inp ? inp.getBoundingClientRect() : null;
    return {label: lab ? lab.textContent.slice(0,44) : '', hidden: f.classList.contains('bd-cascade-hidden'),
      labelRect: lr ? {top: Math.round(lr.top), bottom: Math.round(lr.bottom)} : null,
      inputRect: ir ? {top: Math.round(ir.top), bottom: Math.round(ir.bottom)} : null,
      otherVisible: other ? other.offsetParent !== null : null, otherVal: other ? other.value : null};
  });
  return {cardRect: {top: Math.round(cr.top), bottom: Math.round(cr.bottom)}, scrollH: card.scrollHeight, clientH: card.clientHeight, scrollTop: card.scrollTop, fields: fields};
}""")
                    log(ev="resume_card", tag=TAG, card=_card)
                await tap_ball()
            else:
                # pic phase: enter input, fill, advance
                await tap_ball()
                await page.wait_for_timeout(400)
                st5 = await phone_state(page)
                if st5.get("phone") and st5.get("key") == key and "bd-phase-input" in st5.get("phase", ""):
                    filled = await fill_step(page, key)
                    log(ev="filled", tag=TAG, key=key, filled=filled)
                    if key == "favorites":
                        await q4_measure("q4_last_field_after_fill")
                    await tap_ball()
                elif st5.get("phone") and st5.get("key") != key:
                    log(ev="advanced_on_ball1", tag=TAG, from_key=key, to_key=st5.get("key"))
                elif not st5.get("phone"):
                    log(ev="ball1_to_end?", tag=TAG, from_key=key)
        log(ev="steps_seen", tag=TAG, steps=steps_seen, count=len(steps_seen))
        log(ev="page_errors", tag=TAG, errors=errs[:10])
        log(ev="fix5_badresp", tag=TAG, bad=badresp, reqfail=reqfail, errs=errs)
        # CHECKER: full walk — no early return; end screen + hub + dashboard all probed
        # end screen state
        end = await page.evaluate("""() => { const e=document.getElementById('bdEndPhone'); const q=document.getElementById('fpWalkQ'); const c=document.getElementById('fpWalkCertLine'); const w=document.getElementById('fpWalkWorld'); return {endHidden: e?e.hidden:'no-el', endVis: e?e.offsetParent!==null:false, title: q?q.innerText:'', certHidden: c?c.hidden:'?', certText: c?c.innerText:'', worldVis: w?w.offsetParent!==null:false}; }""")
        log(ev="end_screen", tag=TAG, end=end)
        await _shot(page, f"{OUT}/pw-{TAG}-end.png")
        # --- END-GRID TAPS: Smart hub, then back, then Dashboard ---
        try:
            for _ in range(30):
                await page.wait_for_timeout(2000)
                q = await page.evaluate("() => (document.getElementById('fpWalkQ')||{}).textContent")
                if q and q not in ("Almost there.",):
                    break
            endfull = await page.evaluate("""() => {
              const t=(id)=>{const e=document.getElementById(id); return e?{hidden:e.hidden, text:(e.textContent||'').slice(0,220)}:null;};
              return {q:t('fpWalkQ'), ready:t('fpWalkReadyLine'), fail:t('fpWalkFailLine'), cert:t('fpWalkCertLine'), world:t('fpWalkWorld'), retry:t('fpWalkRetry'), link:t('fpWalkLink')};
            }""")
            log(ev="end_settled", tag=TAG, endfull=endfull)
            await _shot(page, f"{OUT}/pw-{TAG}-end-settled.png")
            orb = await page.evaluate("""() => {
              const out = [];
              document.querySelectorAll('.fp-walk-endgrid .btn-obs').forEach(b => {
                const o = b.querySelector('.orb');
                const br = b.getBoundingClientRect(); const or = o ? o.getBoundingClientRect() : null;
                let textX = null;
                for (const n of b.childNodes) { if (n.nodeType === 3 && n.textContent.trim()) { const r = document.createRange(); r.selectNodeContents(n); const rr = r.getBoundingClientRect(); textX = rr.left; break; } }
                out.push({id: b.id, label: (b.textContent||'').trim().slice(0,24), btn: {x: br.x, w: br.width},
                  orb: or ? {x: or.x, w: or.width, right: or.right} : null, textX: textX,
                  orbBesideLabel: or && textX !== null ? (or.right <= textX + 1) : null});
              });
              const ball = document.querySelector('#bdEndPhone .bd-ball .orb');
              const ballR = ball ? ball.getBoundingClientRect().toJSON() : null;
              const ballCS = ball ? getComputedStyle(ball) : null;
              const marble = document.querySelector('#bdEndPhone .bd-ball .orb .marble');
              return {buttons: out, endBall: ballR, endBallW: ballCS ? ballCS.width : null,
                endMarbleBg: marble ? getComputedStyle(marble).backgroundImage.slice(0,60) : null};
            }""")
            log(ev="endgrid_orb", tag=TAG, orb=orb)
            _egeom = await page.evaluate("""() => {
  const q = (x) => document.querySelector(x);
  const rr = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), w: Math.round(b.width), h: Math.round(b.height)}; };
  const ph = q('#bdEndPhone .bd-phone');
  if (!ph) return {phone:false};
  const inner = ph.querySelector('.bd-inner');
  const foot = ph.querySelector('.bd-foot');
  const ball = ph.querySelector('#bdEndPhone .bd-ball .orb');
  const ics = getComputedStyle(inner);
  const innerPadBottom = Math.round(inner.getBoundingClientRect().bottom - parseFloat(ics.borderBottomWidth));
  const br = ball.getBoundingClientRect();
  return {phone:true, vw: {w: window.innerWidth, h: window.innerHeight}, scrollY: Math.round(window.scrollY),
    phoneRect: rr(ph), innerRect: rr(inner), innerPadBottom: innerPadBottom, footRect: rr(foot), ballRect: rr(ball),
    wholeInViewport: br.top >= 0 && br.bottom <= window.innerHeight && br.left >= 0 && br.right <= window.innerWidth,
    wholeInInner: br.bottom <= innerPadBottom,
    clipBy: br.bottom > innerPadBottom ? 'bd-inner-overflow-hidden' : (br.bottom > window.innerHeight ? 'viewport' : 'none')};
}""")
            log(ev="end_geom", tag=TAG, geom=_egeom)
            await _shot(page, f"{OUT}/pw-{TAG}-end-geom.png")
            _ans = await page.evaluate("() => { let s=null; try{ s=JSON.parse(localStorage.getItem('naya_welcome_right_v1')||'null'); }catch(e){} const fl=document.getElementById('fpWalkFailLine'); return {keys: s&&s.answers?Object.keys(s.answers):[], nkeys: s&&s.answers?Object.keys(s.answers).length:0, idx: s?s.idx:null, reveal: !!(s&&s.reveal), failText: fl?fl.textContent:'', failHidden: fl?fl.hidden:true}; }")
            log(ev="answers_dump", tag=TAG, ans=_ans)
            _wrap = await page.evaluate("""() => { const out=[]; document.querySelectorAll('.fp-walk-endgrid .btn-obs').forEach(b=>{ const r=b.getBoundingClientRect(); const label=[...b.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' '); let lines=0; for(const n of b.childNodes){ if(n.nodeType===3&&n.textContent.trim()){ const rng=document.createRange(); rng.selectNodeContents(n); lines=rng.getClientRects().length; } } out.push({id:b.id, label: label, w: Math.round(r.width), scrollW: b.scrollWidth, clientW: b.clientWidth, textLines: lines, wraps: lines>1 || b.scrollWidth > b.clientWidth+1}); }); return out; }""")
            log(ev="endgrid_wrap", tag=TAG, wrap=_wrap)
        except Exception as e:
            log(ev="end_settle_ERR", tag=TAG, err=str(e)[:200])
        try:
            hub_btn = page.locator('#fpWalkHub').first
            if await hub_btn.is_visible(timeout=5000):
                try:
                    await hub_btn.click(timeout=8000, force=True)
                except Exception as ce:
                    await page.evaluate("() => document.getElementById('fpWalkHub').click()")
                log(ev="tapped_smart_hub", tag=TAG)
                for _ in range(60):
                    await page.wait_for_timeout(2000)
                    if "naya-proof-host" in page.url:
                        break
                log(ev="hub_landing_url", tag=TAG, url=page.url)
                await page.wait_for_timeout(15000)
                hub = await page.evaluate("""() => {
                  const t = (document.body.innerText||'');
                  const ls = {}; try { ['naya.hub.demo.age-range','naya.hub.demo.gender','naya.hub.demo.where','naya.hub.demo.faith','naya.hub.demo.language','naya.hub.demo.loves','naya.hub.demo.skills','naya.hub.demo.goal','nayanet_smart_name','nayanet_smart_alias','naya_walkthrough_identity'].forEach(k=>{ ls[k]=localStorage.getItem(k); }); } catch(e){}
                  const has = (s) => t.indexOf(s) >= 0;
                  return {url: location.href, hasName: has("Fix6nova2"), hasAlias: has('fix6nova'), hasCanada: has('Canada'), hasTech: has('Technology'), hasGoal: has('Build the new internet'), hasAge: has('25'), textLen: t.length, ls: ls,
                    aboutHit: has('About'), skillsHit: has('Skills'), settingsHit: has('Settings')};
                }""")
                log(ev="hub_probe", tag=TAG, hub=hub)
                await _shot(page, f"{OUT}/pw-{TAG}-hub.png")
                log(ev="hub_tabs_skipped_fix6", tag=TAG, note="tabs proven by checker run 3; this round needs landing + back only")
                await page.go_back(wait_until="commit")
                for _ in range(45):
                    await page.wait_for_timeout(2000)
                    e2 = await page.evaluate("() => { const e=document.getElementById('bdEndPhone'); return e ? e.offsetParent!==null : false; }")
                    if e2:
                        break
                end2 = await page.evaluate("""() => { const e=document.getElementById('bdEndPhone'); const imgs=[...document.querySelectorAll('#bdEndPhone img')].map(i=>({src:(i.src||'').slice(-30), complete:i.complete, natW:i.naturalWidth})); const allImgs=[...document.querySelectorAll('img')].filter(i=>!i.complete||i.naturalWidth===0).length; return {endVis: e?e.offsetParent!==null:false, endImgs: imgs, brokenImgs: allImgs, brokenSample: [...document.querySelectorAll('img')].filter(i=>!i.complete||i.naturalWidth===0).slice(0,10).map(i=>(i.src||'').slice(-40))}; }""")
                log(ev="back_to_end", tag=TAG, end2=end2)
                _d4 = await page.evaluate("""() => {
  const all = [...document.querySelectorAll('img')];
  const broken = all.filter((i) => !i.complete || i.naturalWidth === 0);
  const req = new Set(performance.getEntriesByType('resource').map((e) => e.name));
  return {total: all.length, brokenN: broken.length,
    broken: broken.map((i) => ({src: (i.src||'').split('/').pop(), complete: i.complete, natW: i.naturalWidth, requested: req.has(i.src),
      inViewport: (() => { const b = i.getBoundingClientRect(); return b.bottom > 0 && b.top < window.innerHeight; })(),
      loading: i.getAttribute('loading'), top: Math.round(i.getBoundingClientRect().top)})),
    endImgs: [...document.querySelectorAll('#bdEndPhone img')].map((i) => ({src:(i.src||'').slice(-30), complete:i.complete, natW:i.naturalWidth}))};
}""")
                log(ev="d4_broken_srcs", tag=TAG, d4=_d4)
                await _shot(page, f"{OUT}/pw-{TAG}-end-after-back.png")
                await page.reload(wait_until="commit", timeout=300000)
                for _ in range(90):
                    await page.wait_for_timeout(2000)
                    _e3 = await page.evaluate("() => { const e=document.getElementById('bdEndPhone'); return e ? e.offsetParent!==null : false; }")
                    if _e3: break
                _end3 = await page.evaluate("() => { const e=document.getElementById('bdEndPhone'); const q=document.getElementById('fpWalkQ'); const c=document.getElementById('fpWalkCertLine'); const l=document.getElementById('fpWalkLink'); return {endVis: e?e.offsetParent!==null:false, title: q?q.innerText:'', certText: c?c.innerText:'', link: l?l.innerText:''}; }")
                log(ev="reload_after_complete", tag=TAG, end=_end3)
                await page.wait_for_timeout(15000)
                _end3b = await page.evaluate("() => { const c=document.getElementById('fpWalkCertLine'); const l=document.getElementById('fpWalkLink'); return {certText: c?c.innerText:'', link: l?l.innerText:''}; }")
                log(ev="reload_after_complete_settled", tag=TAG, end=_end3b)
                await _shot(page, f"{OUT}/pw-{TAG}-end-after-reload.png")
                dash_btn = page.locator('#fpWalkDash').first
                if await dash_btn.is_visible(timeout=5000):
                    try:
                        await dash_btn.click(timeout=8000, force=True)
                    except Exception as ce:
                        await page.evaluate("() => document.getElementById('fpWalkDash').click()")
                    log(ev="tapped_dashboard", tag=TAG)
                    for _ in range(45):
                        await page.wait_for_timeout(2000)
                        if "naya-proof-host" in page.url or "nayanet.app" in page.url:
                            break
                    log(ev="dashboard_landing_url", tag=TAG, url=page.url)
                    await page.wait_for_timeout(5000)
                    await _shot(page, f"{OUT}/pw-{TAG}-dashboard.png")
        except Exception as e:
            log(ev="endgrid_ERR", tag=TAG, err=str(e)[:300])
        with open(f"{OUT}/pw-{TAG}-log.json", "w") as f:
            json.dump(LOG, f, indent=1)
        await browser.close()

asyncio.run(main())
