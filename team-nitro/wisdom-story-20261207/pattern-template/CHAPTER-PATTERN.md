# THE CHAPTER PATTERN — SAVED TEMPLATE (Shawn's order, 2026-12-08 ~08:46 MST)

**What this is:** the breathing pattern, saved once so every chapter is a CLONE of it — never a rebuild. Each new chapter = clone the pattern (even with content in it) → paste the new chapter's words in → swap the six images. This template is also the registered starting template for the citizen-facing **Add a Story** door (Shawn's ruling ~08:47 MST: click Add a Story, the story starts in this pattern; every block in it can be changed, deleted, added, or moved — it is a starting point, not a cage).

## THE PATTERN (one chapter, in order)

| Seat | Frame | Boards | Image seats |
|---|---|---|---|
| Door | Chapter announcement / cover board | full board: level · hook · name · nutshell | — |
| F1 | Intro | **one-third IMAGE + two-thirds TEXT** (`tt-right`; the image carries the chapter title) | 1 |
| F2 | — | image · text · image (thirds) | 2 |
| F3 | — | text · text · text (thirds) | 0 |
| F4 | — | text · image · text (thirds) | 1 |
| F5 | — | text · image · text (thirds) | 1 |
| F6 | — | text · image · text (thirds) | 1 |
| Close | Closing wisdom board | the chapter's wisdom line + its final image | (the closing's own) |

**Six one-third images per chapter** — the exact number Shawn counted and locked. Navigation: click IN = next frame; click OVER = next chapter's cover. The reader's place is remembered.

## MEASURED TEXT BUDGETS (desktop binds; THE-FRAME-TEXT-BUDGET.md + its 2026-12-08 addendum)

- Two-thirds text board, flowing form: **100 words / 575 chars** (bullets form: 60 / 335)
- One-third side board: **40 words / 255 chars** · one-third middle board: **20 words / 125 chars** · closing board: **40 / 255**
- Full cycle capacity ≈ **500 words**; a chapter seats into as much of the cycle as its words need at full power — never padded, never crushed. (Citizen guidance that rides with Add a Story, in Shawn's words: ask your AI for six images and about 300–400 words per chapter.)

## HOW IT IS BUILT IN THIS PAGE FAMILY (the clonable mechanics)

- A chapter is a run of `after` ops in the page's clone store: announcement op (layout `full`, carries `announce{level, hook, name, nutshell}`) → F1 op (layout `tt-right`) → F2–F6 ops (layout `thirds`) → closing op (layout `thirds`; its wisdom text + final image ride its seats).
- Seat contents live in the innovations store, keyed `"<slide>-<A|B|C>"`: `txt` for text seats, `img` for image seats. Parity law of the renderer: on even slide indices the side seats render as image boards unless a `txt` entry stands there — a text seat on an even slide MUST carry an explicit `txt` entry; on odd slides a seat with no entry falls back to the board's own default text.
- The two-thirds geometry is the fixed template master's harvested CSS (`TT GEOMETRY` block: at ≥901px the centre flexes 2 against the standing third's 1; on the phone the boards stack full-width, image first).
- The machine-readable clone fragment is `CHAPTER-PATTERN-TEMPLATE.json` beside this file: the seven frame ops + the seat map, ready to be re-keyed for any chapter.

## WHERE IT STANDS

- **In the book:** the Prologue unit of `story-of-wisdom-final-form.html`, staged at https://wisdomladder.nayanet.app/ (staging header on; promotion is Shawn's tap).
- **Saved on the computer:** this folder (`pattern-template/`) in the story workspace, committed with the book on branch `completion-eye-20261207`.
- **Second domain:** the same committed bytes are served by the proof host (naya-proof-host.nayapower.workers.dev) — the pattern can be opened there by file + ref. A dedicated second domain of its own is a separate wiring step, on Shawn's word.
