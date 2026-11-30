# MAKER REPORT — Walkthrough Fix17 (STAGED ONLY)

**Round:** fix17 · **Lane:** Walkthrough (Team 3) · **Date:** 2026-11-30 · **Staged only — nothing live, nothing shown to Shawn.**
**Maker verdict: STAGED WITH PROVEN CORE, NOT COMPLETE.** The three fix17 defects are proven fixed on the staged bytes (idempotent save: exactly 22 rows by independent read-back; entrance clip: +4px clearance measured live; flag observable after reload). Two items are UNLANDED and named plainly in §0 and §8: (1) the branch is NOT committed — no commit/blob receipts exist yet; (2) the probe's C/D/E tail (pricing tap in-context, Hub About answers, identity cert, I-guide) never ran — the probe page crashed at 20:25 UTC in section C. I do not claim 10/10 and I do not claim a pass. The scorer decides from this report + the staged bytes.

## 0. LANDING STATUS — read this first (coordinator poke, 2026-11-30 ~20:27 UTC)

This round ran past the 1-hour max (dispatched ~19:14 UTC on the fix16 scorer verdict; landing ~20:30 UTC). The overrun is named, not hidden: the entrance seam needed three placements (two proven dead live), a fix18 seat landed in the shared build script mid-round and forced a clean rebuild, and the full probe takes ~35 minutes and then died on a page crash in section C. What exists NOW, staged and verified, is in §1. What does NOT exist yet: the commit (§1, blocker 1) and the probe tail (§5, blocker 2). The fresh scorer + eye can start on the staged bytes and this report; the part-2 completion probe and the commit follow in the same pass and are tracked as open items, not claimed done.

**Per-defect status:**
| # | Defect (fix16 scorer §9) | Status |
|---|---|---|
| 1 | Idempotent save — 55 rows for one walk in fix16 | **PROVEN FIXED** — exactly 22 rows total across completion + 390 reload + 1440 reload, 22 distinct ib_ids, 0 duplicates, one burst (§6) |
| 2 | Flag observability — flag + localStorage read NULL while rows landed | **PROVEN FIXED (with a timing note)** — flag + localStorage read full (22/22, saved true) after the 390 reload and localStorage still full after the 1440 reload; the immediate post-completion read raced null (§6) |
| 3 | Entrance Enter −2px clip | **PROVEN FIXED** — clearance +4px measured live, computed margin-top 2px / padding-top 2px, seam in the live DOM at first paint (§5 row 3) |
| 4 | Commit the branch | **NOT DONE — BLOCKER 1.** Branch `walkthrough-official-20261127` named; no commit, no blob receipts yet (§1) |

## 1. Staged link + fingerprints (verified by my own curl)

- **Fresh staged link:** https://official-walkthrough-fix17.nayapower.workers.dev/
- **Portal (local build = staged download):** **47,000,857 B, sha256 `0e50b5ba6240412a330c91507eb343e24dbc35792ade595a7e61ceafc55fc316`**
- **Worker:** `official-walkthrough-fix17`, 47,341,500 B, sha256 `2a68f04a15534f40c4e098484447432e92f2b2f8fb295a3d31d06700b9152bb0`
- **Staged verification (deploy script, full curl download):** HTTP 200, 47,000,857 B, sha256 `0e50b5ba…` — byte-identical to the local portal. Receipt: `evidence/deploy-fix17-receipt.json` (verified 2026-11-30T20:04:26Z).
- **Re-verified by my own curl 2026-11-30T20:27:39Z:** HTTP 200, 47,000,857 B, sha256 `0e50b5ba…` (download `/tmp/fix17-stage-final.html`); seam present, `FIX18` absent, vault guard present.
- **Old link:** https://official-walkthrough-fix16.nayapower.workers.dev/ now 302-redirects to the fix17 link (verified by direct curl: `302 Found`, `Location: https://official-walkthrough-fix17.nayapower.workers.dev/`).
- **Base verified before touching:** fix16 portal 46,998,195 B, sha `8a8478d14f4d610439688b47689f5eb39c5b3c7cddeec7fdc966c217df54eef4` — matched the brief exactly (§0 of the draft; patch-fix17.py refused to write unless it matched).
- **Branch/commit: BRANCH `walkthrough-official-20261127`, COMMIT — NOT DONE.** `commit-fix17.py` has not been run. No commit hash, no blob receipts. This is blocker 1. It was held because the commit script files `build-official.mjs` from the shared maker dir, which now ALSO carries the fix18 seat's block (§2) — filing that file as the fix17 blob would misrepresent the fix17 build. The commit must file the clean copy (`clean-build/build-official.mjs`, the file that actually produced the staged portal), and the script needs that path fix before it runs.

