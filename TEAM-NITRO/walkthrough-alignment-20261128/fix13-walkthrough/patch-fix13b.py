#!/usr/bin/env python3
"""FIX13b — remove the superseded pill rules that FIX13's overrides replace.
FIX13's block (phone-style3.html, after the FIX7 D3 panel rule) redefines
.bd-check rows, but the OLD pill rules still sit earlier in the file:
the 999px pill span, the var(--lit) hover, and the var(--lit) FILL on
:checked. In the cascade the later FIX13 rules win — but the build's
FIX13 asserts (rightly) require the pill text to be GONE from the
assembled bytes, not merely overridden. So the old rules are deleted
here, each exactly-once, and the FIX13 block is the only definition.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
STYLE = MAKER + 'phone-style3.html'

edits = []
def edit(old, new, label):
    edits.append((old, new, label))

edit(".bd-check span{display:inline-block;padding:10px 16px;border-radius:999px;background:#050607;color:#fff;border:1.5px solid rgba(255,255,255,.4);font-size:17px;font-family:Marcellus,Georgia,serif;cursor:pointer;transition:transform .1s,background .2s ease,color .2s ease,border-color .2s ease;box-shadow:0 4px 10px rgba(0,0,0,.5)}",
     "/* FIX13 — the pill rule is DELETED (superseded by the FIX13 dropdown-row block below): no 999px radius, no colour fill. */",
     'fix13b-delete-pill-rule')
edit(".bd-check span:hover{transform:translateY(-2px);border-color:var(--lit,#8e24aa);box-shadow:0 4px 10px rgba(0,0,0,.5),0 0 16px var(--litg,rgba(142,36,170,.5))}",
     "/* FIX13 — old var(--lit) hover deleted; the FIX13 block below defines hover in one purple. */",
     'fix13b-delete-old-hover')
edit(".bd-check input:checked+span{background:var(--lit,#8e24aa);color:#fff;border-color:var(--lit,#8e24aa);box-shadow:0 0 16px var(--litg,rgba(142,36,170,.5))}",
     "/* FIX13 — old colour-FILL on picked deleted (the fill is what read as pink); the FIX13 block below keeps the picked row obsidian with a purple rim + purple check square. */",
     'fix13b-delete-fill-checked')

def main():
    for old, new, label in edits:
        with open(STYLE, encoding='utf-8') as f:
            text = f.read()
        n = text.count(old)
        if n != 1:
            print('ANCHOR FAIL %s: occurs %d times' % (label, n))
            sys.exit(1)
    for old, new, label in edits:
        with open(STYLE, encoding='utf-8') as f:
            text = f.read()
        text = text.replace(old, new, 1)
        with open(STYLE, 'w', encoding='utf-8') as f:
            f.write(text)
        print('patched', label)
    print('FIX13b patch applied: %d edits, 0 failures' % len(edits))

if __name__ == '__main__':
    main()
