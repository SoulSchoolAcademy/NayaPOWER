# Smart Vault V6 — Isolated Run Report

**Migration:** `vault-v6.migration.sql` — 50,002 bytes, sha256 `b36f52ea2b14c9e49aa84931abfcb0e74910764514edbfaeec1b26ca6932407e` (pglast: 97 statements, parse clean)
**Design:** `v6-design-delta.md` · **Program:** `v4-program-design.md`
**Room:** disposable local PostgreSQL 16.16 (Zonky embedded binaries), `run-v6-scratch/`, socket-only, port 55446. Production never touched. Apply chain: shims → V1 → V2 → V3 → V4 → V5 → V6, stop at first error. Shims SHIM-1…5 as in the V5 run (no new shim).

## 0. State on arrival (recorded, not smoothed)

The finisher lane inherited V6 mid-flight with a progress note claiming "six of nine sections written." Inspection falsified it: **the migration was already complete** — all nine sections (S1 substance seam · S2 amend/extend · S3 alerts · S4 weekly summary · S5 attestation · S6 share act · S7 area policies + the final `vault_request_read` replacement · S8 deletion receipts + ingestion · S9 grants), pglast-clean, with the S11 revoke posture (`revoke all … from public, anon, authenticated` **and** `from service_role`) present on all eight new tables. A full battery had also already run to completion in this scratch (01:10–01:12, 373 PASS / 0 FAIL) — but no report had been written, so that run stood as an unverified claim. Its logs are preserved under `run-v6-scratch/logs-prior-coordinator/`. This report rests on a **fresh re-run from a wiped cluster** (§1), which reproduced the result independently.

## 1. Result

**372 assertions PASS, 0 FAIL, zero stops.** All thirteen phases completed, plus the final evidence dump.

| Phase | Content | PASS |
|---|---|---|
| 1 | T-01…T-04 (V1 gates, key wall) | 17 |
| 2 | T-05…T-07 (ask + approval) | 18 |
| 3 | T-08…T-11 (gate ladder) | 19 |
| 4 | T-12 (citizen isolation) | 4 |
| 5 | T-13/T-14 (receipts, version pin) | 8 |
| 5b | T-15…T-17 (ladder reasons) | 12 |
| 6 | T-18/T-18b (ONCE limit, race) | 18 |
| 6b | T-19 family (lifecycle races, "live") | 16 |
| 7 | T-20…T-23 (data layer, service path, claimed actor) | 33 |
| 8 | V3 legs (saved-message ruling) | 36 |
| 9 | V4 legs (keys, G-01, G-04 origin lock) | 66 |
| 10 | V5 legs (collectives, G-14) | 56 |
| 11 | **V6 legs (lifecycle & delivery)** | **69** |
| | **Total** | **372** |

Regression (phases 1–10) = 303. Phase 6b landed on its **approve-wins** T-19b history this run (16 assertions); the preserved coordinator run of the identical harness landed decline-wins (17; its total 373). The per-phase diff between the two runs is exactly that one race branch plus runtime UUIDs — the documented lawful-race nondeterminism (V3 erratum line), not a behaviour change. Final state: 54 `vault_reads` rows, 94 `vault_events` rows, all 16 public triggers enabled (`tgenabled='O'`).

## 2. What the new legs proved (phase 11, 69 assertions)

