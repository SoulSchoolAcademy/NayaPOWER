# FIX9 — Walkthrough End-Screen Fix — MAKER REPORT

**Staged only. Nothing live. Nothing sent to Shawn.**

- **Staged URL:** https://official-walkthrough-staging.nayapower.workers.dev/
- **Portal:** 47,474,677 B, sha256 `9188600340cb56b7953a140ca3b6c288f3735ca5540f89abc8be4327ce1be259`
- **Worker:** 47,812,653 B (worker-consolidated.js sha256 `5f5c9a7e627b3e741b1ed5749bf46a9663f5b6efa08bf11273a1938cdbdb47c8` — rebuilt with the 404/403 trigger; identity-consolidated.html unchanged, 307,363 B, sha256 `2ed6ae994e7b372ad00b6865ae4f78ca087080ef11b3c1dad76ad8328885d4a2`)
- **Branch:** `walkthrough-official-20261127`, repo `SoulSchoolAcademy/NayaPOWER` (commit sha in the parent's handoff — filed by `commit-fix9.py` after this report was written)
- **Base:** FIX6 staged portal (47,474,318 B, sha `bafd21ce…`), build inputs in `walkthrough-official-20261127/fix8/maker/` (portal-v1.html base sha `88346f9d25906f0c70419057458e9a2f1890d52e736be9585dc0ec4c6158b863`)
- **Build asserts:** 118 PASS, 0 FAIL (`node build-official.mjs`)
- **Staged bytes verified:** curl of the staged worker is byte-identical to the local build (size + sha, after a ~40 s Cloudflare propagation delay on the second deploy)
- **True question count: 26.** `steps.js` evaluated in Node: `QUESTIONS.length` = 26 in both fix7 and fix8 inputs, byte-identical key lists (live, age_lang, gender, favorites, sports, skills, connect, motto, vision, goal, mission, love, dontlove, thing, promise, gift, benefit, unique, work, education, experience, achievements, values_stand, usefor, nayanet1, nayanet2). Shawn's "26 of 26" is correct for this build. The brief's "29 questions in fix7" matches nothing in the build inputs — no questions were restored, none were missing, none invented.

## What changed (7 FIX9 patches in `build-official.mjs`, via `patch-build-fix9.mjs`)

1. **Two buttons only.** Smart Hub / Dashboard / Info removed from the end screen (elements no longer exist; remaining mentions in staged bytes are comments only). "See my world" (→ staged Hub R23 via `nayaGoHub`) + "Choose plan" only, full-width, orb beside the label. "Try again" exists but hidden — it is the failure screen's own retry, not the end screen.
2. **D2 self-certify + retry.** `complete()` now certifies an uncertified alias server-side then retries once: same Supabase table `nayanet_identities` (`dahisasgpfvziswqvmvm.supabase.co`), same device-key mint (`'nayanet_key_' + Math.random()…`), same 409 discipline — a row owned by another device is NEVER overwritten (verified by a follow-up GET of `device_key`). Trigger widened from 404-only to **404 or 403** after the first probe showed the worker 403ing an uncertified alias. Anon key is NOT baked into the build — read at runtime from same-origin `/identity.html`. Race timer 10 s → 25 s.
3. **Ball whole in board.** End ball shrunk (orb 112 px / button 116 px) inside the 6 px-padded foot board (128 px tall); family orb bytes untouched. The grey diamond-plate board is the family board (checked against the family file — kept, not replaced).
4. **Orb beside label.** End buttons use the one family obsidian button set; orbs measured beside labels, never over them (see proof).
5. **Hired copy kept.** Full ready line: 50% of revenue from anybody you invite, free forever, nine-day free trial, Bugatti — no day-10 promise. Affiliate note kept verbatim.
6. Walkthrough law items (7) re-checked in the build asserts: no "(optional)", dropdowns with type-in, dictation only where you type, pink out, "I am Naya" everywhere / "Anaya" = 0, no skip, max 3 fields per slide.

## PROOF — run A: fresh identity `fix9nova2` (Playwright Chromium, 390×844, real taps)

Full walk seeded with all 26 answers, resumed at step 26, next-arrow tapped → `complete()` fired. **Live network sequence, in order:**
`POST /api/welcome/complete` → **404** (uncertified) → `certifyAlias` POST to Supabase `nayanet_identities` → **201** (row created) → `POST /api/welcome/complete` → **200**. The self-certify + retry works end to end on a fresh identity — the exact D2 failure is closed.

End screen measured + eye-read (screenshot `evidence/pw-fix9nova2-end-390.png`):
- Title "Congratulations, you're hired"; ready line visible ("You're hired — and it doesn't cost you anything… 50% of the revenue from anybody you invite… free for everybody, forever… nine-day free trial. Try the Bugatti before you buy it"); fail line hidden; link row visible `fix9nova2.nayanet.app`.
- **Two buttons only:** "See my world →" (31,424 · 328×48; orb 38..70, label 80..184, no overlap) + "Choose plan →" (31,474 · 328×46; orb 38..70, label 80..178, no overlap). "Try again" exists, hidden. `fpWalkHub`, `fpWalkDash`, `fpWalkInfoBtn` do not exist.
- **Ball whole in board:** button 139,685 · 112×116; orb 139,687 · 112×112; foot 27,680 · 336×128; `ballInFoot: true`, `ballInInner: true` (8 px board margin all round, both measurements).
- "See my world" tap → Hub R23 landed: `https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd&gender=…&skills=…&goal=…#/hub` — name "Fix9nova2" and initial "F" as profile picture visible (screenshot `evidence/pw-fix9nova2-hub-390.png`).
- "Choose plan" tap → `https://naya-model-pricing.nayapower.workers.dev/` — landed.

## PROOF — run B: taken identity `eyewalk1129` (pre-existing, cert 000932, untouched)

**Live network sequence:** `POST /api/welcome/complete` → **403** → `certifyAlias` POST Supabase → **409** (row exists, owned by another device — correctly NOT overwritten) → `GET nayanet_identities?alias=eq.eyewalk1129&select=device_key` → **200** (verify step ran; key does not match this device, so certify returns false) → fail state shown. The 403-trigger broadening is proven live, and the 409 discipline holds.

Fail screen measured + eye-read (screenshot `evidence/pw-fix9eye-fail-390.png`, same geometry on the new build):
- "Almost there." + fail line + "Try again" visible; "See my world" hidden; link row hidden.
- **Two buttons only:** "Choose plan →" (31,298 · 328×46) + "Try again →" (31,346 · 328×48); orbs beside labels, no overlap; Hub/Dash/Info do not exist.
- **Ball whole in board:** button 139,684 · 112×116; foot 27,680 · 336×128; `ballInFoot: true`, `ballInInner: true`.

## What remains UNPROVEN / open

- **Desktop 1440×900** not probed (phone 390×844 only). Captain's eye walk on a real phone still required; Shawn's eye is the final gate. **Not live-ready.**
- **Hub R23's own pills still overlap their labels.** The Hub landing screenshot shows the Hub's feature pills (Message / About / Calendar / Skills / Connections / Invite) with purple orbs OVER the labels ("essage", "bout", "alendar", "kills", "onnections", "nvite"). That is a **Hub R23 defect, not a walkthrough defect** — the walkthrough's own buttons are correct. Flagged for a Hub round; NOT fixed here.
- **Skills / About / Settings inner content not opened.** The Hub landed with name + initial + query-carried answers (gender, skills, goal); I did not open About/Skills to verify the answer text inside them. The Hub landing also threw Hub-side noise (feed-live.json CORS block, naya-search.js 400, an appendChild error) — Hub-side, not walkthrough.
- **Returning-path `&cert=` handoff gap (open, pre-existing).** The certificate lane hands `&cert=` to the walk on a fresh claim; the returning/saved-alias path does not. `&cert=` is display-only (the worker's proof is the device key), and FIX9's self-certify covers the failure it caused — but the handoff itself is still not uniform.
- **Ball tap via Playwright timed out** (both runs; the floating ball never settles for Playwright's actionability check). The next-arrow fallback fired `complete()` in both runs, and FIX6 tapped the ball successfully. Probe artifact, not a page defect — but a real-phone tap of the ball on the last step is still worth the captain's eye.
- **Staging infra flake (not a code defect).** The 47 MB staging worker intermittently 503s on document reloads and on `agmt-*.jpg` assets (run 2 failed both runs this way; direct and via-proxy curls return 200, 6–25 s). The probe now retries goto (4×) and reload (3×) until 200. A 503 on `agmt-b11.jpg` still appeared in run B's error list.
- **Test identities:** `fix9nova2` now has a live Supabase row (created by the certify retry — do NOT delete; his-hand only). `eyewalk1129` untouched. `fix9nova` (run 1) never reached `complete()` — no row created for it.

## Files filed (branch `walkthrough-official-20261127`)

Build inputs `walkthrough-official-20261127/fix8/maker/`: `phone-section3.html`, `phone-script3.html`, `phone-style3.html`, `build-official.mjs`. Round record `walkthrough-alignment-20261128/fix9-walkthrough/`: `patch-build-fix9.mjs`, `commit-fix9.py`, `MAKER-REPORT.md`, `evidence/pw-fix9-probe.py`, `evidence/pw-fix9-log.json`, `evidence/pw-fix9nova2-end-390.png`, `evidence/pw-fix9nova2-hub-390.png`, `evidence/pw-fix9eye-fail-390.png`. NOT filed (blobs API 422s them; rebuildable from the filed inputs): the 47 MB `portal.html` / `worker-consolidated.js` / `staged-portal.html` copies in `evidence/`.
