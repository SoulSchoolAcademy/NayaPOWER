# MAKER REPORT — AGREEMENT MERGE FIX (FIX4 + FIX4b) (2026-11-29)

**Round:** Agreement merge — r7 fix7 identity + r8 agreement into ONE staged
worker (r9). Shawn-ordered via the merge round (voice call 2026-11-29
~11:41–11:45 MST, on his check of staged r8).
**Scope:** staged only. Nothing live, nothing to Shawn.
**Staged link (NEW, Gate 3):** https://portal-frontpage-fix-20261125-r9-staging.nayapower.workers.dev/agreement
**Base:** r8 agreement 22,942,707 B, sha `1d542777c1379f77d6636577a2d3c84ceabba795a853b97a8209d7d72735fe1d`.
**Lane:** `~/workspace/team-nitro/portal-frontpage-fix-20261125/agreement-merge-fix-20261129/maker/`
**OVERRUN (named plainly):** the round was capped at one hour; it took ~1h
40m. The overrun is the FIX4b discovery (below): the first restore
passed every byte check but the screenshots showed the play button
landing on LET'S GO, and shipping that to save the hour would have
repeated the exact pattern Shawn named on the call (fix one thing,
break another). The extra time is the re-probe of the fix, not new scope.

## What Shawn saw on r8 (his eye — the round's trigger)

- The video was squished down to half size with black space at the sides.
- A big "Watch Naya's Welcome" play button sat underneath the video.
- His order: bridge removal means bridge out ONLY — restore the original
  video exactly as it was, full width, filling its frame, no squish, no
  black bars; the play button belongs IN the video itself, so it plays
  right in the player, in the screen, with audio, exactly as the original
  page did. Do not change what was not asked.

## What was actually wrong (measured, not guessed)

FIX3 (r8) did NOT squish the video. Baseline geometry probe (real
Chromium, r7 + r8 staged, both widths — `evidence/probe-r9-merge-fix.json`):

| | phone frame | desk frame | poster object-fit | facade position |
|---|---|---|---|---|
| r7 | 320x120, ratio 2.667 | 777x260, ratio 2.99 | contain | static, BELOW frame (y 239 / 522) |
| r8 | 320x120, ratio 2.667 | 777x260, ratio 2.99 | contain | static, BELOW frame (y 318 / 525) |

