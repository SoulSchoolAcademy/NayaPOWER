#!/usr/bin/env python3
"""COMPLETION patch on the PROOF MODULE generator.
Shawn, 2026-12-04: the Smart Post completion (21:17) + base correction (21:19 —
the proof module is the current truth, NOT candidate21) + completion order (21:20)
+ composer corrections (21:22-21:24) + mail layout ruling (21:25-21:28).

What it does, in the proof-module lineage only:
 1. Smart Post: a Post send stores the whole stack (blocks + crown image) and the
    feed face renders the landed post as the Hub intelligent block (gboard board,
    elevated section cards in the standing order/colour flow), with Rate the
    Intelligence + Love/Like/Comment/Share. Mail never carries rating/sharing.
 2. Mail+Post: the recipient gets a link ping in the conversation, never the post.
 3. Destinations at SEND time (composer corrections #3): the inert feed chips are
    gone; Send (Post or Mail) opens an in-frame sheet — Personal · Business ·
    World -> world picker. (The mail-cats chips were proven inert in code: their
    wiring only toggled aria-pressed and the mail formatter hard-coded 'Personal'.)
 4. Recipient by combo (#5): pick from the dropdown list or type a name. No chips.
 5. The one rail (layout ruling): INBOX · UNREAD · SENT · SCHEDULED · SMART POSTS ·
    DRAFTS as real-object rows + the people doors, one rail system. Mobile: a
    drawer behind the rail button. Desktop >=1024: rail 1/3, main 2/3.
 6. Later orb in the box: schedules the stack into SCHEDULED for real.
Every replacement is count-asserted; a miss aborts the patch untouched."""
import sys

P = 'build_proof_module.py'
src = open(P, encoding='utf-8').read()
orig = src

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'COUNT {c} != {n} for anchor: {old[:90]!r}'
    src = src.replace(old, new)

# ================= A1: CSS =================
CSS = r"""
/* ===== COMPLETION ROUND: Smart Post · send-time destinations · recipient combo · Later · the one rail ===== */
.lc-sp{margin:0 0 16px}
.lc-sp .gboard-head{cursor:default}
.lc-sp-feedline{margin:0 0 2px;font-size:17px;color:#fff}
.lc-sp-feedline b{color:#d4a017;font-weight:400}
.lc-sp-sec h4{display:flex;align-items:center;gap:9px;margin:0 0 5px;font-size:17px;font-weight:400;letter-spacing:.1em;color:#fff}
.lc-sp-sec h4 .jewel{width:22px;height:22px}
.lc-sp-sec p{margin:0;font-size:17px;line-height:1.45;color:#fff}
.lc-sp-nut p{font-size:19px;text-align:center;line-height:1.5}
.lc-sp-imgcard{padding:10px}
.lc-sp-imgcard img{display:block;width:100%;height:auto;border-radius:10px}
.lc-sp-rate{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:14px 2px 0}
.lc-sp-ratelab{font-size:17px;margin-right:4px}
.lc-sp-star{background:none;border:0;padding:2px;cursor:pointer;line-height:0;transition:transform .3s}
.lc-sp-star:hover{transform:translateY(-2px)}
.lc-sp-star svg{width:26px;height:26px;fill:rgba(255,255,255,.07);stroke:#d4a017;stroke-width:1.3}
.lc-sp-star.on svg{fill:url(#gGold)}
.lc-sp-social{display:flex;gap:8px;flex-wrap:wrap;margin:10px 2px 0}
.lc-sp-act{display:inline-flex;align-items:center;gap:7px}
.lc-sp-act svg{width:19px;height:19px;display:block}
.lc-sp-act .lc-tile{min-width:20px;height:24px}
.lc-sp-comments{margin:10px 2px 0}
.lc-sp-comment{display:flex;gap:8px;align-items:flex-start;margin:0 0 8px}
.lc-sp-cbub{flex:1;padding:10px 12px}
.lc-sp-cbub p{margin:0;font-size:17px;line-height:1.45}
.lc-sp-cbub .who{color:#d4a017;margin:0 0 2px}
.lc-sp-cbox{display:none;gap:8px;align-items:flex-start;margin:10px 2px 0}
.lc-sp-cbox.on{display:flex}
.lc-sp-cbox textarea{flex:1;min-height:44px;background:#050607;border:1.5px solid rgba(255,255,255,.3);border-radius:12px;color:#fff;font-family:inherit;font-size:17px;padding:10px;outline:none;resize:none}
.lc-sp-cbox textarea::placeholder{color:#fff}
.lc-sp-cbox textarea:focus{border-color:#fff;box-shadow:0 0 14px rgba(255,255,255,.25)}
.lc-sp-linkchip{margin-top:8px;display:inline-flex;align-items:center;gap:7px}
.lc-sp-linkchip svg{width:18px;height:18px}
@keyframes lc-sp-flash{0%,100%{box-shadow:0 0 0 0 rgba(212,160,23,0)}25%,60%{box-shadow:0 0 0 3px #d4a017,0 0 26px rgba(212,160,23,.55)}}
.lc-sp-flash{animation:lc-sp-flash 1.8s ease}
.lc-combo{position:relative}
.lc-combo-list{margin-top:8px}
.lc-combo-list .lc-person{margin:0 0 8px}
.lc-mp{margin-top:10px}
.lc-mp-row{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:linear-gradient(135deg,rgba(255,255,255,.06) 0%,rgba(255,255,255,.012) 34%,transparent 56%,rgba(0,0,0,.42) 100%),#101013;border:1.5px solid rgba(255,255,255,.14);border-radius:16px;padding:10px 12px;cursor:pointer;color:#fff;font-family:inherit;font-size:17px;transition:transform .3s,box-shadow .3s,border-color .3s}
.lc-mp-row:hover{transform:translateY(-2px)}
.lc-mp-row[aria-pressed="true"]{border-color:#d4a017;box-shadow:0 0 14px rgba(212,160,23,.45)}
.lc-main{display:flex;flex-direction:column;flex:1 1 auto;min-width:0;min-height:0}
.lc-rail{display:none}
#btn-rail{position:relative;flex:none}
.lc-badge{position:absolute;top:-2px;right:-2px;min-width:20px;height:20px;border-radius:999px;background:#c62828;color:#fff;font-size:17px;line-height:20px;text-align:center;padding:0 5px;box-shadow:0 4px 8px rgba(0,0,0,.7);z-index:2}
.lc-railn{margin-left:auto;display:inline-flex;gap:2px;align-items:center}
.lc-railrow[aria-pressed="true"]{border-color:#fff;box-shadow:0 0 14px rgba(255,255,255,.28)}
.lc-rail-lab{font-size:17px;letter-spacing:.08em;margin:14px 2px 8px;color:#fff}
.lc-inbox{cursor:pointer}
.lc-inbox.unread{border-color:rgba(198,40,40,.6)}
@media (max-width:1023px){
 .lc-rail{display:flex;flex-direction:column;position:absolute;top:0;left:0;bottom:0;width:min(300px,82%);z-index:40;padding:14px;transform:translateX(-106%);transition:transform .35s ease;background:linear-gradient(135deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,.01) 34%,transparent 56%,rgba(0,0,0,.42) 100%),repeating-linear-gradient(45deg,rgba(255,255,255,.035) 0 1px,transparent 1px 6px),#08080a;box-shadow:24px 0 48px rgba(0,0,0,.65);overflow-y:auto}
 .lc-rail.on{transform:none}
}
@media (min-width:1024px){
 .lc-app{max-width:none;width:100%;margin:0;flex-direction:row}
 .lc-rail{display:flex;flex-direction:column;flex:1 1 0;min-width:0;padding:18px 14px;overflow-y:auto;border-right:1.5px solid rgba(255,255,255,.12);background:linear-gradient(135deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,.01) 34%,transparent 56%,rgba(0,0,0,.42) 100%),repeating-linear-gradient(45deg,rgba(255,255,255,.035) 0 1px,transparent 1px 6px),#08080a}
 .lc-main{flex:2 1 0}
 #btn-rail{display:none}
 .lc-rail-x{display:none}
 .lc-panel.on{position:relative;inset:auto;flex:1 1 0;min-width:280px;border-left:1.5px solid rgba(255,255,255,.12)}
}
@media (max-width:1023px){
 .lc-panel{left:auto;right:0;width:min(400px,94%);transform:translateX(106%);transition:transform .35s ease,visibility .35s;display:flex;visibility:hidden}
 .lc-panel.on{transform:none;visibility:visible}
}
.lc-tabs{display:flex;gap:8px;padding:10px 16px 2px;flex-wrap:nowrap;overflow-x:auto}
.lc-tab{display:inline-flex;align-items:center;gap:9px;height:48px;flex:none;padding:0 16px 0 10px;border-radius:999px;background:linear-gradient(180deg,#171720,#0f0f15 55%,#020203);border:1.5px solid rgba(255,255,255,.2);box-shadow:0 10px 18px rgba(0,0,0,.85);color:#fff;font-family:inherit;font-size:17px;cursor:pointer;transition:transform .3s,box-shadow .3s}
.lc-tab:hover{transform:translateY(-2px);box-shadow:0 14px 24px rgba(0,0,0,.85),0 0 14px rgba(255,255,255,.22)}
.lc-ccard{flex-wrap:wrap;cursor:pointer}
.lc-ccard-mid{display:flex;flex-direction:column;flex:1;min-width:0;text-align:left}
.lc-ccard-match{display:inline-flex;gap:2px;align-items:center}
.lc-ccard-balls{display:flex;gap:8px;width:100%;margin-top:8px;justify-content:flex-end}
"""
rep(" .lc-time{letter-spacing:0}\n}\n", " .lc-time{letter-spacing:0}\n}\n" + CSS)

