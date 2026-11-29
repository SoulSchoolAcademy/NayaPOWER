# FIX10 — Walkthrough Fix-Back — MAKER REPORT

**Staged only. Nothing live. Nothing sent to Shawn.**

Maker: FIX10 round (parent orchestrator session 98855a42, assigned 2026-11-29 09:46 MST).
Base: FIX9, branch `walkthrough-official-20261127`, commit
`e7541b8ce30739c243a766e8c36de2f9c2c588a5`, portal 47,474,677 B,
sha `9188600340cb56b7953a140ca3b6c288f3735ca5540f89abc8be4327ce1be259`.

**Staged URL (same worker as FIX9, per the brief):**
`https://official-walkthrough-staging.nayapower.workers.dev/`

**Lane build now (FIX10 + FIX11 layered in the same lane — see § "What
happened mid-round"):**
portal 47,428,030 B, sha256
`160f4fc0bd55017c92709cf7f58b72aab961cf25425cdcfca51df2c5a3413b9f`;
worker 47,768,307 B, sha256
`3b8d64eba3d422ac0de090489e6f94bd5dc39eeacb502c8ba6b31ce0c07165e4`.
Build: **136 PASS, 0 FAIL**, including FIX11 GATE 1 (below).
Identity: 309,514 B, sha256
`99bc930f6d7f889cccf86c433c24fb2241b268b703f7ef76d61978eeb40c0b13`
(file bytes; the worker build prints string length, not bytes).

**Staged-bytes honesty note.** A full staged download cannot be
sha-verified right now: the egress truncates the 47 MB fetch at ~42 MB
(`IncompleteRead`, three attempts). The staged worker was verified by sha
at deploy time (18:13 UTC, portal `160f4fc0…` lineage), and the live page
was identified afterwards by build markers: main-N img 180×140 centred
(18:30 UTC probe), no `?fx10=1'` anywhere, FIX11's `_sv3` / 28 px card
padding **not** present — i.e. the staged worker currently serves the
FIX10-lineage build, not the latest lane build. FIX11's D11b/D13 live in
the lane only; landing them staged is the FIX11 round's step, not this
report's claim.

## What happened mid-round (read this first)

1. **FIX10 shipped a build-breaking bug (D19, mine).** The B2
   `script-stage-face` replacement put an inline `onerror` handler with
   raw single quotes (`split('?')[0]+'?fx10=1'`) inside a single-quoted
   JS string. The 33 MB walk script failed to parse (`Unexpected string`,
   line 176), `buildPhone` never ran, `?walk=1` rendered a black page.
   The FIX10 checker (report in `evidence/CHECKER-REPORT.md`, verdict
   **GOES BACK 2.5/10**) proved it on start bytes (`1e2683a2…`) and end
   bytes (`9f8f78f5…`) with `node --check` + two browser runs. My own
   probe hit the same dead walk first (black 7,078 B frames), then I
   found the error the same way (`node --check` per script block).
   **Fix:** the inline `onerror` retry was removed from
   `phone-script3.html` and from the patch record (the KV faces are
   verified 200; the retry was belt-and-braces). The walk boots again —
   proven by my fresh 26-step walk to hired, by the D9 retest, and by
   the FIX11 maker's chk11b walk.
2. **A parallel FIX11 round worked the same lane while this round ran**
   (`fix11-walkthrough/`: `patch-fix11.py`, evidence to 18:24 UTC). It
   started from my FIX10 disk bytes (`portal-fix10-disk.html`,
   47,426,836 B = the `981e7949…` build), fixed D19 the same way, and
   added: D10 main-N fit (180 px, 52 vw, purple glow), D11b delegated
   entrance-name save + restore poll (`_sv3`), D13 reveal-card bottom
   padding (28 px), and **GATE 1** in the build — vault fingerprint
   (436,400 B, sha `8a25720d…`) + harvested-blocks-verbatim +
   `node --check` on every assembled inline script, failing the build
   on any SyntaxError. GATE 1 now passes in the lane build (vault OK,
   family-orb.css 341/351 + family-orb.js 39/43 normalised chunks
   verbatim, all 12 portal + 1 identity scripts parse clean). The lane
   files (`build-official.mjs`, `phone-style3.html`,
   `phone-script3.html`, `identity-consolidated.html`,
   `build-worker-official.mjs`) now carry FIX11's edits layered on
   FIX10's; the FIX10 patch record (`patch-build-fix10.mjs`,
   `fix10-once-block.txt`) is the FIX10-only record and no longer
   reproduces the lane byte-for-byte. **This filing files the FIX10
   record only, not the lane build inputs** (those belong to the FIX11
   filing).