r7 and r8 frame rects are identical in size — FIX3 changed only stage
height / ticker / phone slack. The squish predates r8, from three
earlier rounds:
- **ROUND 6e (2026-11-26):** moved the play button BELOW the picture as
  a static row and set the poster to `object-fit:contain` ("shows WHOLE
  and centered"). The poster is `EMBED.slides[1]`, a 1000x750 (4:3) JPEG
  — contain in a 16/9 frame letterboxes it with black bars left/right.
- **ROUND 6f D5a (phone):** `#screen-cover .pm-art-frame{max-height:120px}`
  crushed the 16/9 frame to 120px tall (natural 16/9 at 320 wide is 180px).
- **FIX2 (desktop):** `#screen-cover .pm-art-frame{max-height:260px}`
  crushed the frame to 260px (natural 16/9 at 777 wide is 437px).

## What changed — FIX4 (restore) + FIX4b (the trap the restore hit)

New file `agreement-merge-fix.html`: **23,411,594 B, sha256
`79fb1b893ca148d1a108b8647233def31c7ecc2987606c8688b64a49140a49b6`**
(base r8 + FIX4 only — diff accounting in the build proves it: every
removal asserted absent, every swap source absent with its exact count,
every new string present with its exact count, total length = base +
swap deltas − removals + FIX4 block + move delta, byte-exact).

**FIX4 — video restore (6 removals, no new layout, no video resize):**
1. Removed `#screen-cover .pm-facade{position:static;...}` (6e static row).
2. Removed the two 6e row helpers (disc `flex:none`, label left-align).
3. Removed `#screen-cover .pm-poster{object-fit:contain;...}` — the base
   rule governs again: `object-fit:cover; object-position:center 22%`.
4. Removed the phone `max-height:120px` and desk `max-height:260px` frame
   caps — the frame is its own `aspect-ratio:16/9`, width-driven, exactly
   as the base built it. FIX3 (fit + ticker) is KEPT.

**FIX4b — the facade move (found by my own screenshots, not the checker):**
Removing the 6e rule restored the base absolute facade — but its
containing block is `.promax` (position:relative), NOT the frame, so the
button covered the WHOLE board (340x716 phone / 1278x659 desk) and its
disc + label landed at the board's bottom, ON TOP of LET'S GO (phone
screenshot `evidence/probe-r9-phone-cover.png`) and over the quote /
NAYA POWER RADIO row (desk). That is not "the play button in the video".
Fix, DOM move only: the same button (same disc, same label, same click
handler — `getElementById('videoFacade')`, untouched) is now a child of
`#videoFrame` (position:relative), so `inset:0` IS the video frame. No
CSS, no sizes, no copy changed by the move. The 6e adjacent-sibling hide
rule (`.pm-art-frame.playing + .pm-facade`) is now dead; the base
descendant rule (`.pm-art-frame.playing .pm-facade`) still hides the
facade when playing — proven by the play-tap probe (facade display none
after tap, both widths).

**Red Ns → official N (item 3):** both named Ns — and every other live
red N — come from `EMBED.ball`. The LIVE ball is NOT the 92x92 PNG
literal (13,790 B, sha `035b1417…`): `EMBED.ball` is REASSIGNED before
any img assignment to a WebP (1600x1600, 182,452 B, sha
`2a4b10fdf01360120166090c25d91407541cb0c5d1b3931bae847840ad207069`).
The same value feeds #coverN, #jewelN, the slide boards' `.ib-n`
images (every agreement slide) and the hold-screen image. FIX4 swaps
ALL of them for OFFICAL_N.png byte-for-byte (186,816 B, 393x306, sha
`9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd`):
the PNG literal (which is also the dead `EMBED.logo` literal value —
logo is reassigned to a JPEG before use), the WebP reassignment, the
three "red N" alt texts, the red glows on all four N rules (cover-n,
jewel wrap, jewel img, `.ib-n img` → soft purple `rgba(142,36,170,.45)`),
and the six remaining "red N" strings (history/layout comments only).
The seal already carries its own checkered ring + soft purple glow, so
the jewel wrap's extra silver conic ring (`::before`) is hidden (FIX4
block) — one ring only, the seal's own. The seal is a static PNG: the N
glyph is upright (transform none, both spots) and never rotates; the
jewel wrap's floaty is a vertical bob only.
**Provenance note (read this):** the brief said harvest the seal "from
the Vault family file only", but the Vault file does NOT contain the
OFFICAL_N.png bytes — its single embedded PNG is 71,219 B, sha
`135fd495…` (a different asset). The seal bytes live in
`~/workspace/user/media_library/image/OFFICAL_N.png`, verified here by
full sha + size + dimensions — the same source fix7 used (its build
gated on the same sha). The Vault IS the source for the ring/glow law
(checkered ring, soft purple glow, N upright) and its fingerprint is
gated below. Nothing invented; the seal is used byte-for-byte.

**Identity + portal carried (merge):** identity = fix7 final, 613,267 B,
sha `630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907`
(== staged r7 `/identity.html` re-fetched this round — the r8 round's
613,265 B snapshot is superseded); portal = FIX3 bytes, 13,978,933 B,
sha `6284d8ba…`, unchanged; sw.js unchanged.

## Deliverables (final, verified)

- **Staged /agreement:** 23,411,594 B, sha256
  `79fb1b893ca148d1a108b8647233def31c7ecc2987606c8688b64a49140a49b6` —
  re-fetched from r9 after deploy, byte-identical to the lane file.
- **Staged /identity.html:** 613,267 B, sha `630b667b…` (fix7 final).
- **Staged worker:** `portal-frontpage-fix-20261125-r9-staging`,
  worker-consolidated.js 14,617,998 B sha `bef94d9a…`, PUT 2026-11-29
  19:02:03Z HTTP 200, deployment `6b36626b90f741b59f7fa2bbed6ec134`;
  workers.dev route enabled; KV binding `WELCOME_ASSETS` verified
  present. Agreement served from NEW KV key `agreement-v25-r9.html`
  (PUT HTTP 200, read-back MATCH, 23,411,594 B sha `79fb1b89…`, twice —
  once for FIX4, once for FIX4b). The r8 + r6f keys are untouched.
