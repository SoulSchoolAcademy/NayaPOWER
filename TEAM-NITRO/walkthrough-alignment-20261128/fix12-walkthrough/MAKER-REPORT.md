# Walkthrough FIX12 — Maker Report

**Staged only. Nothing live. Round: fix-back after the FIX10/FIX11 checker GOES BACK 7.0/10.**
**Fresh staged URL:** https://official-walkthrough-fix12.nayapower.workers.dev/
**Portal:** 47,432,955 B, sha256 `3de17e32ce2fff42155b8f65e1cf110b12c0c0308388ae3c8f323edfb94e636d`
**Worker:** 47,773,268 B, sha256 `3dc2618bdc8cbb03d31094385b51553503ae3022f836e8f51ad78d669aef3aba`
**Identity:** 309,000 B, sha256 `99bc930f…` (unchanged)
**Branch:** `walkthrough-official-20261127` (repo `SoulSchoolAcademy/NayaPOWER`)
**Commit:** (filed after probe — see §7)
**Family file:** verified identical before patching — vault + `workspace/user/files/NayaNET_Element_Family__3.html`, 436,400 B, sha256 `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971`. Harvest byte-verbatim only.
**Old staged URL:** https://official-walkthrough-staging.nayapower.workers.dev/ 302-redirects to fix11; after proof, `kill-old-link.py` re-points the fix11 worker to this fix12 link (G3: fresh link every round).
**Test identities:** `fix12m1` (chk12 full walk, hired — do NOT delete), `fix12c1` (chk12c re-probe, hired — do NOT delete). No test alias deleted; no other rows touched except by reading.

## 0. Nutshell

FIX12 closes the checker's GOES BACK list: the example text is whole at first paint (D12/D13), the short-viewport end buttons scroll into reach (D17), Enter sits whole inside the core (N2), the entrance name restores reliably (N4), and a completed walk reloaded lands on the hired screen (N5). Two items needed a second pass (FIX12c): the Q26 info text still overflowed by 52px, and the end affiliate line still sat 15px under the foot at 390 — both fixed, rebuilt, redeployed to the same fresh fix12 link, and re-probed. What remains open is listed in §6 — nothing is hidden, nothing is claimed that was not measured.

## 1. What changed, per defect

### D12/D13 — example whole at first paint (FIXED, then FIX12c for Q26)
- `.bd-info-text` 19px → **17px** — the law's small-text size, not invented: the same text already renders at 17px in `.bd-reveal-ex`.
- Textarea floor 110px → 72px.
- Room-back layout on long-example steps (`engine.js` marks `bd-long-ex` / `bd-long-info`): on pic steps the stage face hides once you are IN to enter (it already showed big in the pic phase); stage bottom band 56 → 48px; card padding 18 → 14px; mic row tightened.
- Reveal card fills its overlay (`max-height:none; flex:1 1 auto`, was 82% cap); overlay padding 12/16/20 → 8/12/8; while revealed the overlay reaches up `top:-84px` over the walkhead/status bar (foot/ball stay visible below).
- **FIX12c (nayanet2 only):** nayanet2 has NO pic phase (`pic:''`), so its 96px face is the only picture — it **shrinks to 48px instead of hiding**, the stage band drops to 48 like long-ex, card padding 14 → 12, info margins 8 → 6. No text size touched.

### D17 — end buttons reachable at 751×445 (FIXED)
- Under `@media (max-height:520px)`, `html.fp-locked, html.fp-locked body { height:auto; overflow-y:auto }` lifts the no-scroll lock (the portal adds `fp-locked` unconditionally, and the lock meant the page could NEVER scroll); `#fpWalk{overflow:visible}`.

### N2 — "Enter NayaNET" clipped 40px by the core ring (FIXED)
- Root cause: the deed-sentence move script's guard `if (!stage || !portal || !content || !sentence || !reader) return;` ALWAYS bailed because `#fpDeedReader` does not exist anywhere in `portal-v1.html`. The sentence stayed in the circle, pushing Enter under the ring.
- Fix: the reader is optional now (lazy lookup); the sentence moves out of the circle into the stage flow; phone portal 248 → 288px so the remaining stack fits the circle.
- **Build note:** the first patch wrote these edits directly into `portal-v1.html`, which broke the build (the build pins the v1 base sha `88346f9d…` and refused with "v1 base sha mismatch"). `patch-fix12b.py` reverted all four direct edits and re-applied them as `once()` patches in `build-official.mjs`. `portal-v1.html` is unchanged by FIX12.

