# Isolated Run Report — Smart Vault V3, the saved-message ruling (PG 16.16, disposable local cluster)

**Date:** 2026-12-19. **Runner:** the V3 build seat (the same seat that wrote the design delta — see the cold-verification note). **Subject:** `vault-v3.migration.sql` applied over V1 + V2 in a fresh disposable cluster; the run-3 battery re-run as regression with the ruling-forced expectation changes declared in the open, plus five new V3 legs. **Scope:** the isolated room only. Nothing in this report touches production, and V3 has **not** been applied anywhere outside this room.

## Verdict

**FULL PASS — on the third run.** Run C: **181 PASS / 0 FAIL** — 146 in the regression phases (1–7) and 35 in the new V3 legs (phase 8). Runs A and B both stopped at the same step, **T-19b race-2**, on defects in the test's *expectations*, never in the machinery; both stops, their evidence, and the two corrections are recorded in §4 and were fixed in the open before re-running from zero — the same discipline as runs 1 → 2 → 3 of the V2 battery. The two facts this battery exists to prove both hold: **a saved message now reads end-to-end through the citizen's own specific ask → approval → gate, with the receipt written** (V3-N1), and **the seal machinery itself is intact** — with a kind sealed, all four walls refuse it exactly as in V2 (V3-N5).

## 1. What ran

- Fresh disposable cluster (Zonky embedded PostgreSQL 16.16 binaries, run 3's harness copied to `run-v3-scratch/`), socket-only on port 55443, data dir deleted at teardown.
- The same **four declared shims** as run 3 (local roles; pgcrypto via `public` + `extensions` schemas; `auth.jwt()` from a test GUC; superuser apply). No shim was added, removed, or altered for V3.
- Apply order: shims → V1 (the landed migration file, byte-identical) → V2 (the landed amended draft, byte-identical) → **V3 from its design path** (`vault-v3.migration.sql` in this folder — the exact file the landing step places in the repo, byte-compared after landing). Apply log: `APPLY V3 vault-v3 (saved-message ruling): OK`.
- Seed: run 3's fixtures, unchanged (Citizen A with Notes 1–5 and Message M; Citizen B with Note B; the COLLECTIVE vault with Note C; A's key). The second saved message (M2) and the machinery-proof item (SAVE1) are seeded **inside phase 8**, so the regression phases ran on run 3's exact fixture set.
- Stop-on-first-failure was armed in every phase (`check.py` unchanged). T-15's real 65-second clock wait ran for real again.

## 2. Results by phase (run C)

| Phase | Content | PASS | FAIL |
|---|---|---:|---:|
| 1 | T-01…T-04 (V1 regression) | 17 | 0 |
| 2 | T-05 (with T-05-V3), T-06, T-07 | 21 | 0 |
| 3 | T-08…T-11, T-12b (COLLECTIVE) | 19 | 0 |
| 4 | T-13 (one row re-expected) | 4 | 0 |
| 5 | T-14, T-15 (real expiry wait) | 8 | 0 |
| 5b | T-12, T-16 | 12 | 0 |
| 6 | T-17, T-18 | 18 | 0 |
| 6b | T-19, T-19b (corrected oracle), T-19c, T-19d | 17 | 0 |
| 7 | T-20 (with T-20-V3), T-20b, T-20c (with T-20c-V3), T-20d, T-21, T-21b | 30 | 0 |
| 8 | **V3-N4, V3-N1, V3-N2, V3-N3, V3-N5 (new legs)** | 35 | 0 |
| **Total** | | **181** | **0** |

Final dump (run C): **41 `vault_reads` rows** (34 DENIED / 7 ALLOWED), **26 `vault_events` rows**, 8 vault triggers listed, **all enabled (O)** — matching the count predicted from the assertion changes before the run (reads 34 + 7, events 26; §6).

## 3. The premise correction — declared, not smoothed

The task's regression instruction ("all 141 run-3 assertions pass unchanged") and its new-legs instruction ("mail/message kinds still refuse … SEALED_KIND everywhere") rest on a premise the V2 SQL falsifies: **the sealed set never contained mail/message kinds — it contained exactly one string, `saved_message`** (V1's kind list has no mail/message kinds; live mail never enters the vault layer). The ruling reverses that one seal, so **7 run-3 assertions assert the old law and cannot pass under the new one**, and 1 more passes with its meaning changed. Rather than silently editing expectations, the harness carries each replacement under a `-V3` label with the original text quoted in the script, and they are enumerated here:

