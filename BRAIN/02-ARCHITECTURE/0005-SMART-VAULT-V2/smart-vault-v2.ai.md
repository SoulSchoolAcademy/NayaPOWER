# Smart Vault V2 — Technical Specification (AI tongue)

**Status:** DESIGN — 2026-12-19. Not applied, not filed in the repo. Production application is the Human Director's tap, after V1, after the first independent test passes in isolation.
**Companion files:** `smart-vault-v2.human.md` (plain words) · `vault-grants-v2.migration.sql` (the draft migration) · `first-independent-test.md` (the runnable test plan).
**Base:** V1 — `supabase/migrations/20261130120000_smart_vault_layer_v1.sql` in `SoulSchoolAcademy/NayaPOWER` (read at live main ref `20674da9`, 2026-12-19). V1 is UNAPPLIED in production (verified by probe 2026-12-19: all five tables and both gate functions absent; ledger `PRODUCTION-MIGRATION-LEDGER-V1.json` records `PENDING_REVIEW_NOT_PRODUCTION_APPLIED`).
**Governing law:** Shawn's two-vault law, 2026-12-19 (see §0).

---

## 0. The law this design implements

1. **Part 1 — mail and conversations:** held, then deleted after a period; **never read**. No permission exists that changes that. Sealed *by construction* — no read path exists — not by policy.
2. **Part 2 — citizen content** (notes, images, projects, files): not read by default. Read **only** by the citizen's permission, per ask: **per-item, per-task, expiring** grants.
3. **Every use leaves a receipt** the citizen can see: what was read, when, at whose ask — with **actual use shown separately from what was allowed**.
4. **One-tap revoke**, effective immediately.
5. **Sharing out** of the Node is a **separate, previewed, owner-confirmed** decision — never a side effect of a read grant.
6. **Organizing ≠ reading.** Sorting and organizing operate on metadata and citizen labels; they never require opening substance.

## 1. What V1 got wrong (verified from V1's SQL, not from summaries)

V1's gate, `may_read(p_item_id, p_who, p_naya_key)`, returns true when a row in `vault_access_keys` matches `(citizen_alias = item.alias, naya_alias = p_who, revoked_at is null, key_hash = sha256(key))`. Consequences:

- A live key authorizes reading **any** item in that citizen's vault. There is no item list.
- There is **no expiry** on the key's authority (only `created_at` / `revoked_at`).
- There is **no task binding** — the signature has no task parameter.
- There is **no grant object** at all — nothing a citizen approves, nothing to revoke per-ask.
- There are **no receipts** — `may_read` is `STABLE` and writes nothing; `vault_events.event_kind` has no ACCESS or GRANT kind.
- The key path covers **every** `vault_items.kind`, including `saved_message` — a conversation-shaped kind sitting inside the readable vault, contradicting Part 1 of the law.

V2 keeps V1's bones (§8) and replaces the gate.

## 2. Core design move: keys authenticate, grants authorize

- `vault_access_keys` (V1, unchanged) becomes an **identity credential store only**. Presenting a valid key proves *who is asking*. It authorizes nothing, anywhere. Every function that checks a key does so as step 1 of a longer check whose deciding step is always a grant.
- Authority lives exclusively in `vault_grants` + `vault_grant_items`, created per ask, approved by the citizen, bounded in four dimensions: **items × grantee × task × time**.

## 3. Data model (new in V2; all in `vault-grants-v2.migration.sql`)

### 3.1 `public.vault_grants`
| column | type | notes |
|---|---|---|
| `grant_id` | uuid PK | |
| `vault_id` | uuid FK → `citizen_vaults` | the owner's PERSONAL vault — enforced, not just labelled: `vault_request_read` refuses any ask whose items sit in a non-PERSONAL vault, the grant-item guard trigger refuses such rows at the data layer, and the gate denies collective items outright (§5, §10.5) |
| `owner_alias` | text | the citizen |
| `grantee_alias` | text | the Naya asking |
| `purpose` | text | the ask, in words the citizen reads ("Plan my next episode") |
| `task_ref` | text | the task identifier the grant is bound to; the gate requires an exact match on every read |
| `mode` | text ∈ `ONCE`,`TASK` | ONCE: each listed item readable exactly once. TASK: listed items readable until close/expiry |
| `max_reads_per_item` | int, nullable | 1 for ONCE; null for TASK (bounded by expiry/close instead) |
| `status` | text ∈ `PENDING`,`ACTIVE`,`DECLINED`,`REVOKED`,`CLOSED` | EXPIRED is **computed** (`expires_at <= now()`), never stored |
| `created_at`, `approved_at`, `expires_at`, `revoked_at`, `closed_at`, `close_reason` | timestamptz / text | full lifecycle on the row |

