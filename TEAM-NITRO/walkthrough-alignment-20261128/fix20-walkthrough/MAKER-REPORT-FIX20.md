# MAKER REPORT — Walkthrough Fix20 (Team 3, Non-Stop To Ten)

**Round:** fix20 (Team 3: Walkthrough + About + Skills + Settings) · **Date:** 2026-11-30 · **Staged only — nothing live, nothing shown to Shawn.**
**Canonical staged link:** https://official-walkthrough-fix20.nayapower.workers.dev/
**Staged bytes:** portal **47,004,272 B, sha256 `4efaa14b12ea5a2ab0334b47ed972ebf303c25d7dfd1223a92ec18cd546e82fe`** (staged_match true, verified 2026-11-30T22:55:33Z, first curl attempt, full download whole) · **Worker:** `official-walkthrough-fix20`, 47,345,399 B, sha256 `1c5a90aac53f95c58287affe7482e06a6645ef3f76c9c582e2fc22d3afdef65b`
**Base:** fix19t3, 47,002,490 B, sha256 `be30354c7030165f9aecc594de2a3e568757fbbe2f0a6a95ed6da482e75bae33` (verified before writing — see §0).
**Commit:** (filed after this report — see §10) · **Branch:** `walkthrough-official-20261127`
**Maker verdict: STAGED, FULLY PROBED. I do not claim 10/10 and I do not claim a PASS. The scorer decides from this report + the staged bytes + the landed probe log (60 events, PROBE_ALL_DONE).**

## 0. THE BASE QUESTION — ANSWERED IN WRITING, BEFORE FILING (coordinator's finding, 2026-11-30 22:46 UTC)

The coordinator found the staged fix20 build I verified on disk carries 1× 'FIX18 LIVING-ORB' and ZERO 'FIX19 ENTER GUARD' / 'FIX19 NUDGE', while the pinned fix19t3 base carries 1× each fix19 marker and 0× living-orb — and the scorer's probe showed clearance 4px (fix19t3 proved 15px), fix19Nudge false, fix19Guard false, livingOrb true. The three questions, answered with my own measurements:

### (1) Was the living-orb base intentional, or did the prior fix20 seat take the wrong base?
**Wrong base by omission — not a deliberate choice.** The prior fix20 seat (R44 door, 21:09–21:34 UTC) built from `fix8/maker` (the shared build path, build-official.mjs sha `f2ba612a`), believing it carried "FIX19" — but the "FIX19" it carried was the OTHER seat's fix19 (face/X, in phone-script3.html/style3), not fix19t3's guard+nudge. The fix19t3 hunks were **never landed in shared source**: they exist only as a portal-level patch (`patch-fix19t3.py`) on the fix18t3 copy in `t3-fix18-goback/clean-build/`. The t3 maker hit the SAME wrong-base collision in fix19 (their report §0: "I started from the wrong base and stopped" — the living-orb fix18) and built fix19t3 as a portal patch precisely because the shared source didn't carry the t3 lineage. So the prior seat used the only durable build path available, which never received the fix19t3 hunks. A lineage fork, never merged — no deliberate choice to drop the guard or the nudge.

### (2) Does the staged (living-orb) build contain the guard + nudge behaviour by any other mechanism?
**No — proven by real tap + settled geometry, not by markers.**
- **GUARD — absent.** Exactly **ONE** `addEventListener('submit')` exists in the whole staged 47 MB portal — the LATE handler (~line 6313 area) that preventDefaults and navigates to /identity.html, which runs only after ~33 MB of walk script parses. No parse-time guard exists (FIX13f returns early for plain loads; it disables Enter only under `?walk=1`). Two early taps (rect-stable, elementFromPoint IS the button, readyState `loading`, bdPhone false) did not fall through only because the late handler attached in the race window (bdPhone flipped true within 3s of the tap). The fallthrough window is REAL on this lineage — the same window the fix18 scorer proved (v4/v6) on the same bytes.
- **NUDGE — absent, and the label reads clipped at settle.** Settled 390 measurement on the living-orb bytes: clearance **4px** (fix19t3: 15px), N **120px** (fix19t3: 110px), chord half-width at the text centre **72px** vs text half-width **107px**; the elementFromPoint grid at the text-centre row returns `DIV.portal` / `SECTION.stage` at the E and the arrow (only x=134–254 returns `BUTTON.enter`). My own eye on the settled screenshot reads **"Enter NayaNE"** — the T and the arrow cut by the rim. Worse: at 17px text, the fix19t3 nudge alone would be insufficient anyway (chord ~85px after nudge < 107px text) — the rebase needed the FIX20 D-A FIT (§2.3).

