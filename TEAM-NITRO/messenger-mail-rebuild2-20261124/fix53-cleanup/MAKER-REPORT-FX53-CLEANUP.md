# MAKER REPORT — fx53-cleanup (Mail + Messenger, PERFORMANCE CLEANUP + DM BAR SWAP)
Filed 2026-12-02 ~19:2x MST · Lane: messenger-mail-rebuild2-20261124 · Track A Maker, Mail Team (Team 4) · STAGED ONLY — live untouched.

## Staged link (filled by the filing step — see the last line of this report's filing output)
- **Branch:** `messenger-mail-rebuild2-20261124-unified-fix53`
- **Built file:** `messenger-mail-fx53-cleanup.html` — **1,847,027 B, sha256 e86f10eb66d0127b4f13f6cb9bbcbbe9b910166b4a3a588e452911d0fb54af7a**
- **Base:** fx52 filed build — 1,841,333 B, sha256 649f51972973dfad308a3f1ad2874b0205e12266be2d864a9a8a15ceab5e2661 (verified before any edit; build refuses on mismatch).

## What this build is
Runtime-churn cleanup only — no design, layout, visible DOM/class, text or feature change — plus ONE captain-steered treatment swap (DM bar, below). Every edit is an exact-string replacement in `build-fx53.cjs` with a hard count assertion; the build fails rather than guessing.

