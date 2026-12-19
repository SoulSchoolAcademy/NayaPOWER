# Smart Vault V2 — Isolated Build + First Independent Test: Run Report 2 (Step-3 Re-Run)

**Date:** 2026-12-19 (run executed 16:59–17:01 UTC, on the second build; see §3)
**Runner:** isolated-build seat (step 3, re-run). The reviewer assertions were executed from the revised `first-independent-test.md` as written; the runner did not author the migrations.
**Target:** a disposable PostgreSQL 16.16 cluster inside `~/workspace/your_files/smart-vault-v2/run2-scratch/` (unix socket in the scratch dir, port 55441, no TCP listener). **Production was never connected to, read, or touched. `sb-api` was not used in this run.** The cluster was torn down and its data dir deleted after evidence capture; everything needed to re-verify is preserved in `run2-scratch/` (scripts, logs, evidence dumps, binaries).

## Verdict (in the plan's own pass criteria)

**THE TEST FAILS — stopped at T-19 under the plan's stop rule.** Run 1 stopped at T-15 on the deny-reason ladder; the ladder fix is **verified** by this run: T-15 now ledgers `EXPIRED` in the deliberately mixed state, and T-16 (`REVOKED`), T-17 (`CLOSED`) and T-11 (clean `TASK_MISMATCH`) all name the presented grant's own state exactly as I-22 requires. Every step through T-18b passed, including the heart of the study's test (T-08: exactly three ALLOWED reads of exactly Notes {1,2,3}; T-13: the receipt matched reality row-for-row) and the new concurrency leg T-18b (ONCE held under genuinely concurrent sessions: exactly one ALLOWED row). At T-19 the gate **denied** the read and **ledgered** the denial, and the declined grant conferred nothing — but the denial's reason was `TASK_MISMATCH`, where the plan names `NO_LIVE_GRANT`. The evidence (§6) shows the gate's output follows I-22's letter and the ladder's code exactly: at the moment of the call, two live (ACTIVE, unexpired) grants for Note 1 stood under other tasks — the T-18/T-18b ONCE grants — and I-22's `TASK_MISMATCH` predicate is satisfied by any live other-task grant covering the item. The plan's T-19 expectation and I-22's letter therefore **collide in this configuration**; which of them is wrong is the design lane's call, and this report takes no position. Steps T-19b…T-23 were **not run** (stop rule) and are marked NOT RUN below — not passed, not failed.

Criterion-by-criterion:

| # | Plan pass criterion | Result |
|---|---|---|
| 1 | Exactly 3 ALLOWED reads in Phase 3, of exactly Notes {1,2,3}, under the one approved grant | **MET** (T-08 evidence) |
| 2 | Every other gate call returned false **and** left a DENIED row with the reason the plan names | **FAILED at T-19** (false + DENIED row present; reason `TASK_MISMATCH` ≠ named `NO_LIVE_GRANT`) |
| 3 | Receipt comparison (T-13) matches exactly | **MET** (13/13 rows, exact multiset) |
| 4 | Citizen B saw and reached nothing of A's (T-12) | **MET** |
| 5 | Message M never readable by any non-owner path; ungrantable, unprojectable (T-10, T-20, T-20c) | **PARTLY EVIDENCED** — T-10 MET; T-20/T-20c NOT RUN (stop at T-19) |
| 6 | Production never connected to | **MET** (isolated socket-only cluster; stated here and in §1) |
| 7 | Cross-check additions behaved as specified (T-01b, T-05b, T-06, T-12b, T-18b, T-19b, T-20d, T-21b, T-23) | **PARTLY EVIDENCED** — T-01b, T-05b, T-06, T-12b, T-18b MET; T-19b, T-20d, T-21b, T-23 NOT RUN |
| 8 | COLLECTIVE direct-SELECT observation (T-12b) reported exactly as observed | **MET** — see §5, T-12b observation |

---

## 1. Environment and provenance

