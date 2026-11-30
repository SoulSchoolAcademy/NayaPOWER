#!/usr/bin/env python3
"""FIX21 patch — builds the fix20 portal from the VERIFIED fix19t3
base (the brief's base), NOT from the living-orb lineage.

BASE-LINEAGE FINDING (coordinator, 2026-11-30 22:46 UTC — verified by me
this round, in writing, before any rebase):
  * The staged fix20 build (47,011,290 B, sha bc529aee) is on the LIVING-ORB
    lineage: 1x 'FIX18 LIVING-ORB', 0x 'FIX19 ENTER GUARD', 0x 'FIX19 NUDGE'
    (my own count on evidence/deploy-fix20-download.html).
  * The briefed fix19t3 base (47,002,490 B, sha be30354c) carries 1x each
    fix19 marker and 0x living-orb (my own count on the t3 download).
  * The prior fix20 seat (R44 door, 21:09-21:34 UTC) did NOT deliberately
    choose the living-orb base: it built from fix8/maker (the shared build
    path, sha f2ba612a), believing it carried "FIX19" — but the "FIX19" it
    carried was the OTHER seat's fix19 (face/X, in phone-script3/style3),
    not fix19t3's guard+nudge, which were never landed in shared source.
    They exist only as a portal-level patch (patch-fix19t3.py) on the
    fix18t3 copy in t3-fix18-goback/clean-build/. A lineage fork, never
    merged — a base error by omission, not a deliberate choice.
  * PROOF the staged build REGRESSES fix19t3's entrance fixes (real taps +
    settled geometry, not markers):
    - GUARD: exactly ONE addEventListener('submit') in the whole staged
      portal — the LATE handler (~line 6313 area). No parse-time guard
      exists (FIX13f returns early for plain loads, disables Enter only
      under ?walk=1). Two early taps (rect-stable, topIsEnter true,
      readyState loading, bdPhone false) did not fall through only because
      the late handler attached in the race window (bdPhone flipped true
      within 3s). The fallthrough window is REAL on this lineage.
    - NUDGE: settled 390 measurement — clearance 4px (fix19t3: 15px),
      N 120px (fix19t3: 110px), chord half-width at the text centre 72px
      vs text half-width 107px; elementFromPoint grid shows the E and the
      arrow outside the button's visible chord; my own eye on the settled
      screenshot reads "Enter NayaNE" — T and arrow cut by the rim.
  * THEREFORE: the round as staged REGRESSES fix19t3's entrance fixes.
    This patch rebuilds on fix19t3 (be30354c) and carries: the R44 door,
    D-A (clamp floor), the FIX20 D-A FIT (see below), D-C (X z-index),
    D-19-1 (face gate). The L1 build I made earlier this round
    (8fb6e4b1, never deployed) is ABANDONED. No maker PASS is claimed on
    the L1 bytes. This is a stated rebase, not a silent one.

Base: clean-build/portal-base-fix19t3.html, sha256
  be30354c7030165f9aecc594de2a3e568757fbbe2f0a6a95ed6da482e75bae33
  (== fix19t3 staged bytes). Refuses unless the base sha matches.
Writes clean-build/portal.html (in place, from the pristine copy).
Does NOT touch the shared maker dir, the fix19t3 record, or any live worker.

Changes (each FIX20-named, minimal, no redesign):
 1. R44 DOOR — the 3x R23 Hub URL (TEAM-NITRO hub-unified R23, cb 5a1d)
    becomes the R44 Hub URL (hub-alignment r44, cb a21d). Same shape as
    the prior fix20 seat's door change, re-applied on this base.
 2. FIX20 D-A — Enter clamp (.84rem/3.6vw/1rem = 14.04px at 390, 16px at
    1440) -> font-size:17px; name-input clamp (.88rem/4vw/1.1rem = 15.6px
    at 390) -> clamp(17px,4vw,1.1rem). The 17px text-law floor, at source.
 3. FIX20 D-A FIT — the FIX19 nudge alone is INSUFFICIENT at 17px text:
    chord after nudge ~85px vs 17px text half-width ~107px (measured on
    the living-orb lineage at settle: text 215px wide). So the fit comes
    from two measured adjustments, W19-sanctioned (make it smaller if it
    does not fit elegantly): N 110 -> 95px (stack -15px, button +~7px,
    chord ~92px) AND Enter letter-spacing .18em -> .06em (text ~215px ->
    ~186px, half-width ~93px). Live-measured after; if the chord still
    trails the text, N goes to 90 (constants at the top of this file).
 4. FIX20 D-C — `.bd-phone.bd-revealed .bd-stage{overflow:visible;
    z-index:3}` after the bd-reveal display rule: the revealed stage must
    sit above the walkhead (z-index 2), or the walkhead covers the X when
    the board rises to top:-84px. Same fix as the other seat's fix19
    D-19-2, ported to the fix19t3 base. The revX handler itself is already
    the FIX2 close-handler on this base — only the stacking is missing.
 5. FIX20 D-19-1 — the face gate, ported verbatim from the other seat's
    fix19 (phone-script3.html): _picStarted/_showFace, so the face renders
    only before the first picture step and never over a picture; plus the
    CSS guard `.bd-phone.bd-phase-pic .bd-stage-face{display:none
    !important}`. On this base the face is rendered unconditionally
    (faceSrc has no gate) — that is the carried defect.

NOT carried (stated, not hidden): the living-orb initial-ball seam
(FIX18 door keys initial/gcolor/gnum + applyInitialBall). It is a ~9KB
FIX18-living-orb-seat seam with no portal-level port; the R44 Hub does
not render the initial ball anyway (prior fix20 seat's proven gap, Hub
lane). The rebase preserves fix19t3's door params exactly (the eye's
proven full-answer set). Merging the initial-ball seam is a captain's
decision, same class as the D-19 merge question.

Usage: python3 patch-fix20t3.py
"""
import hashlib
import sys