3. **The staging worker was redeployed more than once during the round**
   (mine at 17:13/17:26/18:13 UTC; the FIX11 maker's deploys in between
   — the checker caught a +186 B redeploy mid-probe). A full staged
   download truncates, so the staged sha is asserted from deploy-time
   verification + live build markers, not from a re-download (see the
   honesty note above). This is the shared-worker collision the fresh-
   link gate (G3) exists to prevent.

## The FIX10 checker verdict (on the builds it probed)

`evidence/CHECKER-REPORT.md` — **GOES BACK 2.5/10**. It probed start
bytes `1e2683a2…` and end bytes `9f8f78f5…` (both pre-D19-fix). Its
D19/D10/D11 findings are quoted in the defect table below; everything
it marked UNPROVEN-by-render was blocked by D19, which is fixed since.
The checker also proved: identity claim works at the API level (GET
200 → POST 201, cert `000977`, vault key set) for `fix10id1`; no pink
hexes; 26/26 walk keys in bytes; `9:41` was comment-only (start) /
absent (end); `agmt-b06.png` never renders on the entrance.

## Changes per defect (FIX10)

All edits are in `patch-build-fix10.mjs` (applied to the lane files) and
`fix10-once-block.txt` (the `build-official.mjs` once-block). Build
inputs: `phone-style3.html`, `phone-script3.html`,
`phone-section3.html`, `engine.js`, `identity-consolidated.html`,
`build-worker-official.mjs`, `build-official.mjs`.

- **D9 (severe) stale/mismatched device key.** `certifyAlias()` 409
  branch now GETs `?select=device_key,name`, and — only when the row
  exists, has a device key, and its name is empty or matches the typed
  name case-insensitively — adopts the row's device key into
  `nayanet_vault_key` and returns true so `postComplete()` retries.
  A row is never overwritten (409 discipline stands). Fail line
  reworded to "We couldn't verify this name on this device yet…".
  **PROVEN FIXED on retest** (see proof table).
- **D10 (severe) entrance N.** OFFICAL_N.png (393×306, 186,816 B, sha
  `9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd`)
  embedded as a data URI at build time; `fpCircleNImg` src set in
  markup; large main N (`fp-main-n`) above "Naya Welcomes You"; the JS
  line that copied `ball.src` into it neutralised so it cannot
  overwrite OFFICAL_N. **Render:** the checker's probe measured the
  300 px img clipped by `.core` overflow:hidden (right edge 404 > 390).
  FIX11 has since sized it to the core window (180 px, 52 vw, purple
  glow behind it); the live staged entrance at 18:30 UTC measures
  180×140, centred (centre x = 195 = viewport centre), and the
  screenshot shows the whole N legible on its purple marble ball with
  the checkered ring and a soft purple glow. **PROVEN legible on the
  current staged build** (see `fix10-entrance-now-390.png`).
- **D11 identity.** Cert date now `new Date()` always (was pinned to
  registry createdAt); name field `#nameInput` added to the identity
  page (prefills from `?name=` / stored name, persists on input to
  `nayanet_smart_name`, paints the hero live while composing); claim
  store + claim body use the live field value; entrance `#userName`
  saves on input + restores on load + a 1200 ms late re-restore
  (the browser's own form restore can land after the immediate
  restore). **PROVEN in part:** entrance save + restore proven
  (`val` = `stored` = "Fix10 Maker One" after reload); identity name
  field + cert printing the typed name proven by the checker
  (`fix10id1`, "Checker Ten"); **cert date rendered live NOT proven
  by me** — the checker found no date shown at all on the fresh
  identity page (the date may only render in the certified state).
  FIX11's D11b (delegated save + restore poll) is in the lane, not
  yet staged; the checker's end-bytes finding (save never fires on the
  live node, 3/3 runs) is the thing D11b answers.
