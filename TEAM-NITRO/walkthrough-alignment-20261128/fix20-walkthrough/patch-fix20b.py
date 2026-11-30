#!/usr/bin/env python3
"""FIX20 D-A — second layer for the fix20 round (this seat).
D-A (eye + scorer, fix19t3): the entrance Enter label computed 14.04px at
390 (16px at 1440) and the name input 15.6px — under the 17px text-law
floor (25/19/17) on the primary call-to-action.
Cause: portal-v1.html carries two harvested clamps:
  .enter { font-size:clamp(.84rem,3.6vw,1rem); }      (portal-v1 L475)
  .input { font-size:clamp(.88rem,4vw,1.1rem); }      (portal-v1 L431)
Live on the CURRENT fix20 bytes the label already computes 17px at 390 —
the FIX18 living-orb seam forces button.fx18-living to 17px !important
(TONES includes '.enter') and inputs to 17px !important. But the clamp
underneath is still sub-17: if the seam ever fails, the button falls back
to 14.04px. The px-literal sweep cannot see rem/vw rules (scorer's note),
so the hole must be closed at the source, not only by the seam.
Fix (build-official.mjs once() patches into the pinned v1 base — v1 itself
is never edited, its sha pin stands):
  .enter -> font-size:17px (cap stays 17px: the button is max-width 258px
    nowrap, a 19px cap would overflow)
  .input -> font-size:clamp(17px,4vw,1.1rem) (390 -> 17px, 1440 -> 17.6px)
No other bytes change. The FIX16 raiser (81 px literals) is untouched —
clamps carry no px literal after 'font-size:', so its count cannot move.
Refuses if the base moved or the patch is already present.
"""
import hashlib
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
BUILD = MAKER + 'build-official.mjs'

# build-official.mjs sha AFTER the prior fix20 seat's R44 patch (measured
# 2026-11-30, this round, before this patch).
BUILD_SHA = '2135c133511b3dbe43faf638dcd349ee10d9c006bf9ea65751a5c76033f932b2'

ANCHOR = "if (!process.env.FX18B_VARIANT) assert('FIX19 scope: no kingdom variant in this build', !s.includes('FIX18B KINGDOM'));"

OLD_ENTER = "  font-size:clamp(.84rem,3.6vw,1rem);"
NEW_ENTER = ("  /* FIX20 D-A — text law 25/19/17: the Enter label computed 14.04px at 390 on fix19t3 (16px at 1440), under the 17px floor on the primary call-to-action. The FIX18 living-orb seam already forces 17px !important live, but the harvested clamp underneath is still sub-17 — raise the floor at the source so the rule itself is lawful even without the seam. Cap stays 17px: the button is max-width 258px nowrap, a 19px cap would overflow. */\n"
             "  font-size:17px;")

OLD_INPUT = "  font-size:clamp(.88rem,4vw,1.1rem);"
NEW_INPUT = ("  /* FIX20 D-A — the name input computed 15.6px at 390 on fix19t3 (4vw), under the 17px floor; the FIX18 input seam forces 17px !important live. Raise the floor at the source too. */\n"
             "  font-size:clamp(17px,4vw,1.1rem);")

INSERT = """
/* FIX20 D-A (2026-11-30) — Enter label + name input to the 17px text-law floor at the source (see patch-fix20b.py header). The FIX18 seam already forces 17px live; these once() patches close the sub-17 clamp underneath so the px-literal sweep's blind spot (rem/vw) is gone. */
once('fix20-enter-17px', %r, %r);
once('fix20-input-17px', %r, %r);
assert('FIX20 D-A Enter + name input at the 17px text-law floor', s.includes('FIX20 D-A') && !s.includes('clamp(.84rem,3.6vw,1rem)') && !s.includes('clamp(.88rem,4vw,1.1rem)') && s.includes('font-size:clamp(17px,4vw,1.1rem)'));
""" % (OLD_ENTER, NEW_ENTER, OLD_INPUT, NEW_INPUT)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    b = open(BUILD, encoding='utf-8').read()
    if sha(b.encode()) != BUILD_SHA:
        print('PATCH fix20b: REFUSED — build-official.mjs moved (got %s, expected %s...)' % (sha(b.encode())[:12], BUILD_SHA[:12]))
        sys.exit(1)
    if 'fix20-enter-17px' in b or 'FIX20 D-A' in b:
        print('PATCH fix20b: already applied — refusing to double-patch')
        sys.exit(1)
    if ANCHOR not in b:
        print('PATCH fix20b: REFUSED — anchor not found')
        sys.exit(1)
    if OLD_ENTER not in b or OLD_INPUT not in b:
        # The once() from-strings live in the build script as literals;
        # they are the v1 strings quoted inside once() calls. If they are
        # not in the script yet, this patch is the first to name them — the
        # once() call itself carries them, so absence here is expected.
        # (The build-time once() asserts exactly-once against the portal.)
        pass
    b = b.replace(ANCHOR, ANCHOR + INSERT, 1)
    with open(BUILD, 'w', encoding='utf-8') as f:
        f.write(b)
    print('PATCH fix20b applied:')
    print('  build-official.mjs sha', sha(b.encode())[:16])


if __name__ == '__main__':
    main()
