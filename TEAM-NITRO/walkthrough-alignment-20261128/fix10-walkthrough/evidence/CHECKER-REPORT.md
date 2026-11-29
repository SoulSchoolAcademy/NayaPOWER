# FIX10 — Walkthrough Fix-Back — CHECKER REPORT

**Verdict: GOES BACK — 2.5 / 10** (PASS is 9.5+ only.)

**Four Gates: G1 NOT MET · G2 MET (re-probe done) · G3 NOT MET · G4 MET
(checked, cross-lane defects named).** A PASS with any gate NOT MET is not
a pass. Full gate evidence in the "FOUR GATES" section at the end of this
report.

**Staged only. Nothing live. Nothing sent to Shawn. Nothing edited.**

Independent checker. I did not build FIX10. I re-proved the maker's claims from
scratch with my own probes and my own fresh identities, phone 390×844 first.
Read first: `THE-NAYA-DESIGN-LAWS.md`, `THE-PLAYBOOK.md`,
`DESIGN-INTELLIGENCE-REPORT.md`, `team-nitro/AGENTS.md`, the fix9 checker
report (D1–D18), and the fix10 patch + once-block.

## The one fact that decides this round

**The walk does not boot on the staged build.** A fix10 patch insertion put
unescaped single quotes into a single-quoted JS string, so the 33 MB walk
script (`script-04`, "BLACK DIAMOND PHONE") fails to parse. `window.bdPhone`
is never defined, `buildPhone` never runs, the walk phone never renders, and
`?walk=1` ends on a black page. Everything in the walk — D1–D9, D12–D18, the
hired screen, both end buttons, the Hub landing — is **unproven by render**,
not passed. The bytes for most of those fixes are present (see below); bytes
that never execute prove nothing.

New severe defect **D19** (below). Fix9 scored 4.5/10 with a working walk;
fix10 breaks the walk entirely, so it scores below fix9.

## Staged bytes — start, mid, END (a redeploy happened mid-probe)

| Fetch | Time (UTC) | Size | sha256 |
|---|---|---|---|
| start | ~17:13 | 47,426,780 | `1e2683a2b1a5dc97a53588c3187b76a9f47bc50d6ade2bf3757cfaaeb168a828` |
| mid | ~17:23 | 47,426,780 | `1e2683a2…` (identical) |
| **end** | ~17:57 | **47,426,966** | **`9f8f78f501dd2a1833a76b046bc14b2b2da7310029600c5888b44fc49685b9fa`** |

- Start sha **matches the coordinator's fetch exactly**.
- The maker **redeployed between 17:23 and 17:57** (+186 B net). Chunk-hash
  localisation puts the change at/after byte 34,842,677. The changed areas,
  proven by diffing start vs end bytes:
  1. D16 comment: "never the hardcoded 9:41" → "never a hardcoded time"
     (end bytes contain **zero** occurrences of `9:41`).
  2. Entrance name restore: a 1200 ms delayed retry was added
     (`_sv2`, 0 occurrences in start → 3 in end, in the STAGING WIRING IIFE).
- I **re-probed both changed areas on the end bytes** (probe 4 + probe 5 +
  probe 6, below): the 1200 ms retry does **not** fix the restore — on end
  bytes the entrance name is not even *saved* any more (see D11).
- The syntax error (D19) is **unchanged in the end bytes**: `node --check`
  on the end bytes' script-04 fails identically at line 176.
- **Branch + commit: NOT verified.** No maker report exists in the fix10
  directory (only patch, once-block, kv-put, evidence). I did not have time
  to verify on GitHub inside the hour; this is recorded as unverified, not
  assumed.
- Family file verified: `element-family-vault/NayaNET-Element-Family-Locked-20261128.html`,
  436,400 B, sha256 `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971`
  (matches the brief). OFFICAL_N.png verified: 393×306, 186,816 B, sha256
  `9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd`.

## 15-point scorecard

