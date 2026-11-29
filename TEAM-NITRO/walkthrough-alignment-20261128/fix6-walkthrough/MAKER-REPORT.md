# MAKER REPORT — Walkthrough FIX6

**Round:** FIX6 (maker) · **Date:** 2026-11-29 · **Dispatched:** 01:08:59 MST · **Reported:** ~02:45 MST (over the one-hour max — the build + two full probe runs + 1440 pass took longer; the work is complete, the filing is the one item left open)
**Staged:** https://official-walkthrough-staging.nayapower.workers.dev/
**Branch:** `walkthrough-official-20261127` · **Dispatch commit:** `2fbe827b4d76fd91287af90f2ea876bdc0cb3fcb`
**Staged portal.html:** 47,474,318 B · sha256 `bafd21ce9341b2affc1f5d2e313557b405c4196dcc14633fc27fd0a41583d7f8` (verified staged == local build bytes, curl 200)
**Staged identity.html:** 307,363 B · sha256 `2ed6ae994e7b372ad00b6865ae4f78ca087080ef11b3c1dad76ad8328885d4a2` (staged == local byte-identical — see D3)

**Verdict sought:** both checker defects fixed and re-proven at 390×844 and 1440×900. **This is NOT live-ready** — independent checker + captain's eye walk on a real phone still required. Nothing live, nothing to Shawn.

## What the checker found (FIX5 report, 2026-11-29)

- **D1** — marble N ball sliced at the bottom edge on every step, worse on the end screen (end ball rect bottom y=871 vs 844 viewport, ~2/3 visible). Fails Law §9.
- **D2** — Favorites card slices the 5th field's label mid-glyph in the resumed state. Fails Law §6.
- **D3** — report only: identity size misreported.
- **D4** — re-probe only: `brokenImgs` 139 after back-from-Hub vs FIX4's 28.

## Root causes (proven, not guessed)