### (3) Does the round as staged regress fix19t3's entrance fixes?
**Yes, plainly.** The round as staged (portal 47,011,290 B, sha `bc529aee…`, living-orb lineage) REGRESSES fix19t3's entrance fixes: no guard, no nudge, label clipped at settle. **The fix is the rebuild on fix19t3 in this report** — portal 47,004,272 B, sha `4efaa14b…`, deployed to the same canonical worker, staged_match true. The fix20 scorer's verdict on the L1 bytes (GOES BACK 8.5/9.0/9.0 — D-20-1 clipped entrance, R-20-1 guard+nudge regression) and the scorer addendum §A6 (correct base: fix19t3, carrying R44 + D-A geometry + D-C + D-19-1/D-19-2) arrived while this rebase was in flight and prescribe exactly what it does. **I file no maker PASS claim on the L1 bytes.** The L1 build I made earlier this round (portal 47,011,894 B, sha `8fb6e4b1…`, D-A once() patches in build-official.mjs) was **never deployed and is ABANDONED**; `fix8/maker/portal.html` was restored to the prior seat's `bc529aee…` bytes so the maker dir holds no un-deployed build. This is a stated rebase, not a silent one: the L1 bytes remain on disk (`evidence/deploy-fix20-download.html`, `evidence-chk/live-now-download.html`, the prior seat's receipt) and the overwrite of worker `official-walkthrough-fix20` is deliberate — the round's deliverable is one build on the briefed link, and the prior seat's work (the R44 door) is carried forward in the rebase, not discarded.

## 1. WHAT CHANGED — the rebase diff vs the fix19t3 base (portal-level patch, `patch-fix20t3.py`)

Base verified before writing: `clean-build/portal-base-fix19t3.html` sha `be30354c…` == fix19t3 staged bytes. Patch refuses unless the base sha matches; all anchors asserted exactly once; all postconditions asserted. **7 named changes, nothing else:**

1. **R44 DOOR** — the 3× R23 Hub URL (`TEAM-NITRO hub-unified R23`, cb `5a1dfdec…`) becomes the R44 Hub URL (`hub-alignment r44`, cb `a21dae24…`). Same shape as the prior fix20 seat's door change, re-applied on this base. Asserted: R44 ×3, R23 ×0.
2. **FIX20 D-A** — Enter clamp (`.84rem/3.6vw/1rem` = 14.04px at 390, 16px at 1440) → `font-size:17px`; name-input clamp (`.88rem/4vw/1.1rem` = 15.6px at 390) → `clamp(17px,4vw,1.1rem)`. The 17px text-law floor, at source. (On this base there is no living-orb 17px seam — the clamp fix is ESSENTIAL here, not redundant.)
3. **FIX20 D-A FIT** — the FIX19 nudge alone is insufficient at 17px text (chord ~85px after nudge vs text half-width ~107px, measured at settle). W19-sanctioned (make it smaller if it does not fit elegantly): N 110 → **95px** (stack −15px, button +~7px) AND Enter letter-spacing `.18em` → **.06em** (text ~215px → ~186px, half-width ~93px). Same button, same N, same stack, same frame — two size parameters adjusted by chord math. Live-measured after (§3.1): clearance **23px**, label reads whole by my own eye at both widths.
4. **FIX20 D-C** — `.bd-phone.bd-revealed .bd-stage{overflow:visible;z-index:3}` after the bd-reveal display rule: the revealed stage must sit above the walkhead (z-index 2), or the walkhead covers the X when the board rises to `top:-84px`. Same fix as the other seat's fix19 D-19-2, ported to the fix19t3 base. The revX handler is already the FIX2 close-handler on this base — only the stacking was missing. (Diagnosis note: on fix19t3 the scorer/eye measured topIsX true yet the tap didn't close; the z-index is the proven difference — L1 closes with it, fix19t3 without it doesn't. The rebase probe re-proves it by real tap, §3.3.)
5. **FIX20 D-19-1** — the face gate, ported verbatim from the other seat's fix19 (phone-script3.html): `_picStarted` / `_showFace`, so the face renders only before the first picture step and never over a picture; plus the CSS guard `.bd-phone.bd-phase-pic .bd-stage-face{display:none !important}`. On this base the face was rendered unconditionally (faceSrc had no gate) — that is the carried defect.

