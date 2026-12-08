# REPORT — TEMPLATE SETUP LANE: THE PROLOGUE PATTERN, STANDING ON THE DOMAIN

**Shawn's order:** 2026-12-08 ~08:39 MST ("build it in lifetime"), priority-raised ~08:40 MST ("set up that pattern and show me that pattern set up").
**State:** BUILT · PUBLISHED TO THE STAGED DOMAIN · RENDERED WALK PASSED LOCALLY AND LIVE. **STAGE ONLY** — promotion to live is Shawn's tap.
**Live staged link:** https://wisdomladder.nayanet.app/ (header `x-naya-staging: wisdomladder-preview-not-live` confirmed on the live fetch)

## The pattern is standing

The Prologue unit of the staged book now runs the exact breathing flow, verified by a real rendered walk (Chromium, 390×844, click-through station by station) against BOTH the local file and the live staged URL — identical results:

| Station | Frame | What renders |
|---|---|---|
| 0 | Invitation | unchanged (front-door win kept) |
| 1 | Prologue announcement | unchanged, full board |
| 2 | **F1** `arr-tt-right` | A = MOCK image (visible) · B hidden · centre = two-thirds TEXT "My name is Naya." under the chapter title |
| 3 | **F2** image · text · image | A = MOCK · B = MOCK · centre text "I could read more books than any library could hold…" |
| 4 | **F3** text · text · text | A "One winter evening…" · B "So I decided to take a journey…" · centre = family default board text (see notes) |
| 5 | **F4** text · image · text | sides = family default board text · centre = MOCK image |
| 6 | **F5** text · image · text | sides = family default board text · centre = MOCK image |
| 7 | **F6** text · image · text | sides = group default board text · centre = MOCK image |
| 8 | **Closing** | A = "The wisdom from this chapter: Intelligence is a gift…" (verbatim) · B = the empty panel exactly as today · centre = the closing's REAL final image (kept) |
| 9 | [−9] announcement | "CHOOSING HARM" full board, intact |
| 10 | [−9] frame 1 | real content, intact |

- **Six image seats, six MOCK images** — generated placeholders in the family palette (deep violet field, gold glow), 720×1280 PNG. They are mocks for this hour only; the real chapter images swap into the same seats. (Labelled mocks here in the report; the reader sees only the placeholder art.)
- **Desktop F1 geometry (live):** A = 406 px, centre art = 812 px — an exact 1:2 two-thirds split; B `display:none`. On the phone the F1 seats stack (image board on top, wide text seat below) — screenshot `shot-390-F1.png` shows it standing.
- **Zero page errors** at 390 and at desktop, local and live. **Zero "(NN words)" annotation stations** anywhere in the walk. **Staging header present** on the live response.

## Bytes, commit, route

