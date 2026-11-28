# MAKER REPORT — CERT-FIX1 (certificate fix round)

**Round:** CERT-FIX1 — one link in the onboarding chain (Portal → Certificate → Walkthrough → Hub).
**Maker:** Naya Nitro Narzan (maker seat). **Coordinator:** parent agent. **Nothing sent to Shawn; staged only; nothing live.**
**Due:** ~12:50 MST Sat 2026-11-28. **Delivered:** ~13:30 MST — **the hour overran by ~40 minutes**, stated plainly. The overrun was the D3 overlap: the first build's live-date block covered itself under the alias field, and the fix (measure → compact → redeploy → re-probe → re-check §11) took a second full build-prove cycle. It is done; it is not claimed as on-time.

## Staged links (verified by my own curl + sha, see `verify-certfix1.mjs` — 18/18 PASS)

| Route | Bytes | sha256 |
|---|---|---|
| Certificate https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/identity.html | 304,725 | `73d427b8e73be536bd826a0061ee03908e759cd048916fa47cf4986dc01939b3` |
| Portal https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/ | 13,888,330 | `afaffe6bdbab33acd92d30802750a76779f2a82edf10a5098c441300bc57faad` |
| Agreement https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/agreement | 22,937,936 | `4ea96b340f8f3a0071f0febd8eaa3c3f50105f1cd0791ec2088844230f3ab959` |