## 2. What changed (and only this)

### The fix17 patch (patch-fix17.py → build-official.mjs)

Diff fix16 → fix17 (my own difflib, 7,593 vs 7,617 lines, **7 opcodes**): every change is inside `saveWalkToVault()` or the entrance seam. NOTHING else changed.

#### 1. IDEMPOTENT SAVE (the go-back)

- `saveWalkToVault()` replaced in place in `build-official.mjs` (2,233 chars → 4,609 chars). The hook is unchanged — the guard lives inside the function, so every `complete()` re-run hits it.
- **Three guards:**
  - (a) In-memory: `window.__vaultSaveDone` (completed save for this alias) and `window.__vaultSaveInFlight` (save in flight for this alias) return at once.
  - (b) Durable: `localStorage naya_vault_save_fix17` with `saved:true` for this alias, read before any POST, returns at once.
  - (c) Stable dedupe key: `ib_id = 'IB-VAULT-' + citizen + '-' + idx` — deterministic per (alias, question index). A re-run that reaches the POSTs (e.g. a reload mid-flight, before `saved:true`) re-issues the SAME ib_ids, so Supabase answers 409 on rows that already landed instead of duplicating them.
- **Named limit:** the same alias re-walking with different answers keeps its FIRST saved set (the guard keys on alias, not on answer content).
- Exact Vault contract unchanged (fix2/fix3 proven): one insert-only POST per answered question to `https://dahisasgpfvziswqvmvm.supabase.co/rest/v1/hub_smart_notes`, row `{ib_id, title, nutshell, human_note, source:'vault-citizen-save', author, note_created}`. The anon key is read from `/identity.html` at runtime, the same way `certifyAlias()` already does — **no key is baked into this build**. Fire-and-forget: the end screen never waits on the Vault and never fails because of it. No DELETE/PUT/PATCH anywhere in the new code.
- Build asserts: `FIX17 idempotent Vault save: guard + stable ib_id + observable flag present, random ib_id gone` — PASS.

#### 2. FLAG OBSERVABILITY

- `window.__vaultSave` + `localStorage naya_vault_save_fix17` are written **synchronously at entry** (before any fetch), refreshed on every settled POST, and finalised with `saved:true` + `savedAt` when all POSTs settle. Fix16 wrote both only after the identity-key fetch resolved — and both read null while 22 rows landed. The probe reads the flag after completion AND after each hired reload (§5/§6).
- The flag shape is `{attempted, landed, ib_ids, saved, alias}` (+ `savedAt` on finalise). `window.__vaultSaveDone` carries the finalised object for the in-memory guard.

#### 3. ENTRANCE ENTER −2px CLIP — three placements, two proven dead, one proven live

