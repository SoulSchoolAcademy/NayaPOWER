# NayaNET live doors receipt — 2026-12-15 (morning)

Collected 2026-12-15 06:42:26 to 06:42:32 MST (UTC-7), America/Vancouver. Method: curl from the box, read-only. GET for every door except mail; mail.nayanet.app was requested with HEAD only (curl -I) and no body was saved or read. No browser, no rendered walk, no logins, no forms, no writes to nayanet.app, nothing posted. Bodies were saved decoded (the server sent zstd); byte sizes below are decoded body sizes, as on 14 Dec. Raw headers and bodies are under raw/doors/; front door measures are in raw/frontdoor_measures.json.

## What answered

- The front door https://nayanet.app/ answers HTTP/2 200 with no redirect. Body 1,017,066 bytes, sha256 c855fc41ac7a2c69c40e3643116b2f5903994d3e4a7805f5ee3523d00fbd7b2a. Title: "NayaNET — The Intelligent Network: Create, Learn and Grow with AI". Its response carries last-modified Tue, 15 Dec 2026 05:22:27 GMT (14 Dec 2026 22:22:27 MST). (raw/doors/nayanet_app_.hdr)
- All 13 named doors answer HTTP/2 200 with no HTTP redirect, mail included (headers only).
  - about.nayanet.app (1,319 B) and dashboard.nayanet.app (1,323 B) are small pages that say the page lives inside NayaNET and send the visitor on by meta refresh (2 s) and script to https://nayanet.app/, or to /<alias> if the browser has a saved alias. Same bytes as 14 Dec.
  - settings.nayanet.app (566 B) says "Your settings live at your own address" and goes to /<alias> by script only if a saved alias exists. Same bytes as 14 Dec.
  - smartscore.nayanet.app still has the title "School of Wisdom — NayaNET".
- Of the 14 key paths, 13 answer 302 to https://nayanet.app/personal (200, "Your Personal Home — NayaNET", 10,518,475 B). /facebookalternative answers 404 "That Smart Link doesn't exist", and its link points to https://nayanet.live/.
- /wisdomtest (proposed, not a door, not counted) answers 302 to /personal, the same as the key paths.

| URL | kind | status chain | final URL | bytes | sha256 (first 16) | title | vs 14 Dec |
|---|---|---|---|---|---|---|---|
| https://nayanet.app/ | named door | 200 | https://nayanet.app/ | 1017066 | c855fc41ac7a2c69 | NayaNET — The Intelligent Network: Create, Learn and Grow with AI | changed |
| https://about.nayanet.app/ | named door | 200 | https://about.nayanet.app/ | 1319 | afc9e94cd8315008 | NayaNET — Your About Page | same bytes |
| https://mail.nayanet.app/ | named door (headers only) | 200 | https://mail.nayanet.app/ | not given (HEAD, no content-length header) | — | not read (headers only) | — |
| https://calendar.nayanet.app/ | named door | 200 | https://calendar.nayanet.app/ | 797832 | c09d3a5cea1d3107 | Smart Calendar — Your Days, Organized on NayaNET | same bytes |
| https://project.nayanet.app/ | named door | 200 | https://project.nayanet.app/ | 130750 | 01a1040ee7ea8fab | Project Intelligence — NayaNET | same bytes |
| https://wisdomladder.nayanet.app/ | named door | 200 | https://wisdomladder.nayanet.app/ | 51272553 | 78d26fa4174f9381 | The Wisdom Ladder — A Story of Wisdom on NayaNET | changed |
| https://nayanet.app/hub | named door | 200 | https://nayanet.app/hub | 10309350 | d7c1a4a7d4a02216 | The Hub — NayaNET | changed |
| https://connections.nayanet.app/ | named door | 200 | https://connections.nayanet.app/ | 84908 | f946e400a2e24447 | Connections — Find Your People on NayaNET | changed |
| https://nayanet.app/rooms/today | named door | 200 | https://nayanet.app/rooms/today | 243181 | 7d1a76a00391f590 | Intel Today — Today’s Intelligence on NayaNET | same bytes |
| https://nayanet.app/rooms/reports | named door | 200 | https://nayanet.app/rooms/reports | 370817 | d7d262e75711d7cd | Your Reports — NayaNET | same bytes |
| https://dashboard.nayanet.app/ | named door | 200 | https://dashboard.nayanet.app/ | 1323 | a114dc660ffe42f4 | NayaNET — Your Smart Dashboard | same bytes |
| https://settings.nayanet.app/ | named door | 200 | https://settings.nayanet.app/ | 566 | a03b995c6a5dcd1f | Settings - NayaNET | same bytes |
| https://smartscore.nayanet.app/ | named door | 200 | https://smartscore.nayanet.app/ | 1397329 | 9b14c260859db074 | School of Wisdom — NayaNET | same bytes |
| https://nayanet.app/ainotetaker | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/secondbrainapp | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/buildasecondbrain | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/securedatastorage | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/aiforbeginners | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/aiautomationtools | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/facebookalternative | key path | 404 | https://nayanet.app/facebookalternative | 380 | 6bf59867a2c98099 | Link not found — NayaNET | same bytes |
| https://nayanet.app/makemoneywithai | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/allinonebusinessplatform | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/bestonlinecommunityplatform | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/buildamembershipwebsite | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/bestcommunityplatform | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/howgoodismywebsite | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/makeyouraiwise | key path | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/wisdomtest | proposed, not a door | 302 → 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |
| https://nayanet.app/personal | redirect target of the key paths | 200 | https://nayanet.app/personal | 10518475 | f4a1ff7bd275393d | Your Personal Home — NayaNET | same bytes |