# ================= A2: rail + main wrapper opens =================
RAIL = r"""
  <aside class="lc-rail" id="rail" aria-label="Mail — categories and people, the one rail">
    <div class="lc-crow"><h2 style="flex:1">Mail</h2><button class="lc-iconbtn lc-rail-x" id="rail-x" aria-label="Close the rail"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <p class="sub" style="font-size:17px;margin:0 0 10px">One rail — your categories and your people.</p>
    <div id="rail-cats"></div>
    <p class="lc-rail-lab">PEOPLE</p>
    <button class="lc-person" id="rail-contacts"><span class="jewel" style="--jc:#2fe89a;--jcg:rgba(47,232,154,.72)"></span><span class="pn">Active Contacts</span><span class="ps">online now</span></button>
    <button class="lc-person" id="rail-lists"><span class="jewel" style="--jc:#8e24aa;--jcg:rgba(142,36,170,.72)"></span><span class="pn">Smart Lists</span><span class="ps">by category</span></button>
  </aside>
  <div class="lc-main">
  <div class="lc-tabs" aria-label="Top tabs">
    <button class="lc-tab" id="tab-contacts"><span class="orb sym-orb" style="--s:32px"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#fff" stroke-width="2"><circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.6-3 2.8-4.5 5.5-4.5S13.9 16 14.5 19"/><circle cx="17" cy="9" r="2.4"/><path d="M15.5 14.7c2.3.2 4.3 1.6 5 4.3"/></svg></span><span>Active Contacts</span></button>
    <button class="lc-tab" id="tab-lists"><span class="orb sym-orb" style="--s:32px"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#fff" stroke-width="2"><path d="M8 6h12M8 12h12M8 18h12"/><circle cx="4.5" cy="6" r="1.3" fill="#fff"/><circle cx="4.5" cy="12" r="1.3" fill="#fff"/><circle cx="4.5" cy="18" r="1.3" fill="#fff"/></svg></span><span>Smart Lists</span></button>
    <button class="lc-tab" id="tab-compose"><span class="orb sym-orb" style="--s:32px"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="#fff" stroke-width="2"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5Z"/></svg></span><span>Compose</span></button>
  </div>"""
rep('<div class="btnset"><div class="lc-app" id="app">', '<div class="btnset"><div class="lc-app" id="app">' + RAIL)

# ================= A3: the rail button in the top bar =================
rep('  <div class="lc-top">\n    <div class="who">',
    '  <div class="lc-top">\n    <button class="lc-iconbtn" id="btn-rail" aria-label="Open the mail rail — categories and people"><span class="orb sym-orb" style="--s:40px" role="img" aria-label="Mail rail"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9.5 4v16"/></svg></span><span class="lc-badge" id="rail-badge" hidden></span></button>\n    <div class="who">')

# ================= A4: mail face — chips retire, the rail organizes =================
rep('<p class="lc-empty" style="margin-top:0">Your mail, by category. What you send as Mail lands here.</p><div id="mail-cats"><button class="lc-chip" aria-pressed="true" style="--pc:#8e24aa;--pcg:rgba(142,36,170,.5)">Personal</button><button class="lc-chip" aria-pressed="false" style="--pc:#0f52ba;--pcg:rgba(15,82,186,.5)">Business / Work</button><button class="lc-chip" aria-pressed="false" style="--pc:#d4a017;--pcg:rgba(212,160,23,.5)">Worlds</button></div><div id="mail-list">',
    '<p class="lc-empty" style="margin-top:0">Your mail lives in the rail — Inbox · Unread · Sent · Scheduled · Smart Posts · Drafts.</p><div id="mail-list">')