| Run-3 assertion | V3 form (as run) | Why |
|---|---|---|
| T-05 leg-1 ×2: request naming M returns null; no grant created | **T-05-V3 ×5:** request over Notes 1–4 + M returns a grant seating exactly those five items (M pinned at `hash-msg-m-v1`); exactly one grant created; the owner declines it, so it can never be approved — downstream state identical to run 3 except +2 GRANT events | `saved_message` is requestable now |
| T-10 ×1: gate row `DENIED/SEALED_KIND` | **T-10-V3:** row is `DENIED/ITEM_NOT_IN_GRANT` (the boolean assertion — gate returns false — is unchanged) | the seal denial is gone; the item simply isn't in the live grant |
| T-13 ×1: reason multiset contains `SEALED_KIND` for M | M's row expected as `ITEM_NOT_IN_GRANT`; the other three T-13 assertions byte-unchanged | same |
| T-20 ×1: grant_items insert naming M raises `VAULT_SEALED_KIND` | **T-20-V3 ×2:** the insert **succeeds**; the reviewer deletes the row through the normal path (count 0 after) | seating a saved message is lawful now |
| T-20 ×1 (meaning changed, text unchanged): outbox insert for M raises | Still raises — but the error now names **`VAULT_PROJECTION_NOT_PUBLIC`** (M is PRIVATE), asserted by a new **T-20-V3** line | the projection guard fires on visibility once the seal is gone |
| T-20c ×2: forged grant over M → gate false; row `DENIED/SEALED_KIND` | **T-20c-V3 ×2:** gate → **TRUE**; row **ALLOWED** under the forged grant at the pinned version | the gate's third wall existed only because no legitimate grant could exist; see §7 |

The remaining **134 run-3 assertions were held to byte-identical expectations and all pass.** A ninth correction — T-19b race-2 — is of a different kind (an overclaimed invariant, not a reversed law) and gets its own section.

## 4. Runs A and B — two stops at T-19b race-2, both in the test's expectations

**The step.** T-19b(ii) races `vault_approve_grant` against `vault_revoke_grant` on one PENDING grant. Run 3's expectation: *exactly one returns true.*

**Run A stopped** with `{'approve': True, 'revoke': True}`. Evidence taken from the stopped cluster before teardown: final status **REVOKED**; GRANT events REQUESTED → APPROVED (…47.676573) → REVOKED (…47.676696), 123 µs apart; no reads rows. That is not a torn race — it is the two citizen acts **composing in order**: approve's contract requires PENDING (V2 S7b) and revoke's accepts PENDING **or ACTIVE** (V2 S7d), so when approve wins the row lock, revoke lawfully follows it. The spec sentence behind the expectation — I-17's race clause — overclaims for approve + revoke (it is exactly right for approve + decline, which are mutually exclusive; race-1 passed in every run). **Run 3 passed this assertion by timing luck** (revoke won the lock there); that is now part of the record.

*Correction 1 (in the open, in the harness, with the reasoning in comments):* assert the contract-true invariant — revoke returns true in every interleaving; final status REVOKED in every interleaving; the event history is one of the two lawful histories; the next gate call denies REVOKED. The erratum is also recorded in `v3-design-delta.md` §6.

**Run B stopped at the same step** on the correction's own oracle: it read the history by ordering events on their `at` column and got `REQUESTED, REVOKED, APPROVED`. But `at` defaults to `now()` — **transaction start**, not serialization order — so under genuine concurrency it can invert the apparent sequence (run B: REVOKED stamped 454 µs before APPROVED, while the predicated UPDATEs prove approve's ACTIVE transition committed first: approve's UPDATE could only match a PENDING row, and the final state is REVOKED). The machinery was again sound; the oracle was not.

*Correction 2:* the history is compared as an **order-free multiset** of transitions against the return values and final status; the state-transition predicates are named as the true serialization witness.

**Run C passed everything.** Across the three runs both lawful race-2 histories were observed: composed (A, B: approve then revoke) and revoke-won (C: `{'revoke': True, 'approve': False}`, history {REQUESTED, REVOKED}). T-19b's other legs (race-1, the ONCE-spent readings T-19c, the approval-binding legs T-19d) passed unchanged in all runs that reached them.

## 5. The new legs (phase 8, run C — 35 PASS)

