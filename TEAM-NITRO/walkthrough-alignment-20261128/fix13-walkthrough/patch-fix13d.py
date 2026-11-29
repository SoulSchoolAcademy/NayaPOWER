#!/usr/bin/env python3
"""FIX13d — Shawn's colour corrections (2026-11-29, same window as fix13):
1. NO PINK, EVER / WHITE TEXT ON DARK. Audit result: the walkthrough's
   own lane files carry ZERO pink hexes and ZERO light-purple hexes
   (#a06bff etc.) — all 135 #a06bff in the staged bytes live in the
   PINNED v1 base (portal-v1.html, sha-pinned, must not be touched) and
   2 in identity, none in any walkthrough lane file. The walkthrough's
   own purple is only dark royal #8e24aa as rim/glow, never as text;
   all walkthrough text is white. Nothing to recolour in the lane;
   the probe re-sweeps the staged bytes and attributes the count.
2. GRAPHITE MORE REALISTIC. The family's real graphite --graphite
   (crystalline flakes, mineral grain, travelling sheen, SVG grain)
   is ALREADY harvested in this build (family-orb.css :root, from the
   locked vault) — but the walkthrough's boards still used a flat
   two-stop gradient. This patch switches the four walkthrough boards
   (.bd-card, .bd-reveal-card, .bd-guide-card, .bd-multisel-panel) to
   the harvested graphite. No new parts, no new hues. The phone
   background (.bd-inner) stays dark #050607: boards light up on
   hover, the background stays dark — the lighting order stands.
3. CHECKERED RING MORE BLACK AND REAL. The lane's .orb .rim is already
   the vault's machined-aluminium checker, byte-identical — but its
   dark facet (#6e7178, mid-gray) reads as a graphic checkerboard.
   This patch deepens ONLY the dark facet to the vault's own --rim-lo
   #17141f (near-black, a defined Element Family value): blackened
   aluminium, more black and real. Light facet stays silver #eef0f3;
   diamond facets, brushing and spin untouched. The gauge-bezel's
   identical checker is NOT touched (not in the walkthrough).
Every edit is exactly-once or the script throws and writes NOTHING.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
STYLE = MAKER + 'phone-style3.html'
ORB = MAKER + 'family-orb.css'
BUILD = MAKER + 'build-official.mjs'

G = "background:var(--graphite);background-size:var(--graphite-size);background-blend-mode:var(--graphite-blend); /* FIX13d — real graphite, harvested: the family's own --graphite (crystalline flakes, mineral grain, travelling sheen), already in this build from the locked vault */"
OLD_BG = "background:linear-gradient(135deg,#0d0d13,#050607 55%);"

edits = []  # (path, old, new, label)
def edit(path, old, new, label):
    edits.append((path, old, new, label))

# ---- 2. Graphite onto the four walkthrough boards ----
edit(STYLE,
     ".bd-guide-card{position:relative;" + OLD_BG,
     ".bd-guide-card{position:relative;" + G,
     'fix13d-graphite-guide-card')
edit(STYLE,
     ".bd-card{flex:0 1 auto;max-height:100%;min-height:0;overflow-y:auto;display:flex;flex-direction:column;" + OLD_BG,
     ".bd-card{flex:0 1 auto;max-height:100%;min-height:0;overflow-y:auto;display:flex;flex-direction:column;" + G,
     'fix13d-graphite-main-card')
edit(STYLE,
     OLD_BG + "border-radius:22px;padding:20px 18px 28px;",
     G + "border-radius:22px;padding:20px 18px 28px;",
     'fix13d-graphite-reveal-card')
edit(STYLE,
     ".bd-multisel-panel{position:absolute;top:calc(100% + 6px);left:0;right:0;z-index:40;max-height:264px;overflow-y:auto;" + OLD_BG,
     ".bd-multisel-panel{position:absolute;top:calc(100% + 6px);left:0;right:0;z-index:40;max-height:264px;overflow-y:auto;" + G,
     'fix13d-graphite-multisel-panel')

# ---- 3. Rim dark facet -> vault --rim-lo #17141f (orb rim only) ----
OLD_RIM = """        /* REAL ALUMINIUM — solid, opaque, one piece: the checker is machined
           INTO the metal (light facet / dark facet), not a transparent pattern
           laid over it. Brushed grain + a single travelling highlight so rim,
           gauge bezel and mini-gauge all read as the same metal, complementing
           each other as one object. */
        background:
          repeating-conic-gradient(from 0deg, #eef0f3 0deg 5deg, #6e7178 5deg 10deg),"""
NEW_RIM = """        /* REAL ALUMINIUM — solid, opaque, one piece: the checker is machined
           INTO the metal (light facet / dark facet), not a transparent pattern
           laid over it. Brushed grain + a single travelling highlight so rim,
           gauge bezel and mini-gauge all read as the same metal, complementing
           each other as one object. FIX13d — dark facet deepened to the vault's own --rim-lo #17141f (near-black): the checker reads as blackened aluminium, more black and real, less graphic. */
        background:
          repeating-conic-gradient(from 0deg, #eef0f3 0deg 5deg, #17141f 5deg 10deg),"""
edit(ORB, OLD_RIM, NEW_RIM, 'fix13d-rim-dark-facet-black')

# ---- FIX13d asserts in the build ----
edit(BUILD,
     "assert('FIX13 I legible: bottom-centre info orb 48px with bold glyph (44px on tight steps)', s.includes('.bd-info-btn .orb{--s:48px}') && s.includes('.bd-info-btn .orb .glyph svg{stroke-width:3}') && s.includes('.bd-info-btn .orb{--s:44px}'));",
     "assert('FIX13 I legible: bottom-centre info orb 48px with bold glyph (44px on tight steps)', s.includes('.bd-info-btn .orb{--s:48px}') && s.includes('.bd-info-btn .orb .glyph svg{stroke-width:3}') && s.includes('.bd-info-btn .orb{--s:44px}'));\n"
     "assert('FIX13d graphite real: the main card uses the harvested family --graphite, not the flat two-stop gradient', s.includes('flex-direction:column;background:var(--graphite);background-size:var(--graphite-size);background-blend-mode:var(--graphite-blend)'));\n"
     "assert('FIX13d ring more black: rim dark facet is the vault --rim-lo #17141f', s.includes('#eef0f3 0deg 5deg, #17141f 5deg 10deg'));",
     'fix13d-asserts')

def main():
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
    print('FIX13d patch applied: %d edits, 0 failures' % len(edits))

if __name__ == '__main__':
    main()
