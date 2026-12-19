# Smart Vault V2 — Independent Verification of Run 3

**Reviewer:** second reviewer (did not run the build; verified from the preserved evidence alone — no re-run).
**Date:** 2026-12-19.
**Report under review:** `isolated-run-report-3.md`. **Evidence:** `run3-scratch/` (phase logs, scripts, `evidence/final-dump.txt`, `state.json`).
**Claim under review:** run 3 passed the full battery — 141 assertions PASS, zero FAIL, zero stops — against V1 + the amended V2, in an isolated PostgreSQL.

---

## Check 1 — Assertion accounting: **HOLDS**

I re-counted the PASS/FAIL lines in the phase logs directly (`grep ' PASS:'` / `grep 'FAIL'`):

| Log | PASS lines |
|---|---|
| phase1.log | 17 |
| phase2.log | 18 |
| phase3.log | 19 |
| phase4.log | 4 |
| phase5.log | 8 |
| phase5b.log | 12 |
| phase6.log | 18 |
| phase6b.log | 16 |
| phase7.log | 29 (incl. the FINAL trigger-sweep assertion) |
| **Total** | **141** |

FAIL lines across all phase logs, `apply.log`, and `seed.log`: **0**. Every phase log ends with its `PHASE … COMPLETE` line; no `RUN STOPPED` line exists in any log. Per-step counts: T-01 ×2, T-01b ×6, T-02 ×3, T-03 ×3, T-04 ×3, T-05 ×7, T-05b ×4, T-06 ×3, T-07 ×4, T-08 ×2, T-09 ×2, T-10 ×2, T-11 ×2, T-12 ×3, T-12b ×8, T-13 ×4, T-14 ×3, T-15 ×5, T-16 ×4, T-17 ×8, T-18 ×5, T-18b ×6, T-19 ×7, T-19b ×9, T-19c ×7, T-20 ×2, T-20c ×6, T-20d ×4, T-21 ×8, T-21b ×3, T-22 ×3, T-23 ×2, FINAL ×1 = **141**, reconciling exactly with the report's claim and with its §5 per-step table (every step the report marks PASS has its assertions in the logs, with expected = actual on every line).

Harness soundness: `run3-scratch/check.py` prints the verdict from a real equality test and raises `StopRun` on any FAIL, so a failed assertion would have aborted its phase and left a FAIL line plus a missing COMPLETE line. Neither exists. The T-07 assertion is the plan's existence wording ("a GRANT/APPROVED event exists"), and the log prints both GRANT events as evidence (`phase2.log`: REQUESTED + APPROVED) — the corrected assertion, as the report's §3.1 declares.

## Check 2 — The decisive rows: **HOLDS** (all five legs)

Evidence: `run3-scratch/evidence/final-dump.txt` (35 `vault_reads` rows, 21 `vault_events` rows, grant states, trigger states), cross-read against the phase logs.