# ================= A5: main wrapper closes before the panels =================
rep('\n  <div class="lc-panel" id="panel-contacts"', '\n  </div>\n  <div class="lc-panel" id="panel-contacts"')

# ================= A6: the send-time destination sheet =================
SHEET = r"""
  <div class="lc-panel" id="panel-dest" role="dialog" aria-label="Choose where this goes">
    <div class="lc-crow"><h2 style="flex:1" id="dest-title">Post it where?</h2><button class="lc-iconbtn" data-close aria-label="Close — back to writing"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="17" height="17" stroke="#fff" stroke-width="2.4" fill="none"><path d="M5 5l14 14M19 5L5 19"/></svg></span></button></div>
    <p class="sub" id="dest-sub">Pick the feed — the post lands there the moment you choose.</p>
    <div class="scroll2">
      <button class="lc-person" data-dest="Personal"><span class="jewel" style="--jc:#07925f;--jcg:rgba(7,146,95,.72)"></span><span class="pn">Personal</span><span class="ps" id="dest-sub-personal">Your personal feed</span></button>
      <button class="lc-person" data-dest="Business"><span class="jewel" style="--jc:#0f52ba;--jcg:rgba(15,82,186,.72)"></span><span class="pn">Business</span><span class="ps" id="dest-sub-business">Your business feed</span></button>
      <button class="lc-person" id="dest-world" aria-expanded="false"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">World</span><span class="ps">Pick your world</span></button>
      <div id="world-list" hidden>
        <button class="lc-person" data-world="Naya Academy"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">Naya Academy</span><span class="ps">Your world</span></button>
        <button class="lc-person" data-world="AI Masterclass"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">AI Masterclass</span><span class="ps">Your world</span></button>
        <button class="lc-person" data-world="Fast Action Club"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span class="pn">Fast Action Club</span><span class="ps">Your world</span></button>
      </div>
    </div>
  </div>"""
rep('<div class="scroll2 lc-card" id="card-body"></div>\n  </div>',
    '<div class="scroll2 lc-card" id="card-body"></div>\n  </div>' + SHEET)

# ================= A7/A8: destination rows — combo in, chips out =================
rep('<div class="lc-dest" id="dest-mail"><p class="lab">Mail it to:</p><div id="addr-row"></div></div>',
    '<div class="lc-dest" id="dest-mail"><p class="lab">Mail it to — pick a name, or type one:</p><div class="lc-combo"><input class="lc-search lc-combo-in" id="addr-in" type="text" placeholder="Type a name, or pick from the list" autocomplete="off" aria-label="Mail it to — pick a name, or type one"><div class="lc-combo-list" id="addr-list" hidden></div></div></div>')
rep('<div class="lc-dest" id="dest-post"><p class="lab">Post it to this feed:</p><div id="feed-row"></div></div>',
    '<div class="lc-dest" id="dest-post"><p class="lab">You choose where it lands when you send — Personal, Business, or one of your Worlds.</p><div class="lc-mp"><button class="lc-mp-row" id="mp-toggle" type="button" aria-pressed="false"><span class="jewel" style="--jc:#d4a017;--jcg:rgba(212,160,23,.72)"></span><span>Mail + Post — they get the link, never the post</span></button><div id="mp-who" hidden><p class="lab">Mail the link to — pick a name, or type one:</p><div class="lc-combo"><input class="lc-search lc-combo-in" id="mp-in" type="text" placeholder="Type a name, or pick from the list" autocomplete="off" aria-label="Mail the link to — pick a name, or type one"><div class="lc-combo-list" id="mp-list" hidden></div></div></div></div></div>')

# ================= A9: the Later orb joins the in-box controls =================
rep('      <button class="lc-iconbtn" id="btn-mic"',
    '      <button class="lc-iconbtn" id="btn-later" title="Later — schedule it; it waits in Scheduled" aria-label="Later — schedule this; it waits in Scheduled"><span class="orb sym-orb" style="--s:40px"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg></span></button>\n      <button class="lc-iconbtn" id="btn-mic"')

# ================= A10: state =================
rep("var dest='dm', addr='wrena', feed='Personal', crown=false, crownSrc=null, rimIdx=3;",
    "var dest='dm', addr='wrena', feed='Personal', crown=false, crownSrc=null, rimIdx=3;\n"
    "var addrName='Wrena', mcat='Personal', mailPost=false, mpAddr='wrena', mpLabel='Wrena', pendingPing=null, curMailCat='inbox', schedItem=null, sheetFor='post', partner='naya';\n"
    "var MAILCATS=[['inbox','Inbox','#0f52ba'],['unread','Unread','#c62828'],['sent','Sent','#7d00e6'],['scheduled','Scheduled','#d4a017'],['posts','Smart Posts','#07925f'],['drafts','Drafts','#c2410c']];")

# ================= A11: store normalization (received + scheduled) =================
rep("function save(){ try{ localStorage.setItem('lc-store-v1', JSON.stringify(store)); }catch(e){} }",
    "function save(){ try{ localStorage.setItem('lc-store-v1', JSON.stringify(store)); }catch(e){} }\n"
    "if(!store.received){ store.received=[{from:'wrena',cat:'Personal',blocks:['The new boards are in — graphite, elevated, alive. Take a look when you land.'],text:'The new boards are in — graphite, elevated, alive. Take a look when you land.',read:false},{from:'terra',cat:'Business',blocks:['Infrastructure held all night. The rail you asked for is on my list next.'],text:'Infrastructure held all night. The rail you asked for is on my list next.',read:true}]; }\n"
    "if(!store.scheduled){ store.scheduled=[]; }")