BASE_SHA = "be30354c7030165f9aecc594de2a3e568757fbbe2f0a6a95ed6da482e75bae33"
DIR = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix21-walkthrough/clean-build/"
BASE = DIR + "portal-base-fix19t3.html"
OUT = DIR + "portal.html"

R23_URL = ("https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html"
           "&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd")
R44_URL = ("https://naya-proof-host.nayapower.workers.dev/?file=team-nitro%2Fhub-alignment-20261128%2Fr44%2Fhub-r44.html"
           "&ref=hub-alignment-r44&cb=a21dae24656d976c58956cafa8cab7b32df05e23")

# FIX20 D-A FIT constants — re-cut by editing these two and re-running.
FIT_N_PX = 95          # N img height after the FIX19 nudge's 110px
FIT_TRACKING = ".06em"  # Enter letter-spacing after the original .18em

OLD_ENTER_CLAMP = "font-size:clamp(.84rem,3.6vw,1rem);"
NEW_ENTER = ("/* FIX20 D-A — clamp floor raised to the 17px text-law floor "
             "(was .84rem/3.6vw/1rem = 14.04px at 390, 16px at 1440). */\n"
             "  font-size:17px;")
OLD_INPUT_CLAMP = "font-size:clamp(.88rem,4vw,1.1rem);"
NEW_INPUT = ("/* FIX20 D-A — input floor raised to the 17px text-law floor "
             "(was .88rem/4vw/1.1rem = 15.6px at 390). */\n"
             "  font-size:clamp(17px,4vw,1.1rem);")

NUDGE_RULE = (".fp-main-n img{display:block !important;margin:0 auto !important;"
              "height:110px !important;width:auto !important}")