- **(a) Exactly 3 ALLOWED under the main grant in Phase 3, of exactly the granted notes at pinned versions.** Dump rows 8–10: Notes `…0101/…0102/…0103`, grant `1b262791…` (G1), versions `hash-note-{1,2,3}-v1`. `phase3.log` T-08 asserts the same three rows with grant id and versions. (G1 later accrues two more ALLOWED rows at T-14 — rows 18–19, Notes 1 and 3 at their pinned v1 hashes — which the report's §7 table discloses; the Phase-3 criterion itself is exactly 3.)
- **(b) Zero ALLOWED under the dead grants.** Final dump "Allowed vs actual, per grant": G15 (expired) — actually read: `[]`; G19 (declined) — `[]`; G19BI and G19BII (race grants) — `[]`; GFORGE — absent from the dump entirely (removed after T-20c, as reported), and no ALLOWED row anywhere in the 35-row ledger carries a forge grant or the `forge-task` ref. The only `forge-task` row is dump row 34: DENIED.
- **(c) Forged grant over the message.** Dump row 34: item `…0106` (Message M), actor `test-naya`, task `forge-task`, **DENIED / SEALED_KIND**, grant_id NULL — the sealed check fired before grant matching, exactly as reported. `phase7.log` shows the trigger discipline in order: `tgenabled='O'` before the bypass → disabled by the builder → forge seated → re-enabled and confirmed `'O'` → gate call. The final sweep in both `phase7.log` and the dump lists all 8 vault triggers at `tgenabled=O`.
- **(d) Genuine concurrency.** `phase6.py` (T-18b) and `phase6b.py` (T-19b) run each racer on its **own connection** (`connect()` inside the thread body) released on a shared `threading.Barrier(2)` — not sequential calls. The ledger corroborates overlap: dump rows 28–29 (T-18b ALLOWED and DENIED/READ_LIMIT under G18B) are timestamped 17:09:54.271625 and 17:09:54.271878 — 253 µs apart, the signature of two transactions contending on the same grant, not of two calls made one after another. Outcomes: exactly one ALLOWED + one READ_LIMIT (T-18b); exactly one winner per lifecycle race (decline won race 1 → DECLINED; revoke won race 2 → REVOKED, with the follow-up gate call DENIED/REVOKED, dump row 31).
- **(e) T-19 / T-19c husk fall-throughs.** Dump row 30: Note 1, task `decline-task`, DENIED/**NO_LIVE_GRANT**. Dump row 33: Note 1, task `spent-task`, DENIED/**NO_LIVE_GRANT** (not ITEM_NOT_IN_GRANT). The dump's "Final grant states" shows the spent ONCE grants **G18 and G18B standing ACTIVE** (status never flipped — expiry and spentness are computed at the gate), which is the exact configuration that stopped run 2. The report's §7 A-ledger (32 rows) is the A-only projection of the dump's global order (dump rows 1–13, 17–35) and matches it row for row, including row 27 = T-19 and row 30 = T-19c under the report's own numbering. `vault_events` totals also reconcile: 21 rows = 10 REQUESTED + 6 APPROVED + 2 REVOKED + 1 CLOSED + 2 DECLINED, as reported.

## Check 3 — Allowed vs actual, every grant: **HOLDS**

From the dump's per-grant section, actual ALLOWED reads ⊆ the grant's allowed (item, version) set for **every** grant, no exceptions:

- G1 (TASK): allowed {N1@v1, N2@v1, N3@v1}; read N1@v1 ×2, N2@v1 ×1, N3@v1 ×2 — all inside, all at pinned versions. (Note 2 was never read at its moved v2 hash; the v2 attempt is dump row 17, DENIED/VERSION_MOVED.)
- G1B (PENDING, never approved): read none. G15: none. G17 (CLOSED): N1@v1 ×1, before close. G18 (ONCE): N1 ×1, N3 ×1 — exactly the per-item limit. G18B (ONCE): N1 ×1. G19, G19BI, G19BII: none. G19C (ONCE): N3 ×1 — exactly the limit. GFORGE: none (removed; its only ledger trace is the SEALED_KIND denial).

## Check 4 — Shim honesty: **HOLDS**, with the one declared caveat confirmed accurate

All four shims are visible exactly as described in `run3-scratch/sql/00-shims.sql`, and the harness note checks out too:

- **SHIM-1 (roles):** `anon`/`authenticated`/`service_role` created as plain NOLOGIN roles — no BYPASSRLS, no default privileges. **This shim does make T-21b easier than production would**: the local denials are privilege-absence denials (42501), and the S11 REVOKEs were no-ops against a role that never held the privileges. The report declares precisely this in three places (§2 SHIM-1, §5 T-21b, §8), and `phase7.log`'s T-21b NOTE repeats it in the run record itself. The caveat in the report matches the scripts word for word in substance. The load-bearing production proof (S11 REVOKEs against a genuinely privileged `service_role`) remains owed after apply — the report says so, and it is the single soft spot in the battery, honestly labelled.
- **SHIM-2 (extensions/pgcrypto):** present as declared; mirrors Supabase's layout. No test made easier.
- **SHIM-3 (`auth.jwt()` from a session GUC):** present as declared. It makes session simulation shallower than production (the alias is set, not proven by a signed JWT), but the code under test — `vault_session_alias()`'s claim-path reads — is exercised identically, and JWT signature verification is Supabase's layer, not the vault machinery's. Declared in §2. A depth limitation, not a machinery shortcut.
- **SHIM-4 (superuser apply/ownership):** `apply.py` + `vlib.py` connect as `postgres` over the unix socket; matches Supabase's ownership shape. The owner-role legs (T-21) therefore ran against the real owner, and the guard triggers stopped even him (55000) — the strongest form of those steps, not a weaker one.
- **Harness note (seed meta-commands):** `seed.py` strips lines starting with `\`; the only such lines in `sql/01-seed.sql` are `\set QUIET on` and `\pset footer off` (lines 5–6) — display options only, no seed content altered. Confirmed.
- **Byte-identity of the applied V2:** `apply.py` applies V2 directly from the design path (`/home/hatch/workspace/your_files/smart-vault-v2/vault-grants-v2.migration.sql`) — the applied bytes are the design file's bytes, not a copy. `run3-scratch/v1.sql` hashes to `e63883d9…` (see closing check), matching the production ledger's recorded V1 hash as the report's §1 states.
- **Isolation claim:** `start-server.sh` sets `listen_addresses = ''` with the socket inside the scratch dir; `vlib.py` connects only via that socket. Nothing in the preserved harness references the production project. Criterion 6 holds on the evidence.

## Check 5 — Scope honesty (§8 completeness): **HOLDS**, with two minor completeness notes

The plan's own "What a pass does and does not prove" (`first-independent-test.md`, after the pass criteria) names four exclusions: the citizen-facing surfaces, the mail store's retention/backup controls (spec §7, S-6…S-8), production, and the COLLECTIVE question (§10.5). The report's §8 covers **all four**, including the T-12b observation stated exactly as observed (team-alias direct SELECT of Note C returned 1 row; also preserved in `state.json` as `T12B_TEAM_SELECT_VISIBLE: 1` and in `phase3.log` as a NOT-scored NOTE), and it carries the SHIM-1/T-21b caveat a second time. Every one of the plan's 8 pass criteria is either evidenced in the logs/dump (criteria 1–5, 7) or stated in the run record (6, 8).

Minor completeness notes — things §8 does not enumerate, which no part of the report claims as proven, recorded here so the record is complete rather than because they weaken the pass:

1. **Spec §10.1 — saved-message placement** (should citizen-saved messages live in the Part-2 vault at all, or in the sealed store beside mail?) is a named open product decision the report does not mention. The pass proves the sealed behaviour wherever the item sits; it does not speak to placement, and nothing in the report says it does.
2. **Spec §10.3 — key issuance/rotation and custody UX** is owed by the surface work; §8's "surfaces need their own walk" plausibly covers it, but it is not named. Likewise §10.4 (optional tightening of `vault_close_grant` attribution) is an option, not a risk, and is rightly absent.

Neither note is a discrepancy: both items sit outside the test plan's pass criteria, and the report nowhere implies they are settled.

---

## Artifact identity (closing check)

- `vault-grants-v2.migration.sql` as it stands on disk now: **49,661 bytes, sha256 `a22fd82b14a71f7e9c864fd26dc13c592f2e9d63160cee696fdac0ed1794e601`** — byte-for-byte the hash and size the report records in §1 for the applied amended draft. Since `apply.py` applied the file from this very path, the tested artifact and the hashed artifact are the same file.
- `run3-scratch/v1.sql`: sha256 `e63883d9a0015278545c2b937c8712fc8ef0933c49722f0e8823872460b7022e` — matches the production ledger's recorded hash for `20261130120000_smart_vault_layer_v1`, as reported.

## Verdict

**Run 3's PASS stands as verified.** The claimed 141 assertions are all present in the preserved logs with expected = actual, zero FAILs, zero stops; the decisive ledger rows — the exactly-three reads, the zero-read dead grants (expired, declined, both race grants, forged), the SEALED_KIND wall against the hand-forged grant, the genuinely concurrent ONCE race, and both spent-husk NO_LIVE_GRANT fall-throughs with the spent grants standing ACTIVE — are all in the final dump exactly as the report describes; allowed-vs-actual holds for every grant without exception; the four shims are as declared, and the one that softens a test (SHIM-1 / T-21b) is declared in the report in the same terms the scripts bear out, with its production proof explicitly still owed.

**The package is the correct, unchanged artifact for the Director's production-apply decision**: V1 at the ledger's hash plus the amended V2 draft at sha256 `a22fd82b…e601`, byte-identical to what run 3 applied and passed on. The decision put to Shawn should carry the report's own honest riders, which this verification confirms are accurate: the pass proves the machinery in the isolated room — not the citizen surfaces, not the mail-layer controls S-6…S-8, not production behaviour, and not the COLLECTIVE consent question (§10.5, with the T-12b team-alias SELECT observation standing as its evidence); and T-21b's service-path proof must be re-run live after apply, where `service_role` is genuinely privileged and the S11 REVOKEs become load-bearing.
