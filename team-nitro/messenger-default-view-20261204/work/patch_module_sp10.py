#!/usr/bin/env python3
"""COMPLETION patch 10 — patch 9's 12px labels broke design law section 2.3
(no text below 17px; the checker FAILs it, and the law wins over the fit).
The lawful fit: at phone width the tab labels wrap to two lines beside their
icon (17px kept, icon beside label kept, all three tabs fully on screen);
the bar grows 8px on phone only. Desktop keeps the single-line 48px bar."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
old="@media (max-width:560px){ .lc-tabs{gap:6px;padding:8px 10px} .lc-tab{padding:5px 7px;gap:5px;font-size:12px} .lc-tab .orb{--s:22px} }"
assert src.count(old)==1, src.count(old)
src=src.replace(old,"@media (max-width:560px){ .lc-tabs{gap:6px;padding:8px 10px} .lc-tab{height:56px;padding:5px 4px;gap:6px} .lc-tab .orb{--s:24px} .lc-tab .tx{white-space:normal;line-height:1.12} }")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 10) — 17px kept; the labels wrap, the law holds')
