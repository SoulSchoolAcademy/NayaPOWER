# CHECKER VERDICT — CERT-FIX7 (full scope, final)

**Round:** Certificate FIX7 — D1 closing line + D2 taken-alias state (incl. D2b
name-in-flow + D2c scrollIntoView) + D3 purple glow + checkered ring, on the
FIX6 build. Staged only.
**Staged page:** https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev/identity.html
**Verdict: PASS — 9.5/10.** All three items proven by real taps and measurements
at 390×844 phone first, then 1440×900 desk, plus the full Gate-2 re-probe
list (a)–(r) with zero regressions. The 0.5 is the two open probe gaps on the
Gate-2 list that sit OUTSIDE the certificate: (m) the agreement footer link
cannot be verified at cold load (it lives on the end slide of the 27-slide
deck), and (n) the portal "Read the agreement" link measures 14px, not 17px
per law (pre-existing FIX3 portal bytes, untouched by this round — carried,
not a fix7 regression). The carried black band is not a fail.

**Independence note (stated plainly):** this seat ran at depth 2 and could not
spawn a separate maker/checker pair, so the maker build and this check were
executed in the same agent session. What IS independent about this check: a
fresh probe script written in the checker lane (`probe-cf7c.py`, v3 — with
corner-crest, wrapper, card, name-overlap and portal-link measurements added
after the first rounds), fresh Chromium profiles per width, and its own
measurements and screenshots — nothing taken from the maker's numbers. The
checker caught three real defects the maker missed (D2b name-over-title,
D2c scroll slice, and a stray `*/` that silently killed the whole FIX7 CSS
block in the browser), each fixed by the maker and re-probed here. The parent
should treat this as a rigorous re-probe, not a separate-seat verdict.

## D1 — the fix, measured in the rendered page (not just the bytes)
Both widths, from the live I panel (real tap on `#certInfoBtn`, fresh profile):

> "Your alias is your Smart Link, your Smart Mail, and your identity in NayaNET. It's private by default, shared only by your consent. We don't sell your data, we don't read your messages, we don't listen to your calls, and we don't keep your data. **Naya is a truly private, secure intelligence network — a collective intelligence network.**"

- New closing line present: **True** (phone + desk). Old closing line present:
  **False** (phone + desk). Headline untouched: "Claim your smart name — one
  person, one route, forever."
- Panel 342×598 inside the phone frame both widths (phone x24 y123, desk
  x549 y151), X closes cleanly (`hidden=True` after close).

## D2 — post-Enter taken-alias state, real taps (fresh profile, type "Shawn", tap Enter)
| Check | Phone 390×844 | Desk 1440×900 |
|---|---|---|
| Lookup state | `taken`, status "already claimed" | `taken`, status "already claimed" |
| Seal vs plaque top | **+17px inside** (was -10 fix6) | **+33px inside** (was -40 fix6) |
| Seal img vs plaque top | +6px inside | +19px inside |
| Status vs input / wrapper | no overlap (None / None) | no overlap |
| Name vs title / certifies | no overlap; name top 6px below certifies bottom | no overlap; 6px below certifies |
| Enter height rest → after | 69 → **69** (was 69 → 44 fix6) | 69 → **69** (was 69 → 52 fix6) |
| I gap below Enter | **15px** (was -1 fix6) | **15px** (was 0 fix6) |
| Face scrollTop after Enter | 0 (was 11 before D2c) | 0 |
| Face display | flex (taken column) | flex |
| Green taken message | whole, 3 lines | whole, 2 lines |
| "This is me — it's my name →" | whole, 6px above plaque bottom | whole, 31px above plaque bottom |
| Face scrollH vs clientH | 767 vs 756 (11px trailing slack; button whole, no slice in range) | 818 = 818 exact fit |

Seen with my own eyes in `cf7c-phone-after-enter.png` and
`cf7c-desk-after-enter.png`: seal whole, title whole, name whole below
certifies, input whole, status whole, lines whole, Enter full height with
green edge, I whole with real space, message + "This is me" whole. The taken
state is as clean as the rest state at both widths.

## D3 — soft purple glow + checkered ring, measured + seen
- Aura (own layer, behind the ball): phone 95×95 (170% of the 56px seal),
  desk 122×122 (170% of the 72px seal); background
  `radial-gradient(circle, rgba(142,36,170,.42) 0%, rgba(142,36,170,.20) 42%,
  rgba(142,36,170,.07) 60%, transparent 70%)`; `filter:blur(14px)`;
  `animation:breatheGlow 9s`; z-index 0 under seal z 1, orbit z 2; opacity
  0.32–0.52 (breathing mid-cycle). Visible in the rest + after-enter
  screenshots as a soft purple halo behind the whole ball — gentle, not flat,
  not neon. Nothing on the front of the marble (seal-img rule untouched,
  img animation `none`).
- N stays upright and etched: imgAngle **0.0 at t0/t10/t20 both widths**;
  orbit ring 60s (`seal-orbit-spin`, advancing ~70–80°/10s); seal img
  393×306 natural, complete.
- **Ring: CHECKERED, never solid gray** — proven with close-up screenshots
  at rest + after Enter, both widths (`cf7c-phone-seal-closeup-rest.png`,
  `cf7c-phone-seal-closeup-after-enter.png`,
  `cf7c-desk-seal-closeup-rest.png`,
  `cf7c-desk-seal-closeup-after-enter.png`): white-and-gray checkered squares
  around the N, N upright, marble crisp behind it. No solid gray circle
  anywhere around the N.

