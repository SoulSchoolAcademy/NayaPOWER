# Smart Vault V4 — Cold Verification of the Passing Run

**Verifier:** scripted cold pass (`run-v4-scratch/verify-v4.py`), reading only the preserved artifacts — phase logs, the final dump, `state.json`, and the migration files. It trusts nothing in `isolated-run-report-v4.md`; every number below was re-counted or re-derived from the artifacts themselves.
**Verdict: PASS — 43 checks, zero discrepancies.**

## What was re-derived

1. **Counts.** All eleven phase logs carry their COMPLETE markers. Re-counted: **248 PASS, 0 FAIL**; per-phase `[17, 18, 19, 4, 8, 12, 18, 17, 33, 36, 66]`; regression phases 1–8 = 182; phase 9 = 66. Matches the report exactly.
2. **Labels.** The labelled adaptations and new legs appear with the claimed multiplicities: T-05-V4 ×2, T-20-V4 ×3, T-20c-V4 ×3, V3-N1 ×10, and V4-N1…N10 = 5/8/6/8/9/7/6/10/4/3 (= 66).
3. **Decisive rows, from the final dump.** Totals 46 `vault_reads` / 41 `vault_events`; all 9 triggers `tgenabled='O'`; KEY events ISSUED/ROTATED/RETIRED present; 7 CITIZEN_ASK_SAVED_MESSAGE events; an ALLOWED row for Message M under the citizen-originated grant (task `saved-origin-task`); DENIED/NO_LIVE_GRANT rows for both forged grants (phase 7's over M, phase 9's over MSG2); **no ALLOWED row for Message M under any forge task**.
4. **Artifact identity.** `vault-v4.migration.sql` sha256 `7c83645f4895c8bf60c7ecb40b455f7e6e06fc7ba27a3c6dc6a36df2d0d55a79` (40,107 bytes) — the value the report records; pglast re-parses it as 38 statements. The harness's V1 copy still hashes to the production-ledger value `e63883d9…`; the V2 draft to run 3's recorded `a22fd82b…`; the V3 draft to its landed `b89cc920…`. The chain the battery applied is the chain that was landed and live-proven for V1–V3, plus the V4 file above.

## Notes (not discrepancies)

- The five pre-pass stops (T-05-V3, T-20-V3, T-22, V4-N4, V4-N5) are documented in the run report §4; the passing run's logs are the only logs in `run-v4-scratch/logs/` (each restart began from a fresh cluster, overwriting the stopped run's logs — the stop evidence lives in the report text and in this session's record, not in preserved per-stop log directories; the V3 run preserved its stopped runs separately, and the difference is named here rather than left implicit).
- The SHIM-1 and SHIM-5 caveats in report §5 stand as written: the `service_role` posture of the new asks table and the claim-write against the real `auth.users` are live-proof legs for the main seat after apply, same as T-21b was for V2.
