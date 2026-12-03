#!/usr/bin/env python3
"""TEAM 3 FIX5 — the two proven FAILs from the fix4 checker verdict.
1. Settings PROFILE SETTINGS read-back: settings-fix24 gains an appended
   FX5 seam that builds the citizen's stored walk answers from the carriers
   the system itself produces (own URL params as forwarded by the Hub,
   the Hub intake store naya.walk.answers on this shared proof-host origin,
   the canonical naya.walk.v1 / naya.settings.v1 stores, and the FX22 Vault
   model when it lands), then (a) renders them as read-back ROWS inside the
   profile view (#view-profile, before the question board) and (b) fills the
   page's own answer store (naya_welcome_right_v1) FILL-ONLY-EMPTY — the
   exact pattern the fix19/fix21 bridges use — so each question's control
   shows the stored answer instead of an empty picker. DISPLAY ONLY: this
   seam never writes the walk/Vault; Settings->walk write-back is NOT
   attempted (blocked on Shawn).
2. Skills stations 7/8: skills-fix30 gains an appended FX5 seam that builds
   the same carried set and feeds it through the page's own applyCitizen —
   industry/skills -> station 7 (walk 23), experience -> station 8 (walk 24),
   plus achievements/education/gift/benefit/unique/work/connect when carried.
   The FX23 Vault bridge above it is untouched and still wins when it lands
   real Vault rows (it re-applies over this seam).
3. Hub hub-r82-fix4: the Skills and Settings room openers now FORWARD the
   answer params the Hub itself was carried (its own location.search) to
   both room iframes, and point at skills-fix30 / settings-fix24.
Every replacement is exact-string, count-asserted. Base bytes otherwise
verbatim (fix4-proven surfaces cannot regress from invented rewrites)."""
import pathlib, sys
D = pathlib.Path(__file__).parent

def patch(path, pairs):
    t = path.read_text(encoding='utf-8', errors='surrogateescape')
    for old, new, n in pairs:
        c = t.count(old)
        assert c == n, f"{path.name}: expected {n} of {old[:80]!r}, found {c}"
        t = t.replace(old, new)
    path.write_text(t, encoding='utf-8', errors='surrogateescape')
    print(f"{path.name}: {len(pairs)} replacements OK")

FWD_KEYS = "['name','country','province','city','gender','age','ethnicity','language','skills','industry','experience','achievements','education','gift','benefit','motto','sport','team','usefor','connect','unique','work','vision','mission','values','faith','loves','thing']"

# ---------- HUB ----------
hub = D / 'hub-r82-fix4.html'
patch(hub, [
    # Skills room -> fix30 file
    ("skills-fix29.html&ref=walkthrough-endflow-fix-20261202&cb=team3fix3",
     "skills-fix30.html&ref=walkthrough-endflow-fix-20261202&cb=team3fix5", 1),
    # Skills opener: forward carried answer params after the alias append
    ("if(a) u+='&alias='+encodeURIComponent(a);",
     "if(a) u+='&alias='+encodeURIComponent(a);"
     " /* FIX5: forward the answer params the Hub itself was carried, so the Skills room renders the citizen's own answers (fix4 checker FAIL 2). */"
     " try{ var _q5=new URLSearchParams(location.search); " + FWD_KEYS + ".forEach(function(k){ var v=_q5.get(k); if(v) u+='&'+k+'='+encodeURIComponent(v); }); }catch(e){}",
     1),
    # Settings room -> fix24 file
    ("settings-fix23.html&ref=walkthrough-endflow-fix-20261202&cb=team3fix3",
     "settings-fix24.html&ref=walkthrough-endflow-fix-20261202&cb=team3fix5", 1),
    # Settings opener: build the frame URL with alias + forwarded params
    ("if(frame){ frame.style.display=''; var _al=''; try{ _al=(localStorage.getItem('nayanet_smart_alias')||'').trim(); }catch(e){} frame.src=V9+(_al?('&alias='+encodeURIComponent(_al)):''); }",
     "if(frame){ frame.style.display=''; var _al=''; try{ _al=(localStorage.getItem('nayanet_smart_alias')||'').trim(); }catch(e){} var _u5=V9+(_al?('&alias='+encodeURIComponent(_al)):'');"
     " /* FIX5: forward the answer params the Hub itself was carried, so Settings PROFILE SETTINGS can read them back (fix4 checker FAIL 1). */"
     " try{ var _q5=new URLSearchParams(location.search); " + FWD_KEYS + ".forEach(function(k){ var v=_q5.get(k); if(v) _u5+='&'+k+'='+encodeURIComponent(v); }); }catch(e){}"
     " frame.src=_u5; }",
     1),
])