# ================= A12: Smart Post + mail-view builders (before renderStores) =================
FUNCS = r"""  var SP_SECTIONS=[['In a Nutshell','#7d00e6'],['Child Note','#0f52ba'],['Grandma Note','#07925f'],['What It Means','#d4a017'],['Why It Matters','#c2410c'],['How to Apply','#c62828'],["What's In It For You",'#a21caf']];
  var SP_STAR='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.3L12 17.1l-5.7 3.1 1.2-6.3L2.8 9.5l6.4-.8L12 2.8Z"/></svg>';
  var SP_LINK='<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M10 14a5 5 0 0 0 7.1 0l2.8-2.8a5 5 0 0 0-7-7.1L11.2 5.8"/><path d="M14 10a5 5 0 0 0-7.1 0L4.1 12.8a5 5 0 0 0 7 7.1l1.7-1.7"/></svg>';
  var SP_BUBBLE='<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12Z"/></svg>';
  function spTiles(n, c){ return String(Math.max(0, n)).split('').map(function(d){ return '<span class="lc-tile" style="--tc:'+c+'">'+d+'</span>'; }).join(''); }
  function flashBtn(b, msg){ var o=b.innerHTML; b.innerHTML='<span style="font-size:17px">'+msg+'</span>'; setTimeout(function(){ b.innerHTML=o; }, 1500); }
  function spSections(m){ var bs=(m.blocks&&m.blocks.length)?m.blocks:[m.text]; return bs.slice(0, SP_SECTIONS.length).map(function(b, i){ var s=SP_SECTIONS[i]; return '<section class="elevated-card lc-sp-sec'+(i===0?' lc-sp-nut':'')+'"><h4><span class="jewel" style="--jc:'+s[1]+';--jcg:'+s[1]+'"></span>'+s[0]+'</h4><p>'+jewelize(b)+'</p></section>'; }).join(''); }
  function smartPostHTML(m, idx){
    var pid = m.ts? ('spost-'+m.ts) : ('spost-old'+idx);
    var love=(m.loveBase||0)+(m.loved?1:0), like=(m.likeBase||0)+(m.liked?1:0);
    var stars=''; for(var i=1;i<=5;i++){ stars+='<button type="button" class="lc-sp-star'+(i<=(m.rating||0)?' on':'')+'" data-sp-act="rate" data-v="'+i+'" aria-label="Rate '+i+' of 5" aria-pressed="'+(i===(m.rating||0)?'true':'false')+'">'+SP_STAR+'</button>'; }
    var comments=(m.comments||[]).map(function(c){ var p=PEOPLE[c.who]||PEOPLE.shawn; return '<div class="lc-sp-comment">'+orbHTMLBtn(c.who, p.letter, 36)+'<div class="elevated-card lc-sp-cbub"><p class="who">'+esc(p.alias)+'</p><p>'+jewelize(c.text)+'</p></div></div>'; }).join('');
    return '<article class="gboard-rboard lc-msg lc-sp" id="'+pid+'" data-idx="'+idx+'" style="--dc:#07925f;--rim-delay:-7s">'
      +'<div class="gboard-head"><span class="jewel" style="--jc:#07925f;--jcg:rgba(7,146,95,.72)"></span><h3>Shawn</h3>'+orbHTMLBtn('shawn','S',48)+'</div>'
      +'<div class="gboard-body"><p class="lc-sp-feedline"><b>Smart Post</b> · '+esc(m.feed)+' feed · Friday, December 4</p>'
      +'<div class="elevated-stack">'+(m.img? '<div class="elevated-card lc-sp-imgcard"><img src="'+m.img+'" alt="The picture on this post"></div>' : '')+spSections(m)+'</div>'
      +'<div class="lc-sp-rate"><span class="lc-sp-ratelab">Rate the Intelligence</span>'+stars+'</div>'
      +'<div class="lc-sp-social">'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="love" aria-pressed="'+(m.loved?'true':'false')+'" style="--pc:#c62828;--pcg:rgba(198,40,40,.45)">'+heartSVG('gRed')+'<span>Love</span>'+spTiles(love,'#c62828')+'</button>'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="like" aria-pressed="'+(m.liked?'true':'false')+'" style="--pc:#0f52ba;--pcg:rgba(15,82,186,.45)">'+ART['👍']+'<span>Like</span>'+spTiles(like,'#0f52ba')+'</button>'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="comment" aria-expanded="false" style="--pc:#07925f;--pcg:rgba(7,146,95,.45)">'+SP_BUBBLE+'<span>Comment</span>'+spTiles((m.comments||[]).length,'#07925f')+'</button>'
      +'<button type="button" class="lc-pill lc-sp-act" data-sp-act="share" style="--pc:#d4a017;--pcg:rgba(212,160,23,.45)">'+SP_LINK+'<span>Share</span></button>'
      +'</div>'
      +'<div class="lc-sp-comments">'+comments+'</div>'
      +'<div class="lc-sp-cbox"><textarea rows="2" placeholder="Write a comment…" aria-label="Write a comment"></textarea><button type="button" class="lc-pill" data-sp-act="postcomment" style="--pc:#07925f;--pcg:rgba(7,146,95,.45)">Post</button></div>'
      +'</div></article>';
  }
  function spPing(m, label){
    var conv=document.getElementById('conv'); if(!conv||!m) return;
    var txt = label? ('Shawn posted to the '+m.feed+' feed and mailed '+label+' the link — the post itself never travels.')
                   : ('Shawn shared a post from the '+m.feed+' feed — here is its link; the post itself never travels.');
    var row=msgGroup('them','naya',[txt],true);
    var card=row.querySelector('.elevated-card'); if(!card) return;
    var chip=document.createElement('button'); chip.type='button'; chip.className='lc-pill lc-sp-linkchip';
    chip.style.setProperty('--pc','#d4a017'); chip.style.setProperty('--pcg','rgba(212,160,23,.45)');
    chip.innerHTML=SP_LINK+'<span>'+esc(m.feed)+' feed — see the post</span>';
    chip.addEventListener('click', function(){ setMode('post'); setTimeout(function(){ var t=m.ts? document.getElementById('spost-'+m.ts) : null; if(t){ t.scrollIntoView({block:'center'}); t.classList.remove('lc-sp-flash'); void t.offsetWidth; t.classList.add('lc-sp-flash'); } },80); });
    card.appendChild(chip); wireOrbs(row); wireCards(row);
    conv.insertBefore(row, document.getElementById('typing'));
  }
  function catCount(c){ if(c==='inbox') return store.received.length; if(c==='unread') return store.received.filter(function(m){ return !m.read; }).length; if(c==='sent') return store.mail.length; if(c==='scheduled') return store.scheduled.length; if(c==='posts') return store.posts.length; if(c==='drafts') return composerBlocks().length?1:0; return 0; }
  function renderRailCounts(){ MAILCATS.forEach(function(c){ var s=document.getElementById('railn-'+c[0]); if(s){ var n=catCount(c[0]); s.innerHTML = n? spTiles(n, c[2]) : ''; } });
    var un=catCount('unread'); var badge=document.getElementById('rail-badge'); if(badge){ badge.hidden=!un; badge.textContent=un||''; } }
  function renderRailPressed(){ document.querySelectorAll('.lc-railrow').forEach(function(b){ b.setAttribute('aria-pressed', b.getAttribute('data-cat')===curMailCat?'true':'false'); }); }
  function setCat(c){ curMailCat=c; renderRailPressed(); renderMailView(); }
  function mailCard(head, m, meta){ return '<div class="lc-readback"><h3>'+head+'</h3>'+(m.img? '<img src="'+m.img+'" alt="" style="width:100%;height:auto;display:block;border-radius:10px;margin-bottom:8px">' : '')+blocksHTML(m)+'<p class="meta">'+meta+'</p></div>'; }
  function renderMailView(){ var el=document.getElementById('mail-list'); if(!el) return; var h='';
    if(curMailCat==='inbox'||curMailCat==='unread'){ var items=store.received.filter(function(m){ return curMailCat==='inbox' || !m.read; });
      h = items.length? items.map(function(m){ var p=PEOPLE[m.from]||{alias:m.from}; return '<div class="lc-readback lc-inbox'+(m.read?'':' unread')+'" data-inbox="'+store.received.indexOf(m)+'" tabindex="0" role="button" aria-label="Mail from '+esc(p.alias)+(m.read?'':', unread')+'"><h3>'+(m.read?'':'<span class="jewel" style="--jc:#c62828;--jcg:#c62828"></span> ')+'From '+esc(p.alias)+' · '+esc(m.cat||'Personal')+' mail</h3>'+blocksHTML(m)+'<p class="meta">'+(m.read?'Read':'Unread — tap to mark read')+' · Friday, December 4</p></div>'; }).join('') : '<p class="lc-empty">'+(curMailCat==='unread'?'Nothing unread — you are caught up.':'Your inbox is empty.')+'</p>'; }
    else if(curMailCat==='sent'){ h = store.mail.length? store.mail.map(function(m){ var p=PEOPLE[m.to]||{alias:m.toName||'Someone'}; return mailCard('To '+esc(p.alias)+' · '+esc(m.cat||'Personal')+' mail', m, 'Delivered · Friday, December 4'); }).join('') : '<p class="lc-empty">No mail sent yet — write above, choose MAIL, send.</p>'; }
    else if(curMailCat==='scheduled'){ h = store.scheduled.length? store.scheduled.map(function(m, i){ return '<div class="lc-readback"><h3>'+(m.kind==='post'?'Post':'Mail')+' · scheduled</h3>'+blocksHTML(m)+'<p class="meta">'+(m.kind==='mail'?('To '+(m.toName||'—')+' · '):'')+'Waiting for you to send it</p><button type="button" class="lc-pill" data-sendnow="'+i+'" style="--pc:#d4a017;--pcg:rgba(212,160,23,.45)">Send now</button></div>'; }).join('') : '<p class="lc-empty">Nothing scheduled — write something, tap the clock in the box, and it waits here.</p>'; }
    else if(curMailCat==='drafts'){ var bs=composerBlocks(); h = bs.length? '<div class="lc-readback"><h3>Draft · in the composer now</h3>'+bs.map(function(b){ return '<p>'+jewelize(b)+'</p>'; }).join('')+'<p class="meta">'+bs.length+(bs.length===1?' block':' blocks')+' · unsent</p><button type="button" class="lc-pill" data-gowrite="1" style="--pc:#c2410c;--pcg:rgba(194,65,12,.45)">Back to writing</button></div>' : '<p class="lc-empty">No draft — what you write in the composer waits here until you send it.</p>'; }
    el.innerHTML=h; wireOrbs(el); wireCards(el); }
"""
rep("function renderStores(){", FUNCS + "function renderStores(){")