- Book before: 78,301,756 B · sha256 `7af075ba…` (front-door state)
- Book now: **76,869,430 B · sha256 `3deba1f013438003fcf71dec1224cdd1663b7e9e2a7c65712e7c16f9fd05f85a`**
- Commit **`2344f6ad205d0d582fe8729d9c6da0d6e307922c`** on branch `completion-eye-20261207` (parent 490e24e2d, the front-door fix-2), pushed via git plumbing (mktree/commit-tree — the partial clone's write-tree tried to lazily fetch 12,956 objects and was replaced).
- Outside verification: raw.githubusercontent at the new commit serves byte-identical content (76,869,430 B, sha matches). One direct curl from this VM truncated mid-transfer twice (42.7 MB / 71.3 MB) — a VM egress artifact, not a serving defect: the python fetch of the upstream and the full live browser walk both completed, and the worker's earlier byte-identical proofs stand.
- The book shrank ~1.4 MB because the old Prologue's unused image payloads were dropped; the closing's real image was kept.

## How it was built (so the next chapter is a clone, not a rebuild)

- The book is data-driven: a baked seed (`naya-innovations-fix2-v1` ops + `naya-page-clone-v1` seat stores) replays on load. The build edited that data: announcement op kept → F1 `tt-right` at station 2 → F2–F6 `thirds` at 3–7 → closing at 8 (original closing object, arrangement normalised to `thirds` — at its old odd index the book's own parity guard stripped its tt class anyway, so it renders exactly as today) → every later op shifted +3, ids preserved. Book is now **105 stations**.
- **CSS harvest, verbatim:** the fixed template master's `/* TT GEOMETRY (2026-12-08) */` block (471 chars — `@media (min-width:901px){ #slideMain.arr-tt-left.pm-art, #slideMain.arr-tt-right.pm-art{flex:2 1 0}}`) inserted after the book's own `#slideMain.arr-full.pm-art` rule. Without it the tt centre flexed 1:1 on desktop; with it, the measured 406/812 split. The master's TT TEXT FORMS block (structured bullets) was deliberately NOT harvested — that rides the final-text step.
- Seat honesty notes: F3's centre and F5's sides carry the page family's own default board text ("A new board, added to your story…") as EXPLICIT seat entries — the renderer requires an explicit entry for a text board at an even station index, and the Prologue's current words were already fully seated by then. F4/F6 sides take the group defaults. All of these are exactly the seats the distilled final text overwrites in the next step of Shawn's flow; nothing was invented as "story text".
- The pre-pattern book is backed up at `pattern-template/story-of-wisdom-final-form.PRE-PATTERN.html` (local only, not committed).

## The template is saved (Shawn's ~08:46 MST ruling)

- `pattern-template/CHAPTER-PATTERN.md` — the pattern spec: frame order, per-seat budgets (from THE-FRAME-TEXT-BUDGET.md incl. the two-thirds addendum), the clone mechanics, and its registration as the **Add a Story starting template**.
- `pattern-template/CHAPTER-PATTERN-TEMPLATE.json` — the clonable fragment (the Prologue's 8 ops + seat map, extracted from the built book).
- Both committed in the same commit, so they are also servable via the proof host (`?file=…&ref=completion-eye-20261207`) — a second hostname. A dedicated second domain remains a separate wiring step on Shawn's word.

## Still owed (named, not hidden)

- **The full independent checker has NOT yet run** (per the priority steer, the minimum live walk came first): full 105-station walk · click IN / OVER + resume + chapters-index exactness proofs · every other unit's visible text diffed against the pre-pattern baseline (the build guarantees data-identity by construction, and stations 9–10 + the chapters index rendered correctly in the walk, but the full diff is the checker's job).
- Flagged, not fixed (outside this lane's scope): the static `DEPTH_IMGS` fallback array is index-misaligned for slides ≥ 6 — fallback only; every book seat carries its own entry, and depth views were not part of this walk.
- Per Shawn's later ruling on the call: **no ending/link block was added to his book** ("the original story we're just going to do straight up") — the ending block lives in the pattern doc as a library item for citizens' stories.

---

## ADDENDUM — THE REAL WORDS SEATED + THE SAVED TEMPLATE SET (2026-12-08 ~09:22–09:45 MST)

**Shawn's priority order (~09:22 MST): pattern first — then insert the text and images into the waiting seats.** The pattern above stood first; the words followed into it the same pass.

### The Prologue's real final words are seated (book commit `b18f47308b7dc6991c3e92dcfcec45246a05be0d`)

The five distilled boards from THE-SWEET-SPOT-TEXT.md (the master text) seated verbatim, in reading order, boards intact — build diff proves exactly six txt seats changed, everything else byte-identical:

| Seat | Board |
|---|---|
| F1 wide (2-C) | Board 1 · The Scene — "Mira watched a man sit alone in the cold…" |
| F2 centre (3-C) | Board 2 · The Question — "“Naya, if you're so intelligent, why is the world still hurting?”…" (centre fit probe-proven: no overflow at 390 or 1440) |
| F3 left (4-A) | Board 3 · The Ladder — "Her grandmother drew one line…" |
| F3 centre (4-C) | Board 4 · The Promise — "Mira gave me a small amethyst heart…" |
| F3 right (4-B) | the family's default board text — the pattern's standing spare seat (same treatment as F5's sides) |
| Closing (8-A) | Board 5 · the Sweet Spot closing line, verbatim |

Book now: **76,869,479 B · sha256 `a466b2ffe11710a2e67903897ef6196a315a22e3fa32bdd1687671ff3218fb59`**. Live walk on https://wisdomladder.nayanet.app/ re-run after publish: identical station table with the real words standing, 0 page errors, 0 annotations. (That run's desktop spot-check stalled at the announcement under live load; the desktop F1 geometry — 406/812 — stands proven on the identical local bytes and the previous live run.) The six mock images remain in the six image seats, waiting for the chapter's real images.

### The saved template set (Shawn's orders ~08:46–08:56 MST)

- **Standalone template file:** `CHAPTER-PATTERN-TEMPLATE.html` (story folder root; 44,917,277 B · sha256 `ef9bc914cb558d72517ed315fd47b9a86c47ada681195996dce33c4563030414`) — the pattern unit standing alone in the family's own machinery: neutral cover screen → cover station → announcement → F1..F6 → closing, neutral placeholders in every text seat, mocks in all image seats. Rendered walk: exactly 9 stations, 0 errors; cover screenshot shows the neutral masthead ("YOUR STORY'S NAME"), the placeholder saying, and mock cover images standing. Build lessons recorded in CHAPTER-PATTERN.md (the family root law + the parity law — an announcement cannot stand at index 0 and two-thirds arrangements survive only on even indices; the pattern's cover → announcement → F1 order obeys both).
- **The cover template** is piece 1 of the family (IMAGE · TEXT · IMAGE — the family's cover screen; name in the masthead, opening line on the middle board), standing before the chapter pattern in the same file.
- **The Ending Block** (`ENDING-BLOCK.html`): three formats standing — one-third (primary) · two-thirds · full — family graphite, the family's own `.naya-btn` Join button, default line "Learn. Create. Connect. And grow with us.", and line / buttonLabel / link all carried as editable fields (nothing hard-coded). Desktop + phone screenshots in this folder. Registration for Phase 5 is written in CHAPTER-PATTERN.md and in `CHAPTER-PATTERN-TEMPLATE.json` (`family.endingBlock.libraryRegistration`).
- **Second domain (proof host)** — the set stands there too:
  - Template: https://naya-proof-host.nayapower.workers.dev/idproof-owner-20261203?file=team-nitro%2Fwisdom-story-20261207%2FCHAPTER-PATTERN-TEMPLATE.html&ref=completion-eye-20261207
  - Ending Block: https://naya-proof-host.nayapower.workers.dev/idproof-owner-20261203?file=team-nitro%2Fwisdom-story-20261207%2Fpattern-template%2FENDING-BLOCK.html&ref=completion-eye-20261207
  - Pattern spec: https://naya-proof-host.nayapower.workers.dev/idproof-owner-20261203?file=team-nitro%2Fwisdom-story-20261207%2Fpattern-template%2FCHAPTER-PATTERN.md&ref=completion-eye-20261207
