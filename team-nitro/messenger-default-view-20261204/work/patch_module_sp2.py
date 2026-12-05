#!/usr/bin/env python3
"""COMPLETION patch 2 — Shawn's corrections 21:33-21:36 MST, on the patched generator.
 S1: the initials. Measured on the rendered module: glyph/orb = 0.54 everywhere
     (the Code Set .54 construction — the same little-initial defect the Hub
     candidate14 fixed). The law lands here: the letter construction goes to
     .80 of the orb, dead centre, in module scope (harvest untouched).
 S2: Active Contacts = the REAL Like Minds cards, combined from the system's own
     card parts (the contact card's orb, its match digit tiles, its alias/name/
     from type, its exact four balls, its CONNECT pill) — the invented row-card
     from patch 1 is deleted. Panel order = most recent conversation, live.
 S3: recency state (store.lastChat), written on opening a conversation and on
     sending in one.
All replacements count-asserted or marker-asserted; a miss aborts untouched."""

P = 'build_proof_module.py'
src = open(P, encoding='utf-8').read()
orig = src

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'COUNT {c} != {n} for anchor: {old[:90]!r}'
    src = src.replace(old, new)

# ---------- S1: initials at .80 + the real-card CSS (dead ccard CSS out) ----------
rep(""".lc-ccard{flex-wrap:wrap;cursor:pointer}
.lc-ccard-mid{display:flex;flex-direction:column;flex:1;min-width:0;text-align:left}
.lc-ccard-match{display:inline-flex;gap:2px;align-items:center}
.lc-ccard-balls{display:flex;gap:8px;width:100%;margin-top:8px;justify-content:flex-end}""",
""".btnset .orb .n-letter{font-size:calc(var(--s)*.8)}
.btnset .orb.nb-official .n-letter{font-size:calc(var(--s)*.8)}
.btnset .orb.fs-ball .glyph .n-letter{font-size:calc(var(--s)*.8)}
.lc-pcard{border-radius:16px;padding:12px 14px;margin:0 0 10px;background:linear-gradient(135deg,rgba(255,255,255,.06) 0%,rgba(255,255,255,.012) 34%,transparent 56%,rgba(0,0,0,.42) 100%),#101013;border:1px solid rgba(255,255,255,.12);text-align:center;cursor:pointer;transition:transform .3s,box-shadow .3s}
.lc-pcard:hover{transform:translateY(-2px);box-shadow:0 14px 24px rgba(0,0,0,.85)}
.lc-pcard-top{display:flex;align-items:flex-start;justify-content:space-between}
.lc-pcard-match{display:inline-flex;align-items:center;gap:2px}
.lc-pcard .alias{font-size:25px;letter-spacing:.05em;margin:4px 0 0}
.lc-pcard .real{font-size:19px;margin:2px 0}
.lc-pcard .from{font-size:17px;margin:2px 0 8px}
.lc-pcard .lc-balls{margin:8px 0 2px}""")

