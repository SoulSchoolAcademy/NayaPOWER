#!/usr/bin/env python3
"""COMPLETION patch 3 — probe-found defect (21:4x MST): the recipient dropdown
list (8 people) overflowed the 100dvh app column in Post mode and its rows were
unreachable — a dropdown must scroll inside itself. One rule, both combos."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
old=".lc-combo-list{margin-top:8px}"
assert src.count(old)==1, src.count(old)
src=src.replace(old,".lc-combo-list{margin-top:8px;max-height:224px;overflow-y:auto}")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 3) — combo list scrolls inside itself')
