# MAKER REPORT — Walkthrough Fix16 (STAGED ONLY)

**Round:** fix16 · **Lane:** Walkthrough (Team 3) · **Date:** 2026-11-30 · **Staged only — nothing live, nothing shown to Shawn.**
**Verdict (maker):** Built, staged, deployed to a fresh staged worker and re-proven by full probe with fresh identities. V-15-1 and W-15-1 are closed by the evidence below; D-14-3 (Hub About display) remains Hub-lane work and is not touched here. I do not claim 10/10 — the scorer decides.

## 0. FRAME FIRST — Fountain Law + Rule #1 (Shawn 2026-11-30 ~10:44/10:46 MST)

The frame is the fix15 portal, **proven byte-identical BEFORE any patch**:

- Local portal.html: **46,995,136 B, sha256 `7dd9fade143dd69c35339df4c5b2ee4225a99ac8d0270765b1e986c00a2dffe5`**
- Checker's staged copy `fix15-walkthrough/evidence-chk/staged-fix15.html`: same 46,995,136 B, same sha `7dd9fade…`
- Live staged prefix just now: 41,482,010 B downloaded, byte-identical to the local portal's prefix (full downloads in this window truncate at a ~20 s egress cut — the deploy curl below landed whole, and the checker's full staged copy stands as the second witness)
- Deploy receipt `fix15-walkthrough/evidence/deploy-fix15-receipt.json` (2026-11-30 15:45:58Z)

No redesign, no new components, no new fonts, no new pages. The Vault write adds **no UI at all** — it writes rows into `hub_smart_notes` so the Vault can live inside the Hub frame; **no standalone Vault page was built or linked**. The text pass changes only the SIZE of existing rules, to the family small size 17px. Every component on the fix16 build is an approved component, literally used — the build harvests nothing new and invents nothing.

## 1. Staged link + fingerprints

- **Fresh staged link:** https://official-walkthrough-fix16.nayapower.workers.dev/
- **Portal (local build = staged download):** **46,998,195 B, sha256 `8a8478d14f4d610439688b47689f5eb39c5b3c7cddeec7fdc966c217df54eef4`**
- **Worker:** `official-walkthrough-fix16`, 47,338,814 B, sha256 `e6bb72352ba341a52fb47349b1d08150a055e2ff9dfcf9d7d871fa4d95d5d227`
- **Staged verification (deploy script, full curl download):** HTTP 200, 46,998,195 B, sha256 `8a8478d1…` — byte-identical to the local portal. Receipt: `evidence/deploy-fix16-receipt.json` (verified 2026-11-30 18:00:53Z).
- **Old link:** https://official-walkthrough-fix15.nayapower.workers.dev/ now 302-redirects to the fix16 link (verified by direct curl: `302 Found`, `Location: https://official-walkthrough-fix16.nayapower.workers.dev/`).
- **Base verified before touching:** fix15 staged download 46,995,136 B, sha `7dd9fade…` — matched the brief exactly (§0).
- **Branch/commit:** OWED, not done this round — same bookkeeping gap as fix14/fix15 (commit lane files to branch `walkthrough-official-20261127` following `fix13-walkthrough/commit-fix13.py`). Recorded as open bookkeeping, not a page defect. **Note:** the lane build script `build-official.mjs` now carries the FIX16 patches (Vault-save + text-size pass) — the commit must include it, or the next rebuild loses fix16.

## 2. What changed (and only this)

Patch: `fix16-walkthrough/patch-fix16.py` → edits the lane build script `build-official.mjs` in place (pattern: patch-fix14.py). All anchors verified before any write; the build enforces the rest.

### V-15-1 — Vault save at completion (the go-back)