# ================= A13: renderStores — Smart Post + rail-driven mail view =================
rep("""function renderStores(){
  rb('mail-list', store.mail, 'No mail yet — write above, choose MAIL, send.', function(m){ return '<div class="lc-readback"><h3>To '+PEOPLE[m.to].alias+' · Personal mail</h3>'+blocksHTML(m)+'<p class="meta">Delivered · Friday, December 4</p></div>'; });
  rb('post-list', store.posts, 'No posts yet — write above, choose POST, send.', function(m){ return '<div class="lc-readback"><h3>'+m.feed+' feed</h3>'+blocksHTML(m)+'<p class="meta">Posted by Shawn · Friday, December 4</p></div>'; });
  rb('note-list', store.notes, 'No Manual Notes yet — write above, choose NOTE, send.', function(m){ return '<div class="lc-readback"><h3>Manual Note · filed under '+m.cat+'</h3>'+blocksHTML(m)+'<p class="meta">Smart Vault · Friday, December 4</p></div>'; });
}""",
"""function renderStores(){
  rb('post-list', store.posts, 'No posts yet — write above, choose POST, send.', function(m, i){ return smartPostHTML(m, i); });
  var pl=document.getElementById('post-list'); wireOrbs(pl); wireCards(pl);
  rb('note-list', store.notes, 'No Manual Notes yet — write above, choose NOTE, send.', function(m){ return '<div class="lc-readback"><h3>Manual Note · filed under '+m.cat+'</h3>'+blocksHTML(m)+'<p class="meta">Smart Vault · Friday, December 4</p></div>'; });
  renderMailView(); renderRailCounts();
}""")