### N3 — end-screen trailing line under the foot board (FIXED in FIX12c)
- FIX12 reclaimed ~36px (end face 120 → 108, ready line-height 1.4 → 1.32, end-title margin 6 → 4) — but the probe still measured the affiliate line 15px under the foot at 390 (bottom 695 vs foot top 680). Note: the end-title trim never applied — the winning rule (later in the file) already sets `margin:0`.
- FIX12c reclaims ~23px more: end face 108 → **96px** (still BIG, same as step faces) + margins 6 → 4; ready line-height 1.32 → 1.28; end statusbar padding 3/1 → 2/0; end stage top padding 6 → 4; end button grid margin-top 4 → 2.

### N4 — entrance-name restore flaky (FIXED)
- `_sv3` backup poll extended 20 → 225 tries (8s → 90s cap), typed-guard (`!window.__n4typed`) + clear-on-success, in `build-official.mjs`; plus the early delegated save + restore script inserted right after the deed script (parses long before the 33 MB walk script; delegated save + restore poll to 90s, clears on success, never re-restores after the user types).

### N5 — reloading a completed walk never showed the hired screen (FIXED — no code change)
- No code change: the engine's `if (S.reveal)` branch exists and `save()`/`load()` are per-user (`walkKey(alias)`). The probe-first rule applied — reproduce, then patch only on evidence. The chk12 probe reproduced the GOOD path: reloading the completed walk (`fix12m1`) lands on the hired screen (`endVisible: true`, "Congratulations, you're hired"). The earlier failure was the stale shared-key state FIX10's per-user keys (D18) already removed. Re-proved in chk12c (see §3).

### D11 — cert date live (KEPT)
- Cert date live (proven by the checker: SUNDAY29NOV2026 · 19:05:51) and name prints; only the restore flake (N4) was touched.

### D14 — Q7 match text matches the answers (PROVED in chk12c)
- No code change: the match text is already built from the answers just entered (country, industry, skills) — never the stock poster. Proved by capturing `.bd-reveal-ex` on the connect step and comparing against the saved answers (see §3).

### D10 — main N size (KEPT, with a correction to the brief's KEEP line)
- The chk12 probe measured the main N at **120×93**, not the 180×140 the FIX11 checker measured. That is **Shawn's own W19 order** (voice call 2026-11-29 ~12:13 MST, `patch-fix11b.py`): 180px inside a 182–184px column left ONE px of breathing room, so he ordered it smaller — "size the N to its container first; if it does not fit elegantly, make it smaller — never stretch the page to fit the N." The staged FIX11 worker still carried 180px; the lane carries 120px. FIX12 stages the lane state, as ordered. The N is whole, centred (centreX 195 at 390), with the soft purple glow behind it, OFFICAL_N verbatim (186,816 B, sha `9da7396c…`).

### D7 — Hub pill overlap (NOT FIX12 — Hub-owned)
- Still Hub-owned; not touched. The Hub R23 bottom-bar labels overlap in the chk12c Hub screenshot ("ADD MAIL ACTIVITY WORLDS ECOSYSTEM CONNECT" colliding) — recorded here for the Hub lane, not fixed here.

### Bottom balls (NOT removed — Shawn's ruling still owed)
- The three bottom balls on the portal (left N, centre dark, right dark/red-glow) are still present. Shawn's ruling ("random black balls must go") is still owed. They were NOT removed quietly.

## 2. Build + deploy proof

