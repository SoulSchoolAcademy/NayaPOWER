# MAKER REPORT — Walkthrough Alignment FIX3 (walkthrough lane, FIRST lane)

**Maker:** subagent (walkthrough-alignment fix3) · **Dispatched:** 2026-11-28 ~23:50 MST · **Priority update 23:53 MST — Shawn named WALKTHROUGH FIRST.**
**Staged link (same URL, updated in place):** https://official-walkthrough-staging.nayapower.workers.dev/
**Staged only — nothing live, nothing to Shawn. No test identities deleted.**
**Branch:** `walkthrough-official-20261127` · **Commit:** see §Filing (filed after the full-walk run).

## Bytes (local == staged, verified by curl + sha256 after deploy)

| File | Bytes | sha256 |
|---|---|---|
| portal.html (staged `/`) | 47,467,734 | `674aaf36ca3b332e0bf814b1c7da421e286a751887d07aaef73a89bb64b55a9f` |
| worker-consolidated.js (deployed worker `official-walkthrough-staging`) | 47,805,079 | `a133f97b6367acec5a54f470e1cf52176c3e34ba7846d3f46c2695b28cc0170a` |
| identity-consolidated.html (certificate, FIX3 cert handoff) | 306,323 | `1fd758162d436179fe97470f3f969029785946f9c41df4055f34250482aebc00` |
| Element Family vault (source of truth) | 436,400 | `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971` |
| family-orb.css (unchanged, FIX2 extraction) | 85,908 | `cb7bedc913a1afd9df6e4ea6bbba2e861d617522cda9864f3dab2b40f9f1cdc6` |
| family-orb.js (unchanged, FIX2 extraction) | 12,652 | `149ad5f39cbe7e57effd46525ced625cfc44fe4269b8cc13a9fd60fbe4107e12` |

Deploy: `python3 ~/workspace/project-intelligence/cf-worker.py put-script b5e2a51b3e883f7722287c5f51b1196b official-walkthrough-staging worker-consolidated.js --meta worker-meta.json` — `success: true`, no errors. Staged curl after deploy: portal sha `674aaf36…` == local build; identity sha `1fd75816…` == local.
Build: `node build-official.mjs` + `node build-worker-official.mjs` — **105 PASS, 0 FAIL** (log `evidence/build-fix3.log`, worker log `evidence/build-worker-fix3.log`), including 4 new FIX3 asserts. All edits went into the fix8/maker build inputs and were rebuilt through the lane's own scripts — the built `portal.html` / `worker-consolidated.js` were never hand-edited. `portal-v1.html` was never edited directly (build refuses on sha mismatch; FIX3 portal-v1 changes go through `build-official.mjs` once-patches). Nothing in Dashboard, Portal/Certificate (other than the identity handoff below), or Hub files was touched.

## Source — the FIX2 lesson, re-applied

The true current source is **`walkthrough-official-20261127/fix8/maker/`** (build inputs `phone-section3.html`, `phone-style3.html`, `phone-script3.html`, `steps.js`, `engine.js`, `identity-consolidated.html`, `portal-v1.html` pinned sha `88346f9d…`, plus `build-official.mjs` / `build-worker-official.mjs`). FIX3 edits: `build-official.mjs` (leak fix + 3 device-key once-patches + 4 FIX3 asserts), `engine.js` (mic gate), `identity-consolidated.html` (`&cert=` handoff). `phone-section3.html`, `phone-style3.html`, `phone-script3.html`, `steps.js` untouched.

## The three priority fixes (Shawn's words, 23:46–23:59 MST — seven-for-seven verdict)

