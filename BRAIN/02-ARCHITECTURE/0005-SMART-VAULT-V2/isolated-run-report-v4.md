# Smart Vault V4 — Isolated Run Report

**Migration:** `vault-v4.migration.sql` — 40,107 bytes, sha256 `7c83645f4895c8bf60c7ecb40b455f7e6e06fc7ba27a3c6dc6a36df2d0d55a79` (pglast: 38 statements, parse clean)
**Design:** `v4-design-delta.md` · **Program:** `v4-program-design.md`
**Room:** disposable local PostgreSQL 16.16 (Zonky embedded binaries), `run-v4-scratch/`, socket-only, port 55444. Production never touched. Apply chain: shims → V1 → V2 → V3 → V4, stop at first error.
**Shims:** SHIM-1…4 as in runs 1–3, plus **SHIM-5**: a minimal `auth.users (id, raw_app_meta_data)` stand-in — production Supabase has the real table; `vault_provision_alias` writes the alias claim there where reachable, and the battery proves that write against the stand-in's two columns, the only ones the function touches.

## 1. Result

**248 assertions PASS, 0 FAIL, zero stops in the passing run.** All eleven phases completed, plus the final evidence dump.

| Phase | Content | PASS |
|---|---|---|
| 1 | T-01…T-04 (V1 gates, key wall) | 17 |
| 2 | T-05…T-07 (ask + approval) | 18 |
| 3 | T-08…T-11 (gate ladder) | 19 |
| 4 | T-12 (citizen isolation) | 4 |
| 5 | T-13/T-14 (receipts, version pin) | 8 |
| 5b | T-15…T-17 (ladder reasons) | 12 |
| 6 | T-18/T-18b (ONCE limit, race) | 18 |
| 6b | T-19 family (lifecycle races, "live") | 17 |
| 7 | T-20…T-23 (data layer, service path, claimed actor) | 33 |
| 8 | V3 legs (saved-message ruling) | 36 |
| 9 | **V4 legs (keys, G-01, G-04 origin lock)** | **66** |
| | **Total** | **248** |

Regression (phases 1–8) = 182: the V3 run's 181, with the labelled adaptations in §3 (net +1). Final state: 46 `vault_reads` rows, 41 `vault_events` rows, all 9 public triggers enabled (`tgenabled='O'`).

## 2. What the new legs proved (phase 9, 66 assertions)

- **Keys are a slot, not a pile (V4-N1…N4, 27).** Issue returns the raw key once; the table stores only its SHA-256 (asserted byte-equal to `sha256(raw)`); a second issue over a live key refuses; the list shows label/status/grantee and never key material. Rotation swaps the hash atomically — the old key then fails at the gate (`BAD_KEY`) and cannot file; the new key files, is approved, reads. Retirement stamps the slot; a retired key is a bad key; re-issue refills the slot with a fresh key. Another citizen's session sees none of it and can neither rotate nor retire the pair; no session can do anything. Live grants are untouched by key events (keys authenticate; grants authorize).
- **G-01 provisioning (V4-N5, 9).** The service path (JWT role claim `service_role`, no citizen session) provisions user→alias; the binding reads back; the shim `auth.users` row carries `smart_alias` (the claim written at its source). Same pair re-provisioned = idempotent true. Alias-to-another-user and user-to-another-alias both refuse. A citizen session defeats the path; a citizen-role claim defeats the path.
- **G-04 origin lock (V4-N6…N9, 27).** Happy path: the citizen records a specific ask over Message M → the grantee files against its id → the grant carries `saved_message_ask_id`, the ask flips to CONSUMED naming that grant → the citizen approves (her second, distinct act) → the read is ALLOWED and receipted. Refusals, all returning null and creating nothing: no ask id; a fabricated ask id; a mixed set (message + note) under one ask — and the refusal leaves the ask OPEN, unconsumed; replaying a consumed ask; an ask id presented for a non-saved request; another citizen's ask; an ask naming a different grantee; a cancelled ask. Ask misuse refuses too: an ask over a non-saved item, an ask over someone else's message, a cancel by a non-owner, any ask with no session. Forgery: the seating trigger raises `VAULT_SAVED_MESSAGE_ORIGIN` (55000) on a direct grant-item insert; and with the trigger disabled by the table owner (the T-20c construction), a seated ACTIVE origin-less grant still reads nothing — the gate denies `NO_LIVE_GRANT`.
- **Events (V4-N10, 3).** KEY events ledger ISSUED ×2 / ROTATED ×1 / RETIRED ×1 for the exercised pair; seven CITIZEN_ASK events; and a full-text sweep of every event detail in the run finds **no raw key and no key hash anywhere**.

