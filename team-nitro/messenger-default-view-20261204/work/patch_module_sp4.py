#!/usr/bin/env python3
"""COMPLETION patch 4 — probe-found defect (21:4x MST): the document grew a
second screenful of scrollable overflow (1686px in an 844 viewport), so the
window itself could scroll the app away and bury the mode switch under the top
bar. An app shell is one screen: lock the document in the tall-viewport regime
(the max-height:600 fallback keeps its page flow)."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
old=".lc-pcard .lc-balls{margin:8px 0 2px}"
assert src.count(old)==1, src.count(old)
src=src.replace(old, old+"\n@media (min-height:601px){html,body{height:100dvh;overflow:hidden}}")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 4) — one screen, no window scroll')