Shape CHECK: a non-PENDING, non-DECLINED grant must carry `approved_at` and `expires_at`. **Expiry is mandatory** — there is no code path that creates an ACTIVE grant without `expires_at`.

### 3.2 `public.vault_grant_items`
`(grant_id FK, item_id FK, item_version text)`, PK `(grant_id, item_id)`.
- `item_version` pins the item's **version = `body_ref ->> 'content_hash'`** (V1 has no integer version column; the content hash is the version — V1 requires it present on every item). Pinned at request, **re-pinned at approval** (consent attaches to what exists at the moment of consent; the approval surface must display current titles — §6).
- A **BEFORE INSERT/UPDATE trigger refuses any row naming a sealed-kind item, or any item in a COLLECTIVE vault** (§5, §10.5). The refusal lives in the data layer, not in callers.
- **Guarded assumption (named, cross-check A-11): the pin binds the recorded hash, not the substance itself.** `vault_items` holds no body — substance lives wherever `body_ref` points, and nothing at the database layer ties the pointed-to content to the hash. A write path that changes an item's substance *without* recomputing `content_hash` in the same write would sail through the gate under stale consent, undetectably. This design does not pretend otherwise. The control is a write-path rule, binding on every builder: **any path that writes an item's substance must write the recomputed `content_hash` over that substance in the same write** — a stored hash that does not match its substance is a defect, never a silent state (V1's own posture, NAMED CHOICE 7 there). The same seam applies to `title`, a plain column outside the hash: titles shown at approval can change post-approval without tripping `VERSION_MOVED`, and the control for that is §6.2 — the approval surface renders the items as they are at the moment of consent.

### 3.3 `public.vault_reads` — the receipts ledger
`(read_id, vault_id FK, item_id (FK-free), grant_id FK nullable, actor_alias, task_ref, decision ∈ ALLOWED|DENIED, deny_reason (fixed vocabulary, null iff ALLOWED), item_version (the hash actually read, on ALLOWED), at)`.
- Written **only** by the gate functions (SECURITY DEFINER). No client role holds INSERT/UPDATE/DELETE; an append-only guard trigger refuses UPDATE/DELETE for **every** caller (V1's `vault_events` pattern).
- Deny vocabulary: `BAD_KEY · SEALED_KIND · NO_LIVE_GRANT · TASK_MISMATCH · ITEM_NOT_IN_GRANT · VERSION_MOVED · EXPIRED · REVOKED · CLOSED · READ_LIMIT · LEGACY_NO_TASK · OWNER_CLAIM_UNPROVEN · COLLECTIVE_NO_CONSENT`.
- **DENIED rows record a CLAIMED actor, not a proven identity.** `actor_alias` on a denial is the alias the caller *presented* (`p_who` as typed). A failed key check cannot prove who knocked — anyone holding gate EXECUTE can mint a `DENIED/BAD_KEY` row naming someone else's alias. Citizens must be told, on the receipt surface itself (§6.3): a denial row names who the caller claimed to be, not a proven identity. `actor_alias` on an **ALLOWED** row is different in kind: it is key-proven — the caller presented that citizen–Naya pair's live key.
- **The receipt** (citizen's view) is two sets, always shown separately: **allowed** = `vault_grant_items` for the grant; **actually read** = `vault_reads where grant_id = … and decision = 'ALLOWED'`. Plus the DENIED rows for the vault (attempts).

### 3.4 `vault_events` widened
V1's `vault_events_kind` CHECK gains `'GRANT'`. Every lifecycle transition (REQUESTED / APPROVED / DECLINED / REVOKED / CLOSED) writes a GRANT event with the grant id, task, and transition in `detail`. One honesty note (cross-check A-7): V1 grants `authenticated` a self-scoped INSERT on `vault_events`, so a citizen-session holder can insert fabricated GRANT event rows. **`vault_events` is a narrative log, not evidence.** The evidence of record is `vault_reads` (§3.3), which has no client write path at all; where the two disagree, `vault_reads` governs.

## 4. The grant lifecycle

```
            vault_request_read(items[], who, key, task_ref, purpose, mode)
            ── key = identity proof; sealed kinds refused; one owner only
            ▼
        ┌─────────┐   vault_decline_grant (owner session)   ┌──────────┐
        │ PENDING │ ───────────────────────────────────────▶ │ DECLINED │ (terminal)
        └─────────┘                                          └──────────┘
            │ vault_approve_grant (owner session; re-pins versions;
            │   sets expires_at = now() + ttl; ttl ≤ 1h ONCE / 24h TASK)
            ▼
        ┌─────────┐   vault_revoke_grant (owner, any time)  ┌──────────┐
        │ ACTIVE  │ ───────────────────────────────────────▶ │ REVOKED  │
        │         │   vault_close_grant (owner or grantee)  ┌──────────┐
        │         │ ───────────────────────────────────────▶ │  CLOSED  │
        │         │   clock: expires_at passes (computed)   │ EXPIRED  │ (computed state)
        └─────────┘                                          └──────────┘
            │ may_read_v2 per read: live-state check + ledger write
            ▼
        reads happen ONLY inside ACTIVE ∧ unexpired ∧ item ∈ grant
        ∧ version pin = current hash ∧ read-limit unspent
```

Rules:
- **Request** (`vault_request_read(uuid[], text, text, text, text, text) → uuid`): authenticates the grantee's key against `vault_access_keys` for that citizen; refuses sealed kinds, mixed-owner or mixed-vault item sets, unknown items, owner-as-grantee, and **any item in a non-PERSONAL vault** (§10.5). **There is no reuse of a pending ask** (cross-check A-9): an earlier draft reused an identical PENDING ask matched on (owner, grantee, task) and extended its item list — without matching purpose or mode, so a second ask under the same task silently merged its items into the first ask's consent. That broke the one-ask-one-grant correspondence the receipt depends on. Now every ask creates a new grant; a duplicate PENDING ask is a smaller evil than a merged one. Returns null on any refusal (fail-closed, no partial grant).
- **Approve** (`vault_approve_grant(uuid, int) → boolean`): caller must be the owner in their own session (`vault_session_alias() = owner_alias`). Re-pins versions, sets the clock. TTL bounds: 60s minimum; cap 3600s (ONCE) / 86400s (TASK).
- **Decline** (`vault_decline_grant(uuid)`): owner session; terminal.
- **Revoke** (`vault_revoke_grant(uuid)`): owner session; effective on the **very next gate call** — the gate reads live grant state on every call; nothing is cached anywhere in the design.
- **Close** (`vault_close_grant(uuid)`): owner or grantee ends the task. After close, replays of the once-valid ask deny `CLOSED`.
- **Expire**: no job, no status write. The gate compares `expires_at > now()` on every call.
- **Concurrency** (cross-check A-2/A-3): all four lifecycle functions take the grant row `FOR UPDATE` and predicate their UPDATE on the expected current status, checking the affected row count — concurrent transitions (approve vs decline, approve vs revoke) resolve to exactly one winner, and a DECLINED grant can never end ACTIVE. The gate takes the matched grant row `FOR UPDATE` for the duration of the call, which makes the ONCE count-and-insert atomic and prevents an ALLOWED row landing behind a completed revocation. A row lock rather than a uniqueness constraint on `vault_reads`, because the ledger is evidence: the losing call must be recorded as a `READ_LIMIT` denial, not die as an exception with no row.

## 5. The gate: `may_read_v2(uuid, text, text, text) → boolean`

VOLATILE (it writes the ledger — V1's `may_read` was STABLE and could not), SECURITY DEFINER, default deny. Decision order:

1. Null/blank inputs → false. Item not found → false (no vault to attribute a ledger row to).
2. Owner path — **session-bound** (cross-check A-1): `p_who = item.alias` **and** `vault_session_alias() = p_who` → **true** (owner self-read; not a permission event; not ledgered). `p_who` is a parameter and proves nothing by itself: an owner *claim* from any other session — or from no session (`vault_session_alias()` is fail-closed NULL, and NULL matches no alias) — is an impersonation attempt → ledger `DENIED/OWNER_CLAIM_UNPROVEN`, false. The same binding applies in the `may_read` stub below.
3. Key check: no live key row for (item owner, `p_who`) with matching hash → ledger `DENIED/BAD_KEY`, false.
4. `vault_kind_is_sealed(item.kind)` → ledger `DENIED/SEALED_KIND`, false. (Second wall: S5b's trigger already makes a grant over a sealed item un-creatable.)
5. Item sits in a **COLLECTIVE** vault → ledger `DENIED/COLLECTIVE_NO_CONSENT`, false. No grant can exist over a collective item (request and trigger both refuse), so there is nothing to consult; the machinery fails closed until the Director rules on collective consent (§10.5).
6. Live grant lookup: `status = ACTIVE ∧ expires_at > now() ∧ grantee = p_who ∧ task_ref = p_task_ref ∧ item ∈ grant_items ∧ grant_items.item_version = item's current content_hash`. The matched grant row is taken **`FOR UPDATE`** and held to the end of the call (§4, Concurrency). Found:
   - ONCE limit: count prior ALLOWED reads for (grant, item) ≥ `max_reads_per_item` → ledger `DENIED/READ_LIMIT`, false.
   - Else ledger `ALLOWED` with the version read → **true**.
7. Not found → the deny-reason ladder, first match wins, ledger `DENIED/<reason>`, false. **The ladder's first law: the receipt names the state of the permission the caller actually presented under.** The ladder therefore resolves in two scopes. *Scope 1 — grants matching the exact (item, grantee, presented task):* `REVOKED` → `CLOSED` → `VERSION_MOVED` (ACTIVE grant, pin ≠ current hash — expiry deliberately untested) → `EXPIRED` (ACTIVE grant, past expiry, pin intact). *Scope 2 — only when no grant matches the presented task for this item:* `TASK_MISMATCH` (a **live** grant covers this item under a different task) → `ITEM_NOT_IN_GRANT` (a live grant exists for the presented task; this item is not in it) → `NO_LIVE_GRANT`.

**"Live" — one definition, stated here, used by every explanatory branch of this ladder:** a grant is live iff `status = ACTIVE ∧ expires_at > now() ∧ (mode = TASK ∨ its read limit is unspent)`. The read-limit test is judged against the item the branch is about: for a grant covering the item (`TASK_MISMATCH`), that item's own reads against the grant's `max_reads_per_item`; for a grant that does not cover the item (`ITEM_NOT_IN_GRANT`), the grant as a whole — live only if at least one covered item still has reads remaining. A spent ONCE grant is status-alive but power-dead: it confers nothing, so — by the ladder's first law, the same law that makes DECLINED and PENDING grants invisible below — it explains nothing. (Amended 2026-12-19 after isolated run 2 stopped at T-19: two spent ONCE grants under other tasks, ACTIVE and unexpired, manufactured a `TASK_MISMATCH` where the honest sentence was `NO_LIVE_GRANT`.) **Scope of the definition:** it governs step 7's explanatory branches only. Step 6's grant match is *not* narrowed by it — a spent ONCE grant is still found at step 6 and denied `READ_LIMIT` there; narrowing step 6 would make `READ_LIMIT` unreachable and misname T-18's second read `NO_LIVE_GRANT`.

**Why this precedence — the both-true rules.** Where two causes are genuinely true at once, the ladder's choice is specified, not accidental:
- *A person's act outranks the clock and the item.* `REVOKED` and `CLOSED` are deliberate acts, recorded at a moment. `EXPIRED` is the passive passage of time; `VERSION_MOVED` is a fact about the item. A grant the citizen revoked that has also since passed its expiry is reported `REVOKED`: revocation is the moment the permission died and the act the citizen themself took — the headline they need on their receipt.
- *`VERSION_MOVED` outranks `EXPIRED`.* A moved pin means the caller is asking for content the citizen never approved — a failure true at every instant of the grant's life, independent of its clock, and the one piece of *news* on the receipt (your note changed). Expiry is routine, was set by the citizen's own TTL choice, and carries no news. (This resolves cross-check A-13's second instance: the old ladder's `EXPIRED` branch never tested the pin, so a version-moved *and* expired grant reported `EXPIRED` and the version signal was swallowed.)
- *The presented grant outranks every other grant.* An expired, revoked, closed, or version-moved grant **under the presented task** is always named before `TASK_MISMATCH` may be reached, however live another task's grant is. The caller presented under this task; this task's permission state is the cause of the denial. A grant under another task was never presented and explains nothing about this call. (This is the defect that stopped the isolated run at T-15: the old ladder tested `TASK_MISMATCH` second, so the still-live main grant under `episode-plan` relabelled an `expiry-check` denial `TASK_MISMATCH` instead of `EXPIRED`.)
- *`TASK_MISMATCH` requires the other task's grant to be live.* A dead grant under another task — expired, revoked, closed — confers nothing and explains nothing; it cannot manufacture a reason. Where dead other-task grants are the only other-task history, the call falls through to `ITEM_NOT_IN_GRANT` or `NO_LIVE_GRANT`. (Cross-check A-13's first instance: the old branch carried no expiry condition, so an expired grant under another task reported `TASK_MISMATCH` rather than `NO_LIVE_GRANT`.) "Live" carries the amended definition above, read limit included: a spent ONCE grant under another task is a husk — it could not have authorized this read (`READ_LIMIT` would refuse it), so telling the citizen "a live permission for this item exists under another task" would be false. (Isolated run 2, T-19: the T-18/T-18b ONCE grants, ACTIVE and unexpired with their single reads spent, are exactly this case; the call falls to `NO_LIVE_GRANT`.) The other grant's pin is deliberately untested: the caller knocked on the wrong door, and whether that door's own lock would also have denied is a fact about a call that was not made.
- *A spent ONCE grant manufactures no reason in either Scope-2 branch.* The same husk logic applies under the presented task: an ONCE grant for the presented task whose covered items are all read-spent, and which does not cover the presented item, does not make the denial `ITEM_NOT_IN_GRANT` — there is no live grant for the task to be "not in"; the call falls to `NO_LIVE_GRANT`. (Tested at T-19c.)
- *A grant that named this item outranks one that didn't.* `ITEM_NOT_IN_GRANT` fires only when no grant covering this item under the presented task exists in any Scope-1 state. If the item sat in a same-task grant that was closed, the receipt says `CLOSED`, not "not in the grant": the closed grant is the item's true permission history for that task, and the live grant's omission is the lesser half of the same truth.
- *`TASK_MISMATCH` outranks `ITEM_NOT_IN_GRANT` when both are true* (a live grant covers this item under another task, and a live grant for the presented task doesn't cover it): the receipt names the item's live permission and its real task — the fact about *this item* the citizen most needs — over the presented grant's scope.
- *`PENDING` and `DECLINED` grants are invisible to the ladder.* They never conferred anything, so they explain nothing; a call whose only same-task history is an unapproved or declined ask falls to `NO_LIVE_GRANT` (or `ITEM_NOT_IN_GRANT` where a live grant for the task exists).
- *`READ_LIMIT` is not in this competition.* It is decided at step 6 against the matched live grant, and can only be true when every Scope-1 state is false — the grant is live in every respect and only its count is spent.

**Regression walk — the amended "live" against every earlier fixture (2026-12-19).** The amendment touches only Scope 2's two predicates; each previously-proven expectation was re-derived under it:
- *T-15 (`EXPIRED`):* decided in Scope 1 by the presented grant's own state, before Scope 2 is reached. The other-task grant (the main TASK grant) is live under both definitions. **Unchanged.**
- *T-16 (`REVOKED`):* Scope 1 again; the only other-task grant standing is the clock-dead T-15 grant, not live under either definition. **Unchanged.**
- *T-17 (`CLOSED`):* Scope 1, the presented grant's own terminal state. **Unchanged.**
- *T-11 (clean `TASK_MISMATCH`):* the covering other-task grant is the main grant — mode TASK, ACTIVE, unexpired; TASK mode satisfies the amended definition outright. **Unchanged.**
- *T-13 (receipt multiset):* every reason in the multiset is fixed before the first ONCE grant exists (T-18 is the earliest); T-09's `ITEM_NOT_IN_GRANT` rests on the main TASK-mode grant, live under both definitions. **Unchanged — the 13-row multiset stands.**
- *T-18 / T-18b (`READ_LIMIT`):* decided at step 6 against the matched grant, not on the ladder; the amendment expressly does not narrow step 6. **Unchanged.**
- *T-19 (the collision itself):* the two other-task ONCE grants are spent on the presented item, hence not live; `TASK_MISMATCH` no longer fires, no live grant exists for the presented task, and the call lands on `NO_LIVE_GRANT` — the plan's expectation. **This is the one outcome the amendment exists to move, and it moves from wrong to right.**

**`may_read` (V1 signature) is replaced** by an owner-only stub: the owner in their own session passes; a failed owner claim is ledgered `DENIED/OWNER_CLAIM_UNPROVEN`; every other caller is denied and ledgered `DENIED/LEGACY_NO_TASK`. The V1 signature has no task parameter, so no call through it can ever satisfy a grant; it fails closed and on the record. **`may_share` is not replaced** — V1's rule (owner themself, PUBLIC items only, key never confers share) already matches the law; the preview/confirm step is a surface requirement (§6), not a gate change.

**Read-path rule for builders:** the gate returns a boolean; it does not fetch content. Any endpoint that resolves an item's `body_ref` into substance for a non-owner MUST call `may_read_v2` in the same request and serve only on `true`. A body-serving path that skips the gate is a defect of the same class as an RLS hole — there is no second, quieter road.

## 6. Citizen surface requirements (what the builders owe the citizen)

1. **The ask moment, in context.** When a Naya wants items for a task, the surface shows: the task/purpose in plain words, the exact items (current titles), and three choices — **Allow once / Change selection / Decline**. "Allow once" maps to mode ONCE; a task-length approval maps to TASK with its expiry shown in words ("until tonight, 9:14 pm").
2. **Approval shows current state.** Because approval re-pins versions (§3.2), the approval screen must render the items as they are *now*, not as they were at request time.
3. **The receipt.** Per grant and per day: what was allowed (items), what was actually read (items + times), what was attempted and denied (with the plain-word reason). Allowed and read are separate lists, never merged into one number. Denied attempts are shown under the name the caller **claimed**, labelled as a claim (§3.3): a refused knock proves someone used the name, not who it was — the surface must say so in plain words, or the receipt overstates its own evidence.
4. **One-tap revoke** on every live grant, from the receipt surface. No confirmation maze; revoke is the safe direction.
5. **Sharing out is its own door.** Publishing an item (V1's `may_share` + visibility) shows a preview of exactly what leaves, and requires its own explicit confirmation. A read grant never changes visibility; a share never creates a read grant.
6. **No nudging.** The surface never suggests widening a grant, never pre-checks broader scopes, and the experience for a citizen who never grants anything is complete, not degraded.

## 7. The sealed side (Part 1) — vault-layer guarantees and named controls

**In the migration (expressible at the vault layer):**
- S-1. `vault_kind_is_sealed(text)` is the single sealed-kind list (today: `saved_message`).
- S-2. Grant refusal at request time (function) **and** at the data layer (trigger on `vault_grant_items`).
- S-3. Gate hard-deny for sealed kinds, before any grant is consulted.
- S-4. The projection outbox refuses sealed-kind items **and every non-PUBLIC item** (trigger): projection is publication machinery, and only an item the citizen made PUBLIC through the separate share act (§6.5) has a decision behind it that lets it travel. No copies of anything else flow from the vault layer into projections, feeds, or learning inputs.
- S-4b. **Consumer binding:** no consumer may project an item except through the gate — the outbox is the only road out of the vault layer toward projections, and it carries PUBLIC items only. A projection of anything else has no share decision behind it and leaves **no receipt**; an unreceipted movement of substance out of the vault is a defect of the same class as an ungated read (§5's read-path rule), and its discovery is treated the same way.
- S-5. No vault-layer function references the mail/conversation tables. (Verifiable by inspection: `grep` the migration chain for mail table names inside vault functions — must be zero.)

**Named controls (not expressible in this migration — owned by the mail layer / ops, stated here so they are requirements, not hopes):**
- S-6. **Retention clock:** mail/conversations carry a per-citizen retention period; a scheduled deletion job removes content at expiry of the clock and writes a deletion proof (counts + ids hashed, never content) to the vault events ledger of that citizen.
- S-7. **Backup/log isolation:** sealed content is excluded from analytics exports, learning/training jobs, and support tooling; backups containing sealed content expire on the same retention clock (backup lifetime ≤ retention period), so deletion is real, not front-door-only.
- S-8. **Encryption boundary (target state):** sealed content encrypted under a key the serving layer cannot use to produce readable content for any AI path — the construction that makes "no road in" physical rather than procedural. Until S-8 lands, the honest claim is S-2…S-5 + mail-table grants (verified 2026-12-19: mail tables deny at grant level), **not** physical impossibility.

## 8. What V2 keeps from V1 (the good bones)

RLS self-scoping keyed on `vault_session_alias()` · hash-only secrets (raw keys never stored) · DELETE granted to no application role (explicit REVOKEs) · append-only ledgers with guard triggers · saved-lock and delete-recording triggers · `may_share`'s owner-only/PUBLIC-only rule · the projection outbox pattern (now **gated**: PUBLIC-only and sealed-refusing at the trigger, consumer-bound by S-4b — sealed-awareness alone was not permission, cross-check A-4).

## 9. Invariants — each stated as a testable claim

- **I-1 (no grant, no read).** For any item and any non-owner caller, if no ACTIVE, unexpired grant covers (item, caller, task, current version), `may_read_v2` returns false. *Test:* T-02, T-05.
- **I-2 (keys never authorize).** A valid key with zero grants yields false on every item. The V1 signature yields false for every non-owner. *Test:* T-03, T-04.
- **I-3 (exact items).** A grant covering items {A,B,C} never authorizes item D of the same vault. Denial is ledgered `ITEM_NOT_IN_GRANT`. *Test:* T-09.
- **I-4 (exact task).** A grant for task X never authorizes a read presented under task Y. When no grant matches the presented task for that item and the task-X grant is live, the denial is ledgered `TASK_MISMATCH` (I-22). *Test:* T-11.
- **I-5 (version pin).** If an item's **recorded `content_hash`** changes after approval, reads deny `VERSION_MOVED` until the citizen re-approves. The pin binds the hash; the guarded assumption and its write-path control are stated at §3.2 (cross-check A-11). *Test:* T-14.
- **I-6 (expiry binds without a job).** After `expires_at`, reads deny `EXPIRED` with no status update having occurred — and the reason stays `EXPIRED` even when a live grant for the same item exists under a different task: the ladder consults the presented grant first (I-22). *Test:* T-15.
- **I-7 (revoke is immediate).** The first gate call after `vault_revoke_grant` denies `REVOKED`. *Test:* T-16.
- **I-8 (close ends replay).** After `vault_close_grant`, the identical once-valid call denies `CLOSED`. *Test:* T-17.
- **I-9 (ONCE means once).** In ONCE mode, the second read of the same item under the same grant denies `READ_LIMIT`; other listed items remain readable once each. This holds **under concurrency**: two simultaneous reads of the same item yield exactly one ALLOWED row (the gate holds the grant row `FOR UPDATE` across the count-and-insert). *Test:* T-18, T-18b.
- **I-10 (every decision is ledgered).** Every non-owner gate call produces exactly one `vault_reads` row; ALLOWED rows carry the version read; the receipt's "actually read" set equals the ALLOWED set exactly. *Test:* T-13, and the receipt comparison over the whole run.
- **I-11 (ledger is append-only).** UPDATE or DELETE on `vault_reads` raises for every role, including the table owner path used by application code; and no role — **`service_role` included**, by explicit REVOKE — can INSERT a row directly into `vault_reads`, `vault_grants`, or `vault_grant_items` around the functions. *Test:* T-21, T-21b.
- **I-12 (sealed kinds are ungrantable).** Inserting a `vault_grant_items` row for a sealed-kind item raises; requesting one returns null; the gate denies a sealed item `SEALED_KIND` even against a hand-forged ACTIVE grant. *Test:* T-05, T-10, T-20, T-20c (the forged-grant gate test, constructible via the builder-only trigger disable/seat/re-enable step).
- **I-13 (sealed content never projects).** Inserting a sealed-kind item into `vault_projection_outbox` raises. *Test:* T-20.
- **I-14 (cross-citizen zero).** No grant, key, or gate call lets citizen B's grantee read citizen A's item; another account's session sees none of A's grants, grant items, items, or receipts (RLS). *Test:* T-12 (extended: the RLS leg includes `vault_items` itself).
- **I-15 (owner is never gated — and owner means the session).** The owner reads their own items with no grant, no key, and no ledger row — **in their own session**. A gate call claiming the owner's alias under a foreign session or no session returns false and is ledgered `DENIED/OWNER_CLAIM_UNPROVEN`. *Test:* T-01, T-01b.
- **I-16 (share is separate).** Approving a read grant changes no item's visibility; `may_share` stays false for every grantee regardless of grants. *Test:* T-22.
- **I-17 (decline is terminal).** A DECLINED grant cannot be approved; approval returns false. This holds **under concurrency**: concurrent approve + decline (or approve + revoke) on one grant resolves to exactly one winner — the row lock plus the status-predicated UPDATE mean the loser's transition writes nothing, and a grant whose decline won is never ACTIVE at any later observation. *Test:* T-19, T-19b.
- **I-18 (approval is the owner's act).** `vault_approve_grant` / `vault_revoke_grant` / `vault_decline_grant` return false under any session whose alias ≠ the grant's owner. *Test:* T-06 (extended: decline and revoke are attempted under a wrong session, not only approve).
- **I-19 (projection carries PUBLIC only).** Inserting a non-PUBLIC item (PRIVATE or CIRCLE) into `vault_projection_outbox` raises; a PUBLIC item inserts cleanly. Projection is publication machinery: no share decision, no travel (§7 S-4/S-4b). *Test:* T-20d.
- **I-20 (COLLECTIVE fails closed).** No grant can be created over an item in a COLLECTIVE vault: the request returns null, a direct `vault_grant_items` insert raises, and the gate denies a collective item `COLLECTIVE_NO_CONSENT` with a ledger row. This holds until the Director rules on collective consent (§10.5). *Test:* T-12b.
- **I-21 (one ask, one grant).** Two asks under the same (owner, grantee, task) — whatever their purpose or mode — produce two separate PENDING grants; neither ask's items, purpose, or mode ever merge into the other's grant. *Test:* T-05b.
- **I-22 (the reason names the presented grant first).** A denied call's ledgered reason is determined first by the state of the grant(s) matching the exact (item, grantee, presented task) — `REVOKED` before `CLOSED` before `VERSION_MOVED` before `EXPIRED` (§5 step 7) — and `TASK_MISMATCH` is ledgered only when no grant matches the presented task for that item and grantee **and** a live grant for the item exists under a different task. **"Live" — in this invariant and in every explanatory branch of the ladder — means ACTIVE ∧ unexpired ∧ read-limit unspent** (§5 step 7 states the definition once, including its per-item / per-grant judgement and its exclusion from step 6's match): a spent ONCE grant is status-alive but power-dead, confers nothing, and explains nothing — for `TASK_MISMATCH` and `ITEM_NOT_IN_GRANT` alike. A dead or spent grant under another task yields `NO_LIVE_GRANT` (or `ITEM_NOT_IN_GRANT` where a live grant for the presented task exists). *Test:* T-15 (expired presented grant against a live other-task grant), T-16 (revoked presented grant against the expired T-15 grant still standing under its own task), T-17 (closed presented grant), T-11 (clean `TASK_MISMATCH`), T-19 (declined presented grant; two spent ONCE grants under other tasks → `NO_LIVE_GRANT`), T-19c (spent ONCE grant under the presented task not covering the item → `NO_LIVE_GRANT`, not `ITEM_NOT_IN_GRANT`).

## 10. Conflicts and open seams (named, not smoothed over)

1. **V1 seats `saved_message` inside the readable vault.** V1's kind list puts a conversation-shaped kind in `vault_items`, under the same gate as notes. V2 seals it at the vault layer (I-12/I-13), but the deeper question stands for the Director: should citizen-saved messages live in the Part-2 vault at all, or in the sealed store beside mail? V2's answer (sealed wherever it sits) is safe either way; the *placement* is a product decision V2 does not make.
2. **`may_read` replacement breaks V1's documented contract.** V1's spec (0004 §4.1) defines the key path as intended behaviour. V2 declares that intent superseded by the 2026-12-19 law. Any consumer built against V1's key path (none exists in production — V1 is unapplied) must move to `may_read_v2`.
3. **Grantee identity rides the citizen session model.** V1's session alias is the citizen's; a Naya has no JWT alias of her own in this design — she authenticates by key at request/gate time and acts through SECURITY DEFINER functions. That is coherent, but it means the *audit identity* for grantee actions is only as strong as key custody. Key issuance/rotation UX is out of scope here and owed by the surface work.
4. **`vault_close_grant` attribution.** Closing only removes authority, so the function accepts owner session, grantee session, or the server-side service path (no session) and records the actor it can prove. A deployment that wants stricter close attribution can tighten this one function without touching the gate.
5. **COLLECTIVE vaults — the rule, and the OPEN QUESTION.** The rule in this design is **fail closed**: grants bind PERSONAL vaults only (§3.1, §4, I-20). No non-owner read of a COLLECTIVE item may travel any road except this same grant machinery — and the machinery itself refuses collective items at every layer (request returns null, the grant-item guard raises, the gate denies `COLLECTIVE_NO_CONSENT` and ledgers the attempt), because the consent question underneath is genuinely open: **who approves a grant for the collective?** One member? All members? A named steward? That is a product decision for the Director, and this design does not invent an answer. Until he rules, collective items get no grantee reads through the machinery — denied, on the record. Two things are named plainly so nobody mistakes the current shape for the finished one. First, sessions holding a collective's own alias are that collective's owners under V1's construction (V1's RLS lets a team-alias session SELECT collective items directly); V2 does not change V1's COLLECTIVE RLS in this pass, and that owner-side road is recorded here as a known seam, not silently claimed closed — tightening it belongs to the same ruling. Second, the gate's owner path (§5 step 2) treats a team-alias session as the collective item's owner, consistently with V1's model; if the Director's ruling gives collectives a different ownership shape, this is the step that changes.
