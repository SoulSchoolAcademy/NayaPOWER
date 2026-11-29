# MAKER REPORT — AGREEMENT BRIDGE REMOVAL (2026-11-29)

**Round:** Certificate lane, agreement bridge-removal — Shawn-ordered, voice call 2026-11-29 ~10:51 MST.
**Scope:** staged only. Nothing live, nothing to Shawn.
**Staged link (NEW, Gate 3):** https://portal-frontpage-fix-20261125-r8-staging.nayapower.workers.dev/agreement
**Base:** the staged agreement bytes as they served TODAY from r7 (agreement-certfix1.html, 22,941,242 B, sha `1e154f5a…`).
**Lane:** `~/workspace/team-nitro/portal-frontpage-fix-20261125/agreement-bridge-removal-20261129/`

## What the verify-first pass found (read-only, before changing anything)

- **Live (the defect, captain-verified 10:51 MST, desktop 1919×998):** https://nayanet.app/agreement still shows the bridge page — "The Collective Agreement", "Welcome. Let's begin with trust.", circular NAYA play button, "Begin the visual story" (purple), "Read the agreement" (green). No PROMAX PLAYER, no audio panel, no LET'S GO. **Live untouched by this round — it is only the baseline of what is wrong.**
- **Staged (r7, fetched before building):** `/agreement` served 22,941,242 B, sha `1e154f5a…` — byte-identical to the lane file. **It already lands on the video page.** Zero occurrences of "Welcome. Let's begin with trust" / "Begin the visual story" / "Read the agreement" in those bytes; PROMAX PLAYER, "NAYA'S WELCOME — THE COLLECTIVE AGREEMENT · WELCOME HOME: MEET NAYA", "Watch Naya's Welcome", audio 0:00/4:18 (duration 258.15s), "Let's Go" all present. **The bridge lives only on LIVE, not in the staged bytes.** So this round's real work was the fit (scope 2) and proving scope 1 + 3 on staged — not re-removing a bridge that wasn't in the staged file.
- **What was actually broken in the staged bytes** (real Chromium probe, fresh profiles, 390×844 + 1440×900, `evidence/probe-bridge-removal.json`):
  - **F1 — footer below the fold:** `.stage` took a full `100dvh` and `.legalbar` sat below it, so the single "agreement" link was 57px (phone) / 61px (desk) below the fold. Page scrollHeight 901 vs 844 phone, 961 vs 900 desk.
  - **F2 — phone title statically clipped:** the ticker only scrolled while the video played (`animation-play-state:paused` at rest), so at rest the phone title sat cut mid-word ("...THE COLLECTIVE AGREEME"). Desktop title fit whole.

## What changed — FIX3 (CSS only, one appended block, nothing else)

New file `agreement-bridge-removal.html`: **22,942,707 B, sha256 `1d542777c1379f77d6636577a2d3c84ceabba795a853b97a8209d7d72735fe1d`** — the staged base + exactly one appended FIX3 block at the end of `<style>` (proven: removing FIX3 yields the base bytes exactly, sha `1e154f5a…`). No JS, no HTML, no copy changed.

1. **Cover + footer fit inside exactly 100dvh:** `.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}` (the 49px = footer 40px box + 8px bottom margin + its 1px top border) and `.legalbar{margin:0 var(--bw) 8px;padding:4px 10px 6px}`. Probe cycle 2 caught a 1px page overflow from that border — the 49th pixel fixed it.
2. **Ticker scrolls at rest on the cover:** `#screen-cover .ticker.scroll .tick-track{animation-play-state:running}`. Desktop has no overflow (no `.scroll` class), unchanged.
3. **Phone slack trim (18px):** cover side padding 12→8px top/bottom, orb 96→88px, saying/N margins 12/6→4px, so the deck keeps breathing room inside the shorter stage.

Identity + portal **unchanged**: identity is the staged r7 fix7 bytes (613,265 B, sha `3ca0ed6a…`, re-fetched during this round — see collision note), portal is FIX3 bytes (13,978,933 B, sha `6284d8ba…`).

## Deliverables (final, verified)