- **GitHub:** branch `portal-frontpage-fix-20261125-r6`
  (SoulSchoolAcademy/NayaPOWER), commit `89e673ae8718f968e6873e58442cdd791b1025d0`
  (branch head verified via GitHub API after filing; 2026-11-29T19:22:30Z;
  parent `1a5da4c7da05579cf8bab93c250a9f32bfb07d76` (fix7); tree
  `9639f2a56170b00a0cc9dc6da843a4c8234dadff`; see commit log
  `evidence/commit-merge.log`).
- **Proof:** build ALL PASS (71 checks incl. `node --check` on all 3
  inline scripts, diff accounting byte-exact); deploy gate ALL PASS
  (18 gates); staged verifier 15/15 PASS (r9 `/`, `/identity.html`,
  `/agreement`, `/sw.js` all == lane bytes + FIX4/FIX3/bridge/footer
  asserts + r7/r8 collision guards); real Chromium probes at 390x844 +
  1440x900 (two probe rounds: `probe-r9` with r7/r8 baselines,
  `probe-r9b` focused FIX4b re-probe); `check-design-laws.py` 27
  violations on new AND base — **identical, zero new**.

## What I proved by real taps/measurements (r9, final probe `evidence/probe-r9b-merge-fix.json`)

Phone 390x844:
- **Video restored:** frame 320x180, ratio **1.778 (16/9 exact)** (was
  320x120, 2.667 on r7/r8); poster `object-fit:cover`, poster rect ==
  frame rect exactly (fills full width, no black bars).
- **Play button IN the video:** facade rect == frame rect exactly
  (35,97,320x180); play disc 56x56 at (167,139) — inside the frame;
  NO separate button below the video; element at LET'S GO centre is
  `nb-label`, facade does not cover LET'S GO.
