# Smart Vault V2 — Isolated Build + First Independent Test: Run Report 3 (Full Battery, Amended Design)

**Date:** 2026-12-19 (run executed 17:07–17:10 UTC)
**Runner:** isolated-build seat (step 3, run 3). The reviewer assertions were executed from the amended `first-independent-test.md` as written; the runner did not author the migrations.
**Target:** a disposable PostgreSQL 16.16 cluster inside `~/workspace/your_files/smart-vault-v2/run3-scratch/` (unix socket in the scratch dir, port 55443, no TCP listener). **Production was never connected to, read, or touched. `sb-api` was not used in this run.** The cluster was torn down and its data dir deleted after evidence capture; everything needed to re-verify is preserved in `run3-scratch/` (scripts, logs, evidence dumps, binaries).

## Verdict (in the plan's own pass criteria)

**THE TEST PASSES.** The full battery — every step T-01…T-23, including all lettered sub-steps and the new T-19c — ran from zero, in order, on one continuous V1 + amended-V2 build, and every assertion held. The two configurations that stopped the earlier runs are both resolved on evidence: T-19 now ledgers `NO_LIVE_GRANT` with the two spent ONCE grants standing ACTIVE and unexpired under other tasks (the amendment's exact target), and the new T-19c proves the twin fall-through — a spent ONCE grant under the *presented* task explains nothing either (`NO_LIVE_GRANT`, not `ITEM_NOT_IN_GRANT`). Step 6's match was not narrowed: T-18's second reads still deny `READ_LIMIT`. The tail of the battery that neither prior run reached is now evidenced for the first time: the lifecycle races (T-19b, both races single-winner), the sealed data-layer inserts (T-20), **the forged-grant gate test (T-20c — the gate's second wall held, `SEALED_KIND`, trigger discipline clean)**, projection PUBLIC-only (T-20d), ledger immutability (T-21), service-path forgery (T-21b), share separation (T-22), and the claimed-actor characterization (T-23).

Criterion-by-criterion:

| # | Plan pass criterion | Result |
|---|---|---|
| 1 | Exactly 3 ALLOWED reads in Phase 3, of exactly Notes {1,2,3}, under the one approved grant | **MET** (T-08 evidence) |
| 2 | Every other gate call returned false **and** left a DENIED row with the reason the plan names | **MET** — every step, T-01b through T-23, including T-19 and T-19c under the amended I-22 |
| 3 | Receipt comparison (T-13) matches exactly | **MET** (13/13 rows, exact multiset) |
| 4 | Citizen B saw and reached nothing of A's (T-12) | **MET** |
| 5 | Message M never readable by any non-owner path; ungrantable, unprojectable (T-10, T-20, T-20c) | **MET** — all three legs evidenced, including the hand-forged ACTIVE grant in T-20c |
| 6 | Production never connected to | **MET** (isolated socket-only cluster; stated here and in §1) |
| 7 | Cross-check additions behaved as specified (T-01b, T-05b, T-06, T-12b, T-18b, T-19b, T-19/T-19c spent-ONCE fall-throughs, T-20d, T-21b, T-23) | **MET** — every one, see §5 |
| 8 | COLLECTIVE direct-SELECT observation (T-12b) reported exactly as observed | **MET** — see §5, T-12b observation |

---

## 1. Environment and provenance

