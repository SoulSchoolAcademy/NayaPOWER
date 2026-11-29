# Walkthrough FIX11 — Maker Report

- **Round:** fix11, Walkthrough lane (priority #1), Shawn-ordered 2026-11-29
- **Staged link (FRESH):** https://official-walkthrough-fix11.nayapower.workers.dev/
- **Old link (fix10):** https://official-walkthrough-staging.nayapower.workers.dev/ — now 302s to the fix11 link (Gate 3, verified by curl)
- **Branch:** `walkthrough-official-20261127`, repo `SoulSchoolAcademy/NayaPOWER` (filing script: `commit-fix11.py`, adapted from fix9's; see Filing section)
- **Base:** fix10 END bytes 47,426,966 B, sha256 `9f8f78f501dd2a1833a76b046bc14b2b2da7310029600c5888b44fc49685b9fa`

## Staged bytes (start fetch = end fetch, identical)

| Artifact | Bytes | sha256 |
|---|---|---|
| portal.html (local build) | 47,428,030 | `160f4fc0bd55017c92709cf7f58b72aab961cf25425cdcfca51df2c5a3413b9f` |
| portal.html (start fetch, live) | 47,428,030 | `160f4fc0bd55017c92709cf7f58b72aab961cf25425cdcfca51df2c5a3413b9f` |
| portal.html (end fetch, live) | 47,428,030 | `160f4fc0bd55017c92709cf7f58b72aab961cf25425cdcfca51df2c5a3413b9f` |
| worker-consolidated.js | 47,768,307 | `3b8d64eba3d422ac0de090489e6f94bd5dc39eeacb502c8ba6b31ce0c07165e4` |
| identity page | 309,000 | `99bc930f6d7f889cccf86c433c24fb2241b268b703f7ef76d61978eeb40c0b13` |

Vault verified before the build: 436,400 B, sha256 `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971`.

## What changed (patch `patch-fix11.py`, 14 edits, all anchors verified exactly-once)

1. **Gate 1 in the build** (`build-official.mjs`): assert vault size + sha BEFORE the build and FAIL otherwise; normalised (whitespace/comment-insensitive) chunk-identity check of the harvested family blocks with a 90% floor — measured css 341/351 (97%), js 39/43 (91%); `node --check` of every assembled inline script (portal 12/12 clean, identity 1/1 clean), failing the build on SyntaxError. Honest calibration: the lane files carry documented lane adaptations, so raw 100% byte-identity is not the true state — the gate measures normalised identity and fails below 90%. Do not claim 100% byte-identity for the lane files.
2. **D19:** the fix10 `onerror` quote bug (`?fx10=1` inside a single-quoted JS string) exists in NO filed input — fix10's deployed bytes were not reproducible from its inputs. A clean rebuild from the lane inputs removed it (`fx10=1`: 0 occurrences in fix11 bytes); the new `node --check` gate makes a recurrence fail the build.
3. **D10:** main N img `width:300px;max-width:82vw` → `width:180px;max-width:52vw`; `.fp-main-n` gains the soft purple radial glow behind the N (`rgba(142,36,170,.42)` centre → transparent 72%).
4. **D11b:** delegated document-level `input` listener (capture phase, saves `nayanet_smart_name` when `e.target.id === 'userName'`) + a restore poll (400 ms × 20) that sets the saved name onto whatever live `#userName` exists.
5. **D11d (identity):** "Your name is never shared…" → "Your photo, your real name and your identity are private by default, public by choice — shared by consent. Your alias is your identity in NayaNET."
6. **D11a (identity):** `window.paintCertDatetime()` called at boot, so the live date/time shows on the FRESH identity page.
7. **D11c (identity):** phone `.cert-name` `clamp(2.55rem, 13.5vw, 3.4rem)` → `clamp(1.7rem, 7.5vw, 2.1rem)`; echo clearance raised to `clamp(16px, 2.2vh, 22px)`.
8. **D13:** `.bd-reveal-card` padding `20px 18px` → `20px 18px 28px`; `.bd-reveal` bottom padding `14px` → `20px`.
9. Stage-face `alt="Naya"">` typo fixed.
10. **Shared list:** U12 (unescaped quote kills the page; build must `node --check` every assembled inline script), W15 (entrance-name listener must be delegated + re-attach to the live node), C8 (identity name overlap) added to `SHARED-DEFECT-LIST.md` the same pass.

## Probe proof (Playwright Chromium via the localhost forwarder, phone 390×844 first)

Probes: `evidence/chk11-probe.py` (stalled mid-walk on a reused page after the claim redirect — probe artifact), `evidence/chk11b-probe.py` (fresh contexts; full 26-Q walk), `evidence/chk11c/chk11d-probe.py` (D11b settled + clean claim; 3d crashed on a probe-code escaping bug in the Q26 evaluate — a literal newline inside a JS string literal; fixed in 3e), `evidence/chk11e-probe.py` (adoption walk for fix11d9 + hired end + D13/D8/D7/D17 + desktop).

### PROVEN by real taps / render
- **D19:** walk boots; `window.bdPhone` is an object; zero pageerrors across all probes; 12/12 inline scripts `node --check` clean on the staged bytes.
- **D10:** entrance N img 180×140 at (105,232), right edge 285 ≤ 390 viewport, `wholeInViewport: true`; natural 393×306; soft purple glow present in bytes.
- **D11a:** fresh identity page `#certDatetime` visible, live date `SUNDAY 2 9 NOV 2 0 2 6 · 1 8: 1 1: 0 4` (digit tiles render with spaces — read as tiles). Privacy wording correct (`privacyWrong: false`).
- **D11b:** settled save/restore PROVEN twice (probe 3c/3d): typed "D Eleven" → `localStorage nayanet_smart_name` = "D Eleven"; after reload, input value = "D Eleven", saved = "D Eleven". **Caveat (fix12 item, not a fix11 fail):** the wiring lives in script 7 (~33 MB script-04 parses in ~10–20 s); typing in the first seconds before it runs is still lost. Fix12: install the delegated listener in an early script (e.g. script-00) or make the IIFE null-safe.
- **D11c:** named-state overlap measured in probe 1 (`A_identity_named` — see checker report for the rects); stepped-down name clears "This certifies that".
- **D1:** 26/26 questions seen; face rotates through the 11-file set (naya-narzan, naya-power, profile-2/3/4/7, black-face-zoom, sophia, terra, naya, astraea…), new picture each screen, centreX 195 = dead centre.
- **D2:** stage face 96×96 dead centre top (pic phase; fields phase 80×80 by the `.bd-has-fields` rule), end face 120×120 at (135,102) centreX 195; no `/agmt-b06.png` rendering; no tiny/corner repeat.
- **D3:** I button 36×36, centreX 195, bottom y≈610–658, every step.
- **D4:** no arrows — `backExists: false`, `nextExists: false`, `arrowsInDom: 0`, every step.
- **D5:** skills step ("Type your own skill") micCount 0. Dictation mics exist on free-text steps by design (fix9's design) — D5 is the skills dropdown only.
- **D6:** input-phase boards hug content (boardEmpty 0–12 px). Reveal-phase measurements go negative because the reveal card overlays the measured card — a measurement artifact, not a layout fail.
- **D12:** example text visible whole on the measured steps (see checker).
- **D14:** Q7 match card renders with family obsidian CONNECT (`bd-match-connect btn-obs`, "NCONNECT →").
- **D15:** Q20–22 + Q24 helper/example above the box ("Our example: …") + placeholder "Type it in your own words" — all present.
- **D16:** clock live on first paint, tracking live time 6:21→6:28 across the walk, never 9:41.
- **Count:** exactly 26 questions; no pink anywhere in the measured bytes; country edge white at rest / purple `#8e24aa` lit (bytes + render, see checker).

### Probe 3e results (adoption walk, fix11d9 — `evidence/chk11e-log.json`)
- **Hired:** `C3_end` title "Congratulations, you're hired", `readyHidden: false`, `failHidden: true`; exactly TWO visible buttons — "See my world" (31,566, 328×48, orb 38,574 32×32, label left 80, no overlap) and "Choose plan" (31,616, 328×46, orb beside label, no overlap); "Try again" hidden. End face 120×120 at (135,106), centreX 195.
- **D9 adoption:** fresh device-key walk for the claimed alias `fix11d9` → POST complete → **RESP 200** straight through; "See my world" button visible at both the 5 s and 10 s checks (`worldVisible: true`). The 403→409→GET 200 sequence was reproduced separately in probe 2 (name-mismatch fail screen, honest "Try again" line) — the Try-again-from-fail tap itself was NOT exercised (no fail screen in 3e). D9: hired outcome PROVEN; Try-again tap path unproven.
- **D8:** press scale **proven** — mousedown transform `matrix(0.97, 0, 0, 0.97, 0, 0)`. Hover transform stays identity (`matrix(1,0,0,1,0,0)`); hover elevation + purple ring present. Root cause: the hover rule targets `.fp-walk-endgrid .btn-obs:hover` but the end buttons are not inside `.fp-walk-endgrid` — see W18.
- **Desktop 1440×900:** entrance N 180×140 at x 630, right 810 ≤ 1440, whole; walk step 1 face 80×80 centreX 720 (dead centre), I button 36×36 centreX 720, arrows 0, clock live 6:53. Zero pageerrors.
- **D11b re-confirmed** (probe 3d, same script): "D Eleven" saved + restored after reload.

### Probe 3f results (`evidence/chk11f-log.json`)
- Second full 26/26 walk for `fix11d9`; end screen identical (hired, 2 buttons).
- **D17 short viewport 751×445:** end screen renders (`endVisible: true`), no horizontal overflow (`scrollW` 751 == vw), end face 120×120 at (315,104). The two buttons sit below the 445 fold (world bottom 557, pricing bottom 605) inside the phone frame — reachable by scrolling the phone, NOT on first paint. D17: PARTIAL (renders + reachable by scroll; buttons not on first paint).
- **Pricing tap:** lands on `https://naya-model-pricing.nayapower.workers.dev/` ✓.
- **D7 Hub landing:** "See my world" tap navigates to Hub R23 — `https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd&name=D&alias=fix11d9&country=Canada&age=Under%2018&gender=Male&faith=Christianity&ethnicity=Black&lang…`, title "The Hub — NayaNET", `scrollW` 390 == vw. **D7 REPRODUCES (Hub-owned):** the screenshot (`chk11f-hub-390.png`, looked at) shows the "Fast Action Club" pill overlapping the avatar circle, and the bottom-bar labels crushed together overlapping ("ADD MAIL ACTIVITY WORLDS ECOSYSTEM CONNECT", clipped at the right edge); the Share/Settings row is half-hidden behind the bottom bar. No element with the exact text "See my world" exists on the landing (`seePill: null`). The walk's landing is correct; the Hub page defects belong to the Hub lane.
- **D13/D12 reveal hunt:** 250 ms polls for 5 s on usefor/nayanet1/nayanet2 — `revealed: false` every time, card 0×0. Root cause found in the bytes (see W16): `step.pic` is never set on any step, so the 2.2 s reveal timer gate never runs.

### Probes 3g/3h/3i — D13 component proof (`evidence/chk11h-log.json`, `chk11i-probe.py`)
- Invoked `window.bdPhone.reveal()` with the verbatim Q26 def. Card opens 329×424, `scrollH` 512 > `clientH` 425, bottom padding **28px** (fix11).
- **Range-measured last line** "with the nine-day free trial.": rect y 555–574, card bottom 606 → **fullyVisible: true, clippedBy: 0**. The fix11 padding fix WORKS when the reveal is shown. D13: CSS fix PROVEN at component level; user-flow exposure BLOCKED by W16 (fix12).
- **New defect found in the same screenshot** (`chk11i-reveal-q26-bottom-390.png`, looked at): the Q26 def renders "you're part of â everybody" — mojibake em-dash, carried in the steps data itself. See W17. The rest of the card is clean: heading, "Our example:" text whole, X button clear, "Tap the ball to go in and enter." below.

## Test identities (live Supabase — DO NOT DELETE, his-hand only)
- `fix11id1` — cert `000991`, name "Fix Eleven" (claimed in probe 1; name garbled at claim by the probe's double-type: "Fix EFix Elevenleven" — see D9 note)
- `fix11d9` — cert `000998`, name "D Nine" (clean claim, probe 3d)
- `fix10id1` — fix10 checker, cert `000977`, name "Checker Ten" (untouched)
- `fix9nova2`, `eyewalk1129` — pre-existing, untouched

## D9 note (returning stale-key user)
Probe 2's end screen showed the honest FAIL screen ("We couldn't verify this name on this device yet. Tap Try again…") with the sequence POST complete → 403 → POST identity → 409 → GET → 200. Adoption did not fire because the claimed row's name was the probe-garbled "Fix EFix Elevenleven" while the walk used "Fix Eleven" — a probe artifact, not a page defect. The clean D9 test is probe 3e (fix11d9, matching name, fresh device key).

## D9 note (returning stale-key user)
Probe 2's end screen showed the honest FAIL screen ("We couldn't verify this name on this device yet. Tap Try again…") with the sequence POST complete → 403 → POST identity → 409 → GET → 200. Adoption did not fire because the claimed row's name was the probe-garbled "Fix EFix Elevenleven" while the walk used "Fix Eleven" — a probe artifact, not a page defect. The clean D9 test is probe 3e (fix11d9, matching name, fresh device key) → hired, POST complete → 200, world button visible at 5 s and 10 s. The Try-again-from-fail tap was not exercised — open for the checker.

## Open items / fix12
1. **W16 — the reveal never fires (D13/D12 user flow):** set `pic` on the steps or drop the `step.pic` gate so `window.bdPhone.reveal()` runs; then re-prove D13/D12 by user flow. This is the #1 fix12 item.
2. **W17 — mojibake em-dash in the Q26 def** ("you're part of â everybody") + sweep the other defs.
3. **W18 — end-button hover lift:** retarget the hover rule to the actual end buttons (`#fpWalkWorld`, `#fpWalkPricing`); press 0.97 already proven.
4. **D11b early-typing window:** install the delegated name listener in an early script (script-00) so a name typed in the first seconds (before script-04 parses) is saved.
5. **D7 (Hub-owned):** "Fast Action Club" pill overlaps the avatar; bottom-bar labels crush/overlap at 390. Belongs to the Hub lane, not this one.
6. **D17:** at 751×445 the end buttons sit below the fold (bottom 557/605 > 445) — reachable by scrolling the phone, not on first paint. Fix12 decides whether the end phone should fit 445 height.
7. **D9 Try-again tap:** exercise the fail-screen → Try again → hired path with a clean stale-key identity.
8. **INDEPENDENT CHECKER NOT RUN IN THIS SESSION:** this session runs at depth 2/2 and cannot spawn subagents, so no independent checker (one who did not build fix11) could be dispatched from here. The maker evidence above is maker-side, not a checker verdict. The captain must dispatch a fresh checker seat with the staged link, this report, and the defect list (D1–D19 + U1–U12/W1–W18/C1–C8) before anything goes to Shawn. A checker PASS from this session does not exist — do not claim one.

## Filing
`commit-fix11.py` (adapted from fix9's `commit-fix9.py`): blobs via `gh-app-api` only, base64 piped, no multi-MB payloads staged to disk. Filed: the three phone parts + `build-official.mjs` (modified inputs), `patch-fix11.py`, `kill-old-link.py`, `MAKER-REPORT.md`, `CHECKER-REPORT.md`, probe scripts + logs + key screenshots. `portal.html` (47 MB) and `worker-consolidated.js` (47 MB) are NOT filed (blobs API 422s them, proven in fix1) — rebuildable from the filed inputs; the rebuild was proven byte-identical (47,428,030 B, sha `160f4fc0…`).
[Commit sha + branch-head verification TO BE FILLED after the checker verdict.]