- **Play tap (#videoFacade):** YouTube iframe loads in-frame
  (`youtube.com/embed/a06pPpxRil4?autoplay=1&mute=0&playsinline=1`),
  iframe fills the frame exactly, frame gets `playing`, facade hides,
  deck status ON AIR at probe time (see the honest audio caveat below).
- **Ns:** coverN + jewelN natural size 393x306 (the seal — old ball was
  92x92 / 1600x1600), src head `data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAYkAAAEyCAYAAAAP0CwL…`,
  alts "Naya — the official N" / "Naya — the official N, purple and
  obsidian", transform none, no "red N" alt anywhere, jewel extra ring
  `::before` display none.
- **Fits:** scrollHeight 844 == innerHeight 844, no horizontal overflow.
  LET'S GO bottom 713, footer "agreement" bottom 830 — in viewport.
- **Bridge:** all 3 strings absent from rendered text AND full HTML.
- **LET'S GO tap:** active screen `screen-slide`, station "THE OLD WAY".
- **Footer tap:** aria-expanded true, 12/12 links visible.
- **Ticker:** `.scroll`, running, moved 170px in 3s at rest (phone).

Desktop 1440x900:
- Same restore: frame 777x437, ratio **1.778** (was 777x260, 2.99);
  poster cover, fills frame; facade == frame (103,224,777x437); disc
  74x74 at (455,522) inside the frame; LET'S GO centre is `nb-label`.
- Play tap: iframe fills frame, playing, ON AIR (same caveat below).
- Ns: same 393x306 seal, same alts, transform none.
- Fits: scrollHeight 900 == innerHeight 900, no horizontal overflow.
  LET'S GO bottom 701, footer bottom 886 — in viewport.
- Bridge absent (text + full HTML). LET'S GO → "THE OLD WAY".
  Footer tap → 12/12 links. Ticker: no `.scroll` (title fits whole —
  correct, unchanged).

## Shared-defect-list items (Gate 2/4 — read before starting)

- **U1 (pink):** no pink added; the only new colour is the seal's own
  purple + the soft-purple glow (fix7's `rgba(142,36,170,.45)`).
- **U2 (flat):** no new flat elements — removals + one DOM move + one
  seal swap; the deck's depth, rims and press states are the base bytes.
- **U3 (oversized icons / orbs over labels):** the seal is shown at the
  existing sizes (cover-n 32 phone / 56 desk, jewel 86% of 96px); the
  facade disc is the base 56px phone / 74px desk inside the frame. The
  FIX4b screenshots show no orb over any label; LET'S GO centre is free.
- **U4/U11 (wrong rings / N):** the seal carries its own checkered ring
  (visible in both screenshots); the jewel's extra silver ring is hidden
  so there is exactly one ring; N upright, transform none, never rotates.
- **U5 (dead taps):** facade, LET'S GO and the footer toggle all tapped
  and proven to land (in-frame player; slide screen; 12 links).
- **U6 (gray/under-17 text):** no text touched; the laws checker is
  identical to base (27 pre-existing, zero new).
- **U7 (neon/glow inside):** the purple glow is behind the balls only
  (box-shadow/drop-shadow); nothing glows inside an icon or button.
- **U8 (invented parts):** nothing invented — base rules restored, seal
  harvested byte-for-byte (sha-gated), family fingerprint verified.
- **U9 (stale build):** fresh r9 link; r7 + r8 verified unchanged and
  still serving their own bytes (collision guards in the verifier);
  staged bytes re-fetched and hash-matched, never trusted from the
  deploy call.
- **U10 (clipped/below-fold/empty black space):** the video squish and
  the below-video button are the fixed items (A5); the restored cover
  still fits both widths with no scroll (844/844, 900/900).
- **U12 (quote kills the page):** all 3 inline scripts `node --check`
  PASS in the build; FIX4 block has exactly one `/*` and one `*/` (C10).
- **AGREEMENT A1–A4:** all re-proved above (bridge gone; cover fits;
  ticker scrolls at rest on phone; footer is one link → 12).
- **Added to the shared list this pass:** A5 (video squish + play
  below — causes, fix, measurements) and A6 (facade containing-block
  trap — prove the rect, not the rule).

## §11 check, in writing (design laws + five gates)

- **Laws read before design work:** `THE-NAYA-DESIGN-LAWS.md` (full) +
  `THE-PLAYBOOK.md` + `DESIGN-INTELLIGENCE-REPORT.md` +
  `SHARED-DEFECT-LIST.md` + `team-nitro/AGENTS.md`. Applied: §11
  harvest-never-invent (base rules restored, seal byte-for-byte,
  diff-accounted); §9 viewport auto-optimization (cover fits exactly);
  §12.13 don't touch what he didn't ask to touch (identity/portal
  byte-identical to their sources; live untouched; the only changes are
  the video restore, the N swap, and the facade move they forced).
- **Checker:** `check-design-laws.py` on the new agreement: **27 FAIL,
  identical to the base** (same lines, same rules — all pre-existing
  sub-17px sizes + gray `--dim` in the base file). Zero new violations.
  (`evidence/design-laws-merge-fix.txt` vs `...-base.txt`, normalized
  diff empty.)
- **Gate 1 — Is it right?** Yes: staged only; the fix is his ordered
  restore + the N swap he ordered, nothing live, nothing to him directly.
- **Gate 2 — Is it what they truly need?** Yes: the video is back to its
  original presentation and the play button is in the video, as he asked;
  the bridge stays gone; the r8 fit is kept.
- **Gate 3 — Is it mine to do?** Yes: staged agreement + identity only,
  on a new worker + new KV key; r7's and r8's workers and keys untouched
  (verified unchanged after the round); no money, no credentials, no
  destructive action.
- **Gate 4 — Is now the time?** Yes: the round is his 11:41 MST order;
  it overran the hour (see the overrun note at the top) because the
  first restore's screenshots caught a real defect — the time went to
  proving the fix, not to new scope.
- **Gate 5 — Can I prove it?** Yes: build 71 PASS, gate 18/18, staged
  verifier 15/15, two Chromium probe rounds with measurements +
  screenshots below, laws identical to base.

## Evidence

- `evidence/build-merge-fix.log` — build ALL PASS (71 checks).
- `evidence/deploy-gate-merge.log` — deploy gate ALL PASS (18 gates).
- `evidence/kv-put-r9.log`, `evidence/kv-put-r9b.log` — KV PUT 200 +
  read-back MATCH (both cycles: FIX4, then FIX4b).
- `evidence/worker-put-r9.log` — worker PUT 200 (deployment
  `6b36626b…`) + subdomain enabled + KV binding present.
- `evidence/verify-merge.txt` — staged verifier 15/15 (incl. r7 + r8
  collision guards).
- `evidence/probe-r9-merge-fix.json` + `evidence/probe-r9.log` — first
  probe round (r7/r8 baselines + r9 cover/play/LET'S GO/footer).
- `evidence/probe-r9b-merge-fix.json` + `evidence/probe-r9b.log` —
  FIX4b focused re-probe (facade == frame, disc in frame, LET'S GO free).
- `evidence/probe-r9b-phone-cover.png`, `evidence/probe-r9b-desk-cover.png`
  — final cover at both widths (play disc + label inside the video,
  official Ns, no overlap).
- `evidence/probe-r9b-phone-after-play.png` — YouTube player loaded
  in-frame (see the audio caveat below).
- `evidence/probe-r9-phone-cover.png`, `evidence/probe-r9-desk-cover.png`
  — the FIRST-restore screenshots that caught the facade trap (disc on
  LET'S GO) — kept as the record of why FIX4b exists.
- `evidence/design-laws-merge-fix.txt`, `evidence/design-laws-merge-fix-base.txt`
  — law checks (27 vs 27, normalized diff empty).
- `evidence/staged-r7-identity-now.html`, `evidence/staged-r7-agreement-now.html`,
  `evidence/staged-r8-agreement-now.html` — re-fetched staged baselines.
- Scripts: `build-merge-fix.mjs`, `build-worker-merge.mjs`,
  `deploy-gate-merge.mjs`, `verify-merge.mjs`, `kv-put-r9.py`,
  `enable-subdomain.py`, `probe-r9.py`, `probe-r9b.py`, `commit-merge.mjs`.

## Owed / honestly unproven

1. **Live bridge NOT removed by this round.** The bridge is a live-deploy
   state (`nayanet.app/agreement`); this round was staged-only by order.
   Staged has no bridge; going live is Shawn's tap, and the live deploy
   must be verified by a live read-back after it happens.
2. **In-player audio NOT proven from this seat — read this.** The play tap
   is proven to load the YouTube player in-frame (`autoplay=1&mute=0`),
   set the frame `playing`, and drive the deck to ON AIR at probe time —
   but the phone after-play screenshot, taken right after, shows the deck
   status PAUSED and the player at 0:00/4:19. Headless Chromium in this VM
   cannot capture audible output, and the player looks paused in that
   frame. I do NOT claim verified audible playback. The audio element's
   duration (258.15s = 4:18) and the 0:00/4:18 labels were measured, not
   a play-through. The checker / Shawn's own tap on a real device is the
   proof that is owed here.
3. **Fonts render in fallback serif in the probe** (Google Fonts fails
   through the forwarder with `ERR_CERT_AUTHORITY_INVALID`, as in
   fix6/fix7/r8) — layout measurements are unaffected, but the screenshots
   show fallback type, not Marcellus.
4. **The 27 pre-existing design-law violations stand** (gray + sub-17px
   text in the base bytes, identical on new and base). Not this round's;
   named, not fixed.
5. **r7 and r8 still serve their own agreement bytes** (22,941,242 B sha
   `1e154f5a…` and 22,942,707 B sha `1d542777…`, both re-verified unchanged
   after this round). One worker now serves the merged state (r9); the
   captain decides whether r7/r8 are retired — I did not delete them.
6. **The seal is a static PNG.** The N glyph is upright and never rotates;
   the "marble turns clockwise / ring counter-clockwise" motion of the
   live family orb does not apply to this still image — the jewel wrap
   keeps only its vertical floaty bob. If a turning marble is wanted on
   the agreement page, that is a new build, not a swap.
7. **Vault vs seal provenance (see above).** The Vault file does not
   contain the OFFICAL_N.png bytes; the seal was harvested from the
   verified media-library file (same source + same sha gate as fix7).
   If the captain wants the seal filed INTO the Vault, that is a separate
   step — I did not modify the locked family file.