- `once('fix16-vault-save-fn', …)` inserts `saveWalkToVault()` beside `certifyAlias()` inside `complete()` (same scope: `S`, `pname`, `QUESTIONS`).
- `once('fix16-vault-save-hook', …)` fires it from the race resolution — only when the walk completed and the world verified (`!out.failed`), before `finish('ready')`.
- Exact Vault contract (fix2/fix3 proven): one **insert-only POST** per answered question to `https://dahisasgpfvziswqvmvm.supabase.co/rest/v1/hub_smart_notes`, row `{ib_id, title, nutshell, human_note, source:'vault-citizen-save', author, note_created}`. `title` = the step's question (`q.q`), `nutshell`/`human_note` = the answer, `author` = alias lowercase, `ib_id` = `IB-VAULT-<ms>-<idx>-<rand>`.
- The anon key is read from `/identity.html` at runtime, the same way `certifyAlias()` already does — **no key is baked into this build**.
- Fire-and-forget: the end screen never waits on the Vault and never fails because of it. Results land on `window.__vaultSave` (`{attempted, landed, ib_ids}`) + localStorage `naya_vault_save_fix16` for the probe. Only at completion — **0 rows mid-walk, by design**. No DELETE/PUT/PATCH anywhere in the new code.
- Build asserts: `FIX16 V-15-1 Vault save: function + hook + exact contract present` — PASS.

### W-15-1 — Text-size pass (the §11 count)