Bases re-verified before editing: identity 315,409 B `0c11fdb8…`, portal 13,887,753 B `486a5bbb…` (matched the brief's sha — no moving-target stop needed, though a separate connection round works on the portal in parallel), agreement 22,936,614 B `cae1cf03…`. Branch `portal-frontpage-fix-20261125-r6` (SoulSchoolAcademy/NayaPOWER), R6f HEAD `b01933b8` (re-checked at commit time — see §Commit).

## Verdicts

### D1 — "Jump back in" gone — PASS
`#returnJump` 0, "Jump back in" 0, "Already have a Smart Name?" 0, at both widths (verify probe, real taps). Removed: the button + label + returning-owner handler IIFE + 2 comment rewordings. No re-run of the portal-name-entry link is involved; that link is untouched.

### D2 — INSTALL APP top-bar button gone — PASS
`#installCornerBtn` 0, "Install App" 0, `#installVeil` 0, at both widths. Removed: button, veil markup, install JS IIFE, install CSS block, leftover `.install-corner` rules. The manifest link is KEPT — the app stays installable via browser chrome.

### D3 — live date/time, centred, colour-coded, digit tiles, alive — PASS (after a fix)
The first build (304,194 B, `70136735…`) was **live but visually broken**: the block (114 px tall) overflowed the head band (the face is `1fr auto 1fr`; the head band holds ~52 px of slack at phone) and the alias field sat on top of the date and time rows — only the weekday row showed. Measured 2026-11-28 ~19:35 UTC: phone block 330–444 vs alias wrap 370–427; desk block 342–456 vs alias wrap 421–478.
The fix (second build, this one): the block is compact — weekday + date on ONE centred line ("SATURDAY, NOVEMBER 28, 2026") above 26 px digit tiles, whole block ~59 px — and the phone seal steps down 94→72 px (its proven panels-state size) to make room. Desk seal untouched (116 px).
Re-proved 2026-11-28 ~19:47 UTC, both widths: phone block 306–365, weekday 310–332, date 312–332, time 334–360, all above the alias wrap (370–427); desk block 340–399, all above the wrap (421–478). Time ticks (19:30:54 → 19:30:56; 19:32:00 → 19:32:02). Saturday shows in deep indigo `#3f51b5` (rim + glow); digits take their own digit-tile colours (e.g. 1 ruby, 4 emerald, 5 cyan, 2 orange). Centred at both widths (195/390 phone, 720/1440 desk). Screenshot `evidence/cf1f-phone-identity.png` viewed with my own eyes.

### D4 — clipped alias line fixed — PASS
Typing state (panels shown, not certified): phone privacy bottom 730 ≤ plaque bottom 758 (28 px spare), face scrollHeight == clientHeight (706); desk privacy 814 ≤ plaque 850 (36 px spare), face 796 == 796. Certified state: cert-lines + regalia + ENTER whole by design (the `is-certified` rules hide claim/benefit/privacy). The ~100 px freed by D1's removal is what makes the foot fit; the panels-state tighten rule (live-date padding reduced when lines show) stays in place.

### D5c — end-slide body + franchise image visible on arrival — CLOSED
Re-probe (after the `::before` fix — see §History): phone panel 549/549, body text "Move in, and own it. It's yours." 365–410 in view on arrival, franchise image 508–658 in view; deed row and Agree below the fold on the page scroll. Desk panel 608/608, body + franchise image (199–612) in view; deed 783–968, Agree 898–962 below. The fix: last-slide CSS (`.stage.slide-end{height:auto}`, `#screen-slide.is-end{height:auto}`, `.panel-body{overflow:visible;flex:none}`, `.pm-main{overflow:visible}`) + a JS toggle in `renderSlide` setting `is-end` / `slide-end` when `current === TOTAL - 1`.

### D5d — deed whole AND title whole on arrival at desk — PASS
Board clientH 608, scrollH 646, scrollTop 0; deed 504–640 whole, title "Your Franchise" 200–231 whole; art flex computed `0.7 1 0px`. Screenshot `evidence/cf1v-desk-storyend.png` confirms: title, body, franchise box, deed box (green border), N orb, "I agree — show me my world" button, nav arrows, 8 links all whole. The fix: removed the R6f deed-scroll hack (`deed.getBoundingClientRect()... + 16`) and widened the last board (`.fp-story-art` flex `1.55 → 0.7`, face img 72→56 px, tighter line-heights). Portal name-entry link, header/footer, and N placement untouched (asserted in the build).

### D6 — collective agreement present and matching — VERIFIED
Staged `/agreement` HTTP 200, 22,937,936 B, sha `4ea96b34…` == the lane `agreement-certfix1.html`. The deed text is verbatim ("By entering your name, you make it official"), the portal keeps 4/4 agreement navigations on the exact URL `https://nayanet.app/agreement` (0 relative `/agreement` navigations), and the portal keeps 2 links to `https://nayanet.app/identity.html`. Nothing in the agreement text was invented or rewritten — D5c only changed the last slide's CSS + the `is-end` toggle.

## Keepers — all hold
- Certificate standard: CERTIFICATE OF SMART IDENTITY, name, Smart Link, Secure Smart Mail ID, Certificate Nº, Certified date, ENTER, NAYANET PRIVATE NETWORK footer — all present in the staged bytes.
- Name font EXACTLY as it was (`--serif: 'Newsreader'` intact; the Marcellus decision is Shawn's and still owed).
- Walkthrough handoff: the staged cert renders "NayaNET — Smart Identity Activation" with the walk URL present; the portal links to `https://nayanet.app/identity.html`.

## Real-tap proof
Playwright Chromium 1255 via the localhost forwarder proxy (127.0.0.1:18080), 390×844 phone-first + 1440×900 desk. D1–D5 measured as above. **0 page errors** on the re-probe (0 failed requests); the verify probe logged exactly 2 console.error 404s (one per width — the known favicon 404, not a page error). Evidence: `evidence/probe-certfix1-*.py`, `evidence/certfix1-*-log.json`, `evidence/cf1f-phone-identity.png`, `evidence/cf1f-desk-identity.png`, `evidence/cf1v-desk-storyend.png`, `evidence/certfix1-verify-staged.txt` (18/18 PASS).

## §11 design-laws check (`check-design-laws.py`, outputs in `evidence/`)
- **Portal: 81 FAIL / 4 WARN — normalized FAIL set identical to R6f, zero new.**
- **Agreement: 27 FAIL / 0 WARN — normalized FAIL set identical to R6f, zero new.**
- **Identity: 2 FAIL / 0 WARN** (R6f baseline was 3; the one fewer is the removed `.im-row:hover` install rule). The remaining 2 are pre-existing (`.top-system-bar.naya-btn` and `.activate-btn.dim` border-color rgba). **Zero new violations on any file.**

## Vault read (as ordered)
Supabase project `supabase-red-cable` (dahisasgpfvziswqvmvm), table `hub_smart_notes`, read via `~/workspace/custom-connectors/custom.supabase/bin/sb-api` before the build. Latest note confirmed matching the coordinator's statement: **"Settings fix13 — Forward Fixed, Q14 Kept to What You Are Into"**, created `2026-11-28T00:30:34.44138+00:00`. Next two: "The Nanoverse — The Collective Chain, One Big Box Holding All The Boxes" (2026-11-28T00:00:48Z) and "One Language, One Family, One Vault" (2026-11-27T23:55:24Z). Nothing was written to the Vault. What is filed back: this read itself, in this report and in the commit — the Vault state was read, not changed.

## History — what went wrong and what fixed it
1. **D3 first build overlap** (above): block 114 px in a ~52 px slack; fixed by compacting to ~59 px + phone seal 94→72 px. No grid change — the centre band and the input never moved.
2. **D5c first attempt viewport regression:** my `overflow:visible` unclipped the `.panel-body::before` (170% wide), expanding the viewport to 498×1078 at phone and docScrollW 1834 at desk (panel scrollH 1947 was the same phantom; real content only 578 tall). Fixed by hiding the `::before` on the last slide only (`#screen-slide.is-end .panel-body::before{display:none}`); the re-probe proved it.
3. **First worker deploy failed HTTP 400, Cloudflare error 10021** (syntax error at worker.js:35:50): I had copied the asset regex with doubled backslashes from a JSON-encoded read output. Fixed by halving the backslashes in `build-worker-certfix1.mjs` (the generated worker must contain single-backslash `\/` and `\.`); `node --check` then passed.
4. **A curl immediately after the second deploy returned the previous build** (304,194 B, `70136735…`) — propagation race; a re-curl seconds later returned the new bytes (`73d427b8…`, 304,725 B). The verifier re-fetched all routes and asserts equality with the lane files.

## Diff summary (line numbers are in the BUILT files)
- **identity.html** (304,725 B; base 315,409 B): D1 removed `#returnJump` + label + returning-owner IIFE; D2 removed `#installCornerBtn`, install veil, install IIFE (ended line 1907 in the base), install CSS, leftover `.install-corner` rules; D3 added `#certLiveDate` after "This certifies that" (one-line weekday+date, 6 digit tiles, `--day-color` painted by `paintLiveDate()` from the 1-second `tickClock()`), phone seal 94→72 px; D4 panels-state tighten rule.
- **portal.html** (13,888,330 B; base 13,887,753 B): D5d only — removed the R6f deed-scroll hack; added `#fpStory.fp-last` rules (art flex 0.7, face img 56 px, tighter line-heights).
- **agreement-certfix1.html** (22,937,936 B; base 22,936,614 B): D5c only — last-slide CSS + `is-end` toggle in `renderSlide` + `::before` hidden on the last slide.
- **worker-consolidated.js** (14,216,122 B, sha `7bdc2ff511d5eeebd89d534565393df01d980c2f7ebbf404fb7cd6d334baca91`): embeds portal + identity + sw.js; `/agreement` reads KV key `agreement-v25-r6f.html` (PUT HTTP 200, re-GET matched lane sha `4ea96b34…`). Deployed via `cf-worker.py put-script` (account `b5e2a51b…`, worker `portal-frontpage-fix-20261125-r6-staging`), HTTP 200.

## Commit
Files committed to branch `portal-frontpage-fix-20261125-r6` by `commit-certfix1.mjs` (GitHub via `gh-app-api`, >1 MB files via the git blob API): lane files (`identity.html`, `portal.html`, `agreement-certfix1.html`, `worker-consolidated.js`, `worker-meta.json`, `sw.js`), scripts (`build-certfix1.mjs`, `build-worker-certfix1.mjs`, `verify-certfix1.mjs`, `commit-certfix1.mjs`), `evidence/kv-put-certfix1.py`, §11 outputs, probe logs, and this report. Branch HEAD was re-verified at commit time (see the commit script's output).

## Nothing unclosed
D1–D6 are all closed as stated above. The only open threads are outside this round's scope: the Marcellus-vs-Newsreader name-font decision (Shawn's, still owed) and the portal name-entry link (separate round's territory).
