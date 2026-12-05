#!/usr/bin/env python3
"""COMPLETION patch 11 — the phone tabs sized to content and overflowed
(449px row): the fitted rule never actually engaged flex. The phone tabs now
take true equal thirds (flex:1 1 0, min-width:0 through the label), so the
17px labels wrap inside their third and all three doors stay on screen."""
P='build_proof_module.py'
src=open(P,encoding='utf-8').read()
old=".lc-tab{height:56px;padding:5px 4px;gap:6px}"
assert src.count(old)==1, src.count(old)
src=src.replace(old,".lc-tab{flex:1 1 0;min-width:0;height:56px;padding:5px 4px;gap:6px}")
old2=".lc-tab .tx{white-space:normal;line-height:1.12}"
assert src.count(old2)==1, src.count(old2)
src=src.replace(old2,".lc-tab .tx{min-width:0;white-space:normal;line-height:1.12}")
open(P,'w',encoding='utf-8').write(src)
print('PATCHED (patch 11) — equal thirds, labels wrap inside them')
