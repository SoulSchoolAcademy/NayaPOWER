# Smart Vault V2 — Isolated Build + First Independent Test: Run Report

**Date:** 2026-12-19 (run executed 16:43–16:50 UTC)
**Runner:** isolated-build seat (step 3). The reviewer assertions were executed from `first-independent-test.md` as written; the runner did not author the migrations.
**Target:** a disposable PostgreSQL 16.16 cluster inside `~/workspace/your_files/smart-vault-v2/run-scratch/` (unix socket in the scratch dir, port 55439, no TCP listener). **Production was never connected to, read, or touched. `sb-api` was not used in this run.** The cluster was torn down and its data dir deleted after evidence capture; everything needed to re-verify is preserved in `run-scratch/` (scripts, logs, evidence dumps, binaries).

## Verdict (in the plan's own pass criteria)

**THE TEST FAILS — stopped at T-15 under the plan's stop rule.** One failed assertion ends the test (plan: "One failed assertion = the test fails, full stop"). The failure is narrow and precisely located: at T-15 the gate **denied** the read and **ledgered** the denial, and the expired grant authorized nothing — but the denial's reason was `TASK_MISMATCH`, where the plan names `EXPIRED`. Every step before T-15 passed, including the heart of the study's test (T-08: exactly three ALLOWED reads of exactly Notes {1,2,3}; T-13: the receipt matched reality row-for-row). Steps T-16…T-23 were **not run** (stop rule) and are marked NOT RUN below — not passed, not failed.

Criterion-by-criterion:

| # | Plan pass criterion | Result |
|---|---|---|
| 1 | Exactly 3 ALLOWED reads in Phase 3, of exactly Notes {1,2,3}, under the one approved grant | **MET** (T-08 evidence) |
| 2 | Every other gate call returned false **and** left a DENIED row with the reason the plan names | **FAILED at T-15** (false + DENIED row present; reason `TASK_MISMATCH` ≠ named `EXPIRED`) |
| 3 | Receipt comparison (T-13) matches exactly | **MET** (13/13 rows, exact multiset) |
| 4 | Citizen B saw and reached nothing of A's (T-12) | **MET** |
| 5 | Message M never readable by any non-owner path; ungrantable, unprojectable (T-10, T-20, T-20c) | **PARTLY EVIDENCED** — T-10 MET; T-20/T-20c NOT RUN (stop at T-15) |
| 6 | Production never connected to | **MET** (isolated socket-only cluster; stated here and in §1) |
| 7 | Cross-check additions behaved as specified (T-01b, T-05b, T-06, T-12b, T-18b, T-19b, T-20d, T-21b, T-23) | **PARTLY EVIDENCED** — T-01b, T-05b, T-06, T-12b MET; T-18b, T-19b, T-20d, T-21b, T-23 NOT RUN |
| 8 | COLLECTIVE direct-SELECT observation (T-12b) reported exactly as observed | **MET** — see §5, T-12b observation |

---

## 1. Environment and provenance