## Front door measures (https://nayanet.app/, HTML plus its CSS and JS as served)

All CSS and JS on the front door are inline. The only linked stylesheets are two Google Fonts stylesheets, which are cross-origin; there are no external scripts and no same-origin CSS or JS files. CSS /* */ and HTML <!-- --> comments were blanked before counting, the same method as the 14 Dec receipt.

- HTTP status 200. Byte size 1,017,066.
- The text "99%" appears: yes, 15 times. 4 of those are page copy ("99% of people failing" / "99% of people fail"); the rest are CSS gradient stops ("transparent 99%") or image-position values ("101.99%", "49.99%").
- Gray #706a77: 1 hex occurrence(s), 0 rgb() occurrence(s). Context: .ib-state, #fpLegal .ib-state{   margin-left: auto; color: #706a77; font-size: 11px;   letter-sp
- Gray #817a89: 1 hex occurrence(s), 0 rgb() occurrence(s). Context: -meta{   display: flex; gap: 8px; flex-wrap: wrap;   color: #817a89; font-size: 11px; font-weight
- Gray #aab3c2: 1 hex occurrence(s), 0 rgb() occurrence(s). Context: 70,.38);   transition:.35s; }  .input::placeholder{   color:#aab3c2; }  .input:focus, .input.fill
- Font-size declarations: 214 in total, 183 of them in px. 89 px declarations are below 17px; the minimum is 11px.
- px sizes below 17: 11px×6, 12px×6, 12.5px×7, 13px×15, 13.5px×2, 14px×20, 14.5px×1, 15px×15, 15.5px×1, 16px×13, 16.5px×3
- Font sizes outside 17/19/25 (law: 17, 19, 25 only): 11px×6, 12px×6, 12.5px×7, 13px×15, 13.5px×2, 14px×20, 14.5px×1, 15px×15, 15.5px×1, 16px×13, 16.5px×3, 18px×10, 20px×11, 21px×2, 22px×3, 24px×7, 30px×4, 54px×1, 64px×2, 80px×2.
- Non-px font sizes, not in the px counts above (some can fall below 17px, e.g. clamp(.58rem,2.6vw,.75rem) and .72rem): clamp(1.18rem,6vw,1.75rem) ×1, clamp(.76rem,3.4vw,1rem) ×1, clamp(.58rem,2.6vw,.75rem) ×1, clamp(.88rem,4vw,1.1rem) ×1, clamp(.84rem,3.6vw,1rem) ×1, clamp(1.05rem,5.5vw,1.35rem) ×1, .72rem ×1, clamp(25px,3.6vw,34px) ×2, clamp(24px, 2.8vw, 32px) ×2, clamp(24px, 6.4vw, 32px) ×1, clamp(24px,3.6vw,34px) ×1, calc(var(--s) * .50) ×4, calc(var(--s) * .54) ×7, calc(var(--s) * .68) ×2, 25px struck — that later rule made the greeting massive
   (25px, 2-3 lines) and pushed Enter onto the disc ×1, var(--eb-fs) ×2, calc(var(--eb-orb)*.52) ×1, calc(var(--s) * .58) ×1
- These are counts of declarations in the served source. Sizes and colours as rendered on screen are unproven without a rendered view.
- Note on the standing's figure: the standing note says the 14 Dec re-read showed 74 font sizes below 17px. The 14 Dec filed receipt counted 89 with this method, and today's count is 89. 74 is not reproduced by this method; today's measured number is 89.

## What failed

- No door failed to answer. Every request finished with curl exit 0; none timed out or was unreachable.
- /facebookalternative fails as a door: it returns 404 "That Smart Link doesn't exist".
- The other 13 key paths do not serve a page of their own: each 302s to /personal.
- Front door law is not met in the served bytes: the three named gray colours are each declared once, and 89 px font sizes are below 17px (minimum 11px), with many sizes outside 17/19/25.
- The mark is not met: 95/100 and zero gates down is required; 10 of 10 gates are down.

## What is still unknown

