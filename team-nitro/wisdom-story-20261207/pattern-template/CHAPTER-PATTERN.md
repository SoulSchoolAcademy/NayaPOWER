# THE CHAPTER PATTERN — SAVED TEMPLATE (Shawn's order, 2026-12-08 ~08:46 MST)

**What this is:** the breathing pattern, saved once so every chapter is a CLONE of it — never a rebuild. Each new chapter = clone the pattern (even with content in it) → paste the new chapter's words in → swap the six images.

**DUAL IDENTITY (Shawn's ruling ~08:47 MST):** this template is (1) the chapter pattern of *The Story of the Wisdom Ladder*, and (2) the citizen-facing **ADD A STORY starting template** — click Add a Story, boom, the story starts in this pattern, chosen because it is proven beautiful on mobile, carries a good amount of words, and a reasonable number of images. Every block in it can be changed, deleted, added, or moved — a starting point, not a cage. Citizen guidance that rides with the door, in Shawn's words: ask your AI for six images and about 300–400 words a chapter — the perfect amount — on any subject, put it in, and you have your own custom story.

## THE TEMPLATE FAMILY (three pieces, in order)

### 1 · THE STORY COVER — IMAGE · TEXT · IMAGE
The recommended citizen cover, standing before the chapter pattern. In this page family the cover is its own screen (the owner's first page, edited through the same doors as every board): a left one-third image · a middle text board · a right one-third image. **The name of the book stands in the masthead** above the middle board; the middle board carries the story's opening line (the saying). Seats: `cover-img` (img store, left) · `cover-saying` (txt store, middle) · `cover-img-r` (img store, right). The same arrangement also opens the slide run as station 0 (thirds: img 0-A · name board at txt 0-C · img 0-B).

### 2 · THE CHAPTER PATTERN (one chapter, in order)

## ⚠ SUPERSEDED — THE FINAL RHYTHM (Shawn's complete dictation, 2026-12-08 ~11:14 MST)

The F1–F6 frame sequence below is **superseded**. Shawn re-dictated the ONE
pattern in full on 2026-12-08 (~11:10–11:14 MST), correcting the rhythm
himself ("I don't think you got the exact rhythm"). The final rhythm is:

- **COVER: IMAGE · TITLE · IMAGE** — the title of the book in the middle,
  an image on either side, like the cover of a book. Click **OVER** → the
  next chapter's cover; click **THROUGH** → into the chapter.
- **CHAPTER, block by block:**
  1. **Two-thirds board introducing the chapter + one-third IMAGE.**
  2. **TEXT · TEXT · TEXT** (three one-third text boards).
  3. **TEXT · IMAGE · TEXT** — this unit repeats **as needed, MAX three
     times** ("you may even need one or two… if you can just stop at three
     you stop at three") — the chapter's length decides, never padded.
- **THE ENDING (reconciled with Shawn's button rulings, 2026-12-08
  ~11:18–11:20 MST):** after the closing wisdom board stands **the
  two-thirds text board carrying THE BUTTON** — pre-set in this book to
  **Join NayaNET** + the creator's join/affiliate URL — so a reader can
  always Join right there, or click on. The chapter then ends with the
  **NEXT CHAPTER's intro board — its image in the middle** — which is
  itself the door over ("you end it with the next chapter"). The button
  is the universal Smart Block **button option** (see OFFICIAL SMART
  BLOCK ANATOMY below), not a chapter-end-only device: in the 11:14
  dictation the Join rides the chapter's end; the 11:18–11:20 rulings
  seat it on the two-thirds board that stands at every chapter's end.
- Each chapter's **closing wisdom line is never cut** — it seats as the
  final text before the ending board.

Chapter One's six royal-finish frames map across the cover pair, the
intro's one-third image, and the T·I·T image seats; the closing board
carries the descent as its final image. The staged Ladder publishes on
this pattern only.

**THE OLD SEQUENCE (kept for the record — do not build from it):**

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

Navigation: click IN = next frame; click OVER = next chapter's cover. The reader's place is remembered.

### 3 · THE ENDING BLOCK — a Smart Block (Shawn's spec ~08:52–08:56 MST)
The story's ending page as a **Smart Block in the template master's block family** — citizens add it from the templates in Add a Page / Add a Story, or from Add Smart Block anywhere they build. Default line: **"Learn. Create. Connect. And grow with us."** with a **Join** button beneath it. **Fully the creator's — nothing hard-coded:** the line, the button text, and the link are ALL owner-editable fields through the block's own edit door. The link is inserted when the block is added — the creator's own affiliate link, so a reader who clicks through and joins pays the creator; it swaps like an image swaps, and it can point at the creator's own website or social site instead of NayaNET. NayaNET's own stories carry the same block with the house link. **Three formats:** one-third (the primary, most common) · two-thirds · full page. Built and standing in `ENDING-BLOCK.html` beside this file (family graphite, the family's own `.naya-btn`).

**How the Ending Block registers in the library (for the Phase 5 lanes):** the family's Smart Block library is the clone store's `added` list in `naya-page-clone-v1` — the same list that carries The Thirds Board · Two-Thirds Left · Two-Thirds Right · The Full Board — surfaced by the plus panel's *Add Smart Block / Add a board* doors. Phase 5 adds the three entries named **"Ending Block"** (one per format; full entry shapes in `CHAPTER-PATTERN-TEMPLATE.json` under `family.endingBlock.libraryRegistration`), renders `chapter.block{type:"ending"}` as the graphite board + `.naya-btn` from `ENDING-BLOCK.html`, and wires the edit door to the three fields (line · buttonLabel · link). The Add a Story and Add a Page template lists offer the Ending Block beside this chapter pattern. **For Shawn's own book: no ending block — "the original story we're just going to do straight up."**

## OFFICIAL SMART BLOCK ANATOMY (Shawn, 2026-12-08 ~11:18–11:23 MST)

**"The new internet will be made of smart blocks."** The blocks in this
section are part of the **official Smart Block Anatomy** — the blocks
citizens add to create PAGES and STORIES. This entry is the seed for the
general **Add a Story / Add a Page template library**; the
officialization program carries it there.

### The text block family

- **Two-thirds text block** — the wide telling board (the chapter intro,
  the chapter-end board).
- **One-third text block** — the standard board of the thirds rhythm.
- **Full-width text block** — the announcement / full board.

### THE BUTTON OPTION — an anatomy element of every text block

- **ANY text block — two-thirds, one-third, or full width — can carry a
  BUTTON.** The button is an official Smart Block **option**, not a
  special board type.
- **With or without is chosen at block-add time:** when a creator adds a
  Smart Block, they choose *with the button* or *without*. Both kinds of
  board exist; the choice is made in the add-block flow.
- **Placement: centred below the text** — on a two-thirds board, centred
  below the full two-thirds.
- **The label and the URL are fully the creator's:** the button's text
  says whatever the creator wants; it points to any URL the creator
  enters. Editable fields, like the Ending Block's.
- **Purpose (Shawn's framing):** with these blocks, citizens build their
  own **stories, offers, and product presentations** — pictures, videos,
  the telling, and **buttons that take action**. "All of a sudden it's a
  new way to present your product, your service, your story, your book.
  **It's a new format.**" The button is what turns a page into a place
  where the reader can **take action**.

### The Wisdom Ladder instance

The chapter-end **Join NayaNET** button is one pre-set instance of this
option: it stands on the two-thirds text board at every chapter's end,
label pre-set to *Join NayaNET*, URL pre-set to the creator's
join/affiliate field (the house link `https://nayanet.app/` until Shawn's
personal affiliate URL is supplied — one constant, swapped in one place).
Joining delivers the Gift of Wisdom — the full story — inside NayaNET.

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

## TWO MODES — VIEWER AND OWNER (Shawn's ruling, 2026-12-08 ~09:40 MST)

The pattern carries two modes, structurally — not a hidden button:

- **VIEWER MODE** — the viewer always just gets the view. No editing
  affordances of any kind: no plus, no board tool balls, no member gears,
  no "+ Behind" pill, no text-edit cursor. A published story or template
  is baked in viewer mode.
- **OWNER MODE** — only the owner gets the editing: changing out images,
  editing text, the settings.

**The mechanism is the family's own.** The base defines
`window.NayaMember.setSignedIn(on)`, which toggles `body.member-signed-in`.
Without that class, the family's CSS hides every tool
(`body:not(.member-signed-in)` rules over `.clone-plus`, `.clone-tool`,
`.tool-btn`, `.add-btn`, `.third-tool`, in the base CSS and the seam CSS
alike). The seam drives the gate from the page's own store:
`applyMode()` calls `setSignedIn(store.mode === 'owner')`. So a page's
baked `mode` scalar in its clone store decides what a fresh session is:

- `mode: 'viewer'` (the published default — the book and this template
  both bake it) → a fresh session is a viewer, zero editing surface.
- Owner mode arrives only through the owner's own signal: the real member
  session calls `NayaMember.setSignedIn(true)` — the hook the base
  reserves for exactly that ("Do NOT invent a login here"). And by the
  bake shim's storage law, a browser whose edit layer already carries a
  mode (a browser that has edited the page) keeps it over the seed — the
  owner's working browser keeps its doors; the world gets the view.

**Proof (rendered, 390 wide, fresh profiles):** viewer session — body
carries no `member-signed-in`; visible affordances across
`.clone-plus/.clone-tool/.tool-btn/.add-btn/.third-tool/.swap-btn` = **0**
on the cover and at F1; the story navigates (cover → F1, Board 1 standing);
the depth view (a reader feature) opens and closes. Owner session — before
the hook: 0 visible; after `NayaMember.setSignedIn(true)`: the plus and
the board tool balls stand visible, and the owner's doors open.

## THE X LAW — EVERY POP-UP AND PANEL CARRIES AN X (Shawn, 2026-12-08 ~09:46 MST)

"When you pop it up, I can see there's no X to close it back down." The
audit of every pop-up and panel in this family, and what each carries now:

| Surface | How it opens | Its X | Proof |
|---|---|---|---|
| Seam panel (`.clone-panel`) — Add a board, Add image/video/audio, announcement editor, delete confirm | the plus; a board-menu row | `.clone-x`, appended by `openPanel` itself to every panel it builds (40px obsidian ball, top-right) | rendered: plus panel and Add-image panel each open → X visible → X closes |
| Board menu (`.clone-menu`) — Edit text · Add image · Add video · Add audio | the board's tool ball | a menu, not a pop-up: it closes on a row choice, on an outside tap, on its own ball | rendered: opens with the four rows; row choice closes it; outside tap closes it |
| Depth view (`#depthView`) — the reader's go-deeper view | a board's red N | `.depth-x` in its top bar | rendered in a VIEWER session: opens → X visible → X closes |
| Swap pop (`#swapPop`) | the base member gear (retired in the seam build — see note) | **`.depth-x` seated top-right (`#swapX`), wired to `closeSwap()` — added by this build** | click-wiring proven in the book and in the template master (X click → pop closes) |
| Text pop (`#textPop`) | the base text tap (retired in the seam build) | **`.depth-x` seated top-right (`#textX`), wired to `closeTextEditor()` — added by this build** | click-wiring proven the same way |
| Audio panel | an audio board's door | `.clone-x` appended in its own code | code audit |

Note on the two base pops: in the current family builds the seam retires
the base editing surface on purpose (ONE DOOR PER BLOCK — the board's
tool ball and its menu/panel are the owner's doors), and both pops are
force-held shut (`#swapPop,#textPop{display:none!important}` in the seam
CSS and in the template master alike). They cannot open in these builds.
The X is seated in both files anyway — the book AND the template master
(`page-system-20261206/clone-rebuild-20261206/work/page.html`) — so any
surface that runs the base flow again carries the law the moment it opens
them. The same fix shape applies wherever the base pops live.

## THE CHAPTER-END RULE + THE DISTRIBUTION MODEL (Shawn, 2026-12-08 ~10:20–10:37 MST)

**Every chapter end carries exactly two clean options** (not only the story's end):
1. **Next Chapter** — clicks OVER to the next chapter's cover (the standing click-over law).
2. **Join NayaNET** — one beautiful real-object button carrying the **page creator's affiliate URL** (a standard editable field of the template; for the Wisdom Ladder story, Shawn's). The full "Learn. Create. Connect. And grow with us." Ending Block is for the STORY's final ending only.

**Seating (final rhythm, 2026-12-08 ~11:14–11:20 MST — supersedes any fixed-strip rendering):** the two options stand as the chapter's last two boards, not as an overlay strip — the **two-thirds text board carrying the Join button** (the Smart Block button option, pre-set to Join NayaNET + the affiliate field; the board's text is the join invitation line below), then the **next chapter's intro board** (image in the middle) as the door over. In the seated Chapter One build the button is rendered by the ending seam keyed to the chapter-end station, driven by two named constants — the button label and `CREATOR_AFFILIATE_URL` — the pre-set instance of the official option.

**Why (his reasoning):** a reader may want to join at the end of ANY chapter — never make them read the whole story to be asked once. **19 chapters = 19 invitations**, never pushed, always offered. Reading the story is **free for everyone** via a direct link — the public story link is the doorway, not the gift.

**Where the Join button lands (the destination this spec defines):** the affiliate URL lands on the join flow whose lead line is, in his words' substance: **"The Gift of Wisdom is waiting for you. Your own personal copy — yours to keep for good, and to share with anybody this Christmas. Join NayaNET, and it's yours."**

**THE PERSONAL COPY — the gift lives INSIDE NayaNET (his ruling):** the Gift of Wisdom is unique to NayaNET and is received only by entering and completing the join. On joining, the citizen's own copy of the book lives inside NayaNET (installed on their phone), permanently reviewable there — a resident of NayaNET, not a download that drifts. Two placements carry it:
1. **A WORLD named "The Gift of Wisdom"** (alternate name: "The Wisdom Ladder") in Worlds — **every new citizen is a member automatically at join**; clicking the world opens the story. (Building the World rides the Worlds work later; the spec carries it now so nothing is designed against it.)
2. **THE INBOX** — the gift also arrives in the citizen's mailbox, **pre-saved as a STAR** (starred from the start: kept, findable, theirs from day one).

**SHARE THE BOOK WITH YOUR OWN LINK — A STANDARD FEATURE (Shawn, 2026-12-08 ~11:28 MST):** "Can I share the Book of Wisdom and put my affiliate link in? And the answer is yes." **Any citizen can share the Book of Wisdom with THEIR OWN affiliate link in it.** When they share their copy, the **Join NayaNET buttons throughout that shared copy carry the SHARER's affiliate link**, so joins through their sharing credit them. It is the citizen's choice — if they want to share it with their link in, they can; the mechanism is **standard and built in**, never a special build per person. This is the editable-button system doing its job: the Join button's URL field **resolves to the sharing citizen's affiliate link in their shared copy**; the book's own master copy carries Shawn's. (Wiring note: the resolution rides the ambassador/link system — the button field is built to receive it; the per-citizen link resolution itself is a later build step of that system, recorded here as the standard the pattern carries.)

**THE WORLD OF WISDOM — landing + contents:** new citizens **LAND on the World of Wisdom tab** at join — their first view inside NayaNET. Inside that tab, **all 19 chapters stand as Smart Notes** — one Smart Note per chapter, full anatomy, in ladder order. This is where the per-chapter work ultimately seats inside NayaNET.

**THE WISDOM TAB:** the tab is named **WISDOM** (his ruling: "instead of Collective, say Wisdom"). Across its top, **Smart Tabs — one per chapter, each carrying the chapter's NAME**. Tapping a chapter's tab pulls up that chapter's **Smart Note** (the readable Smart Note version of the chapter), and **each chapter's Smart Note carries a direct link to that chapter's full page**. Two ways to enjoy the book inside: the full visual chapters, or tab-to-tab through the Smart Notes with the full chapter one tap away.

## THE WORLD TOUR — A CHAPTER ACCEPTANCE ITEM (Shawn, 2026-12-07, re-confirmed 2026-12-08 ~09:57 MST)

The story is a **world tour**: throughout it, Naya travels the real world
talking with all walks of life, all over the world — the teacher, the
grandmother, the child, the founder, the one who's lonely, the one who's
struggling. Real people in real places; the ladder told as our shared
human story, place to place, conversation to conversation. **Every
chapter set the pattern produces is accepted against this:** its six
scenes carry Naya among real people in real-world settings across the
climb. A chapter set that is fantasy-world-only FAILS the acceptance,
whatever else it scores.
