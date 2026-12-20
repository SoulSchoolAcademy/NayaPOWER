# Smart Vault V4 Program — FINAL REPORT

**Program:** close the 17 gap actions in the citizen-surface registry so all 42 actions bind for real (Shawn's directive, 2026-12-19), including the COLLECTIVES RULE resolving spec §10.5 and the G-04 citizen-origination tightening. Keys first.
**Delivered by:** three forward-only migrations — V4 (keys, identity, origin lock), V5 (collectives), V6 (lifecycle & delivery) — each taken through the standing discipline: design delta → isolated battery (full prior regression + new legs, stop-on-first-failure) → scripted cold verification → land on main → ledger entry PENDING.
**Production state: NOTHING in this program is applied.** V1+V2+V3 remain the live machinery. The main seat applies from §1.

---

## 1. Apply order (exact)

Apply in this order, each file exactly as landed (sha256 in §2):

1. `supabase/migrations/20261219200000_smart_vault_keys_identity_v4.sql`
2. `supabase/migrations/20261219210000_smart_vault_collectives_v5.sql`
3. `supabase/migrations/20261219220000_smart_vault_lifecycle_delivery_v6.sql`

All three sit in the production ledger as `PENDING_REVIEW_NOT_PRODUCTION_APPLIED` (pending 36 / applied 168 at the final tip). After each apply, the live-proof legs owed are the T-21b class: the new tables' `service_role` posture, proven in the battery only against a shim role that never held Supabase's default privileges (SHIM-1) — V4's `vault_saved_message_asks` and `vault_alias_bindings`, V5's `vault_collective_members`, V6's `vault_bodies`, `vault_alerts`, `vault_summary_deliveries`, `vault_attestations`, `vault_shares`, `vault_area_policies`, `vault_deletion_receipts`, `vault_ingestion_sources`. Plus, after V4: the G-01 claim write against the real `auth.users` (SHIM-5 proved it against a two-column stand-in). Flip each ledger entry only with its live proof attached, as with V1–V3.

## 2. Per-migration record

| | V4 — keys, identity, origin lock | V5 — collectives | V6 — lifecycle & delivery |
|---|---|---|---|
| File | `20261219200000_smart_vault_keys_identity_v4.sql` | `20261219210000_smart_vault_collectives_v5.sql` | `20261219220000_smart_vault_lifecycle_delivery_v6.sql` |
| Bytes / statements | 40,107 / 38 | 59,768 / 68 | 50,002 / 97 |
| sha256 | `7c83645f4895c8bf60c7ecb40b455f7e6e06fc7ba27a3c6dc6a36df2d0d55a79` | `1544f49e16ca6346463181e0ef2c8514e5ca0bbedc04cdee50b9f8ac5630dd37` | `b36f52ea2b14c9e49aa84931abfcb0e74910764514edbfaeec1b26ca6932407e` |
| Battery | **248 PASS / 0 FAIL** (regression 182 + 66 new) | **303 PASS / 0 FAIL** (regression 247 + 56 new) | **372 PASS / 0 FAIL** (regression 303 + 69 new) |
| Cold verification | PASS — 43 checks | PASS — 41 checks | PASS — 46 checks |
| Migration landed | `53bb7658ef5fd5e21aac52a73b91e63f30d885d0` | `2f181d9050f42fa64712a150f50365ed79eb38c3` | `f9b18607ede98621260663a43ae796538a7834e9` |
| Docs landed | `f34f6b8d7d894c729ad1090284a468dad624a23e` | `9c04d25109a4d9c75965dc457f801dc5b571b399` | `421c3284e3ffe6f7800c5b51dba3c87dd2162180` |
| Ledger | pending (verified at tip) | pending (verified at tip) | pending — appended at `e312400dd743dd7d028bb9683aaa5c0189f7a83c` (35 → 36, applied stays 168, parsed-diff clean) |

Every landed file was read back at its commit and byte-compared against the battery-tested bytes. Battery totals carry the documented T-19b lawful-race nondeterminism (the phase asserts the winning branch; totals move by one assertion between its two lawful histories — V5's run read 247 regression on one branch, V6's preserved prior run read 373 total on the other; both histories are in the preserved logs).

## 3. The 42-action closure table

The 25 actions that already bound at program start (11 function-bound, 14 table-bound) bind unchanged; they are listed for completeness. The 17 gap actions follow with their final verdicts. **Grades:** CLOSED = machinery complete in this program · VAULT-SIDE CLOSED = everything the vault layer can honestly own is built; a named external leg remains, with its owner · NOT CLOSED = would be stated with its reason (none).

### Function-bound (11) — unchanged, re-regressed in every battery

| Action | Bound by |
|---|---|
| F-01 Read session alias | `vault_session_alias()` |
| F-02 Create an ask | `vault_request_read(...)` (V5 collective branch; V6 area-policy weave — same function, final form in V6) |
| F-03 Approve ONCE | `vault_approve_grant(grant, 3600)` |
| F-04 Approve TASK | `vault_approve_grant(grant, ttl)` |
| F-05 Decline an ask | `vault_decline_grant(grant)` |
| F-06 Revoke a grant | `vault_revoke_grant(grant)` |
| F-07 Close a grant | `vault_close_grant(grant)` |
| F-08 Gated read attempt | `may_read_v2(...)` (final form in V5: collective + origin branches) |
| F-09 Classify a kind as sealed | `vault_kind_is_sealed(kind)` (V3's empty sealed set stands) |
| F-10 Owner open predicate | `may_read(...)` (owner-only stub, as scoped in the registry) |
| F-11 Share predicate | `may_share(...)` (the share *act* is now G-15's ledger, below) |

### Table-bound (14) — unchanged

| Action | Bound by |
|---|---|
| T-01 Load Node home / asks / areas | SELECT over `citizen_vaults`, `vault_items`, `vault_grants`, `vault_grant_items`, `vault_reads` (RLS) |
| T-02 Load an item's full state | SELECT `vault_items` + covering grants/items + `vault_reads` |
| T-03 Load receipts / live ledger | SELECT `vault_reads` + `vault_grants` + `vault_grant_items` + item titles |
| T-04 Load technical record | SELECT, technical field set (as T-03) |
| T-05 Load attempt alerts in-surface | SELECT `vault_reads` DENIED — **strengthened by V6**: `vault_alerts` is now written by the machinery itself (G-11) |
| T-06 Weekly summary in-surface | Aggregate SELECT — **strengthened by V6**: `vault_weekly_summary()` computes it (G-12) |
| T-07 Organise / label an item | UPDATE `vault_items.organized` |
| T-08 Save / unsave an item | UPDATE `vault_items.saved` |
| T-09 Publish (visibility) | UPDATE `vault_items.visibility='PUBLIC'` |
| T-10 Enqueue projection | INSERT `vault_projection_outbox` |
| T-11 Unpublish | UPDATE `vault_items.visibility='PRIVATE'` (the receipted act is G-15) |
| T-12 Record share history | INSERT `vault_events` (narrative; the evidence-grade record is G-15's `vault_shares`) |
| T-13 Create PERSONAL vault row | INSERT `citizen_vaults` (self policy) |
| T-14 Load collective status | SELECT over vault tables — **transformed by V5**: collective visibility is roster-based, the team-alias road closed (G-14) |

### The 17 gaps — final verdicts

| Gap | Verdict | Bound by (named machinery) | External leg, if any |
|---|---|---|---|
| G-01 Alias provisioning | **VAULT-SIDE CLOSED** (V4) | `vault_provision_alias` + `vault_alias_bindings` + `vault_alias_for_user` — service-claim only, idempotent, claim written at the `auth.users` source where reachable | The host signup/repair flow must *call* it (owner: host/identity lane) |
| G-02 Body substance | **CLOSED** (V6, vault store) | `vault_bodies` + `vault_put_body` / `vault_open_body` / `vault_resolve_body` — hash and body move in one write; the V2 guarded assumption is machinery for vault-stored substance | Foreign `body_ref` stores stay their owners' duty; the resolver declines them by name |
| G-03 Sealed inventory / retention / deletion proof | **VAULT-SIDE CLOSED** (V6) | `vault_deletion_receipts` + `vault_record_deletion_receipt` (service-claim only: it can record a deletion, never cause one) + `vault_deletion_summary` | The mail layer runs the retention clock, deletes across its stores/backups, and calls the recorder (owner: mail lane) |
| G-04 Saved-message citizen-ask gating | **CLOSED** (V3 + V4) | V3 unsealed the kind; V4's origin lock: `vault_citizen_ask_saved_message` / `vault_cancel_saved_message_ask` + `vault_saved_message_asks` + seating trigger + gate branch — a saved-message grant can only be *born* from the citizen's own recorded ask | — |
| G-05 Change selection | **CLOSED** (V6) | `vault_amend_grant_items` — PENDING only, strict narrowing, supersede-and-receipt | Widening remains decline + new ask, by design (the grantee's road) |
| G-06 Approval-time changes | **CLOSED** (V6) | `vault_amend_grant_mode` (PENDING) + `vault_extend_grant` (ACTIVE, within the consented mode cap, refuses rather than clamping) | Mode switch on an ACTIVE grant stays impossible by design (revoke + new ask) |
| G-07 Key list | **CLOSED** (V4) | `vault_list_keys` — label/status/grantee only, never key material | — |
| G-08 Key issue | **CLOSED** (V4) | `vault_issue_key` — raw key returned exactly once; hash-only storage; one slot per citizen–Naya pair | — |
| G-09 Key rotate | **CLOSED** (V4) | `vault_rotate_key` — atomic hash swap; the old key fails at the gate from the same write | — |
| G-10 Key retire | **CLOSED** (V4) | `vault_retire_key` — stamps the slot; a retired key is a bad key; live grants untouched (revoke is separate, by design) | — |
| G-11 Delivery + seen state | **VAULT-SIDE CLOSED** (V6) | `vault_alerts`, written by triggers on the ledgers themselves (unforgeable, no call site can forget) + `vault_mark_alert_seen` | Push/badge channels outside the surface (owner: host lane) |
| G-12 Weekly summary delivery | **VAULT-SIDE CLOSED** (V6) | `vault_weekly_summary` / `vault_weekly_summary_for` + `vault_summary_deliveries` outbox + `vault_enqueue_weekly_summaries` (service path); pg_cron registration attempted only where the extension exists (guarded DO) | The sending channel and scheduling (owner: host lane) |
| G-13 Prove-My-Vault attestation | **CLOSED** (V6) | `vault_prove_my_vault` + `vault_attestations` (own append-only ledger; writes nothing to `vault_reads` — proven) | Two legs are reported **UNPROVEN by name** inside every attestation, never as passed: foreign-store hash-to-substance sampling, and backup/log isolation (invisible from inside the database) |
| G-14 Collective consent | **CLOSED** (V5) | Roster + origin stamps + replaced gate/request/lifecycle set: `vault_collective_register`, `vault_collective_set_member`, `vault_collective_remove_member`, `vault_collective_transfer_stewardship`, `vault_collective_create_item`, `vault_collective_contribute_item`, authority helpers — steward/admin grant GROUP content; MEMBER-origin content only ever by its contributor; every refusal receipted; member-visible receipts; the T-12b team-alias road closed and now a scored leg (0, was 1) | The roster's first steward is seated by the service path at registration — the identity lane's act, same trust shape as G-01 |
| G-15 Share recall + evidence receipt | **CLOSED** (V6) | `vault_shares` (append-only, machinery-written) + `vault_publish_share` / `vault_unpublish_share` / `vault_recall_share` with exact travelled accounting in every receipt | Consumed projections cannot be recalled — the RECALL receipt states how many had already travelled. A fact about the world, recorded, not a defect repaired |
| G-16 Universal-save ingestion | **VAULT-SIDE CLOSED** (V6) | `vault_ingest_item` — the single save road: pin-validated, provenance-stamped, evented, idempotent per (vault, ib_id) — + `vault_ingestion_sources` coverage registry | Every app must adopt the road as its save path (owner: each app's lane). New object classes need a kind-extension migration by the Director's word — named, not smuggled in |
| G-17 Area policies | **CLOSED** (V6) | `vault_area_policies` + `vault_set_area_policy`, enforced at request time inside the final `vault_request_read`; collective refusals receipted `AREA_POLICY` | Policies bind future asks only; live grants are never rewritten by a policy change (revoke is the remedy) — by design |

**Summary counts:** 42 actions — 25 bound before the program, 17 gaps at program start → **12 CLOSED + 5 VAULT-SIDE CLOSED with named external legs (G-01 host · G-03 mail · G-11 host · G-12 host · G-16 each app's lane) + 0 NOT CLOSED.** Every action now binds at the vault layer; the five external legs are other lanes' adoption acts, each named with its owner, none of them vault machinery.

## 4. The defects the batteries caught (the proof standard working)

1. **V4 — the provisioning guard read the wrong role signal.** `vault_provision_alias`'s first draft tested `current_role`, which inside a SECURITY DEFINER function names the function's *owner* — a call under the citizen role provisioned successfully in the battery (stop V4-N5). The guard now reads the JWT role claim, the same claim source the vault's identity already trusts. Delta §3 amended; the corrected migration is the one that passed and landed.
2. **V5 — the unconditioned policy branch.** The first RLS draft kept V1's personal branch (`alias = session`) unconditioned — and a collective item's alias *is* the team alias, so the team session saw 3 collective items: the shared-alias road walked back in through the row's own alias column (stop V5-N7). Every personal branch is now conditioned on the vault being PERSONAL; collective visibility flows only through the roster. Delta §5 amended with the lesson.
3. **V6 — a design-stage catch, one stage earlier.** The first amend draft closed the superseded original as `CLOSED`; V2's shape constraint refused it (CLOSED is reserved for once-approved grants) and the design corrected to `REVOKED` + `close_reason = SUPERSEDED_BY_AMENDMENT` before the passing runs. Recorded in the V6 delta §2.
4. **Carried erratum (V3 line, restated for the record):** the T-19b "exactly one winner" expectation overclaims against the lifecycle functions' own contracts (revoke lawfully accepts PENDING or ACTIVE); both lawful race histories are correct and the batteries assert the winner's branch. No machinery change resulted.

## 5. V6's road here (stops and state, plainly)

Neither completed V6 battery run stopped on anything: the inherited run (373 PASS / 0 FAIL, logs preserved under `run-v6-scratch/logs-prior-coordinator/`) and the finisher lane's fresh-cluster re-run (372 PASS / 0 FAIL — the same battery on the other T-19b branch) agree on every phase but that one documented branch. The inherited progress note ("six of nine sections written, no report") was stale on arrival: the migration was complete and the battery had in fact run; the finisher lane established both by inspection, preserved the prior evidence, re-ran from a wiped cluster, and wrote the report and this verification line itself. The V6 cold verifier's first pass failed four of its own checks — all four verifier defects (label counts taken from source grep; one check aimed at a column the dump doesn't print), diagnosed against source, corrected, and recorded in `run-v6-verification.md`, not buried.

## 6. Honest limits (what this program does not claim)

- **Nothing here is production-proven.** All proof is isolated-room proof on byte-identical files; the live legs in §1 are owed after apply, per migration, exactly as T-21b was owed — and discharged — for V2.
- **SHIM-1 stands** wherever a battery leg touches the service path: local denials are privilege-absence; the S11 revokes are load-bearing only in production.
- **Claimed-actor honesty is unchanged:** refusal receipts on a collective's ledger are written before key validation, so a refused ask names a *claimed* grantee — the same honesty as `vault_reads` has always carried, stated in the V5 report rather than discovered later. An unauthenticated caller can leave refusal receipts; they cannot create grants, and every receipt is member-visible, so the noise is itself evidentiary.
- **Removal is prospective** (V5): visibility and authority end at removal; nothing un-reads what a member already read.
- **Purpose text remains caller-supplied** at ask filing (the G-04 limit carried from V2/V3): it is shown to the citizen at approval; the machinery binds items, versions, task, and time — not the truth of the words.
- **The attestation's two UNPROVEN legs stay unproven by this program** (G-13): foreign-store substance sampling and backup/log isolation are not vault-provable and are named in every attestation record.
- **No new deny reasons were created** anywhere in V4–V6; the ladder's vocabulary is exactly V2's, with `COLLECTIVE_NO_CONSENT` narrowed by V5 to the unregistered case and collective refusals receipted as events with named reason classes.
