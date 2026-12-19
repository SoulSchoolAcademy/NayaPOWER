# Smart Vault V2 — Independent Cross-Check (second team, cold read)

**Date:** 2026-12-19 · **Reviewer:** independent cross-check seat — did not write this design.
**Checked against:** Shawn's two-vault law, 2026-12-19 (Part 1 sealed by construction; Part 2 per-item / per-task / expiring grants only; every use receipted, actual shown separately from allowed; one-tap revoke; sharing out a separate owner-confirmed act; no standing access of any kind).
**Sources read in full:** `smart-vault-v2.ai.md` · `vault-grants-v2.migration.sql` · `first-independent-test.md` · V1 `supabase/migrations/20261130120000_smart_vault_layer_v1.sql` at live main ref `20674da9ff68a468bec93b93223e82bd0476de4f` (matches the spec's stated anchor).
**Method:** every claim below is cited to file + section/function. Nothing was taken from the design's own summaries.

---

## Verdict up front

**Score: 6.5 / 10 against the law. NOT ready for the isolated build as written — ready after five small design fixes and six test-plan additions (§5).**

The architecture is right, and the single-threaded, sequential story holds end to end: keys are genuinely demoted to identity in the gate, grants bind item × version × grantee × task × time, expiry is computed at the gate, the sealed kind is walled three times, and the gate ledgers its own decisions in the same call. But the law says *any path* and *no standing access of any kind*, and on that standard the design has two real roads around the gate (an unauthenticated "owner" claim inside the gate itself, and the V1 projection road, which V2 leaves ungated for merely-private items), plus a class of race conditions that breaks ONCE and the lifecycle's terminal states under concurrency — none of which the current test plan would catch.

---

## 1. Attacks — HELD or BROKEN

### A-1. The gate's owner branch authenticates nothing — BROKEN
`may_read_v2` (migration S8): `if p_who = v_item.alias then return true;` — and the `may_read` stub (S9) repeats it. Neither function checks `vault_session_alias()` against `p_who`. The gate takes the caller's identity as a *parameter* and believes it. Any caller holding `EXECUTE` (granted to `authenticated`, S11) can call `may_read_v2(<any item>, '<owner alias>', null, null)` and receive `true` — no key, no grant, no session — and, per NAMED CHOICE 6, the call is **not ledgered**, so the impersonation leaves no trace in the receipt either. The spec (§5, step 2) presents this branch as "owner self-read," but as coded the gate cannot distinguish the owner from anyone who can type the owner's alias. The boolean alone does not move content *if* every body-serving endpoint independently session-verifies owner calls — but the spec's own read-path rule (§5) frames the gate as the authority, and nothing in the spec or the migration states that owner claims must be session-bound. V1 had the identical branch (V1 S7); V2 kept it while claiming to replace the gate. This is the widest hole in the design, and it is one line wide.
**Fix:** the owner branch in both functions must also require `public.vault_session_alias() = p_who` (fail-closed when there is no session). Test T-01 exercises only the honest owner path; no step calls the gate with `p_who = A` from a foreign or absent session (see §4).

### A-2. ONCE read-limit under concurrency — BROKEN
`may_read_v2` enforces `max_reads_per_item` by `select count(*)` of prior ALLOWED rows, then inserting its own ALLOWED row (S8). No lock is taken on the grant row and there is no uniqueness backstop on `vault_reads`. Two concurrent calls under READ COMMITTED both count 0, both insert, both return `true`: an ONCE item is read twice. I-9 ("ONCE means once") holds only sequentially. T-18 tests the sequential case only.
**Fix:** `select … for update` on the grant row before the count (serializes reads per grant), or an equivalent advisory lock; the lifecycle functions need the same treatment (A-3).

### A-3. Lifecycle races — decline is not terminal under concurrency — BROKEN
All four lifecycle functions (`vault_approve_grant` S7b, `vault_decline_grant` S7c, `vault_revoke_grant` S7d, `vault_close_grant` S7e) follow read-status-then-update, and every `UPDATE` is guarded only by `where grant_id = …` — the status predicate from the earlier `SELECT` is **not** repeated in the `UPDATE`. Concurrent approve + decline on one PENDING grant: both pass their SELECT checks, both update; whichever writes last wins, so a DECLINED grant can end ACTIVE (I-17 broken under race), and a revoke can be overwritten by a concurrent approve (I-7's "very next gate call" can then allow). T-19 and T-16 are sequential and cannot see this.
**Fix:** add the expected-status predicate to each UPDATE's WHERE clause and check the affected row count (or SELECT … FOR UPDATE). Small, mechanical, all four functions.

### A-4. The projection road is not gated — BROKEN (V1 leftover surface, left open by V2)
`vault_projection_outbox` is a content road out of the vault: rows are consumed by a projection path that reads item substance (V1 header §5 / spec 0004 hop 4–5; V1 NAMED CHOICE 8 points at `hub_smart_notes`). V2's only addition is S5c: the outbox refuses **sealed-kind** items. Nothing in V1 or V2 restricts outbox rows to `visibility = 'PUBLIC'` items, and no consumer is required to call the gate. A PRIVATE Part-2 item can therefore be enqueued (V1's outbox self-insert policy permits the owner/write path to enqueue any of the vault's items) and projected to non-owners with **no grant and no receipt** — sealed-awareness is not the same as permission. The spec (§8) lists "the projection outbox pattern (now sealed-aware)" among the good bones kept; that is the gap stated as a virtue. The consumer code lives outside these two migrations, so part of the fix belongs there — but the design was obliged to name this road and close or bound it, and it did neither.
**Fix (design level):** an outbox guard that refuses non-PUBLIC items (visibility is the share decision; projection is publication machinery), plus a spec sentence binding the consumer: projection may only ever carry what the citizen has made PUBLIC via the separate share act.

### A-5. The COLLECTIVE vault sits outside the permission system, silently — BROKEN against the design's own claim
The spec's core claim is that `may_read_v2` is "the only grantee read path." For the COLLECTIVE vault that is false by V1's construction and V2 says nothing: COLLECTIVE items carry the team alias, and V1's RLS (`vault_items_self_select`, V1 S9) lets **any session holding the team alias SELECT those items directly** — no gate, no grant, no receipt. V2 also places no PERSONAL-only restriction on grants: `vault_request_read` derives the owner from `item.alias`, so grants can be seated over COLLECTIVE items, and `vault_approve_grant` would accept any team-alias session as "the owner." §3.1's table comment calls `vault_id` "the owner's PERSONAL vault," but nothing enforces it. If collective content is meant to be team-open by design, the design must say so and scope its claims; as written, the claim and the construction disagree.
**Fix:** one explicit paragraph + one check: grants bind PERSONAL vaults only (verify `citizen_vaults.kind = 'PERSONAL'` in `vault_request_read`), and a stated rule for what governs COLLECTIVE reads.

### A-6. Forged grant against a sealed item — HELD
The prompt's test: forge a grant row directly, bypassing `vault_request_read`. Three independent walls hold. (1) Client roles cannot forge at all: S11 revokes INSERT/UPDATE/DELETE on all three new tables from `public, anon, authenticated`, and the only policies are owner-scoped SELECT (S10). (2) Whoever *can* insert (operator/service path) still hits the S5b trigger on `vault_grant_items`, which looks up the item's kind and raises on sealed kinds — on INSERT **and** UPDATE, so re-pointing an existing grant item at a sealed item also fails. (3) Even with a grant row somehow seated, `may_read_v2` checks `vault_kind_is_sealed(v_item.kind)` (S8, step 4) **before** any grant is consulted and ledgers `DENIED/SEALED_KIND`. Kind is also not client-updatable (V1 S10 grants UPDATE only on `organized, visibility, saved, lifecycle_state`), so a seated item cannot be relabelled sealed-then-unsealed by a client; and if an operator changes a seated item's kind *to* `saved_message`, the gate's read-time kind check denies it — HELD in that direction too. The reverse (operator relabels a message as a note, making it grantable) is a data-governance residual, not a gate failure — named here because the design doesn't mention reclassification at all.
**One soft spot:** the S5c outbox trigger is BEFORE INSERT only. An outbox row enqueued while an item is a note, whose item is later relabelled sealed by the Director's hand, is not re-checked at consume time. Edge case, operator-only path — worth one line in the spec, not a redesign.

### A-7. Receipt integrity — HELD against client roles; two named soft spots
- **An ALLOWED decision without a row:** inside the database, no. The ALLOWED insert and the `return true` are one function, one transaction (S8); if the insert fails, the call fails. The residual is architectural and the spec half-names it (§5's read-path rule): the gate returns a boolean and does not fetch content, so the ledger records *permission used at the gate*, and a body-serving endpoint that calls the gate and then fails to fetch will have over-reported a "read" that delivered nothing; conversely an endpoint that batched the gate call inside a transaction it later aborts could deliver content with the ALLOWED row rolled back. In the standard PostgREST per-call RPC flow each gate call commits independently, so the under-report path requires endpoint misbehaviour — but "allowed vs actual" can diverge at exactly the seam the design chose (boolean gate, separate fetch). The receipt language should say "reads the gate allowed and recorded," not "reads that provably happened."
- **Forgery/alteration:** UPDATE/DELETE on `vault_reads` raise for **every** caller via the S5a guard trigger (same posture as V1's events guard) — HELD, including against the table-owner path T-21 names. INSERT forgery is the soft spot: the migration revokes INSERT from `public, anon, authenticated` but is **silent on `service_role`**, which in a stock Supabase project typically receives broad table privileges by default. The server-side service path could therefore insert a fabricated ALLOWED row (or a fabricated grant) without passing any function. The append-only trigger does not cover INSERT. One line closes it: explicit `revoke all on vault_reads / vault_grants / vault_grant_items from service_role` (the SECURITY DEFINER functions are unaffected — they run as their owner).
- **Attribution of denials:** every DENIED insert omits `grant_id` even when a specific grant caused the denial (REVOKED / CLOSED / EXPIRED / READ_LIMIT-excepted — READ_LIMIT does set it; the ladder insert at the end of S8 does not). The spec's receipt (§3.3) defines denials at vault level, so this is within spec — but the inconsistency (one denial flavour carries its grant, the rest don't) will confuse the citizen's per-grant receipt. Minor.
- **A second forgery surface, inherited:** V1 grants `authenticated` INSERT on `vault_events` with a self-insert policy (V1 S9/S10), and V2 writes GRANT lifecycle events into that same table. A citizen-session holder can insert *fabricated* GRANT/APPROVED event rows. The receipts ledger (`vault_reads`) is not forgeable this way, so the evidence of record survives — but the design should state that `vault_events` is a narrative log, not evidence, or drop the client INSERT.

### A-8. DENIED rows record a *claimed* actor, not a proven one — named, untested
On any denied call, `actor_alias` is whatever `p_who` the caller typed (S8: BAD_KEY is precisely the branch where identity proof *failed*). Anyone with EXECUTE can mint a `DENIED/BAD_KEY` row naming a victim Naya alias against any item id they know, and can spam unlimited DENIED rows into a citizen's receipt view. The receipt will show "attempts" that may never have happened, attributed to an alias that may never have called. This is partly inherent (a failed authentication cannot prove who knocked), but the design never says it, and the citizen-facing receipt (§6.3) presents denied attempts as fact. The spec should state plainly: DENIED rows record claimed identity; ALLOWED rows record key-proven identity. Severity moderate — it is a trust defect in the receipt's meaning, not a read path.

### A-9. Request reuse drifts consent — BROKEN (consent integrity)
`vault_request_read` (S7a) reuses an identical PENDING ask matched on (owner, grantee, task) and **extends its item list** — without matching `purpose` or `mode`. A second ask under the same task with different words ("file my taxes") silently merges its items into the first ask ("plan my episode"); the citizen approves one grant, under the first purpose text, covering both asks' items. The law's unit is *that one ask, that one time*; reuse breaks the one-ask-one-grant correspondence the receipt story depends on ("at whose ask" becomes ambiguous). Each call does write its own REQUESTED event with its own purpose, so the drift is discoverable in `vault_events` — discoverable is not consented. **Fix:** reuse only when purpose AND mode also match, or drop reuse entirely (a duplicate PENDING ask is a smaller evil than a merged one).

### A-10. Stolen or shared key — precisely what it can and cannot do
Key custody is the whole of grantee identity (spec §10.3 admits the general point; the specifics matter):
- **Can:** authenticate as that Naya *to that one citizen* (keys are per citizen–Naya pair, V1 S6 unique constraint). Create PENDING asks over any of that citizen's items, with **attacker-chosen `purpose` text** — the words the citizen reads at the approval moment are the grantee's, so a stolen key enables a perfectly-formed spoofed ask appearing to come from the trusted Naya (items and titles shown are real; the framing is the thief's). Exercise any **live** grant for that (citizen, Naya) pair to its full extent — reads are ledgered, but attributed to the victim Naya. Close that pair's ACTIVE grants via the no-session service path (S7e accepts a null session and records the *grantee* as the actor — misattribution built in, §10.4 of the spec owns the looseness but not the false attribution).
- **Cannot:** approve, decline, or revoke anything (owner session required, S7b–d — the key confers no session; this wall HELD). Read any ungranted item. Enumerate or read any vault table directly (no policies for a key-holder; keys grant no table rights). Touch another citizen (no key row there → BAD_KEY). Share anything (`may_share` ignores keys entirely, V1 S7).
- Net: a stolen key is full impersonation of one Naya to one citizen for *asking and using live grants*, and zero ability to mint permission. That is a defensible shape — but the purpose-spoofing consequence should be named in the spec, because the approval surface (§6.1) leans on the purpose text as the citizen's context.

### A-11. Version pin — HELD, with its load-bearing assumption named
Approval re-pins (S7b), the gate compares the pin to the item's current `body_ref ->> 'content_hash'` on every call (S8), and a body change between approval and read denies `VERSION_MOVED` (T-14). What the pin actually binds is the *hash string*: `vault_items` has no body column — substance lives wherever `body_ref` points, and nothing at the database layer ties the pointed-to content to the hash. A write path that changes content without updating `content_hash` (bug or malice) sails through the gate under stale consent, undetectably. V1's spec calls a hash mismatch "a defect, never a silent state," but the converse — content moved, hash didn't — is silent by construction. This is inherent to a pointer-based body store and acceptable *if named*; the spec's I-5 is worded as if the pin binds content. It binds the hash. (Same seam: `title` is a plain column outside the hash, so the approval surface's displayed titles can change post-approval without tripping VERSION_MOVED.)

### A-12. Expiry — HELD at the gate; the unforced paths are the non-gate paths
EXPIRED is computed, never stored, and `may_read_v2` compares `expires_at > now()` on every call (S8) — there is no cached or status-based shortcut *inside the gate*, and the `may_read` stub denies all non-owners regardless of grants. T-15 catches the computed behaviour (though the plan's parenthetical — "or sets `expires_at` into the past in the fixture" — should be struck: hand-editing the fixture tests the edit, not the computation; the wait is the test). The paths where expiry never gets a chance to bind are the ones that never consult the gate at all: direct COLLECTIVE-vault SELECT (A-5) and the projection road (A-4). Expiry is only as universal as the gate is.

### A-13. Small correctness notes (decision right, label wrong)
The deny-reason ladder (S8) can mislabel mixed-state denials: TASK_MISMATCH is checked without an expiry condition, so an *expired* grant under another task reports TASK_MISMATCH rather than NO_LIVE_GRANT; a version-moved *and* expired grant reports EXPIRED (the EXPIRED branch doesn't test the pin). Every such call still denies and ledgers — I-10's letter (a row, a vocabulary reason) holds — but T-13's "exactly the attempts with their reasons" is only verified for the clean single-cause cases the plan exercises. Also inherited from V1 and unremarked by V2: `vault_items_self_insert` checks `alias = session alias` but never binds `vault_id` to that alias, so a citizen-session can insert a row carrying their alias into *another* vault (including COLLECTIVE); the gate then treats the inserter as that item's owner while receipts land in the host vault's ledger. One-line policy fix in V1's lane; flagged here because V2's receipt correctness quietly depends on item↔vault↔alias coherence.

---

## 2. What held cleanly (credit where due)

- **Keys authorize nothing in the gate.** The key check in `may_read_v2` is step 3 of 6 and is never sufficient; the V1 signature is replaced by a stub that denies and ledgers every non-owner call `LEGACY_NO_TASK` (S9). I-2's substance is real.
- **Grant shape is enforced by the table, not by callers.** The `vault_grants_shape` CHECK makes an ACTIVE grant without `approved_at` **and** `expires_at` unrepresentable; TTL caps (1h ONCE / 24h TASK, 60s floor) are enforced in `vault_approve_grant`.
- **Sealed kind, three walls** (request refusal S7a, seating trigger S5b, gate pre-grant check S8) plus the outbox refusal (S5c) — A-6.
- **Revoke immediacy** in the sequential case: the gate reads live grant state every call; nothing is cached anywhere in either file. I-7 holds as far as A-3's race allows.
- **Receipts are the citizen's**: SELECT-only, owner-scoped RLS on all three new tables (S10); no client write path exists to any of them.
- **`may_share` untouched and correct**: owner-only, PUBLIC-only, key-blind (V1 S7) — I-16's gate half is genuinely already law-shaped.

---

## 3. Invariant → test coverage map

| Invariant | Catching step(s) | Verdict |
|---|---|---|
| I-1 no grant, no read | T-02, T-05 (pre-approval call) | Covered |
| I-2 keys never authorize | T-03 (legacy signature), T-04 (no/wrong key) | Covered |
| I-3 exact items | T-09 | Covered |
| I-4 exact task | T-11 | Covered |
| I-5 version pin | T-14 | Covered (hash-string scope — A-11) |
| I-6 expiry binds without a job | T-15 | Covered — strike the fixture-edit alternative (A-12) |
| I-7 revoke is immediate | T-16 | Sequential only — race in A-3 untested |
| I-8 close ends replay | T-17 | Covered |
| I-9 ONCE means once | T-18 | Sequential only — **concurrency untested (A-2)** |
| I-10 every decision ledgered | T-13 + run-wide receipt comparison | Covered for exercised steps; mixed-state reason labels unverified (A-13) |
| I-11 ledger append-only | T-21 | Covered for application + owner roles; service_role INSERT silence untested (A-7) |
| I-12 sealed ungrantable | T-05 (request), T-10 (gate, no grant), T-20a (insert raises) | **Partial** — the gate-vs-forged-grant case I-12 actually claims ("even against a hand-forged ACTIVE grant") is **not constructible as T-20 is written**: with the trigger live, the forge cannot be seated, and the plan declares that impossibility the pass. The gate's second wall is therefore never exercised. Fix: in the isolated room only, the builder (table-owner role) disables the S5b trigger, seats the forged grant, re-enables, and the reviewer runs the gate call expecting `SEALED_KIND`. |
| I-13 sealed never projects | T-20b (insert raises) | Partial — insert refusal tested; no step exercises the outbox *consumer* or a projection read (A-4's road is untested end-to-end) |
| I-14 cross-citizen zero | T-12 | Mostly — T-12's RLS leg lists grants, grant items, and reads, but **not `vault_items` itself**; and the COLLECTIVE-vault case (A-5) has no fixture at all |
| I-15 owner never gated | T-01 | Partial — honest path only; **owner impersonation (A-1) untested**: no step calls with `p_who = A` under a foreign/absent session |
| I-16 share is separate | T-22 | Covered |
| I-17 decline is terminal | T-19 | Sequential only — race in A-3 untested |
| I-18 approval is owner's act | T-06 | Partial — approve covered under two wrong sessions; **decline and revoke under a wrong session are never attempted** |

**Attacks in §1 with NO catching step in the plan:** A-1 (owner impersonation), A-2 (ONCE concurrency), A-3 (lifecycle races), A-4 (projection of a PRIVATE item), A-5 (COLLECTIVE direct read / collective grant), A-7 service_role receipt insertion, A-8 (forged DENIED attribution), A-9 (request-reuse purpose drift). A test plan that cannot fail on the design's actual weak points is the finding, as much as the weak points themselves.

---

## 4. Score against the law (scoring shown)

| Law element | Score | Basis |
|---|---|---|
| Part 1 sealed by construction (at the vault layer) | 9/10 | Three walls + outbox refusal (A-6); docked for the consume-time recheck gap and because S-6…S-8 (retention, backups, encryption boundary) remain named-but-unbuilt controls — the spec is honest about this (§7), so it costs design-completeness points, not integrity points |
| Part 2: no read without a live, exact grant | 6/10 | Gate logic exact in the sequential case; A-1 (owner claim), A-4 (projection), A-5 (collective) are roads around it |
| Expiry / no standing access | 8/10 | Computed at the gate, TTL caps, key demotion all real; docked because expiry binds only where the gate is consulted (A-12) |
| Receipts: complete, unforgeable, actual ≠ allowed | 6/10 | In-call ledgering and append-only guard are strong; service_role INSERT silence (A-7), claimed-actor denials (A-8), boolean-gate/fetch divergence (A-7) |
| Revoke & lifecycle integrity | 6/10 | Immediate in sequence; races break terminal states (A-3) |
| Consent integrity at the ask | 6/10 | Approval re-pin + owner-only approval are right; reuse drift (A-9) and purpose-spoofing under a stolen key (A-10) |
| Test plan as a net | 5/10 | Every invariant has a named step — rare and creditable — but the net is woven for the sequential, honest-caller world; §3 lists the holes |

**Overall: 6.5 / 10.** The design's centre holds. Its edges — impersonation, concurrency, and the two roads it inherited and didn't close — are exactly where a permission system gets broken in the real world, and the law Shawn set ("no standing access of any kind," "never read") is an edges law.

---

## 5. Smallest fix set before the isolated build

Design fixes (all small; none changes the architecture):
1. **Session-bind the owner branch** in `may_read_v2` and the `may_read` stub: owner path requires `vault_session_alias() = p_who` (A-1).
2. **Serialize the decision points:** `SELECT … FOR UPDATE` on the grant row in `may_read_v2` before the ONCE count; status-predicated UPDATEs + row-count checks in all four lifecycle functions (A-2, A-3).
3. **Close the projection road:** outbox guard refuses non-PUBLIC items; spec sentence binding the consumer to PUBLIC-only projection (A-4).
4. **Scope grants to PERSONAL vaults** in `vault_request_read`, and state the COLLECTIVE rule explicitly in the spec (A-5).
5. **Request reuse matches purpose + mode too**, or reuse is removed (A-9).
6. **Receipt hardening, one line each:** explicit `revoke all … from service_role` on the three new tables (A-7); spec sentence stating DENIED rows record claimed identity (A-8).

Test-plan additions (so the net can catch what §1 found):
7. T-01b: gate called with `p_who = A` under B's session and under no session → expect `false` both.
8. T-18b: two concurrent ONCE reads of the same item → exactly one ALLOWED.
9. T-19b: concurrent approve + decline (and approve + revoke) on one grant → final state is the citizen's terminal act, never ACTIVE-after-decline.
10. T-20c: forged-grant gate test via builder-only trigger disable/seat/re-enable in the isolated room (makes I-12's actual claim testable).
11. T-12 extended: B's session SELECTs A's `vault_items` directly (expect zero rows); a COLLECTIVE fixture with the team-alias direct-read expectation stated one way or the other.
12. T-06 extended: decline and revoke attempted under a wrong session → `false`.

With 1–6 landed in the draft and 7–12 in the plan, this design is ready for step 3 (the isolated build) — and the test, run then, would deserve the trust the law asks citizens to place in it.