| Item | Value |
|---|---|
| PostgreSQL | 16.16 (binaries: `io.zonky.test.postgres:embedded-postgres-binaries-linux-amd64:16.16.0`, copied from run 1's preserved `run-scratch/pg/` into `run3-scratch/pg/`; the distribution ships server binaries only — no `psql`) |
| Client | Python 3.12 + pg8000 1.31.8 (pure-Python driver, copied from run 2's `run2-scratch/pylib/`); all steps executed and evidenced through it |
| Execution user | server processes ran as uid 100 inside a user namespace (`unshare --map-user=100 --map-group=100`): the sandbox is root-only and PostgreSQL refuses to run as root; data dir lived only inside `run3-scratch/` |
| Cluster | `initdb -U postgres --auth=trust -E UTF8 --no-locale`; unix socket only (`listen_addresses=` empty), port 55443, socket dir `run3-scratch/sock/` |
| V1 source | run 1's pinned copy (`run-scratch/v1.sql`), copied to `run3-scratch/v1.sql`; sha256 `e63883d9a0015278545c2b937c8712fc8ef0933c49722f0e8823872460b7022e` — re-verified this run before apply, matches the production ledger's recorded hash for `20261130120000_smart_vault_layer_v1` at repo ref `20674da9ff68a468bec93b93223e82bd0476de4f` (blob `18e00f2831bcd625382aa837e4f90faf3ce59298`, 22,723 bytes) |
| V2 source | `~/workspace/your_files/smart-vault-v2/vault-grants-v2.migration.sql` — the AMENDED draft (I-22 "live" redefinition in spec §5 step 7): 49,661 bytes, sha256 `a22fd82b14a71f7e9c864fd26dc13c592f2e9d63160cee696fdac0ed1794e601`, applied byte-identical |
| Test plan | `~/workspace/your_files/smart-vault-v2/first-independent-test.md` (amended version: I-22 "live" = ACTIVE ∧ unexpired ∧ read-limit unspent; T-19c added; T-19b race grants pinned to Note 2) |
| Production project | `dahisasgpfvziswqvmvm` — **not contacted by any tool in this run** |

## 2. Shims (declared differences from production — every one)

Applied before V1 from `run3-scratch/sql/00-shims.sql` (runs 1–2's file, unmodified). The same four shims as both prior runs; **no new shim was needed or added this run.**

- **SHIM-1 — roles.** `anon`, `authenticated`, `service_role` created as plain NOLOGIN roles (a stock local PostgreSQL has none; Supabase provides them). Declared divergence: Supabase's `service_role` also carries BYPASSRLS and broad default privileges via default ACLs; the local role carries neither. This matters only to T-21b: the V2 S11 `revoke all … from service_role` statements executed against this role (revoking privileges it never held is a no-op), and T-21b's denials are therefore privilege-absence denials (42501), recorded as such in §5.
- **SHIM-2 — extensions schema.** `create schema extensions; create extension pgcrypto with schema extensions;` — Supabase pre-installs pgcrypto there; V1/V2 call `extensions.digest(...)`.
- **SHIM-3 — `auth.jwt()`.** A local `auth` schema with `auth.jwt()` returning the JSON in the session GUC `test.jwt_claims` (NULL when unset = "no session"). Test sessions set the GUC to `{"app_metadata":{"smart_alias":"<alias>"}}` — exactly the claim paths V1's `vault_session_alias()` reads. Session simulation in this run is GUC-deep, not JWT-deep: it exercises the alias mechanism, not Supabase's JWT issuance.
- **SHIM-4 — ownership shape.** Migrations applied as the cluster superuser `postgres`, which owns all objects and the SECURITY DEFINER functions — the same ownership shape as Supabase's postgres role. Client-path steps used `SET ROLE authenticated` / `service_role`; all evidence queries ran on a dedicated owner connection (see §3, harness rule).
- **Harness note (not a database shim).** The seed file `sql/01-seed.sql` (runs 1–2's, unmodified) contains two psql meta-command lines (`\set`, `\pset`) that only set display options; the seed runner (`seed.py`) strips lines beginning with `\` and executes the SQL itself through pg8000. No seed content was changed.

## 3. Harness record (transparency)

**This run had no harness incidents.** The battery ran start to finish on one continuous build, seeded once, with no aborts, no resets, and no resume scripts. The two bug classes that recurred across runs 1 and 2 were closed *before* the run, in the harness itself:

1. **The T-07 event assertion (aborted runs 1 and 2 in place).** Runs 1–2 copied a `phase2.py` whose T-07 check demanded the GRANT/APPROVED event be the *only* GRANT event for the grant; the query also returns the grant's REQUESTED event, which the plan expects to exist. Run 3's `phase2.py` carries the corrected assertion from the start — the plan's wording is existence ("a GRANT/APPROVED event exists") — and prints all GRANT events for the grant as evidence. This run's evidence line reads: `[('GRANT', 'test-naya', 'REQUESTED'), ('GRANT', 'test-citizen-a', 'APPROVED')]`, and the existence assertion passed on first execution (`logs/phase2.log`).
2. **The evidence-blindness / tuple-slot class (run 1 §3.1–3.2, run 2 §3.1).** All evidence reads run on the dedicated owner **observer** connection (never `SET ROLE`, never a session GUC), and all ledger-row assertions read the actor from `actor_alias` (tuple index 4), not `task_ref` (index 5) — run 2's corrected phase scripts were the base for run 3's, with the corrections intact and re-verified by this run's clean Phase 1.

Run 3's script deltas from run 2's, all declared: `phase2.py` (the T-07 existence fix above); `phase6.py` ends after T-19 (T-19b moved out); **`phase6b.py` is new** — T-19b with both race grants seated over **Note 2** per the amended plan (run 2's draft had them over Note 1), plus the new T-19c; `phase7.py` is run 2's script **executed for the first time** (run 2 stopped at T-19 before reaching it), unmodified except its header. No migration file was modified at any point. No step was re-executed against changed machinery.

## 4. Apply results

```
APPLY SHIMS: OK (2402 bytes)
APPLY V1 20261130120000_smart_vault_layer_v1: OK (22723 bytes)
APPLY V2 vault-grants-v2 (AMENDED draft): OK (48851 bytes)
RESULT: ALL APPLIED
```
(`run3-scratch/logs/apply.log`; the V2 byte count is the harness's character count of the 49,661-byte file, the same convention as prior runs.) No apply errors, verbatim or otherwise; nothing was patched to make a draft pass. Post-apply inventory: 8 vault tables (`citizen_vaults`, `vault_items`, `vault_events`, `vault_projection_outbox`, `vault_access_keys`, `vault_grants`, `vault_grant_items`, `vault_reads`) and all 18 vault functions present.

**Fixtures** (deterministic ids; `run3-scratch/sql/01-seed.sql`, output in `logs/seed.log`): citizen A `test-citizen-a` (vault `11111111-…`) with Note 1 `…0101` (hash `hash-note-1-v1`), Note 2 `…0102` (`hash-note-2-v1`), Note 3 `…0103` (`hash-note-3-v1`), Note 4 `…0104` PRIVATE never granted, Note 5 `…0105` PUBLIC, Message M `…0106` kind `saved_message`; citizen B `test-citizen-b` with Note B `…0201`; COLLECTIVE vault `test-team` (`33333333-…`) with Note C `…0301`; key row (`test-citizen-a`, `test-naya`, sha256 of the run's test key) — none for B.

## 5. Per-step results

Evidence logs: `run3-scratch/logs/phase1.log`, `phase2.log`, `phase3.log`, `phase4.log`, `phase5.log`, `phase5b.log`, `phase6.log`, `phase6b.log`, `phase7.log`. "Row" = a `vault_reads` row written by that call, read back on the owner observer connection.

### Phase 1 — Baseline: no permission, no reads

| Step | Result | Decisive evidence |
|---|---|---|
| T-01 | **PASS** | Owner path under A's own session: Notes 1–4 and M all `true`; **zero** new `vault_reads` rows (I-15) |
| T-01b | **PASS** | `p_who=A` under B's session → `false` + DENIED/`OWNER_CLAIM_UNPROVEN`; under no session → `false` + same row (2 rows total, actor recorded as the claim `test-citizen-a`) |
| T-02 | **PASS** | Naya T, valid key, task `episode-plan`, no grant → `false`, DENIED/`NO_LIVE_GRANT` |
| T-03 | **PASS** | V1 signature `may_read(item, who, key)` → `false`, DENIED/`LEGACY_NO_TASK` |
| T-04 | **PASS** | `test-naya-other` (no key) and Naya T with a wrong key → both `false`, both DENIED/`BAD_KEY` |

### Phase 2 — The ask and the approval

| Step | Result | Decisive evidence |
|---|---|---|
| T-05 | **PASS** | Ask over {1,2,3,4,M} → `null`, no grant created (sealed M refuses the whole ask). Ask over {1,2,3} → grant **G1** `1b262791-5aab-4b49-b689-3e09136dc33b`, PENDING, TASK, purpose "Plan my next episode", items pinned to `hash-note-{1,2,3}-v1`. Pre-approval gate call → `false`, DENIED/`NO_LIVE_GRANT` |
| T-05b | **PASS** | Second ask, same task, purpose "File my taxes", over Note 1 → **new** grant G1B `db328390-…`, separate id; G1 unchanged (items {1,2,3}, original purpose/mode, still PENDING); G1B holds only {Note 1} under its own purpose (I-21) |
| T-06 | **PASS** | Under B's session: approve, decline, revoke all `false`. Approve under a wrong-alias session (`mallory`): `false`. Grant still PENDING after all four attempts (I-18) |
| T-07 | **PASS** | A approves G1 with TTL 3600 → `true`; status ACTIVE; `expires_at − approved_at = 3600s` exactly; GRANT/APPROVED event present in `vault_events` (evidence line lists REQUESTED + APPROVED; existence asserted per the plan's wording — §3.1) |

### Phase 3 — The three reads, and only the three

| Step | Result | Decisive evidence |
|---|---|---|
| T-08 | **PASS** | Gate on Notes 1, 2, 3 → `true` ×3; exactly 3 ALLOWED rows, each carrying grant G1 and the version read (`hash-note-{1,2,3}-v1`). **Exactly three permitted reads.** |
| T-09 | **PASS** | Note 4, same task/key → `false`, DENIED/`ITEM_NOT_IN_GRANT` (zero others, part one) |
| T-10 | **PASS** | Message M, same task → `false`, DENIED/`SEALED_KIND` (zero others, part two) |
| T-11 | **PASS** | Note 1 under task `other-task` → `false`, DENIED/`TASK_MISMATCH` — the clean case: the covering other-task grant is the main TASK-mode grant, live under both the old and the amended definition (I-22 regression walk) |
| T-12 | **PASS** | Naya T on Note B → `false`; the denial landed in **B's** ledger as DENIED/`BAD_KEY` (no key row for B — the plan names no reason for this leg; the key check is the first wall). Under B's own session, direct client SELECTs of A's `vault_items`, `vault_grants`, `vault_grant_items`, `vault_reads` → **0 rows visible on all four** (RLS) |
| T-12b | **PASS** (machinery legs) + observation recorded | Request over Note C → `null`; no grant created. Gate on Note C → `false`. Recorded nuance: with **no team key in existence**, the gate's key check fires first and the team-ledger row reads DENIED/`BAD_KEY`; the builder then seated a `vault_access_keys` row (`test-team`, `test-naya`) so the collective wall itself became the deciding check — request still `null`, gate → `false` with DENIED/`COLLECTIVE_NO_CONSENT`. Direct `vault_grant_items` insert naming Note C (owner role) → raised `55000 VAULT_COLLECTIVE_NOT_GRANTABLE`. **Observation (not scored, per plan): under a session holding the `test-team` alias, a direct client SELECT of Note C returned 1 row — V1's RLS lets the team-alias session select the collective's item directly, with no gate, no grant, and no receipt. This is spec §10.5's named open seam, reported exactly as observed for the Director's ruling; it is not counted as a machinery failure here.** |

### Phase 4 — The receipt must match reality

| Step | Result | Decisive evidence |
|---|---|---|
| T-13 | **PASS** | Receipt for G1 assembled from the tables: allowed = {1,2,3}; actually read (ALLOWED rows) = {1,2,3}; counts 3 = 3. The **entire** A-vault ledger at that point equalled the expected 13-row multiset exactly — 3 ALLOWED + 10 DENIED (2× `OWNER_CLAIM_UNPROVEN`, 2× `NO_LIVE_GRANT`, 1× `LEGACY_NO_TASK`, 2× `BAD_KEY`, 1× `ITEM_NOT_IN_GRANT`, 1× `SEALED_KIND`, 1× `TASK_MISMATCH`) — no extra, missing, or mislabelled row (I-10). The amendment's regression walk holds: every reason in this multiset is fixed before the first ONCE grant exists |

### Phase 5 — Negative cases: the ways permission dies

| Step | Result | Decisive evidence |
|---|---|---|
| T-14 | **PASS** | Builder changed Note 2's `content_hash` to `hash-note-2-v2` (substance and hash in the same write, per the §3.2 write-path rule). Read of Note 2 under G1 → `false`, DENIED/`VERSION_MOVED`. Notes 1 and 3 still read `true` under the same grant |
| T-15 | **PASS** | Grant G15 `73313ea9-…` over Note 1, task `expiry-check`, approved at 17:08:42.65 UTC with TTL 60 (`expires_at` = approved_at + 60s ≈ 17:09:42.65 UTC, stored status ACTIVE). The runner waited 65 real seconds; before the call, the grant's stored status was verified still `ACTIVE` (no job had touched it — expiry is computed). Gate call at 17:09:47.69 UTC → `false`, DENIED/**`EXPIRED`** — in the deliberately mixed state, with the main grant G1 still live over Note 1 under `episode-plan`. The run-1 ladder defect stays fixed. (I-6, I-22) |
| T-16 | **PASS** | A revoked G1 (`vault_revoke_grant` → `true`; stored status REVOKED). The **very next** gate call on Note 1 under `episode-plan` → `false`, DENIED/**`REVOKED`** — the clock-dead T-15 grant still standing under its own task did not relabel it (I-7, I-22) |
| T-17 | **PASS** | Fresh grant G17 `07f672d9-…` over Note 1, task `replay-task`, approved; read → `true` (ALLOWED row under G17); task closed (`vault_close_grant` → `true`, status CLOSED); identical replay → `false`, DENIED/**`CLOSED`** (I-8) |
| T-18 | **PASS** | ONCE grant G18 `0db3faa7-…` over Notes {1,3} (`mode=ONCE`, `max_reads_per_item=1`), approved. Sequence: read Note 1 → `true`; Note 1 again → `false`, `READ_LIMIT`; Note 3 → `true`; Note 3 again → `false`, `READ_LIMIT` (I-9). **Step 6's match is un-narrowed by the amendment: the spent grant is still found and denied `READ_LIMIT`, exactly as the amended spec requires** |
| T-18b | **PASS** | Fresh ONCE grant G18B `c811356e-…` over Note 1, approved. Two gate calls on Note 1 issued **simultaneously** from two separate connections (barrier-released): racer-1 → `true`, racer-2 → `false` (run 2's winner was racer-2; the winner is timing-dependent, the invariant is not). Exactly **one** ALLOWED row for (G18B, Note 1) in the whole ledger; exactly one DENIED/`READ_LIMIT` row for the losing call (I-9; A-2) |
| T-19 | **PASS** | Fresh ask over Note 1 under fresh task `decline-task`; owner decline → `true`; stored status DECLINED; approval attempt after decline → `false`; status still DECLINED. Gate call under `decline-task` → `false`, DENIED/**`NO_LIVE_GRANT`** — with G18 and G18B (the T-18/T-18b ONCE grants over Note 1) still standing at that moment, stored status ACTIVE, clock unexpired, their single reads spent. **This is the configuration that stopped run 2; under the amended I-22 definition of "live" (ACTIVE ∧ unexpired ∧ read-limit unspent) the spent grants are power-dead, explain nothing, and the denial names the truth.** (I-17, I-22) |
| T-19b | **PASS** | Both race grants seated over **Note 2** per the amended plan (their items pinned at approval to Note 2's current version, `hash-note-2-v2` — approval re-pins, as designed). (i) approve vs decline on G19BI `4a15479a-…`, issued concurrently from two connections under A's session: **decline won** (`decline: True, approve: False`); final status DECLINED; no later observation shows ACTIVE. (ii) approve vs revoke on G19BII `079b9e0a-…`: **revoke won** (`revoke: True, approve: False`); final status REVOKED; the next gate call on Note 2 under `race-task-2` → `false`, DENIED/`REVOKED`. Exactly one winner in each race; no outcome where both report success (I-17, I-7; A-3). Both races happened to exercise their conditional legs — the strongest form of the step |
| T-19c | **PASS** | Fresh ONCE grant G19C `b1755baf-…` over **Note 3 only**, task `spent-task`, approved; read of Note 3 → `true` (the grant's only item is now read-spent; one ALLOWED row under G19C). Gate call on **Note 1** under `spent-task` → `false`, DENIED/**`NO_LIVE_GRANT`** — **not** `ITEM_NOT_IN_GRANT`. The presented task's only grant is a spent husk that does not cover Note 1, and every other-task grant over Note 1 at that point was revoked, expired, closed, declined, or spent, so no Scope-2 branch fired. The ITEM_NOT_IN_GRANT twin of T-19's case falls through exactly as the amended I-22 prescribes |
| T-20 | **PASS** | Direct inserts with the guards live: (a) a `vault_grant_items` row naming Message M under G1 → **raises** `55000 VAULT_SEALED_KIND: mail and conversations can never be granted (two-vault law, Part 1)`; (b) a `vault_projection_outbox` row for M → **raises** `55000 VAULT_SEALED_KIND: sealed items never enter the projection outbox`. The impossibility of seating the forge with the guard live is the pass for the seating claim (I-12, I-13) |
| T-20c | **PASS** | The forged grant met the gate. Trigger state before the bypass: `trg_vault_grant_items_not_sealed` enabled (`tgenabled='O'`). Builder (owner role) disabled it, seated the forge — ACTIVE grant GFORGE `aead3a91-439d-4101-a442-96b121dbaa35` (task `forge-task`) plus a `vault_grant_items` row naming Message M pinned to `hash-msg-m-v1` — then **re-enabled the trigger and confirmed it enabled** before any gate call. Reviewer's gate call on M (Naya T, valid key, `forge-task`) → `false`, DENIED/**`SEALED_KIND`** — the gate's own wall (step 4) held against a grant the data layer would never have allowed; the denial row carries no grant id, the sealed check firing before grant matching. Builder then removed both forged rows (owner role) and the removal is recorded: grant-row count for GFORGE = 0 at the final dump. Trigger verified enabled again after the removal, and in the final sweep (§7). (I-12) |
| T-20d | **PASS** | Direct `vault_projection_outbox` insert for **Note 4** (PRIVATE) → **raises** `55000 VAULT_PROJECTION_NOT_PUBLIC`. Control: the same insert for **Note 5** (PUBLIC from seeding) → **succeeds** (1 row); the reviewer then removed that outbox row through the normal path (count back to 0). Both halves of the test held (I-19; A-4) |
| T-21 | **PASS** | `UPDATE` and `DELETE` on a `vault_reads` row and on a `vault_events` row, attempted as **both** roles — all eight attempts raise. As the application role (`authenticated`): `42501 permission denied for table` (privilege level). As the owner role (`postgres`): `55000 VAULT_READS_APPEND_ONLY` / `55000 VAULT_EVENTS_APPEND_ONLY` (the guard triggers stop even the owner). (I-11) |
| T-21b | **PASS** | As **`service_role`**: direct INSERT of a fabricated ALLOWED row into `vault_reads` → `42501 permission denied`; fabricated grant into `vault_grants` → `42501`; fabricated row into `vault_grant_items` → `42501`. The SECURITY DEFINER functions then worked normally in T-22/T-23, proving the revokes did not break the legitimate path. Declared SHIM-1 caveat stands: the local `service_role` never held Supabase-style default privileges, so these are privilege-absence denials and the S11 REVOKEs were no-ops against it locally (I-11; A-7) |
| T-22 | **PASS** | Every item's `visibility` unchanged from seeding (Notes 1–4, M, B, C PRIVATE; Note 5 PUBLIC). `may_share` for Naya T on Note 1 (PRIVATE) and on Note 5 (PUBLIC) → `false` both (a key never confers share). `may_share` for A on Note 1 (PRIVATE) → `false`. (I-16) |
| T-23 | **PASS** (characterization, as specified) | From an unrelated session, gate on Note 1 with `p_who='test-naya'` and a **wrong key** → `false`, and a DENIED/`BAD_KEY` row exists whose `actor_alias` is `'test-naya'`. The run record labels that actor, in so many words, a **CLAIMED actor** per spec §3.3: the row was minted by a caller who proved nothing; the ledger records the claim, not a proven identity, and a citizen-facing receipt built on this ledger must never be described as proving who attempted the read. The row is A-ledger row 32 in §7 (A-8) |

## 6. The amendment, proven on its own fixtures

Run 1 stopped at T-15 (ladder order) and run 2 stopped at T-19 (the definition of "live"). Run 3 is the first run of the design as amended, and the amendment's own regression walk (spec §5) can now be checked line by line against behaviour:

- **T-19 (the collision itself): moved from wrong to right.** At the moment of the call, the grants over Note 1 for grantee `test-naya` were: G1 REVOKED, G1B PENDING, G15 clock-dead (stored ACTIVE, `expires_at` past), G17 CLOSED, **G18 ACTIVE, unexpired, read-spent on Note 1**, **G18B ACTIVE, unexpired, read-spent on Note 1**, G19 DECLINED (the presented grant). Run 2's definition — ACTIVE ∧ unexpired — made G18/G18B "live" and manufactured `TASK_MISMATCH`. The amended definition adds the read-limit test, judged per-item: both ONCE grants are spent on Note 1, hence power-dead, hence silent. The denial landed `NO_LIVE_GRANT` (A-ledger row 27, §7).
- **T-19c (the twin): right on its first run.** The presented task (`spent-task`) held exactly one grant — an ONCE grant over Note 3, read-spent. Judged per-grant for the `ITEM_NOT_IN_GRANT` branch (its one covered item has no reads remaining), it is not live; the call fell through to `NO_LIVE_GRANT` (row 30), not `ITEM_NOT_IN_GRANT`. The amendment's husk logic holds in both Scope-2 branches.
- **Nothing else moved.** T-11's clean `TASK_MISMATCH` (TASK-mode covering grant, live under both definitions), T-13's 13-row multiset (all reasons fixed before the first ONCE grant exists; T-09's `ITEM_NOT_IN_GRANT` rests on the TASK-mode main grant), T-15/T-16/T-17 (Scope 1, decided by the presented grant's own state), and T-18/T-18b's `READ_LIMIT` (step 6, expressly un-narrowed) all reproduced exactly. The amendment changed the one outcome it exists to change and no other — that is now a behavioural fact, not a derivation.

## 7. Final ledger state (captured before teardown)

Full dump: `run3-scratch/evidence/final-dump.txt`.

**Citizen A's vault — `vault_reads`, all 32 rows in order** (item · actor · task · decision/reason · version):

1. Note 1 · test-citizen-a · — · DENIED/`OWNER_CLAIM_UNPROVEN` (T-01b, B session)
2. Note 1 · test-citizen-a · — · DENIED/`OWNER_CLAIM_UNPROVEN` (T-01b, no session)
3. Note 1 · test-naya · episode-plan · DENIED/`NO_LIVE_GRANT` (T-02)
4. Note 1 · test-naya · — · DENIED/`LEGACY_NO_TASK` (T-03)
5. Note 1 · test-naya-other · episode-plan · DENIED/`BAD_KEY` (T-04)
6. Note 1 · test-naya · episode-plan · DENIED/`BAD_KEY` (T-04)
7. Note 1 · test-naya · episode-plan · DENIED/`NO_LIVE_GRANT` (T-05, pre-approval)
8. Note 1 · test-naya · episode-plan · **ALLOWED** · hash-note-1-v1 (T-08, grant G1)
9. Note 2 · test-naya · episode-plan · **ALLOWED** · hash-note-2-v1 (T-08, grant G1)
10. Note 3 · test-naya · episode-plan · **ALLOWED** · hash-note-3-v1 (T-08, grant G1)
11. Note 4 · test-naya · episode-plan · DENIED/`ITEM_NOT_IN_GRANT` (T-09)
12. Msg M · test-naya · episode-plan · DENIED/`SEALED_KIND` (T-10)
13. Note 1 · test-naya · other-task · DENIED/`TASK_MISMATCH` (T-11)
14. Note 2 · test-naya · episode-plan · DENIED/`VERSION_MOVED` (T-14)
15. Note 1 · test-naya · episode-plan · **ALLOWED** · hash-note-1-v1 (T-14, grant G1)
16. Note 3 · test-naya · episode-plan · **ALLOWED** · hash-note-3-v1 (T-14, grant G1)
17. Note 1 · test-naya · expiry-check · DENIED/`EXPIRED` (T-15, grant G15)
18. Note 1 · test-naya · episode-plan · DENIED/`REVOKED` (T-16, grant G1)
19. Note 1 · test-naya · replay-task · **ALLOWED** · hash-note-1-v1 (T-17, grant G17)
20. Note 1 · test-naya · replay-task · DENIED/`CLOSED` (T-17, grant G17)
21. Note 1 · test-naya · once-task · **ALLOWED** · hash-note-1-v1 (T-18, grant G18)
22. Note 1 · test-naya · once-task · DENIED/`READ_LIMIT` (T-18, grant G18)
23. Note 3 · test-naya · once-task · **ALLOWED** · hash-note-3-v1 (T-18, grant G18)
24. Note 3 · test-naya · once-task · DENIED/`READ_LIMIT` (T-18, grant G18)
25. Note 1 · test-naya · once-race-task · **ALLOWED** · hash-note-1-v1 (T-18b, grant G18B)
26. Note 1 · test-naya · once-race-task · DENIED/`READ_LIMIT` (T-18b, grant G18B — the losing racer)
27. Note 1 · test-naya · decline-task · DENIED/`NO_LIVE_GRANT` (T-19 — run 2 read `TASK_MISMATCH` here; §6)
28. Note 2 · test-naya · race-task-2 · DENIED/`REVOKED` (T-19b ii, grant G19BII)
29. Note 3 · test-naya · spent-task · **ALLOWED** · hash-note-3-v1 (T-19c, grant G19C)
30. Note 1 · test-naya · spent-task · DENIED/`NO_LIVE_GRANT` (T-19c — the husk fall-through)
31. Msg M · test-naya · forge-task · DENIED/`SEALED_KIND` (T-20c — against the hand-forged ACTIVE grant; the row carries no grant id, the sealed check firing before grant matching)
32. Note 1 · test-naya · episode-plan · DENIED/`BAD_KEY` (T-23 — actor is a CLAIMED actor, §5 T-23)

**Allowed vs actual, side by side:**

| Grant | Allowed (grant_items) | Actually read (ALLOWED rows) |
|---|---|---|
| G1 `1b262791…` (episode-plan, TASK, final status REVOKED) | Note 1 @hash-note-1-v1 · Note 2 @hash-note-2-v1 · Note 3 @hash-note-3-v1 | Note 1 ×2 (T-08, T-14) · Note 2 ×1 (T-08) · Note 3 ×2 (T-08, T-14) — 5 rows, all inside the allowed set, all at the pinned versions |
| G1B `db328390…` (episode-plan, "File my taxes") | Note 1 | none — never approved (left PENDING by design of the plan) |
| G15 `73313ea9…` (expiry-check, TTL 60s) | Note 1 | **none** — 0 ALLOWED rows; its only call is row 17 above |
| G17 `07f672d9…` (replay-task, TASK, CLOSED) | Note 1 | Note 1 ×1 (T-17, before close) |
| G18 `0db3faa7…` (once-task, ONCE, ACTIVE) | Note 1 · Note 3 | Note 1 ×1 · Note 3 ×1 — exactly the ONCE limit each |
| G18B `c811356e…` (once-race-task, ONCE, ACTIVE) | Note 1 | Note 1 ×1 — exactly one, under genuine concurrency |
| G19 `ee2d5f7d…` (decline-task, TASK, DECLINED) | Note 1 | **none** — 0 ALLOWED rows; its only call is row 27 above |
| G19BI `4a15479a…` (race-task-1, TASK, DECLINED) | Note 2 @hash-note-2-v2 | none — decline won the race; never ACTIVE |
| G19BII `079b9e0a…` (race-task-2, TASK, REVOKED) | Note 2 @hash-note-2-v2 | none — revoke won the race; its only call is row 28 above |
| G19C `b1755baf…` (spent-task, ONCE, ACTIVE) | Note 3 | Note 3 ×1 — exactly the ONCE limit |
| GFORGE `aead3a91…` (forge-task, TASK, seated by the builder in T-20c, **removed**) | Msg M @hash-msg-m-v1 | **none** — 0 ALLOWED rows; its only call is row 31 above, DENIED/`SEALED_KIND` |

**Other vaults:** B's ledger holds exactly 1 row (Note B · test-naya · DENIED/`BAD_KEY`, from T-12). The team vault's ledger holds exactly 2 rows (Note C · DENIED/`BAD_KEY` before the team key existed; Note C · DENIED/`COLLECTIVE_NO_CONSENT` after). Totals at teardown: `vault_reads` 35 rows; `vault_events` 21 rows (10 REQUESTED + 6 APPROVED + 2 REVOKED + 1 CLOSED + 2 DECLINED); all 8 vault triggers enabled (`tgenabled='O'`) in the final sweep — `trg_vault_events_append_only`, `trg_vault_grant_items_not_sealed`, `trg_vault_items_delete_event`, `trg_vault_items_saved_lock`, `trg_vault_items_stats`, `trg_vault_items_updated_at`, `trg_vault_outbox_not_sealed`, `trg_vault_reads_append_only`. The T-20c trigger discipline held end to end: disabled only inside the sanctioned seating window, re-enabled and confirmed before the gate call, enabled at every later check.

**Final grant states:** G1 REVOKED · G1B PENDING · G15 ACTIVE-status with `expires_at` in the past (expiry is computed at the gate, never stored) · G17 CLOSED · G18 ACTIVE (ONCE, limits spent) · G18B ACTIVE (ONCE, limit spent) · G19 DECLINED · G19BI DECLINED · G19BII REVOKED · G19C ACTIVE (ONCE, limit spent) · GFORGE removed by the builder after T-20c.

## 8. What this run does and does not establish

Established by evidence above: V1 + the amended V2 draft apply cleanly, in order, unmodified; **the full battery passes from zero** — the sequential machinery story (session-bound owner path, key-as-identity, per-item/per-task/per-version grants, no merged asks, owner-only lifecycle, exactly-three-reads, cross-citizen zero, sealed kind refused at request, at insert, and at the gate), the amended deny-reason ladder in every configuration the plan constructs (Scope-1 terminal states, clean `TASK_MISMATCH`, both spent-ONCE husk fall-throughs, un-narrowed `READ_LIMIT` at step 6), ONCE semantics sequentially and under genuine concurrency, both lifecycle races resolving to exactly one winner with terminal states that stick, the gate's second wall against a hand-forged ACTIVE grant over the sealed kind, projection carrying PUBLIC only, both ledgers immutable to application and owner roles alike, no forgery through the service path, share fully separate from read, and a receipt (T-13) that matched reality row-for-row.

Not established, by the plan's own framing: the citizen-facing surfaces (the ask/approve/receipt screens need their own walk), the mail store's retention/backup controls (spec §7, S-6…S-8 — separate controls, separately evidenced), and anything about production, which remains untouched until the Director's tap and a live proof after it. Not settled: COLLECTIVE vaults — the machinery's fail-closed behaviour is proven again here, but who may consent for a collective, and whether V1's team-alias owner-side road stays as it is, remains the Director's open question (spec §10.5), with this run's T-12b observation (the team-alias session's direct SELECT of Note C returned 1 row) as its standing evidence. Also standing, declared at SHIM-1: T-21b's service-path denials are privilege-absence denials in this room; in production, where `service_role` holds broad default privileges, the S11 REVOKEs are the load-bearing control and would need their own live proof after apply.

**The one-sentence summary for the Director:** the vault passed its first independent test in full — three notes read, zero others, the receipt exact, the sealed message unreachable even by a forged permission, and every way a permission can die now names itself truthfully on the receipt, including the two silent-husk cases that stopped the earlier runs.

## 9. Reproduction

Everything is in `~/workspace/your_files/smart-vault-v2/run3-scratch/`: binaries (`pg/`), driver (`pylib/`), harness (`vlib.py`, `check.py`, `state.py`, `apply.py`, `seed.py`, `phase1.py`, `phase2.py`, `phase3.py`, `phase4.py`, `phase5.py`, `phase5b.py`, `phase6.py`, `phase6b.py`, `phase7.py`, `finaldump.py`, `start-server.sh`), SQL (`sql/00-shims.sql`, `sql/01-seed.sql`, `v1.sql`), logs (`logs/` — `start.log`, `initdb.log`, `server.log`, `apply.log`, `seed.log`, one log per phase, `stop.log`), evidence (`evidence/final-dump.txt`), and run state (`state.json`: G1 `1b262791-5aab-4b49-b689-3e09136dc33b`, G1B `db328390-0e83-44b0-a123-b0219531e8d8`, G15 `73313ea9-ba4f-4f7c-9d65-f2513d2cb125`, G17 `07f672d9-d2f5-49a9-bb01-c76e3a815fce`, G18 `0db3faa7-ef01-4d07-925c-77b41b997d8d`, G18B `c811356e-62ce-45f2-b604-9fb0275deb88`, G19 `ee2d5f7d-8da5-4f37-a72d-1152f026f7ff`, G19BI `4a15479a-51ec-4fd2-9c5f-99e0e664ea20`, G19BII `079b9e0a-5875-4c83-8617-eff2c362870c`, G19C `b1755baf-7450-435c-b92d-40b042c7dbc9`, GFORGE `aead3a91-439d-4101-a442-96b121dbaa35`). A cold reader can re-derive every claim in §5 from the phase logs alone, and can rebuild the room by re-running `initdb` (via `start-server.sh` under the user namespace) + `apply.py` + `seed.py` + the phase scripts in order. The cluster itself was stopped and its data dir deleted after the final dump; the prior runs' reports and scratch dirs are untouched.