- **Substance seam (N1, 11).** `vault_put_body` returns the substance's sha256 and moves `body_ref` (store `vault`, new pin) in the same write — hash and body can no longer move separately. The owner opens the substance; another citizen can neither open nor write it. A grantee resolves it under a live grant through the gate (receipted); after the substance moves, the same grant denies `VERSION_MOVED` — the pin is machinery now, not a guarded assumption. Foreign-store items decline by name on both roads, and the decline writes **no** gate row: the vault receipts only what it serves.
- **Amend (N2, 8).** A non-authority cannot amend. Narrowing {1,2,3}→{1,2} seats a PENDING successor at current pins; the original stands `REVOKED` with `close_reason = SUPERSEDED_BY_AMENDMENT` (V2's shape law reserves CLOSED for once-approved grants — see §3). Widening refuses (a new ask is the road); amending an ACTIVE grant refuses; both sides of the supersede are receipted (`AMENDED_OUT` / `AMENDMENT_CREATED`).
- **Mode + extend (N3, 8).** A mode amendment seats an ONCE successor with max_reads 1 (the creation rule). Extending a PENDING grant refuses; a non-authority refuses; +1800s within the cap moves the expiry by exactly 1800; an extension past the mode cap refuses whole — no silent clamp.
- **Alerts (N4, 11).** A denial writes its `DENIED_ATTEMPT` alert from the ledger write itself (34 alerts stood for A at the check); the alert names the reason, never substance. `NEW_ASK` and `GRANT_STATE` alerts land likewise. Mark-seen works once and reports false the second time. B's session sees none of A's alerts; a direct alert insert is refused — alerts are unforgeable by the party they report on. Collective alerts fan out to the steward (asserted against phase 10's activity).
- **Weekly summary (N5, 4).** The summary computes from the ledgers; enqueue under a citizen claim produces nothing; the service path enqueues, and a delivery row waits in the host's outbox for A's vault.
- **Attestation (N6, 5).** `vault_prove_my_vault` writes its own record and returns PASS on the provable checks; foreign-store substance and backup/log isolation are reported **UNPROVEN by name**, never folded into the pass; the attestation wrote nothing into `vault_reads` (count 53 before and after).
- **Share act (N7, 7).** Unpublish on a never-shared item honestly reports false and writes nothing. Publish works once; a second publish while it travels refuses. Recall returns the item to PRIVATE; the share ledger holds exactly PUBLISH, RECALL in order; the recall receipt counts exactly 1 projection that had already travelled — recorded, not pretended away.
- **Area policies (N8, 7).** A live grant approved before the policy change still reads after the area closes (policies bind future asks, never live grants). New asks in a NO_GRANTS area refuse (personal: silent null; the collective receipted form is asserted in the phase source against phase 10's vault). Reopening restores the road; a different area's closure refuses its own items only.
- **Deletion receipts + ingestion (N9, 8).** A citizen claim cannot record a deletion receipt; the service path can, and the citizen's summary shows it (1 receipt, 4 deletions, 1 area). Ingestion through the single road creates the item; a retry returns the **same** item (idempotent — no duplicate); the coverage registry counts creations only; an unknown kind refuses (the 9-kind vocabulary stands); no session refuses.

## 3. Design-stage catch (before the passing runs)

One defect was caught while V6 was being built, recorded in the delta §2: the first amend draft closed the original grant as `CLOSED`; the V2 shape constraint refused it (CLOSED is reserved for grants that were once approved), and the design corrected to `REVOKED` + `close_reason = 'SUPERSEDED_BY_AMENDMENT'`. The constraint doing its job — the same class of catch as V4's and V5's battery defects, one stage earlier. Neither completed battery run (the coordinator's, nor this lane's fresh re-run) stopped on anything.

## 4. What a pass does NOT prove

- **SHIM-1 stands** for the service-path posture legs: the eight new tables' `service_role` revokes are the S11 shape exercised against a local role that never held Supabase's default privileges — the denials are privilege-absence locally and must be re-proven live after apply, exactly as T-21b was for V2, the asks table for V4, and the roster table for V5.
- **pg_cron is absent in this room**, so S4's registration DO block executed as its designed no-op. The enqueue function is the deliverable; scheduling is the host's leg (program verdict G-12).
- **Foreign stores stay foreign.** The resolver declines them by name; their hash discipline is their owners' duty (G-02's named boundary). The attestation counts and names them UNPROVEN rather than sampling them.
- **Delivery channels are not exercised.** Alerts and summary rows are proven at the ledger/outbox; push/badge/sending channels are the host app's legs (G-11/G-12 external halves). Ingestion is proven at the road; each app's adoption of the road is that app's leg (G-16).
- **The G-03 vault side is a ledger, not a clock.** `vault_record_deletion_receipt` records deletion proofs from the mail layer's service claim; retention clocks and cross-backup deletion are the mail lane's, unproven here by design.
- Nothing here exercises PostgREST, the surface, or a real sign-in — as in every prior run.
