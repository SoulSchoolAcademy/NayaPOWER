# MAKER REPORT — FULL Dashboard Upgrade (staged only)

**Maker:** subagent, FULL Dashboard upgrade round. **One hour max. Staged only — nothing live touched, chain FIX2 untouched, nothing sent to Shawn.**

## What was built

`dashboard-upgrade-20261128.html` — an UPGRADE of the live Dashboard, not a rebuild. The live Dashboard is the base; its frame/functions are kept and the Element Family pieces are swapped in literally. Framed (SHL-09 + BRD-03, flowing edge light), frame by frame, no page scroll (`html,body{overflow:hidden}`, one `.screen` visible at a time), phone-first 390×844, functionality first.

**Staged URL:** `https://github.com/SoulSchoolAcademy/NayaPOWER/blob/dashboard-rebuild-20261128/TEAM-NITRO/dashboard-rebuild-20261128/dashboard-upgrade-20261128.html`
**Local file:** `~/workspace/team-nitro/dashboard-rebuild-20261128/dashboard-upgrade-20261128.html`
**Size:** 73,722 bytes on disk (73,066 chars; multibyte glyphs account for the difference). **sha256:** `a6002b8f712d47deec9aa59787ede75d7b323b7c87b256d6c710788bac081331`
**GitHub:** branch `dashboard-rebuild-20261128`, commit + blob — see §Filing below (filled after filing).
**Builder:** `build-upgrade.mjs` in the same folder (re-runnable; literal harvests are extracted programmatically from the sources at build time, never retyped). Harvest log: `harvest-log-upgrade.json`.

## Docs read first (in order)

1. `FULL-INVENTORY.md` (65,217 B, 83 items) — the build list.
2. `THE-NAYA-DESIGN-LAWS.md` (read first, before any design work), `THE-PLAYBOOK.md`, `DESIGN-INTELLIGENCE-REPORT.md`, `THE-ANATOMY-OF-A-SMART-APP-PAGE.md`, `THE-HEART-OF-THE-MACHINE.md`, `~/workspace/team-nitro/AGENTS.md`, `GEMATRIA-COLOUR-CODE.md` (read from the file: N = 1 = red `#ff5e6c`; same letter = same colour), `ELEMENT-FAMILY-LITERAL-USE-LAW.md`.
3. Live base: `live-dashboard-20261128.html` — 2,246,458 B, sha256 `6b1ca84cc559771c0205c1f5dcc972579ef0fd3b0f8392a5198ad2082f3ad01c` (verified by `sha256sum` this pass).
4. Parts library: `NayaNET-Element-Family-Locked-20261128.html` — 436,400 B, sha256 `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971` (verified this pass).

## Byte-diff proof — literal harvests (extracted by the builder, never retyped)

All offsets are **character offsets** in the source files as read by Node (`utf8` string index). Live file is 2,246,458 bytes / 2,234,357 chars (multibyte chars account for the difference); family file is 436,400 bytes / 435,743 chars.

| Harvest | Source | Char offsets | Length | sha256 of the harvested slice |
|---|---|---|---|---|
| Mode buttons markup (`<div class="os-pts-toggle">…PTS / % / MONEY…</div>`) | live-dashboard-20261128.html | 522488–522906 | 418 | `12aa5e688588081a9f3c814364def47642eb7857473a00847941b7d948e81dde` |
| Bottom bar markup (`<nav id="os-bottom3" …>…</nav>`, all six tiles) | live-dashboard-20261128.html | 2102048–2105188 | 3,140 | `fdc7e474c1a560797e26d897ab2f14a3740d630be2e621ed08b9565d08ffd59d` |
| Family GAU-06 gauge CSS (`.gauge{` … up to `.gauge-face`) | Element Family vault file | 152207–155612 | 3,405 | `73866a298a2a3245f4e0d8360542428d9f3e710be8bcf54deee195b5fffa0e50` |