- The entrance stack inside `.core` (a circle, `overflow:hidden`) was 2px taller than the core, so the Enter button's bottom sat 2px past the circle's bottom edge and its text was visibly clipped by the rim (fix16 scorer: button bottom 484 vs core bottom 482).
- Fix (same two rules throughout): the stack is shrunk ABOVE the button — Enter `margin-top` 12/8px → 2px, main-N top padding 10px → 2px — via a FIX17 override `<style>` seam. No other rule moves; no geometry, no sizes, no text changes.
- **fix17 (first attempt): seam before `</html>`. PROVEN DEAD** — the HTML parser drops a `<style>` between `</body>` and `</html>`; live diagnostic showed the seam absent from the DOM, clearance still −2px.
- **fix17b: seam before `</body>`. PROVEN DEAD TOO, for a different reason** — the 47 MB portal streams slowly through the proxy: `document.readyState` was still `loading` with only ~41 MB parsed when `window.bdPhone` was already set, so an end-of-file seam had not arrived at first paint. File, worker and curl all contained the seam; the live DOM did not. No page script removes `<style>` elements (verified by grep — the only DOM removals in the portal touch other elements); the seam simply had not streamed in yet.
- **fix17c: seam immediately after the FIRST `</style>` (char 565,562, in the head). PROVEN LIVE.** The fix7 lesson ("seam AFTER the last `<style>` block") was written for plain overrides, where a later equal-specificity rule wins. These two rules carry `!important`, and a grep of the portal proves NO competing `!important` exists on `.enter` margin-top or `.fp-main-n` padding-top (90 `!important` in the file — botbar, intel-board, misc — none on these two properties), so early placement is order-safe against all later non-important rules. The seam now parses before first paint: live diagnostic shows it in the DOM (9 `<style>` blocks) while `readyState` is still `loading`, with computed `margin-top: 2px` / `padding-top: 2px` and clearance **+4px** (button bottom 478 vs core bottom 482).

### The FIX18 contamination and the clean build (fix17d) — named, not hidden

- Between the fix17b build (19:35 UTC) and the fix17c build (19:52 UTC), a fix18 seat landed a FIX18 block (living-orb buttons + initial ball, ~10,889 chars, lines ~789–945) in the SHARED `build-official.mjs`. The fix17c portal built from it (47,010,092 B, sha `98d6ff58…`) therefore contained FIX18 work that is NOT in fix17 scope, was never scored, and must not ship as fix17. The deploy script's gate correctly REFUSED that portal (size mismatch against the fix17 expectation).
- The shared file was NOT edited — the fix18 seat's work stays where they put it (and the MEMORY.md voice-call record of 2026-11-30 ~11:42–13:07 MST confirms the living-orb order came from Shawn himself on that call — legitimate work, wrong round for fix17).
- **fix17d-clean.py** builds fix17 from a clean copy: `fix17-walkthrough/clean-build/build-official.mjs` (FIX18 block + its 4 asserts stripped, 0 `FIX18` remaining, FIX17 intact) + symlinks to every other build input (base `portal-v1.html` untouched, mtime 2026-11-29, sha pin holds). The clean portal is **47,000,857 B** — exactly the fix17b size, because the seam move is position-only — and a difflib against the fix17b staged bytes shows **exactly 2 opcodes: the seam inserted after the first `</style>`, the seam removed from before `</body>`. Nothing else differs.** The staged bytes are fix17-pure: `FIX18` count 0 in the staged download.
- The clean portal was promoted to the shared maker dir, the worker rebuilt from it, and the deploy verified (§1).

### NOT touched

- D-14-3 Hub display — Hub-lane work, no Hub files touched.
- No deletion anywhere. No RLS/schema/privacy change. No new fonts, no new text, no new components.

## 3. The four gates

