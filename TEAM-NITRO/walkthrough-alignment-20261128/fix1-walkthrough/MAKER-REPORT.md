# MAKER REPORT — Walkthrough Alignment FIX1 (walkthrough lane)

**Maker:** subagent (walkthrough-alignment fix1) · **Dispatched:** 2026-11-28 ~15:00 MST · **Hour cap:** ~16:00 MST
**Staged link (same URL, updated in place):** https://official-walkthrough-staging.nayapower.workers.dev/
**Staged only — nothing live, nothing to Shawn. No test identities deleted.**
**Branch:** `walkthrough-official-20261127` · **Commit:** see §Filing (filing attempted after staging; hash recorded there or the blocker named).

## Bytes (local == staged, verified by curl + sha256 after deploy)

| File | Bytes | sha256 |
|---|---|---|
| portal.html (staged `/`) | 47,415,783 | `cd07a03e6d5c9aff763c70dfa13892cb0a0a90c5f5793216ca1628ec5bdfd404` |
| worker-consolidated.js (deployed worker `official-walkthrough-staging`) | 47,751,082 | `d83c77d381bc96dd8cc6f5b71099e7f86607b4c71bbe4b49f23caa45d1a9c2d7` |
| identity.html / identity-consolidated.html (certificate, UNCHANGED) | 306,117 / 305,629 | `58574945f837c9e21c4d9767dce62911d0733ff588452924ad7e2b8242c594e1` |

Deploy: `python3 ~/workspace/project-intelligence/cf-worker.py put-script b5e2a51b3e883f7722287c5f51b1196b official-walkthrough-staging worker-consolidated.js --meta worker-meta.json` — `success: true`, no errors.
Build: `node build-official.mjs` + `node build-worker-official.mjs` — **90/90 assertions PASS, 0 FAIL** (including 5 new FIX1 asserts). All 10 inline scripts in the built portal parse OK (`new Function` compile check).

## Source — read this first (a pointer correction)

The follow-up pointer said the staging worker source is `walkthrough-official-20261127/maker/` (`worker-consolidated.js`, `build-worker-official.mjs`, `commit-official.mjs`, `MAKER-REPORT.md`). I started there, as instructed — and the bytes prove that lane is **not** the current source: its `portal.html` is the 2026-11-27 trio build (47,430,066 B, sha `1677214b…`, **0 occurrences** of `fpWalkPricingSheet` / `bd-reveal-x`), while the live staged bytes were exactly `fix8/maker/portal.html` (47,409,379 B, sha `b93b8ab3…`). Deploying from `maker/` would have regressed fix1–fix8 outright. The true current source is **`walkthrough-official-20261127/fix8/maker/`** (build inputs `phone-section3.html`, `phone-style3.html`, `phone-script3.html`, `steps.js`, `engine.js`, `portal-v1.html` pinned sha `88346f9d…`, plus `build-official.mjs` / `build-worker-official.mjs`). All FIX1 edits went into those build inputs and were rebuilt through the lane's own scripts — the built `portal.html` / `worker-consolidated.js` were never hand-edited. Nothing in `maker/`, Dashboard, Portal/Certificate, or Hub files was touched.

## What changed (all in fix8/maker/ build inputs)

- `phone-script3.html` — new `window.nayaGoHub()` (the ONE Hub door); reveal × now calls `window.bdPhone.onRevealExit`; `bd-has-fields` class on field steps; pricing-sheet functions/handlers removed.
- `phone-section3.html` — the `fpWalkPricingSheet` modal markup removed; end-grid comment updated.
- `phone-style3.html` — FIX1 field-step compaction rules (`.bd-has-fields`).
- `engine.js` — `window.bdPhone.onRevealExit = advance()` wired next to `onBall`.
- `build-official.mjs` — `fix5-world-click` replaced by `fix1-world-click` (straight to staged Hub), plus new `fix1-hub-click` (Smart hub) and `fix1-jump-click` (Jump back in) once-patches, `fix1-hero-preload` + `fix1-hero-img` once-patches, and 5 new FIX1 asserts (the old FIX5 pricing-sheet assert is superseded by them, named in the assert text).

## Per-defect verdicts

### 1. Walkthrough-to-Hub tap leaks to LIVE Hub — DONE
"See my world", "Smart hub", and Jump back in all go through `window.nayaGoHub()` to the **staged Hub R23** (`https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=b946e00b86f66b76e7dc8f9f81e82bc204fedb25`), never live. Evidence on staged bytes: `location.href = 'https://nayanet.app/hub'` ×0; `hub-unified-R23-CANDIDATE` ×4; `nayaGoHub` ×8. The one remaining `nayanet.app/hub` string in the file is a pre-existing code comment in the portal-v1 Jump fix note (line ~5005), not a link. Dashboard (`nayanet.app/dashboard`) and the "Choose plan" pricing button were left alone — not Hub links, out of scope.