- Where each button lands, whether any tap is dead, and whether every pop-up has a visible exit. These need a rendered click walk, which was not done. No phone tap-walk and no look by Shawn is claimed.
- Gates 21 and 22: no receipt defines the source register or which N is the Official N.
- Whether gates 73 and 74 hold: the "99% of people fail" copy has no cited source in the served bytes.
- The content of mail.nayanet.app: deliberately not read (headers only). Its headers give no content-length and no title.
- Sizes and colours as rendered on screen.

## Gates (Ultimate 100)

| # | gate | result | reason / evidence |
|---|---|---|---|
| 1 | Every button lands where its name promises | unrated (down) | Needs a rendered click walk; not done. Served homepage has 170 <button> elements and 12 <a> elements; no clicks were made. (raw/body_https___nayanet.app_.html) |
| 2 | No dead taps | unrated (down) | Needs a rendered click walk; not done. |
| 3 | Every pop-up has a visible exit | unrated (down) | Needs a rendered walk; not done. Byte observation only: the homepage has 5 elements with role="dialog"; #fpRemoveModal ("Remove this account?") shows no close-like control in the markup near it, as on 14 Dec. Whether it can be exited another way is unproven. |
| 21 | Every part is harvested from a named source | unrated (down) | No receipt defines a source register to check parts against. Comments in the served bytes name some sources, but comments are not proof that every part was harvested from a named source. |
| 22 | The Official N is the only N | unrated (down) | No receipt defines which N is the Official N; cannot be judged from served bytes alone. |
| 54 | No gray text | down | Served homepage CSS still declares gray text colours #706a77 (color, 11px), #817a89 (color, 11px) and #aab3c2 (placeholder colour), once each. Whether each rule shows on screen is unproven without rendering, but the declarations are served, so a 10 cannot be given. (raw/frontdoor_measures.json) |
| 73 | Nothing is faked | unrated (down) | Cannot be proven from served bytes. "99%" appears 15 times; 4 are copy claims ("99% of people failing/fail") with no source in the served bytes. |
| 74 | Every number traces to a real read | unrated (down) | The "99% of people fail" copy has no cited source in the served bytes; tracing every number to a real read is not provable here. |
| 83 | Mail is never read | unrated (down) | Process gate, not provable from site bytes. This run checked mail.nayanet.app with HEAD only; only headers were saved (raw/doors/mail_nayanet_app_.hdr), and no body or mailbox was read. That is a record of this run, not a 10 receipt. |
| 84 | No protected gate was touched without Shawn's hand | unrated (down) | Process gate, not provable from site bytes. This run was read-only GETs and one HEAD of public URLs: no logins, forms, writes, payments, or promotion. |

## Verdict

GOES BACK. 10 of 10 gates down (gate 54 down on served-byte evidence; the other 9 unrated, which counts as down). The score is not re-rated, because not every component is backed by a receipt that could earn a gate a 10. Last standing, carried and not current: 35.9/100, 75 rated, 10 of 10 gates down, GOES BACK (set 14 Dec 2026 ~15:35 MST).

## Changed since the 14 Dec 2026 receipt

- Front door: bytes changed, 1,012,047 → 1,017,066 (sha256 ed7d65a5… → c855fc41…). Two edits: a script now returns early with a comment "V8 AIR-GAP CURE (2026-12-14)" that retires a re-centring of the name field, and a new style block "NAME-INPUT REVISION — 2026-12-14" restyles the #userName field (white light at rest, gold on touch). The new style block sets no font-size. Status, title, 99% count (15), the three gray colours (1 each) and the font counts (89 below 17px, minimum 11px) are unchanged.
- /hub: bytes changed, 5,366,225 → 10,309,350. Added markup includes a "K6 EARLY WIRING" script and a "naya-door-clone-style" style block, and embedded data-URI bytes roughly tripled. Title unchanged.
- connections.nayanet.app: bytes changed, 83,696 → 84,908. Its seam script comment now reads "SEAM v8 (build v9, K15 gate cure, 2026-12-14)" and adds a "← Hub" link to https://nayanet.app/hub. Title unchanged.
- wisdomladder.nayanet.app: bytes changed, 51,224,596 → 51,272,553. One inserted script block, "CHAPTER BLOCK (Step 2 Round 1, Real Universal Template lane)". Title unchanged.
- Unchanged bytes: about, calendar, project, /rooms/today, /rooms/reports, dashboard, settings, smartscore, all 14 key paths, /wisdomtest and /personal.
- mail.nayanet.app: still HTTP/2 200 by headers only; nothing else comparable without a body.
- Status chains are the same as 14 Dec for every door and path: all 13 named doors 200, 13 key paths 302 → /personal, /facebookalternative 404.
- Gates and verdict: unchanged. 10 of 10 down, GOES BACK, score not re-rated, 35.9 carried.