## 3. Regression adaptations (each labelled in the phase source)

V4 changes three behaviours the V3 battery asserted the other way. Each inversion is the design working, and each is labelled `-V4` in the harness, never silently edited:

1. **T-05 leg 1 (phase 2).** V3: the grantee-filed five-item ask including Message M seats a PENDING grant. V4: the same call returns null and creates no grant — a set containing a saved message can only be filed against a citizen ask for exactly that message (2 assertions replace 4; downstream state returns to run 3's shape exactly).
2. **T-20 leg (a) (phase 7).** V3: a direct grant-item insert naming M succeeds. V4: the origin trigger raises (3 assertions replace 2).
3. **T-20c (phase 7).** V3: the forged ACTIVE grant over M reads TRUE. V4: the forge must bypass *both* seating triggers to seat, and the gate then denies `NO_LIVE_GRANT` (3 assertions replace 2, plus one added origin-trigger state check elsewhere in the phase).
4. **V3-N1 (phase 8).** The saved-message end-to-end leg now files through the citizen-ask road (one added assertion: the citizen records the ask); every other V3-N1 assertion is unchanged — same grant, same approval discipline, same receipt.
5. **T-22 (phase 7).** The visibility map gains the V4 run's own fixture item (…0202, B's saved message, PRIVATE, seeded by `02-seed-v4.sql`). Same assertion, wider fixture set.

## 4. Stops on the way (all oracle or design-guard defects, none machinery defects in V1–V3)

The battery stops at the first failure by rule; five stops preceded the passing run, each restarted from a fresh cluster:

1. **T-05-V3** — the §3.1 inversion, before its adaptation was written. Expected; adaptation labelled.
2. **T-20-V3** — the §3.2/3.3 inversions, same story.
3. **T-22** — the §3.5 fixture map.
4. **V4-N4** — harness oracle: pg8000 returns an empty tuple where the check expected an empty list. Check normalized to a length comparison.
5. **V4-N5 — the one real design defect the battery caught.** The provisioning guard tested `current_role`, which inside a SECURITY DEFINER function names the function's *owner* — so a call made under the `authenticated` role provisioned successfully. The guard now reads the **JWT role claim** (`auth.jwt() ->> 'role'`), the same claim source the vault's identity already trusts. Delta §3 amended with the reasoning; the corrected migration is the one that passed. This is the battery doing its job on V4's own new code, and it is recorded here rather than smoothed over.

## 5. What a pass does NOT prove

- **SHIM-1 stands** for the T-21b-class legs (local `service_role` never held Supabase default privileges; denials there are privilege-absence). V4 adds no new service-path table legs, but the posture claim for `vault_saved_message_asks` (all revoked from `service_role`) rests on the same local shape and must be re-proven live after apply, exactly like T-21b was for V2.
- **SHIM-5** proves the claim write against a two-column stand-in. Production's `auth.users` has the same two columns with the same names; the function's existence check + exception wrap means a differently-shaped production table degrades to "binding recorded, claim write is the host's" — it cannot half-write.
- The provisioning functions' EXECUTE is granted to `service_role`; the *claim* check is the enforcement (a caller with the citizen claim is refused even if it can execute). A caller with no JWT at all (direct database session as the owner) is refused by the same check — by design; an operator provisioning by hand sets the claim explicitly in-session, a deliberate act.
- Nothing here exercises PostgREST, the surface, or a real sign-in: G-01 closes the vault-side seam (binding + claim at source). The host must still call `vault_provision_alias` at account creation.
- The battery is single-cluster and sequential except the carried-over T-18b/T-19b concurrency legs; no new race legs were needed (V4's one atomicity claim — rotation — is a single UPDATE, exercised by N2's before/after hash assertions).
