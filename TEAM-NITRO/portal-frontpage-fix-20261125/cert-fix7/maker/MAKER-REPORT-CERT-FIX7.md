# MAKER REPORT — CERTIFICATE FIX7 (full scope, final)
Date: 2026-11-29. Branch `portal-frontpage-fix-20261125-r6` (HEAD `2d532978…`).
Staged only. Nothing live, nothing to Shawn.

## Scope (three items + four gates, as amended)
- **D1** — I-panel privacy closing line, Shawn verbatim: "Naya is a truly private,
  secure intelligence network — a collective intelligence network."
- **D2** — Post-Enter taken-alias state breaks the layout (top priority): status
  sliced behind the input, Enter squashed, I overlapping Enter, seal clipped
  by the plaque top, both widths. Fix so the taken state is as clean as rest.
- **D3** — Soft purple glow behind the N (separate layer, behind the whole ball,
  not flat, not neon, nothing on the front of the marble) + the CHECKERED ring,
  never a solid gray ring (Shawn's rule, voice call 2026-11-29 ~17:19–17:25 UTC).
- **Four gates** (locked by Shawn, voice call 2026-11-29 ~10:24 MST): hard deploy
  gate, re-probe everything every round, fresh link every round, shared defect
  list. A checker PASS is invalid unless it proves all four.

## Build — `build-certfix7.mjs` 51/51 PASS, 0 FAILs
Output `identity.html` **613,267 B, sha256
`630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907`**
(base FIX6: 609,245 B, sha `30dfeafe…`). Exact-reconstruction assert proves
undoing the FOUR known changes reproduces the FIX6 base byte-for-byte.

Changes (only these, all in `identity.html`; portal + agreement untouched):
1. **D1** — the one sentence swapped, exactly once; old line gone; "truly private"
   occurs once in the file.
2. **D2** — taken-state CSS, appended last, scoped to
   `.cert-plaque:has(.alias-status[data-state="taken"])`: face becomes a
   scrolling column (`display:flex; flex-direction:column; overflow-y:auto` —
   the file's own FIX1 pattern); zones `flex-shrink:0`; foot children
   `flex-shrink:0`; head `align-self:stretch; margin-top:auto`, foot
   `margin-bottom:auto` (overflow-safe centering); status `margin-top:2px`;
   Enter `min-height:69px` (two rules, incl. the exact 5-class selector so it
   wins on desk and beats the 44px phone rule); foot-row `margin-top:16px`.
3. **D2b** — the checker re-probe caught the absolute echo name striking through
   the TITLE (316x37px overlap, both widths): in the taken state the name goes
   static in flow between certifies and the input (the file's own is-certified
   pattern, `position:static; transform:none; width:auto; margin:6px 0 10px`),
   with fit trims (face padding 12px top / 16px bottom; seal 64->56 on phone
   only — desk fits without it).
4. **D2c** — the same re-probe's geometry diagnosis caught `scrollIntoView(
   {block:'center'})` in the taken + error branches scrolling the face to its
   11px max AND the plaque (overflow:hidden still scrolls: 22px phone / 58px
   desk), moving the whole face up and slicing the seal (-17 phone / -26 desk).
   Both calls are now `{block:'nearest'}`: no scroll when the note is visible
   (it is, in the fitting stack), minimum scroll if it ever sits below the fold.
   The 2026-11-24 v2 intent (bring a below-fold note into view) is preserved.
5. **D3** — `<span class="cert-seal-aura">` as first child of `.cert-seal-wrap`;
   aura CSS harvested from the family's `.hub-aura` + `#heroOrb::before`:
   `position:absolute; left:50%; top:50%; width:170%; height:170%; z-index:0;
   transform:translate(-50%,-50%); border-radius:50%; pointer-events:none;
   background:radial-gradient(circle, rgba(142,36,170,.42) 0%,
   rgba(142,36,170,.20) 42%, rgba(142,36,170,.07) 60%, transparent 70%);
   filter:blur(14px); animation:breatheGlow 9s ease-in-out infinite;`
   Declaration-level diff vs the Vault allows ONLY selector/size/gradient
   differences (verified, zero other diffs). Seal z-index:1, orbit z-index:2
   (aura behind). `breatheGlow` keyframes already in the file, byte-identical
   to the Vault, exactly once — NOT redefined. Seal-img rule untouched
   (no front glow). **Ring:** the seal artwork already carries the CHECKERED
   ring (white-and-gray checkered squares, proven by the checker's close-ups
   at rest + after Enter, both widths) — no solid gray circle anywhere, so no
   ring fix was needed.

### Mid-round failure the checker caught (recorded honestly)
The D2b edit added a stray `*/` mid-comment in the FIX7 block, closing the
comment early. The browser silently dropped the ENTIRE FIX7 block — the page
rendered fix6 bytes with no error, and the v3 checker round measured fix6
numbers (seal -10, Enter 44, aura unstyled) while the staged bytes were fix7.
Substring asserts cannot catch this (they prove text is present, not that it
parses). Fixed by removing the stray `*/`; the build now asserts exactly one
`/*` and one `*/` in the block, and the checker proved the rules parse in the
browser via CSSOM (all 14 FIX7 rules present, aura computed `position:absolute`
+ purple gradient). Landed in the shared list as C10.

## Design laws — `check-design-laws.py`
**2 FAIL / 1 WARN — identical to the FIX6 base** (lines 258, 880, 1404;
pre-existing only). Zero new violations. Evidence:
`evidence/design-laws-cf7-identity.txt` (fix7) vs
`evidence/design-laws-cf7-identity-base.txt` (base).

## Deploy gate (Gate 1) — `deploy-gate-certfix7.mjs` ALL PASS
Family fingerprint 436,400 B sha `8a25720d…`; OFFICIAL N sha `9da7396c…` +
bytes in identity; breatheGlow byte-identical to Vault (exactly once);
hub-aura harvest diff empty outside the allowlist; aura purple not white;
D1/D2/D3 markers; portal + agreement untouched. Log:
`evidence/deploy-gate-certfix7.log`. The checker re-ran the gate and
independently re-hashed the aura harvest (vault-only diffs: white gradient +
56% size only; fix7-only diffs: purple gradient + 170% size only).

## Staging (Gate 3) — NEW worker, old one dead
Worker `portal-frontpage-fix-20261125-r7-staging` PUT (HTTP 200); workers.dev
route enabled (it is disabled by default on new workers). KV binding
`WELCOME_ASSETS` verified present after PUT.
**New link: `https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev/identity.html`
— HTTP 200, 613,267 B, sha matches.**
Staged verifier `verify-certfix7.mjs` **35/35 PASS** (staged == lane on `/`,
`/identity.html`, `/agreement`, `/sw.js` + D1/D2/D2b/D2c/D3 asserts).
Portal sha `6284d8ba…`, agreement sha `1e154f5a…` (KV key
`agreement-v25-r6f.html`, not re-PUT). **Old r6 worker DELETED (HTTP 200
delete); old link now 404, body "error code: 1042", 17 B.** Gate 3 proven
from the maker side and re-proven by the checker (see checker verdict).

## Gate 4 — shared defect list
`~/workspace/team-nitro/SHARED-DEFECT-LIST.md` — read before starting.
Applied: UNIVERSAL U1–U10 (pink — none rendered, "pink" occurs only in
comments saying "no pink"; flat — nothing flat added, Enter keeps depth +
green edge; oversized icons — seal shrinks 64->56 on phone in taken state
rather than stretching the layout; wrong rings — N upright/still, marble CW,
ring CCW, checkered ring proven, soft purple glow behind; dead taps — Enter,
I, X all tapped by the checker and working; gray/under-17px text — none
added; neon/glow inside — aura is OUTSIDE/behind only; two same colours /
invented parts — nothing invented, all harvested; stale build — new link,
old dead; buttons overlaid / text clipped / empty black space — taken state
re-proved whole) and CERTIFICATE C1–C7 (date/time gone; heading white bigger
centred; one aligned input style, ONE green-edged "Enter NayaNET"; bottom
JUST the I with the claim panel + privacy words ending in the corrected D1
line; N real spinning top centre, N upright, only outer flow moves, corner
jewels purple not pink; name not squished/separated, whole top aligned;
fresh "Shawn" typing flow testable). **New defects landed in the list the
same pass: C9 (taken-state name strikes the title), C10 (stray `*/` kills a
whole CSS block), C11 (`scrollIntoView({block:'center'})` slices the seal).**

## Carried, not fixed in this round
(a) The 189px phone / 225px desk black band between Enter and the I — measured
and reported only; no content on his list fills it; captain-eye decision.
(b) Fresh-alias live claim end-to-end still UNPROVEN — named, never claimed.
(c) Name renders in Newsreader, not Marcellus — open font question.
(d) Portal "Read the agreement" link is 14px, not 17px per law (measured by
the checker on FIX3 portal bytes, untouched by fix7) — carried defect.
(e) Agreement footer "agreement" link not verifiable at cold load (the only
link in the DOM at load is a hidden 0x0 YouTube link; the footer lives on the
end slide of the 27-slide deck) — needs a deck walk, not a fix7 change.
(f) One console 404 on identity cold load (single unidentified resource;
page renders fully, zero broken images) — open observation.

## Independence note
This seat ran at depth 2 and could not spawn separate maker/checker
subagents, so the checker re-probe ran in the same agent session (fresh
probe script, fresh Chromium profiles, own measurements, own screenshots) —
see `checker/CHECKER-VERDICT-CERT-FIX7.md`. The checker caught two real
defects the maker missed (D2b name-over-title, D2c scroll slice) and one
build-breaking defect (stray `*/`), each fixed and re-probed before filing.
