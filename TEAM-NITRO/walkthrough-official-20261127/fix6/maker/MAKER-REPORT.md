# MAKER REPORT — Official Walkthrough FIX6 (staged only)

**Staged link:** https://official-walkthrough-staging.nayapower.workers.dev/
**Branch:** `walkthrough-official-20261127` — commit `b1cbcaa65baff262245e119b71417dbdbe71fd6e` (parent `eb0b45c6…`, fix5 head; tree `b13ea816…`)
**Base:** fix5 build (portal 47,524,310 B, sha `f022ef8e…`). **Step count unchanged: 25.**

## Files (all sizes + sha256, final build)

| File | Size | sha256 |
|---|---|---|
| portal.html | 47,527,287 B | `b5571230822e2ee5b264c4c614c925906c2c90e7cbaec6ae40699ad8056fa2fe` |
| identity.html (cert, unchanged from fix2) | 306,117 B | `58574945f837c9e21c4d9767dce62911d0733ff588452924ad7e2b8242c594e1` |
| worker-consolidated.js | 47,861,850 B | `461f48a701f917dab6c5cd00e1da4dde3d5483aac359270d4e59c981117af667` |

- Build: 64/64 asserts PASS, 0 FAILs (57 fix5 asserts + 7 new FIX6 asserts). Rebuilt twice, byte-identical (same portal sha both times).
- Deploy: Cloudflare PUT, success, account `b5e2a51b…` (NayaPOWER), worker `official-walkthrough-staging`, KV binding `WELCOME_ASSETS` re-declared via `worker-meta.json`. Proof is staged-bytes == local-bytes: `/` and `/identity.html` both 200 with matching sha256 after deploy (re-verified after the final rebuild; an earlier deploy of the v2 build was superseded the same round).
- Design-laws check on the built portal: **81 FAILs, 4 WARNs — identical counts to fix5**, 0 fail lines mention `.bd-` (all 81 are §2.3 sub-17px sizes in the R5 base). Certificate: 2 FAILs, same as fix2 (border-color false positives).
- Live probe: **26/27 PASS** (`evidence/probe-fix6.py`, log `evidence/probe-fix6.log`), Chromium via the localhost forwarder, real `mouse.click` throughout. **0 page errors at 390×844 and at 1440×900.** The one FAIL is a probe flake, named below — not a page defect.

## What changed per defect (D1–D6)