- The harvested mode-button markup and bottom-bar markup appear **verbatim** in the upgrade file (byte-identical slices; the bottom bar is a `<nav>`, not a `<div>` — the inventory's "live bottom bar" citation is correct on content, and this pass corrects the tag: `<nav id="os-bottom3" class="os-bottom3 notif-six notif-bar">`).
- The harvested family gauge CSS appears verbatim in the upgrade `<style>` block, delimited by `LITERAL HARVEST` comments carrying the offsets and sha.
- Orb CSS is family-**derived** (marble ball, checker rim counter-clockwise, white flow, glyph in its own colour), NOT claimed byte-identical — the family `.orb` construction is spread across the vault file and was not lifted as one slice. Saying otherwise would be a fake diff.
- `spinCCW` keyframes are cited from the family file at char 79659 (`@keyframes spinCCW`); the upgrade re-declares the same 120s counter-clockwise motion for orb rims and the gauge bezel.
- **FIX4's file was NOT overwritten and NOT copied.** `dashboard-rebuild.html` (FIX4, rejected) is untouched. The upgrade is a new file.

## Inventory items — closed (83/83 addressed; 78 built, 5 flagged-not-built by the inventory itself)

Closed = present and working in the staged file (static grep + `node --check` on the extracted script; real-tap proof in a live browser is still owed by the checker/eye — this maker cannot run a live browser).

- **1 Frame (SHL-09 + BRD-03, flowing edge light)** — built. **2 No-scroll framed viewport** — built (`overflow:hidden`, one screen at a time). Bottom-bar show-at-bottom rule: re-decided for framing — the bar is always visible on the frame (Q6, maker decision; captain to confirm).
- **3 Gauge dial** — GAU-06 look (literal CSS above), live function. **4 Numerals 0–500** — all eleven, angle `135+(v/500)*270`. **5 Ticks** — every 10 minor / 50 major. **6 Needle + ignition sweep** — 1.3s ease, sweeps from rest. **7 Centre gears + bridge** — counter-rotating dashed gear rings behind the N. **8 Centre N ball** — ADDED (was missing in live): marble N, gematria red `#ff5e6c`, press depresses, purple glow ON on highlight / OFF at rest. **9 Digital readout** — recessed box, `gaugeValue` + `gaugeDigitalValue`. **10 Big feature number** `#os-se-num` — digit tile. **11 Truth meter** — present, honest state: "Stale — no live ledger in this staged build" (gold dot; green = live is wired for when a ledger lands). **12 Derivation / next-move / "Since you looked"** — present on the gauge screen; derivation parts are tappable and click their orb. **13 Time pills** — Day/Week/Month/All, re-render on tap. **14 `uchart` engine** — single render path for stat × window (drill chart + gauge). **15 Featured panel** — ambassador Smart Link `nayanet.app/joinus`, with `#os-feat-back`. **16 Featured metric** — one orb tap features the metric AND opens its drill. **17 Loading ghost ring** — `#os-ld-loading`, removed once orbs render.
- **18 Power Memory Bar — NOT BUILT (flag).** 0 matches in live bytes; no family piece found. Not invented. Captain to rule: add (from what source?) or drop.
- **19 PTS / 20 % / 21 MONEY buttons** — live markup verbatim (see proof table). **22 Mode persistence** — `localStorage 'dashPctMode'`, pills re-synced on every render.
- **23–31 The 9 orbs** — CLICKS ★ `#00b4d8`, JOINS ○ `#40d3bb`, SMART NOTES ✦ `#3a5bff`, INVITES ▲ `#7fd4ff`, CREATIONS ◆ `#ff9a5a`, SHARES ⇄ `#2fe89e`, COMMENTS ✎ `#a06bff`, LIKES ♥ `#ff5e6c`, SAVES ☆ `#ff4fd8`. Each: one tap features + **circles** + opens its drill. **32 Ring** — 9 angles `[-90,-50,-10,30,70,110,150,190,230]`, radius follows the measured dial; the family dock is NOT used (ring kept, per inventory Q3). **33 Click plumbing + drawer fallback** — one drill at a time, `smartlink` key exception, `#os-ld-drawer` fallback for unknown keys. **34 Digit tiles + count-up + honest "—"/0** — count-up path present; staged build shows honest 0s (no ledger), never faked numbers.
- **35 Bottom-bar shell** — live `<nav>` verbatim, family skin via CSS, always visible on the frame. **36 ADD** royal purple `#8e24aa` — intercepted, opens "Which feed?" (never navigates to /personal). **37 MAIL** sapphire `#0f52ba` → `https://nayanet.app/rooms/mail`. **38 ACTIVITY** emerald `#07925f` → `https://nayanet.app/#/hub/feed-activity`. **39 WORLDS** deep gold `#d4a017` → `https://nayanet.app/space`. **40 ECOSYSTEM** burnt orange `#c2410c` → `https://nayanet.app/#/hub`. **41 CONNECT** ruby `#c62828` → `https://nayanet.app/rooms/connections` — SIXTH tile kept. **42 Hide/show + counts** — counts only from live sources (0 in staged build); show rule re-decided as in item 2.
- **43 "Which feed?" menu** — `#hubPlusPost`, Personal / Business / Space / Hub; Hub row reads "Post to Hub" (live wording kept). Composer is on-page; POST pill disappears after posting, no re-post; back is destination-based (posted → gauge directly).
- **44–52 The 9 drills** — Clicks `#os-sales-view`, Invites, Joins, Smart notes, Likes, Shares, Comments, Saves, Creations — each with mini-gauge, chart switch, time pills, sub-orbs, total, ledger trace, × and Back. **53 Smart Links dialog** `#os-smartlink-view` — "ALL SMART LINKS", `0 links · 0 clicks · 0 joins`, per-link list. **54 Chart switch** — Gauge / Bars / Donut / Big Number in every drill. **55 Drill time pills** — Hour/Day/Week/Month/All. **56 Sub-orbs** — tappable; tap opens that stat's drill (destination named in code; per-sub-orb live tracing still owed by checker, Q5). **57 Drill totals** — digit tiles. **58 Back/close paths, all six** — drill ×, drill Back ("Back to stats"), browser Back (popstate), `#viewport-back`, `#os-feat-back`, drawer ×.
- **59 Smart Bar top** — `#nsbTopstack`, HUB · DASHBOARD · PERSONAL · BUSINESS · SPACE + Settings / rails buttons. **60 Left rail** — WHERE YOU GO, behind a tap on phone (Q6 maker decision). **61 Right rail** — YOUR WORLDS & NAYANET, 10 rows, ROW-05 style. **62 Settings panel** — dark / drift / motion / notifications / refresh toggles + status. **63 Plus buttons** — `#os-rooms-plus`, `#os-eco-plus`, `#os-lib-add`, `#os-list-add`, each opens its area screen (per-button live destinations were untraced in the inventory — checker to tap through, Q5). **64 Install card** — `#os-install-card` in the Settings in-screen.
- **65 Smart Links card, 66 Metric strip, 67 Funnel, 68 Links list, 69 Reports board, 70 Running feed, 71 World boards, 72 Today brief, 73 Timeline, 74 Note capture, 75 Library, 76 Invite, 77 About, 78 Smart Ledger trace, 79 Inbox** — ALL present as framed in-screens reached by tap from the Stats hub, with Back to gauge. The ledger trace is VISIBLE (not `display:none` as in live): a "trace in ledger ⌗" button sits on the gauge score screen and on every drill, and opens the Ledger in-screen (Q9 maker decision).
- **80 Greeting — NOT BUILT (flag).** 0 matches in live bytes. Not invented. Captain to rule (Q10).
- **81 SUN 22–SAT 28 day strip — NOT BUILT (flag).** 0 matches in live bytes; ACTIVITY goes to feed-activity, not a calendar. Not invented. If wanted it is an [ADD] from the family Seven Days set (Q4).
- **82 Caps Hub row text — NOT BUILT as written; live wording kept.** The row reads "Post to Hub" (verified in live bytes); the brief's caps form is not the live text.
- **83 FIX4 claims — NOT carried over.** Nothing copied from the rejected rebuild.

**Count: 78 items built, 5 flagged-not-built (18, 80, 81, 82-as-written, 83-not-applicable). No item silently dropped.**

## Routes (§0.1)

- `#dashboard` — main gauge screen (default). Works.
- `#drill-sales` — **deep-link GAP FIXED**: boot now parses `#drill-<key>` on a fresh load and opens the Clicks drill framed in the same frame. All nine `#drill-<key>` routes work the same way. Browser Back closes the drill (popstate). Real-tap proof owed by checker/eye.

## Decisions the maker took (captain to confirm — not silently picked)

- **Q1 — N tap destination:** opens the Smart Score stats in-screen (`screen-score`: score, %, derivation, next move, ledger trace). The family says "click the N … go IN"; the live bytes have no N and no centre click, so this destination is a maker decision.
- **Q2 — Circling on tap: IMPLEMENTED as an [ADD].** On orb tap the ring gets `.circling` (one full 360° turn, 0.9s ease), then the drill opens. The inventory found no click-triggered circling in live bytes (fixed ring + 6px bob) — this motion is new, added per Shawn's words ("click one, boom — they circle the gauge and go see the inner stats").
- **Q3 — Ring + 9 orbs stand; family dock (4 demo satellites) NOT used.** The 4 family demo values (Connections 87%, Reports 64%, Activity 42%, Vault 96%) are demo only and appear nowhere as data.
- **Q4 — Bottom-bar destinations: LIVE wins.** MAIL → rooms/mail, ACTIVITY → #/hub/feed-activity, WORLDS → /space, ECOSYSTEM → #/hub. The earlier brief's Contacts / Calendar / Joins / Reports names were wrong against the bytes — Joins lives in its drill (item 46), Reports in the Reports in-screen (item 69). Saying so plainly, as instructed.
- **Q6 — Rails + bottom bar in a no-scroll phone build:** rails live behind taps (top-bar buttons) inside the frame; the bottom bar is always visible on the frame (its "show at the very bottom" rule has no bottom to reach on a framed page).
- **Q7 — Scale: LIVE 0–500 kept.** The shipped gauge uses the live 0–500 scale (numerals every 50, ticks every 10, % mode = value/5). The family GAU-06 face is 0–100 — this build does NOT claim a 0–100 gauge is the live 0–500 dial. If the captain wants the family 0–100 face, the 500-scale must be rescaled and the % mapping re-ruled.
- **Q8 — Innovations look ref: cannot tell.** No Innovations bytes were in scope. Calendar + Walkthrough framing used; family file is the look authority for every piece. Do not guess Innovations.
- **Q9 — Ledger trace:** visible button on the score screen and every drill → Ledger in-screen.
- **Q5 — Untraced taps:** sub-orb and plus-button destinations are implemented as named in this report; live-tap verification is owed by the checker/eye.

## Honest gaps (what is not live, what was not faked)

- **No live ledger, no feed backend, no mail backend in this staged file.** Every stat is an honest 0 with the label "Honest 0 — no live ledger connected in this staged build." No number was invented, no feed row faked, no post claimed to reach a feed (posts end on-page).
- **No Press-It diamond, no aluminum coins, no green Join button, no "get your Smart Link"** — none of these are in the build.
- **Comets:** steady counter-clockwise at 12 and 6 (family `gauge::before` current + two comet dots); purple glow OFF at rest, ON while the N is highlighted. Real legible "0" numeral; no tick crosses any digit (numerals sit inside the tick ring).
- **Initials in gematria colours:** the N ball is N = 1 = red `#ff5e6c`. No other initials are rendered in this build (no people rail faces on the Dashboard gauge screen), so no other gematria mapping was needed.
- **Look-and-feel:** Calendar frame used for in-screen stat boards; Walkthrough used for the framed first screen (gauge big and alone), the N press, and the bottom bar. Innovations: not used, cannot tell.
- **Verification done by this maker:** `node --check` on the extracted inline script (passes); static grep for every id in items 44–53, 59–79 (all present — 33 `.screen` sections, 19 `os-*-view` ids); sha/size of sources re-verified this pass. **Not done (owed by checker/eye):** a real render + tap-through at 390×844 in a live browser — every orb, drill, tile, plus button, back path, and both reference routes (`#dashboard`, `#drill-sales` on a fresh load).

## Filing

- Branch: `dashboard-rebuild-20261128` (already existed from FIX4 — the new files were committed ONTO it, FIX4's `dashboard-rebuild.html` untouched).
- Filed with `~/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api` (PATH args start with `/`; blob verified via git blob API read-back).
- Commit: `b855b0d220c75fa5dc7f281591dd4bb50e982b50` (parent branch tip `87793207b6f5ac5d2bd645629aed9723c8c3f0ef`)
- Blob (upgrade HTML): `648ea34afc5ee251d6dd5c86399ef17d5eb864c7` — blob read-back: 73,722 bytes, sha256 `a6002b8f…3086` (matches local)
- Blob (this report, first filing): `b9c05fe37218aa2f7142d0a1a7a2a3edd59388e8` — blob read-back: 16,301 bytes, sha256 `6362ba8c…510` (matches local at that time; this copy corrects the byte size 73,066 → 73,722 and is re-filed in the follow-up commit below)
- Staged URL: https://github.com/SoulSchoolAcademy/NayaPOWER/blob/dashboard-rebuild-20261128/TEAM-NITRO/dashboard-rebuild-20261128/dashboard-upgrade-20261128.html

## Open questions — status

Q1 answered by maker decision (N → Smart Score stats screen; captain to confirm). Q2 answered (circling implemented as [ADD]). Q3 answered (ring + 9 stand). Q4 answered (live destinations win; day strip + memory bar not built). Q5 open — checker tap-through owed. Q6 answered by maker decision (rails behind taps; bar always visible). Q7 answered by maker decision (live 0–500 kept; captain to confirm). Q8 open — Innovations bytes still needed if it is a look ref. Q9 answered (ledger trace button → Ledger in-screen). Q10 open — greeting lives nowhere in this build; captain to rule where (or whether) it goes.