# ================= A14: chip builders out — the recipient combo in =================
rep("""var addrRow=document.getElementById('addr-row'), feedRow=document.getElementById('feed-row');
Object.keys(PEOPLE).forEach(function(id){ if(id==='shawn')return; var p=PEOPLE[id];
  var b=document.createElement('button'); b.className='lc-chip'; b.textContent=p.alias; b.setAttribute('aria-pressed', id===addr?'true':'false');
  b.addEventListener('click',function(){ addr=id; addrRow.querySelectorAll('.lc-chip').forEach(function(c){c.setAttribute('aria-pressed','false');}); b.setAttribute('aria-pressed','true'); updateBanner(); });
  addrRow.appendChild(b); });
FEEDS.forEach(function(f){ var b=document.createElement('button'); b.className='lc-chip'; b.textContent=f; b.setAttribute('aria-pressed', f===feed?'true':'false');
  b.addEventListener('click',function(){ feed=f; feedRow.querySelectorAll('.lc-chip').forEach(function(c){c.setAttribute('aria-pressed','false');}); b.setAttribute('aria-pressed','true'); updateBanner(); });
  feedRow.appendChild(b); });""",
"""function resolvePerson(label){ var t=(label||'').trim().toLowerCase(); if(!t) return null; var hit=null; Object.keys(PEOPLE).forEach(function(id){ if(PEOPLE[id].alias.toLowerCase()===t) hit=id; }); return hit; }
function buildCombo(inId, listId, onPick){
  var inp=document.getElementById(inId), list=document.getElementById(listId);
  function renderList(){ var f=inp.value.trim().toLowerCase(); list.innerHTML='';
    Object.keys(PEOPLE).forEach(function(id){ if(id==='shawn') return; var p=PEOPLE[id];
      if(f && p.alias.toLowerCase().indexOf(f)<0) return;
      var b=document.createElement('button'); b.type='button'; b.className='lc-person';
      b.innerHTML='<span class="orb nb-official" data-letter="'+p.letter+'" style="--s:40px"></span><span class="pn">'+p.alias+'</span><span class="ps'+(p.status==='recent'?' recent':'')+'">'+(p.status==='online'?'online now':p.status==='recent'?'recent':'')+'</span>';
      b.addEventListener('click',function(){ inp.value=p.alias; list.hidden=true; onPick(id, p.alias); });
      list.appendChild(b); });
    wireOrbs(list); list.hidden = !list.children.length; }
  inp.addEventListener('focus', renderList);
  inp.addEventListener('input', function(){ renderList(); onPick(resolvePerson(inp.value), inp.value.trim()); });
  inp.addEventListener('blur', function(){ setTimeout(function(){ list.hidden=true; }, 200); });
}
buildCombo('addr-in','addr-list', function(id, label){ if(id){ addr=id; addrName=PEOPLE[id].alias; } else { addr='custom'; addrName=label; } updateBanner(); });
buildCombo('mp-in','mp-list', function(id, label){ if(id){ mpAddr=id; mpLabel=PEOPLE[id].alias; } else { mpAddr=null; mpLabel=label; } });
var mpToggle=document.getElementById('mp-toggle');
mpToggle.addEventListener('click', function(){ mailPost=!mailPost; mpToggle.setAttribute('aria-pressed', mailPost?'true':'false'); document.getElementById('mp-who').hidden=!mailPost; });""")

# ================= A15: banner — recipient label + send-time feed =================
rep("  var txt = dest==='mail' ? 'Mail — to '+PEOPLE[addr].alias : dest==='post' ? 'Post — to the '+feed+' feed' : 'Note — files itself into your Smart Vault';",
    "  var txt = dest==='mail' ? 'Mail — to '+(addrName||PEOPLE[addr].alias) : dest==='post' ? 'Post — you pick the feed when you send' : 'Note — files itself into your Smart Vault';")

# ================= A16-A21: doSend — sheet-fed, Smart Post, scheduled-aware =================
rep("""sendBtn.addEventListener('click',function(){
  var blocks=composerBlocks(); if(!blocks.length) return;
  var text=blocks.join('\\n');
  var eff = dest;""",
"""function doSend(){
  var blocks, text, img=null, fromSched=false;
  if(schedItem){ blocks=schedItem.blocks; text=schedItem.text; img=schedItem.img||null; fromSched=true; }
  else { blocks=composerBlocks(); if(!blocks.length) return; text=blocks.join('\\n'); img=(crown&&crownSrc)?crownSrc:null; }
  var eff = fromSched? schedItem.kind : dest;""")
rep("  if(eff==='mail'){ store.mail.unshift({to:addr,blocks:blocks,text:text}); }",
    "  if(eff==='mail'){ store.mail.unshift({to:fromSched?schedItem.to:addr, toName:fromSched?schedItem.toName:addrName, cat:mcat, blocks:blocks, text:text, img:img}); }")
rep("  if(eff==='post'){ store.posts.unshift({feed:feed,blocks:blocks,text:text}); }",
    "  if(eff==='post'){ store.posts.unshift({feed:feed, blocks:blocks, text:text, img:img, ts:Date.now(), rating:0, loved:false, liked:false, loveBase:0, likeBase:0, comments:[]}); if(mailPost && !fromSched && mpLabel) pendingPing={post:store.posts[0], label:mpLabel}; }")
rep("""  save(); renderStores();
  blocksEl.innerHTML=''; addBlock(''); crown=false; crownSrc=null; document.getElementById('crown-img').removeAttribute('src'); document.getElementById('crown').classList.remove('on'); syncSend();""",
"""  if(fromSched){ var si=store.scheduled.indexOf(schedItem); if(si>=0) store.scheduled.splice(si,1); schedItem=null; }
  save(); renderStores();
  if(pendingPing){ spPing(pendingPing.post, pendingPing.label); pendingPing=null; }
  if(!fromSched){ blocksEl.innerHTML=''; addBlock(''); crown=false; crownSrc=null; document.getElementById('crown-img').removeAttribute('src'); document.getElementById('crown').classList.remove('on'); syncSend(); }""")
rep("  var sc=document.getElementById('scroll'); sc.scrollTop=sc.scrollHeight;",
    "  if(eff==='mail'){ setMode('mail'); setCat('sent'); } else if(eff==='post'){ setMode('post'); } else if(eff==='note'){ setMode('note'); }\n  var sc=document.getElementById('scroll'); sc.scrollTop=sc.scrollHeight;")
rep(" },1600); }\n});",
    " },1600); }\n}\n"
    "sendBtn.addEventListener('click',function(){ if(dest==='post'||dest==='mail'){ openDestSheet(dest); } else { doSend(); } });")

# ================= A22: the inert mail-cats wiring goes =================
rep("document.querySelectorAll('#mail-cats .lc-chip').forEach(function(c){ c.addEventListener('click',function(){ document.querySelectorAll('#mail-cats .lc-chip').forEach(function(x){x.setAttribute('aria-pressed','false');}); c.setAttribute('aria-pressed','true'); }); });",
    "/* mail-cats retired: the rail organizes the mail face now; filing is chosen at send time in the sheet. */")

# ================= A23: card -> mail keeps the combo in step =================
rep("if(act==='mail'){ setMode('mail'); addr=id; }",
    "if(act==='mail'){ addr=id; addrName=PEOPLE[id].alias; var ai=document.getElementById('addr-in'); if(ai) ai.value=PEOPLE[id].alias; setMode('mail'); }")

# ================= A24: drafts count follows typing =================
rep("ta.addEventListener('input',function(){ ta.style.height='auto'; ta.style.height=ta.scrollHeight+'px'; syncSend(); });",
    "ta.addEventListener('input',function(){ ta.style.height='auto'; ta.style.height=ta.scrollHeight+'px'; syncSend(); renderRailCounts(); });")

