#!/usr/bin/env python3
"""COMPLETION patch 8 — the landed post must be SEEN (21:5x MST): the feed
face's empty-state intro line retires once a post exists (it was teaching an
empty room), and the composer cap tightens to 44dvh. Together they put the
Smart Post's head, feed line and body start inside the visible window."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
def rep(old,new,n=1):
    global src
    c=src.count(old); assert c==n, f'COUNT {c} != {n}: {old[:80]!r}'
    src=src.replace(old,new)
rep(".lc-composer{max-height:48dvh;overflow-y:auto}", ".lc-composer{max-height:44dvh;overflow-y:auto}")
rep("  var pl=document.getElementById('post-list'); wireOrbs(pl); wireCards(pl);",
    "  var pl=document.getElementById('post-list'); wireOrbs(pl); wireCards(pl);\n  var pintro=document.querySelector('#face-post .lc-empty'); if(pintro) pintro.style.display = store.posts.length? 'none' : '';")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 8) — the result face shows the result')