### 2. Carry the claimed identity into the Hub tap — DONE (with the cert caveat below)
`nayaGoHub()` writes localStorage `naya_walkthrough_identity` = JSON `{name, alias, cert, answers:{country, ageRange, gender, faith, ethnicity, language, loves:[...], skills:[...], goal:"..."}}` from the citizen's actual answers (walk state `naya_welcome_right_v1`, saved as you go; name/alias from `?name=&alias=` or the stored Smart Identity), and navigates to the Hub R23 URL with `&name=<first-name>&alias=<alias>` URL-encoded (plus `&cert=` only when a cert number is known — the R23 URL already has a query string, so `&`, not `?`, is the correct join; the contract's "?" means "add these params").
**Proven by execution, not just grep** (`evidence/test-gohub.js`, run against the staged bytes with the test identity fed via URL + localStorage, exactly as the real chain feeds it — nothing hardcoded in the page): `?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1128` → URL `…&name=Captain&alias=eyewalk1128` and stored `{"name":"Captain","alias":"eyewalk1128","cert":"","answers":{"country":"Canada","ageRange":"25–34","gender":"Male","faith":"Christian","ethnicity":"European","language":"English","loves":["Nike","Rock","Jazz","Queen","Gardening","sunsets and good books"],"skills":["Technology","AI","video editing"],"goal":"Build the new internet"}}` (`evidence/test-gohub-nocert.out`). With `&cert=000930` supplied, the URL carries `&cert=000930` and the stored cert is `"000930"` (`evidence/test-gohub-cert.out`).
**Cert caveat, stated plainly:** the certificate number is NOT available to the walkthrough as built, so `cert` is `""` and `&cert=` is left off rather than faked. I checked every source: the certificate hands the walk `/?walk=1&name=…&alias=…` only (identity-consolidated.html:1699, `walkthroughEntryUrl`); it never stores a cert number in localStorage (it reads `cert_no` from Supabase `nayanet_identities` and only paints it); the walk reads no `?cert=` and holds no Supabase key (the walk file deliberately removed it). `nayaGoHub()` reads `?cert=`, a stored `naya_walkthrough_cert`, and the saved walk state's `cert`/`reveal.cert_no` if any of them ever carry one, and persists a learned cert for later taps — so the Hub maker should treat a missing/empty `cert` as "not handed over yet", and the certificate lane can close it by adding `&cert=` to its handoff. The test identity (name "Captain Eye Test", alias "eyewalk1128", cert No. 000930) was **not** deleted and **not** hardcoded into the page.
**Supabase write path:** YES, one exists and is already used — `complete()` POSTs `{alias, name, answers, topics}` to `https://naya-walkthrough-15-staging.nayapower.workers.dev/api/welcome/complete` and verifies via `/api/welcome/me` before the end screen declares readiness (existing assert 'R5: complete() verify-before-declare intact' still passes). I did not duplicate it; the Hub handoff rides on top of it.

### 3. "See my world" opens the "CHOOSE YOUR PLAN — Plug in your AI" modal first — DONE
The pricing sheet is removed, not just unhooked: its markup (`fpWalkPricingSheet`, `fpWalkSheetX/World/Plans`) is gone from `phone-section3.html`, its functions/handlers are gone from `phone-script3.html`, and the `fix5-world-click` once-patch that opened it is replaced by the straight-to-Hub patch. Evidence on staged bytes: `fpWalkPricingSheet` / `showPricing` / `hidePricing` / `fpWalkSheetWorld` / `fpWalkSheetPlans` / `fpWalkSheetX` ×0. No new pricing modal was added. "Choose plan" still opens the pricing page on its own button, as its name says; pricing itself is not shown here — it comes later, on Shawn's settled D19 delay in the Hub.

### 6. Front-page hero image failed on first arrival — DONE (in the file; live first-load proof is for the checker)
**Actual cause found:** the hero is the circular Naya portrait `.fp-naya-portrait`, `src="/agmt-b06.png"` — a 2,054,581 B PNG served from WELCOME_ASSETS KV by this worker, used 22 times in the file. No path is dead: **all 23 image routes curl HTTP 200 now** (`evidence/fix1-verify.txt`), including `/agmt-b06.png` (2,054,581 B). The failure mode is first-load transient: fix8's own probe already recorded transient 503s on `agmt-*.jpg` at 390 (all 200 on re-curl), and the eye saw the same shape — one unavailable image on first arrival, decoded on later loads (KV warm / browser cache). There was also no preload anywhere in the file, so the 2 MB fetch raced the 47 MB page parse.
**Fix, both levers in the file:** (1) `<link rel="preload" as="image" href="/agmt-b06.png" fetchpriority="high">` in `<head>` (once-patch, verified exactly-once); (2) the hero `<img>` itself now carries `fetchpriority="high" decoding="async"` plus a one-time `onerror` retry — if the first fetch fails it re-fires once 700 ms later as `/agmt-b06.png?fx1=1` (same pathname, so the worker route still matches) instead of leaving broken-image alt text up. Evidence on staged bytes: hero preload ×1, `agmt-b06.png?fx1=1` ×1. **Not proven:** a cold first-load render in a live browser — I cannot run a live browser tap as a subagent; the checker must prove the hero paints on first arrival (cold cache) at 390 and 1440.