# ================= A25: sheet + rail + delegations + Later (before the final wireCards) =================
WIRING = r"""/* ---- the send-time destination sheet ---- */
function openDestSheet(kind){ sheetFor=kind; var post = kind==='post';
  document.getElementById('dest-title').textContent = post? 'Post it where?' : 'File this mail where?';
  document.getElementById('dest-sub').textContent = post? 'Pick the feed — the post lands there the moment you choose.' : 'Pick the folder — this mail files there the moment you choose.';
  document.getElementById('dest-sub-personal').textContent = post? 'Your personal feed' : 'Your personal mail';
  document.getElementById('dest-sub-business').textContent = post? 'Your business feed' : 'Your work mail';
  document.getElementById('world-list').hidden=true; document.getElementById('dest-world').setAttribute('aria-expanded','false');
  openPanel('panel-dest'); }
function pickDest(value){ if(sheetFor==='post') feed=value; else mcat=value; openPanel(null); doSend(); }
document.querySelectorAll('#panel-dest [data-dest]').forEach(function(b){ b.addEventListener('click',function(){ pickDest(b.getAttribute('data-dest')); }); });
document.querySelectorAll('#panel-dest [data-world]').forEach(function(b){ b.addEventListener('click',function(){ pickDest('World: '+b.getAttribute('data-world')); }); });
document.getElementById('dest-world').addEventListener('click',function(){ var w=document.getElementById('world-list'); w.hidden=!w.hidden; this.setAttribute('aria-expanded', w.hidden?'false':'true'); });
/* ---- Later: the stack waits in Scheduled ---- */
document.getElementById('btn-later').addEventListener('click', function(){
  var blocks=composerBlocks(); if(!blocks.length) return;
  if(dest==='dm'){ banner.style.setProperty('--bc','#d4a017'); banner.style.setProperty('--bcg','rgba(212,160,23,.4)'); banner.innerHTML='<span class="jewel" style="--jc:#d4a017;--jcg:#d4a017"></span><span>Later is for Mail, Post and Note — pick one below, then tap the clock.</span>'; banner.classList.add('on'); setTimeout(updateBanner, 2400); return; }
  store.scheduled.unshift({kind:dest, to:addr, toName:addrName, blocks:blocks, text:blocks.join('\n'), img:(crown&&crownSrc)?crownSrc:null});
  save(); blocksEl.innerHTML=''; addBlock(''); crown=false; crownSrc=null; document.getElementById('crown-img').removeAttribute('src'); document.getElementById('crown').classList.remove('on'); syncSend(); renderStores();
  setMode('mail'); setCat('scheduled');
});
/* ---- the one rail ---- */
var railCats=document.getElementById('rail-cats');
MAILCATS.forEach(function(c){ var b=document.createElement('button'); b.type='button'; b.className='lc-person lc-railrow'; b.setAttribute('data-cat',c[0]); b.setAttribute('aria-pressed', c[0]===curMailCat?'true':'false');
  b.innerHTML='<span class="jewel" style="--jc:'+c[2]+';--jcg:'+c[2]+'"></span><span class="pn">'+c[1]+'</span><span class="lc-railn" id="railn-'+c[0]+'"></span>';
  b.addEventListener('click',function(){ pickCat(c[0]); });
  railCats.appendChild(b); });
function closeRail(){ document.getElementById('rail').classList.remove('on'); }
function pickCat(c){ closeRail(); if(c==='posts'){ setMode('post'); return; } setMode('mail'); setCat(c); }
document.getElementById('btn-rail').addEventListener('click',function(){ document.getElementById('rail').classList.toggle('on'); });
document.getElementById('rail-x').addEventListener('click', closeRail);
document.getElementById('rail-contacts').addEventListener('click',function(){ closeRail(); document.getElementById('search-contacts').value=''; renderContacts(''); openPanel('panel-contacts'); });
document.getElementById('rail-lists').addEventListener('click',function(){ closeRail(); document.getElementById('search-network').value=''; renderLists(''); openPanel('panel-lists'); });
renderRailCounts(); renderRailPressed();
/* ---- mail face actions: mark read · send now · back to writing ---- */
document.getElementById('mail-list').addEventListener('click', function(e){
  var sn=e.target.closest('[data-sendnow]'); if(sn){ schedItem=store.scheduled[+sn.getAttribute('data-sendnow')]; if(schedItem) openDestSheet(schedItem.kind); return; }
  var gw=e.target.closest('[data-gowrite]'); if(gw){ var ta=blocksEl.querySelector('textarea'); if(ta) ta.focus(); return; }
  var ib=e.target.closest('[data-inbox]'); if(ib){ var m=store.received[+ib.getAttribute('data-inbox')]; if(m&&!m.read){ m.read=true; save(); renderStores(); } }
});
/* ---- the landed Smart Post: rate · love · like · comment · share ---- */
document.getElementById('post-list').addEventListener('click', function(e){
  var b=e.target.closest('[data-sp-act]'); if(!b) return;
  var art=b.closest('.lc-sp'); if(!art) return;
  var m=store.posts[+art.getAttribute('data-idx')]; if(!m) return;
  var act=b.getAttribute('data-sp-act');
  if(act==='rate'){ m.rating=+b.getAttribute('data-v'); save(); renderStores(); }
  else if(act==='love'){ m.loved=!m.loved; save(); renderStores(); }
  else if(act==='like'){ m.liked=!m.liked; save(); renderStores(); }
  else if(act==='comment'){ var box=art.querySelector('.lc-sp-cbox'); var on=box.classList.toggle('on'); b.setAttribute('aria-expanded', on?'true':'false'); var ta=box.querySelector('textarea'); if(on&&ta) ta.focus(); }
  else if(act==='postcomment'){ var ta2=art.querySelector('.lc-sp-cbox textarea'); var t=ta2? ta2.value.trim() : ''; if(!t) return; (m.comments=m.comments||[]).push({who:'shawn', text:t}); save(); renderStores(); }
  else if(act==='share'){ spPing(m, null); flashBtn(b, 'Link in DM'); }
});
"""
rep("wireCards(document);", WIRING + "wireCards(document);")

# ================= A26: the top-bar icon doors retire — the labelled tabs are the doors =================
rep('    <button class="lc-iconbtn" id="btn-contacts" aria-label="Active Contacts — people online now and recently"><span class="orb sym-orb" style="--s:40px" role="img" aria-label="Active Contacts"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#fff" stroke-width="2"><circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.6-3 2.8-4.5 5.5-4.5S13.9 16 14.5 19"/><circle cx="17" cy="9" r="2.4"/><path d="M15.5 14.7c2.3.2 4.3 1.6 5 4.3"/></svg></span></button>\n', '')
rep('    <button class="lc-iconbtn" id="btn-lists" aria-label="Smart Lists — your lists by category, and search the whole network"><span class="orb sym-orb" style="--s:40px" role="img" aria-label="Smart Lists"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#fff" stroke-width="2"><path d="M8 6h12M8 12h12M8 18h12"/><circle cx="4.5" cy="6" r="1.3" fill="#fff"/><circle cx="4.5" cy="12" r="1.3" fill="#fff"/><circle cx="4.5" cy="18" r="1.3" fill="#fff"/></svg></span></button>\n', '')
rep("document.getElementById('btn-contacts').addEventListener('click',function(){ document.getElementById('search-contacts').value=''; renderContacts(''); openPanel('panel-contacts'); });",
    "/* contacts door = the Active Contacts top tab now. */")