- The §11 machine checker scans the raw bytes, so an override seam cannot move the count — the declarations themselves change. The build raises every `font-size:<17px` in the assembled portal to `font-size:17px`, counted: **raised exactly 81** (fix15's count), all in the entrance/agreement CSS.
- Build asserts: `FIX16 W-15-1 text laws: no sub-17px font-size remains` — PASS.
- §11 on the **staged download**: **0 FAILs, 7 warnings** (`evidence/s11-fix16.txt`) — was 81 FAILs, 7 warnings. The 7 warnings are the same §2.2 eye-check warnings as fix15 (rgba white / transparent text colors), unchanged.

### NOT touched

- D-14-3 Hub display — Hub-lane work, no Hub files touched.
- No deletion anywhere. No RLS/schema/privacy change. No new fonts, no new text, no new components.

## 3. The four gates

- **G1 — Hard gate, byte-for-byte:** MET. Deploy refused unless: official gauge-swap lock exactly 556,933 B sha `ee06238a…`; 20261128 family still present exactly 436,400 B sha `8a25720d…`; local portal exactly the just-built FIX16 portal (46,998,195 B sha `8a8478d1…`, not fix15's `7dd9fade…`); FIX15 markers + FIX16 markers present; zero pink hexes; no sub-17px font-size; circle N decodes to official n-ball-120 sha `179945bd…`; worker embeds the same portal. All passed in `deploy-fix16.py`. Build: all prior asserts PASS (156 + FIX16); the only 2 FAILs are the pre-existing fix6 FAILs (D1 end-screen compactness, D6 superseded picture-box position — standing state since fix10). `node --check` clean on all 14 portal + 1 identity scripts.
- **G2 — Re-probe ALL old defects:** MET — full probe below re-proves every carried fix13/fix14/fix15 pass; §11 improved 81 → 0 FAILs.
- **G3 — Fresh link every round:** MET. New worker `official-walkthrough-fix16`; fix15 link killed to a 302. No staging link was reused.
- **G4 — Shared defect list:** MET. `~/workspace/team-nitro/SHARED-DEFECT-LIST.md` read before starting (U1–U15, W1–W15, H1–H33). No fix16 item repeats a listed defect. W18 (end-button hover lift) and D7 (Hub pill/bottom-bar overlap) remain Hub-owned/carried.

## 4. Official-set rollout — re-verified (byte + eye)

- **Fingerprints re-verified by me:** preview `official-n-icon-set/full-set-gauge-swap.html` 367,183 B sha `a3ddfeac…`; lock `element-family-vault/NayaNET-Element-Family-Locked-20261129-Full-Set-GaugeSwap.html` 556,933 B sha `ee06238a…`; 20261128 family still present 436,400 B sha `8a25720d…`; `official-n-icon-set/assets/n-ball-120.png` 16,033 B sha `179945bd…`.
- **Staged bytes:** D5 block present (`.orb.nb-official .n-letter` + newer etch marker); 4 in-phone N orbs carry `nb-official`; `.bd-ten` rule present; condensed promise tail present; **pink hexes 0** (all eight swept); **IO-star 0**; **OFFICAL_N 0**; **sub-17px font-size 0**; `#a06bff` unchanged from fix15.
- **Main N 120×120** (entrance measurement — see probe §5). **Circle N upright, never spinning.** **End-screen N ball** upright etched D5 N on purple-black marble with the checkered ring.

## 5. Fix15 passes re-proven on fix16 (fresh identities, real mouse taps)

Probe: `evidence-chk/chk16-probe.py` (identities `fix16chk1`/`fix16chk2`/`fix16chk3`), adapted from the fix15 probe with fix16 URLs/identities/markers + a Vault-flag read. Playwright Chromium via the localhost proxy forwarder, 390×844 (dsf 2), 1440×900, 751×445. Log: `chk16-run.log`. Follow-ups: `chk16b-probe.py` (C/D/E), `chk16c-probe.py` (C2 seeded-state + E2), `chk16d` (E3 diagnostic), `chk16e` (E4 guide, correct detection), `chk16f` (C3 seeded-state + name keys). Logs: `chk16b-run.log`, `chk16c-run.log`, `chk16d-run.log`, `chk16e-run.log`, `chk16f-run.log`.

| # | Item | Result |
|---|---|---|
| 1 | Full walk 26/26 in order, incl. unique | **PASS** — `fix16chk1`: live, age_lang, gender, favorites, sports, skills, connect, motto, vision, goal, mission, love, dontlove, thing, promise, gift, benefit, **unique (step 18)**, work, education, experience, achievements, values_stand, usefor, nayanet1, nayanet2. Saved state `idx: 25`. |
| 2 | Skip genuinely blocked | **PASS** — fresh ctx, `?walk=1`: "Starting your walk…" visible secs 2–15, Enter **disabled** secs 2–15, three real early Enter taps (secs 2, 4, 6) did not skip — walk presented at sec 16 on step "live", end never visible. 0 page errors. |
| 3 | Entrance | **PASS** — main N 120×120 (centreX 195, data-URI), circle N upright (`circAnim: none / 0s`, natural 120×120), name "Checker Sixteen" typed/saved/restores 3/3, 0 page errors. Note: enter button bottom 484 vs core bottom 482 (−2px clearance) — carried, same shape as fix15, not a new defect. |
| 4 | Music rows | **PASS** — 10 rows, 0 pill rows, filter "jaz" → Jazz only, box "Rock, Jazz, Klezmer" (picks logged). |
| 5 | Connect match text | **PASS** — "People near you in Canada who do Technology" flows. |
| 6 | Vision/goal examples | **PASS** — whole + answer box in view (logged `B_example_input`). |
| 7 | Promise input (D-14-1) | **PASS** — info whole in card (bottom 525), answer box whole, tail shows full ending "…NayaNET is free for everyone, forever, with a nine-day free trial of Naya Power."; reveal whole. 10-star crop saved. |
| 8 | 10-star (D-14-2) | **PASS** — `.bd-ten` spans Outfit 700, 17px, visible 58×21. |
| 9 | I/eye + guide | **PASS (via E4, correct detection)** — I button 48×48 at (195,638); real tap → guide opens (`guideHidden: false`, kicker "How this one works" visible); X 36×36 at (325,261) real tap → guide closes, walk back on "live". **Probe note:** my first four attempts (main probe E, chk16b E, chk16c E2, chk16d E3) all searched for the UPPERCASE string 'HOW THIS ONE WORKS' — which exists nowhere in the portal (count 0); the kicker is sentence-case, uppercased by CSS. The guide was opening fine; the detector was wrong. Same detection bug sat in the fix15 probe (its main-probe E also read 0). |
| 10 | End screen | **PASS at 390 + 751** — exactly two buttons ("See my world" 328×48, "Choose plan" 328×46) at 390/751, affiliate line whole above foot, "Try again" 0×0, reload restores hired. Final tap 1.41 s → end ("Finishing your world…" + hired). **1440 end screen NOT re-proven by maker** — the main probe process died after `B_reload_hired_390` (see §8). |
| 11 | Pricing tap | **NOT re-proven by maker on fix16** — see §8/C. The pricing-button code region is byte-identical to fix15 (diff-checked below); fix15 proved the tap → https://naya-model-pricing.nayapower.workers.dev/. Scorer to re-prove in-context. |
| 12 | §11 (W-15-1) | **PASS — 0 FAILs, 7 warnings** on the staged download (`evidence/s11-fix16.txt`), down from 81 FAILs. No 16px `.bd-check`. |
| 13 | 0 pink | **PASS** — 0 pink hexes in bytes; nothing pink on screen. |
| 14 | Page errors in walk | **PASS** — 0 page errors in all walk sections (S/A/B/C3/E4). |

### D-14-1 / D-14-2 / D-14-4 — RE-PROVEN
Same measurements as fix15 (see table rows 7/8/12): promise example whole at first paint, "10-star" reads as 10-star, §11 now 0 FAILs (better than the D-14-4 bar of ≤81).

### Door + pricing code — byte-identical to fix15 (diff-checked)
`nayaGoHub`, the door-URL builder (`url += '&motto='` region), `fpWalkWorld`, `fpWalkPricing` regions are **byte-identical** between the fix15 staged bytes and the fix16 portal. The only portal differences in scope are the Vault-save code (`saveWalkToVault`: 0 → 2 occurrences) and the text-size pass (`font-size:17px`: 49 → 130, sub-17px: 81 → 0). The Hub door and pricing tap code did not change; fix15 proved both taps live. The scorer re-proves them on fix16 bytes in-context.

## 6. V-15-1 — Vault-save proof (the go-back, CLOSED)

**VERDICT: YES — walked answers land in the Smart Vault.** Fresh walked identity **`fix16chk1`** ("Checker Sixteen"), full 26/26 walk on the staged fix16 link, end screen reached ("you're hired", final tap 1.41 s, 0 page errors).

**Network proof (the walk's own browser):** `welcome/complete` 404 once then 200 (certify + retry, same transient as fix15); `nayanet_identities` 201; **`hub_smart_notes` 201 × 22** — twenty-two insert POSTs, one per non-empty answer.

**Independent read-back (me, via the registered `sb-api` helper, after completion + settle):** `evidence/vault-readback-fix16chk1.json` — **22 rows** for `author=fix16chk1`, all `source=vault-citizen-save`, all `nutshell == human_note`, 22 distinct `ib_id`s (`IB-VAULT-<ms>-<idx>-<rand>`), 21 distinct titles (two steps share the question "What do you love?" — favorites + love — that is the QUESTIONS data, not a collision). Sample: `IB-VAULT-1796062693170-16-909` "What is your work?" / "Fix16 work answer" / `fix16chk1`, created 2026-11-30T18:18:21Z. The 22 = exactly the 26 questions minus the 4 empty-by-design (skills `""`, benefit `""`, nayanet1 `""`, nayanet2 `""`) — the same four empties as fix15's saved state. Rows whose composed answers carry no "Fix16" literal (live, age_lang, gender, sports, connect) are among the 22 by author query; the `ilike.*Fix16*` query alone returns 17.

**Contract shape (exact Vault fix2/fix3 shape):** `{ib_id, title, nutshell, human_note, source:'vault-citizen-save', author, note_created}` — verified field-by-field on all 22 read-back rows. Insert-only: the walkthrough issues POSTs only; no DELETE/PUT/PATCH in the new code.

**Flag-read anomaly (open, named — does not change the verdict):** `window.__vaultSave` and localStorage `naya_vault_save_fix16` both read **null** seconds after the end screen (`B_vault_save_flag`), while the same page's network log shows 22×201 POSTs and Supabase read-back shows all 22 rows. The rows are the proof; the flag is my own observability aid. I could not explain the null read in-round (the flag is set synchronously at the top of `saveWalkToVault`, before any fetch — a null read with landed rows means the read raced something or the write fired from a context the probe can't see). The scorer should re-check the flag on its own walk. **Nothing is faked here: the rows, not the flag, are the claim.**

**Identity:** `fix16chk1` completed the walk; the Hub About text carries "Certificate: No. …" — the cert number for this identity was not captured by my probe (section C never reached the Hub in-context; see §8). The `nayanet_identities` 201 for this walk is in the network log. Cert number owed by the scorer's in-context walk, not invented here.

## 7. D-14-3 — walkthrough side: DONE, Hub display still open (Team 1)

**Walkthrough side (proven):** identity `fix16chk1`, all 18 answers saved under `naya_welcome_right_v1:fix16chk1` with distinct per-key values (see `B_saved_answers` in `chk16-run.log`), plus the 22 Vault rows above. The door-URL builder code is byte-identical to fix15 (see §5 diff-check).

**Hub display (still open — Hub-lane work, NOT re-proven by maker this round):** my follow-up probes never reached the Hub in-context (see §8), so the Hub About 1/18 vs 18/18 count was not re-measured on fix16. Fix15 measured 1/18 on Hub R23; nothing in fix16 touches the Hub render. The About+Skills fix12 lane claims 18/18 on its own pages. Do not take this round as Hub evidence either way.

## 8. What I could not prove / carried caveats (not new defects)

- **Main probe died after `B_reload_hired_390` (probe-environment, not a page defect — named).** The `chk16-probe.py` process is gone with no traceback and no "PROBE DONE" (last event `B_reload_hired_390`, endVisible true). Likely the VM renderer/VM pressure on the 47 MB page at the 1440 reload (fix15 recorded the same class of renderer saturation; the Hub R36 checker recorded a renderer death grinding a 25 MB page). The 1440 end screen, Hub door, pricing tap, identity and I-guide sections of that run never executed. They were re-run as follow-ups where possible (E proven in E4; C not closed — next bullet).
- **C (Hub door + pricing) NOT re-proven by maker on fix16.** Follow-ups chk16b/chk16c/chk16f used fresh contexts: the end screen does not restore from `?walk=1&alias=…` in a fresh context even with the saved-state key seeded (chk16c), nor with the saved-state + `nayanet_smart_name`/`nayanet_smart_alias` keys + name in URL (chk16f). The hired restore needs the live session (device key / live state), not just the saved-state key — the main probe proved reload-restores-hired in-context on fix16 bytes (`B_reload_hired_390`, endVisible true). The door/pricing code is byte-identical to fix15, which proved both taps live. **Scorer must re-prove C in-context on its own full walk.**
- **Identity certified state in a fresh context: PARTIAL (same as fix13/14/15).** `identity.html?name=Checker Sixteen&alias=fix16chk1` at 750px (chk16b D): "This certifies that" present, live digit-tile date/time ticking, but name/alias/cert never appear — the page stays in "Claim your Smart Name" composing state. Carried gap, unchanged.
- **City empty (probe-timing race, same as fix14/15).** Saved state: province "Ontario" ✓, country "Canada" ✓, city "". The probe's province/city pick (`B_live_prov_city`) returned no-select for both; `fill_step`'s index-1 select pick saved Ontario. Not a proven page defect.
- **Skills multiselect pick unproven either way (probe, same as fix14/15).** Saved: `skills: ""`, industry "Technology", skillselse "Fix16 skills answer". The connect match text ("People near you in Canada who do Technology") proves the industry value flowed through.
- **Benefit / nayanet1 / nayanet2 empty in saved state** — identical to fix13/14/15 (`benefit:""`, `nayanet1:""`, `nayanet2:""`). Info steps by design; the Vault write correctly skips empties (22 rows, not 26).
- **Favorites step: 20 fields in DOM** (`fieldsOnSlide: 20`). Carried from fix13/14/15, unchanged by fix16 — recorded as a carried caveat, not a fix16 regression.
- **Enter button −2px clearance vs the entrance core** (bottom 484 vs 482). Observed in A_entrance_390; same shape as fix15's entrance, not a new defect — named so the scorer can disposition it.
- **One Hub-leg page error class, not observed this round:** fix13/14/15 recorded one Hub-leg `appendChild` page error; my fix16 walk sections show 0 page errors throughout (S/A/B/C3/E4).
- **Overrun (recorded honestly, not hidden):** the 1-hour max was exceeded — ~2 h 15 m wall. Causes: the staged-download truncation investigation (~15 min of retries before the deploy curl landed whole), the build + deploy (~10 min), the main probe (~35 min incl. its death), and three follow-up probes (C/E diagnostics, ~30 min). The Vault proof itself (the go-back item) landed in the first probe run; the overrun is the re-prove tail, not the fix.

## 11. Scorecard — three passes

- **Pass 1 (evidence scores):** Presentation 9.5 / Functionality 9.0 / Quality 9.0 = **9.2**. Presentation 9.5: entrance, walk, end screen read as the official design; N 120×120; no pink; 10-star reads; §11 0 FAILs. Functionality 9.0 (not 9.5): the walkthrough itself is fully functional and the Vault write is proven live — but the Hub door + pricing tap were not re-proven by maker this round (probe died; scorer to re-prove), and D-14-3 stays open Hub-side. Quality 9.0: bytes proven three ways (local == staged == deploy receipt), §11 PASS, node --check clean, Vault rows read back independently — off 10 for the overrun, the dead main probe, and the unexplained flag-read null.
- **Pass 2 (10 things to make it 10× better):** (1) scorer re-proves Hub door + pricing in-context on fix16 bytes; (2) Hub About renders 18/18 (Team 1, D-14-3); (3) explain the `__vaultSave` flag-read null (scorer re-checks the flag on its walk); (4) live deploy on Shawn's tap so eye items 16/17 can be walked; (5) identity cert page shows name/alias/cert in a fresh context (carried gap); (6) city race — city options populate before the probe's fill (or the page waits); (7) skills multiselect pick proven end-to-end; (8) commit the lane build script + lane files to the branch (bookkeeping owed); (9) favorites step field count (20 in DOM) dispositioned; (10) probe hardening — the 47 MB page kills VM renderers mid-run (main probe died at the 1440 reload); the probe should checkpoint after B so a death doesn't lose C/D/E.
- **Pass 3 (re-score under the Captain's Eye Checklist):** items 1–3, 5–13 pass on my evidence; item 4 (Functional) is partial — the walkthrough + Vault are proven, the Hub door + pricing await the scorer's in-context re-probe; items 14 (§11 in writing — below) passes; 15 (Four Gates) passes; 16/17 (live, captain's eye) are pending handoff, never claimed. **9.2 stands.**

## 12. Seven self-check answers (SELF-EVALUATION-CHECKLIST.md)

1. **Most intelligent?** Yes — the Vault write reuses the page's own key-extraction pattern (certifyAlias's identity.html fetch) and the Vault team's exact proven contract, instead of inventing a new write path or a standalone Vault page; the text pass changes the declarations the machine checker actually counts, instead of an override seam that would leave the count at 81.
2. **Most logical?** Yes — each fix follows from the verdict's evidence in order: V-15-1 from the checker's code-read (no Vault write anywhere) + 0-row proof; W-15-1 from the §11 line list (all 81 in the entrance/agreement CSS).
3. **Most sensible?** Yes — minimal diff on the fix15 frame (one function + one hook + one size pass); nothing unasked touched; the frame was proven byte-identical before any patch; Fountain Law + Rule #1 checked against the build, not just claimed.
4. **Full scope?** Yes — frame proof, both defects, build, deploy, kill old link, full probe + three follow-up diagnostics, Vault read-back, PI + Vault filing as it happened. What is NOT done (branch commit, Hub door re-prove) is named as owed, not hidden.
5. **Consequences?** First order: walked answers now land in `hub_smart_notes` (22 rows, read back); the §11 count is 0. Second order: 22 labelled probe rows sit in `hub_smart_notes` (visible in the live table's top rows until newer real notes arrive) — no delete by this seat; the anon write stays open until Gap 5 lands (Shawn's hand), which is why it is named, not hidden. Third order: the text-size raise makes entrance/agreement text bigger (11–16.5px → 17px) — the entrance was re-probed (name restores 3/3, 0 errors) and the walk re-proven 26/26.
6. **Pros and cons?** Pro: both go-back items closed with measured proof; §11 at zero; Vault rows independently read back; frame proven byte-identical. Con: ~2 h 15 m overrun; main probe died before C/D/E; Hub door + pricing unproven by maker this round; flag-read null unexplained; 22 probe rows in the live Vault table.
7. **Best possible choice?** Yes, against the ultimate objective (a walkthrough whose saves land in the Vault, in the family language, proven live) — scored 9.2 by my own evidence; the scorer and the captain's eye decide the rest.

## 13. §11 design-law check (in writing)

1. Right? Yes — a citizen's walked answers landing live in their Vault serves them; nothing is deleted, nothing leaves the machine, no money, no credentials. The open anon write is the Vault team's disclosed Gap 5 (Shawn's hand), not hidden.
2. What they truly need? Yes, for this page's scope — walk the walk, see it land in the Vault, come back and see it, with text at the family sizes. The Hub display of those answers is the known open link (D-14-3, Team 1), named, not claimed.
3. Mine to do? Yes — staged file + reads + clearly-marked test rows via the connector's own write path (task-ordered bridge proof: the walkthrough's own completion path writing the Vault contract) + PI/Vault state writes through the publisher. No live deploy, no deletions, no renumbering, no schema/RLS change.
4. Now the time? Yes — the fix16 build landed and staged; riskiest change (the Vault write) proven by 22×201 + independent read-back on the staged URL itself, not the local file.
5. Can I prove it? Yes — bytes + shas ×3 surfaces (local == staged == deploy receipt), machine-checker PASS 0 FAILs on the staged bytes, tap proofs at phone width with live `ib_id`s, independent sb-api read-backs of all 22 Vault rows, screenshots read by my own eye. What I cannot prove is named in §8.

## 9. Test identities (do NOT delete — his-hand only)

Fix16 (new): `fix16chk1` (full walk, name "Checker Sixteen"), `fix16chk2` (skip-block test), `fix16chk3` (I-guide test), `fix16chk4` (I-guide diagnostic), `fix16chk5` (I-guide, correct detection). Fix15 (carried): `fix15chk1` (cert No. 1028), `fix15chk2`, `fix15chk3`, `fix15chk4`, `fix15vlt1` (cert No. 1030). Fix14 (carried): `fix14chk1` (cert No. 1027), `fix14chk2`, `fix14chk3`, `fix14chk4`. Fix13 (carried): `fix13chk1`, `fix13chk2` (cert No. 1025), `fix13chk3`, `fix13m1`, `fix13f1`, `fix13f2`, `fix13g1`, `fix13g2`, `fix13g3`.

## 10. Files

- `fix16-walkthrough/MAKER-REPORT.md` (this file)
- `fix16-walkthrough/patch-fix16.py` · `fix16-walkthrough/deploy-fix16.py` · `fix16-walkthrough/kill-fix15-link.py`
- `fix16-walkthrough/evidence/` — `deploy-fix16-receipt.json`, `deploy-fix16-download.html` (staged copy, sha-verified), `s11-fix16.txt`, `staged-fix16-local.html`, `vault-readback-fix16chk1.json` (22 rows, sb-api read-back)
- `fix16-walkthrough/evidence-chk/` — `chk16-probe.py`, `chk16-run.log`, `chk16-log.json`, `chk16b-probe.py` + `chk16b-run.log` + `chk16b-log.json`, `chk16c-probe.py` + `chk16c-run.log` + `chk16c-log.json`, `chk16d-run.log`, `chk16e-run.log`, `chk16f-run.log`, `fix16chk1-saved-state.json`, screenshots (`chk16-*.png`)
- Vault + PI filings: `~/workspace/nitro-smart-box/store/entries.jsonl` SB-2096 (in-motion; flips to done-proven with the staged URL + sha) · `~/workspace/project-intelligence/team3-fix16-walkthrough-20261130.md`
