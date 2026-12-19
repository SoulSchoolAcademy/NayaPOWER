# Smart Vault — Production Apply Packet

**For:** Shawn (the apply is your tap — nothing in this packet has been run against production)
**Prepared by:** Naya Resolve, 2026-12-19
**State:** Both files are landed in the repo, byte-identical to the tested package, and registered in the production ledger as *pending*. Production is untouched.

---

## 1. What you are approving

Two files, run once each, in order, in the production database. The first (V1) creates the Smart Vault itself — its five tables and its two gate functions. The second (V2) adds the permission machinery on top — per-item, per-task, expiring grants, and the receipt ledger — and replaces V1's standing-key gate with the grant-checked gate your two-vault law requires. Nothing else changes: no existing table is altered, no existing data is touched, and no citizen data exists in the new tables yet — they are born empty.

## 2. What the proof established — and what it did not

The exact package you are being asked to apply (V1 + V2, byte for byte) was built in an isolated test database and run through the full battery: **141 checks, 0 failures**, then a second reviewer re-verified the preserved evidence cold and confirmed the pass with zero discrepancies. The heart held under every attack the plan names: exactly the 3 granted notes were read, the ungranted 4th never; a hand-forged grant over a message was refused at the sealed wall; expired, declined, revoked and raced grants read nothing; two sessions racing one single-use grant produced exactly one read.

Honest riders — the pass does **not** cover these:

- **One leg must be re-run live after your apply.** The test for the service-role path (T-21b) ran locally against a stand-in service role that never held real privileges, so the protective revokes in V2 were no-ops there. In production the service role is genuinely privileged and those revokes become load-bearing — that leg gets its real proof only after apply, and it is first on Resolve's live-proof list (step 4 below).
- **No citizen surface exists yet.** This apply builds the vault machinery only. The screens where a citizen opens their Node, sees grants and receipts, and revokes in one tap are a later step and need their own walk.
- **The mail layer's own controls (spec S-6…S-8)** — retention clock, backup/log isolation for the sealed side — are not part of this package or its proof. Mail's current protection at its own tables stands as verified Dec 17–19; the vault-layer sealed-side controls remain separate, named work.
- **The COLLECTIVE question (§10.5) is still yours to rule.** Who may approve a read for a collective/team vault is undecided. Until you rule, the machinery fails closed there — a team-alias road observed in testing stays shut by the gate, and no grant can open it.

## 3. The apply — exact steps

You will paste two files into the Supabase SQL editor, one after the other. Take each file's text from the repo at the pinned links below — that guarantees the pasted text is the tested text (each file's fingerprint is given so anyone can confirm it).

**File 1 — V1, the Vault itself**
- Repo path: `supabase/migrations/20261130120000_smart_vault_layer_v1.sql`
- Open it here: https://raw.githubusercontent.com/SoulSchoolAcademy/NayaPOWER/42c4d4376145c59b8bb5de57d9f872c33257e245/supabase/migrations/20261130120000_smart_vault_layer_v1.sql
- Fingerprint (SHA-256): `e63883d9a0015278545c2b937c8712fc8ef0933c49722f0e8823872460b7022e` · 22,723 bytes · 61 statements

**File 2 — V2, the permission machinery**
- Repo path: `supabase/migrations/20261219180000_smart_vault_grants_v2.sql`
- Open it here: https://raw.githubusercontent.com/SoulSchoolAcademy/NayaPOWER/42c4d4376145c59b8bb5de57d9f872c33257e245/supabase/migrations/20261219180000_smart_vault_grants_v2.sql
- Fingerprint (SHA-256): `a22fd82b14a71f7e9c864fd26dc13c592f2e9d63160cee696fdac0ed1794e601` · 49,661 bytes · 51 statements

**Steps:**

1. Open the Supabase dashboard for the NayaNET project → **SQL Editor** → **New query**.
2. Paste the **entire contents of File 1 (V1)**. Run it. It should complete with success and no errors.
3. Open a **new** query. Paste the **entire contents of File 2 (V2)**. Run it. It should complete with success and no errors.
4. Tell Resolve both runs succeeded (a screenshot or the word "done" is enough).
5. **If either run shows an error: STOP.** Do not re-run it, do not edit the text, do not improvise a fix. Copy the error message exactly as shown and send it to Resolve. (Re-running a half-applied file can tangle the state; the error text tells us exactly where it stopped, and the fix gets its own verified packet.)

One cosmetic note: V2's header comment still says "DRAFT — NOT filed in the repo." That text was part of the tested bytes, so it was landed unchanged on purpose — the fingerprint above, not the comment, is what identifies the file. The comment describes the draft's state on the morning it was tested; the ledger entry is the live record of its state now.

## 4. What happens immediately after your apply

Resolve runs the live proof, in this order, and reports each result:

1. **Existence probes (read-only):** confirm all eight tables and the gate functions now answer in production.
2. **The live battery legs that are safe against production** (the test plan's production-safe subset, run with a dedicated test citizen): the granted/ungranted read pattern, expiry, revoke, the sealed-message wall — and **first among them the T-21b service-path re-run**, the one leg the isolated room could not truly prove.
3. **Ledger flip:** both entries move from *pending* to *production-applied* in `supabase/PRODUCTION-MIGRATION-LEDGER-V1.json`, with the live proof attached, landed on main the same pass.

If any live leg fails, that is reported plainly with the failing evidence — and the rollback below is the road back.

## 5. Rollback — if it is ever needed

Both files are **additive only**: they create new tables and functions and alter no existing table; the new tables hold no citizen rows. So a rollback never touches anything that existed before. It removes V2's objects first, then V1's, in this order (a rollback, if ever called for, gets its own verified packet with the exact commands — this list is the map, not the script):

**Remove V2's objects first:**
- Tables: `vault_reads`, `vault_grant_items`, `vault_grants` (their indexes and self-read policies go with them)
- Functions: `may_read_v2`, `vault_request_read`, `vault_approve_grant`, `vault_decline_grant`, `vault_revoke_grant`, `vault_close_grant`, `vault_kind_is_sealed`, `vault_guard_reads_append_only`, `vault_guard_grant_item_not_sealed`, `vault_guard_outbox_not_sealed` (their guard triggers go with them)
- Restore `may_read` to V1's original definition (it is in File 1)

**Then remove V1's objects:**
- Tables: `vault_access_keys`, `vault_projection_outbox`, `vault_events`, `vault_items`, `citizen_vaults` (their triggers and policies go with them)
- Functions: `may_read`, `may_share`, `vault_session_alias`, `vault_guard_saved_lifecycle`, `vault_guard_events_append_only`, `vault_record_item_delete`, `vault_touch_vault_stats`, `vault_touch_item_updated_at`

After a full rollback the database is exactly as it is today — which is the state the Dec-19 probes verified.

---

**Receipts for this packet's preparation (2026-12-19):** V2 landed on main in commit `70b10a0085a45b5d4307acbba02dd7bd752be010`; read back at that ref: 49,661 bytes, SHA-256 `a22fd82b…e601` — byte-identical to the tested draft. Ledger entry landed in commit `42c4d4376145c59b8bb5de57d9f872c33257e245` (current main); read back and parsed: V2's entry present in the pending list, V1's entry and all others untouched. Full proof record: `isolated-run-report-3.md` and `run3-verification.md` in this folder.