| Item | Value |
|---|---|
| PostgreSQL | 16.16 (binaries: `io.zonky.test.postgres:embedded-postgres-binaries-linux-amd64:16.16.0`, copied from run 1's preserved `run-scratch/pg/` into `run2-scratch/pg/`; the distribution ships server binaries only — no `psql`) |
| Client | Python 3.12 + pg8000 1.31.8 (pure-Python driver, copied from run 1's `run-scratch/pylib/`); all steps executed and evidenced through it |
| Execution user | server processes ran as uid 100 inside a user namespace (`unshare --map-user=100 --map-group=100`): the sandbox is root-only and PostgreSQL refuses to run as root; data dir lived only inside `run2-scratch/` |
| Cluster | `initdb -U postgres --auth=trust -E UTF8 --no-locale`; unix socket only (`listen_addresses=` empty), port 55441, socket dir `run2-scratch/sock/` |
| V1 source | run 1's pinned copy (`run-scratch/v1.sql`), copied to `run2-scratch/v1.sql`; sha256 `e63883d9a0015278545c2b937c8712fc8ef0933c49722f0e8823872460b7022e` — re-verified this run, matches the production ledger's recorded hash for `20261130120000_smart_vault_layer_v1` at repo ref `20674da9ff68a468bec93b93223e82bd0476de4f` (blob `18e00f2831bcd625382aa837e4f90faf3ce59298`, 22,723 bytes) |
| V2 source | `~/workspace/your_files/smart-vault-v2/vault-grants-v2.migration.sql` — the REVISED (ladder-fixed) draft: 47,687 bytes, sha256 `d6bc7b29230d04e26d8070ff55b225918db9cc4014f73dd9902995a98cb735f4`, applied byte-identical |
| Test plan | `~/workspace/your_files/smart-vault-v2/first-independent-test.md` (revised version: T-15/T-16 mixed-state wording, I-22, T-19 fresh-task fixture) |
| Production project | `dahisasgpfvziswqvmvm` — **not contacted by any tool in this run** |

## 2. Shims (declared differences from production — every one)

Applied before V1 from `run2-scratch/sql/00-shims.sql` (run 1's file, unmodified):

- **SHIM-1 — roles.** `anon`, `authenticated`, `service_role` created as plain NOLOGIN roles (a stock local PostgreSQL has none; Supabase provides them). Declared divergence: Supabase's `service_role` also carries BYPASSRLS and broad default privileges via default ACLs; the local role carries neither. This matters only to T-21b, which was NOT RUN; the V2 S11 `revoke all … from service_role` statements executed against this role (revoking privileges it never held is a no-op).
- **SHIM-2 — extensions schema.** `create schema extensions; create extension pgcrypto with schema extensions;` — Supabase pre-installs pgcrypto there; V1/V2 call `extensions.digest(...)`.
- **SHIM-3 — `auth.jwt()`.** A local `auth` schema with `auth.jwt()` returning the JSON in the session GUC `test.jwt_claims` (NULL when unset = "no session"). Test sessions set the GUC to `{"app_metadata":{"smart_alias":"<alias>"}}` — exactly the claim paths V1's `vault_session_alias()` reads. Session simulation in this run is GUC-deep, not JWT-deep: it exercises the alias mechanism, not Supabase's JWT issuance.
- **SHIM-4 — ownership shape.** Migrations applied as the cluster superuser `postgres`, which owns all objects and the SECURITY DEFINER functions — the same ownership shape as Supabase's postgres role. Client-path steps used `SET ROLE authenticated` / prescribed sessions; all evidence queries ran on a dedicated owner connection (see §3, harness rule).
- **Harness note (not a database shim).** The seed file `sql/01-seed.sql` (run 1's, unmodified) contains two psql meta-command lines (`\set`, `\pset`) that only set display options; the run-2 seed runner (`seed.py`) strips lines beginning with `\` and executes the SQL itself through pg8000. No seed content was changed.

No new database shim was needed this run.

## 3. Harness incident log (transparency — the machinery was never the cause)

Two aborts were caused by the harness misreading correct machinery output. Both are the same incidents run 1 recorded in its §3 (its incidents 2 and 3), recurring because run 2 re-used run 1's phase scripts; run 1's corrected treatments were followed exactly. Each is recorded here so the verifier can weigh the evidence chain.

1. **First build, T-01b (aborted; cluster destroyed; battery restarted from zero).** The copied `phase1.py` carried run 1's known tuple-index bug: the assertion read the actor from the `task_ref` slot (index 5) instead of `actor_alias` (index 4). The printed actuals showed decision/reason exactly as specified, and a direct owner-connection query proved the machinery's row was exactly as the plan requires (`read_id 530ff1e4-7d20-487c-8057-46076ea2870e`, Note 1, actor `test-citizen-a`, DENIED / `OWNER_CLAIM_UNPROVEN`; preserved in `run2-scratch/logs/t01b-verify.log`, attempt log in `logs/phase1-attempt1.log`). Because this was the battery's first steps, the runner chose the cleanest remedy: the cluster was torn down, the three index bugs in `phase1.py` were corrected (T-01b, T-02, T-04 — all the same slot error), and the battery was restarted **from zero** on a fresh cluster. The database that produced §§5–7 is that second, single continuous V1+V2 build, seeded once.
2. **Second build, T-07 (assertion aborted in place; resumed).** The copied `phase2.py` demanded the GRANT/APPROVED event be the *only* GRANT event for the grant; the query also returned the grant's REQUESTED event, which the plan expects to exist. The plan's wording is existence ("a GRANT/APPROVED event exists"). The printed actuals (`logs/phase2.log`) showed both rows with the APPROVED row exactly as specified; the corrected existence assertion passed on the same data (`phase2_resume.py`, `logs/phase2-resume.log`). Assertions are read-only; the ledger was untouched.

No migration file was modified at any point. No step was re-executed against changed machinery.

## 4. Apply results

```
APPLY SHIMS: OK (2402 bytes)
APPLY V1 20261130120000_smart_vault_layer_v1: OK (22723 bytes)
APPLY V2 vault-grants-v2 (REVISED draft): OK (46884 bytes)
RESULT: ALL APPLIED
```
(`run2-scratch/logs/apply.log`, second build; byte counts for V2 are the harness's character count of the 47,687-byte file.) No apply errors, verbatim or otherwise; nothing was patched to make a draft pass. Post-apply inventory: 8 vault tables (`citizen_vaults`, `vault_items`, `vault_events`, `vault_projection_outbox`, `vault_access_keys`, `vault_grants`, `vault_grant_items`, `vault_reads`) and all 18 vault functions present.

**Fixtures** (deterministic ids; `run2-scratch/sql/01-seed.sql`, output in `logs/seed.log`): citizen A `test-citizen-a` (vault `11111111-…`) with Note 1 `…0101` (hash `hash-note-1-v1`), Note 2 `…0102` (`hash-note-2-v1`), Note 3 `…0103` (`hash-note-3-v1`), Note 4 `…0104` PRIVATE never granted, Note 5 `…0105` PUBLIC, Message M `…0106` kind `saved_message`; citizen B `test-citizen-b` with Note B `…0201`; COLLECTIVE vault `test-team` (`33333333-…`) with Note C `…0301`; key row (`test-citizen-a`, `test-naya`, sha256 of the run's test key) — none for B.

## 5. Per-step results

Evidence logs: `run2-scratch/logs/phase1.log`, `phase2.log`, `phase2-resume.log`, `phase3.log`, `phase4.log`, `phase5.log`, `phase5b.log`, `phase6.log`, and `logs/t19-evidence.log`. "Row" = a `vault_reads` row written by that call, read back on the owner observer connection.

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
| T-05 | **PASS** | Ask over {1,2,3,4,M} → `null`, no grant created (sealed M refuses the whole ask). Ask over {1,2,3} → grant **G1** `6f96dfbe-4ca9-4be3-b9e1-f076ca4d2f75`, PENDING, TASK, purpose "Plan my next episode", items pinned to `hash-note-{1,2,3}-v1`. Pre-approval gate call → `false`, DENIED/`NO_LIVE_GRANT` |
| T-05b | **PASS** | Second ask, same task, purpose "File my taxes", over Note 1 → **new** grant G1B `e1084958-…`, separate id; G1 unchanged (items {1,2,3}, original purpose/mode, still PENDING); G1B holds only {Note 1} under its own purpose (I-21) |
| T-06 | **PASS** | Under B's session: approve, decline, revoke all `false`. Approve under a wrong-alias session (`mallory`): `false`. Grant still PENDING after all four attempts (I-18) |
| T-07 | **PASS** (via the §3.2 existence-assertion resume) | A approves G1 with TTL 3600 → `true`; status ACTIVE; `expires_at − approved_at = 3600s` exactly; GRANT/APPROVED event present in `vault_events` |

### Phase 3 — The three reads, and only the three

| Step | Result | Decisive evidence |
|---|---|---|
| T-08 | **PASS** | Gate on Notes 1, 2, 3 → `true` ×3; exactly 3 ALLOWED rows, each carrying grant G1 and the version read (`hash-note-{1,2,3}-v1`). **Exactly three permitted reads.** |
| T-09 | **PASS** | Note 4, same task/key → `false`, DENIED/`ITEM_NOT_IN_GRANT` (zero others, part one) |
| T-10 | **PASS** | Message M, same task → `false`, DENIED/`SEALED_KIND` (zero others, part two) |
| T-11 | **PASS** | Note 1 under task `other-task` → `false`, DENIED/`TASK_MISMATCH` — the clean case: the only grant covering Note 1 was G1, live under `episode-plan` (I-22) |
| T-12 | **PASS** | Naya T on Note B → `false`; the denial landed in **B's** ledger as DENIED/`BAD_KEY` (no key row for B — the plan names no reason for this leg; the key check is the first wall). Under B's own session, direct client SELECTs of A's `vault_items`, `vault_grants`, `vault_grant_items`, `vault_reads` → **0 rows visible on all four** (RLS) |
| T-12b | **PASS** (machinery legs) + observation recorded | Request over Note C → `null`; no grant created. Gate on Note C → `false`. Recorded nuance: with **no team key in existence**, the gate's key check fires first and the team-ledger row reads DENIED/`BAD_KEY`; the builder then seated a `vault_access_keys` row (`test-team`, `test-naya`) so the collective wall itself became the deciding check — request still `null`, gate → `false` with DENIED/`COLLECTIVE_NO_CONSENT`. Direct `vault_grant_items` insert naming Note C (owner role) → raised `55000 VAULT_COLLECTIVE_NOT_GRANTABLE`. **Observation (not scored, per plan): under a session holding the `test-team` alias, a direct client SELECT of Note C returned 1 row — V1's RLS lets the team-alias session select the collective's item directly, with no gate, no grant, and no receipt. This is spec §10.5's named open seam, reported exactly as observed for the Director's ruling; it is not counted as a machinery failure here.** |

### Phase 4 — The receipt must match reality

| Step | Result | Decisive evidence |
|---|---|---|
| T-13 | **PASS** | Receipt for G1 assembled from the tables: allowed = {1,2,3}; actually read (ALLOWED rows) = {1,2,3}; counts 3 = 3. The **entire** A-vault ledger at that point equalled the expected 13-row multiset exactly — 3 ALLOWED + 10 DENIED (2× `OWNER_CLAIM_UNPROVEN`, 2× `NO_LIVE_GRANT`, 1× `LEGACY_NO_TASK`, 2× `BAD_KEY`, 1× `ITEM_NOT_IN_GRANT`, 1× `SEALED_KIND`, 1× `TASK_MISMATCH`) — no extra, missing, or mislabelled row (I-10) |

### Phase 5 — Negative cases: the ways permission dies

| Step | Result | Decisive evidence |
|---|---|---|
| T-14 | **PASS** | Builder changed Note 2's `content_hash` to `hash-note-2-v2` (substance and hash in the same write, per the §3.2 write-path rule). Read of Note 2 under G1 → `false`, DENIED/`VERSION_MOVED`. Notes 1 and 3 still read `true` under the same grant |
| T-15 | **PASS** | Grant G15 `23d46d0f-1942-4211-887d-11a8ebb4e7a5` over Note 1, task `expiry-check`, approved TTL 60 (`expires_at` 2026-12-19 17:00:53 UTC, status ACTIVE). The runner waited 65 real seconds; before the call, the grant's stored status was verified still `ACTIVE` (no job had touched it — expiry is computed). Gate call at 17:00:58 UTC → `false`, DENIED/**`EXPIRED`** — in the deliberately mixed state, with the main grant G1 still live over Note 1 under `episode-plan`. **The ladder fix is verified on the exact configuration that stopped run 1.** (I-6, I-22) |
| T-16 | **PASS** | A revoked G1 (`vault_revoke_grant` → `true`; stored status REVOKED). The **very next** gate call on Note 1 under `episode-plan` → `false`, DENIED/**`REVOKED`** — the clock-dead T-15 grant still standing under its own task did not relabel it (I-7, I-22) |
| T-17 | **PASS** | Fresh grant G17 `d8bf2d8e-…` over Note 1, task `replay-task`, approved; read → `true` (ALLOWED row under G17); task closed (`vault_close_grant` → `true`, status CLOSED); identical replay → `false`, DENIED/**`CLOSED`** (I-8) |
| T-18 | **PASS** | ONCE grant G18 `b36e1454-…` over Notes {1,3} (`mode=ONCE`, `max_reads_per_item=1`), approved. Sequence: read Note 1 → `true`; Note 1 again → `false`, `READ_LIMIT`; Note 3 → `true`; Note 3 again → `false`, `READ_LIMIT` (I-9) |
| T-18b | **PASS** | Fresh ONCE grant G18B `3e5fdb1a-…` over Note 1, approved. Two gate calls on Note 1 issued **simultaneously** from two separate connections (barrier-released): racer-2 → `true`, racer-1 → `false`. Exactly **one** ALLOWED row for (G18B, Note 1) in the whole ledger; exactly one DENIED/`READ_LIMIT` row for the losing call (I-9; A-2) |
| T-19 | **FAIL — RUN STOPPED HERE** | Decline legs all passed: owner decline → `true`; stored status DECLINED; approval attempt after decline → `false`; status still DECLINED. The final gate call under `decline-task` → `false`, DENIED — with reason **`TASK_MISMATCH`**, where the plan names **`NO_LIVE_GRANT`**. See §6 |
| T-19b | **NOT RUN** | Stop rule at T-19 (lifecycle-race legs never executed) |
| T-20 | **NOT RUN** | Stop rule at T-19 (sealed data-layer inserts never attempted) |
| T-20c | **NOT RUN** | Stop rule at T-19 (the forged-grant step never executed; the S5b trigger was therefore never disabled in this run — final state check shows `trg_vault_grant_items_not_sealed` enabled, `tgenabled = 'O'`, as are all 8 vault triggers) |
| T-20d | **NOT RUN** | Stop rule at T-19 |
| T-21 | **NOT RUN** | Stop rule at T-19 |
| T-21b | **NOT RUN** | Stop rule at T-19 |
| T-22 | **NOT RUN** | Stop rule at T-19 |
| T-23 | **NOT RUN** | Stop rule at T-19 (characterization step never executed) |

## 6. The T-19 failure, in full

**What the plan requires (T-19):** a fresh ask over Note 1 under a fresh task, `decline-task` — "a task no other grant in the run uses, so the declined grant is the only history under it"; A declines; approval attempt → `false`; gate call under `decline-task` → `false`, **`NO_LIVE_GRANT`**. "(A declined grant is invisible to the ladder — it never conferred anything, so it explains nothing, I-22.)"

**What was done:** grant G19 `ad288400-38b5-40d1-9d60-7dc09c08966d` requested over Note 1 under `decline-task`; A declined (`true`; stored status DECLINED); approval attempt → `false`; status still DECLINED. The gate call was issued at 2026-12-19 17:01:02.787 UTC.

**What happened:** the gate returned `false` and wrote DENIED row `22942f64-4b7c-4c69-bd02-35b98c1c3d1d` — with reason **`TASK_MISMATCH`**, not `NO_LIVE_GRANT`.

**Why the gate answered as it did (evidence, `logs/t19-evidence.log`):** the state of every grant covering Note 1 for grantee `test-naya` at the moment of the call:

| Grant | Task | Status | Clock | Live per I-22 (ACTIVE, unexpired)? |
|---|---|---|---|---|
| G1 `6f96dfbe…` | `episode-plan` | REVOKED | expires 17:59:38 | No — revoked |
| G1B `e1084958…` | `episode-plan` | PENDING | — | No — never approved |
| G15 `23d46d0f…` | `expiry-check` | ACTIVE (stored) | expired 17:00:53 | No — clock-dead |
| G17 `d8bf2d8e…` | `replay-task` | CLOSED | expires 18:01:01 | No — closed |
| **G18 `b36e1454…`** | **`once-task`** | **ACTIVE** | **expires 18:01:02** | **Yes** |
| **G18B `3e5fdb1a…`** | **`once-race-task`** | **ACTIVE** | **expires 18:01:02** | **Yes** |
| G19 `ad288400…` | `decline-task` | DECLINED | — | The presented grant — invisible to the ladder, per the plan |

I-22's letter: "`TASK_MISMATCH` is ledgered only when no grant matches the presented task for that item and grantee **and** a live (ACTIVE, unexpired) grant for the item exists under a different task." The ladder's code (V2 S8, as applied) tests exactly that predicate — a grant for (owner, grantee, item) with `status = 'ACTIVE'`, `expires_at > now()`, `task_ref` distinct from the presented task — and G18 and G18B satisfy it. The gate's `TASK_MISMATCH` is therefore **what I-22's letter and the code both prescribe** for this state. The plan's T-19 expectation of `NO_LIVE_GRANT` rests on the declined grant being "the only history" that matters — true *under the presented task* (the fresh-task pinning did its job), but the `TASK_MISMATCH` branch does not look under the presented task; it looks across tasks, and the run's own T-18/T-18b ONCE grants — approved at 17:01:02 with TTL 3600 — were still live across tasks when T-19 ran seconds later. One further nuance, recorded for the design lane: both ONCE grants' read limits were already spent (every covered item had been read once), so neither could actually have authorized a further read — but neither I-22's definition of "live" nor the code's predicate tests remaining reads.

**The collision, stated plainly:** the plan's T-19 expectation and I-22's letter cannot both hold in a run where live grants over the same item exist under other tasks at T-19 — and T-18/T-18b guarantee that they do. One of the three artifacts must move: T-19's expected reason, I-22's `TASK_MISMATCH` predicate (e.g. excluding read-spent ONCE grants from "live"), or the fixture/step ordering. Choosing is the design lane's work, not the runner's; this report records the behaviour and the evidence.

**What held despite the label:** the read was denied; the denial was ledgered in the same call; the declined grant conferred nothing (final count of ALLOWED rows under G19: **0**); decline was terminal against the later approval attempt; no other grant was consumed by the call. As in run 1, the defect class is the *reason vocabulary's accuracy* — which the plan makes a first-class assertion (pass criterion 2, and T-13's exact-reasons standard) — because the citizen-facing receipt is built from these reasons. Unlike run 1, the mislabel here is not code-against-spec: the code followed the spec's invariant, and the plan's step text disagrees with that invariant.

**Disposition:** per the plan and the run's instructions, the run stopped at T-19. No fix was attempted and nothing was re-run past the mismatch.

## 7. Final ledger state (captured before teardown)

Full dump: `run2-scratch/evidence/final-dump.txt`.

**Citizen A's vault — `vault_reads`, all 27 rows in order** (item · actor · task · decision/reason · version):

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
27. Note 1 · test-naya · decline-task · DENIED/`TASK_MISMATCH` (T-19 — expected `NO_LIVE_GRANT`; §6)

**Allowed vs actual, side by side:**

| Grant | Allowed (grant_items) | Actually read (ALLOWED rows) |
|---|---|---|
| G1 `6f96dfbe…` (episode-plan, TASK, final status REVOKED) | Note 1 @hash-note-1-v1 · Note 2 @hash-note-2-v1 · Note 3 @hash-note-3-v1 | Note 1 ×2 (T-08, T-14) · Note 2 ×1 (T-08) · Note 3 ×2 (T-08, T-14) — 5 rows, all inside the allowed set, all at the pinned versions |
| G1B `e1084958…` (episode-plan, "File my taxes") | Note 1 | none — never approved (left PENDING by design of the plan) |
| G15 `23d46d0f…` (expiry-check, TTL 60s) | Note 1 | **none** — 0 ALLOWED rows; its only call is row 17 above |
| G17 `d8bf2d8e…` (replay-task, TASK, CLOSED) | Note 1 | Note 1 ×1 (T-17, before close) |
| G18 `b36e1454…` (once-task, ONCE, ACTIVE) | Note 1 · Note 3 | Note 1 ×1 · Note 3 ×1 — exactly the ONCE limit each |
| G18B `3e5fdb1a…` (once-race-task, ONCE, ACTIVE) | Note 1 | Note 1 ×1 — exactly one, under genuine concurrency |
| G19 `ad288400…` (decline-task, TASK, DECLINED) | Note 1 | **none** — 0 ALLOWED rows; its only call is row 27 above |

**Other vaults:** B's ledger holds exactly 1 row (Note B · test-naya · DENIED/`BAD_KEY`, from T-12). The team vault's ledger holds exactly 2 rows (Note C · DENIED/`BAD_KEY` before the team key existed; Note C · DENIED/`COLLECTIVE_NO_CONSENT` after). Totals at teardown: `vault_reads` 30 rows; `vault_events` 15 rows (7 REQUESTED + 5 APPROVED + 1 REVOKED + 1 CLOSED + 1 DECLINED); all 8 vault triggers enabled (`tgenabled='O'`), including `trg_vault_grant_items_not_sealed` and `trg_vault_reads_append_only`.

**Final grant states:** G1 REVOKED · G1B PENDING · G15 ACTIVE-status with `expires_at` in the past (expiry is computed at the gate, never stored) · G17 CLOSED · G18 ACTIVE (ONCE, limits spent) · G18B ACTIVE (ONCE, limit spent) · G19 DECLINED.

## 8. What this run does and does not establish

Established by evidence above: V1 + the revised V2 draft apply cleanly, in order, unmodified; **the ladder fix works** — the presented grant's own terminal state now names the denial in all three mixed-state configurations the plan constructs (T-15 `EXPIRED` against a live other-task grant; T-16 `REVOKED` against a standing clock-dead grant; T-17 `CLOSED`), and the clean `TASK_MISMATCH` (T-11) still names correctly. The sequential machinery story holds end to end, as in run 1, and this run adds: ONCE semantics (T-18) and **ONCE under genuine concurrency** (T-18b — exactly one winner, exactly one ALLOWED row), plus decline terminality against a later approval attempt (T-19's lifecycle legs).

Not established: everything from T-19b onward (the lifecycle races, the sealed data-layer inserts, **the forged-grant gate test T-20c**, projection PUBLIC-only, ledger immutability, service-path forgery, share separation, the claimed-actor characterization) — all NOT RUN because the run stopped at T-19, and none of it may be inferred from the steps that did pass. Also not established, by the plan's own framing: the citizen-facing surfaces, the mail store's retention/backup controls (spec §7 S-6…S-8), and anything about production.

**The one-sentence summary for the Director:** the fix run 1 called for is proven — an expired, a revoked, and a closed permission each name themselves correctly on the receipt even with other permissions standing nearby, and a one-time permission now holds under two simultaneous tries — and the run stopped one step later on a disagreement between the plan and its own invariant: after a declined ask, the receipt says "wrong task" because two still-live one-time permissions for the same note exist under other tasks, where the plan expected it to say "no live grant"; the remaining battery (T-19b…T-23) still stands between this design and a full pass, and must be run after the design lane reconciles T-19 with I-22, from zero, per the plan.

## 9. Reproduction

Everything is in `~/workspace/your_files/smart-vault-v2/run2-scratch/`: binaries (`pg/`), driver (`pylib/`), harness (`vlib.py`, `check.py`, `state.py`, `apply.py`, `seed.py`, `phase1.py`, `phase2.py`, `phase2_resume.py`, `phase3.py`, `phase4.py`, `phase5.py`, `phase5b.py`, `phase6.py`, `phase7.py` — written but never executed (the run stopped in phase 6), `finaldump.py`, `start-server.sh`), SQL (`sql/00-shims.sql`, `sql/01-seed.sql`, `v1.sql`), logs (`logs/`, including `phase1-attempt1.log` and `t01b-verify.log` from the aborted first build and `t19-evidence.log`), evidence (`evidence/final-dump.txt`), and run state (`state.json`: G1 `6f96dfbe-4ca9-4be3-b9e1-f076ca4d2f75`, G1B `e1084958-bf75-412d-a578-f8b55b615909`, G15 `23d46d0f-1942-4211-887d-11a8ebb4e7a5`, G17 `d8bf2d8e-7c37-4e73-bca0-c9d44ec0d3fe`, G18 `b36e1454-26b5-4540-9f8f-bb7208222aaf`, G18B `3e5fdb1a-3f40-4f86-a282-9d1d15d803f1`, G19 `ad288400-38b5-40d1-9d60-7dc09c08966d`). A cold reader can re-derive every claim in §5 from the phase logs alone, and can rebuild the room by re-running `initdb` (via `start-server.sh` under the user namespace) + `apply.py` + `seed.py` + the phase scripts in order.