- **Staged /agreement:** 22,942,707 B, sha256 `1d542777c1379f77d6636577a2d3c84ceabba795a853b97a8209d7d72735fe1d` — re-fetched from r8 after deploy and confirmed byte-identical to the lane file.
- **Staged worker:** `portal-frontpage-fix-20261125-r8-staging`, worker-consolidated.js 14,617,976 B sha `ab5d9311…`, PUT 2026-11-29 18:07:07Z HTTP 200, deployment `e7ac8a863fd943b6b005338a7eb5cca6`; workers.dev route enabled (HTTP 200, enabled true); KV binding `WELCOME_ASSETS` re-verified present. Agreement served from NEW KV key `agreement-v25-r8.html` (PUT HTTP 200, read-back MATCH, 22,942,707 B sha `1d542777…`); the fix7 `r6f` key untouched.
- **GitHub:** NOT filed in this round — see "Owed" below. The branch head moved twice during the round (fix7's own commits); filing needs a fresh head read and is owed to the coordinator, not silently skipped.
- **Proof:** build script ALL PASS (26 checks incl. `node --check` on all 3 inline scripts, U12); deploy gate ALL PASS (10 gates); staged verifier 11/11 PASS (r8 `/`, `/identity.html`, `/agreement`, `/sw.js` all == lane bytes + FIX3/bridge/footer assertions); real Chromium probe at 390×844 + 1440×900 (two cycles); `check-design-laws.py` 27 violations on new AND base — **identical, zero new**.

## What I proved by real taps/measurements (r8, final probe `evidence/probe-r8-bridge-removal.json`)

Phone 390×844:
- Lands directly on `screen-cover` (video page). Bridge strings: all 3 absent. PROMAX PLAYER, title, WATCH NAYA'S WELCOME, audio 0:00/4:18 (duration 258.15s), LET'S GO all present.
- **Fits:** scrollHeight 844 == innerHeight 844 (`fits_no_scroll: true`), no horizontal overflow. Cover bottom 781, LET'S GO bottom 735, footer "agreement" bottom 830 — all in viewport.
- **Ticker scrolls at rest:** `.scroll` present, `play_state: running`, `anim_name: tickmove`, track moved **174px in 3s**; screenshot shows it mid-scroll ("...YA, YOUR GUIDE TO A NEW INTERNET!").
- **LET'S GO tap (#btnStart):** active screen becomes `screen-slide`, station "THE OLD WAY", first slide text "Look at this desk, my friend…" — it goes right into the agreement.
- **Footer tap:** `aria-expanded: true`, all **12/12** links visible (Terms, Privacy, Cookie, Refund, Acceptable Use, Community Guidelines, Copyright/DMCA, Ambassador Terms, Membership & Billing, Young Citizens, Accessibility, Disclaimer).

Desktop 1440×900:
- Same landing, no bridge strings. scrollHeight 900 == innerHeight 900, no horizontal overflow. Footer bottom 886, LET'S GO bottom 741, both in viewport. Ticker: no `.scroll` (title fits whole — correct, unchanged). LET'S GO tap → `screen-slide` / "THE OLD WAY". Footer tap → 12/12 links.

## Shared-defect-list items that apply (Gate 2/4 — checked before starting)

- **U2 (flat):** no new flat elements — FIX3 is spacing/height only; the deck's depth, rims and press states are the base bytes, untouched.
- **U5 (dead taps):** LET'S GO and the footer toggle both tapped and proven to land (slide screen; 12 links). No dead taps introduced.
- **U6 (gray/under-17 text):** no text touched; the laws checker is identical to base (27 pre-existing, zero new).
- **U8 (invented parts):** nothing invented — one CSS block appended to the harvested base; family vault fingerprint verified before building.
- **U9 (stale build):** fresh r8 link; r6 already dead (404); r7 untouched and still serving fix7. Staged bytes re-fetched and hash-matched, never trusted from the deploy call.
- **U10 (clipped/below-fold):** F1 + F2 above — the two real defects, both fixed and measured.
- **U12 (unescaped quote kills the page):** all 3 inline scripts `node --check` PASS in the build.
- Mail/Walkthrough/Certificate/Hub/Dashboard/PI/Intel items: do not touch this page. Certificate items C1–C8 apply to identity.html, which this round copied byte-for-byte and did not modify.
- **Added to the shared list this pass:** new `AGREEMENT` section, items A1–A4 (bridge gone; cover fits; ticker scrolls at rest; footer is one link).

## Collision guard (fix7 still running — READ THIS)

- I never touched fix7's files, its r7 worker, or its KV key. My r8 worker is a NEW worker with a NEW KV key; fix7's r7 worker was never PUT to or deleted by me.
- **Fix7 moved during my round, twice, by its own hand:** lane identity.html 613,268 B sha `7f1348a3…` (10:45 rebuild) → 613,265 B sha `3ca0ed6a…` (10:58, and r7 re-deployed to those bytes) → 613,267 B sha `630b667b…` (re-deployed again before my final verify). My r8 embeds the **613,265 B snapshot** — the bytes r7 served when I re-fetched mid-round — and staged r8 `/identity.html` verifies byte-identical to that snapshot. The final verify's collision-guard line FAILed only because r7 has since moved on to `630b667b…` (fix7's own redeploy, after my snapshot). **I did not clobber fix7: r7 still serves fix7's own latest bytes, and r8 is independent.** The coordinator should confirm with the fix7 lane which identity bytes are current before any merge.
- The first probe's LET'S GO "failure" was my probe's selector bug (straight apostrophe vs the button's curly `’`), not a page bug — re-probed via `#btnStart` and it lands.