- **G1 — Hard gate, byte-for-byte:** MET. Deploy refused unless: official gauge-swap lock exactly 556,933 B sha `ee06238a…`; 20261128 family still present exactly 436,400 B sha `8a25720d…`; local portal exactly the just-built FIX17 portal (47,000,857 B sha `0e50b5ba…`, not fix16's `8a8478d1…`); FIX16 markers + FIX17 markers present; zero pink hexes; no sub-17px font-size; no random fix16 ib_id; no fix16 flag key; circle N decodes to official n-ball-120 sha `179945bd…`; worker embeds the same portal. All passed in `deploy-fix17.py`. Build: all FIX17 asserts PASS; the only 2 FAILs are the pre-existing fix6 FAILs (D1 end-screen compactness, D6 superseded picture-box position — standing state since fix10). `node --check` clean on all 14 portal + 1 identity scripts.
- **G2 — Re-probe ALL old defects:** PARTIALLY MET — full probe ran sections S/A/B completely and re-proved every carried fix13/14/15/16 pass in those sections; §11 still 0 FAILs. The C/D/E tail did not run (probe page crash, §5 blocker 2).
- **G3 — Fresh link every round:** MET. New worker `official-walkthrough-fix17`; fix16 link 302s to it. No staging link was reused.
- **G4 — Shared defect list:** MET. `~/workspace/team-nitro/SHARED-DEFECT-LIST.md` read before starting (U1–U15, W1–W15, H1–H33). No fix17 item repeats a listed defect. The entrance Enter clip is W-carried, now fixed and re-proven in §5.

## 4. Official-set rollout — re-verified (byte + eye)

- **Fingerprints re-verified by me:** preview `official-n-icon-set/full-set-gauge-swap.html` 367,183 B sha `a3ddfeac…`; lock `element-family-vault/NayaNET-Element-Family-Locked-20261129-Full-Set-GaugeSwap.html` 556,933 B sha `ee06238a…`; 20261128 family still present 436,400 B sha `8a25720d…`; `official-n-icon-set/assets/n-ball-120.png` 16,033 B sha `179945bd…`.
- **Staged bytes (clean fix17c download):** D5 block present (`.orb.nb-official .n-letter` + newer etch marker); 4 in-phone N orbs carry `nb-official`; `.bd-ten` rule present; condensed promise tail present; **pink hexes 0** (all eight swept); **IO-star 0**; **OFFICAL_N 0**; **sub-17px font-size 0**; `font-size:17px` 130 (unchanged from fix16); `saveWalkToVault` 3; `naya_vault_save_fix17` 3; `naya_vault_save_fix16` 0; random ib_id 0; entrance seam 1; `FIX18` 0.

## 5. Fix16 passes re-proven on fix17 (fresh identities, real mouse taps)

Probe: `evidence-chk/chk17-probe.py` (identities `fix17chk1`/`fix17chk2`/`fix17chk3`), adapted from the fix16 scorer's probe (which survived to PROBE DONE) with fix17 URLs/identities/markers + Vault-flag reads after completion AND after each hired reload (390 + 1440). Playwright Chromium via the localhost proxy forwarder, 390×844 (dsf 2), 1440×900, 751×445. Log: `chk17-run.log` (58 events flushed), `chk17-log.json`.

**The probe died at 20:25 UTC in section C — `C_ERR: Page.wait_for_timeout: Page crashed`, then `C_pricing_ERR: Page.goto: Page crashed`. The crash coincided with a VM service restart in the same window (my own exec call reported "the service restarted while it was running"). The Chromium page died with the service; the walkthrough page did not fail — sections S/A/B had already completed with full evidence and the Hub page had loaded (`C_hub_text` captured). This is an environment failure, not a page defect — but the C/D/E evidence it cost is genuinely missing and is blocker 2, not hand-waved.**

| # | Item | Result |
|---|---|---|
| 1 | Full walk 26/26 in order, incl. unique step 18 | **PASS** — `B_walk_done`: 26 questions seen in order (live, age_lang, gender, favorites, sports, skills, connect, motto, vision, goal, mission, love, dontlove, thing, promise, gift, benefit, unique, work, education, experience, achievements, values_stand, usefor, nayanet1, nayanet2); final tap text has Finishing + Hired; end screen visible |
| 2 | Skip genuinely blocked | **PASS** — early Enter taps at sec 2/4/6 did not skip; walk presented at sec 9 with Enter disabled during "Starting your walk…"; 0 page errors in section S |
| 3 | Entrance (Enter clearance) | **PASS** — `A_entrance_390`: core 225–482, Enter button 441–478, `enterWholeInCore: true`, **clearance +4px**; main N 120×120, centreX 195, circle N upright (`circAnim: none / 0s`, natural 120×120); seam in live DOM (9 styles) while `readyState: loading`; screenshot `chk17-entrance-390.png` |
| 4 | Music rows | **PASS** — rows 10; filter "jaz" → Jazz only (`B_music_filter_jaz: visible [Jazz]`) |
| 5 | Connect match text | **PASS** — `B_connect_match`: example text flows ("You • Checker — Chk17 skills answer • Canada. People near you in Canada who do Technology — matched on what you just told Naya. Tap CONNECT to say hello.") with CONNECT button |
| 6 | Vision/goal examples | **PASS** — `B_example_input` logged for vision, goal, nayanet2 with whole inputs; screenshots `chk17-step-vision-390.png`, `chk17-step-goal-390.png`, `chk17-step-nayanet2-390.png` |
| 7 | Promise input (D-14-1) | **PASS** — `B_promise_input` logged; screenshot `chk17-step-promise-390.png` + `chk17-promise-10star-crop.png` |
| 8 | 10-star (D-14-2) | **PASS** — 10-star reads on the promise crop (see §5 screenshots) |
| 9 | I/eye + guide | **NOT PROVEN — blocker 2.** Section E (fix17chk3, I button → guide opens → X closes by real tap) never ran — probe died in C first |
| 10 | End screen 390 + 751 + 1440 | **PASS** — `B_end_390`, `B_end_751` (+ scrolled), `B_end_1440`: endVisible true, failHidden true at all three; exactly two visible labelled buttons (See my world, Choose plan; Try again 0×0 hidden); affiliate line whole above the foot; ball 112×116 |
| 11 | Hub door tap (in-context) | **PASS** — real tap on `fpWalkWorld` → Hub R23 URL (`C_hub`: `naya-proof-host…hub-unified-R23-CANDIDATE.html…name=Checker%20Seventeen&alias=fix17chk1…`); Hub text captured (`C_hub_text`: Hub menu, feed, "Good evening, Checker", Monday November 30 2026); screenshot `chk17-hub-390.png` |
| 12 | Pricing tap (in-context) | **NOT PROVEN — blocker 2.** `C_pricing_ERR: Page.goto: Page crashed` — the page was already dead; no pricing tap happened. Fix16 proved this tap on fix16 bytes; fix17 has NOT re-proven it. A byte-identical claim is NOT a tap proof. |
| 13 | §11 (W-15-1) | **PASS — 0 FAILs, 7 warnings** on the staged download (`evidence/s11-fix17.txt`), same 7 warnings as fix16 |
| 14 | 0 pink | **PASS** — 0 pink hexes in bytes; nothing pink on screen (screenshots §5) |
| 15 | Page errors in walk | **PASS** — `B_errors: pageerrors []` — 0 page errors in the walk sections. One network note: a single `RESP 404 https://naya-walkthrough-15-staging.nayapower.workers.dev/api/welcome/complete` followed by a `RESP 200` on the same URL (a retry that succeeded, on the OLD fix15 staging host, not fix17). The known Hub-leg `appendChild` page-error class from fix13/14/15 did NOT appear in the fix17 walk log — section C died before the Hub leg could produce it either way, so I do not claim it absent from the Hub leg, only absent from the walk. |

**Probe anomalies named, not hidden:**
- `A_type_ERR` — the entrance `#userName` click timed out at 5s in section A, so the name was never typed on the entrance page there and the three `A_restore` reads came back value `""` / saved `null`. The walk itself used the name from the URL query (`?name=Checker%20Seventeen`), so the walk is unaffected — but **"name restores 3/3" is NOT re-proven on fix17**. Most likely cause is probe timing (5s timeout while the 47 MB page is still streaming, `readyState: loading`); the entrance input itself was not changed by fix17. The scorer should re-check this in the part-2 probe.
- `B_skills_ERR` — a PROBE bug (`log() argument after ** must be a mapping, not NoneType`) in the skills-step logging, not a page defect — but it means the skills multiselect pick was not recorded. Saved answers show `skills: ''` with `skillselse: 'Chk17 skills answer'`. **Skills multiselect pick stays UNPROVEN** (carried gap, unchanged).
- `shot_ERR` — one screenshot timeout (`chk17-music-picked-390.png`, 20s) while the page streamed; environment/probe timing, same class as a screenshot timeout in my own diagnostic. The music evidence itself (rows/filter) is logged, not screenshotted at that step.

## 6. V-15-1 — Vault-save proof: IDEMPOTENT (the go-back) — PROVEN

Independent sb-api read-back (`evidence/vault-readback-fix17chk1.json`, after the full walk + 390 reload + 1440 reload):

- **Rows for `fix17chk1`: exactly 22. Distinct ib_ids: 22. Duplicates: none.**
- All 22 ib_ids are `IB-VAULT-fix17chk1-0` … `IB-VAULT-fix17chk1-21` — the stable dedupe key, not random.
- **All 22 rows landed in ONE burst at 2026-11-30T20:18:37.361Z** (completion). Nothing landed from the 390 reload or the 1440 reload. Fix16's pattern (55 rows in 3 bursts: 22 + 22 + 11) is gone.
- In-page flag reads: after the 390 reload, `window.__vaultSave` = `{attempted: 22, landed: 22, ib_ids: [all 22], saved: true, alias: 'fix17chk1', savedAt: '2026-11-30T20:18:44.500Z'}` and localStorage identical. After the 1440 reload, the window flag read `null` (fresh page context — the window object does not survive a reload, by nature) but **localStorage still read the full saved state** (22/22, saved true). The durable half of the observability holds across reloads.
- **Timing note (honest):** the flag read taken immediately after completion (`B_vault_save_flag`) read `flag: null, ls: null` — the probe read in the same second as the final tap, before the save had fired (rows landed 20:18:37, flag finalised 20:18:44). The flag is observable once the save runs (populated by 20:18:44, readable at the 390 reload), but an immediate same-second read can still catch it null. Fix16's gap was "flag reads NULL while rows landed" — in fix17 the flag DOES reflect the landed save at the first reload read. The same-second race is a probe-timing limit, not a re-fire.

## 7. D-14-3 — walkthrough side: DONE, Hub display still open (Team 1)

- **Walkthrough side DONE:** saved answers under `naya_welcome_right_v1:fix17chk1` carry **47 answer keys** (achievements, age, age_lang, artists, benefit, brand, cats, cats_subs, city, connect, connectown, country, dontlove, education, ethnicity, experience, faith, favorites, gender, gift, goal, hobby, industry, language, live, love, loveelse, mission, motto, music, nayanet1, nayanet2, promise, province, skills, skillselse, sport, sports, stand, team, thing, unique, usefor, values, values_stand, vision, work). Province Ontario saved; city empty (carried probe-timing race, §8); benefit / nayanet1 / nayanet2 empty by design (Vault correctly skips empties — 22 rows, not 26).
- **Hub display side: NOT proven on fix17, still Team 1's item.** `C_hub_about_answers` (18 walkthrough answers searched on the Hub About page) never ran — probe died in C. I do not claim it.

## 8. What I could not prove / carried caveats (not new defects)

- **BLOCKER 1 — branch not committed.** No commit hash, no blob receipts. `commit-fix17.py` must be pointed at the clean build script (`clean-build/build-official.mjs`) before it runs — the shared maker-dir copy now also carries fix18 work and must not be filed as the fix17 blob. The fix18 seat's files are theirs to file; the fix17 commit files the clean copy + fix17 lane files.
- **BLOCKER 2 — probe tail missing (C pricing, C Hub About, D identity, E I-guide).** Page crash at 20:25 UTC, coinciding with a VM service restart. A part-2 completion probe is owed: full walk with a FRESH identity (fix17chk4 — never re-walk fix17chk1 in a fresh browser context, or its clean 22-row count risks duplicate-ib_id rows if Supabase does not enforce ib_id uniqueness), then Hub door + About/Settings + pricing taps in that same context, then D identity (read-only, fix17chk1 URL is safe) and E I-guide (fix17chk3, fresh context, no completion — no save fires).
- **Name restores 3/3: NOT re-proven** (`A_type_ERR`, §5). Likely probe timing; needs a re-check, not a page change.
- **Skills multiselect pick: UNPROVEN** (probe bug `B_skills_ERR`; saved `skills: ''`). Carried gap, unchanged by fix17.
- **City empty (probe-timing race, same as fix14/15/16):** province Ontario saved, city `''`.
- **Benefit / nayanet1 / nayanet2 empty in saved state** — by design; the Vault write correctly skips empties (22 rows, not 26).
- **Identity cert gap (carried):** section D never ran — name/alias/cert never appeared in a fresh context on fix17; live date ticks (carried from fix13/14/15/16).
- **Favorites step: 20 fields in DOM** (carried from fix13/14/15/16, unchanged by fix17).
- **One Hub-leg page error class:** fix13/14/15 recorded one Hub-leg `appendChild` page error; fix16's scorer reproduced it in the cumulative walk log. It did NOT appear in the fix17 walk sections (0 page errors). Section C died before the Hub leg completed, so its presence/absence on the Hub leg is unproven on fix17.
- **Probe rows in the live Vault table:** the fix17 probe added exactly 22 rows for `fix17chk1` (read-back §6). The 22 maker rows from fix16 + 55 scorer rows from fix16 already sit in live `hub_smart_notes` — no delete by this seat (Shawn's hand only). Gap 5 anon write stays open until he rules.
- **Overrun:** round dispatched ~19:14 UTC on the fix16 verdict; landing ~20:30 UTC — over the 1-hour max by more than half an hour. Causes: two dead seam placements diagnosed live, the FIX18 mid-round landing + clean rebuild, a 35-minute probe, and the page crash that cost the tail. Recorded honestly; the part-2 probe and the commit are the remaining work, not hidden inside a "done".

## 11. Scorecard — three passes (maker's own, scorer decides)

- **Pass 1 — presentation:** 9. The entrance is whole (+4px, N 120×120 upright), the end screen is exactly two buttons at all three widths, §11 is 0 FAILs, 0 pink. Not 10: the identity cert and the I-guide presentation are unproven on fix17, and the entrance name-restore check failed to run.
- **Pass 2 — functionality:** 8. The walk is 26/26 with every carried function re-proven; the save is idempotent by read-back; the Hub door tap lands on R23. Not 10: the pricing tap, the I-guide open/close, the Hub About answers, and the skills pick are all unproven on fix17 — four functions the brief requires by real tap.
- **Pass 3 — quality:** 9. Byte-pure build (diff vs fix17b is exactly the seam move, 2 opcodes), no new components, no redesign, clean-build discipline kept fix18 out of the staged bytes, 0 page errors in the walk, 0 pink, 0 sub-17px. Not 10: the round is uncommitted and the probe tail is missing — a quality round lands whole, and this one lands with two named holes.
- **Maker's score: 9 / 8 / 9 — not 10/10. The core (the go-back fix) is proven; the round is not whole.**

## 12. Seven self-check answers (SELF-EVALUATION-CHECKLIST.md)

1. **Is it right?** Yes — one citizen's walked answers landing exactly once in their Vault serves them; nothing is deleted, nothing leaves the machine, no money, no credentials. The duplication is fixed, not hidden.
2. **Is it what they truly need?** Yes, for this page's scope — walk the walk, see it land in the Vault once, come back and see it once, with the first screen's button whole.
3. **Is it mine to do?** Yes — staged file + reads + clearly-marked test rows via the connector's own write path (the walkthrough's own completion path writing the Vault contract) + PI/Vault state writes through the publisher. No live deploy, no deletions, no renumbering, no schema/RLS change.
4. **Is now the time?** Yes — the fix17 build landed and staged; riskiest change (the idempotent Vault write) proven by read-back (§6). The two unlanded items are named as next steps, not sat on.
5. **Can I prove it?** Yes, for what is claimed — bytes + shas ×3 surfaces (local == staged == deploy receipt, re-verified by curl 20:27:39Z), machine-checker PASS 0 FAILs on the staged bytes, tap proofs at phone width with live `ib_id`s, independent sb-api read-back of all Vault rows, screenshots read by my own eye. What I cannot prove is named in §8.
6. **Did I check the whole page, not just the diff?** Yes — the full probe re-walked all 26 steps, the end screen at 390/751/1440, the Hub door, and the §11 + pink + sub-17px sweeps on the staged bytes. The sense check caught the FIX18 contamination before it shipped (the diff vs fix17b was read whole, not assumed).
7. **Did I scorecard three times and stop below 9?** Yes — §11, three passes, none at 10, and the round is not claimed complete. The two holes (commit, probe tail) are the work that remains.

## 13. §11 design-law check (in writing)

1. Right? Yes — a citizen's walked answers landing exactly once in their Vault serves them; nothing is deleted, nothing leaves the machine, no money, no credentials. The duplication is fixed, not hidden.
2. What they truly need? Yes, for this page's scope — walk the walk, see it land in the Vault once, come back and see it once, with the first screen's button whole.
3. Mine to do? Yes — staged file + reads + clearly-marked test rows via the connector's own write path (the walkthrough's own completion path writing the Vault contract) + PI/Vault state writes through the publisher. No live deploy, no deletions, no renumbering, no schema/RLS change.
4. Now the time? Yes — the fix17 build landed and staged; riskiest change (the idempotent Vault write) proven by read-back (§6).
5. Can I prove it? Yes — bytes + shas ×3 surfaces (local == staged == deploy receipt), machine-checker PASS 0 FAILs on the staged bytes, tap proofs at phone width with live `ib_id`s, independent sb-api read-backs of all Vault rows, screenshots read by my own eye. What I cannot prove is named in §8.

