#!/usr/bin/env python3
"""COMPLETION patch 5 — probe-found defect (21:5x MST): the Mail+Post ping was
ephemeral DOM. The post persists in the store; its link must too. Pings are now
store records (store.pings), rendered into the conversation at boot and on
send — a mailed link is a message, and messages are kept."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
orig=src
def rep(old,new,n=1):
    global src
    c=src.count(old); assert c==n, f'COUNT {c} != {n}: {old[:80]!r}'
    src=src.replace(old,new)

rep("if(!store.lastChat){ store.lastChat={}; }",
    "if(!store.lastChat){ store.lastChat={}; }\nif(!store.pings){ store.pings=[]; }")

start="  function spPing(m, label){"
end="  function catCount(c){"
i=src.find(start); j=src.find(end)
assert i>=0 and j>i, (i,j)
NEW="""  function spPing(m, label){ store.pings=store.pings||[]; store.pings.push({feed:m.feed, ts:m.ts||null, label:label||null}); save(); renderPings(); }
  function renderPings(){ var conv=document.getElementById('conv'); if(!conv) return;
    conv.querySelectorAll('.lc-pingrow').forEach(function(r){ r.remove(); });
    (store.pings||[]).forEach(function(pg){
      var txt = pg.label? ('Shawn posted to the '+pg.feed+' feed and mailed '+pg.label+' the link — the post itself never travels.')
                        : ('Shawn shared a post from the '+pg.feed+' feed — here is its link; the post itself never travels.');
      var row=msgGroup('them','naya',[txt],true); row.classList.add('lc-pingrow');
      var card=row.querySelector('.elevated-card'); if(!card) return;
      var chip=document.createElement('button'); chip.type='button'; chip.className='lc-pill lc-sp-linkchip';
      chip.style.setProperty('--pc','#d4a017'); chip.style.setProperty('--pcg','rgba(212,160,23,.45)');
      chip.innerHTML=SP_LINK+'<span>'+esc(pg.feed)+' feed — see the post</span>';
      chip.addEventListener('click', function(){ setMode('post'); setTimeout(function(){ var t=pg.ts? document.getElementById('spost-'+pg.ts) : null; if(t){ t.scrollIntoView({block:'center'}); t.classList.remove('lc-sp-flash'); void t.offsetWidth; t.classList.add('lc-sp-flash'); } },80); });
      card.appendChild(chip); wireOrbs(row); wireCards(row);
      conv.insertBefore(row, document.getElementById('typing'));
    }); }
"""
src=src[:i]+NEW+src[j:]

rep("renderRailCounts(); renderRailPressed();",
    "renderRailCounts(); renderRailPressed(); renderPings();")
assert src!=orig
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 5) — pings are kept, like the posts they point to')