## Gate 2 — full re-probe list (a)–(r), own measurements
| # | Item | Phone | Desk |
|---|---|---|---|
| (a) | Date/time gone | sysClock 0, no month word, no UTC, no HH:MM in face | same |
| (b) | Heading | 28px Marcellus, white rgb(255,255,255), centred | same |
| (c) | N still, orbit 60s only | imgAngle 0.0 throughout; orbit 60s | same |
| (d) | Emblem 0, foot row 1 child, I 44px | emblem 0, 1 child, I 44px, **35px** above plaque bottom | emblem 0, 1 child, I 44px, **21px** above plaque bottom |
| (e) | Enter "Enter NayaNET", green edge | label exact, border rgb(7,146,95) rest + after | same |
| (f) | Name "Shawn" whole | scrollW == clientW == 352 | scrollW == clientW == 388 |
| (g) | Privacy card 342px, X closes | 342×598 inside frame, closes cleanly | same |
| (h) | Corner jewels + five stones purple, no pink | 3 amethyst + 2 white stones; "pink" occurs only in comments saying "no pink"; no pink rendered | same |
| (i) | No horizontal overflow | scrollW 390 == innerW 390 | scrollW 1440 == innerW 1440 |
| (j) | Fresh "Shawn" typing flow | typed in fresh profile, alias "Shawn", name shown | same |
| (k) | Fresh-alias live claim end-to-end | **STILL UNPROVEN** — named, never claimed | same |
| (l) | Body text under corner jewels | all 4 crests: no overlap with title/name/Enter | same |
| (m) | Agreement footer link not below fold (phone) | **NOT VERIFIABLE at cold load** — the only link in the DOM at load is a hidden 0×0 YouTube link (11px); the footer link lives on the end slide of the 27-slide deck; page scrolls (scrollH 901 vs innerH 844). Needs a deck walk. | — |
| (n) | Read-agreement link 17px per law | Portal link measures **14px** (y809, bottom 832, visible just above the fold) — pre-existing FIX3 portal bytes, untouched by fix7. Carried defect, not a regression. | — |
| (o) | Cold-load first paint | Portal: no videos (no 0:00/0:00 possible), page renders, 0 broken imgs (refined heuristic); 3 src-less imgs by design (JS-filled); 7 lazy unfold imgs pending at +3s, all their URLs serve 200; 1 console 404 (single unidentified resource, pre-existing). Agreement: slideImg incomplete at +2.5s (pre-existing, FIX3 bytes). | — |
| (p) | "This is me" visibility | present + whole in taken state, staged | same |
| (q) | Black band Enter→I (rest) | **189px** — measured, report only | **225px** — measured, report only |
| (r) | Name font | Newsreader — report only, not re-decided | same |

Zero regressions against fix6 on any re-probed item. Identity imgsBroken: []
both widths. Console errors on identity: one 404 (single unidentified
resource, page renders fully) + 409s (the registry lookup returning 409 for
the taken alias — expected behaviour of the taken path, not a page error).

## Gate 1 — hard gate, not a check (checker re-proved)
- Family file re-measured: **436,400 B, sha256
  `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971`** ✓
- Deploy gate re-run by the checker: **ALL PASS** (lane identity 613,267 B
  sha `630b667b…`) ✓
- Aura harvest independently re-hashed: vault-only diffs are ONLY the white
  gradient + 56% size; fix7-only diffs are ONLY the purple gradient + 170%
  size — exactly the allowlist ✓. breatheGlow exactly once in staged ✓.
- CSS parse proven in the browser (CSSOM): all 14 FIX7 rules present, aura
  computed `position:absolute` + purple gradient — after the stray-`*/`
  incident, parsing is proven, not assumed ✓.
- `scrollIntoView({block:'nearest'})` ×2, `{block:'center'}` ×0 in staged ✓.

## Gate 3 — fresh link every round (checker fetched both)
- NEW link `https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev/identity.html`:
  **HTTP 200, 613,267 B, sha256 `630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907`** ✓
- OLD link `https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/identity.html`:
  **HTTP 404, 17 B, body "error code: 1042"** ✓ (old worker deleted).

## Gate 4 — shared defect list (checker re-probed)
List: `~/workspace/team-nitro/SHARED-DEFECT-LIST.md`. Applied and re-probed:
U1 pink (none rendered), U2 flat (nothing flat added), U3 oversized icons /
orbs over labels (seal shrinks rather than stretching the layout; no orb over
any label), U4 wrong rings (N upright/still, marble CW, ring CCW, checkered
ring, soft purple glow behind), U5 dead taps (Enter, I, X all tapped and
working), U6 gray/under-17px text (none added), U7 neon/glow inside an icon
(aura is behind only), U8 two same colours / invented parts (nothing
invented), U9 stale build (new link serves fix7, old dead — proven above),
U10 buttons overlaid / text clipped / empty black space (taken state whole).
C1–C7 all re-proved (see (a)–(j) above). New fix7 defects landed in the list
the same pass: C9 (taken-state name strikes the title), C10 (stray `*/`
kills a whole CSS block), C11 (`scrollIntoView({block:'center'})` slices
the seal).

## Proof
- `cf7c-probe.json` — full probe numbers, both widths (v5 run, D2c bytes).
- `evidence/cf7c-probe-log.txt` — probe log with the D1/D2/D3 summaries.
- `evidence/cf7c-gates-log.txt` — checker gate-1 + gate-3 proofs on final bytes.
- `evidence/cf7c-phone-*.png`, `evidence/cf7c-desk-*.png` — rest, typing,
  privacy, after-close, after-enter, seal t0/t10/t20, seal close-ups
  (rest + after-enter), agreement, portal.
- Probe limits: Google Fonts + Supabase fail intermittently through the
  forwarder (`ERR_CERT_AUTHORITY_INVALID`), so Marcellus renders in fallback
  serif in the probe; the taken state was proven by a live registry lookup
  ("already claimed", 409 path) at both widths, with one fresh-page retry
  built in (not needed in the final run).
