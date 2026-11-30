# SMART VAULT LAYER V1 — AI FORM (exact values, procedures, constraints)

**Status:** PROPOSED design · Resolve lane · 2026-11-30 · no build, no deploy, no production writes in this pass.
**Canonical placement:** `BRAIN/02-ARCHITECTURE/0004-SMART-VAULT-LAYER-V1.{human.md, ai.md, machine.json}`.
**Authority chain:** Master Directive (Finish the Backend, System 1) > SN-2548 / SN-2549 / SN-2615 (ratified design corpus, Shawn-approved 2026-11-09) > SN-4833 / SN-4906 (two-vaults doctrine) > this spec.
**Evidence anchors (live, 2026-11-30):** main tip `7dd46a43` · registry `.naya/memory/smart-notes/index.json` = 3,648 entries (ACTIVE 2,681 · RETIRED 927 · SUPERSEDED 40), manifest `2bc6776d…` · `hub_smart_notes` = 3,717 rows · served feed = 4,037 cards · `citizen_worlds` = 0 rows.

---

## 0. NON-GOALS / FORBIDDEN MOVES

- NO new database, NO new storage system, NO new app (SN-2549/SN-2615). The store is GitHub (files) + Supabase (rows) + Cloudflare (serve). The Vault is a namespace + record shape + gate on that store.
- NO surface may read vault tables directly. Surfaces read projections only (§4).
- NO writer may write a projection as its first write. First write is always the vault (§5).
- NO hard delete of any vault row by any application role, ever (§3).
- NO content inspection of mail/messages at any hop (directive privacy law).
- This spec does NOT retire or repoint Nitro's lane pipeline by itself; §5.4 states coordination requirements only.

## 1. IDENTITY AND KEYS

- **Citizen key = `alias`** (text). Same namespace as `citizen_worlds.alias` (live schema read 2026-11-11: `alias, name, answers, topics, settings`) and `hub_smart_notes.author` (live values: `shawn`). One alias joins world, vault, and projections. (Open question Q3 asks Nitro to confirm the signed-in Hub alias is this same namespace.)
- **Vault key = `vault_id`** (uuid). Exactly one vault per alias per kind.
- **Vault kinds:** `PERSONAL` (one per citizen) and `COLLECTIVE` (exactly one for Team Naya; §6). A citizen's Personal vault NEVER contains another citizen's items; the Collective vault contains team-filed items only.
- **Item key = `ib_id`** — the existing intelligent-block id (`IB-SMART-NOTE-…`, `IB-VAULT-…`). One shape for everything (SN-2549): notes, Naya Notes, Walkthrough answers, saved messages, files, saves, connections, calendar notes, per-page About/Skills copies are all items; kind is a field, not a table.

## 2. RECORD SHAPES (Supabase, project dahisasgpfvziswqvmvm — design only; migration is a later, gated step)

### 2.1 `citizen_vaults` — one row per vault (the box)
| column | type | rule |
|---|---|---|
| `vault_id` | uuid PK | |
| `alias` | text NOT NULL | owner key; for COLLECTIVE, the well-known team alias (Q1) |
| `kind` | text NOT NULL | `PERSONAL` \| `COLLECTIVE` |
| `display_name` | text | |
| `state` | text NOT NULL default `ACTIVE` | `ACTIVE` \| `DORMANT`; no DELETED state exists |
| `schema_version` | int NOT NULL default 1 | |
| `item_count` | int NOT NULL default 0 | denormalized; rebuildable from `vault_items`; never hand-edited |
| `last_write_at` | timestamptz | set by the write path only |
| `created_at` | timestamptz NOT NULL | |

Constraint: `UNIQUE (alias, kind)`.

