# Cold Verification — Smart Vault V3 (the saved-message ruling)

**Date:** 2026-12-19. **Verifier:** a separate pass over the preserved artifacts only — the run A / B / C phase logs, run C's final dump and state file, and the artifact files themselves — executed as a script (`run-v3-scratch/verify-v3.py`, output reproduced in §3). It trusts nothing in `isolated-run-report-v3.md`; every number below was re-counted or re-derived from the artifacts. Same standing caveat as the V2 verification: this seat also wrote the design delta, so this is a **cold re-read of preserved evidence**, not a different person's verdict.

## Verdict

**PASS.** Run C stands as reported: **181 PASS / 0 FAIL** (146 regression + 35 new legs), final state 41 `vault_reads` / 26 `vault_events`, all 8 triggers enabled. Runs A and B are confirmed stopped at T-19b race-2 on the two expectation defects the report describes, with no earlier failure in either. The artifact the battery tested is the artifact in this folder: `vault-v3.migration.sql`, sha256 **`b89cc92009e23912d034388e48e9b85c9bc831fdb9b9a03ae7953fddb7505c3f`**, 6,442 bytes, exactly **1 statement** by pglast — a `CreateFunctionStmt` for `vault_kind_is_sealed`, nothing else.

## 1. What was re-counted and re-derived

- **Per-phase PASS/FAIL from the log files** (not the report's table): [17, 21, 19, 4, 8, 12, 18, 17, 30, 35] = 181 / 0; every phase log carries its COMPLETE marker. Regression phases sum to 146; phase 8 to 35.
- **The stopped runs:** run A's phase6b log contains the FAIL on the original "exactly one of approve/revoke" assertion with results `{approve: True, revoke: True}`; run B's contains the FAIL on the at-ordered history assertion with the inverted order `[REQUESTED, REVOKED, APPROVED]`. Neither run has a FAIL in any earlier phase, and neither has phase7/phase8 logs (they never ran) — matching the report's account of where and why each stopped.
- **The replacement labels exist with the claimed multiplicities** in run C's logs: T-05-V3 ×5, T-10-V3 ×1, T-20-V3 ×3, T-20c-V3 ×2; the new legs V3-N1 ×9, V3-N2 ×4, V3-N3 ×6, V3-N4 ×2, V3-N5 ×14.
- **Decisive rows re-derived from the final dump** (line-based, against the dump's real column layout): the ALLOWED receipt row for Message M under the phase-8 grant (`GMSG` from run C's state) on task `saved-message-task`; the `DENIED/ITEM_NOT_IN_GRANT` row for M2 under that same task; the `DENIED/SEALED_KIND` row for the scratch item SAVE1 on `sealed-forge-task` (the machinery proof); the T-20c-V3 ALLOWED row for M under the phase-7 forged grant; and — the negative that matters — **no `DENIED/SEALED_KIND` row names Message M anywhere in the dump**.
- **Artifact identity:** the harness's V1 copy still hashes to `e63883d9a0015278545c2b937c8712fc8ef0933c49722f0e8823872460b7022e` and the V2 draft to `a22fd82b14a71f7e9c864fd26dc13c592f2e9d63160cee696fdac0ed1794e601` — the values recorded in `isolated-run-report-3.md` §1 and `run3-verification.md` — so the regression ran against the same V1+V2 the V2 battery and the production apply used. The V3 file's code (comments stripped) is a single function replacement with no other DDL/DML verb, and phase 8's restore-definition PASS line ties the battery's live function to this file's body.

## 2. The verifier's own failures — recorded, not buried

The verification script's first two passes failed on **verifier defects**, each diagnosed against the source artifacts before any battery claim was doubted: a wrong state key (`GM` for the file's `GMSG`); dump-row patterns written against an assumed column order instead of the dump's real layout; two V1/V2 hash strings initially typed from truncated copies rather than the recorded documents (the computed hashes matched the recorded documents exactly once read); and a verb check that matched the word "grant" inside the migration's comments (replaced by comment-stripping plus the pglast structural check). After those corrections the script ran clean end-to-end (47 checks, §3). This is the same failure family as the battery's own T-19b oracle defects — expectations written from assumption instead of from the artifact — and it is recorded here for the same reason: the next verifier should inherit the lesson, not just the verdict.