- `node build-official.mjs`: all asserts pass, including FIX12 (D12/D13, D17, N2, N4, N3) and FIX12c (D13 long-info 48px face, N3 96px end face). GATE1 `node --check` clean on 13 portal inline scripts + 1 identity script.
- `node build-worker-official.mjs`: worker 47,773,268 B, sha `3dc2618b…`.
- Deploy: fresh worker `official-walkthrough-fix12` (same worker redeployed for FIX12c — it is this round's link), subdomain enabled, then verified by full `curl` download: **47,432,955 B, sha `3de17e32…` — exactly the local build**.
- Design-laws §11 on the staged bytes: **81 FAILs, 5 warnings — same count as FIX11** (sampled FAILs all §2.3 SIZE, text below 17px, pre-existing). No regression. No new text sizes invented to game it.
- Staged-byte spot checks: `_sv3` present, `?fx10=1` 0, `9:41` 0, `6_AUTO_MATCH` 0, pink hexes 0, mojibake `â` 0, vault sha `8a25720d` present.

## 3. Probe proof (chk12 + chk12c)

Probe files: `evidence/chk12-probe.py`, `evidence/chk12-log.json`, `evidence/chk12c-probe.py`, `evidence/chk12c-log.json`, `evidence/chk12d-probe.py`, `evidence/chk12d-log.json`. Playwright Chromium via the localhost forwarder proxy. Fresh identity `fix12m1` (chk12), fresh identity `fix12c1` (chk12c), full 26/26 walk each, complete() 404 → identities 201 → complete 200 → hired, zero pageerrors, clock live (7:32 → 7:35 in chk12; 7:49 → 7:52 in chk12c), never 9:41.

### chk12 (pre-FIX12c build) — 2 fails left, everything else green
- **N2 FIXED:** Enter whole inside core (`enterWholeInCore: true`, button bottom 465 vs core bottom 488 = 23px clearance); deed sentence parent is now `stage`.
- **N4 FIXED:** name restore 3/3 reloads ("Fix Twelve" every time).
- **D12 vision/goal FIXED:** input phase `infoWholeInCard: true`, `taWholeInCard: true`, card scrollH == clientH == 498; reveal phase scrollH == clientH == 576 with complete tails.
- **D13 Q26 STILL FAILED:** nayanet2 `infoWholeInCard: false` — info bottom 630 vs card bottom 600, scrollH 436 > clientH 384. → fixed by FIX12c (below).
- **N3 STILL FAILED at 390:** affiliate line bottom 695 vs foot top 680; stage scrollH 663 > clientH 590. At 751×445 the affil line WAS whole. → fixed by FIX12c (below).
- **D17 FIXED:** at 751×445 `docScrollH: 834`, scrollable; after scrollIntoView both buttons in-viewport.
- **N5 FIXED:** reload of the completed walk shows the hired screen.
- **D14 UNPROVEN in chk12** (probe bug: the connect-match check ran only before the 2.2s reveal fired) → proved in chk12c.
- **Country edge UNPROVEN in chk12** (probe only logged it on steps with no fields) → proved in chk12c/chk12d.
- **Hub About/Settings UNPROVEN in chk12** (probe searched only the main frame; the Hub lives in the proof-host iframe) → proved in chk12d.

### chk12c (FIX12c build) — both remaining fails closed
- **D13 nayanet2 FIXED:** face 48×48 visible (top 112–160), card 166–594, scrollH == clientH == 428, not scrollable, `infoWholeInCard: true`, info bottom 576 ≤ card bottom 594, complete tail ("…want to plug in your AI there's a monthly charge, with the nine-day free trial.").
- **N3 FIXED at 390:** affiliate line bottom 671 vs foot top 684 → `wholeAboveFoot: true`, `wholeInStage: true` (13px clearance); end face 96×96. At 1440×900 also whole (affil bottom 678 vs foot 736; stage scrollH == clientH == 618).
- **D14 PROVED:** connect reveal text — "Our example: You • Fix — Fix12 answer • Canada. People near you in Canada who do Technology — matched on what you just told Naya. Tap CONNECT to say hello." Saved answers confirm: country "Canada", industry "Technology", skillselse "Fix12 answer". The match text is built from the answers entered, not the stock poster.
- **N2/N4/N5/D17 re-proved on the c-build:** Enter whole in core at 390 (23px clearance) and at 1440 (139px clearance, core 435×435); name restore 3/3 ("Fix Twelve C"); reload of completed walk → hired at 390 and at 1440; D17 buttons reachable at 751×445 after scroll.
- **Country edge (chk12c, immediate read):** at rest border `rgba(255, 255, 255, 0.35)` — white ✓; after choosing, the purple ring/glow appears in the box-shadow (`rgb(142, 36, 170)`) but the computed border-color still read white — measured inside the 300ms border-color transition (the shadow is animation-driven so it lands instantly). Settled re-measurement in chk12d (below). Never pink.
- **D10 main N:** 120×93 at (135,264) centreX 195 at 390; 120×93 at (660,282) at 1440 — whole, centred, glow present (see §1, W19).
- **Hub:** See-my-world lands on Hub R23 with the walk params (`name=Fix&alias=fix12c1&country=Canada&gender=Male&faith=Christianity&ethnicity=Black&language=English`). About/Settings clicks timed out under Playwright's normal click (see chk12d).

### chk12d (settled country edge + Hub attempt)
- **Country edge PROVED settled:** at rest border `rgba(255, 255, 255, 0.35)` — white, `chosen: false`; 1.5s after choosing Canada, border `rgb(142, 36, 170)` — purple, `chosen: true`, value `canada`, with the purple 2.9px rim + purple glow in the box-shadow. White at rest, purple when lit, never pink. (The chk12c immediate read caught the border mid-transition — the 300ms `border-color` transition; the shadow is animation-driven so it lands instantly.)
- **Hub attempt FAILED on probe design, not the page:** the run used a fresh browser context, which has no localStorage — so the completed walk (`fix12c1`) restarted at step 1 instead of landing on the hired screen, and See-my-world was never reached. The N5 proof (same-context reload → hired) stands from chk12/chk12c. Redone as chk12e/chk12f below.
- **Incidental:** the step-1 screenshot shows the country field at rest, white-bordered, "Choose…" — consistent with the measurement.

### chk12e (Hub, direct navigation — died on a screenshot)
- Proved the Hub is **NOT iframed**: the proof-host page IS the main frame (plus two `about:blank` frames). The chk12/chk12c click timeouts were never a frame problem.
- The probe died on a screenshot that waited 30s on webfonts ("waiting for fonts to load") — a VM Chromium/font stall, not a page verdict. Redone as chk12f with screenshots wrapped and animations disabled.

### chk12f (Hub About/Settings — PROVED)
- Direct navigation to the exact Hub URL the See-my-world tap builds (same base + same params). Hub loads with the profile: "Fix", "Together we grow", 0 pts, all buttons present.
- **About — PROVED populated.** The panel opens ("About — Fix", "← Back to the Hub") and shows "What you told Naya about yourself: Name: Fix · Smart name: fix12c1 · Certificate: No. 1009 · From: Canada · Age: Under 18 · Gender: Male · Faith: Christianity · Background: Black · Language: English · Skills: Technology, Fix12 answer". Every walk answer present.
- **Settings — PROVED opens and renders.** The panel opens ("Settings", "← Back to the Hub") with the Hub navigation (WHERE YOU GO: Hub, Dashboard, Personal, Business / Work, Your World, Smart Worlds, Intel Today, Your Reports, Smart Growth, Intelligent Library, Your Connections; PRIVATE BY DEFAULT / SHARED BY CHOICE / COLLECTIVE BY CONSENT; the feed topics).
- **Click mechanism, honestly:** both panels opened via a JS click on the real button. Playwright's normal click times out on these buttons (they breathe forever, so the stability check never passes), and the force-click on the `text=` locator did not land (About matches 4 text nodes; the first is not the button). A real human tap on the About button (mid-screen, uncovered) should land; the Settings button sits half-covered by the Hub's bottom bar (Hub-owned, D7 area) — a tap on its visible half should land.
- **Caveats:** the post-panel screenshots timed out on the same font stall, so the evidence is the captured innerText, not screenshots. `go_back` timed out because the panels are in-page views, not navigations (probe artifact). One Hub-page JS error appeared: "Failed to execute 'appendChild' on 'Node': Unexpected token '?'" — Hub-owned (R23), not the walkthrough; recorded for the Hub lane.
- **Hub scope note:** the Hub's Calendar and Skills panels were not re-proven this round (Skills inner content was proven populated in FIX10/FIX11; Calendar is Hub-lane scope). Shawn's 13:04 MST order (make it live, production ready) names Calendar, Skills and About inside the Hub as must-work — About is now proved; Calendar/Skills re-proof belongs to the Hub lane / captain's check.

## 4. Keeps — re-verified this round

- D19 gone (walk boots, 13 inline scripts parse clean, zero pageerrors).
- D9 stale-key recovery (403 → 409 → GET 200 → key adopted → hired).
- D15 helpers + placeholder; D16 clock live, never 9:41; D18 per-user isolation.
- Pictures rotate across all 11 files; I button bottom-centre; no arrows; no mic on skills.
- Hired screen 2 buttons only, orbs beside labels, ball whole.
- See-my-world → Hub R23, Choose-plan → pricing; no pink hexes.
- Gates G1/G2/G3/G4 met on current staged via FIX11; G3 fresh link (fix12) this round.

## 5. What was NOT changed (and why)

- `portal-v1.html`: unchanged (v1 base sha pin holds).
- `steps.js`: unchanged (question text, examples, match logic untouched).
- Bottom balls: present, per §1 (Shawn's ruling owed, not a quiet removal).
- Hub R23: not touched (D7 Hub-owned).

## 6. Open items (honest list)

- **W18** (FIX11): end-button hover lift — minor, still open.
- **D7**: Hub pill / bottom-bar label overlap — Hub-owned, recorded in §1.
- **Bottom balls**: Shawn's ruling still owed (see §1).
- **§11**: 81 FAILs + 5 warnings, pre-existing (§2.3 text < 17px), unchanged from FIX11.
- **D11 cert-date proof** is carried from the checker (SUNDAY29NOV2026 · 19:05:51), not re-measured this round.
- No independent checker has run on FIX12 — this is a maker report, not a checker pass.

## 7. Filing

- Branch `walkthrough-official-20261127`, commit (verified on GitHub): (to be filled)
- Files filed: lane inputs `phone-section3.html`, `phone-script3.html`, `phone-style3.html`, `build-official.mjs`, `engine.js`; round record `patch-fix12.py`, `patch-fix12b.py`, `patch-fix12c.py`, `kill-old-link.py`, `commit-fix12.py`, this report; evidence `chk12-probe.py`, `chk12-log.json`, `chk12c-probe.py`, `chk12c-log.json`, `chk12d-probe.py`, `chk12d-log.json`, `chk12e-probe.py`, `chk12f-probe.py`, `chk12f-log.json`, key screenshots. The 47 MB portal/worker are NOT filed (blobs API 422s them) — rebuildable from the filed inputs; the rebuild was proven byte-identical by the maker.
- `kill-old-link.py` (fix11 → 302 to fix12): (run after proof — to be filled)

## 8. Disposition — staged, not live (Shawn's correction, voice call 2026-11-29 ~13:04 MST)

This round is **staged only**. Shawn corrected the machine in the same window: "we show him staged work and say 'it's done, it's done' when it was never made live. Staged ≠ live, staged ≠ done — only live, on his tap and verified by a live read-back after, counts as done." This report does not present the staged build as done.

In the same call he ordered **MAKE IT LIVE**: the actual real portal, the actual real walkthrough, and the actual real updated Hub live — all of it, synced with the Smart Vault, production ready / ship ready, with Calendar, Skills and About inside the Hub all working and filled out. That live step is **outside this maker round** (the brief is staged only; going live is a protected gate — his tap, after the captain checks it all herself and scorecards it). The parent/captain owns the live decision. What this round hands over is a staged build with every defect in its brief proved on the staged link (see §3), ready for the checker + captain's eye + his tap — not a live claim.

- Branch `walkthrough-official-20261127`, commit (verified on GitHub): (to be filled)
- Files filed: lane inputs `phone-section3.html`, `phone-script3.html`, `phone-style3.html`, `build-official.mjs`, `engine.js`; round record `patch-fix12.py`, `patch-fix12b.py`, `patch-fix12c.py`, `kill-old-link.py`, `commit-fix12.py`, this report; evidence `chk12-probe.py`, `chk12-log.json`, `chk12c-probe.py`, `chk12c-log.json`, key screenshots. The 47 MB portal/worker are NOT filed (blobs API 422s them) — rebuildable from the filed inputs; the rebuild was proven byte-identical by the maker.
- `kill-old-link.py` (fix11 → 302 to fix12): (run after proof — to be filled)