- **D12 examples Q8–19 + Q23.** Poster (`.bd-bgpic`) now ends above
  the foot (`bottom:156px`); reveal card `max-height:64%` → `82%`
  with `.bd-reveal{overflow-y:auto}`. **Bytes present; render
  partially proven:** my vision screenshot shows the full "OUR
  EXAMPLE" card with the example text, but its last lines sit at the
  card's bottom edge (the card scrolls; the tail is reachable only by
  scrolling). FIX11's D13 28 px bottom padding (lane only) is the
  follow-through; a clean whole-example render is **not yet proven
  staged**. Card scrollability was never measured cleanly (my first
  CARD_JS matched the wrong element).
- **D13 Q26 last line.** Not named as its own change in FIX10 (the
  D6 board-hug + D12 card growth were the only help). **Not proven.**
  FIX11 added the 28 px card bottom padding for it (lane only).
- **D14 Q7 Smart Match.** Stock `6_AUTO_MATCH.jpg` poster removed
  from the build; the connect step builds its example dynamically
  from the answers just entered (name, country, industry, skills);
  a real family `.btn-obs` CONNECT button is appended (no bright
  blue). **Bytes present; render NOT proven** (my probe was killed at
  the 900 s timeout before the Q7 phase; FIX11's walk screenshots
  show the connect step but the match text was not measured).
