# PI Six-Test Audit — `project_intel_items` — 2026-11-30

**Scope: the Keeper's table `project_intel_items` ONLY** (Supabase project `dahisasgpfvziswqvmvm`).
`work_items` was not read and none of its figures are blended in. Read-only pass: no table
writes, no board post, no repo landing. The deliverable is the decision-ready verdict list
(`verdicts.csv` / `verdicts.json` beside this record) for Nitro's write door.

## Method

- Census and hashes use **Method A**, recovered verbatim from the 2026-11-24 reconciliation
  (`top-ten-20261124/pi-reconcile/record.md`): paged reads `order=id.asc&limit=12` via sb-api;
  open = state ∈ {queued, in-motion, needs-his-hands};
  `open_idhash = sha256("|".join(sorted(open ids)))` hex, first 12 chars.
- **Two independent census passes**, 2026-11-30T17:47:25Z and 17:48:00Z, returned identical
  (id, state) sets and identical figures. Every headline number below rests on both.
- Judgment read: all 222 open rows with title, detail, evidence_url, owner_seat, next_action,
  blocker, maker_seat, last_actor_seat, note_refs, updated_at, state_changed_at. Details were
  fetched 2-per-page with a hard truncation guard and single-row fallback — **all 222 details
  read in full; zero rows blocked** by the sb-api ~4,000-char stdout cap. The judgment read's
  id set equals the census open set exactly.

## Census (both passes agree)

| Figure | 2026-11-24 (settled) | 2026-11-28 (anchor) | **2026-11-30 (this audit)** |
|---|---|---|---|
| Total rows | 401 | 431 | **433** |
| queued | 123 | — | 123 |
| summary | 159 | — | 159 |
| in-motion | 64 | — | **94** |
| done-proven | 50 | — | **52** |
| needs-his-hands | 5 | — | 5 |
| **Open (Method A)** | **192** | — | **222** |
| open_idhash | e0d8632c59f7 | — | **fcc7899c883f** |
| stale-7d (state_changed_at only) | 96 | — | 96 |

### Where the growth came from (proven by id-level diff against the Nov 24 reading)

- **Zero movement in the old set:** not one state transition, and today's 192 judged-key open
  rows are *exactly* the Nov 24 open ids. The frozen set is still frozen.
- **+30 rows, written 2026-11-25 → 11-27** (updated_at 2026-11-25T02:52Z – 11-27T05:41Z,
  created_at null): all `citizen:*`, all in-motion. This is the entire 401 → 431 growth the
  Nov 28 anchor recorded.
- **+2 rows today, 2026-11-30**: `smart-vault-fix2` (done-proven, 17:04Z) and
  `smart-vault-fix3` (done-proven, 17:19Z) — another lane is writing this table today.
- **Hot-table note for the write door:** all 159 `summary` rows were deleted and re-inserted
  today at **2026-11-30T17:19:01Z** (new ids, created_at null, item_keys unchanged — the same
  timestamp as `smart-vault-fix3`). Summary rows sit outside the open set, so the audit is
  unaffected; the actor is not identifiable from the fields read and was not investigated
  (outside scope).

## The packeted 175 — not re-judged

The judged key set was re-extracted from the primary source (`hidden_files/pi-fill-state.json`,
`currency_slices`: 18 slices, 175 rows, 175 unique keys, CLOSE dispositions summing to 175)
and cross-checked against board packet **7135645117** — exact agreement. All 175 keys are
still open. One primary row per key (lowest id) is marked **EXECUTE-PENDING**; dispositions
stand as judged 2026-11-11/12.

## What the audit judged (the other 47 rows)

**17 duplicate rows on judged keys.** 17 judged keys carry 2 open rows each; in every pair,
title, detail, and state are byte-identical (verified this pass). The second copy fails
SINGULAR → **MERGE-INTO** its primary row (which is EXECUTE-PENDING, so the pair leaves the
open set together; if the door closes by item_key, both copies close in the same write).

**30 `citizen:*` rows — citizen onboarding / eye-walk TEST records, not work items.** Written
into this table Nov 25–27. Every row's detail is a form answer (Q1/Q2/Q4 answers, daily
learning entries, one-word "Kind" values, Goal/Mission/Vision = "NAYANET"). On their own
fields, all 30 fail four of the six tests: **LIVE WORK** (a stored answer; nothing being done,
next, or blocked), **DECISION-USEFUL** (next_action empty), **OWNED** (owner_seat, maker_seat,
last_actor_seat all null; no seat named in title or detail), **EVIDENCED** (evidence_url null,
note_refs empty). Clusters: `citizen:kind` ×18, `citizen:q04` ×3 (two byte-identical),
`citizen:daily-2026-11-27` ×2 (byte-identical), `citizen:q01` ×2 (a key *collision* — two
different questions sharing one key; both close independently), plus 5 singletons. Cluster
copies → **MERGE-INTO** the latest-updated submission; each cluster survivor and singleton →
**CLOSE**. These records belong in the citizen-data store, not in Project Intelligence.

**KEEP: 0. RE-VERIFY: 0.** Every non-packeted row is decidable from its own fields — each is
either a byte-identical duplicate or a non-work test record. Nothing in the open set passes
all six tests, and nothing needs outside evidence to settle.

## Verdict counts and the after-math

| Verdict | Rows |
|---|---|
| EXECUTE-PENDING (packeted 175, one per judged key) | 175 |
| MERGE-INTO (17 judged-key duplicates + 20 citizen cluster copies) | 37 |
| CLOSE (3 citizen cluster survivors + 5 citizen singletons + 2 q01 collision rows) | 10 |
| KEEP | 0 |
| RE-VERIFY | 0 |
| **Total = open set** | **222** |

- Open **222 → 0** if this list executes in full (packet closes + merges + closes).
- If only the previously sent packet (7135645117) executes: 222 → **47** (the 17 duplicate
  rows + the 30 citizen rows). The packet's expected end state of 17 is superseded — 30 rows
  landed in the table after it was sent. This list is the supplement that closes the rest.
- Surviving open set after full execution: **empty**; its Method A idhash (sha256 of the
  empty "|"-join, first 12) = **e3b0c44298fc**.

## Limits, named plainly

- `created_at` is null on all 32 post-Nov-24 rows (and on 117 open rows generally); dating
  for those rows rests on `updated_at`, which is what the growth account above uses.
- No BLOCKED items in the open set: every field needed for judgment was readable via sb-api.
- The audit judges rows as PI rows. Whether the citizen test records should be preserved in
  their proper store before closing is the write door's / owning lane's call — the verdicts
  say only that they do not belong in `project_intel_items`' open set.

## Files (this directory)

- `verdicts.csv` / `verdicts.json` — one row per open item: id, item_key, state, title,
  verdict, merge_into (survivor id where applicable), reason, evidence pointer.
- `work/` — census script + both census passes, the judged-175 key extraction, the full
  open-set reads (main fields + details), and the Nov 24 diff.
