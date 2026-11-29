#!/usr/bin/env python3
"""FIX13 patch — applies the fix13 edits to the lane build inputs in place.
Every edit is exactly-once or the script throws and writes NOTHING
(all anchors are verified before any write). Pattern: patch-fix12.py.

Scope (brief only):
1. PINK BUTTONS OUT, ENTIRELY. The favourites/music step shows flat
   genre/tag PILL buttons (Pop pink, Rock blue, Hip-hop, R&B, ...).
   Settled law: Favourites = DROPDOWNS, NOT BUTTONS. FIX7 D3 already
   made music a dropdown BOX with a type-in filter — but the OPTIONS
   inside the panel are still .bd-check pills (999px radius, and when
   picked they FILL with their own colour: Pop fills purple #8e24aa,
   which Shawn's eye reads as PINK — the Eleven Laws' own example of
   bytes-vs-eye). This patch converts the options to full-width
   dropdown-list ROWS in the lane's own family select language
   (obsidian row, white Marcellus text, square check box, ONE lit
   colour — royal purple — on rim + check square only). No pill shape,
   no colour fill on any row, no per-option colour cycle: nothing left
   to read as pink. The same pattern exists in two more places — the
   connect step's picked-category chips and sub-choice rows are the
   same .bd-check pills — so the same conversion applies to them
   (same rule, same rows), not a new pattern. The multisel box, panel,
   type-in filter and type-it-in box are untouched; the mechanics
   (multi-pick, cascade to Example artists, save) are untouched.
   The vault file carries no separate checkbox/option-row component
   (grep: no checkbox/option rows in the locked vault) — the rows reuse
   the walkthrough's own family-literal select language, already
   harvested, not an invented part.
2. TINY I OUT. The bottom-centre I (.bd-info-btn, the family info orb)
   was a 36px orb whose glyph is a thin 1.8-stroke circle + I — at
   phone width it reads as a tiny unreadable orb sitting in the middle
   below the dropdown box. It is the ONE I button (there is no second
   one to remove; the end screen has none by FIX8). This patch keeps it
   and makes it legible: 48px orb (44px on the tight long-ex/long-info
   steps, where the stage band is 48px), glyph 62% with stroke-width 3.
   The guide it opens (full-screen INSIDE the phone) is untouched.
3. THE N — NOT TOUCHED. No N bytes, no N rules, no N sizes change.
   OFFICAL_N.png stays verbatim; the main N stays 120x93 as fix12.
4. NOTHING ELSE. No portal-v1.html edits (v1 base sha pin holds),
   no steps.js/engine.js edits, no Hub/portal/certificate/agreement.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
ROUND = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix13-walkthrough/'

edits = []  # (path, old, new, label)

def edit(path, old, new, label):
    edits.append((path, old, new, label))

STYLE = MAKER + 'phone-style3.html'
BUILD = MAKER + 'build-official.mjs'

# ---- 1a. Kill the per-option colour cycle (Pop purple / Rock blue /
# Hip-hop green / R&B gold). One lit colour from now on: royal purple. ----
edit(STYLE,
     "/* FIX5 — each option lights in ITS OWN colour on hover and when picked —\n   never all one colour. The colour rides on --lit by position in the row:\n   purple, blue, green, gold. */\n"
     ".bd-checks .bd-check:nth-child(4n+1){--lit:#8e24aa;--litg:rgba(142,36,170,.55)}\n"
     ".bd-checks .bd-check:nth-child(4n+2){--lit:#0f52ba;--litg:rgba(15,82,186,.55)}\n"
     ".bd-checks .bd-check:nth-child(4n+3){--lit:#07925f;--litg:rgba(7,146,95,.55)}\n"
     ".bd-checks .bd-check:nth-child(4n+4){--lit:#d4a017;--litg:rgba(212,160,23,.55)}",
     "/* FIX13 — the per-option colour cycle is GONE (it is what made Pop read pink when picked: a solid purple fill). One lit colour for every option row: royal purple #8e24aa. */",
     'fix13-kill-option-colour-cycle')

# ---- 1b. Pills -> dropdown-list rows. Appended right after the FIX7 D3
# multisel panel rule so it wins over the pill rules above (same
# specificity, later in the file) AND over the panel's flex-wrap rule. ----
edit(STYLE,
     ".bd-multisel-panel .bd-checks{display:flex;flex-wrap:wrap;gap:8px}",
     ".bd-multisel-panel .bd-checks{display:flex;flex-wrap:wrap;gap:8px}\n"
     "/* FIX13 — PINK BUTTONS OUT, ENTIRELY. The favourites/music options (and the connect step's picked-category + sub-choice rows, the same .bd-check pills) are no longer pill buttons: each option is a full-width dropdown-list ROW in the lane's own family select language — obsidian row, white Marcellus text, a square check box on the left, ONE lit colour (royal purple #8e24aa) on the rim + check square when picked. No pill shape (no 999px radius), no colour fill on any row (a picked row keeps its obsidian ground — the solid fill is what read as pink), no per-option colours. The multisel box, panel, type-in filter and type-it-in box are untouched; the mechanics are untouched. */\n"
     ".bd-checks{display:flex;flex-direction:column;gap:8px}\n"
     ".bd-multisel-panel .bd-checks{display:flex;flex-direction:column;gap:8px}\n"
     ".bd-check{display:block}\n"
     ".bd-check span{display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box;padding:12px 14px;border-radius:10px;background:#050607;color:#fff;border:1.5px solid rgba(255,255,255,.35);font-size:17px;font-family:Marcellus,Georgia,serif;text-align:left;cursor:pointer;transition:transform .1s,border-color .2s ease,box-shadow .3s ease;box-shadow:0 4px 10px rgba(0,0,0,.5)}\n"
     ".bd-check span::before{content:\"\";flex:0 0 auto;width:20px;height:20px;box-sizing:border-box;border-radius:6px;border:2px solid rgba(255,255,255,.7);background:#050607;display:flex;align-items:center;justify-content:center;color:#fff;font-size:16px;line-height:1}\n"
     ".bd-checks .bd-check{--lit:#8e24aa;--litg:rgba(142,36,170,.55)}\n"
     ".bd-check span:hover{transform:translateY(-2px);border-color:#8e24aa;box-shadow:0 4px 10px rgba(0,0,0,.5),0 0 16px rgba(142,36,170,.5)}\n"
     ".bd-check span:active{transform:scale(.97)}\n"
     ".bd-check input:checked+span{background:#050607;color:#fff;border-color:#8e24aa;box-shadow:0 0 0 2px #8e24aa,0 0 16px rgba(142,36,170,.55)}\n"
     ".bd-check input:checked+span::before{content:\"\\2713\";background:#8e24aa;border-color:#8e24aa}\n"
     ".bd-check input:focus-visible+span{outline:2px solid #8e24aa;outline-offset:2px}",
     'fix13-pills-to-dropdown-rows')

# ---- 2. TINY I OUT — the bottom-centre I orb 36 -> 48px, glyph bolder.
# 48px in the 56px stage band (bottom:6px -> occupies 6..54, clear of the
# card); 44px on the tight long-ex/long-info steps (48px band, bottom:4px
# -> occupies 4..48, exactly the band). Family orb bytes untouched. ----
edit(STYLE,
     ".bd-info-btn{position:absolute;top:auto;right:auto;left:50%;bottom:10px;transform:translateX(-50%);z-index:6;width:36px;height:36px;border:none;background:none;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center}",
     ".bd-info-btn{position:absolute;top:auto;right:auto;left:50%;bottom:6px;transform:translateX(-50%);z-index:6;width:48px;height:48px;border:none;background:none;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center} /* FIX13 — TINY I OUT: 36 -> 48px, so the bottom-centre I reads as an I, not a tiny unreadable orb in the middle below the dropdown box. */",
     'fix13-info-btn-48px')
edit(STYLE,
     ".bd-info-btn .orb{--s:36px}",
     ".bd-info-btn .orb{--s:48px}\n"
     "/* FIX13 — the I glyph itself goes legible: bigger glyph (62%) with a bold stroke (3), so the I inside the circle reads clearly at phone width. The family orb bytes are untouched — this is a lane override on the button only. */\n"
     ".bd-info-btn .orb .glyph{width:62%;height:62%}\n"
     ".bd-info-btn .orb .glyph svg{stroke-width:3}\n"
     ".bd-phone.bd-long-ex.bd-phase-input .bd-info-btn,.bd-phone.bd-long-info.bd-phase-input .bd-info-btn{width:44px;height:44px;bottom:4px}\n"
     ".bd-phone.bd-long-ex.bd-phase-input .bd-info-btn .orb,.bd-phone.bd-long-info.bd-phase-input .bd-info-btn .orb{--s:44px}",
     'fix13-info-orb-48px-glyph')

# ---- FIX13 asserts in the build (run by build-official.mjs; a miss
# fails the build, no write). ----
edit(BUILD,
     "assert('FIX12c N3 end trailing line fits: end face 96px', s.includes('width:96px;height:96px'));",
     "assert('FIX12c N3 end trailing line fits: end face 96px', s.includes('width:96px;height:96px'));\n"
     "assert('FIX13 pink buttons out: .bd-check options are full-width dropdown rows, never pills (no 999px radius, no colour fill, one purple lit)', s.includes('.bd-check span{display:flex;align-items:center;gap:12px') && !s.includes('.bd-check span{display:inline-block') && !s.includes('.bd-check input:checked+span{background:var(--lit') && s.includes('.bd-multisel-panel .bd-checks{display:flex;flex-direction:column'));\n"
     "assert('FIX13 I legible: bottom-centre info orb 48px with bold glyph (44px on tight steps)', s.includes('.bd-info-btn .orb{--s:48px}') && s.includes('.bd-info-btn .orb .glyph svg{stroke-width:3}') && s.includes('.bd-info-btn .orb{--s:44px}'));\n"
     "/* FIX13 N untouched: this round edits no N bytes and no N rules — proven by the file diff (phone-style3.html + build-official.mjs asserts only) and by the staged OFFICAL_N sha in the probe, not by an assert here. */",
     'fix13-asserts')

def main():
    # Verify every anchor exactly-once BEFORE writing anything.
    for path, old, new, label in edits:
        with open(path, encoding='utf-8') as f:
            text = f.read()
        n = text.count(old)
        if n != 1:
            print('ANCHOR FAIL %s: %r occurs %d times in %s' % (label, old[:80], n, path))
            sys.exit(1)
    for path, old, new, label in edits:
        with open(path, encoding='utf-8') as f:
            text = f.read()
        text = text.replace(old, new, 1)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        print('patched', label)
    print('FIX13 patch applied: %d edits, 0 failures' % len(edits))

if __name__ == '__main__':
    main()
