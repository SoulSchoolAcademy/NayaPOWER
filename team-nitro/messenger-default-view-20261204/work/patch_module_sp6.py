#!/usr/bin/env python3
"""COMPLETION patch 6 — captain's-eye defect on the landed-post screenshot
(21:5x MST): after a Post send, the handler scrolled the face to the bottom
(a DM behaviour), so the landed Smart Post sat above the fold, unseen. The
result face now stays at the top, where the post lands; DM still scrolls to
the newest message."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
old="  var sc=document.getElementById('scroll'); sc.scrollTop=sc.scrollHeight;"
assert src.count(old)==1, src.count(old)
src=src.replace(old,"  var sc=document.getElementById('scroll'); if(eff==='dm'){ sc.scrollTop=sc.scrollHeight; }")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 6) — the landed post is what you see')
