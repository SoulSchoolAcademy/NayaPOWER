# THE CHAPTER PATTERN — SAVED TEMPLATE (Shawn's order, 2026-12-08 ~08:46 MST)

**What this is:** the breathing pattern, saved once so every chapter is a CLONE of it — never a rebuild. Each new chapter = clone the pattern (even with content in it) → paste the new chapter's words in → swap the six images.

**DUAL IDENTITY (Shawn's ruling ~08:47 MST):** this template is (1) the chapter pattern of *The Story of the Wisdom Ladder*, and (2) the citizen-facing **ADD A STORY starting template** — click Add a Story, boom, the story starts in this pattern, chosen because it is proven beautiful on mobile, carries a good amount of words, and a reasonable number of images. Every block in it can be changed, deleted, added, or moved — a starting point, not a cage. Citizen guidance that rides with the door, in Shawn's words: ask your AI for six images and about 300–400 words a chapter — the perfect amount — on any subject, put it in, and you have your own custom story.

## THE TEMPLATE FAMILY (three pieces, in order)

### 1 · THE STORY COVER — IMAGE · TEXT · IMAGE
The recommended citizen cover, standing before the chapter pattern. In this page family the cover is its own screen (the owner's first page, edited through the same doors as every board): a left one-third image · a middle text board · a right one-third image. **The name of the book stands in the masthead** above the middle board; the middle board carries the story's opening line (the saying). Seats: `cover-img` (img store, left) · `cover-saying` (txt store, middle) · `cover-img-r` (img store, right). The same arrangement also opens the slide run as station 0 (thirds: img 0-A · name board at txt 0-C · img 0-B).

### 2 · THE CHAPTER PATTERN (one chapter, in order)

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

### 3 · THE ENDING BLOCK — a Smart Block (Shawn's spec ~08:52–08:56 MST)
The story's ending page as a **Smart Block in the template master's block family** — citizens add it from the templates in Add a Page / Add a Story, or from Add Smart Block anywhere they build. Default line: **"Learn. Create. Connect. And grow with us."** with a **Join** button beneath it. **Fully the creator's — nothing hard-coded:** the line, the button text, and the link are ALL owner-editable fields through the block's own edit door. The link is inserted when the block is added — the creator's own affiliate link, so a reader who clicks through and joins pays the creator; it swaps like an image swaps, and it can point at the creator's own website or social site instead of NayaNET. NayaNET's own stories carry the same block with the house link. **Three formats:** one-third (the primary, most common) · two-thirds · full page. Built and standing in `ENDING-BLOCK.html` beside this file (family graphite, the family's own `.naya-btn`).

**How the Ending Block registers in the library (for the Phase 5 lanes):** the family's Smart Block library is the clone store's `added` list in `naya-page-clone-v1` — the same list that carries The Thirds Board · Two-Thirds Left · Two-Thirds Right · The Full Board — surfaced by the plus panel's *Add Smart Block / Add a board* doors. Phase 5 adds the three entries named **"Ending Block"** (one per format; full entry shapes in `CHAPTER-PATTERN-TEMPLATE.json` under `family.endingBlock.libraryRegistration`), renders `chapter.block{type:"ending"}` as the graphite board + `.naya-btn` from `ENDING-BLOCK.html`, and wires the edit door to the three fields (line · buttonLabel · link). The Add a Story and Add a Page template lists offer the Ending Block beside this chapter pattern. **For Shawn's own book: no ending block — "the original story we're just going to do straight up."**

## MEASURED TEXT BUDGETS (desktop binds; THE-FRAME-TEXT-BUDGET.md + its 2026-12-08 addendum)

- Two-thirds text board, flowing form: **100 words / 575 chars** (bullets form: 60 / 335)
- One-third side board: **40 words / 255 chars** · one-third middle board: **20 words / 125 chars** · closing board: **40 / 255**
- Full cycle capacity ≈ **500 words**; a chapter seats into as much of the cycle as its words need at full power — never padded, never crushed. (Rendered-fit note: the book's centre board physically holds more than the conservative middle-third guide — the Prologue's 182-char Question board stands in the F2 centre with no overflow at 390 or 1440, probe-proven 2026-12-08.)

## HOW IT IS BUILT IN THIS PAGE FAMILY (the clonable mechanics)

- A chapter is a run of `after` ops in the page's clone store: announcement op (layout `full`, carries `announce{level, hook, name, nutshell}`) → F1 op (layout `tt-right`) → F2–F6 ops (layout `thirds`) → closing op (layout `thirds`; its wisdom text + final image ride its seats).
- Seat contents live in the innovations store, keyed `"<slide>-<A|B|C>"`: `txt` for text seats, `img` for image seats. Parity law of the renderer: on even slide indices the side seats render as image boards unless a `txt` entry stands there — a text seat on an even slide MUST carry an explicit `txt` entry; on odd slides a seat with no entry falls back to the board's own default text. Two-thirds arrangements only survive on even indices (the parity guard strips them on odd slides) — which is why the pattern's F1 stands at an even index in every chapter run.
- The family root law: the base list's first group cannot be deleted and an announcement cannot stand at index 0 — the pattern therefore always runs cover (index 0) → announcement (index 1) → F1 (index 2).
- The two-thirds geometry is the fixed template master's harvested CSS (`TT GEOMETRY` block: at ≥901px the centre flexes 2 against the standing third's 1; on the phone the boards stack full-width, image first).
- The machine-readable clone fragment is `CHAPTER-PATTERN-TEMPLATE.json` beside this file: the frame ops + seat map + the family registration, ready to be re-keyed for any chapter.

## WHERE IT STANDS

- **In the book:** the Prologue unit of `story-of-wisdom-final-form.html`, staged at https://wisdomladder.nayanet.app/ (staging header on; promotion is Shawn's tap) — pattern standing, mock images in the six seats, the Prologue's real final words (THE-SWEET-SPOT-TEXT.md) seated.
- **Standalone on this computer:** `CHAPTER-PATTERN-TEMPLATE.html` in the story folder — the pattern unit standing alone in the family's own machinery: cover screen (neutral) → cover station → announcement → F1..F6 → closing, every seat carrying a neutral placeholder a citizen replaces, mock images in all image seats. Walk-proven (9 stations, 0 errors). One chrome note: the first station's chrome label reads "INVITATION" — the family names its first station from the base list; the citizen's name board itself carries their story's name.
- **Second domain:** the same committed files are served by the proof host (naya-proof-host.nayapower.workers.dev) — links in the lane report (REPORT-PATTERN-TEMPLATE.md). A dedicated second domain of its own is a separate wiring step, on Shawn's word.