# ---------- SKILLS ----------
SKILLS_SEAM = r"""
<script>
/* SKILLS FIX5 — CARRIED-ANSWERS BRIDGE (appended seam, in place; base =
   skills-fix29 bytes verbatim, nothing above changed; strip this seam and
   fix29 returns byte for byte).
   THE FIX4 CHECKER FAIL: station 7 (industry & skills, walk 23) and
   station 8 (experience, walk 24) rendered the empty-state placeholder
   ("Your industry and skills show here once you answer them in the
   walkthrough") even though the citizen's answers were carried to the Hub
   and the About room renders them from that same set. Root cause: this
   page's only citizen source was the FX23 Vault bridge (Supabase rows by
   alias); the carried set the Hub holds — its own URL params, stored by
   the Hub intake as localStorage['naya.walk.answers'] on this shared
   proof-host origin — never crossed into this frame, and the Hub's Skills
   opener forwarded only the alias.
   THIS SEAM adds that missing reader, and nothing else:
   1. Sources, in order (later sources only fill what earlier ones left
      empty): (a) this frame's own URL/hash params (the Hub FIX5 opener
      forwards the full carried set); (b) localStorage['naya.walk.answers']
      (the Hub intake store, same origin); (c) the canonical stores
      naya.walk.v1 (byWalk / answers.personal) and naya.settings.v1
      (answers / byWalk) when they exist on this origin.
   2. The mapped set is fed through the page's OWN applyCitizen — the same
      function the FX23 Vault bridge uses — so stations render exactly as
      a Vault-fed citizen's do: gift 18, benefit 19, unique 20, work 21,
      connect 22, industry+skills 23 (station 7), experience 24
      (station 8), achievements 25, education 26.
   3. The FX23 Vault bridge is untouched: when it lands real Vault rows it
      re-applies over this seam with the citizen's saved answers.
   Nothing is written anywhere by this seam except its own report key.
   Probe surface: window.__fx5SkillsReport(). */
(function(){
  'use strict';
  var st = { stage:'init', sources:[], applied:false, keys:[] };
  function clean(s){ if(s==null||typeof s==='boolean') return ''; var v=String(s); return /^(false|true|undefined|null)$/.test(v.trim()) ? '' : v.replace(/\s+/g,' ').trim(); }
  function tryJSON(s){ try{ return JSON.parse(s); }catch(e){ return null; } }
  function grabParams(){
    var qp={};
    var grab=function(str){ String(str||'').split('&').forEach(function(pair){ var eq=pair.indexOf('='); if(eq<0) return; var k=pair.slice(0,eq), v=pair.slice(eq+1); try{ k=decodeURIComponent(k); v=decodeURIComponent(v.replace(/\+/g,' ')); }catch(e){} qp[k.toLowerCase()]=v; }); };
    if(location.search) grab(location.search.replace(/^\?/,''));
    if(location.hash){ var h=location.hash.replace(/^#/,''); var hi=h.indexOf('?'); grab(hi>=0?h.slice(hi+1):h); }
    return qp;
  }
  function build(){
    var byWalk={}, named={}, name='', alias='';
    function bw(i,v){ v=clean(v); if(v && !byWalk[i]) byWalk[i]=v; }
    function nm(k,v){ v=clean(v); if(v && !named[k]) named[k]=v; }
    function fromAnswers(a, src){
      if(!a || typeof a!=='object') return;
      var got=false;
      if(a.name && !name){ name=clean(a.name); got=true; }
      bw(18,a.gift); bw(19,a.benefit||a.usefor||a.useFor); bw(20,a.unique); bw(21,a.work);
      bw(22,a.connect); bw(24,a.experience); bw(25,a.achievements); bw(26,a.education);
      if(a.industry) nm('industry-skills', a.industry);
      if(a.skills) nm('skills', a.skills);
      if(a.connectown||a.connectOwn) nm('connectown', a.connectown||a.connectOwn);
      if(a.cats) nm('cats', a.cats);
      ['gift','benefit','unique','work','connect','experience','achievements','education','industry','skills'].forEach(function(k){ if(clean(a[k])) got=true; });
      if(got && st.sources.indexOf(src)<0) st.sources.push(src);
    }
    var qp = grabParams();
    fromAnswers(qp, 'url-params');
    if(qp.alias) alias=clean(qp.alias).toLowerCase();
    try{ var wa=tryJSON(localStorage.getItem('naya.walk.answers')||'null'); if(wa) fromAnswers(wa.answers||wa, 'hub-intake-store'); }catch(e){}
    try{ var w=tryJSON(localStorage.getItem('naya.walk.v1')||'null');
      if(w){ if(w.name && !name) name=clean(w.name); if(w.alias && !alias) alias=String(w.alias).toLowerCase();
        if(w.byWalk) Object.keys(w.byWalk).forEach(function(i){ bw(i, w.byWalk[i]); });
        if(w.answers) fromAnswers(w.answers.personal||w.answers, 'walk-store'); } }catch(e){}
    try{ var s=tryJSON(localStorage.getItem('naya.settings.v1')||'null');
      if(s){ if(s.answers){ if(s.answers['industry-skills']) nm('industry-skills', s.answers['industry-skills']); if(s.answers['skills']) nm('skills', s.answers['skills']); }
        if(s.byWalk) Object.keys(s.byWalk).forEach(function(i){ bw(i, s.byWalk[i]); }); } }catch(e){}
    if(!alias){ try{ alias=clean(localStorage.getItem('nayanet_smart_alias')||'').toLowerCase(); }catch(e){} }
    return { byWalk:byWalk, named:named, name:name, alias:alias };
  }
  function run(){
    var m = build();
    var has = Object.keys(m.byWalk).length || Object.keys(m.named).length;
    st.keys = Object.keys(m.byWalk).concat(Object.keys(m.named));
    if(!has){ st.stage='empty'; return; }
    if(typeof applyCitizen !== 'function'){ st.stage='no-apply'; return; }
    try{ applyCitizen(m, m.alias); st.applied=true; st.stage='applied'; }catch(e){ st.stage='error'; st.error=String(e&&e.message||e).slice(0,160); }
    try{ localStorage.setItem('naya_skills_carried_fix5', JSON.stringify({stage:st.stage, sources:st.sources, keys:st.keys})); }catch(e){}
  }
  window.__fx5SkillsReport = function(){ return { stage:st.stage, sources:st.sources, applied:st.applied, keys:st.keys, error:st.error||'' }; };
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', function(){ run(); setTimeout(run,1200); setTimeout(run,3500); });
  else { run(); setTimeout(run,1200); setTimeout(run,3500); }
})();
</script>
</body>"""
patch(D / 'readers/skills-fix30.html', [
    ("settings-fix23.html", "settings-fix24.html", 1),
    ("</body>", SKILLS_SEAM, 1),
])