## 3. Verifier output (final run, complete)

```
OK   run C phase1: COMPLETE marker present
OK   run C phase2: COMPLETE marker present
OK   run C phase3: COMPLETE marker present
OK   run C phase4: COMPLETE marker present
OK   run C phase5: COMPLETE marker present
OK   run C phase5b: COMPLETE marker present
OK   run C phase6: COMPLETE marker present
OK   run C phase6b: COMPLETE marker present
OK   run C phase7: COMPLETE marker present
OK   run C phase8: COMPLETE marker present
OK   run C total PASS == 181 (recounted 181)
OK   run C total FAIL == 0 (recounted 0)
OK   run C regression phases (1-7) == 146 (recounted 146)
OK   run C phase 8 (new legs) == 35 (recounted 35)
OK   run C per-phase counts == report table (recounted [17, 21, 19, 4, 8, 12, 18, 17, 30, 35])
OK   run A stopped on the exactly-one assertion
OK   run A race-2 results were approve+revoke both true
OK   run B stopped on the at-ordered history assertion
OK   run B observed history was REQUESTED, REVOKED, APPROVED by at-order
OK   logs-runA: phases 1-6b-partial contain no FAIL before phase6b
OK   logs-runA: no phase7/phase8 logs exist (never ran)
OK   logs-runB: phases 1-6b-partial contain no FAIL before phase6b
OK   logs-runB: no phase7/phase8 logs exist (never ran)
OK   run C logs contain T-05-V3 PASS x5 (found 5)
OK   run C logs contain T-10-V3 PASS x1 (found 1)
OK   run C logs contain T-20-V3 PASS x3 (found 3)
OK   run C logs contain T-20c-V3 PASS x2 (found 2)
OK   run C logs contain V3-N1 PASS x9 (found 9)
OK   run C logs contain V3-N2 PASS x4 (found 4)
OK   run C logs contain V3-N3 PASS x6 (found 6)
OK   run C logs contain V3-N4 PASS x2 (found 2)
OK   run C logs contain V3-N5 PASS x14 (found 14)
OK   dump totals: 41 reads / 26 events
OK   dump: all 8 triggers enabled (O)
OK   dump: ALLOWED row for Message M under the phase-8 grant (the receipt)
OK   dump: DENIED/ITEM_NOT_IN_GRANT row for M2 under the M-grant task
OK   dump: DENIED/SEALED_KIND row for SAVE1 (V3-N5 machinery proof)
OK   dump: T-20c-V3 ALLOWED row under the phase-7 forged grant exists
OK   dump: no DENIED/SEALED_KIND row names Message M (the seal is really gone for it)
INFO vault-v3.migration.sql sha256 = b89cc92009e23912d034388e48e9b85c9bc831fdb9b9a03ae7953fddb7505c3f bytes = 6442
OK   V1 harness copy still hashes to the run-3 recorded value
OK   V2 draft still hashes to the run-3 recorded value
OK   V3 migration code (comments stripped) is a single function replacement, no other DDL/DML verb
OK   phase-8 log restore definition matches the migration body shape
OK   pglast parses the V3 migration as exactly 1 statement (parsed 1)
OK   the single statement is CREATE OR REPLACE of vault_kind_is_sealed (CreateFunctionStmt: vault_kind_is_sealed)
COLD VERIFICATION: PASS
```

## 4. What this verification does not do

It does not re-run the battery (the cluster is torn down; the logs and dump are the evidence, as with run 3). It does not verify production — V3 is unapplied there and this document claims nothing about it. And it does not cure the maker-verifies caveat: the PASS stands on the preserved artifacts, which any other seat can re-read with the same script.