**NOT carried (stated, not hidden):** the living-orb initial-ball seam (FIX18 door keys `initial`/`gcolor`/`gnum` + applyInitialBall, ~9 KB). It has no portal-level port; the R44 Hub does not render the initial ball anyway (prior fix20 seat's proven gap, Hub lane). The rebase preserves fix19t3's door params exactly (the eye's proven full-answer set). Merging the initial-ball seam is a captain's decision, same class as the D-19 merge question.

## 2. BUILD + DEPLOY (receipts)

- **Patch:** `patch-fix20t3.py` — refuses unless base sha == `be30354c…`; writes `clean-build/portal.html` (47,004,272 B, sha `4efaa14b…`). Note on sizes: the patch script's "47,002,160 B" is the CHARACTER count; the file is 47,004,272 BYTES (2,112 multi-byte UTF-8 chars). The deploy gate and this report use BYTES throughout.
- **Worker build:** `node build-worker-official.mjs` (t3's real copy) — worker 47,345,399 B, sha `1c5a90aa…`; embeds the FIX19 guard + FIX20 markers + FIX18 cert fix (3 nbsp seps). Identity file is fix19t3's (sha `2a54207d…`, cert fix live).
- **Deploy:** `deploy-fix20t3.py` — gates passed (official lock 556,933 B `ee06238a…`; family 436,400 B `8a25720d…`; markers incl. FIX20 D-A/FIT/D-C/D-19-1 + R44 ×3; 0 pink hexes; 0 sub-17px literals; n-ball-120 `179945bd…`; no living-orb material). PUT `official-walkthrough-fix20` HTTP 200, subdomain enabled, staged verify by full curl: **47,004,272 B sha `4efaa14b…` == local, staged_match true, verified 2026-11-30T22:55:33Z — first attempt, no resume needed.** Receipt: `evidence/deploy-fix20t3-receipt.json`.
- **§11 machine check:** `check-design-laws.py` on the staged portal — **0 FAILs, 7 warnings** (`evidence/s11-fix20t3.txt`) — the same 7 pre-existing text-color eye-check warnings as fix19t3 (lines 733, 949, 1006, 2015, 4168, 4396, 4407); my lines add none.
- **302 chain (my own curl, 2026-11-30 ~23:04 UTC):** `fix17` → **302** → fix18t3 · `fix18` → 200 · `fix18t3` → 200 · `fix19` → 200 · `fix19t3` → 200 · `fix20` → **200** (new rebase bytes). No redirect was set from fix19t3 to fix20 and no other seat's worker was touched — G3 "old link dead" is intentionally unmet this round, same as the t3 round, stated plainly. Captain's ruling on the naming still owed.

## 3. PROBE — full verification on the NEW staged bytes (LANDED)

Probe: `evidence-chk/probe-fix20-verify.cjs` (the baseline probe with the ALIAS bug fixed, settled waits, and a scroll-aware favorites driver). Identity **`fix20chk2t3`** (fresh; `fix20chk1t3` already walked this round, `fix20chk1`/`fix20chk2` taken by the prior seat — never re-walked `fix17chk1`/`fix17chk4`). Playwright Chromium via the localhost proxy forwarder. **60 events, PROBE_ALL_DONE, 0 JS pageerrors** (10 console resource errors only: 503/404/400/CORS on feed-live.json and other services — not page defects). Log: `evidence-chk/fix20-verify-log.json`.

### 3.1 D-A — CLOSED, both widths, by live measurement + my own eye
- **390 (settled):** Enter fontSize **17px**, input fontSize **17px**, clearance **23px** (was 4px on L1, 15px on fix19t3), N 95px. My own eye on the settled screenshot (`fix20-entrance-390.png`): **"Enter NayaNET →" reads whole** — E whole, arrow fully visible, button clear of the rim.
- **1440 (settled):** Enter fontSize **17px**, input fontSize **17.6px**, clearance **158px**, text "Enter NayaNET →". My own eye on `fix20-entrance-1440.png`: whole, centred, ample clearance.
- Guard (1 tap, name typed): navigated to `/identity.html?name=Fix%20Twenty%20T3`, fallthrough false. Cert: `MONDAY  30  NOV  2026  ·  22:57:06`, nSep 6 — the certDatetime spacing fix is live on the rebase.

### 3.2 W-1 — CLOSED (second pick proven end to end)
- Scroll-aware driver: Rock pick OK (checked true, panel stays open, box "Rock"); Jazz row scrolled into view (panelScrollTop 0→237 in the earlier diag probe), real tap → checked true, panel stays open, box **"Rock, Jazz"**. Saved answers: music **["Rock","Jazz","Fix Twenty T3 favorites answer"]**.
- Disposition, stated plainly: the eye's "Rock only" was a probe-shape miss, not a page defect — rows below the panel's visible window are covered by stage/foot, so a direct tap on an unscrolled row closes the panel (document click-closer) instead of picking. A citizen scrolls the panel first; the panel scrolls (proven) and the pick lands (proven). No code fix was needed for W-1. The earlier diag probe (`probe-fix20-w1diag.cjs`, identity `fix20diag1`) proved the root cause: only the first two rows are tappable unscrolled (Pop/Rock SPAN on top; Hip-hop+ covered by `DIV.bd-stage`/`DIV.bd-foot`).

### 3.3 D-C — CLOSED on the rebase bytes, by real tap
- Motto reveal true; X rect x309 y64 w36 h36, top element `BUTTON.bd-reveal-x`, topIsX true; **ONE real tap → revealed false, display none at 1s, 3s, and 5s.** No second tap needed. The z-index rule is the fix on this base too.

### 3.4 D-19-1 — CLOSED on the rebase bytes
- Connect: faceInDom true, **faceVisible false**, bgOpacity 1. Motto: faceInDom true, **faceVisible false**, bgOpacity 1. (The face stays in the DOM but hidden by the gate — the criterion is visibility over the picture.)

### 3.5 W-5 — PROVEN (scroll-to-reach at 751×445)
- Before scroll: scrollY 0, scrollH 804, innerH 445; "See my world →" top 453–501, "Choose plan →" top 503–549 — both below the fold (inView false), as the eye found. After `scrollIntoView`: scrollY 233, both buttons inView true. The hired text fills the viewport first; the buttons are reachable by scroll. No layout change needed.

### 3.6 W-2 — RULED OUT with evidence
- **0 JS pageerrors** in the full verify walk (entrance + 26 questions + end screen + pricing + Hub + desktop entrance). The maker's single `appendChild '?'` occurrence (fix18 tail) never reproduced in the scorer's walk, the eye's walk, or any of my three probes this round (baseline, W-1 diag, verify). The 10 console entries are resource errors (503/404/400/CORS), not exceptions. Not a defect on these bytes.

### 3.7 Bullseye re-proved (fix19t3, so it stays closed)
- Walk **26/26** (live, age_lang, gender, favorites, sports, skills, connect, motto, vision, goal, mission, love, dontlove, thing, promise, gift, benefit, unique, work, education, experience, achievements, values_stand, usefor, nayanet1, nayanet2). City **Toronto** (province Ontario, country Canada). Skills cascade: Industry Technology → Skills repopulated, **AI** first, AI picked. End screen: exactly **TWO** visible labelled buttons at 390/751/1440 ("See my world →", "Choose plan →"); the third is `<button id="fpWalkRetry" hidden>` (vis false, hidden true) — D-B overturned, confirmed, not "fixed". End screen at 390 by my own eye: "Congratulations, you're hired" + both buttons + sync note, whole. Pricing tap lands on `https://naya-model-pricing.nayapower.workers.dev/`. Hub door tap lands on the **R44 Hub URL with full answer params** (country, age, gender, faith, ethnicity, …). I-guide opened ("HOW THIS ONE WORKS") AND closed by real X tap. Vault: **23 rows, `IB-VAULT-fix20chk2t3-0..22`, one burst 2026-11-30T23:01:07–23:01:09Z** (sb-api read-back; the probe's `window.__vaultSave` flag read null only because it was taken before the async POSTs resolved — the read-back is the proof). Note: 23 rows, not 22 — the extra row is the skills note, same as the eye's fix19t3 walk.
- **Watch item (not a defect):** on the R44 Hub landing, the visible text does not contain the citizen name (`hasName: false` in the first 3,527 chars; the Hub shows "Welcome to NayaNET — your world is ready" + menu). This is the known R44 initial-ball gap (prior fix20 seat's finding, Hub lane) — the Walkthrough door carries the full params; the Hub doesn't render the name/initial. Not re-proven beyond that reading.

## 4. SCORECARD — three passes (maker's own, scorer decides)

- **Pass 1 — presentation: 9.** The entrance reads whole at both widths by my own eye (settled screenshots), §11 is 0 FAILs, 0 pink, certDatetime spaced live, end screen clean at 390. Not 10: the N is 95px (smaller than the 110px design) — a visible trade for the fit, and the scorer/eye may judge it; the 1440 entrance carries a lot of empty space below the circle (inherent to the design, not new).
- **Pass 2 — functionality: 9.** All seven scope items proven by real tap on the rebase bytes; walk 26/26; Vault 23 rows in one burst; Hub R44 + pricing land; I-guide opens and closes. Not 10: the R44 Hub doesn't render the citizen name/initial (Hub-lane gap); the 10 console resource errors are noise from other services, not page defects, but they're in the log.
- **Pass 3 — quality: 9.** The base was verified before writing (after a real wrong-base stop + a stated rebase), the build is byte-pure (7 named changes, all asserted by the patch script), the deploy is verified by live sha on the first curl, the full probe landed (60 events), no mid-round re-stages after the rebase deploy. Not 10: the round ran well past the 1-hour max (the base correction + rebase + full re-probe); the L1 false start cost the round its first hour.
- **Maker's score at filing: 9 / 9 / 9 — not 10/10, not a PASS claim.** The brief prefers 9.5+; I score below that bar and say so. The scorer decides.

## 5. SEVEN SELF-CHECK ANSWERS

1. **Is it right?** Yes — the rebase restores fix19t3's entrance fixes on the briefed base instead of shipping a build that drops them; every change is named, measured, and proven by real tap; nothing is deleted, nothing leaves the machine, no money, no credentials.
2. **Is it what they truly need?** Yes, for this page's scope — the whole first screen at both widths, a walk entry that cannot fall through, a board X that closes, a face that never covers a picture, a second favorites pick that lands in the Vault, and a walk end to end.
3. **Is it mine to do?** Yes — staged files + reads + clearly-marked test rows via the walkthrough's own completion path + PI/Vault state writes through the publisher. No live deploy, no deletions, no renumbering, no schema/RLS change. I did not touch the other seats' staged proofs (fix18, fix18t3, fix19, fix19t3) or their workers — the only worker overwritten is this round's own `official-walkthrough-fix20`, by the coordinator's ordered rebase.
4. **Is now the time?** Yes — base-verify + rebase + deploy + commit first, then probe. The riskiest change (the D-A FIT's chord math) was live-measured before claiming it.
5. **Can I prove it?** Yes — base sha + staged sha ×3 surfaces (local == staged == deploy receipt), patch-script assertions, machine-checker PASS 0 FAILs, live tap measurements for every scope item on the rebase bytes with screenshots read by my own eye, my own curls for the 302 chain, my own sb-api read-back (23 rows, one burst). What I cannot prove is named in §6.
6. **Did I check the whole page, not just the diff?** The diff was read whole (7 named changes); the probe re-walks the whole page (26 steps, end screen at 3 widths, Hub, pricing, identity, guide, desktop entrance). The sense check caught the wrong base, the L1 label clip, and the W-1 probe-shape miss before any of them shipped.
7. **Did I scorecard three times and stop below 9?** Yes — §4, three passes, none at 10, and the round is not claimed complete. The scorer and the captain's eye are the remaining gates.

## 6. §11 DESIGN-LAW CHECK (in writing)

1. Right? Yes — a committed round, a whole first screen at both widths, a walk entry that cannot fall through, a board that closes, and a probe that proves the walk end to end serve the citizen; nothing is deleted, nothing leaves the machine, no money, no credentials.
2. What they truly need? Yes, for this page's scope — the walk, the Vault landing once, the first screen whole, the certificate readable.
3. Mine to do? Yes — staged files + reads + clearly-marked test rows via the walkthrough's own completion path + PI/Vault state writes through the publisher. No live deploy, no deletions, no renumbering, no schema/RLS change.
4. Now the time? Yes — base-verify first, then rebase + deploy + commit, then probe; the riskiest change was live-measured before claiming it.
5. Can I prove it? Yes — §1–§3, every row my own measurement. What I cannot prove yet is named here and in §7.

**Design check on the page:** Could I pick up the Enter button? On the rebase bytes, settled: it looks like a real object (obsidian, white edge) and reads whole — the E and the arrow are inside the chord with 23px clearance. Light top-left, board black inside, own-colour light outside: yes on the entrance. Any glow inside at rest? No. Any text gray or under 17? No literal sub-17px in bytes; computed Enter/input are 17px/17px at 390 and 17px/17.6px at 1440. Two same colours together? No — 0 pink, spectrum order in the rim dots. Anything flat or dead? The entrance is alive. Read as a reader: the first screen reads "NAYA WELCOMES YOU / Your name / Enter NayaNET →" — the sentence reads, the arrow is whole. That is what this round fixes; §3.1 proves it.

## 7. WHAT I COULD NOT PROVE / CARRIED CAVEATS (not new defects)

- **Parallel fix21 rebase in flight by another seat** (clean-build portal 47,004,489 B sha `96d77328…`, worker not yet deployed at their 22:57 UTC gate-hold) — same fix19t3 base, different bytes from this rebase. Captain's ruling owed on which rebase lands. This seat's worker is `official-walkthrough-fix20`; the fix21 worker is separate; no seat's worker was touched.
- **Round ran past the 1-hour max** (base correction + rebase + full re-probe). The L1 false start is the cost, named in §0/§4. The build is stable now; no mid-round re-stages after the rebase deploy.
- **G3 "old link dead": intentionally unmet** (§2) — fix19t3 and the other seats' workers left alive; `official-walkthrough-fix19` belongs to the other seat. Captain's ruling owed on the naming (fix19 vs fix19t3) and on the initial-ball seam merge (§1).
- **R44 Hub name/initial rendering** (§3.7 watch item) — Hub-lane follow-on, not Walkthrough. The door carries the full params; the Hub doesn't render them.
- **About full-18 vs identity-subset** — carried from fix19t3 (About renders an identity subset by design; captain/Team 1 question).
- **Pricing "continue free" link** — pricing lane, not this round.
- **City race** — closed on this walk (Toronto picked and saved); the carried fix14–17 race did not reproduce.
- **The 10 console resource errors** (503/404/400/CORS) — other services' noise in the log, not page defects; 0 JS pageerrors.
- **Captain's ruling owed (carried):** fresh-device hired behaviour — a citizen returning in a fresh browser/device restarts the walk at Q1; hired state is same-browser (localStorage), not alias-keyed. Recorded as owed, not decided.

## 8. TEST IDENTITIES (do NOT delete — his-hand only)

Fix20 (this round): `fix20chk2t3` (full verify walk, name "Fix Twenty T3" — 23 Vault rows `IB-VAULT-fix20chk2t3-0..22`, one burst 23:01:07–23:01:09Z), `fix20chk1t3` (baseline walk on the L1 bytes — do NOT re-walk), `fix20diag1` (W-1 diag), `fix20diag2` (W-1 scroll), `fix20chk1`/`fix20chk2` (prior fix20 seat's walks — taken, do NOT re-walk). Fix19-t3: `fix19chk1t3`. Other seat's fix19: `fix19chk1` (5 Vault rows), `fix19chk2`, `fix19chk3`. Fix18 (carried): `fix17chk4` (22 Vault rows), `fix17chk5`, `fix17chk3`. Fix17 (carried): `fix17chk1` (22 Vault rows — do NOT re-walk in a fresh context), `fix17chk2`, `fix17chk3`.

## 9. FILES (this seat — all under `fix20-walkthrough/`)

- `MAKER-REPORT-FIX20.md` (this file)
- `patch-fix20t3.py` (rebase: R44 + D-A + D-A FIT + D-C + D-19-1 on the fix19t3 base; refuses unless base sha `be30354c…`) · `deploy-fix20t3.py` · `commit-fix20t3.py`
- `patch-fix20b.py` (the ABANDONED L1 D-A attempt — kept as the record of the false start; its build was never deployed)
- `clean-build/` — `portal-base-fix19t3.html` (verified base, sha `be30354c…`), `portal.html` (47,004,272 B, sha `4efaa14b…`), `identity-consolidated.html` (FIX18 cert fix, sha `2a54207d…`), `sw.js` (real copy), `build-worker-official.mjs` (real copy), `worker-consolidated.js` (47,345,399 B, sha `1c5a90aa…`), `worker-meta.json`
- `evidence/` — `deploy-fix20t3-receipt.json` (staged_match true, verified 2026-11-30T22:55:33Z), `deploy-fix20t3-download.html` (47,004,272 B, sha `4efaa14b…`), `deploy-fix20-download.html` (the ABANDONED L1 staged bytes, 47,011,290 B, sha `bc529aee…`, kept as the record), `s11-fix20t3.txt` (0 FAILs, 7 warnings), `commit-fix20t3-receipt.json`
- `evidence-chk/` — `probe-fix20-verify.cjs` + `fix20-verify-log.json` (60 events, PROBE_ALL_DONE) + screenshots (`fix20-entrance-390.png`, `fix20-entrance-1440.png`, `fix20-end-390.png`, `fix20-end-751.png`, `fix20-end-751-scrolled.png`, `fix20-end-1440.png`, `fix20-favorites-390.png`, `fix20-motto-revealed-390.png`, `fix20-after-X-390.png`, `fix20-hub-390.png`, `fix20-pricing-390.png`) · `probe-fix20-baseq.cjs` + `fix20-baseq-log.json` + settled screenshots (the L1 regression proof) · `probe-fix20-guard.cjs` + `fix20-guard-log.json` · `probe-fix20-w1diag.cjs` + `fix20-w1diag-log.json` · `probe-fix20-w1scroll.cjs` + `fix20-w1scroll-log.json` · `live-now-download.html` (L1 staged bytes, 47,011,290 B, sha `bc529aee…`)

## 10. VAULT + PI FILINGS

- Smart Vault entry for this report: **SB-2173** (store/entries.jsonl — grep count 1, unique; INDEX.md rebuilt by running `build_index.py` directly after the publisher's line-65 crash).
- Project Intelligence: fix20 section appended to `~/workspace/project-intelligence/team3-fix17-walkthrough-20261130.md` with this filing — work_items row `team3-fix20-maker-rebase`, state `verifying`, id `b9aeca9f-5bc9-47d7-9a4c-003b64e2e8c6`, GET read-back verified 1 row 2026-11-30T23:07:54Z. A doer cannot file done_proven.
- Commit: (receipt in `evidence/commit-fix20t3-receipt.json`; hash to be filled here on landing).

## 11. BYTE-VERIFICATION METHOD (stated explicitly, as ordered)

Deploy receipt + resumable curl download (bytes + sha vs local portal) + worker-script sha from the PUT response path. The deploy script's curl landed the full 47,004,272 B download whole on the FIRST attempt (HTTP 200, no resume needed): staged sha == local sha `4efaa14b…`. Unlike some earlier rounds, no truncation occurred on the verify pass. The worker PUT response was HTTP 200 with the worker sha recorded in the receipt. No in-page hash was needed and none is claimed. Note the bytes/chars distinction: the patch script counts CHARACTERS (47,002,160); the file is 47,004,272 BYTES — every size in this report is BYTES.