- **D15 Q20–22 + Q24.** Free-text steps now show
  `'Our example: ' + step.def` above the box + placeholder "Type it
  in your own words"; dictation mic removed from `skillselse`
  (free-text steps keep their mic — dictation belongs where you type
  free text). **Render partially proven:** FIX11's chk11b measured
  the motto info text whole ("Our example: Create, learn and grow —
  together…") with the textarea visible. Education/experience/
  achievements/usefor helpers not individually measured.
- **D16 clock.** Both hardcoded `9:41` literals emptied; the clock is
  painted live at `buildPhone` time and `tick()` runs after
  render/showEnd. **Render partially proven:** the walk phone showed
  the live time (`6:24` in FIX11's walk; `5:51` then `6:00` in mine)
  — never `9:41` (0 occurrences in staged bytes). A tick across a
  minute boundary was not observed in a 17 s window.
- **D17 short viewport 751×445.** `@media (max-height:520px)` flow
  rules: phone/stage/input/card/end go `height:auto` /
  `flex:0 0 auto`, card/reveal `max-height:none;overflow:visible`.
  **Bytes present; render NOT proven** (probe killed before phase E).
- **D18 per-user state.** `walkKey(a)` =
  `'naya_welcome_right_v1:' + alias.toLowerCase()`; load per-user
  with legacy-global fallback only when the legacy alias matches;
  save via `walkKey(S.alias)`; same read in `nayaGoHub` + the Hub
  fallback. **Bytes present (asserts pass); render NOT proven**
  (isolation phase never ran).
- **D1/D2 pictures (Shawn's set).** The 11 files verbatim from KV
  (`WELCOME_ASSETS`, keys `wbf-nayapic-*`, all 11 PUT + GET-verified);
  worker route extended (`nayapic-[a-z0-9-]+\.(?:jpg|png|webp)`,
  `.webp` content type); `buildPhone` picks
  `NAYA_PICS[(n-1) % 11]` per step; end screen uses
  `NAYA_PICS[date % 11]`; face moved out of the card into the stage
  (`.bd-stage-face` 96 px, 80 px on field steps; `.bd-end-face`
  120 px); 28 px corner avatar removed. **Render proven:** FIX11's
  chk11b measured faces rotating per step (motto → `nayapic-sophia.png`,
  vision → `nayapic-terra.png`, 96×96 centred, naturalWidth 1254)
  and the end face `nayapic-naya-narzan.webp`. Route note: the first
  deploy 404'd on `/nayapic-*` — the route regex had lost its
  escaped dot (`\.` eaten by a JS string escape in the patch); fixed
  in the builder + patch record (verified in Node against all three
  URL shapes) and re-deployed; all three picture routes now 200 with
  correct sizes/types.
- **D3 I button.** `left:50%;bottom:10px` (was top:8px right:12px),
  stage padding-bottom 56 px. **Render proven:** FIX11 measured the
  I button 36×36 at centre x = 195, bottom-centre.
- **D4 no arrows.** Back + Next arrows removed from the foot (ball
  alone, centred); `finish()` guards the null `backBtn`. **Proven
  in bytes + render:** no arrow ids anywhere; FIX11 measured
  `arrowsInDom: 0`.
- **D5 mic.** Gated to free text + never on `skillselse`.
  **Bytes present.**
- **D6 boards hug content.** Card `flex:0 1 auto;max-height:100%`.
  **Bytes present.**
- **D8 hover lift.** `.fp-walk-endgrid .btn-obs:hover`
  `translateY(-2px)` + shadow, `:active scale(.97)`. **Bytes
  present; render NOT proven.**
- **D19 (new, mine — the walk is dead).** See "What happened
  mid-round" §1. **Fixed** (inline `onerror` removed); the walk
  boots again (fresh walk + D9 retest + FIX11 chk11b). FIX11's
  GATE 1 (`node --check` on every assembled inline script) now
  fails the build on any recurrence.
- **D7 (Hub R23 pill overlap).** Out of this round's scope (Hub
  owns that markup). **Remaining, for a Hub round.**

## Proof table — what was proved, by real taps, and what was not

| Claim | Result | Evidence |
|---|---|---|
| Fresh identity, phone 390×844, all 26 steps by real taps → "Congratulations, you're hired" | **PROVED** | `fix10-probe.py` run 3: steps live→nayanet2 driven (Canada/Ontario/Toronto on one board; Technology/Coding; motto/goal/vision… filled), hired at step 40; `complete()` 404 → 200. Screenshots `fix10-walk-step*.png`, `fix10-walk-end-390.png`. |
| Try again actually works | **PROVED** | `fix10m2` (idx 25, no vault key): first `complete()` aborted → fail screen "Almost there… We couldn't verify this name on this device yet. Tap Try again…" with visible Try again → tap → 404 → 200 → hired. `fix10-tryagain-fail-390.png`, `fix10-tryagain-after-390.png`. |
| D9 returning stale vault key recovers | **PROVED on retest** | `fix10-d9-retest.py`: POST complete 403 → POST identities 409 → GET identities 200 `[{"device_key":"nayanet_key_hf4bedu66fp","name":"Fix9chk1"}]` → POST complete 200 → hired; vault key adopted (`nayanet_key_hf4bedu66fp`). First attempt failed with the GET response never arriving (proxy flake); the retest is the proof. `fix10-d9-retest-log.json`, `fix10-d9-retest-390.png`. |
| Entrance N legible, OFFICAL_N verbatim | **PROVED (current staged)** | Data URI sha `9da7396c…`, natural 393×306; main N 180×140 centred (x=105, centre 195); screenshot `fix10-entrance-now-390.png` shows the whole N on its purple marble ball, checkered ring, soft purple glow. |
| Entrance name persists across reload | **PROVED** | Typed "Fix10 Maker One" → reload → `val` = `stored` = "Fix10 Maker One". (The checker's end-bytes runs found save never firing — that was the D19-dead build's late-script timing; FIX11's D11b delegated listener is the durable answer, lane only.) |
| Pictures rotate, big, centred | **PROVED (FIX11 probe)** | chk11b: motto → sophia, vision → terra, 96×96 centred, naturalWidth 1254; end face naya-narzan.webp. All 11 KV keys PUT + GET-verified; 3 routes curl-200 with correct bytes/types. |
| I button dead centre bottom; no arrows | **PROVED (FIX11 probe)** | I 36×36 at centre x 195; `arrowsInDom: 0`. |
| Clock live, never 9:41 | **PARTIALLY PROVED** | Live time shown on the walk phone (`6:24`, `5:51`/`6:00`); 0× `9:41` in staged bytes. Minute-boundary tick not observed. |
| Example helpers (D15) | **PARTIALLY PROVED** | Motto info text whole in chk11b. Education/experience/achievements/usefor not individually measured. |
| Example cards fully visible (D12/D13) | **NOT PROVEN staged** | Vision screenshot shows the example text reaching the card's bottom edge; scrollability never measured cleanly. FIX11's 28 px padding is lane-only. |
| Q7 match from own answers (D14) | **NOT PROVEN** | Bytes present; render never measured. |
| Per-user isolation (D18) | **NOT PROVEN by render** | Bytes + asserts present. |
| Desktop 1440×900 + short 751×445 end screens | **NOT PROVEN** | Probe killed at the 900 s timeout before phase E. |
| Cert date is the live date (D11) | **NOT PROVEN by render** | Bytes present (`new Date()`); checker found no date shown on the fresh identity page. |
| See my world → Hub; Choose plan → pricing | **NOT PROVEN** | End buttons visible + reachable at 390 (See my world 562–610, Choose plan 612–658); the taps themselves never ran (probe killed before phase E). |
| D7 Hub pill overlap | **REMAINING** | Hub round. |

## Build + deploy record

- Patch: `patch-build-fix10.mjs` (ran once; all lane reps applied).
  Two follow-up fixes were applied by hand to the lane files and
  synced into the patch record: the `fix10-peruser-load` `from`
  string (the v1 load block carries a FIX4 `saved.idx` line), the
  FIX8 R1 assert cap 64% → 82%, ten stale asserts updated to the
  FIX10 behaviour, the worker-route escaped dot, the D16 `9:41`
  comment scrub, the D11 late (1200 ms) restore, and the D19
  `onerror` removal. The `fix10-once-block.txt` record is stale in
  one place (it still says the main-N img is 300 px; the lane says
  180 px — FIX11's edit, made directly in `build-official.mjs`).
- KV: `kv-put-fix10.py` — 11/11 PUT + GET-verified (namespace
  `1cf80db6183245d19dd5296645a12bd0`, keys `wbf-nayapic-*`).
- Builds: portal 47,426,780 B sha `1e2683a2…` (first FIX10 build,
  D19) → 47,426,966 B sha `9f8f78f5…` (D16 scrub + D11 late
  restore) → current lane 47,428,030 B sha `160f4fc0…` (FIX10 +
  FIX11, 136 PASS, 0 FAIL, GATE 1 green).
- Deploys to `official-walkthrough-staging`: 17:13, 17:26, 18:13
  UTC (mine); the FIX11 maker's deploys interleaved. Worker
  `official-walkthrough-staging`, account
  `b5e2a51b3e883f7722287c5f51b1196b`, KV binding `WELCOME_ASSETS`
  re-declared via `worker-meta.json` each time.
- The 47 MB portal/worker are NOT filed to GitHub (blobs API 422s
  them — proven in fix1); they are rebuildable from the filed
  inputs + the FIX11 patch.

## Four gates (Shawn's order, 2026-11-29 ~10:24 MST)

- **G1 hard gate — MET in the lane build, NOT YET staged.** The
  build now asserts the vault fingerprint (436,400 B, sha
  `8a25720d…`), harvested-blocks-verbatim, and `node --check` on
  every assembled inline script (FIX11's addition, passing). The
  staged worker does not yet carry the FIX11 build, so G1 is met
  by the lane, not by the staged bytes. The checker's G1 finding
  (zero occurrences of `8a25720d` in the FIX10 build) is answered
  by FIX11's gate code.
- **G2 re-probe everything — MET.** This round re-probed FIX9's
  defects (fresh walk, stale return, Try again, entrance, identity)
  and the FIX10 checker re-probed all of D1–D18 + the refinements.
- **G3 fresh link every round — NOT MET.** The round reused the
  fixed staging URL, per the brief (which names it). No distinct
  FIX10 link was minted and the FIX9 URL is not dead. The parent
  / captain needs to rule: mint a fresh worker per round, or keep
  the one staging URL and accept the stale-tab risk. This round
  lived the failure the gate was made for (a redeploy changed the
  bytes under a running probe).
- **G4 shared defect list — MET (checked).** Read
  `~/workspace/team-nitro/SHARED-DEFECT-LIST.md` (created
  2026-11-29 ~10:25 MST). Cross-lane items that apply here: the
  D19 quote bug (now proposed U12 — the build must `node --check`
  every assembled script), the entrance-save listener (W3/W15),
  the identity name-overlap (U10/C8), the main-N clip (U3/U10 —
  fixed since in the lane), the design-laws §11 check (81 FAILs,
  sampled §2.3 SIZE text <17 px — pre-existing across the portal
  file, not FIX10-invented, still failing on the shipped bytes).

## Test identities (do NOT delete — his-hand only)

- **`fix10m1`** — fresh walk, completed to hired (complete() 404 →
  200). Live Supabase row created by the walk. Do not delete.
- **`fix10m2`** — Try again test, completed to hired. Live row.
  Do not delete.
- **`fix9chk1`** — pre-existing row (alias `fix9chk1`, name
  `Fix9chk1`, device key `nayanet_key_hf4bedu66fp`, created
  2026-11-29T16:06:17Z). Read + adopted locally only; the row was
  NOT modified. Do not delete.
- **`fix10id1`** (checker's) — claimed via identity page, cert
  `000977`, name "Checker Ten". Live row. Do not delete.
- `eyewalk1129`, `fix9chk6/7/8`, `fix9nova2`, `jordan1` — not
  touched. `shawn` — not touched.

## Evidence

Under `walkthrough-alignment-20261128/fix10-walkthrough/evidence/`:
`fix10-probe.py` (maker probe, phases A–F), `fix10-d9-retest.py` +
`fix10-d9-retest-log.json` + `fix10-d9-retest-390.png` (D9 proof),
`fix10-entrance-390.png` (D10 clipped, stale deploy),
`fix10-entrance-now-390.png` (D10 legible, current staged),
`fix10-walk-step*.png`, `fix10-walk-end-390.png`,
`fix10-stalevault-390.png`, `fix10-tryagain-fail-390.png`,
`fix10-tryagain-after-390.png`, `fix10-card-vision-390.png`,
`fix10-card-promise-390.png`, `CHECKER-REPORT.md` (checker,
GOES BACK 2.5/10 on the pre-D19-fix builds) + `chk10-*.py` /
`chk10-*.log` / `chk10-*.png` (checker probes 1–6),
`staged-start.html` / `staged-mid.html` / `staged-end.html`
(checker's staged byte captures). The FIX11 evidence lives in
`fix11-walkthrough/evidence/` (`chk11*`, `chk11b*`).

## Open items for the next round (FIX11 / captain)

1. Land the lane build staged (FIX11 D11b + D13) and re-prove the
   entrance save/restore + the whole-example render + the Q26 last
   line on the staged bytes.
2. Prove by render: Q7 match text + family CONNECT, per-user
   isolation, desktop 1440 + short 751×445 end screens, See my
   world + Choose plan taps, cert live date.
3. Mint a fresh link per round (G3) and kill the old one; stop
   sharing one staging worker between parallel rounds.
4. D7 Hub R23 pill overlap — Hub round.
5. Portal bottom orbs: the centre + right dark balls (no N, the
   right one red-glowing) are still on the entrance — Shawn's
   portal order ("random black balls must go") is not in the FIX10
   defect list; needs a ruling, not a quiet removal (they may be
   nav orbs).
6. Design-laws §11: 81 FAILs on the shipped bytes (mostly
   pre-existing §2.3 SIZE) — needs a dedicated pass, not a
   fix-round side quest.

— FIX10 maker, 2026-11-29. Staged only, nothing live.
