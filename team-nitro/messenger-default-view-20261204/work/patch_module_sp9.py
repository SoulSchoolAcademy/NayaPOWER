#!/usr/bin/env python3
"""COMPLETION patch 9 — captain's-eye defect #3 (21:5x MST): the top tabs row
measured 528px wide in a 390 phone — COMPOSE sat off-screen. The tabs are
FITTED bars (the Smart Feeds precedent: fitted bars hugging icon+word): at
phone width the bar tightens (12px labels, 22px orbs, fitted padding) so all
three doors sit on the screen; desktop keeps the full size. Icon stays BESIDE
the label, per the header ruling."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
old=".lc-composer{max-height:44dvh;overflow-y:auto}"
assert src.count(old)==1, src.count(old)
src=src.replace(old, old+"\n.lc-tab{min-width:0}\n@media (max-width:560px){ .lc-tabs{gap:6px;padding:8px 10px} .lc-tab{padding:5px 7px;gap:5px;font-size:12px} .lc-tab .orb{--s:22px} }")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 9) — three fitted tabs, all on the phone screen')