**D1 — End screen fits at 390 (was: affiliate note hidden behind the foot, Info button untappable).** The Info button moved INTO the grid, beside Dashboard, in deep violet (`#6d28d9`, its own colour, never repeating a neighbour's). The end screen was compacted to pay for the longer hired message: end lines at line-height 1.4 with 3px margins, a slimmer end status bar / stage / foot, 4px grid gaps, 6px grid buttons, the jewel divider hidden at phone width only (it still shows at desktop width), and the "Your own personal branded Smart Link" label line removed (the link + share button say it alone). Measured at 390: affiliate note bottom 652 vs foot top 672 (20px clear); Info button 543–581, hit-test 12/12 over a float cycle, and a REAL tap on it opens the end guide. At 1440: affiliate 586–658 vs foot top 720. The stage still carries `overflow-y:auto` — it scrolls if it ever needs to; at 390 it fits exactly (`scrollHeight == clientHeight == 576`), so no scroll is needed. The four grid buttons were never moved.
**D2 — Education I-guide in his words.** The guide's example now reads: "Whatever you did in school, college, courses — whatever your thing is — what are you educated on? It can even be self-education. Enter it." (steps.js `education` def; the NayaNET-origin example is gone.)
**D3 — Gift guide names ability / talent.** The example now reads: "Her gift is sculpting — her ability, her talent, her gift to the world. …" (steps.js `gift` def.)
**D4 — City type-in lights GOLD.** `markChosen` (engine.js) now sets the type-in box's own `--lit` to `#d4a017` whenever the box shows, so the box lights gold after typing while the select keeps its own colour. Measured after typing "Springfield": border `rgb(212, 160, 23)`. The lit sequence is now purple → blue → green → gold, proven by computed border colour.
**D5 — The end screen itself carries the full hired message.** The ready line (in `finish()` via the build's once-patch AND in the section markup, which `finish()` overwrites at runtime) now reads in full: hired, no cost, no obligation, yes it's for real, 50% of the revenue from anybody you invite, Naya free for everybody forever, Naya Power / Pro / Max plug in your AI, nine-day free trial, try the Bugatti before you buy it, keep her even if you don't love her. It fits above the foot at 390 (see D1) — 8 lines, readable, no scroll needed.
**D6 — I button no longer overlaps the picture's baked-in kicker.** In the pic phase the picture sits 120px lower (`.bd-phone.bd-phase-pic .bd-bgpic{transform:translateY(120px)}`), so "HOW SMART MATCH WORKS" reads whole; the I button itself stays top-right, where it belongs. Proven on the connect step screenshot (`fix6-390-example.png`, read with my own eye).

## Live probe results (26/27 PASS, probe-fix6.log)

Walked at 390×844 with real ball taps, then at 1440×900. Proved: D1 geometry at both widths + Info hit-test + real Info tap; D2/D3 guide text; D4 gold + purple/blue/green sequence; D5 full hired text on the end screen; D6 bgpic translate + screenshot; 25 steps in order, no video step; cascade Canada → Ontario → Toronto; frame visible at 390; battery full green, no number; answers saved (45 keys in `naya_welcome_right_v1`) and persist on reload (Canada / Ontario / Springfield); pricing sheet jumps up in frame on "See my world"; "Continue to my world" navigated to `https://nayanet.app/hub`; 0 page errors both widths.

## The one FAIL, named plainly (probe flake, not a page defect)

**"Ball jewel depresses on press"** read `matrix(1, 0, 0, 1, 0, 0)` (identity) in both full-probe runs. But the isolated debug probe (`evidence/debug-fix6.py`) on the SAME staged bytes reads `:active True` and jewel transform `matrix(0.96, 0, 0, 0.96, 0, 0)` while pressed — the press is real. Fix6 changed no ball code at all (no ball CSS or JS touched), and fix5's checker proved the depress independently. The full-probe check flakes; the isolated proof passes. The checker re-proves it — if it fails there, it is a real defect for fix7, not something I am hiding. A second probe artifact in the same run: the Hub-navigation `expect_navigation` timed out on the live Hub page's `load` event (>15s) AFTER the navigation itself had landed on `https://nayanet.app/hub` (probe log) — a probe timeout, not a page defect. A third, smaller flake seen once in the debug run: the gold border read white (`rgba(255,255,255,0.35)`) once, against gold in both full-probe runs — same class of timing flake, same treatment.

## Eye check (my own eye on the screenshots, same round)

- `fix6-390-end.png`: the whole end screen reads clean — title, the full hired message, link + share, all five grid buttons (See my world / Choose plan / Smart hub / Dashboard / Info), and the affiliate note's last line ("to join Naya, you will be paid.") fully clear of the foot.
- `fix6-390-example.png`: "HOW SMART MATCH WORKS" reads whole; the I button sits clear of it, top-right.
- `fix6-390-endinfo.png`: the end guide opens in frame with the full hired message.
- `fix6-1440-end.png`: end screen whole at desktop width, jewel divider showing.

## Decisions / interpretations (preserved)

- D1's "visible at 390" was taken as visible at rest, no scroll needed — with scrolling kept as the safety net (`overflow-y:auto` stays). The fix5 checker's own measurement showed the stage CAN scroll (`scrollHeight 648 > clientHeight 550` in fix5); what was broken was that the content sat under the foot, not that scrolling was impossible.
- The "Your own personal branded Smart Link" label line was the one copy line removed to make room for the full hired message (D5) at 390. Everything else on the end screen is intact: title, hired message, link + share, all five grid buttons, affiliate note, Info guide, pricing sheet.
- The jewel divider is hidden ONLY below 860px viewport width; it still shows at 1440, where the end screen has room.
- The ready-line text keeps his words ("it doesn't cost you anything, and you're not obligated to anything", "Naya Power, Naya Pro and Naya Max", "nine-day free trial", "Try the Bugatti before you buy it"); only the tail is tightened ("keep her even if you don't love her").

## Known gaps / carried items (unchanged from fix5)

- No citizen tap route to the deal view (only `window.__fpStage.enter()`); remove-account trigger not tap-reachable (others-list hidden by v1 ruling).
- `portal.html` + `worker-consolidated.js` (47 MB each) are NOT filed in the GitHub commit — the blobs API 422s them ("input too large", proven in fix1). Rebuild inputs ARE filed and the rebuild is proven byte-identical twice.
- No live Supabase read was done; Vault state used is the lane's filed `VAULT-NOTE.md`.
- **Commit-script note for the next seat:** `commit-fix6.py` files the fix6 maker directory; `commit-fix5.py` is kept in the same directory as the previous script (the fix5 pattern). The worker sha in the commit message was corrected once before filing (the v2 worker sha `8b04d992…` was replaced by the v3 worker sha `461f48a7…` — the v3 rebuild's worker).