rep("document.getElementById('btn-lists').addEventListener('click',function(){ document.getElementById('search-network').value=''; renderLists(''); openPanel('panel-lists'); });",
    "/* lists door = the Smart Lists top tab now. */")

# ================= A27: Active Contacts = the Like Minds cards; tap -> chat =================
rep("""function renderContacts(filter){ var el=document.getElementById('contacts-list');
  el.innerHTML = ACTIVE.filter(function(id){ return !filter || PEOPLE[id].alias.toLowerCase().indexOf(filter)>=0; }).map(function(id){ return personRow(id); }).join('') || '<p class="lc-empty">Nobody in the active set matches.</p>';
  wireOrbs(el); wireCards(el); }""",
"""function contactCardHTML(id){ var p=PEOPLE[id];
  function ball(act, svg){ return '<button class="lc-iconbtn" data-cball="'+act+'" data-id="'+id+'" aria-label="'+act+' with '+p.alias+'"><span class="orb sym-orb" style="--s:38px">'+svg+'</span></button>'; }
  var dm='<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="#fff" stroke-width="2"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12z"/></svg>';
  var mail='<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/></svg>';
  var audio='<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="#fff" stroke-width="2"><path d="M4 10v4h3l5 4V6l-5 4H4z"/><path d="M15 9a4.5 4.5 0 0 1 0 6M17.5 6.5a8 8 0 0 1 0 11"/></svg>';
  var video='<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="#fff" stroke-width="2"><rect x="3" y="6" width="12" height="12" rx="2"/><path d="M15 10.5l6-3.5v10l-6-3.5"/></svg>';
  return '<div class="lc-person lc-ccard" data-chat="'+id+'" role="button" tabindex="0" aria-label="Chat with '+p.alias+'">'
    +'<span class="orb nb-official" data-letter="'+p.letter+'" style="--s:56px"></span>'
    +'<span class="lc-ccard-mid"><span class="pn">'+p.alias+'</span><span class="ps'+(p.status==='recent'?' recent':'')+'">'+(p.status==='online'?'online now':p.status==='recent'?'recently online':'offline')+'</span></span>'
    +'<span class="lc-ccard-match">'+tiles(p.match)+'<span class="lc-tile" style="--tc:#ffffff">%</span></span>'
    +'<span class="lc-ccard-balls">'+ball('dm',dm)+ball('mail',mail)+ball('audio',audio)+ball('video',video)+'</span></div>'; }
function renderContacts(filter){ var el=document.getElementById('contacts-list');
  el.innerHTML = ACTIVE.filter(function(id){ return !filter || PEOPLE[id].alias.toLowerCase().indexOf(filter)>=0; }).map(contactCardHTML).join('') || '<p class="lc-empty">Nobody in the active set matches.</p>';
  wireOrbs(el);
  el.querySelectorAll('[data-chat]').forEach(function(card){ card.addEventListener('click',function(){ openConversation(card.getAttribute('data-chat')); }); });
  el.querySelectorAll('[data-cball]').forEach(function(b){ b.addEventListener('click',function(e){ e.stopPropagation(); var id=b.getAttribute('data-id'), act=b.getAttribute('data-cball');
    if(act==='dm'){ openConversation(id); }
    else if(act==='mail'){ addr=id; addrName=PEOPLE[id].alias; var ai=document.getElementById('addr-in'); if(ai) ai.value=PEOPLE[id].alias; openPanel(null); setMode('mail'); }
    else { openPanel(null); } }); });
}""")

# ================= A28: the DM reply comes from whoever you are talking to =================
rep("var r=msgGroup('them','naya',['Received", "var r=msgGroup('them',partner,['Received")

# ================= A29: top tabs + tap-a-person-opens-their-conversation =================
WIRING2 = r"""/* ---- the top tabs ---- */
document.getElementById('tab-contacts').addEventListener('click',function(){ document.getElementById('search-contacts').value=''; renderContacts(''); openPanel('panel-contacts'); });
document.getElementById('tab-lists').addEventListener('click',function(){ document.getElementById('search-network').value=''; renderLists(''); openPanel('panel-lists'); });
document.getElementById('tab-compose').addEventListener('click',function(){ openPanel(null); closeRail(); var ta=blocksEl.querySelector('textarea'); if(ta){ ta.focus(); ta.scrollIntoView({block:'nearest'}); } });
/* ---- tap a person -> their conversation, in the centre chat ---- */
function openConversation(id){ var p=PEOPLE[id]; if(!p) return; partner=id;
  var whoBtn=document.querySelector('.lc-top .who .lc-iconbtn'); if(whoBtn) whoBtn.setAttribute('data-open-card', id);
  var nm=document.querySelector('.lc-top .nm'); if(nm) nm.textContent=p.alias;
  var st=document.querySelector('.lc-top .st'); if(st) st.textContent = p.status==='online'? '● awake now' : p.status==='recent'? '● recently online' : '● offline';
  var orb=document.querySelector('.lc-top .who .orb'); if(orb){ orb.setAttribute('data-letter', p.letter); orb.removeAttribute('data-filled'); window.__lcFillOrb(orb, '<span class="n-letter">'+p.letter+'</span>'); }
  var conv=document.getElementById('conv');
  conv.querySelectorAll('.lc-row').forEach(function(r){ r.remove(); });
  var greet = id==='naya' ? 'Good evening, Shawn. This room is alive now — every message a board of graphite and light, handed back and forth between us.' : p.alias+' is here. This room is yours — boards of graphite and light, handed back and forth.';
  var row=msgGroup('them', id, [greet], true); conv.insertBefore(row, document.getElementById('typing')); wireOrbs(row); wireCards(row);
  openPanel(null); closeRail(); setMode('dm');
  var sc2=document.getElementById('scroll'); sc2.scrollTop=sc2.scrollHeight;
}
"""
rep("wireCards(document);", WIRING2 + "wireCards(document);")

assert src != orig
open(P, 'w', encoding='utf-8').write(src)
print('PATCHED build_proof_module.py — 25 anchors, all count-asserted')
