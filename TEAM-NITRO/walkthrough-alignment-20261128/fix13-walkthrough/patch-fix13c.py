#!/usr/bin/env python3
"""FIX13c — update two stale build asserts whose LAW changed under FIX13.
Neither changes any page bytes (both are assert-only edits to
build-official.mjs); each anchor is verified exactly-once before writing.

1. FIX5 options-colour assert: it required each .bd-check option to light
   in ITS OWN colour (purple/blue/green/gold by position). FIX13's brief
   settles the opposite for these options — dropdown rows, ONE lit colour
   (royal purple), no colour fill — because the per-option fill is what
   read as PINK. The assert is updated to the new law, and names the
   supersession. (Shawn's correction on the eye/I, same window, confirms
   item 2 is BIG-not-removed; item 1 stands as briefed.)
2. FIX10 D3 I-button assert: its INTENT stands (I dead centre at the
   bottom, never top-right) but its measurements moved with the FIX13
   enlargement (bottom:10px -> 6px, orb 36 -> 48px). Updated to the new
   measurements.

NOT touched: FIX6 D1 (end-screen line-height 1.4) — it fails because
FIX12c moved the ready line-height to 1.28; that fail pre-dates FIX13
and is out of this round's scope. It is reported as carried, not fixed.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
BUILD = MAKER + 'build-official.mjs'

edits = []
def edit(old, new, label):
    edits.append((old, new, label))

edit("assert('FIX5 options light in their OWN colour on hover and when picked, never all one colour', s.includes('.bd-checks .bd-check:nth-child(4n+1){--lit:#8e24aa') && s.includes('.bd-checks .bd-check:nth-child(4n+2){--lit:#0f52ba') && s.includes('.bd-checks .bd-check:nth-child(4n+3){--lit:#07925f') && s.includes('.bd-checks .bd-check:nth-child(4n+4){--lit:#d4a017'));",
     "assert('FIX13 SUPERSEDES FIX5 options-colour: dropdown rows light in ONE purple, never per-option colours (the fill read as pink)', s.includes('.bd-checks .bd-check{--lit:#8e24aa') && !s.includes('.bd-checks .bd-check:nth-child(4n+2){--lit:#0f52ba') && s.includes('.bd-check input:checked+span{background:#050607'));",
     'fix13c-fix5-assert-superseded')
edit("assert('FIX10 D3 I button dead centre at the bottom, never top-right', s.includes('left:50%;bottom:10px') && !s.includes('.bd-info-btn{position:absolute;top:8px;right:12px;'));",
     "assert('FIX10 D3 I button dead centre at the bottom, never top-right — FIX13: BIG and legible, 48px orb (44px tight steps)', s.includes('left:50%;bottom:6px') && s.includes('.bd-info-btn .orb{--s:48px}') && !s.includes('.bd-info-btn{position:absolute;top:8px;right:12px;'));",
     'fix13c-fix10d3-assert-48px')

def main():
    for old, new, label in edits:
        with open(BUILD, encoding='utf-8') as f:
            text = f.read()
        n = text.count(old)
        if n != 1:
            print('ANCHOR FAIL %s: occurs %d times' % (label, n))
            sys.exit(1)
    for old, new, label in edits:
        with open(BUILD, encoding='utf-8') as f:
            text = f.read()
        text = text.replace(old, new, 1)
        with open(BUILD, 'w', encoding='utf-8') as f:
            f.write(text)
        print('patched', label)
    print('FIX13c patch applied: %d edits, 0 failures' % len(edits))

if __name__ == '__main__':
    main()