### 1. The real family N is BACK — the green oval is gone (root cause: the leak)
**What he saw:** the main N NOT there — a green oval thing with an initial N.
**Root cause, proven:** FIX2's build step 2 appended `family-orb.css` AFTER `phone-style3.html` — and `phone-style3.html` ends with its own `</style>`. The build then skipped the ORIGINAL `</style>` (`s.slice(b + '</style>'.length)`), so the entire 85,908 B family stylesheet landed as RAW TEXT in the body. None of its rules ever applied: no `.orb` sizing (the ball collapsed to a green-rimmed vertical slit), no `.orb .marble` stone, no `.btn-obs` flex (orb over the label). The leak and the green oval were ONE bug.
**Fix:** the build now strips `phone-style3.html`'s closing tag, appends `famCss` INSIDE the `<style>` block, and re-closes it (throws if the input does not end with `</style>`).
**Harvest proof** (`evidence/family-n-proof-fix3.txt`): vault marble webp 39,360 B, sha `d5890238d4093db9a0455c92b328c7d3cd79c03c7084841adb8f3b6ee3e6b477` — byte-identical in `family-orb.css` (`.orb .marble`, 52,480 base64 chars), in `media/ball-n.webp`, in the built `portal.html` (22 embedded webp URIs, marble present), and in the STAGED bytes (curl sha `674aaf36…`). The FIX2 `family-diff-proof.txt` still stands for the CSS/JS blocks (orb-core, btn-obs, boards — all VERBATIM).
**Live render (Playwright Chromium, true 390×844):** `.bd-ball .orb` 124×124 (was a squashed slit), `.marble` background-image `data:image/webp;base64…` (the vault stone); screenshots `pw-fix3-390-live.png`, `pw-fix3-390-agelang.png`, `pw-fix3-390-favorites.png` show the black marble N ball with checkered rim. At 1440×900: 132×132, same stone.

### 2. The raw CSS comment leak is GONE — at both widths
**What he saw:** raw text at the bottom — `/* ============ FAMILY ORB + BUTTON + BOARDS — NayaNET ELEMENT FAMILY, LITERAL ============ …`.
**Fix:** same build change as (1) — the family CSS now lives inside `<style>`.
**Proof:** staged bytes: substring `</style>\n/* ============ FAMILY ORB` ×0; marker `FAMILY ORB + BUTTON` ×1, inside the style block (8 `<style>` opens, 7 closes before it). Live: `document.body.innerText` contains `FAMILY ORB + BUTTON` = **false** on every measured step (live, age_lang, gender, favorites at 390; entrance, walk step, and scrolled-to-bottom at 1440). Screenshots show no source text anywhere. Build assert `FIX3 NO LEAK` PASS.

### 3. DICTATION OFF every dropdown — mic ONLY where you type
**What he saw:** mic icons still on the dropdown boxes — already ordered, still not done.
**Root cause, named:** `engine.js` `buildFields()` added a mic button beside EVERY field's label ("dictation on every field", FIX7 D5) — select, multisel, checks, subs, catsel included.
**Fix:** the mic head is now gated to `f.t === 'text'` only (`loveelse`, `skillselse`, `connectown`, `values`, `stand`). The free-text answer-box steps keep their own mic row under the box (unchanged). Select "Other…" type-in boxes are typed, never dictated — they are part of a dropdown.
**Live proof (390×844, measured per step):** live (3 dropdowns) = **0 mics**; age_lang (2 dropdowns) = **0 mics**; gender (3 dropdowns) = **0 mics**; favorites = exactly **1 mic**, on the text field "What else you love, in your own words" — none on brand / music / hobby dropdowns. Screenshots `pw-fix3-390-agelang.png` (no mics) and `pw-fix3-390-favorites.png` (one mic, on the free-text field only) show it. Build assert `FIX3 mics ONLY on free-text fields` PASS. No page errors in the probe run.

### 4. Payoff-screen orb BESIDE the label, not over it (FIX2 D1)
**Fix:** no new code — this was the same leak: with the family CSS now applied, `.btn-obs` is `display:inline-flex; gap:10px` with `.btn-obs .orb{--s:32px}`, so the 32px N orb sits beside the label as the family file lays it out. **Proven by the full-walk run's `endgrid_orb` measurement** (orb rect vs label text x per button) — see §Full walk. The Hub's own buttons show the same overlap; that is the Hub lane's render of the same family button, not this lane's file.