FIT_BLOCK = (
    "\n/* FIX21 (2026-11-30) — fix21 rebuild on fix19t3 (be30354c): carries the fix20t3 rebase hunks (R44 door, D-A source raise + FIT, D-C, D-19-1) onto the correct base; the rebase bytes (4efaa14b) were never staged. */\n"
    "/* FIX20 D-A FIT — the FIX19 nudge alone is insufficient at 17px "
    "text (chord ~85px after nudge vs text half-width ~107px, measured "
    "at settle on the living-orb lineage). W19-sanctioned: make it smaller "
    "if it does not fit elegantly. N 110 -> %dpx (stack -%dpx, button "
    "+~%dpx, chord ~92px) and Enter tracking .18em -> %s (text ~215px -> "
    "~186px, half-width ~93px). Live-measured after; if the chord still "
    "trails the text, N goes to 90. */\n"
    ".portal .core .content .fp-main-n img{height:%dpx !important}\n"
    ".portal .core .content .enter{letter-spacing:%s !important}"
    % (FIT_N_PX, 110 - FIT_N_PX, (110 - FIT_N_PX) // 2, FIT_TRACKING, FIT_N_PX, FIT_TRACKING)
)

REVEAL_RULE = ".bd-phone.bd-revealed .bd-reveal{display:flex}"
DC_BLOCK = (
    "\n/* FIX20 D-C — the revealed stage must sit above the walkhead "
    "(z-index 2), or the walkhead covers the X when the board rises to "
    "top:-84px. Same fix as the other seat's fix19 D-19-2, ported to the "
    "fix19t3 base. The revX handler is already the FIX2 close-handler "
    "here — only the stacking was missing. */\n"
    ".bd-phone.bd-revealed .bd-stage{overflow:visible;z-index:3}"
)

OLD_FACE = ("var faceSrc = (window.NAYA_PICS && window.NAYA_PICS.length) "
            "? window.NAYA_PICS[(n - 1) % window.NAYA_PICS.length] : '/agmt-b06.png';")
NEW_FACE = (
    "/* FIX20 D-19-1 — face gate, ported verbatim from the other seat's "
    "fix19 (phone-script3.html): once any picture step has started, the "
    "face never renders again, so it can never pop up over a picture or "
    "an example image. The end-screen face (fpWalkEndPic) is untouched. */\n"
    "    var _picStarted = false;\n"
    "    if (window.QUESTIONS) { for (var _qi = 0; _qi < n - 1; _qi++) { if (window.QUESTIONS[_qi] && window.QUESTIONS[_qi].pic) { _picStarted = true; break; } } }\n"
    "    var _showFace = !step.pic && !_picStarted;\n"
    "    var faceSrc = _showFace ? ((window.NAYA_PICS && window.NAYA_PICS.length) ? window.NAYA_PICS[(n - 1) % window.NAYA_PICS.length] : '/agmt-b06.png') : '';"
)
PHASEPIC_ANCHOR = ".bd-phone.bd-phase-pic .bd-bgpic{opacity:1}"
FACE_CSS = (
    "\n/* FIX20 D-19-1 — belt and braces with the JS gate above: the face "
    "is display:none on any picture-phase phone. */\n"
    ".bd-phone.bd-phase-pic .bd-stage-face{display:none !important}"
)


def fail(msg):
    print("REFUSE: " + msg)
    return 2


def main():
    src = open(BASE, encoding="utf-8", errors="replace").read()
    sha = hashlib.sha256(src.encode("utf-8")).hexdigest()
    if sha != BASE_SHA:
        return fail(f"base sha {sha} != pinned {BASE_SHA}")
    # preconditions — every anchor exactly once, no fix20 already applied
    checks = [
        ("FIX20 D-A" in src, "fix20 already applied"),
        (src.count(R23_URL) != 3, f"R23 URL count {src.count(R23_URL)} != 3"),
        (src.count(OLD_ENTER_CLAMP) != 1, f"enter clamp count {src.count(OLD_ENTER_CLAMP)} != 1"),
        (src.count(OLD_INPUT_CLAMP) != 1, f"input clamp count {src.count(OLD_INPUT_CLAMP)} != 1"),
        (src.count(NUDGE_RULE) != 1, f"nudge rule count {src.count(NUDGE_RULE)} != 1"),
        (src.count(REVEAL_RULE) != 1, f"reveal rule count {src.count(REVEAL_RULE)} != 1"),
        (src.count(OLD_FACE) != 1, f"faceSrc line count {src.count(OLD_FACE)} != 1"),
        (src.count(PHASEPIC_ANCHOR) != 1, f"phase-pic anchor count {src.count(PHASEPIC_ANCHOR)} != 1"),
        ("FIX19 ENTER GUARD" not in src, "FIX19 ENTER GUARD missing from base"),
        ("FIX19 NUDGE" not in src, "FIX19 NUDGE missing from base"),
        ("_showFace" in src, "_showFace already in base"),
    ]
    for bad, msg in checks:
        if bad:
            return fail(msg)
    out = src
    out = out.replace(R23_URL, R44_URL)                      # 3x R44 door
    out = out.replace(OLD_ENTER_CLAMP, NEW_ENTER, 1)         # D-A enter
    out = out.replace(OLD_INPUT_CLAMP, NEW_INPUT, 1)         # D-A input
    out = out.replace(NUDGE_RULE, NUDGE_RULE + FIT_BLOCK, 1)  # D-A fit
    out = out.replace(REVEAL_RULE, REVEAL_RULE + DC_BLOCK, 1)  # D-C
    out = out.replace(OLD_FACE, NEW_FACE, 1)                 # D-19-1 JS
    out = out.replace(PHASEPIC_ANCHOR, PHASEPIC_ANCHOR + FACE_CSS, 1)  # D-19-1 CSS
    # postconditions
    post = [
        ("FIX21" in out, "FIX21 marker missing"),
        ("FIX20 D-A" in out, "D-A marker missing"),
        (out.count(R23_URL) == 0, "R23 URL remains"),
        (out.count(R44_URL) == 3, f"R44 URL count {out.count(R44_URL)} != 3"),
        (OLD_ENTER_CLAMP not in out, "old enter clamp remains"),
        (OLD_INPUT_CLAMP not in out, "old input clamp remains"),
        ("FIX20 D-A FIT" in out, "D-A FIT marker missing"),
        ("FIX20 D-C" in out, "D-C marker missing"),
        ("FIX20 D-19-1" in out, "D-19-1 marker missing"),
        ("FIX19 ENTER GUARD" in out, "FIX19 GUARD lost"),
        ("FIX19 NUDGE" in out, "FIX19 NUDGE lost"),
        (out.count("_showFace") == 2, f"_showFace count {out.count('_showFace')} != 2"),
    ]
    for ok, msg in post:
        if not ok:
            return fail(msg)
    open(OUT, "w", encoding="utf-8").write(out)
    new_sha = hashlib.sha256(out.encode("utf-8")).hexdigest()
    print(f"base {len(src)} B sha {sha}")
    print(f"patched {len(out)} B sha {new_sha}")
    print("R44 x3, D-A enter+input, D-A FIT N=%d tracking=%s, D-C, D-19-1 JS+CSS" % (FIT_N_PX, FIT_TRACKING))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