**D1 — the ball button was 48px tall while the orb inside it is 124px.** The `.bd-ball` button laid out at 48px (computed height, width 124px) while the family `.orb` inside it renders 124×124 (128 with the family's `scale(1.03)`). The foot therefore never accounted for the ball: the orb overflowed its button downward and `.bd-inner` (`overflow:hidden`, padding-box bottom 808 at 390×844) clipped it — 3–8px on every step, 63px on the end screen. Taps still worked (the orb is the hit target, events bubble) — no hidden tap defect. The family ball's bytes were never the problem and were not touched.

**D2 — a phantom duplicate "Example artists" box on resume.** `buildFields` computes `inList` only for non-cascade fields, so on restore a cascade field with a saved in-list value (artists = "Queen") rendered its `-other` type-in visibly with the saved value, and `refreshChild` then set the select correctly but never hid that already-visible other input. The citizen saw "Queen" twice; the phantom box's ~60px pushed the last field's label mid-glyph past the card's bottom edge. On first arrival the field fits (by 1px) — the slice only appears on resume.

## Fixes (build inputs only — `fix8/maker/`, never portal.html directly)

`phone-style3.html`:
- `.bd-ball` now carries the orb's rendered height: `height:136px` desktop, `height:128px` in the ≤860px rule (124 × 1.03). The foot now accounts for the ball.
- `.bd-foot` is a ROW — back arrow, ball, next arrow (`flex-direction:row; justify-content:space-between`). Arrows flank the ball as the eye already read them. Foot 144 tall instead of 194 (column), costing the stage only 26px instead of 76px. End foot stays a single-child column, centered, 132 tall.
- Chrome tightenings pay the stage cost back (2–8px each, no text-size, colour, or frame changes): phone height `100vh-52`/`100vh-24` → `100vh-16` (+8); statusbar padding 14/6 → 12/4 (−4); stage padding ≤640 6/8 → 4/6 (−4); question margin 8 → 6 (−2); face margin-bottom (has-fields) 6 → 4 (−2); card padding (has-fields) 14 → 12 (−4); field gaps 10 → 8 (−8); end link-row margin 8 → 4 (−4); end grid gap 4 → 2 (−4); end title margin 0 0 2 → 0 (−2); end lines margin-bottom 3 → 2 (−4); end foot padding 4 → 2 (−4); end statusbar padding-top/bottom 4/2 → 3/1 (−2).

`phone-script3.html`:
- `buildPhone` foot template: ball + arrows wrapper replaced by `[back][ball][next]` in one row (same ids `fpWalkBack`/`fpWalkNext`, same classes — all listeners still find them).

`engine.js` (3 edits):
- `refreshChild` inList branch: `if (saved && inList && sel) { sel.value = savedVal; if (other) { other.hidden = true; other.value = ''; } }` — the phantom box is hidden and cleared.
- Resume branch (after `idx = S.idx; render(false);`): if the card still overflows, scroll it to its bottom (`scrollTop = scrollHeight - clientHeight`). Self-limiting; no-op when everything fits.
- Back button: `back.hidden = idx === 0` → `back.style.visibility = (idx === 0 ? 'hidden' : '')` — the hidden back arrow on step 1 still occupies its 48px slot so the row's space-between keeps the ball centered. Visibility-hidden takes no taps.

`build-official.mjs`: 5 new FIX6 asserts (button heights, row foot, end-foot centering, back visibility, refreshChild hide, resume scroll); 3 older asserts updated to the new exact strings (phone height `100vh-16`, field gap 8px / card padding 12px).

**Untouched:** `family-orb.css` (sha256 `cb7bedc9…`) and `family-orb.js` (`149ad5f3…`) — byte-identical to before this round. Marble data URI in the built portal is byte-identical to the vault (52,503 chars incl. `data:image/webp;base64,` prefix; 52,480 payload — matches the checker's figure). Real N preserved.

**Build:** `node build-official.mjs` → **116 PASS, 0 FAIL** (was 111; +5 FIX6 asserts). `node build-worker-official.mjs` → worker 47,812,318 B. Deployed to the staging worker (`cf-worker.py put-script … official-walkthrough-staging …`, `success: true`, no errors). Staged portal re-verified by curl: 47,474,318 B, sha `bafd21ce…` == local build.

## Proof — D1 (ball whole) — 390×844, fresh walk, alias `fix6nova2`, cert Nº 000947

Harness: `evidence/pw-fix6-walk.py` (the checker's harness + per-step geometry audit), log `evidence/pw-fix6nova2-log.json`, EXIT 0. Screenshots `evidence/pw-fix6nova2-step-*.png` (27 steps), `pw-fix6nova2-end*.png`.

- **27/27 step geometry events: `wholeInInner: true`, 0 clipped.** (Baseline: 27/27 clipped 3–8px.)
- **End screen:** ball rect 675..802, `.bd-inner` padding-box bottom 816, `wholeInViewport: true`, `wholeInInner: true`, `clipBy: none`. Foot 676..808 (132 tall). (Baseline: ball 747..871, clipped 63px.) Screenshot `pw-fix6nova2-end-settled.png` read with my own eye: the whole ball, "Congratulations, you're hired", Certificate Nº 000947, link `fix6nova2.nayanet.app`.
- Full walk completed on the new build: 27 steps seen, 47 answer keys, `reveal: true`, fail hidden, Hub R23 reached with answers in the URL, Dashboard tap landed on the staged dashboard rebuild. One transient 503 on `agmt-b07.jpg` during the run (healed by the FIX2 retry — known behaviour, walk unaffected).

## Proof — D1 — 1440×900 (the checker never captured this; this round does)

Harness: `evidence/pw-fix6-1440.py`, log `evidence/pw-fix6-1440-log.json`, EXIT 0, zero page errors. Screenshots `evidence/pw-fix6-1440-*.png`.

- **Live step:** ball 715..847, `wholeInViewport: true`, `wholeInInner: true` (inner bottom 872).
- **Favorites arrival + filled:** ball 689..825 / 688..820, whole both ways.
- **End screen** (seeded completed state for `fix6nova`, cert Nº 000946 — re-verified live, link `fix6nova.nayanet.app`, fail hidden): ball 724..856, `wholeInViewport: true`, `wholeInInner: true`. Screenshot `pw-fix6-1440-end-settled2.png` read with my own eye: whole ball, hired title, cert, grid intact.

## Proof — D2 (resumed favorites, last field fully visible) — 390×844

Resume card audit after reload on favorites (`resume_card` in the 390 log; screenshot `pw-fix6nova2-resume.png`, read with my own eye):

- Card 122..662. Last field "What else you love, in your own words": label 569..609, input 613..661 — **both fully above the card bottom (662)**. No slice, no hidden input.
- "Example artists": `otherVisible: false`, `otherVal: ""` — **the phantom box is gone**; "Queen" appears once, in its select.
- Retained values proven: brand Nike, music Rock/Jazz, artists Queen, hobby Gardening, loveelse "sunsets and good books".
- First arrival still fits (no regression from the tightenings): last field bottom 649 vs phone bottom 828, `fully_in_view: true`.

**1440×900 resume:** card 152..690; last-field label 579..619, input 623..671 — fully visible; artists other hidden. Card `scrollH == clientH` (538 == 538, zero overflow).

**Honest note on the resume scroll guard:** in the 390 resume audit `scrollTop` measured 0 while `scrollH` (553) exceeded `clientH` (540) by 13px — the guard measured as a no-op at restore time (content still settling when it ran), and the field is fully visible by the phantom-box removal alone. The guard stays as belt-and-braces for slower layouts; it did not do the work in this audit and I do not claim it did. The 13px excess is card bottom padding — nothing is hidden below the last input (input bottom 661, card bottom 662).

**Observed, not a defect:** on the 1440 *filled* audit (music dropdown still open) the music field's own type-in box showed `otherVisible: true` with an **empty** value; on resume (dropdown closed) it is hidden. That is the multisel's own empty type-in inside its open dropdown — not the D2 phantom, which carried a saved value. No overflow either way (scrollH == clientH).

## D3 — identity size (report only, corrected by measurement)

The FIX5 report's 306,864 B was the error; the checker's 307,363 B is correct. Measured now: local file 307,363 B, staged curl 307,363 B, `cmp` identical, sha `2ed6ae99…` on both. Use **307,363 B**.

## D4 — re-probe (not a fix item): PROVEN PROBE ARTIFACT, not a regression

- Baseline run (pre-fix build): 444 total imgs, **139 broken**, 0 requested, 0 inViewport, 5 empty-src.
- Post-fix run (this build): 444 total imgs, **35 broken**, 0 requested, 0 inViewport, 5 empty-src, 2 with `natW > 0` (already-decoded images the naive filter still counts).
- The count swings 139 → 35 between runs on the same code path — a probe-timing artifact, not a stable product state. Every "broken" entry is a never-requested below-fold portal image (`agmt-b*.jpg`, `agmt-top.jpg`, `agmt-unfold-*.jpg`, `loading: lazy`, `royal-unfolding-20261115&cb=…` variants) or one of the 5 src-less placeholder imgs. End-phone images complete in both runs (`naya-emblem-cut.png` naturalWidth 1800, `agmt-b06.png` 1254). **No product fix needed or made.**

## No-regression guards (all re-proven on the new build)

- Real N byte-verbatim (marble URI identical to vault — see above).
- No leak: family CSS header inside a `<style>` block (build assert, PASS).
- Mic rule: 13 mic audits in the 390 run; mics only on free-text fields.
- End-to-end walk ×1 this round (cert Nº 000947) + the 1440 seeded end re-verify (cert Nº 000946).
- End-grid orbs beside labels, no wraps (`endgrid_orb`, `endgrid_wrap` PASS).
- "See my world" → staged Hub R23; answers reaching Hub (country Canada, age 25–34, gender Male, faith, ethnicity, language in the Hub URL).
- Resume values retained (see D2).
- Transient 503s healed by FIX2 retry.

## What remains (numbered)

1. **Branch filing not done this round.** The staged worker carries the FIX6 build; the build inputs + report + evidence are not yet filed to `walkthrough-official-20261127`. (Time: the round ran past its hour on the build + two probe passes + 1440 pass.) Filing pattern: adapt `fix4-walkthrough/evidence/commit-fix4.py` (gh-app-api blobs; portal.html / worker-consolidated.js at 47MB are NOT filed — the blobs API 422s them — only build inputs + report + evidence). Do not claim it filed until the commit lands.
2. **Independent checker re-probe required** (fresh eyes on D1/D2/D4, at both viewports).
3. **Captain's eye walk on a real phone required** (his eye is the final gate; a 390×844 Chromium viewport is not his phone).
4. **NOT live-ready.** Staged only. Nothing goes live without Shawn's tap.

## Out of scope, noted not fixed

- Hub-side console noise seen during the 390 run (`appendChild … Unexpected token '?'`, proof-host `feed-live.json` / `naya-search.js` 400s, Supabase `ERR_ABORTED` on the VM's proxy path) — pre-existing Hub/proof-host behaviour, outside the walkthrough's lane; the walk completed and the Hub landed with answers. Not a FIX6 regression; not touched.
- Test identities created/used this round, none deleted: `fix6nova` cert Nº 000946 (baseline probe), `fix6nova2` cert Nº 000947 (post-fix probe). Pre-existing identities untouched: fix5nova 000942, chk5nova 000943, chk5nova2 000944, chk5nova3 000945.

## Files

- Build inputs (edited): `~/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/phone-style3.html`, `phone-script3.html`, `engine.js`, `build-official.mjs`
- This report: `~/workspace/team-nitro/walkthrough-alignment-20261128/fix6-walkthrough/MAKER-REPORT.md`
- Evidence: `~/workspace/team-nitro/walkthrough-alignment-20261128/fix6-walkthrough/evidence/` — `build-fix6.log` (116 PASS / 0 FAIL), `build-worker-fix6.log`, `pw-fix6-walk.py`, `pw-fix6b-walk.out`, `pw-fix6nova2-log.json`, `pw-fix6nova2-*.png` (27 steps + end + resume + hub + dashboard), `pw-fix6-1440.py`, `pw-fix6-1440.out`, `pw-fix6-1440-log.json`, `pw-fix6-1440-*.png`, `pw-fix6-dom.py`, `patch-fix6.py`