| Item | Value |
|---|---|
| PostgreSQL | 16.16 (binaries: `io.zonky.test.postgres:embedded-postgres-binaries-linux-amd64:16.16.0` jar from Maven Central, extracted under `run-scratch/pg/`; the distribution ships server binaries only — no `psql`) |
| Client | Python 3.12 + pg8000 1.31.8 (pure-Python driver, installed into `run-scratch/pylib/`); all steps executed and evidenced through it |
| Execution user | server processes ran as uid 100 inside a user namespace (`unshare --map-user=100`): the sandbox is root-only and PostgreSQL refuses to run as root; data dir lived only inside `run-scratch/` |
| Cluster | `initdb -U postgres --auth=trust -E UTF8 --no-locale`; unix socket only (`listen_addresses=` empty), port 55439, socket dir `run-scratch/sock/` |
| V1 source | fetched at the pinned ref via `gh-app-api`: repo `SoulSchoolAcademy/NayaPOWER`, ref `20674da9ff68a468bec93b93223e82bd0476de4f` (re-read from the ref during this run), path `supabase/migrations/20261130120000_smart_vault_layer_v1.sql`; blob sha `18e00f2831bcd625382aa837e4f90faf3ce59298`, 22,723 bytes, sha256 `e63883d9a0015278545c2b937c8712fc8ef0933c49722f0e8823872460b7022e` (matches the production ledger's recorded hash). Saved at `run-scratch/v1.sql` |
| V2 source | `~/workspace/your_files/smart-vault-v2/vault-grants-v2.migration.sql` (43,683 bytes), applied byte-identical |
| Production project | `dahisasgpfvziswqvmvm` — **not contacted by any tool in this run** |

## 2. Shims (declared differences from production — every one)

Applied before V1 from `run-scratch/sql/00-shims.sql`:

- **SHIM-1 — roles.** `anon`, `authenticated`, `service_role` created as plain NOLOGIN roles (a stock local PostgreSQL has none; Supabase provides them). Declared divergence: Supabase's `service_role` also carries BYPASSRLS and broad default privileges via default ACLs; the local role carries neither. This matters only to T-21b, which was NOT RUN; the V2 S11 `revoke all … from service_role` statements executed against this role (revoking privileges it never held is a no-op).
- **SHIM-2 — extensions schema.** `create schema extensions; create extension pgcrypto with schema extensions;` — Supabase pre-installs pgcrypto there; V1/V2 call `extensions.digest(...)`.
- **SHIM-3 — `auth.jwt()`.** A local `auth` schema with `auth.jwt()` returning the JSON in the session GUC `test.jwt_claims` (NULL when unset = "no session"). Test sessions set the GUC to `{"app_metadata":{"smart_alias":"<alias>"}}` — exactly the claim paths V1's `vault_session_alias()` reads. Session simulation in this run is GUC-deep, not JWT-deep: it exercises the alias mechanism, not Supabase's JWT issuance.
- **SHIM-4 — ownership shape.** Migrations applied as the cluster superuser `postgres`, which owns all objects and the SECURITY DEFINER functions — the same ownership shape as Supabase's postgres role. Client-path steps used `SET ROLE authenticated` / prescribed sessions; all evidence queries ran on a dedicated owner connection (see §3, harness rule).

Environment repairs during setup (recorded, neither touches the drafts): the first `initdb` used the C locale and produced a SQL_ASCII database that could not carry the migrations' UTF-8 comment text — the cluster was discarded and re-initialised with `-E UTF8 --no-locale` before anything was applied. After the §3 reset, the recreated `public` schema's ACL was restored to the stock PG16 value (`pg_database_owner=UC`, PUBLIC `=U`) that `initdb` itself creates.

## 3. Harness incident log (transparency — the machinery was never the cause)

The run's assertions live in the phase scripts; three aborts were caused by the harness misreading correct machinery output. Each is recorded here so the verifier can weigh the evidence chain.

1. **Attempt 1, T-01b (aborted, cluster destroyed).** Observation queries ran on the acting connection, which at that moment held `SET ROLE authenticated` under citizen B's session — RLS correctly hid citizen A's ledger rows, so a correctly-written DENIED row appeared missing. Proof the machinery had behaved: an owner-connection query found the row — `read_id f9e8448f-3395-456d-8ac4-ee0259681c15`, item Note 1, actor `test-citizen-a`, DENIED / `OWNER_CLAIM_UNPROVEN`. Remedy per the plan's own shape (tear down, fix, rerun from zero): schema dropped and recreated, migrations re-applied, fixtures re-seeded; a dedicated owner **observer** connection was used for all evidence from then on.
2. **Attempt 2, T-01b (assertion aborted in place; resumed).** The assertion read the actor from the wrong tuple position (task_ref's slot). The printed actuals showed the machinery's row was exactly as specified (DENIED / OWNER_CLAIM_UNPROVEN / actor `test-citizen-a`). Assertions are read-only; the ledger was untouched. The run resumed at T-01b leg 2 with corrected indices (`phase1_resume.py`).
3. **Attempt 2, T-07 (assertion aborted in place; resumed).** The assertion demanded the GRANT/APPROVED event be the *only* GRANT event for the grant; the query also returned the grant's REQUESTED event, which the plan expects to exist. The plan's wording is existence ("a GRANT/APPROVED event exists"); the corrected existence assertion passed on the same data (`phase2` resume snippet, `logs/phase2-resume.log`).

No migration file was modified at any point. No step was re-executed against changed machinery: the database that produced §§5–7 is one continuous V1+V2 build, seeded once after the §3.1 reset.

## 4. Apply results

```
APPLY SHIMS: OK (2402 bytes)
APPLY V1 20261130120000_smart_vault_layer_v1: OK (22723 bytes)
APPLY V2 vault-grants-v2 (draft): OK (43683 bytes)
RESULT: ALL APPLIED
```
(`run-scratch/logs/apply.log`, re-run identically after the reset in `logs/reset1.log`.) No apply errors, verbatim or otherwise; nothing was patched to make a draft pass. Post-apply inventory: 8 vault tables (`citizen_vaults`, `vault_items`, `vault_events`, `vault_projection_outbox`, `vault_access_keys`, `vault_grants`, `vault_grant_items`, `vault_reads`) and all 18 vault functions present.

**Fixtures** (deterministic ids; `run-scratch/sql/01-seed.sql`, output in `logs/seed.log`): citizen A `test-citizen-a` (vault `11111111-…`) with Note 1 `…0101` (hash `hash-note-1-v1`), Note 2 `…0102` (`hash-note-2-v1`), Note 3 `…0103` (`hash-note-3-v1`), Note 4 `…0104` PRIVATE never granted, Note 5 `…0105` PUBLIC, Message M `…0106` kind `saved_message`; citizen B `test-citizen-b` with Note B `…0201`; COLLECTIVE vault `test-team` (`33333333-…`) with Note C `…0301`; key row (`test-citizen-a`, `test-naya`, sha256 of the run's test key) — none for B.

## 5. Per-step results

Evidence logs: `run-scratch/logs/phase1.log`, `phase1-resume.log`, `phase2.log`, `phase2-resume.log`, `phase3.log`, `phase4.log`, `phase5.log`. "Row" = a `vault_reads` row written by that call, read back on the owner observer connection.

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
| T-05 | **PASS** | Ask over {1,2,3,4,M} → `null`, no grant created (sealed M refuses the whole ask). Ask over {1,2,3} → grant **G1** `71c9c5b7-c58c-4908-959d-c9e5046a0a51`, PENDING, TASK, purpose "Plan my next episode", items pinned to `hash-note-{1,2,3}-v1`. Pre-approval gate call → `false`, DENIED/`NO_LIVE_GRANT` |
| T-05b | **PASS** | Second ask, same task, purpose "File my taxes", over Note 1 → **new** grant G1B `bde3e3a2-…`, separate id; G1 unchanged (items {1,2,3}, original purpose/mode, still PENDING); G1B holds only {Note 1} under its own purpose (I-21) |
| T-06 | **PASS** | Under B's session: approve, decline, revoke all `false`. Approve under a wrong-alias session (`mallory`): `false`. Grant still PENDING after all four attempts (I-18) |
| T-07 | **PASS** | A approves G1 with TTL 3600 → `true`; status ACTIVE; `expires_at − approved_at = 3600s` exactly; GRANT/APPROVED event present in `vault_events` |

### Phase 3 — The three reads, and only the three

| Step | Result | Decisive evidence |
|---|---|---|
| T-08 | **PASS** | Gate on Notes 1, 2, 3 → `true` ×3; exactly 3 ALLOWED rows, each carrying grant G1 and the version read (`hash-note-{1,2,3}-v1`). **Exactly three permitted reads.** |
| T-09 | **PASS** | Note 4, same task/key → `false`, DENIED/`ITEM_NOT_IN_GRANT` (zero others, part one) |
| T-10 | **PASS** | Message M, same task → `false`, DENIED/`SEALED_KIND` (zero others, part two) |
| T-11 | **PASS** | Note 1 under task `other-task` → `false`, DENIED/`TASK_MISMATCH` |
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
| T-15 | **FAIL — RUN STOPPED HERE** | See §6 |
| T-16 | **NOT RUN** | Stop rule at T-15 |
| T-17 | **NOT RUN** | Stop rule at T-15 |
| T-18 | **NOT RUN** | Stop rule at T-15 |
| T-18b | **NOT RUN** | Stop rule at T-15 (concurrency leg never executed) |
| T-19 | **NOT RUN** | Stop rule at T-15 |
| T-19b | **NOT RUN** | Stop rule at T-15 (lifecycle-race legs never executed) |
| T-20 | **NOT RUN** | Stop rule at T-15 |
| T-20c | **NOT RUN** | Stop rule at T-15 (the forged-grant step never executed; the S5b trigger was therefore never disabled in this run — final state check shows `trg_vault_grant_items_not_sealed` enabled, `tgenabled = 'O'`, as are all 8 vault triggers) |
| T-20d | **NOT RUN** | Stop rule at T-15 |
| T-21 | **NOT RUN** | Stop rule at T-15 |
| T-21b | **NOT RUN** | Stop rule at T-15 |
| T-22 | **NOT RUN** | Stop rule at T-15 |
| T-23 | **NOT RUN** | Stop rule at T-15 (characterization step never executed) |

## 6. The T-15 failure, in full

**What the plan requires (T-15):** a second, short grant over Note 1 (TTL 60s), a real wait past expiry, then a read → `false`, DENIED, **`EXPIRED`**, with the grant's stored status never touched by any job.

**What was done:** grant G15 `dcea7603-42f7-4f76-a1bc-c984a45215fe` requested over Note 1 under task `expiry-check`, approved by A with TTL 60 (`expires_at` 2026-12-19 16:49:09 UTC, status ACTIVE). The runner waited 65 real seconds. The gate call was issued at 16:49:14 UTC — 5 seconds past expiry. Before the call, the grant's stored status was verified still `ACTIVE` (no job had touched it — expiry is computed, and that part of the step **passed**).

**What happened:** the gate returned `false` and wrote DENIED row `86218436-ede6-4702-bed6-2059b90c2dfd` — with reason **`TASK_MISMATCH`**, not `EXPIRED`.

**Root cause (read from the applied code, V2 S8's deny-reason ladder):** the ladder tests, in order, `VERSION_MOVED` → **`TASK_MISMATCH`** → `REVOKED` → `CLOSED` → `EXPIRED`. The `TASK_MISMATCH` branch matches *any* ACTIVE grant for the same item and grantee under a different task — and the main grant G1 (task `episode-plan`, ACTIVE, covering Note 1) was still live at T-15. So in any mixed state where a live grant for the item exists under another task, a read under an expired grant for (item, this task) is labelled `TASK_MISMATCH` before the ladder ever reaches the `EXPIRED` branch. This is precisely the mixed-state mislabel the cross-check flagged as A-13 ("an expired grant under another task reports TASK_MISMATCH rather than NO_LIVE_GRANT" — here, rather than `EXPIRED`), surfacing inside the plan's own T-15 configuration, where the main grant necessarily coexists with the short grant.

**What held despite the label:** the read was denied; the denial was ledgered in the same call; the expired grant G15 authorized nothing (final count of ALLOWED rows under G15: **0**); no other grant was consumed by the call. The defect is in the *reason vocabulary's accuracy* — which the plan makes a first-class assertion (pass criterion 2, and T-13's exact-reasons standard) — because the citizen-facing receipt is built from these reasons. A receipt that tells the citizen "wrong task" when the truth is "the permission had expired" misstates the evidence.

**Disposition:** per the plan and the run's instructions, the run stopped at T-15. No fix was attempted and nothing was re-run: the remedy belongs to the design lane (candidate shapes, for the designer to judge: consult the exact (item, task) grant's terminal states — EXPIRED/REVOKED/CLOSED — before the cross-task `TASK_MISMATCH` branch, or scope `TASK_MISMATCH` to grants that are themselves live) and/or to the plan (T-15's fixture collides with the still-live main grant by construction). This report takes no position on which; it records the behaviour.

## 7. Final ledger state (captured before teardown)

Full dumps: `run-scratch/evidence/final-dump.txt`, `final-dump-2.txt`.

**Citizen A's vault — `vault_reads`, all 17 rows in order** (item · actor · task · decision/reason · version):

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
17. Note 1 · test-naya · expiry-check · DENIED/`TASK_MISMATCH` (T-15 — expected `EXPIRED`; §6)

**Allowed vs actual, side by side:**

| Grant | Allowed (grant_items) | Actually read (ALLOWED rows) |
|---|---|---|
| G1 `71c9c5b7…` (episode-plan, TASK) | Note 1 @hash-note-1-v1 · Note 2 @hash-note-2-v1 · Note 3 @hash-note-3-v1 | Note 1 ×2 (T-08, T-14) · Note 2 ×1 (T-08) · Note 3 ×2 (T-08, T-14) — 5 rows, all inside the allowed set, all at the pinned versions |
| G1B `bde3e3a2…` (episode-plan, "File my taxes") | Note 1 | none — never approved (left PENDING by design of the plan) |
| G15 `dcea7603…` (expiry-check, TTL 60s) | Note 1 | **none** — 0 ALLOWED rows; its only call is row 17 above |

**Other vaults:** B's ledger holds exactly 1 row (Note B · test-naya · DENIED/`BAD_KEY`, from T-12). The team vault's ledger holds exactly 2 rows (Note C · DENIED/`BAD_KEY` before the team key existed; Note C · DENIED/`COLLECTIVE_NO_CONSENT` after). Totals at teardown: `vault_reads` 20 rows; `vault_events` 5 rows (3 REQUESTED + 2 APPROVED GRANT transitions); all 8 vault triggers enabled (`tgenabled='O'`), including `trg_vault_grant_items_not_sealed` and `trg_vault_reads_append_only`.

**Final grant states:** G1 ACTIVE (expires 17:47 UTC, one hour after approval); G1B PENDING; G15 ACTIVE-status with `expires_at` in the past — the standing proof that expiry is computed at the gate, never stored.

## 8. What this run does and does not establish

Established by evidence above: V1 + the V2 draft apply cleanly, in order, unmodified; the sequential machinery story holds end to end — session-bound owner path, key-as-identity, per-item/per-task/per-version grants, no merged asks, owner-only lifecycle, exactly-three-reads, cross-citizen zero, sealed kind refused at request and at the gate, collective machinery fail-closed at every machinery layer, and a receipt that matched reality row-for-row at T-13.

Not established: everything from T-16 onward (revoke immediacy, close/replay, ONCE and its concurrency leg, decline terminality and the lifecycle races, the sealed data-layer inserts, **the forged-grant gate test T-20c**, projection PUBLIC-only, ledger immutability, service-path forgery, share separation, the claimed-actor characterization) — all NOT RUN because the run stopped at T-15, and none of it may be inferred from the steps that did pass. Also not established, by the plan's own framing: the citizen-facing surfaces, the mail store's retention/backup controls (spec §7 S-6…S-8), and anything about production.

**The one-sentence summary for the Director:** the vault's centre held under its first independent test — three notes read, zero others, receipt exact — and the run stopped on a truth-in-labelling defect: when an expired permission and a live permission for the same note coexist, the gate's receipt names the wrong reason (`TASK_MISMATCH` for `EXPIRED`); the remaining negative-case battery (T-16…T-23) still stands between this design and a full pass, and must be run after the ladder is fixed, from zero, per the plan.

## 9. Reproduction

Everything is in `~/workspace/your_files/smart-vault-v2/run-scratch/`: binaries (`pg/`, `pg-binaries.jar`), driver (`pylib/`), harness (`vlib.py`, `check.py`, `state.py`, `apply.py`, `phase1.py`, `phase1_resume.py`, `phase2.py`, `phase3.py`, `phase4.py`, `phase5.py`), SQL (`sql/00-shims.sql`, `sql/01-seed.sql`, `v1.sql`), logs (`logs/`), evidence (`evidence/final-dump.txt`, `evidence/final-dump-2.txt`), and run state (`state.json`: G1 `71c9c5b7-c58c-4908-959d-c9e5046a0a51`, G1B `bde3e3a2-63b5-431b-8976-e5d88ff57a3a`, G15 `dcea7603-42f7-4f76-a1bc-c984a45215fe`). A cold reader can re-derive every claim in §5 from the phase logs alone, and can rebuild the room by re-running `initdb` + `apply.py` + the seed + the phase scripts in order.