## The cleanup (enumerated — this list is the whole diff)
1. **Duplicate intervals removed (4):** fx12 `setInterval(fx12Sweep,1000)`, fx46 `setInterval(fx46ApplyLove,120)`, fx47 (250 ms), fx48 (250 ms). In each layer the identical function set already runs via that layer's MutationObserver (childList/subtree/class) plus a direct boot call — the interval was a second, perpetual trigger of the same sweep.
2. **Self-retriggering style observation dropped (6 filters):** every mixed `attributeFilter:['class','style']` (×3) and `['style','class']` (×3) → `['class']`. These observers also watch childList+class, so structural/class changes still fire them; what goes is the loop where a sweep writes `style.*` and re-triggers itself. **Kept deliberately (2):** the style-ONLY observers (fx35 chip corrector, fx38 unbanish) — their documented job is reacting to another layer's style write; removing them could change behaviour.
3. **Perpetual rescans slowed (15):** fx36 100→500 · fx30 100→400 · fx37/fx38/fx39/fx40 300→900 (fx41, the latest layer, keeps its 300 ms final pass) · fx44/fx45 200→750 · fx34 200→1000 (3 of its 5 fns also run via its observer) · fx51 250→500 · fx51Det1 100→500 · fx50 250→500 · fx50b 250→500 · fx48Stack 250→500 · fx49 250→500. All are idempotent fix-up passes. Finite self-clearing bootstrap polls (e.g. lines 4409, 5871, 5915, 14278) were left alone — they stop themselves.
4. **Coalescing shim (1 script, first in `<head>`, before every other script):**
   - *MutationObserver:* per-instance leading+trailing throttle, 50 ms window (fx51's own in-house precedent is 100 ms). First callback in a burst fires at native timing; repeats inside the window coalesce, with **all mutation records accumulated and delivered** — no record dropped, no callback invented. The real observer is returned, so `observe/disconnect/takeRecords` behave natively.
   - *setInterval:* ticks are skipped while `document.hidden` (a hidden page has no visible behaviour to serve), and sub-250 ms delays are floored to 250 ms.

## DM BAR SWAP (captain steer, 2026-12-02 — the DM bar was found)
fx52 dressed `.nm-bar` in the Code Set's borrowed `.hub-bar` because the fx52 seat grepped "DM/mail" and missed the real unit. The real unit is **unit 14 of Naya Code Set __6 — "Your worlds & NayaNET — connect with like minds"** (index: `code-set-library-20261202/CODE-SET-INDEX.md`).
- **Source:** `~/workspace/user/files/Naya_Code_Set__6.html` — 375,110 B declared in the index; file on disk 373,996 chars, **sha256 f7ecb95735595834d6830a3f26a6725913ca56082254de39e0aae767cf95a035** (build refuses on mismatch).
- **Unit 14 markup:** char offset **306,692** in __6 (search pill + `.theme-board.person` cards: initial ball, name, % in digit tiles, four 42 px colour balls — instant message blue `#0f52ba` · mail gold `#d4a017` · audio green `#07925f` · video purple `#5e166e`).
- **Treatment harvested:** the Kit board the unit's cards are built from — rule `.btnset .theme-board` at char **158,671** in __6, hover rule `.btnset .theme-board:hover` at char **161,673**. Declarations were extracted by brace-matching in the build script (no hand-typing) and re-pointed at the existing slots in a `<style id="fx53-dmbar">` block placed immediately after the fx52 layer:
  - `.nm-bar` — borrowed hub-bar surface **superseded** by the theme-board surface (background stack, background-size, border, box-shadow, border-radius) + the rule's own `--c/--cg` defaults.
  - `.fx23-contact` — fx52's graphite board **superseded** by the same theme-board surface + theme-board hover shadow; the slot keeps fx52's per-slot `--c` (the __6 cards likewise carry their own `--c` inline).
  - Verification: every transferred declaration is present in __6 AND in fx53 (background stack matches whitespace-normalised; border/box-shadow/radius/background-size/hover-shadow byte-exact). Slot layout/geometry declarations were not touched. `!important` is cascade mechanics only (fx52's layer used it the same way).
- **__7 corrected contact card (name UNDERNEATH, carbon graphite): NOT shipped.** It is a marked-UNPROVEN addendum in the __7 candidate (`code-set-library-20261202/Naya_Code_Set__7.html`, addendum at char 359,631). This seat's local probe could not render it (see probe note below), so no proof is claimed and the addendum was not harvested.

## Before / after numbers (static, counted from the bytes)
| Measure | fx52 (before) | fx53 (after) |
|---|---|---|
| File size | 1,841,333 B | 1,847,027 B (+5,694: shim + swap style + edit comments; churn here is runtime, not bytes) |
| `<script>` tags | 60 | 61 (+1 shim) |
| `new MutationObserver` | 50 | 50 (consolidation is runtime: all 50 now pass through the shim's per-instance coalescer; the duplicate *work* — interval+observer double-triggering — is what was removed statically) |
| `setInterval(` calls | 79 | 75 (−4 duplicates) |
| Approx. interval ticks/sec (simple-form intervals, summed 1000/delay) | 245.1 /s | 174.1 /s static (−29%); ≈144 /s with the shim's 250 ms floor applied; **0 /s while the tab is hidden** |
| attributeFilters containing `'style'` | 8 | 2 (the 2 documented style-only correctors, kept) |
| Design-law checker | PASS, 69 warnings | PASS, 69 warnings (parity — zero new) |

## Proof
- **STRIP TEST — PASS.** `strip-verify.cjs` reverses every enumerated fx53 edit (shim out, DM-bar style out, 4 intervals restored, 6 filters restored, 15 delays restored) and the result is **fx52 byte-for-byte: 1,841,333 B, sha256 649f5197…**. Nothing outside the enumerated edits was touched — no visible DOM, class, style, text or feature byte differs except the DM-bar/contact surface declarations named above.
- **Rendered probe — NOT OBTAINED IN THIS SEAT, stated plainly.** The VM browsers cannot render this page here right now: Chromium headless shell and Firefox both die (`Target page, context or browser has been closed`) on the **untouched fx52 base as a control** — fx52's own `minprobe.cjs` fails identically in this seat, so the failure is the known VM browser flap (TOOLS.md), not an fx53 defect. The fx52 lane's rendered walk succeeded earlier under healthier conditions. **Owed to the checker:** run `probe53.cjs` / `ffprobe.cjs` in this folder (mutation counts, settle time, DOM snapshot hash fx52 vs fx53, screenshot at 390) from a working browser seat, plus the __7 corrected-card render proof if the card is rendered there. Main-thread idle/settle improvement is therefore claimed only from the static tick math above, not from a rendered measurement.
- **Organizing law check:** nothing in this build touches the contacts panel's structure — it remains a preview (highest-percentage connections on top + search, no scroll, no stacked sidebars); everyone still lives in Smart Lists via the Auto Organizer, category = origin. No panel markup, class or behaviour was edited.

## Scores
- Maker self-score: **8/10** — the cleanup and the swap are byte-proven and strip-proven, but the rendered before/after (mutation counts, settle time, DOM snapshot, DM-bar computed styles) is still owed by a working browser seat, and the __7 card remains unproven by design.
- Official scorecard: **remains 0** until the checker's rendered walk closes and Shawn's eye passes it. NOTHING LIVE.