# ---------- S2: the invented card list out; the real Like Minds cards in ----------
start_marker = "function contactCardHTML(id){"
end_marker = "else { openPanel(null); } }); });\n}"
i = src.find(start_marker)
j = src.find(end_marker)
assert i >= 0 and j > i, (i, j)
j_end = j + len(end_marker)
NEW_CARDS = """function likeMindsCardHTML(id){ var p=PEOPLE[id];
  function ball(act, svg){ return '<button class="lc-iconbtn" data-card-act="'+act+'" data-id="'+id+'" aria-label="'+act+' with '+p.alias+'"><span class="orb sym-orb" style="--s:60px">'+svg+'</span></button>'; }
  var dm='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12z"/></svg>';
  var mail='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/></svg>';
  var audio='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><path d="M4 10v4h3l5 4V6l-5 4H4z"/><path d="M15 9a4.5 4.5 0 0 1 0 6M17.5 6.5a8 8 0 0 1 0 11"/></svg>';
  var video='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="6" width="12" height="12" rx="2"/><path d="M15 10.5l6-3.5v10l-6-3.5"/></svg>';
  return '<div class="lc-pcard" data-chat="'+id+'" role="button" tabindex="0" aria-label="Chat with '+p.alias+'">'
    +'<div class="lc-pcard-top"><span class="orb nb-official" data-letter="'+p.letter+'" style="--s:64px"></span>'
    +'<span class="lc-pcard-match"><span style="font-size:17px;margin-right:6px">Your match</span>'+tiles(p.match)+'<span class="lc-tile" style="--tc:#ffffff">%</span></span></div>'
    +'<div class="alias">'+p.alias+'</div><div class="real">'+p.name+'</div><div class="from">'+p.from+' · '+(p.status==='online'?'online now':p.status==='recent'?'recently online':'offline')+'</div>'
    +(p.connected ? '' : '<button class="lc-pill" data-connect="'+id+'" style="--pc:#c2410c;--pcg:rgba(194,65,12,.4)">CONNECT</button>')
    +'<div class="lc-balls">'+ball('dm',dm)+ball('mail',mail)+ball('audio',audio)+ball('video',video)+'</div></div>'; }
function renderContacts(filter){ var el=document.getElementById('contacts-list');
  var ids=ACTIVE.filter(function(id){ return !filter || PEOPLE[id].alias.toLowerCase().indexOf(filter)>=0; });
  ids.sort(function(a,b){ var d=((store.lastChat&&store.lastChat[b])||0)-((store.lastChat&&store.lastChat[a])||0); return d!==0? d : ACTIVE.indexOf(a)-ACTIVE.indexOf(b); });
  el.innerHTML = ids.map(likeMindsCardHTML).join('') || '<p class="lc-empty">Nobody in the active set matches.</p>';
  wireOrbs(el);
  el.querySelectorAll('[data-chat]').forEach(function(card){ card.addEventListener('click',function(){ openConversation(card.getAttribute('data-chat')); }); });
  el.querySelectorAll('[data-connect]').forEach(function(bn){ bn.addEventListener('click',function(e){ e.stopPropagation(); PEOPLE[bn.getAttribute('data-connect')].connected=true; bn.outerHTML='<p style="font-size:17px;color:#2fe89a">Connected ✓</p>'; }); });
  el.querySelectorAll('[data-card-act]').forEach(function(b){ b.addEventListener('click',function(e){ e.stopPropagation(); var id=b.getAttribute('data-id'), act=b.getAttribute('data-card-act');
    if(act==='dm'){ openConversation(id); }
    else if(act==='mail'){ addr=id; addrName=PEOPLE[id].alias; var ai=document.getElementById('addr-in'); if(ai) ai.value=PEOPLE[id].alias; openPanel(null); setMode('mail'); }
    else { openPanel(null); } }); });
}"""
src = src[:i] + NEW_CARDS + src[j_end:]

# ---------- S3: recency state ----------
rep("if(!store.scheduled){ store.scheduled=[]; }",
    "if(!store.scheduled){ store.scheduled=[]; }\nif(!store.lastChat){ store.lastChat={}; }")

# ---------- S4/S5: recency is written when a conversation opens and when you send in one ----------
rep("function openConversation(id){ var p=PEOPLE[id]; if(!p) return; partner=id;",
    "function openConversation(id){ var p=PEOPLE[id]; if(!p) return; partner=id; store.lastChat=store.lastChat||{}; store.lastChat[id]=Date.now(); save();")
rep("if(eff==='dm'){ var conv=document.getElementById('conv');",
    "if(eff==='dm'){ store.lastChat=store.lastChat||{}; store.lastChat[partner]=Date.now(); var conv=document.getElementById('conv');")

assert src != orig
open(P, 'w', encoding='utf-8').write(src)
print('PATCHED build_proof_module.py (patch 2) — initials .80, real Like Minds cards, recency sort')
