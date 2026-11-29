#!/usr/bin/env python3
"""FIX13e — update the FIX5 inputs assert for the FIX13d graphite.
Its first clause pinned the flat two-stop card gradient that FIX13d
replaced with the harvested family --graphite (Shawn's ordered
"graphite more realistic"). The assert's INTENT — obsidian depth,
white rim, no white reveal card, no pink — is preserved by the
graphite; only the pinned background string moves. Assert-only edit
to build-official.mjs; no page bytes change. Exactly-once anchor.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
BUILD = MAKER + 'build-official.mjs'

old = "assert('FIX5 inputs: obsidian black with depth, white board rim, per-field lit colours (purple/blue/green/gold), no white reveal card, no pink anywhere in the walk', s.includes('.bd-card{flex:0 1 auto;max-height:100%;min-height:0;overflow-y:auto;display:flex;flex-direction:column;background:linear-gradient(135deg,#0d0d13,#050607 55%)')"
new = "assert('FIX5 inputs: obsidian black with depth, white board rim, per-field lit colours (purple/blue/green/gold), no white reveal card, no pink anywhere in the walk — FIX13d: the card background is the harvested family --graphite now, not the flat two-stop gradient', s.includes('.bd-card{flex:0 1 auto;max-height:100%;min-height:0;overflow-y:auto;display:flex;flex-direction:column;background:var(--graphite)')"

with open(BUILD, encoding='utf-8') as f:
    text = f.read()
n = text.count(old)
if n != 1:
    print('ANCHOR FAIL: occurs %d times' % n)
    sys.exit(1)
with open(BUILD, 'w', encoding='utf-8') as f:
    f.write(text.replace(old, new, 1))
print('patched fix13e-fix5-inputs-assert-graphite')
print('FIX13e patch applied: 1 edit, 0 failures')