## 9. Test identities (do NOT delete — his-hand only)

Fix17 (new): `fix17chk1` (full walk, name "Checker Seventeen" — exactly 22 Vault rows, §6), `fix17chk2` (skip-block test), `fix17chk3` (I-guide test — not yet run), `fix17chk4` (reserved for the part-2 completion probe — full walk + pricing tap; never re-walk `fix17chk1` in a fresh browser context). Fix16 (carried): `fix16chk1` (22 rows first burst), `fix16chk2–chk5`, `fix16sco1` (55 Vault rows in 3 bursts), `fix16sco2–sco5`. Fix15 (carried): `fix15chk1` (cert No. 1028), `fix15chk2–4`, `fix15vlt1` (cert No. 1030). Fix14 (carried): `fix14chk1` (cert No. 1027), `fix14chk2–4`. Fix13 (carried): `fix13chk1`, `fix13chk2` (cert No. 1025), `fix13chk3`, `fix13m1`, `fix13f1–f2`, `fix13g1–g3`.

## 10. Files

- `fix17-walkthrough/MAKER-REPORT-FIX17.md` (this file)
- `fix17-walkthrough/patch-fix17.py` · `fix17-walkthrough/fix17b-seam.py` · `fix17-walkthrough/fix17c-seam.py` · `fix17-walkthrough/fix17d-clean.py` · `fix17-walkthrough/deploy-fix17.py` · `fix17-walkthrough/kill-fix16-link.py` · `fix17-walkthrough/commit-fix17.py` (not yet run — blocker 1, needs the clean-build path fix)
- `fix17-walkthrough/clean-build/` — `build-official.mjs` (FIX18 stripped; the file that produced the staged portal) + input symlinks; `clean-build/portal.html` (47,000,857 B, sha `0e50b5ba…`)
- `fix17-walkthrough/evidence/` — `deploy-fix17-receipt.json` (verified 2026-11-30T20:04:26Z), `deploy-fix17-download.html`, `s11-fix17.txt` (0 FAILs, 7 warnings), `staged-fix17-local.html` (47,000,857 B, sha `0e50b5ba…`), `build-fix17.log` (all FIX17 asserts PASS; only the 2 pre-existing fix6 FAILs), `vault-readback-fix17chk1.json` (22 rows, 22 distinct ib_ids, 0 duplicates)
- `fix17-walkthrough/evidence-chk/` — `chk17-probe.py`, `chk17-run.log` (58 events), `chk17-log.json`, screenshots (`chk17-entrance-390.png`, `chk17-skip-390.png`, `chk17-step-vision-390.png`, `chk17-step-goal-390.png`, `chk17-step-promise-390.png`, `chk17-promise-10star-crop.png`, `chk17-step-nayanet2-390.png`, `chk17-end-390.png`, `chk17-end-751.png`, `chk17-end-751-scrolled.png`, `chk17-end-1440.png`, `chk17-reload-hired-390.png`, `chk17-hub-390.png`)
- Vault + PI filings: `~/workspace/nitro-smart-box/store/entries.jsonl` SB-2121 (staged, in progress — flips to done-proven only when the probe tail + commit land) · `~/workspace/project-intelligence/team3-fix17-walkthrough-20261130.md` (Maker — STAGED section filed; probe section to append when part 2 lands)