## §11 check, in writing (design laws + five gates)

- **Laws read before design work:** `THE-NAYA-DESIGN-LAWS.md` (full) + `THE-PLAYBOOK.md` + `DESIGN-INTELLIGENCE-REPORT.md` + `SHARED-DEFECT-LIST.md` + `team-nitro/AGENTS.md`. Applied: §9 viewport auto-optimization (the page now fits the viewer's viewport exactly); §2.3 scale (no text resized — the ticker scrolls instead of shrinking); §11 harvest-never-invent (base + one appended block, diff-proven); §12.13 don't touch what he didn't ask to touch (identity/portal byte-identical; live untouched).
- **Checker:** `check-design-laws.py` on the new agreement: **27 FAIL, identical to the base** (same lines, same rules — all pre-existing sub-17px sizes in the base file). Zero new violations. These are the base file's standing violations, not this round's; the round changed no text sizes.
- **Gate 1 — Is it right?** Yes: staged only, the fix is his ordered removal + measured fit, nothing live, nothing to him directly.
- **Gate 2 — Is it what they truly need?** Yes: the bridge is gone from the staged flow (it was never in the staged bytes — the live bridge is a live-deploy question, not a staged-bytes question, and I name that plainly rather than claiming to have removed it from live), and the cover now fits with the footer visible.
- **Gate 3 — Is it mine to do?** Yes: staged agreement only, on a new worker + new KV key; fix7's lane, worker and key untouched; no money, no credentials, no destructive action.
- **Gate 4 — Is now the time?** Yes: the round is his 10:51 MST order; build → gate → KV → worker → verify → two probe cycles landed inside the hour.
- **Gate 5 — Can I prove it?** Yes: build 26 PASS, gate 10/10, staged verify 11/11, probe numbers + screenshots below.

## Evidence

- `evidence/build-bridge.log` — build ALL PASS (26 checks).
- `evidence/deploy-gate-bridge.log` — deploy gate ALL PASS (10 gates).
- `evidence/kv-put-r8.log`, `evidence/kv-put-r8b.log` — KV PUT 200 + read-back MATCH (both cycles; first cycle needed a 45s propagation wait after a 404 read-back).
- `evidence/worker-put-r8.log` — worker PUT 200 (deployment `e7ac8a86…`) + subdomain enabled.
- `evidence/verify-bridge.txt` — staged verifier 11/11 (plus the collision-guard line showing r7's own redeploy — see above).
- `evidence/probe-bridge-removal.json` + `evidence/probe-r8-bridge-removal.json` — baseline + final probe numbers.
- `evidence/probe-r8-phone-cover.png`, `evidence/probe-r8-desk-cover.png` — final cover at both widths (ticker mid-scroll on phone, footer "agreement" visible at the bottom on both).
- `evidence/probe-r8-phone-after-letsgo.png`, `evidence/probe-r8-desk-after-letsgo.png`, `evidence/probe-r8-*-footer-open.png` — tap proofs.
- `evidence/design-laws-bridge.txt`, `evidence/design-laws-bridge-base.txt` — law checks (identical).
- Scripts: `build-agreement-bridge.mjs`, `build-worker-bridge.mjs`, `deploy-gate-bridge.mjs`, `verify-bridge.mjs`, `kv-put-r8.py`, `enable-subdomain.py`, `probe-bridge.py`, `probe-r8.py`.

## Owed / honestly unproven

1. **GitHub filing not done in this round.** The branch `portal-frontpage-fix-20261125-r6` head moved twice while I worked (fix7's own commits); the fix7 commit script's head assertion (`2d532978…`) no longer holds. Filing needs a fresh head read + adapted commit script — owed, flagged here, not silently skipped.
2. **Live bridge NOT removed by this round.** The bridge is a live-deploy state (`nayanet.app/agreement`), and this round was staged-only by order. Staged has no bridge; going live is Shawn's tap, and the live deploy must be verified by a live read-back after it happens.
3. **Video play not tapped.** The facade play button (YouTube iframe) was not clicked in the probe — playback needs the live browser/iframe path and was out of this round's scope; the audio element's duration (258.15s = 4:18) and the 0:00/4:18 labels were measured, not a play-through.
4. **Fonts render in fallback serif in the probe** (Google Fonts fails through the forwarder with `ERR_CERT_AUTHORITY_INVALID`, as in fix6/fix7) — layout measurements are unaffected, but the screenshots show fallback type, not Marcellus.
5. **Desk poster letterboxing:** the welcome image sits centred in its 16/9 frame with black bars left/right (pre-existing poster presentation, `object-fit: cover` on a portrait-ish poster). Not clipped, not a scope item — named, not fixed.
