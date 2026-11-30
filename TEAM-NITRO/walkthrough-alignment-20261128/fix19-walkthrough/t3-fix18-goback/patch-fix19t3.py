#!/usr/bin/env python3
"""FIX19-T3 patch — builds the fix19 portal from the VERIFIED fix18t3 base.

Base: clean-build/portal.html, sha256 53923513a08ee3893e5c5b821779df21f7360a7e60219f9305828bbb2f0d83a2
(47,000,961 B == fix18t3 staged bytes, == deploy-fix18-walk-receipt.json).
Refuses to run unless the base sha matches. Writes clean-build/portal.html
(in place, from the pristine copy) + a difflib report. Does NOT touch the
shared maker dir, the fix18 record, or any live worker.

Changes (each FIX19-named, minimal, no redesign):
 1. FIX19 ENTER GUARD (parse-time submit guard). Diagnosis, proven by code
    reading: the Enter button is type=submit and the ONLY submit handler
    lives in a late script (~line 6313, parses after ~33 MB of walk script).
    A tap / Enter-key before that script parses falls through to a native
    GET submit -> reload to /? (fix18 scorer v4/v6 + maker probe C_no_ball).
    The guard is a parse-time listener on #entryForm (FIX13f pattern, right
    after the entry form) that preventDefaults every submit. preventDefault
    does NOT stop other listeners, so once booted the late handler still
    navigates to /identity.html; before boot the tap is a harmless no-op
    instead of a session-wiping reload. Swallow-only on purpose: it never
    navigates itself, so it cannot bypass the FIX13f ?walk=1 skip guard.
 2. FIX19 NUDGE (only if --nudge is passed AND the settled fix18t3
    measurement says the tail still reads clipped): the Enter button sits
    at the bottom chord of the circular .core, where the chord narrows to
    the text's own width (measured: chord half-width 75px at the text
    centre vs text half-width ~75px — the E and the arrow sit exactly on
    the clip boundary; elementFromPoint returns DIV.portal at the button's
    left/right thirds). Lifting the button by negative margin would overlap
    the name input (input bottom == button top, zero gap). So the lift comes
    from ABOVE, W19-sanctioned: the main N shrinks 120 -> 110px and loses
    its inline line-gap (display:block), and the presence margin-bottom
    4px -> 0. Stack shrinks ~19px, the centred stack's button rises ~10px,
    the text centre moves into a chord ~87px half-width — text inside with
    ~12px spare each side. Same !important shape, after the FIX18 rules.

Usage: python3 patch-fix19t3.py [--nudge]
"""
import difflib
import hashlib
import sys

BASE_SHA = "53923513a08ee3893e5c5b821779df21f7360a7e60219f9305828bbb2f0d83a2"
DIR = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix19-walkthrough/t3-fix18-goback/clean-build/"
BASE = DIR + "portal-base-fix18t3.html"
OUT = DIR + "portal.html"

GUARD_ANCHOR = '</script>\n<div class="returning" id="returningView" hidden>'

GUARD = """</script>
<script>
/* FIX19 ENTER GUARD — the Enter button is type=submit and the only submit
   handler lives in a late script (parses after ~33 MB of walk script), so a
   tap / Enter-key before boot fell through to a native GET submit (/? reload;
   fix18 scorer v4/v6 + maker probe C_no_ball). This parse-time guard arms at
   once (FIX13f pattern, right after the entry form) and preventDefaults every
   submit. preventDefault does NOT stop other listeners, so once booted the
   late handler still navigates to /identity.html; before boot the tap is a
   harmless no-op instead of a session-wiping reload. Swallow-only on purpose:
   it never navigates itself, so it cannot bypass the FIX13f ?walk=1 guard. */
(function(){
  try {
    var f = document.getElementById('entryForm');
    if (f) f.addEventListener('submit', function(e){ e.preventDefault(); }, true);
  } catch(e){}
})();
</script>
<div class="returning" id="returningView" hidden>"""


def main():
    nudge = "--nudge" in sys.argv[1:]
    src = open(BASE, encoding="utf-8", errors="replace").read()
    sha = hashlib.sha256(src.encode("utf-8")).hexdigest()
    if sha != BASE_SHA:
        print(f"REFUSE: base sha {sha} != pinned {BASE_SHA}")
        return 2
    if GUARD_ANCHOR not in src:
        print("REFUSE: guard anchor not found")
        return 2
    if src.count(GUARD_ANCHOR) != 1:
        print(f"REFUSE: guard anchor count {src.count(GUARD_ANCHOR)} != 1")
        return 2
    if "FIX19 ENTER GUARD" in src:
        print("REFUSE: guard already applied")
        return 2
    out = src.replace(GUARD_ANCHOR, GUARD, 1)
    if nudge:
        seam = ".portal .core .content .fp-main-n{padding-top:0px !important}"
        if seam not in out:
            print("REFUSE: FIX18 seam rule not found for nudge")
            return 2
        if "FIX19 NUDGE" in out:
            print("REFUSE: nudge already applied")
            return 2
        nudge_block = (
            "\n/* FIX19 NUDGE (settled fix18t3 measurement: chord half-width 75px at "
            "the Enter text centre vs text half-width ~75px — E + arrow sit on the "
            "clip boundary; input bottom == button top, zero gap, so a negative "
            "margin would overlap the input. Lift comes from above, W19-sanctioned: "
            "N 120 -> 110px + display:block kills the inline line-gap; presence "
            "margin-bottom 4px -> 0. Stack -~19px, button +~10px, text centre into "
            "an ~87px chord.) */\n"
            ".portal .core .content .fp-main-n img{display:block !important;margin:0 auto !important;height:110px !important;width:auto !important}\n"
            ".portal .core .content .presence{margin-bottom:0px !important}"
        )
        out = out.replace(seam, seam + nudge_block, 1)
    open(OUT, "w", encoding="utf-8").write(out)
    new_sha = hashlib.sha256(out.encode("utf-8")).hexdigest()
    print(f"base {len(src)} B sha {sha[:12]}...")
    print(f"patched {len(out)} B sha {new_sha}")
    print(f"guard: {'FIX19 ENTER GUARD' in out}, nudge_px: {nudge}")
    base_lines = src.split("\n")
    out_lines = out.split("\n")
    diff = list(difflib.unified_diff(base_lines, out_lines, "fix18t3-base", "fix19t3", lineterm=""))
    print(f"diff lines: {len(diff)}")
    for d in diff:
        print(d[:220])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