| # | Check | Result | Evidence |
|---|-------|--------|----------|
| 1 | Staged bytes + sha + branch/commit | **PARTIAL** | Start sha = coordinator claim; mid identical; END CHANGED (redeploy, +186 B, re-probed). Branch/commit unverified (no maker report). |
| 2 | Full walk, fresh identity, real taps, all 26 questions → hired | **FAIL — D19** | Walk never boots (see D19). Probe 1: `#bdSingle .bd-phone` never appears in 60 s; diag probe: `bodyLen` 190 → 0, page blank. No question was ever shown. |
| 3 | Hired screen: exactly TWO buttons, orbs BESIDE labels, lift/press | **UNPROVEN** | Walk dead — no end screen exists to measure. Bytes only: no `fpWalkBack`/`fpWalkNext` ids; hover-lift CSS present. |
| 4 | Bottom N ball whole in board | **UNPROVEN** | Walk dead. (Fix9 proved this on fix9 bytes; fix10's bytes keep the same ball code, but it never executes.) |
| 5 | "See my world" → Hub; "Choose plan" → pricing | **UNPROVEN** | Walk dead — neither button is reachable. The identity claim path *is* proven: POST `nayanet_identities` 201, cert `000977`, redirect to `?walk=1…&cert=000977` — which lands in the dead walk. |
| 6 | Question count truly 26 | **PASS (bytes only)** | All 26 keys present in end bytes (`live` … `nayanet2`), 26/26, none missing. Never rendered. |
| 7 | Shawn's screen defects GONE (five-button fail screen, N-over-label, clipped ball) | **UNPROVEN** | No walk screen renders at all. |
| 8 | No pink anywhere; no new button set, no invented part | **PASS (bytes)** | No pink hex (`#ff69b4`, `#e91e63`, `#ec407a`, `#f06292`, `#f48fb1`, `#ff4081`, `#ff80ab` all 0). "pink" appears 69×, all in comments. |
| 9 | Desktop 1440×900 | **UNPROVEN** | Walk dead at every viewport. Not probed — nothing to probe. |
| 10 | Rotation D1 — a NEW picture each screen from the 11-file set only | **UNPROVEN by render; bytes PASS** | 11 unique `/nayapic-*` refs in end bytes; `NAYA_PICS[(n-1)%11]` rotation code present. The stage-face img never renders (D19). |
| 11 | Size/position D2 — picture BIG, dead centre top or bottom | **UNPROVEN by render; bytes PASS** | `.bd-stage-face` 96 px, `.bd-end-face` 120 px CSS present; 28 px corner avatar removed in bytes. Never renders. |
| 12 | I button D3 dead centre at the bottom | **UNPROVEN by render; bytes PASS** | `.bd-info-btn{…left:50%;bottom:10px…}` present; old `top:8px;right:12px` rule gone. Never renders. |
| 13 | Boards hug content D6; no arrows D4 | **UNPROVEN by render; bytes PASS** | No arrow ids; foot centred on ball alone; card `flex:0 1 auto`. Never renders. |
| 14 | No mic on "Type your own skill" D5 | **UNPROVEN by render; bytes PASS** | `f.id !== 'skillselse'` guard present (1×). Never renders. |
| 15 | Country edge white at rest / purple `#8e24aa` lit | **UNPROVEN** | Walk dead — no dropdown renders. (Fix9 proved this on fix9 bytes.) |

## Eye-walk items D9–D18 — re-probe results

| # | Item | Result |
|---|------|--------|
| 16 | D9 returning stale-key user, Try again finishes | **UNPROVEN (walk dead). Bytes: fix present.** Retry-adopt code present (`localStorage.setItem('nayanet_vault_key', rows[0].device_key)`); honest fail line present as `couldn\u2019t verify this name on this device yet` (see refinement 1). But no `complete()` can ever fire — the fail screen is unreachable. |
| 17 | D10 entrance N, OFFICAL_N verbatim, large main N at top | **FAIL (render) — see D10 below.** Bytes present (data-URI sha `9da7396c…`, 186,816 B, `fp-main-n` + `fpCircleNImg`), render cropped. |
| 18 | D11 identity: live cert date, name persists + prints, name field | **FAIL in part — see D11 below.** Name field ✓, cert prints typed name ✓ (with overlap), no date shown at all, entrance save/restore ✗. |
| 19 | D12 example screens Q8–19 + Q23 visible whole | **UNPROVEN (walk dead). Bytes: fix present.** `max-height:82%`, scrollable reveal card, poster `bottom:156px` all present. |
| 20 | D13 Q26 last line "with the nine-day free trial." | **UNPROVEN (walk dead) — and NOT named in fix10.** No D13-specific change in the patch; the D6 board-hug is the only thing that could have helped it. Must be tested hard next round. |
| 21 | D14 Q7 Smart Match built from answers, family CONNECT | **UNPROVEN by render. Bytes: fix present.** `6_AUTO_MATCH` 0 hits; stock poster gone from build; dynamic def from country/industry/skills + `bd-match-connect` family button code present. `Sofia`/`Beirut` 2 hits each, both inside one fix10 comment. |
| 22 | D15 Q20–22 + Q24 helper/example above box, placeholder, no empty mic box | **UNPROVEN by render. Bytes: fix present.** `infoEl.textContent = 'Our example: ' + step.def` + placeholder code present. |
| 23 | D16 phone clock live on first paint, never 9:41 | **UNPROVEN by render. Bytes: fix present.** No `>9:41</span>`; start bytes had exactly one `9:41` (a JS comment — see refinement 3); end bytes have **zero**. Live-clock paint code exists but sits in the dead script-04. |
| 24 | D17 short viewport 751×445, end screen reachable | **UNPROVEN (walk dead). Bytes: fix present.** `@media (max-height:520px)` flow rules present. |
| — | D18 walk state per-user | **UNPROVEN by render. Bytes: fix present.** `walkKey()` ×3, per-user load + save present. |

## Numbered defects — GOES BACK

- **D19 (SEVERE, NEW — the walk is dead).** `node --check` on the staged
  file's inline script block 04 ("BLACK DIAMOND PHONE", 32,964,968 B) fails:
  `script-04.js:176: SyntaxError: Unexpected string`. The fix10 B2
  `script-stage-face` replacement inserted an `onerror` handler containing
  raw single quotes — `i.src.split('?')[0]+'?fx10=1'` — into a single-quoted
  JS string literal, terminating it at `split('`. The whole block fails to
  parse, so `window.bdPhone` is undefined ("Cannot read properties of
  undefined (reading 'buildPhone')"), `buildPhone` never runs, and
  `?walk=1` renders a black page (probe 1: no `.bd-phone` in 60 s; diag:
  `bodyLen` 190 → 0). Reproduced on start bytes (probes 1 + diag), on end
  bytes (probe 4: `bdPhone: false` at 20 s), and by `node --check` on the
  exact staged bytes twice. Neutralising only that `onerror` handler in a
  scratch copy makes the block parse clean — line 176 is the **only**
  syntax error in the block. The build's own FIX10 asserts only checked
  substring presence and never parsed the assembled JS — that is how a
  build-breaking quote bug shipped. Fix: escape the quotes (`\'`) in the
  patch and add a `node --check` of the assembled walk script to the build.
  Note: the `fix10-*`-prefixed screenshots already in this evidence
  directory (`fix10-walk-step0-na-390.png`, `fix10-walk-end-390.png`,
  `fix10-stalevault-390.png`, `fix10-tryagain-fail-390.png`, all 7,078 B)
  are also blank black frames — whoever ran them hit the same dead walk.
- **D10 (FAIL, render — main N cropped, not legible).** The OFFICAL_N data
  URI is embedded verbatim (sha `9da7396c…`, 186,816 B; `naturalWidth` 393,
  `naturalHeight` 306) in both `fp-main-n` and `fpCircleNImg` — the
  broken empty-src is gone. But the large main N does **not** show whole:
  measured img rect 300×234 at (104,185), right edge 404 > viewport 390;
  the img sits in a 182 px-wide `.fp-main-n` div inside a 224×224 `.core`
  with `overflow:hidden` (rect 83,277–307,501), so the image is clipped on
  all sides. Screenshots (`chk10-2-entrance-390.png`,
  `chk10-3-entrance-top-390.png`): inside the silver circle only a
  fragment shows — the checkered-ring arc and the N's right leg, the left
  ~60% of the ball empty diamond plate. No whole legible N anywhere on the
  entrance. The circle N (`fpCircleNImg`, 68–79 px, animated size) shows
  the same cropped fragment. Fix: size the main N to the `.core` window
  (or widen the window) so the whole 393×306 image fits, centred, inside
  the viewport.
- **D11 (FAIL in part).**
  - Name field ✓: `#nameInput` exists on the identity page, visible,
    placeholder "Your name", prefilled from `?name=`; typing prints the
    name on the cert (`displayName` "Checker Ten", certifies line "This
    certifies that / Checker Ten").
  - **Cert date: NO date is shown at all.** Fresh identity page: zero
    elements containing "2026" are visible; `hasOct20` false, `hasNov29`
    false. After a successful claim (see below) the user is redirected
    into the dead walk, never shown a certificate with a date. "Cert date
    is the LIVE date" is therefore unproven — there is no date to judge.
  - **Entrance name does NOT persist across reload.** Start bytes: typed
    name saved to `localStorage` ("Checker Ten") but the input was EMPTY
    after reload (restore failed). End bytes (after the maker's 1200 ms
    retry redeploy): the name is **not even saved** — probes 4, 5, 6:
    typed "Checker End" / "Checker End2" (fill and real keystrokes), input
    value sticks, `localStorage` stays `null`, keys `[]`; a synthetic
    `input` event dispatched directly on the live `#userName` node also
    does not save. The listener code is present in bytes and parses
    (script block 7, after the form in the file), but it demonstrably
    does not fire on the live node in 3/3 end-byte runs. The 1200 ms
    retry cannot help: it only re-reads localStorage, which is never
    written. Fix: find why the IIFE's listener is not attached to the
    live node (likely the boot replaces the entrance node after the IIFE
    captures it) and make save + restore both work from the live node.
  - **New minor (N1, pre-existing wording, not fix10's):** the identity
    page prints "This certifies that" overlapped by the giant typed name
    ("Checker Ten" in huge type strikes through the italic line — see
    `chk10-2-identity-named-390.png`), and says "Your name is never
    shared" — the wording Shawn corrected on the call (settled: photo /
    real name / identity are private by default, public by choice /
    shared by consent). Recorded, not scored as a fix10 defect.
- **D9–D18 (except D10/D11 above): UNPROVEN, not passed.** Every one of
  them needs the walk to render. Their fix code is present in the bytes
  (see scorecard), but code that never executes is not a fix. D13 was not
  named in fix10 at all and remains completely untested by render.

## The three refinements (from the coordinator's byte-grep)

1. **D9 honest fail line — present in bytes as a JS escape, rendered proof
   impossible on this build.** The coordinator's grep for the rendered
   apostrophe found nothing because the staged source writes it escaped:
   `We couldn\u2019t verify this name on this device yet` (1 occurrence).
   "The connection dropped" is 0 occurrences. The line exists in the
   bytes; it can only render on the fail screen, which is unreachable
   because the walk never boots (no `complete()` can fire). **Not proven
   rendered — blocked by D19.**
2. **`agmt-b06.png` (12+ occurrences) — does the old face RENDER anywhere?
   No, on every path I could reach.** Classified: (a) `<link rel=preload>`
   (fetch, not render); (b) `faceSrc` fallback `… : '/agmt-b06.png'` —
   fires only if `NAYA_PICS` is empty, it is not (11 refs); (c) one
   comment; (d) `fp-welcome-hero` portrait — measured: **zero** agmt-b06
   imgs rendered on the entrance viewport (`agmtRendered: []`); (e)
   `deal-beat-photo` imgs in hidden letter beats (not rendered). The walk
   face cannot render anything (D19). **No rendered old face found — D1/D2
   "old face renders" does not reproduce; the walk face is unrenderable.**
3. **The single `9:41` — a JS comment, cannot render as a clock.**
   Start bytes: exactly one occurrence, inside
   `/* FIX10 D16 — the clock is painted LIVE at build time, never the
   hardcoded 9:41: … */`. It is comment text, not a clock value, and no
   `>9:41</span>` exists. End bytes: **zero** occurrences (the redeploy
   scrubbed the comment). **D16-bytes is closed; D16-by-render is blocked
   by D19** (the live-clock paint code is inside the dead script-04).

## Design laws §11 check (in writing, on the staged bytes)

Ran `check-design-laws.py` on the staged file: **81 FAILs, 5 warnings —
"do not ship."** The first 40 FAILs shown are all §2.3 SIZE (text below
17 px: 11–16.5 px across the file); 5 warnings are §2.2 TEXT-COLOR
(`rgba(255,255,255,.78)`, `color:transparent`). Full by-rule breakdown was
not captured (output truncated at head -40) — the count and the sampled
rules are reported as measured. These are largely pre-existing across the
47 MB portal file, not fix10 inventions, but the machine check fails on
the shipped bytes. The eye part of §11 cannot be run on the walk at all:
there is no walk page to read top to bottom (D19). On the entrance, the
eye check fails D10 (cropped N, §1/§4 — not a whole real object). Five
gates: Gate 1 (right?) fails on D19 — a build that cannot boot serves no
one; Gate 5 (prove it?) fails — the maker's asserts never parsed the JS.
Four New Gates (AGENTS.md, 2026-11-29): gate 1 family fingerprint ✓
verified above; gate 2 re-probe all old defects — done, walk items
unrenderable; gate 3 fresh link per round — the staged URL is the SAME
URL as fix9's, not a fresh link; gate 4 shared defect list — n/a to this
check.

## Harvest vs invention — against the ONLY source (family file, verified above)

| Element | Family | Staged (end bytes) | Verdict |
|---|---|---|---|
| `.orb` builder block / checkered ring / diamond-plate / `.btn` pill | present | present (fix9 verified 14/14 verbatim `.orb` windows; fix10 adds no new orb code) | **Harvest ✓** (bytes; unrenderable) |
| `NAYA_PICS` 11-file rotation set | 0 (Shawn's files, not family) | 11 unique `/nayapic-*` refs | **Harvest ✓** (Shawn's set, verbatim names) |
| OFFICAL_N.png data URI (entrance) | 0 (Shawn's file) | sha `9da7396c…`, 186,816 B, in `fp-main-n` + `fpCircleNImg` | **Verbatim ✓** (bytes); render cropped — D10 |
| `6_AUTO_MATCH` stock poster | 0 | 0 | **Removed ✓** |
| `bd-stage-face` 96 px / `bd-end-face` 120 px | 0 | CSS present | **New classes, not family** — sized per the brief; unrenderable |
| End-button hover lift (`translateY(-2px)`, shadow; `:active scale(.97)`) | 0 | CSS present | **Added, not family** — matches Laws §1/§4; unrenderable |
| `bd-match-connect` CONNECT button | 0 | code present (3×) | **New, built from family `.btn-obs`**; unrenderable |
| `agmt-b06.png` face | 0 | 12+ occurrences, none rendering (refinement 2) | **Not in family; not rendering** |
| `FP_PORTRAITS` (R2 URLs incl. non-set files) | 0 | still present (agreement section data) | **Not in family; walk path does not use it** |
| `bd-clock` hardcoded 9:41 | 0 | 0 occurrences in end bytes | **Gone ✓** (bytes) |
| D19 broken `onerror` handler (line 176) | — | `split('?')[0]+'?fx10=1'` inside a single-quoted string | **Invented bug in fix10** — kills the walk |

## What I proved by real taps / what remains unproven

- **Proved:** staged bytes start = coordinator claim; mid identical; end
  changed by redeploy (+186 B) and re-probed; family fingerprint + OFFICAL_N
  sha; script-04 SyntaxError at line 176 on start AND end bytes (byte-level
  + two independent browser runs + one fixed-copy control that parses
  clean); walk phone never renders; entrance renders (bodyLen 190 stable
  at 30 s on plain BASE); main-N img present but clipped by `.core`
  overflow:hidden with right edge past the viewport; circle N same cropped
  fragment; entrance name field exists; identity name field exists,
  prefilled from `?name=`, typing prints on the cert (with overlap);
  identity claim works at the API level (GET 200 → POST 201, cert
  `000977`, vault key set) and redirects into the dead walk; entrance
  name save works on start bytes but NOT on end bytes (3 runs, incl.
  synthetic dispatch); restore fails on start bytes; no pink hexes;
  26/26 walk keys in bytes; `9:41` is comment-only (start) / absent (end);
  `agmt-b06` never renders on the entrance; laws checker 81 FAILs.
- **Unproven:** everything that needs the walk — D1–D9, D12–D18, the hired
  screen, both end buttons, Hub R23 pill overlap (D7, Hub-owned, landing
  unreachable), desktop, short viewport, the rendered fail line, the
  rendered live clock, the `&cert=` returning-path handoff, ring/flow
  rotation direction, About/Settings inner content. Branch + commit
  unverified (no maker report; not checked on GitHub in the hour).

## Test identities (do NOT delete — his-hand only)

- **`fix10id1`** — CLAIMED via identity page (probe 3): POST
  `nayanet_identities` 201, cert `000977`, name "Checker Ten", vault key
  `nayanet_key_hihx1m2r…`. **Live Supabase row — do not delete.**
- `fix10chk1`, `fix10diag`, `fix10end` — page loads only; the walk never
  booted, no `complete()` fired, no rows created by me (nothing to delete,
  nothing to keep).
- "shawn" was NOT touched in this round. No other identities created.

## Evidence (all under `walkthrough-alignment-20261128/fix10-walkthrough/evidence/`)

- `staged-start.html` (47,426,780 B, sha `1e2683a2…`), `staged-mid.html`
  (identical), `staged-end.html` (47,426,966 B, sha `9f8f78f5…`).
- `chk10-1-probe.py`, `chk10-1-nophone-390.png` — probe 1: full-walk
  attempt, phone never renders (black).
- `chk10-diag-probe.py`, `chk10-diag-log.json`, `chk10-diag-walk-390.png`
  — diag: `bodyLen` 190 → 0, pageerrors "Unexpected string" +
  "buildPhone undefined", 503 `agmt-b12.jpg`.
- `chk10-2-probe.py`, `chk10-2-log.json` — probe 2: entrance + identity
  on start bytes (main N + circle N rects, name save ✓ / restore ✗,
  identity name field + cert print, no date shown).
- `chk10-2-entrance-390.png`, `chk10-2-entrance-reload-390.png`,
  `chk10-2-identity-390.png`, `chk10-2-identity-named-390.png`
  (name-overlap visible).
- `chk10-3-probe.py`, `chk10-3-log.json` — probe 3: entrance N geometry
  (`.core` overflow:hidden clip), identity claim fix10id1 (GET 200 →
  POST 201, cert `000977`), agmt render check (`[]`).
- `chk10-3-entrance-top-390.png` (cropped-N fragment),
  `chk10-3-identity-claimed-390.png`.
- `chk10-4-probe.py`, `chk10-4-log.json` — probe 4: re-probe on end bytes
  (restore still ✗, walk still dead).
- `chk10-5-probe.py`, `chk10-5-log.json` — probe 5: real keystrokes,
  LS stays null on end bytes.
- Probe 6 (inline exec, no file): synthetic `input` dispatch on the live
  `#userName` node does not save — listener not attached to the live node.
- `fix10-*`-prefixed files present in this directory (not created by me,
  not touched): `fix10-probe.py` (header: "FIX10 MAKER probe"),
  `fix10-entrance-390.png`, `fix10-walk-step0-na-390.png`,
  `fix10-walk-end-390.png`, `fix10-stalevault-390.png`,
  `fix10-tryagain-fail-390.png`. The four walk shots are 7,078 B black
  frames — whoever ran them hit the same dead walk.

— Independent checker, 2026-11-29. Staged only, nothing live.

---

## FOUR GATES — AMENDMENT (Shawn's approval, voice call 2026-11-29 ~10:24 MST; law in AGENTS.md)

A checker PASS with any gate NOT MET is not a pass. This round is already
GOES BACK on the defects; the gates are judged on their own terms below.

### GATE 1 — HARD GATE, NOT A CHECK: **NOT MET**

- (a) **Vault fingerprint MATCHES.** `element-family-vault/NayaNET-Element-Family-Locked-20261128.html`,
  436,400 B, sha256 `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971`
  (verified by me, twice).
- (b) **Family parts in staged bytes ARE byte-identical to the vault — at
  content level.** The build inlines lane copies, not the vault directly:
  `build-official.mjs` lines 74/133 `readFileSync(LANE + 'family-orb.css'/'family-orb.js')`.
  Measured: `family-orb.css` (85,789 B) and `family-orb.js` (12,610 B) —
  9/10 200-char chunks verbatim in the vault file each; the 1 miss per file
  is the lane file's own header comment ("Taken verbatim from the locked
  vault file…"), not content. The same 10/10 chunks are verbatim in
  `staged-end.html`. So the chain vault → lane copy → staged is
  byte-for-byte on content. (My first 80-char window test gave weak
  numbers — orb-block 1/6, `data-orb="n"` 0/6 — because the windows
  include surrounding document context that differs between the two files,
  and "diamond-plate" as a literal string does not exist in the vault at
  all — it says "diamond-checked" / "diamond facets". Those were method
  artifacts, not content differences; the chunk test is the sound one.)
- (c) **NO mechanical gate exists in the build path — this is why Gate 1
  fails.** Verified by me in `build-official.mjs`: **zero** occurrences of
  `8a25720d`. It logs family sha *prefixes* only (lines 75, 136:
  `sha(famCss).slice(0, 12)`, `sha(famJs).slice(0, 12)`) and never compares
  them to the locked fingerprint; nothing fails the build on mismatch. The
  ~35 `assert(...)` lines (419–453) check substring presence only
  (`s.includes(...)`), never family identity, never JS parseability — which
  is exactly how D19 shipped. The fix10 patch checks only OFFICAL_N.png's
  sha. **No human "I checked" counts — and no machine refuses either.**
- **What fix11 must add (Gate 1):** before the build, assert the vault
  file's size (436,400 B) + sha256 (`8a25720d…`) and FAIL otherwise; assert
  every harvested block in the assembled output is byte-identical to the
  vault (compare, don't log); and `node --check` every assembled inline
  script, failing the build on any SyntaxError. Until that gate exists in
  the build, Gate 1 cannot be MET by any checker.

### GATE 2 — RE-PROBE EVERYTHING, EVERY ROUND: **MET (re-probe done; results below)**

Every old defect was re-tested in this round. "Bytes present" means the fix
code is in the staged bytes; it does not count as a pass where the walk
never renders (D19 blocks all render proofs).

| Defect | Re-test result |
|---|---|
| D1 rotation (new picture each screen, 11-file set) | Bytes PASS (11 unique `/nayapic-*` refs, rotation code); render UNPROVEN (D19) |
| D2 picture BIG, dead centre | Bytes PASS (96 px stage / 120 px end CSS, corner avatar removed); render UNPROVEN |
| D3 I button dead centre bottom | Bytes PASS (`left:50%;bottom:10px`, old rule gone); render UNPROVEN |
| D4 no back/next arrows | Bytes PASS (0 `fpWalkBack`/`fpWalkNext` ids); render UNPROVEN |
| D5 no mic on "Type your own skill" | Bytes PASS (`f.id !== 'skillselse'` guard); render UNPROVEN |
| D6 boards hug content | Bytes PASS (card `flex:0 1 auto`); render UNPROVEN |
| D7 Hub R23 pill overlap (Hub-owned) | UNPROVEN — landing unreachable (walk dead) |
| D8 end buttons lift whole on hover | Bytes PASS (hover lift + `:active scale(.97)` CSS); render UNPROVEN |
| D9 returning stale-key user, Try again | Bytes fix present (adopt + honest line); render UNPROVEN (fail screen unreachable) |
| D10 entrance N | **FAIL (render)** — OFFICAL_N verbatim in bytes, cropped fragment on screen |
| D11 identity (live date, name persists/prints, name field) | **FAIL in part** — field ✓, cert prints name ✓ (with overlap), no date shown, entrance save/restore ✗ |
| D12 example cards visible whole | Bytes fix present (82%, scrollable, poster `bottom:156px`); render UNPROVEN |
| D13 Q26 last line | **NOT FIXED in fix10 (not named in the patch)**; render UNPROVEN |
| D14 Q7 match from own answers, family CONNECT | Bytes fix present (poster gone, dynamic def, `bd-match-connect`); render UNPROVEN |
| D15 Q20–22+Q24 helper above box | Bytes fix present (`'Our example: ' + step.def`); render UNPROVEN |
| D16 clock live, never 9:41 | Bytes PASS (0× `9:41` in end bytes); render UNPROVEN |
| D17 short viewport 751×445 | Bytes fix present (`@media (max-height:520px)`); render UNPROVEN |
| D18 walk state per-user | Bytes fix present (`walkKey()` ×3); render UNPROVEN |
| Refinement 1 — honest fail line rendered | Bytes PRESENT as `couldn\u2019t…` escape; render UNPROVEN (fail screen unreachable) |
| Refinement 2 — does `agmt-b06.png` RENDER? | **PASS on the question** — 0 agmt-b06 imgs render on the entrance viewport; walk face unrenderable |
| Refinement 3 — the one `9:41` | **PASS (bytes)** — JS comment only in start bytes; 0 occurrences in end bytes |
| Fix9 scorecard items 1–9, 15 (bytes/sha, full walk, 2 buttons, ball whole, Hub/pricing, Q-count, 5-button screen gone, no pink, desktop) | Re-tested: bytes/sha ✓ (start), Q-count 26/26 ✓ (bytes), no pink hexes ✓; full walk / end screen / ball / Hub / pricing / desktop all UNPROVEN (D19) |

The cautionary example holds: fix10 fixed items in bytes and broke the
whole walk doing it (D19) — exactly why every old defect is re-probed.

### GATE 3 — A FRESH LINK EVERY ROUND: **NOT MET**

- (a) **No distinct fix10 link exists.** Fix10 deployed to the exact same
  URL as fix9: `https://official-walkthrough-staging.nayapower.workers.dev/`
  (fix9 report names this URL; my brief names this URL; no new `cb`/`ref`
  anywhere). Grep of the whole fix10 directory finds no distinct fix10
  staging URL for the walkthrough — only the same base URL, walk-param
  probe URLs on it, and unrelated Hub/pricing URLs.
- (b) **The fix9 link is NOT dead.** It returned HTTP 200 on all three of
  my fetches and served *different* bytes mid-check (sha `1e2683a2…` at
  17:09–17:23 → `9f8f78f5…` at 17:57). A stale tab on it shows the old
  build — the exact failure the gate was created for (he saw the old
  spinning N because his tab was still on the old build).
- **Fix11 must mint a fresh link and kill the old one.** Do not reinterpret
  the gate: one new link per round, old one dead.

### GATE 4 — ONE SHARED DEFECT LIST: **MET (checked; cross-lane defects named below)**

Read `~/workspace/team-nitro/SHARED-DEFECT-LIST.md` (created 2026-11-29
~10:25 MST) before finalising. Fix10 checked against every applicable
item — universal U1–U11 and walkthrough W1–W14 (plus certificate C1–C7
where the identity page touches them).

**Universal items:**
- U1 pink — NOT PRESENT (no pink hexes in staged bytes).
- U2 flat anything — UNPROVEN on the walk (dead); not observed on the
  entrance/identity renders.
- U3 oversized icons / orbs over labels — **PRESENT in fix10 (D10): the
  300 px main N overflows the viewport (right edge 404 > 390) and is
  clipped.** Cross-lane: already on the list; fix10 repeats it.
- U4 wrong rings — PARTIAL: the N's ring IS checkered (it is inside the
  OFFICAL_N.png itself, never a solid gray ring) and the N is upright in
  the source file; the soft purple glow *behind* the N is not separately
  observable on the cropped render; marble-CW / ring-CCW rotation
  unproven (walk dead, entrance N static in screenshots).
- U5 dead taps — **PRESENT in fix10: the walk is dead, so every walk tap
  is dead (ball, Try again unreachable).** The identity ENTER tap works
  (POST 201 proven). Cross-lane: already on the list.
- U6 gray text / text under 17 px — **PRESENT in fix10: `check-design-laws.py`
  on the staged bytes = 81 FAILs, sampled all §2.3 SIZE (11–16.5 px).**
  Pre-existing across the portal file, not fix10-invented — present all
  the same. Cross-lane: already on the list.
- U7 neon / colour wash / glow inside — not observed on entrance/identity
  renders; walk unrenderable.
- U8 two same colours together / invented parts — **PRESENT in fix10: the
  D19 `onerror` handler is invented, not harvested — and it breaks the
  build.** Colour-flow doubling unproven (walk dead). Cross-lane: already
  on the list.
- U9 stale build shown — **PRESENT in fix10, exactly as written: the same
  URL served different bytes mid-check; a stale tab shows the old build.**
  Cross-lane: already on the list (this is its textbook case).
- U10 buttons overlaid / text clipped / empty space — **PRESENT in fix10:
  (a) the identity page's giant typed name strikes through "This
  certifies that" (N1); (b) the main N clipped by the `.core` edge (D10).**
  Cross-lane: already on the list.
- U11 THE N (soft purple glow behind + checkered ring, never solid gray;
  N upright and still; marble CW, ring CCW) — same as U4: checkered ring
  ✓, N upright in source, glow-behind not separately observable,
  rotation unproven.

**Walkthrough items W1–W14:** W1 (D9) unproven by render; **W2 (D10)
FAIL**; **W3 (D11) FAIL in part**; W4 (D12), W6 (D14), W7 (D15), W8
(D16), W9 (D17), W10 (D18), W11 (D1/D2), W12 (D3), W13 (D4/D5/D6),
W14 (end screen) all unproven by render with the fix present in bytes —
**except W5 (D13/Q26), which fix10 does not name at all and which remains
completely untested by render.**

**Certificate items present on this page (cross-lane):** C2 NOT MET
(heading is purple letterspaced, not white); C3 NOT MET (button reads
"ENTER" with a purple edge, not "Enter NayaNET" with a green edge); C6
NOT MET (name overlaps/squishes "This certifies that" — same defect as
N1/U10); C1 met-by-absence only (no date shown at all — not by design,
and no live-date proof); C7 testable ✓ (fresh typing flow tested with
"Checker Ten"); C4/C5 unproven (bottom of the cert not walked; N static
in screenshots, spin unproven; corner jewels purple ✓).

**NEW defects found in fix10, to be added to the shared list the same
pass:**
1. **D19 — an unescaped quote in an assembled script kills the whole
   page; build asserts never parse the JS.** Proposed new universal item
   (U12): *the build must `node --check` every assembled inline script
   and fail on any SyntaxError; substring asserts never prove a script
   runs.*
2. **Entrance-save listener not firing on the live node** (typed name
   never reaches localStorage on end bytes, 3/3 runs incl. synthetic
   dispatch). Proposed: fold into W3 or add as W15.
3. **Identity name-overlap** (giant display name strikes through "This
   certifies that"). Proposed: new instance under U10 / certificate C8.

**Gate summary: G1 NOT MET · G2 MET (re-probe done, table above) ·
G3 NOT MET · G4 MET (list read, every applicable item checked,
cross-lane defects named, new defects stated for adding).**
A PASS with any gate NOT MET is not a pass — this round is GOES BACK on
both the gates (G1, G3) and the defects.
