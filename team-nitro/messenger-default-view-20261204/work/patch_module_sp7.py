#!/usr/bin/env python3
"""COMPLETION patch 7 — captain's-eye defect #2 on the landed shot (21:5x MST):
in Post mode the open destination rows (explainer + Mail+Post + recipient row)
grew the composer until the feed face was squeezed to its 96px floor — the
landed post existed but sat below a postage-stamp window. Two fixes:
 (1) the composer caps at 48dvh and scrolls inside itself (a many-block stack
     had the same unbounded growth), so the face always keeps a real window;
 (2) a send closes the Mail+Post recipient row (the choice is kept; the row is
     per-send furniture, reopened by the toggle)."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
def rep(old,new,n=1):
    global src
    c=src.count(old); assert c==n, f'COUNT {c} != {n}: {old[:80]!r}'
    src=src.replace(old,new)
rep("@media (min-height:601px){html,body{height:100dvh;overflow:hidden}}",
    "@media (min-height:601px){html,body{height:100dvh;overflow:hidden}}\n.lc-composer{max-height:48dvh;overflow-y:auto}")
rep("if(!fromSched){ blocksEl.innerHTML=''; addBlock('');",
    "if(!fromSched){ document.getElementById('mp-who').hidden=true; document.querySelectorAll('.lc-combo-list').forEach(function(l){ l.hidden=true; }); blocksEl.innerHTML=''; addBlock('');")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 7) — the face keeps its window; per-send rows close on send')