- **V3-N4 — the sealed mapping (2).** `vault_kind_is_sealed` returns **false for all nine V1 kinds**; the vault-layer sealed set is empty, exactly as the ruling specifies. The applied function definition was captured for the N5 restore comparison.
- **V3-N1 — the ruling working end-to-end (9).** A citizen-ask-shaped request over Message M (task `saved-message-task`, purpose "Re-read my saved message") returns a grant; before approval the gate denies `NO_LIVE_GRANT`; approval under B's session fails (approval is the citizen's own act); A's approval succeeds (TTL 3600); the gate then returns **TRUE**; the ALLOWED row sits under the grant carrying the version read (`hash-msg-m-v1`); and the receipt reconciles — allowed set = {M}, actually-read set = {M}.
- **V3-N2 — item-specificity (4).** A second saved message M2 under the M grant's own task denies `ITEM_NOT_IN_GRANT`; under a task with no grant it denies `NO_LIVE_GRANT`. One ask covers one message, never the kind.
- **V3-N3 — lifecycle (6).** The grant's REQUESTED (grantee) and APPROVED (owner) events stand in `vault_events`; the owner closes the grant (CLOSED event written); a replayed read after close denies `DENIED/CLOSED`.
- **V3-N5 — the seal machinery is intact (14).** With a test-double body temporarily sealing the scratch kind `save` (isolated room only): wall 1 — request returns null; wall 2 — direct grant_items insert raises 55000; wall 3 — outbox insert raises naming `VAULT_SEALED_KIND`; wall 4 — a forged ACTIVE grant (seated by the builder with the guard trigger disabled, then re-enabled and confirmed `O`) still denies at the gate with `DENIED/SEALED_KIND`. The forge rows were removed, the V3 body was **restored by re-applying the migration file itself**, and the restored `pg_get_functiondef` is **byte-identical** to the definition captured in N4. Both guard triggers end enabled.

## 6. Final-state accounting

Predicted before the run from the assertion changes (run 3: 34 reads / 24 events): reads +7 (T-05-V3's five-item ask is declined before any gate call, +0; T-20c-V3's ALLOWED replaces a DENIED, ±0; N1 +3 rows — pre-approval denial, ALLOWED, post-close CLOSED denial; N2 +2; N5 +1 SEALED_KIND; race-2's gate leg +1 in the composed/revoke histories alike) = **41**; events +2 (T-05-V3's REQUESTED + DECLINED) = **26**. The run-C dump reads exactly **41 / 26**. The dump also shows the T-20c forged grant row retained (its ALLOWED `vault_reads` row references it — FK 23503 on delete, recorded in the phase-7 log, not forced), as in run 3's shape.

## 7. What changed in the world because of V3 — stated plainly

- For `saved_message`, the gate no longer distinguishes a properly seated grant from a forged one (T-20c-V3 proves the inversion). This is true of **every** grantable kind in V2 — the seal was the only kind-level exception — and the delta names it as a limit, not a surprise: protection for saved messages now rests on the same things that protect every other kind (the seating trigger's consent checks on the honest path, the owner-only approval record, key custody), and a forged grant over a saved message is exactly as visible in the ledger as any other read: it cannot happen silently.
- The §10.5 COLLECTIVE question is untouched by V3 and still fails closed (T-12b passed unchanged in every run).
- **T-12b's seeded-key observation reproduced identically** in V3's runs (a builder-seated team key row is visible to an authenticated `SELECT` with no policy) — carried as an observation, not scored, exactly as run 3 recorded it; the fix-or-accept call remains the Director's, and SHIM-1 still means the local room cannot prove the production grant state either way.

## 8. What a pass does NOT prove

1. **Not production.** This ran in a disposable local cluster under the four declared shims. V3 is **not applied to production**; the apply is a separate, Director-gated step through the dashboard route, and nothing here pre-verifies it.
2. **SHIM-1 stands.** The local `service_role` is a bare role with no BYPASSRLS and no table grants, so T-21b's local denials are privilege-absence. V3 changes no grants, so run 3's reasoning carries: the live T-21b proof stands on the production probe recorded at the V2 apply, not on this room.
3. **The ask's origin is not provable by the machinery** (delta §3, limit 2): the recorded approval is the consent artifact; whether the citizen's words reached the caller undistorted is a property of the surface and the key's custody, not of this layer.
4. **Purpose text remains caller-supplied** (delta §3, limit 1) — a receipt proves *which item, which version, whose approval, which task*; the purpose string is evidence of what the caller claimed, nothing more.
5. **No concurrency proof beyond the legs run.** The races exercised are the plan's (approve/decline, approve/revoke, the T-17 interleavings); no new adversarial interleavings were invented for V3, and the two oracle corrections in §4 are a reminder that race *expectations* deserve the same suspicion as race code.
6. **The runner is the maker.** This report is the battery seat's own account. The separate cold verification (`run-v3-verification.md`) re-counts these logs and re-derives the decisive rows from the preserved dump without trusting this report's arithmetic; V3's PASS stands or falls on that reading.

## 9. Evidence & teardown

Harness: `run-v3-scratch/` beside this report — scripts (including `phase8.py` and the corrected `phase6b.py`, whose comments carry both corrections), `logs/` (run C), `logs-runA/` and `logs-runB/` (the stopped runs, preserved whole, with their `state.json` snapshots), `evidence/final-dump.txt` (run C), `state.json` (run C). The cluster was stopped and its data directory deleted after the dump; the scratch server binaries and bundled `pg8000` remain part of the harness, as in run 3.