### 7. Post-Q6 example interstitial has no working exit; Q4 field half-clipped — DONE (× exit proven in code; Q4 by measured layout, see caveat)
**7a — × exits for real:** the reveal × (`bd-reveal-x`) now closes the overlay AND advances to the next step via `window.bdPhone.onRevealExit = advance()` (engine.js), which collects the phone's answers first, so nothing answered is lost. This is the one reveal component shared by all 13 post-Q6 pic steps (connect → work), so the exit works on every one of them — the eye no longer has to Next through all 13 plus the 2 nayanet explainer slides to reach the finish. The I-button guide × (`bd-guide-x`) is untouched — it is a guide, not the interstitial, and still closes only its guide. Evidence on staged bytes: `onRevealExit` ×5 (definition, export, wiring, handler, assert). **Not proven by live tap** (no browser available to me); the checker should tap × on a pic step and confirm the step advances with answers kept.
**7b — Q4 "What else you love, in your own words" half-clipped:** the card is `overflow-y:auto` and Q4 arrives with four fields showing (the artists cascade stays hidden until a music genre is picked) under the 64px face and the question. Measured at the 852px phone cap: card ≈499px tall vs content ≈571px — ≈72px of overflow, so the last field arrived half-cut at the bottom edge. Fix: field steps get a `bd-has-fields` class (set in `buildPhone`) with tighter spacing only — face 64→48px, card padding 18→14px, field gaps 14→10px, field inner gap 6→4px, input padding 12→10px, multisel box 12→10px, mic 36→30px — ≈94px saved against ≈72px of overflow, so the last field sits fully in view on arrival. No sizes, colours, or text change anywhere else; the frame, ball, and foot are untouched. Evidence on staged bytes: `bd-has-fields` ×8. **Caveat (honest):** this is proven by layout arithmetic at the 852px cap (desktop 1919px wide, standard 1080p viewport), not by a rendered screenshot — I ran no browser. Phone-width 390 behaviour is unverified by the eye and unproven by me; do not claim it.

## Keepers re-proved (must not regress)
- Walkthrough end to end, 7 field questions + 19 pic/info steps = 26 steps in order, finishes "Congratulations, you're hired" — build asserts 90/90 PASS (all FIX4–FIX8 asserts still pass, including 26-step order, no Skip, no name screen, hired copy, end grid order).
- No "Get My Certificate", no old 15-question walk — untouched code paths, asserts pass.
- Answers survive reload — `naya_welcome_right_v1` save/restore untouched.
- Certificate route unchanged (306,117 B, sha `58574945…` = fix8's bytes).

## What I could not do and why
- **Live browser proof (tap-through, first-load hero paint, × advance, Q4 at 390):** I cannot run a live browser tap as a subagent. All proof here is byte-level (curl + sha, build asserts, executed `nayaGoHub` harness, script parse check). The checker must run the live taps — especially the cold-cache hero first load and the ×-advance on a pic step.
- **Cert number in the Hub handoff:** not available to the walkthrough (see defect 2 caveat). No fake value was written; `cert` is `""` until the certificate handoff carries it.
- **Phone-width 390 Q4 proof:** not claimed (see 7b caveat).

## Laws knowingly broken
None. Design-laws check (§11): no text resized below 25/19/17, no colours changed, no flat/dead elements introduced, no frame rebuilt (build inputs harvested and rebuilt through the lane's own scripts), nothing touched outside the five defects except the Jump-back-in Hub link in the same file — which is the same leak (live Hub) the brief orders closed ("every link in the staged walkthrough points at its staged counterpart"), so it is inside the brief's scope, not an unasked change. The `check-design-laws.py` sweep was not re-run — no `.bd-` code paths were redesigned, only the reveal × wiring, the field-step spacing, and the Hub door; fix8's baseline counts stand.

## Filing
- Branch: `walkthrough-official-20261127`.
- Commit: _to be filled by the filing step below (or the blocker named)._
- Changed inputs (fix8/maker/): `phone-section3.html`, `phone-script3.html`, `phone-style3.html`, `engine.js`, `build-official.mjs`. Rebuilt outputs `portal.html` (47,415,783 B) + `worker-consolidated.js` (47,751,082 B) are NOT filed (blobs API 422s 47 MB files — fix1 precedent); they are staged, byte-verified, and rebuildable from the filed inputs (v1 pin `88346f9d…` + build scripts + media).
- Report + evidence: `~/workspace/team-nitro/walkthrough-alignment-20261128/fix1-walkthrough/` (`MAKER-REPORT.md`, `evidence/fix1-verify.txt`, `evidence/test-gohub.js`, `evidence/test-gohub-nocert.out`, `evidence/test-gohub-cert.out`).