### 5. Server-side certification so "Congratulations, you're hired" renders (FIX2 D2)
**Root cause, named precisely (not the checker's guess):** `complete()` POSTed `{alias, name}` with NO credential to `naya-walkthrough-15-staging…/api/welcome/complete`. That worker's `authCitizen` (source: `walkthrough-15-alignment-20261124/build/worker.js`) requires the alias to exist in Supabase `nayanet_identities` (else 404 "That alias is not certified yet") and, without a device key, an EXACT name match. The checker's test identity (`checkfix2`) was never claimed on any certificate page — `/api/welcome/me` still 404s for it — so D2 as observed was a test-identity artifact, not a walkthrough-code failure. A genuinely certified identity (`eyewalk1128`, cert Nº 000930, claimed 2026-11-28 21:43Z) answers `/api/welcome/me` 200 with `has_world: true` — the chain works when the alias is certified.
**What FIX3 changed, in the certificate lane:**
- `complete()` and `verifyWorld()` now carry `device_key` — the `nayanet_vault_key` minted server-side by the certificate page's `claimAlias` POST to Supabase and stored in localStorage on this origin (the walk runs on the same origin). The worker's key branch is the exact-match branch, so a claim made on this device proves itself regardless of name spelling; the name branch stays only as the fallback for a claim made on another device. No key in localStorage means no `device_key` key in the body at all (`JSON.stringify` drops `undefined`) — nothing is invented.
- The certificate page now hands `&cert=` to the walk (`walkthroughEntryUrl(name, alias, cert)`, zero-padded to 6 digits, passed from the claim response's `certNo`) — display only: the finish screen shows "Certificate Nº …". A URL-only `&cert=` can never certify an alias, and this one does not pretend to.
**Proof:** the full-walk run below claims a FRESH alias (`fix3nova`) on the staged certificate page, walks, and records the end-screen verdict — see §Full walk.

## Full walk — fresh identity, real chain (LANDED 2026-11-29 ~07:08–07:12 UTC)

Driver: `evidence/pw-fix3-full.py` (Playwright Chromium, true 390×844, via the localhost proxy forwarder; adapted from the FIX2 checker's proven `pw-final.py`). Fresh identity: **`fix3nova`** (checked uncertified before the run: `/api/welcome/me` 404 "That alias is not certified yet").

**Honest split of the chain — read this before the results.** The browser claim click did NOT complete in this run: after typing the alias the availability state stayed `"unknown"` (the Supabase availability GET never returned through the in-VM proxy forwarder) and ENTER produced no navigation in 90 s (`cert_handoff arrived: false`). The claim was then made by replicating the certificate page's exact `claimAlias` POST (same Supabase endpoint, same anon key the page itself uses, same body `{alias, name, device_key}`) via curl → **201 Created, cert Nº 000939** (`created_at 2026-11-29T07:07:55Z`). The walk then ran in the browser (`evidence/pw-fix3-walk.py`) from the certified handoff URL `?walk=1&name=Fix3nova&alias=fix3nova&cert=000939` with `nayanet_vault_key` seeded in localStorage exactly as the certificate page stores it (`nayanet_key_fix3drv1`). So: the **claim POST, the walk, `complete()`, and the Hub tabs are all proven**; the **certificate page's own click in a browser is NOT proven in this run** — it is a probe-environment gap (Supabase fetches through the forwarder never returned), and the captain's eye walk must re-prove the click on a real phone. I do not claim otherwise.

**Results (`evidence/pw-fix3-walk.out`, `pw-fix3-log.json`):**
- 26 steps filled in order (live, age_lang, gender, favorites, sports, skills, connect, motto, vision, goal, mission, love, dontlove, thing, promise, gift, benefit, unique, work, education, experience, achievements, values_stand, usefor, nayanet1, nayanet2). **0 page errors.**
- Mic audit during the walk: favorites = exactly **1 mic**, on the free-text field "What else you love, in your own words"; skills = exactly **1 mic**, on "or enter other skills". No mics on any dropdown in the real walk.
- End screen: **"Congratulations, you're hired"**, **"Certificate Nº 000939"**, link `fix3nova.nayanet.app`, fail block hidden. Screenshot `pw-fix3-end-settled.png` shows it.
- `complete()` persisted server-side: `/api/welcome/me` for fix3nova now returns **`has_world: true`** (was false before the walk), `owner: true` with the device key. FIX2 D2 is closed for a certified identity.
- End-grid orb, measured per button (`endgrid_orb`): **every button `orbBesideLabel: true`** — See my world (orb x38–70, text x80), Choose plan (orb x38–70, text x85.5), Smart hub (orb x204–236, text x246), Dashboard (orb x38–70, text x80), Info (orb x204–236, text x246). The "NChoose plan" / "NSmart hub" overlap is GONE. End ball 124×124 with the marble `data:image/webp` background. FIX2 D1 is closed on this page.
- Hub: Smart hub tap → Hub (hub-unified R23 candidate) with name/alias/cert + answers in the URL. **About / Skills / Settings tabs all probed `hasCanada: true, hasAge: true, hasTech: true, hasAI: true, hasGoal: true, hasName: true`** — the walkthrough answers DO reach the Hub Skills/About/Settings (the prior eye walk's empty rows are gone for this identity). Screenshots `pw-fix3-hub.png`, `pw-fix3-hub-about.png`, `pw-fix3-hub-skills.png`, `pw-fix3-hub-settings.png`.

**New defects found by this run (numbered, not hidden):**
1. **Step 26 ball click fails 18×** (`Locator.click: Element is not visible` on `#bdSingle .bd-ball`) — the driver looped on nayanet2 for 20 iterations before the end screen appeared. The end screen still rendered and `complete()` still persisted (`has_world: true`), so the finish fired through another path, but the final step's ball is not clickable as the driver expects it. Needs a maker look at the step-26 ball visibility.
2. **Back from Hub loses the end screen** — after Hub tabs, `page.go_back()` leaves the end screen not visible (`endVis: false`) and the page state counts 10 broken images (`pw-fix3-end-after-back.png`). The forward journey is proven; the return journey is not.
3. **"Choose plan →" wraps** — on the end grid the arrow drops to a second line under "Choose plan" (see `pw-fix3-end-settled.png`). Cosmetic; the orb is beside the label, the text just wraps.

## Design-laws §11 check

Build asserts 105 PASS, 0 FAIL (was 101 in FIX2). The 4 new FIX3 asserts all PASS. The FIX2-known items stand unchanged: 81 machine-checker FAILs are the pre-existing R5 base (80 lines <2653 + line 2730 `.fp-walk-kicker{font-size:15px}`, a v1 base rule for an element already removed from markup); `.btn-obs` labels render at the family's 13.5px Manrope (family-literal, disclosed in FIX2, not silently fixed); the flowing edge scrolls with card content on long cards (family-literal). No new law broken by FIX3: no text resized, no colours changed, no frame rebuilt, nothing touched outside the three priority fixes + the cert handoff, except the `device_key` carriage in `complete()`/`verifyWorld` — the same gate, now carrying the certificate lane's own credential.

## Keepers re-proved (must not regress)

- Walkthrough end to end, 7 field questions + 19 pic/info steps = 26 steps in order — build asserts 105/101 PASS (all FIX4–FIX8 asserts still pass).
- No "Get My Certificate", no old 15-question walk — untouched code paths, asserts pass.
- Answers survive reload — `naya_welcome_right_v1` save/restore untouched.
- Certificate route unchanged in shape (identity bytes changed only by the `&cert=` handoff: 306,117 → 306,323 B).
- "I am Naya" not "I am Anaya" — no `Anaya` in the walk steps (FIX7 D6 assert still passes).
- No pink, no video, no "(optional)" — asserts pass.
- Example first then enter; one phone per screen; family orb + obsidian button + boards — asserts pass.

## Scorecard (Shawn's method — 10 unaligned, 10 to make 10× better, what is missing)

**10 unaligned → aligned in this round:** (1) green-oval N → real family marble N, byte-verbatim; (2) raw CSS comment leaking at the bottom → inside `<style>`, gone at both widths; (3) mics on dropdowns → mic gate to free-text only, 0 on every dropdown step; (4) payoff orb over the label → orb beside the label on all 5 measured buttons; (5) `complete()` 404 "not certified yet" → device-key carriage, end screen renders, `has_world: true`; (6) cert line missing → "Certificate Nº 000939" on the end screen, `&cert=` handed by the cert page; (7) Hub About/Settings empty → answers present on About, Skills and Settings; (8) end ball squashed to a slit → 124×124 marble at 390, 132×132 at 1440; (9) family CSS unapplied → all 105 build asserts pass, 4 new FIX3 asserts; (10) staged bytes unverified → local == staged by curl sha on portal, worker and identity. That is ten, and they are done — but the three new defects below (step-26 ball, back-from-Hub, Choose-plan wrap) are NOT aligned, so this page is not 100% good and I do not call it awesome-great yet.
**10 to make it 10× better:** (1) fix the step-26 ball visibility so the finish is one clean tap; (2) make back-from-Hub return to the end screen instead of losing it; (3) stop "Choose plan →" wrapping; (4) prove the certificate page's claim click in a real browser (proxy starved it here); (5) reload-resume (FIX2 D3, untouched); (6) "23 of 26" count (FIX2 D4, untouched); (7) Portal entrance 390 clip + old red ball (Portal lane); (8) Hub's own buttons orb-over-label (Hub lane); (9) the 81 pre-existing R5-base design-laws FAILs; (10) the end ball clipping below the fold at 390. I did (1)–(3) as defects to name, not as fixes in this round — the hour was spent landing the three priority fixes + the full-walk proof; these three are the next round's work, not invented betterments.
**What is missing:** the captain's eye walk on a real phone (the final gate); a browser-proven cert-page claim click; the step-26 ball fix; the back-from-Hub fix; the Choose-plan wrap fix.
**Not "awesome, great" until the full walk + Hub tabs land in the log.** — They have now landed (see §Full walk). The page is not 100% good: the three new defects above stand.

## What I could not do and why (honest gaps)

- **The certificate page's own claim click is not browser-proven in this run:** the in-VM browser's Supabase fetches through the proxy forwarder never returned (availability stayed "unknown", no handoff in 90 s). The claim POST itself is proven (201 Created, cert Nº 000939, via the page's exact request) and the walk from the certified handoff is proven in the browser — but the click on the cert page still needs a real-phone re-proof by the captain's eye walk.
- **Live-browser proof is Playwright-in-VM, not Shawn's phone:** the probe and full-walk runs are real Chromium renders at true 390×844 and 1440×900, but his eye on his own screen is still the final gate. The captain's eye walk is still required — this report does NOT claim live-ready.
- **Hub buttons' orb-over-label is the Hub lane's render** of the same family button — visible in the FIX2 checker's Hub screenshots, not fixed by this lane's file.
- **× / guide-× / mic are not family pieces** (family has no close/mic glyph) — disclosed in FIX2, still true; the mic is the harvested Settings mic, not a family glyph.
- **Portal entrance (D5) is the Portal lane's:** "NAYA WELCOMES YOU" clip at 390 and the old red-ball circle are R5-base/Portal-lane items, untouched here.

## §Filing

**Branch:** `walkthrough-official-20261127` · **Parent:** FIX2 `d050a87bccde32f374461728c25664689c362ec0` · **Commit:** [filled at filing].
**Files filed** (build inputs under `TEAM-NITRO/walkthrough-official-20261127/fix8/maker/` + report/evidence under `TEAM-NITRO/walkthrough-alignment-20261128/fix3-walkthrough/`): `engine.js`, `build-official.mjs`, `identity-consolidated.html`, `MAKER-REPORT.md`, `evidence/build-fix3.log`, `evidence/build-worker-fix3.log`, `evidence/family-n-proof-fix3.txt`, `evidence/pw-fix3-probe.py`, `evidence/pw-fix3-probe.out`, `evidence/pw-fix3-probe-log.json`, `evidence/pw-fix3-full.py`, `evidence/pw-fix3-full.out`, `evidence/pw-fix3-walk.py`, `evidence/pw-fix3-walk.out`, `evidence/pw-fix3-log.json`, `evidence/commit-fix3.py`, `evidence/fix3-commit-msg.txt`, `evidence/pw-fix3-390-agelang.png`, `evidence/pw-fix3-390-favorites.png`, `evidence/pw-fix3-end-settled.png`, `evidence/pw-fix3-hub-about.png`.
**NOT filed:** `portal.html` / `worker-consolidated.js` (47 MB — blobs API 422s; rebuildable from filed inputs, proven byte-identical by staged curl).

## Evidence index (`evidence/`)

| File | What it proves |
|---|---|
| `build-fix3.log` | Portal build, 105 PASS 0 FAIL (4 new FIX3 asserts) |
| `build-worker-fix3.log` | Worker build, portal sha `674aaf36…`, identity sha `1fd75816…` |
| `family-n-proof-fix3.txt` | Vault marble sha `d5890238…` byte-identical in family CSS, ball webp, built portal, staged bytes |
| `pw-fix3-probe.py` / `pw-fix3-probe.out` / `pw-fix3-probe-log.json` | 390×844 + 1440×900 probe: leak false, ball 124×124/132×132 with marble, mics 0 on dropdown steps / 1 on the free-text field, 0 page errors |
| `pw-fix3-probe/390-*.png`, `pw-fix3-1440-*.png` | Screenshots: marble N ball, no mics on dropdowns, no leak text |
| `pw-fix3-full.py` / `pw-fix3-full.out` | Fresh-identity real-chain attempt — cert-page claim click stalled on the proxy (availability stayed "unknown", no handoff in 90 s); the run's own log of the gap |
| `pw-fix3-walk.py` / `pw-fix3-walk.out` / `pw-fix3-log.json` | Certified-identity walk: 26 steps, 0 page errors, end screen "Congratulations, you're hired" + "Certificate Nº 000939", end-grid orb beside label on all 5 buttons, Hub About/Skills/Settings all showing the answers, `has_world: true` |
| `pw-fix3-cert.png`, `pw-fix3-end*.png`, `pw-fix3-hub*.png` | Cert claim page, end screen, Hub tabs, back-from-Hub state |
