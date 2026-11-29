#!/usr/bin/env python3
"""FIX12c — close the two fails left by the chk12 probe (2026-11-29).

D13 nayanet2: info text still overflowed the card by 52px at 390x844
  (scrollH 436 > clientH 384, info bottom 630 vs card bottom 600).
  nayanet2 has NO pic phase (pic:''), so its 96px face is the only
  picture — it shrinks to 48px instead of hiding (still present, still
  a real picture), the stage band drops 56 -> 48 like long-ex, card
  padding 14 -> 12 and info margins 8 -> 6 buy the rest. No text size
  touched. Expected: card ~442 tall, content ~428 -> whole, ~14px slack.
N3 end screen: affiliate line still 15px under the foot at 390x844
  (bottom 695 vs foot top 680). End face 108 -> 96 (still BIG, same as
  step faces) + margins 6 -> 4 buys 16px; ready line-height 1.32 -> 1.28,
  endgrid margin-top 4 -> 2, end statusbar padding 3/1 -> 2/0, end stage
  top padding 6 -> 4 buy ~7px more. Expected affil bottom ~672 < 680.
D10 main N: NO CHANGE. The chk12 probe measured 120x93, not the 180x140
  the FIX11 checker measured — that is Shawn's own W19 order (voice call
  2026-11-29 ~12:13 MST, patch-fix11b): 180px inside a 182-184px column
  left ONE px of breathing room, so he ordered it smaller (120px, 32px
  breathing room each side). The staged FIX11 worker still carried
  180px; the lane carries 120px. FIX12 stages the lane state, as ordered.

Same verify-then-write discipline: every anchor must occur exactly once
or the script throws and writes NOTHING.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'

edits = []  # (path, old, new, label)

def edit(path, old, new, label):
    edits.append((path, old, new, label))

STYLE = MAKER + 'phone-style3.html'
BUILD = MAKER + 'build-official.mjs'

# ---- D13 nayanet2: long-info room-back (face shrinks, it never hides —
# there is no pic phase on info steps, so the face is the only picture) ----
edit(STYLE,
     ".bd-phone.bd-long-ex.bd-phase-input .bd-info-text,.bd-phone.bd-long-info.bd-phase-input .bd-info-text{margin:8px 0}",
     ".bd-phone.bd-long-ex.bd-phase-input .bd-info-text,.bd-phone.bd-long-info.bd-phase-input .bd-info-text{margin:8px 0}\n"
     "/* FIX12c D13 — nayanet2 still overflowed by 52px: its face is the only picture (no pic phase on info steps), so it shrinks to 48px instead of hiding, the stage band drops to 48 like long-ex, card padding 12 and info margins 6 buy the rest. No text size touched. */\n"
     ".bd-phone.bd-long-info.bd-phase-input .bd-stage-face{width:48px;height:48px;margin:2px auto 6px}\n"
     ".bd-phone.bd-long-info.bd-phase-input .bd-stage{padding-bottom:48px}\n"
     ".bd-phone.bd-long-info.bd-phase-input .bd-card{padding:12px 16px}\n"
     ".bd-phone.bd-long-info.bd-phase-input .bd-info-text{margin:6px 0}",
     'fix12c-d13-long-info-room-back')

# ---- N3: end face 108 -> 96 + tighter margins (buys 16px) ----
edit(STYLE,
     ".bd-end-face{display:block;width:108px;height:108px;margin:6px auto 6px; /* FIX12 N3 — 120 -> 108 buys 16px so the trailing line fits whole. */",
     ".bd-end-face{display:block;width:96px;height:96px;margin:4px auto 4px; /* FIX12c N3 — 108 -> 96 + tighter margins buys 16px; the affil line still sat 15px under the foot at 390. Face stays BIG at 96px, same as step faces. */",
     'fix12c-n3-end-face-96')

# ---- N3: ready line-height 1.32 -> 1.28 ----
edit(STYLE,
     ".bd-endphone .fp-walk-endline{line-height:1.32;margin-bottom:2px} /* FIX12 N3 — 1.4 -> 1.32 buys ~10px across the ready line. */",
     ".bd-endphone .fp-walk-endline{line-height:1.28;margin-bottom:2px} /* FIX12c N3 — 1.32 -> 1.28. */",
     'fix12c-n3-ready-lineheight')

# ---- N3: end statusbar padding 3/1 -> 2/0 ----
edit(STYLE,
     ".bd-endphone .bd-statusbar{padding-top:3px;padding-bottom:1px}",
     ".bd-endphone .bd-statusbar{padding-top:2px;padding-bottom:0} /* FIX12c N3 */",
     'fix12c-n3-statusbar')

# ---- N3: end stage top padding 6 -> 4 ----
edit(STYLE,
     ".bd-stage-end{padding:6px 20px 8px}",
     ".bd-stage-end{padding:4px 20px 8px} /* FIX12c N3 */",
     'fix12c-n3-stage-end-pad')

# ---- N3: end button grid margin-top 4 -> 2 ----
edit(STYLE,
     ".fp-walk-endgrid{display:grid;grid-template-columns:1fr 1fr;gap:2px;margin-top:4px}",
     ".fp-walk-endgrid{display:grid;grid-template-columns:1fr 1fr;gap:2px;margin-top:2px} /* FIX12c N3 */",
     'fix12c-n3-endgrid-margin')

# ---- N3 assert: end face is 96px now, not 108px ----
edit(BUILD,
     "assert('FIX12 N3 end trailing line fits: end face 108px', s.includes('width:108px;height:108px'));",
     "assert('FIX12c N3 end trailing line fits: end face 96px', s.includes('width:96px;height:96px'));",
     'fix12c-n3-assert')
edit(BUILD,
     "assert('FIX12 D17 short viewports scroll: fp-locked lifted under max-height 520px', s.includes('html.fp-locked,html.fp-locked body{height:auto;overflow-y:auto}'));",
     "assert('FIX12 D17 short viewports scroll: fp-locked lifted under max-height 520px', s.includes('html.fp-locked,html.fp-locked body{height:auto;overflow-y:auto}'));\nassert('FIX12c D13 nayanet2 whole: long-info face 48px + stage band 48 + card pad 12', s.includes('.bd-long-info.bd-phase-input .bd-stage-face{width:48px;height:48px') && s.includes('.bd-long-info.bd-phase-input .bd-stage{padding-bottom:48px}') && s.includes('.bd-long-info.bd-phase-input .bd-card{padding:12px 16px}'));",
     'fix12c-d13-assert')

# ---- verify all anchors first, then write ----
by_path = {}
for path, old, new, label in edits:
    if path not in by_path:
        by_path[path] = open(path, encoding='utf-8').read()
    n = by_path[path].count(old)
    if n != 1:
        print(f"ANCHOR FAIL {label}: count={n} in {path}")
        print("OLD>>", old[:160])
        sys.exit(1)
    by_path[path] = by_path[path].replace(old, new, 1)
for path, content in by_path.items():
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"WROTE {path} ({len(content)} bytes)")
print("FIX12c PATCH OK:", len(edits), "edits")