### 2.2 `vault_items` — one row per thing (the MAP, SN-2548)
| column | type | rule |
|---|---|---|
| `item_id` | uuid PK | |
| `vault_id` | uuid FK → citizen_vaults | |
| `alias` | text NOT NULL | denormalized owner key (= vault's alias) |
| `ib_id` | text NOT NULL | one-shape block id; `UNIQUE (vault_id, ib_id)` |
| `kind` | text NOT NULL | `smart_note` \| `naya_note` \| `walkthrough_answer` \| `saved_message` \| `file` \| `save` \| `connection` \| `calendar_note` \| `page_copy` |
| `title` | text | |
| `nutshell` | text | nullable by kind |
| `body_ref` | jsonb NOT NULL | `{store: "github"\|"supabase"\|"external", path?, table?, key?, content_hash}` — `content_hash` = sha256 hex of the body bytes; the row is truth for *which* body is current, the body store is truth for the bytes; a mismatch is a defect, never a silent state |
| `visibility` | text NOT NULL default `PRIVATE` | `PRIVATE` \| `CIRCLE` \| `PUBLIC` — the ONLY input the projection builder and the gate read |
| `saved` | boolean NOT NULL default false | citizen saved/pinned/favorited/listed ⇒ kept-for-good class (§3.3) |
| `lifecycle_state` | text NOT NULL default `ACTIVE` | `ACTIVE` \| `DISTILLED` \| `RETIRED` \| `SUPERSEDED` (registry vocabulary, deliberate) |
| `source` | text NOT NULL | intake route: `publish-note` \| `vault-write` \| `walkthrough` \| `message-save` \| `sync-backfill` \| … |
| `provenance` | jsonb NOT NULL default `{}` | `{author_alias, origin_surface, filed_by, distills?: [ib_id…], original_ref?}` — message-saves carry the original verbatim in the body, `original_ref` points at it |
| `organized` | jsonb | Organizer output ONLY (feed, page, category/tab, list ids, placed_at); intake never writes this; the Organizer never writes anything else |
| `created_at` / `updated_at` | timestamptz NOT NULL | (note: `hub_smart_notes` has no `updated_at`; the vault layer does — recorded asymmetry, deliberate) |

### 2.3 `vault_events` — append-only ledger
`event_id uuid PK · vault_id · item_id (nullable) · event_kind (WRITE|SAVE|UNSAVE|VISIBILITY|ORGANIZE|LIFECYCLE|PROJECTION|DELETE_BY_DIRECTOR) · actor_alias · before_hash · after_hash · detail jsonb · at timestamptz`. Every mutation of §2.1/§2.2 writes exactly one event in the same transaction. DELETE_BY_DIRECTOR is the only deletion-shaped event and is executable only by the director break-glass role (§3.1).

### 2.4 `vault_projection_outbox` — transactional outbox
`event_id uuid PK · item_id · vault_id · enqueued_at · consumed_at (nullable)`. Written in the same transaction as the item write (§5). The projection builder consumes in `enqueued_at` order; consumption is idempotent on `(item_id, content_hash)`.

### 2.5 STORE layer (files)
- Collective vault bodies: the existing BRAIN pages + `.naya/capture/` records — unchanged paths; `body_ref.path` = the canonical BRAIN path, `content_hash` = registry `page_hash` at migration.
- Personal vault bodies, first slice: GitHub paths `VAULTS/<alias>/items/<ib_id>.md` (files) with the row in §2.2 as MAP. (Q5: the at-scale body store is Shawn's call; the row shape does not change either way.)
- BRAIN layer (SN-2548): the distilled essence — for the Collective vault, the registry's essence/master notes; per citizen, their distilled notes + Daily Intelligence Reports (SN-2535) — all are themselves items (kind `smart_note`, provenance.distills set), never a separate store.

## 3. KEPT-FOR-GOOD — STRUCTURAL ENFORCEMENT (not policy)

1. **No DELETE grant.** Application roles receive SELECT/INSERT on `vault_items`/`vault_events`/`citizen_vaults` and UPDATE on named mutable columns only (`organized`, `visibility`, `saved`, `lifecycle_state`, `display_name`). DELETE is granted to no application role; the only DELETE path is the Supabase dashboard owner role — Shawn's hand (directive: deletion is Shawn's hand, every time).
2. **Append-only ledger.** `vault_events` has no UPDATE/DELETE grants for any role including the write path; a lifecycle change without its event is impossible inside the write contract (single transaction, §5.2).
3. **Saved lock.** A database trigger refuses any transition of `lifecycle_state` away from `ACTIVE` when `saved = true` (raises; the refusal is the enforcement of "a saved note is never distilled away"). Distillation never transitions originals at all in the normal flow: it writes NEW essence items with `provenance.distills = [original ib_ids]`; originals move only on Shawn's go-ahead, recorded as LIFECYCLE events.
4. **Body immutability by hash.** Git bodies are versioned by git history; a body change is a new commit and a `content_hash` change with a WRITE event naming before/after hashes. Silent body replacement is detectable by any reader comparing hash to bytes.
5. **Projections are disposable.** Deleting or corrupting a projection row loses nothing: rebuild from vault (§4.3). This asymmetry — vault undeletable, projections rebuildable — is the structural form of "saved = kept for good."

## 4. PRIVACY AND THE PUBLIC PROJECTION

### 4.1 Who may read a vault (the gate, SN-2548's four laws as code)
Gate functions `may_read(item, who)` / `may_share(item, who)` sit between every reader and every item; checked on every call; default answer is NO.
- `who = the citizen` (their alias session): read own vault, all items.
- `who = the citizen's own Naya`: a per-citizen, per-Naya, revocable key (SN-2549's plug); reads MAP + BRAIN layers; a raw body read is a separate checked call (SN-2548: the box checks permission first). ORGANIZE ONLY: the Naya's write surface is `organized` + intake writes on the citizen's behalf; she cannot change `visibility` upward — only the citizen publishes.
- `who = any other citizen or Naya`: NO vault access. Zero rows. Not a filtered view — no path exists.
- Laws as checks, evaluated in order: ORGANIZE ONLY · PRIVATE BY DEFAULT · RETRIEVE FOR THE OWNER · SHARE BY SMART NOTE ONLY (an item leaves a vault only as a Smart Note / intelligent block the citizen chose to make public).

### 4.2 The projection (the only served shape)
- `hub_smart_notes` BECOMES the projection table (it already carries the card shape: `id, ib_id, title, nutshell, human_note, child_note, grandma_note, naya_note, machine_note, what_it_means, whats_in_it_for_you, how_it_applies, source, author, github_path, created_at` — live-verified 2026-11-30). No new served table; no duplicate mechanism.
- Projection rows are built ONLY from items with `visibility = PUBLIC` (citizen's own surfaces may additionally project `CIRCLE`/`PRIVATE` items into the citizen's authenticated views — never into the shared feed file).
- Each projection row records its source: `ib_id` + a `vault_item` reference + the item's `content_hash` it was built from (add columns at migration; additive only).
- The vault tables are never exposed to anon PostgREST reads. The Hub reads: the feed file + the projection table (its existing pattern). Smart Match reads ONLY the projection-derived public vector (declared topics/goals/offers/needs/wants the citizen marked public), through the gated serving path landed in step 5 (`tools/welcome-engine/gated_match.py` — gate first, reasons on every match). Match never receives a vault credential.
- Mail/messages: no hop inspects content. A `saved_message` item's body is the verbatim original, `visibility = PRIVATE`, readable by owner + own Naya only.

### 4.3 Rebuild rule
Any projection (row, feed file, search array) must be reproducible from the vault alone, byte-comparable by `(ib_id, content_hash)`. A projection that cannot be rebuilt from the vault is by definition foreign output — the current served feed's state (4,037 cards from a non-registry base) is exactly that defect, named in the hunt record.

## 5. THE ONE FLOW WRITE PATH (hop by hop, with owners)

Freshness contract: **vault commit → projection row ≤ seconds; feed/search reflect the item in the same motion (§5.5). A note is searchable exactly when its projection exists — and its projection exists because its vault write committed.**

| # | Hop | Owner | Contract |
|---|---|---|---|
| 1 | Intake surfaces ("smart note this", plus-button Create, message-save, Walkthrough completion) call ONE vault-write endpoint with the one item shape | Nitro lane wires surfaces; Resolve lane owns the endpoint contract | No surface writes any table directly. Today's counter-example: Walkthrough saves write `source='vault-citizen-save'` rows straight into `hub_smart_notes` (live-verified 2026-11-30, author `shawn`) — that path is replaced by hop 2 (Q6) |
| 2 | Vault write: INSERT item (§2.2) + event (§2.3) + outbox row (§2.4), one transaction; body bytes to the STORE (§2.5) first, hash in the row | Resolve lane | Returns `item_id` + `content_hash`. This commit is the moment the thing exists. Target < 1 s |
| 3 | Organizer consumes the item: LOOK → TAG → FILE → LINK (SN-2548), writes `organized` (feed, page, tab, lists) + ORGANIZE event | Resolve lane (Organizer is Resolve's, directive System 2) | Placement is computed from the item, stored on the item — not recomputed per-read per-device as today |
| 4 | Projection builder consumes the outbox: upserts the `hub_smart_notes` projection row iff `visibility` allows; stamps it with the item's `content_hash` | Resolve lane | Idempotent on `(ib_id, content_hash)`; a stale projection is one whose stamp ≠ the item's current hash |
| 5 | Feed + search refresh in the same motion: the feed builder's base is the governed vault-derived bake; the Hub's newest-items read merges projection rows over the baked file (generalizing the reader's direct-lookup pattern) so a seconds-old item renders before the next file bake | Nitro lane pipeline (coordination, §5.4); Resolve lane supplies the bake | Cold search finds the item < 1 s because search reads the same merged array the feed renders |
| 6 | Match (gated path, step 5) sees the item's public projection only | Resolve lane (built) / Shawn's switch-on ruling (pending) | Unchanged from the landed contract |

### 5.4 Coordination requirements on Nitro's lane pipeline (stated, not unilaterally executed)
Per the hunt verdicts (2026-11-30): (i) `sync-smart-notes.py` (file-scan → `hub_smart_notes`) retires as a writer, or is repointed to write COLLECTIVE `vault_items` via hop 2 — a file-scan writer cannot distinguish a governed filing from a band filing; (ii) `build_feed_live.py` adopts the vault-derived bake as its base (its shrinkage guard's "last-good" becomes the governed bake), or the repo deploy becomes the only feed path; (iii) the local Hub re-bake/deploy adopts main's `HUB/app/` as its source or retires in favor of the repo deploy. Each is Nitro's lane to execute; retiring their automation is Shawn's word. Resolve's side (hops 2–4, the bake) is buildable without them; the One Flow *proof* (§7) needs (ii) or the hop-5 merge live.

## 6. MIGRATION — THE EXISTING CORPUS

1. **The registry IS the Collective vault's MAP in embryo.** Mapping (registry entry → `vault_items` row, vault = COLLECTIVE): `intelligent_block_id → ib_id` · `smart_note_id` → provenance · `title → title` · `lifecycle_state → lifecycle_state` (same vocabulary) · `scope`/`publication_scope` → `visibility` mapping (PUBLIC_DERIVED_VIEW… → PUBLIC; PRIVATE → PRIVATE; mapping table frozen at migration build, not here) · `canonical_brain_path → body_ref.path` · `page_hash → body_ref.content_hash` · `capture_file` → provenance · `published_via`/door fields → `source` + provenance. 3,648 rows, hash-checked against the registry manifest `2bc6776d…` before and after.
2. **`hub_smart_notes` (3,717 rows) becomes projection-only.** Rows whose ib_id matches a vault item become stamped projections of it. Rows with `source='vault-citizen-save'` are NOT projections — they are personal items misfiled into the projection table; they re-home to the owning alias's PERSONAL vault as `walkthrough_answer` items (author alias is on the row). Rows matching nothing are named in a residue list at migration — never silently dropped (the 219 band SN cards the feed builder added are projections of pages that cure 35 has since registered, so they resolve to items; the 1,313 NN cards are Q2).
3. **`citizen_worlds` stays the birth/world record** (alias, name, answers, topics, settings; page-birth wiring `HUB/app/js/naya-page-birth.js` already writes it). The vault does not absorb it and it does not absorb the vault: world = who the citizen is and what pages were born; vault = what the citizen keeps. Joined by alias only. NO duplicate mechanism.
4. **Team-filed notes live in the COLLECTIVE vault**, `provenance.author_alias` = the filing seat (SN-4906: the collective vault is the team's book; SN-4833: the two vaults never mix). A seat's own personal vault, if any, is a separate PERSONAL vault under her alias.
5. **Nothing is deleted in migration.** Registry file, captures, BRAIN pages, and all 3,717 rows survive; migration adds rows and stamps, and any later retirement is Shawn's hand (§3.1).

## 7. BUILD PLAN — SMALLEST FIRST SLICE (makes step 6 provable: Shawn's own page)

Order follows SN-2549 (shape → gate → organize function → key → bridge extension). Gates marked: **[AUTH]** fresh execution authorization (scratch-copy/run class) · **[NITRO]** Nitro's lane · **[TAP]** Shawn's hand.

1. **Shape** — this spec, landed on main. Resolve. No gate. *(this pass)*
2. **Tables** — migration authoring `citizen_vaults`, `vault_items`, `vault_events`, `vault_projection_outbox` + RLS (no DELETE grants) + saved-lock trigger + gate functions `may_read`/`may_share`. Resolve authors; tested in scratch **[AUTH]**; **production apply [TAP]** (production DB change).
3. **Collective backfill** — create the COLLECTIVE vault row; map the 3,648 registry entries per §6.1; verify manifest hash parity. Resolve; scratch rehearsal **[AUTH]**; production run **[TAP]**.
4. **Write endpoint** — the one vault-write path (hop 2) + outbox; gate enforced inside it. Resolve builds **[AUTH for test runs]**; Nitro reviews the surface contract **[NITRO]**.
5. **Shawn slice** — Shawn's PERSONAL vault row + his `citizen_worlds` birth via the existing page-birth wiring (store injection is Nitro's production gate) **[NITRO]**; re-home his `vault-citizen-save` rows per §6.2 **[TAP, with step 3's run]**.
6. **Projection + feed** — builder (hop 4) live for Shawn's items; governed bake adopted per §5.4(ii) **[NITRO + Shawn's word on lane automation]**.
7. **Proof (step 6)** — on Shawn's Personal page, phone first: "smart note this" → vault row (hash shown) → Organizer placement on the item → projection row → feed card, timed end to end in seconds; then re-prove the page displays exactly the vault's contents. Resolve proves; Nitro's surfaces.

## 8. OPEN QUESTIONS (named; NOT decided by this spec)

- **Q1 — Shawn:** the COLLECTIVE vault's well-known alias and deletion-key holder (Team Naya as an entity? Shawn personally?).
- **Q2 — Shawn:** the Naya Notes corpus (1,316 files → 1,313 feed cards; zero registry entries, zero `hub_smart_notes` rows) — items of the Collective vault (kind `naya_note`), or a separate shelf outside the vault system?
- **Q3 — Nitro:** is the Hub's signed-in alias the same namespace as `citizen_worlds.alias` / `hub_smart_notes.author`? The vault key depends on the answer.
- **Q4 — Nitro:** hop-5 freshness mechanism — per-write feed-file rebuild, or projection-table merge at read for newest items? The Hub reader's capabilities decide; the contract (§5) holds either way.
- **Q5 — Shawn:** personal-vault body store at citizen scale — GitHub path-per-citizen (first slice) vs Supabase-held bodies with GitHub reserved for the Collective vault. Row shape is identical either way; the threshold is his call.
- **Q6 — Nitro:** Walkthrough answers — re-home the existing `vault-citizen-save` rows at migration (§6.2) and route future Walkthrough saves through hop 2 — confirm the Walk surface can call the endpoint at completion.

## 9. ACCEPTANCE (how a later seat verifies a build against this spec)

- One alias → exactly one PERSONAL vault; one COLLECTIVE vault total. (§1)
- A write through any intake surface produces item + event + outbox in one transaction, or none. (§5.2)
- A `saved=true` item's lifecycle transition attempt fails with the trigger's refusal. (§3.3)
- An application-role DELETE against any vault table fails on grants. (§3.1)
- A second citizen's key reads zero rows of the first citizen's vault, including via the projection of a PRIVATE item. (§4)
- Every projection row's `(ib_id, content_hash)` matches a vault item; a full projection rebuild from the vault alone reproduces the served feed's card set. (§4.3)
- The One Flow timing proof (§7.7) passes on a phone-width view, twice consecutively.
