# Smart Vault V5 — Cold Verification of the Passing Run

**Verifier:** scripted cold pass (`run-v5-scratch/verify-v5.py`), reading only the preserved artifacts — phase logs, the final dump, `state.json`, and the migration files. It trusts nothing in `isolated-run-report-v5.md`; every number below was re-counted or re-derived.
**Verdict: PASS — 41 checks, zero discrepancies.**

## What was re-derived

1. **Counts.** All twelve phase logs carry their COMPLETE markers. Re-counted: **303 PASS, 0 FAIL**; per-phase `[17, 18, 19, 4, 8, 12, 18, 16, 33, 36, 66, 56]`; regression phases 1–9 = 247; phase 10 = 56. The phase-6b difference against the V4 run (16 vs 17) was independently diffed: T-19b race-1 landed on its APPROVE-wins history this run — the documented lawful-race nondeterminism, not a lost assertion.
2. **Labels.** V5-N1…N8 appear with the claimed multiplicities: 5 / 11 / 16 / 10 / 3 / 2 / 4 / 5 (= 56).
3. **The T-12b flip.** `state.json` records `T12B_TEAM_SELECT_VISIBLE = 0` — the observation that read 1 in runs 1–4. The shared-alias road is closed, and the closure is in the preserved evidence, not only in the report's prose.
4. **Decisive rows, from the final dump.** Totals 50 `vault_reads` / 71 `vault_events`; all 10 triggers `tgenabled='O'`; a MEMBER_ORIGIN denial under the forged-grant task; COLLECTIVE_ASK_REFUSED events in all three reason classes (UNREGISTERED, MEMBER_ORIGIN, UNSTAMPED_ORIGIN); roster events REGISTERED / MEMBER_SET / STEWARDSHIP_TRANSFERRED; an ALLOWED row on the team vault under the steward-approved task.
5. **Artifact identity.** `vault-v5.migration.sql` sha256 `1544f49e16ca6346463181e0ef2c8514e5ca0bbedc04cdee50b9f8ac5630dd37` (59,768 bytes); pglast re-parses it as 68 statements. The V4 draft still hashes to its landed value `7c83645f…`; the harness V1 copy to the ledger value `e63883d9…`.

## Notes (not discrepancies)

- The pre-pass stops (T-22 map, V5-N1 oracle, V5-N7 policy defect, the N3 re-seat oracle) are documented in the run report §3; as with the V4 run, stopped-run logs were overwritten by each fresh-cluster restart and the stop evidence lives in the report text.
- The SHIM-1 caveat stands for the roster table's `service_role` posture: a live re-proof leg for the main seat after apply, same as T-21b's was for V2 and the asks table's is for V4.