# ---------- SETTINGS ----------
SETTINGS_SEAM = r"""
<script>
/* SETTINGS FIX5 — PROFILE READ-BACK (appended seam, in place; base =
   settings-fix23 bytes verbatim, nothing above changed; strip this seam
   and fix23 returns byte for byte).
   THE FIX4 CHECKER FAIL: clicking Profile settings landed on a fresh
   question flow ("What country are you from?", empty picker) and NONE of
   the citizen's stored walk answers rendered in any frame. Root cause:
   this page's citizen sources were the Vault bridges (fix19/fix21 fill
   the answer store from Supabase rows by alias; FX22 displays a Vault
   board on the HOME view only). The carried set the Hub holds — its URL
   params, stored by the Hub intake as localStorage['naya.walk.answers']
   on this shared proof-host origin — never crossed into this frame, the
   Hub's Settings opener forwarded only the alias, and the profile view
   itself had no read-back display at all.
   THIS SEAM adds the read-back, DISPLAY ONLY:
   1. Sources, in order (fill-only-empty): (a) this frame's own URL/hash
      params (the Hub FIX5 opener forwards the full carried set);
      (b) localStorage['naya.walk.answers'] (Hub intake, same origin);
      (c) the canonical stores naya.walk.v1 / naya.settings.v1;
      (d) the FX22 Vault model when it lands (polled).
   2. READ-BACK ROWS inside the profile view (#view-profile), inserted
      before the question board, re-injected by MutationObserver: Name,
      Country, Province, City, Gender, Age, Ethnicity, Language, Skills,
      Industry, Gift, Benefit, Sport, Team, Motto, Use for, Connect with —
      every row the carried set actually carries, values as stored,
      textContent only. The board is cloned from the page's own FX22
      board construction (ib-layer + rows), no new section style.
   3. The page's OWN answer store (naya_welcome_right_v1 — the store
      renderQuestion reads via dmGet) is filled FILL-ONLY-EMPTY with the
      mapped answers (country->nationality, city, language, gender, age,
      ethnicity, skills, connect->connect_with, thing) — the exact
      pattern the fix19/fix21 bridges already use — so each question's
      control shows the citizen's stored answer instead of an empty
      picker. This seam never writes the walk, never writes the Vault:
      the Settings->walk WRITE-BACK direction is Shawn's open gate and
      is NOT built here.
   Probe surface: window.__fx5SettingsReport(). */
(function(){
  'use strict';
  var SKEY = 'naya_welcome_right_v1';
  var st = { stage:'init', sources:[], rows:0, filled:[] };
  function clean(s){ if(s==null||typeof s==='boolean') return ''; var v=String(s); return /^(false|true|undefined|null)$/.test(v.trim()) ? '' : v.replace(/\s+/g,' ').trim(); }
  function tryJSON(s){ try{ return JSON.parse(s); }catch(e){ return null; } }
  function grabParams(){
    var qp={};
    var grab=function(str){ String(str||'').split('&').forEach(function(pair){ var eq=pair.indexOf('='); if(eq<0) return; var k=pair.slice(0,eq), v=pair.slice(eq+1); try{ k=decodeURIComponent(k); v=decodeURIComponent(v.replace(/\+/g,' ')); }catch(e){} qp[k.toLowerCase()]=v; }); };
    if(location.search) grab(location.search.replace(/^\?/,''));
    if(location.hash){ var h=location.hash.replace(/^#/,''); var hi=h.indexOf('?'); grab(hi>=0?h.slice(hi+1):h); }
    return qp;
  }
  var FIELDS = ['name','country','province','city','gender','age','ethnicity','language','skills','industry','gift','benefit','sport','team','motto','usefor','connect','thing','mission','vision','unique','work','experience','education','values','faith'];
  function collect(){
    var A={};
    function take(a, src){ if(!a||typeof a!=='object') return; var got=false;
      FIELDS.forEach(function(k){ var v=clean(a[k]); if(v && !A[k]){ A[k]=v; got=true; } });
      if(a.useFor && !A.usefor) A.usefor=clean(a.useFor);
      if(got && st.sources.indexOf(src)<0) st.sources.push(src); }
    take(grabParams(), 'url-params');
    try{ var wa=tryJSON(localStorage.getItem('naya.walk.answers')||'null'); if(wa) take(wa.answers||wa, 'hub-intake-store'); }catch(e){}
    try{ var w=tryJSON(localStorage.getItem('naya.walk.v1')||'null'); if(w){ if(w.name) take({name:w.name}, 'walk-store'); if(w.answers) take(w.answers.personal||w.answers, 'walk-store'); } }catch(e){}
    try{ var s=tryJSON(localStorage.getItem('naya.settings.v1')||'null'); if(s && s.answers){ var m={}; if(s.answers['industry-skills']) m.industry=s.answers['industry-skills']; if(s.answers['skills']) m.skills=s.answers['skills']; take(m, 'settings-store'); } }catch(e){}
    try{ if(window.__fx22SettingsReport){ var r=window.__fx22SettingsReport(); if(r && r.model){ var md=r.model; take({name:md.name, country:md.country, province:md.province, city:md.city, age:md.age, language:md.language, gender:md.gender, ethnicity:md.ethnicity, skills:md.skills, industry:md.industry, gift:md.gift, connect:md.connect, usefor:md.usefor}, 'fx22-vault-model'); } } }catch(e){}
    return A;
  }
  var LABELS = [['name','Name'],['country','Country'],['province','Province'],['city','City'],['gender','Gender'],['age','Age'],['ethnicity','Ethnicity'],['language','Language'],['skills','Skills'],['industry','Industry'],['gift','Gift'],['benefit','Benefit'],['sport','Sport'],['team','Team'],['motto','Motto'],['usefor','Use for'],['connect','Connect with']];
  function ensureStyle(){
    if(document.getElementById('fx5-style')) return;
    var el=document.createElement('style'); el.id='fx5-style';
    el.textContent = '#fx5-readback{flex:0 0 auto;width:100%;box-sizing:border-box;margin:0 0 12px}'
      + '#fx5-readback .ib-layer-body{padding:16px 18px;display:flex;flex-direction:column;gap:12px;width:100%;box-sizing:border-box}'
      + '.fx5-row{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;width:100%;box-sizing:border-box}'
      + '.fx5-name{font-size:19px;font-weight:600;color:#fff;text-shadow:0 1px 0 #000,0 0 12px rgba(255,255,255,.22);flex:0 0 auto}'
      + '.fx5-val{font-size:17px;color:#fff;text-align:right;overflow-wrap:anywhere}';
    (document.head||document.documentElement).appendChild(el);
  }
  function render(A){
    var view=document.getElementById('view-profile'); if(!view) return false;
    var rows=LABELS.filter(function(p){ return !!A[p[0]]; });
    if(!rows.length) return false;
    var sig=rows.map(function(p){ return p[0]+'='+A[p[0]]; }).join('|');
    var old=document.getElementById('fx5-readback');
    if(old && old.getAttribute('data-sig')===sig) return true;
    if(old) old.remove();
    ensureStyle();
    var board=document.createElement('div'); board.id='fx5-readback'; board.setAttribute('data-sig', sig);
    var layer=document.createElement('div'); layer.className='ib-layer'; layer.style.setProperty('--lc','#0f52ba');
    var body=document.createElement('div'); body.className='ib-layer-body';
    var kick=document.createElement('div'); kick.className='sr-kicker'; kick.textContent='Your Profile — From Your Walkthrough';
    body.appendChild(kick);
    rows.forEach(function(p){
      var r=document.createElement('div'); r.className='fx5-row'; r.setAttribute('data-field', p[1]);
      var n=document.createElement('span'); n.className='fx5-name'; n.textContent=p[1];
      var v=document.createElement('span'); v.className='fx5-val'; v.textContent=A[p[0]];
      r.appendChild(n); r.appendChild(v); body.appendChild(r);
    });
    layer.appendChild(body); board.appendChild(layer);
    var qb=document.getElementById('sr-q-board');
    if(qb && qb.parentNode===view) view.insertBefore(board, qb); else view.insertBefore(board, view.firstChild);
    st.rows=rows.length;
    return true;
  }
  function fillStore(A){
    try{
      var s=tryJSON(localStorage.getItem(SKEY)||'null')||{}; if(!s.answers) s.answers={};
      var map={ nationality:A.country, city:A.city, language:A.language, gender:A.gender, age:A.age, ethnicity:A.ethnicity, skills:A.skills, connect_with:A.connect, thing:A.thing };
      var changed=false;
      Object.keys(map).forEach(function(k){ var v=clean(map[k]); if(v && typeof s.answers[k]!=='string'){ s.answers[k]=v; changed=true; if(st.filled.indexOf(k)<0) st.filled.push(k); } });
      if(changed) localStorage.setItem(SKEY, JSON.stringify(s));
    }catch(e){}
  }
  function run(){
    var A=collect();
    if(!Object.keys(A).length){ st.stage='empty'; return; }
    fillStore(A);
    if(render(A)) st.stage='applied'; else if(st.stage==='init') st.stage='waiting-view';
    try{ localStorage.setItem('naya_settings_readback_fix5', JSON.stringify({stage:st.stage, sources:st.sources, rows:st.rows, filled:st.filled})); }catch(e){}
  }
  window.__fx5SettingsReport = function(){ return { stage:st.stage, sources:st.sources, rows:st.rows, filled:st.filled }; };
  function boot(){ run(); setTimeout(run,1200); setTimeout(run,3500); setTimeout(run,7000);
    try{ if(window.MutationObserver) new MutationObserver(function(){ run(); }).observe(document.body, { childList:true, subtree:true }); }catch(e){} }
  if(document.readyState==='complete') setTimeout(boot, 60);
  else window.addEventListener('load', function(){ setTimeout(boot, 60); });
})();
</script>
</body>"""
patch(D / 'settings/settings-fix24.html', [
    ("</body>", SETTINGS_SEAM, 1),
])
print("PATCH FIX5 DONE")
