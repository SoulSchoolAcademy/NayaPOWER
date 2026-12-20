# Smart Vault V4 Program — closing the 17 surface gaps

**Directive (Shawn, 2026-12-19):** "Build the machinery behind the 17 gap actions so all 42 bind for real. Keys first — that's the big one. And finish the G-04 tightening, the citizen-origination enforcement, in the same pass." Plus the COLLECTIVES RULE, which resolves spec §10.5 (quoted in the V5 delta). Proof standard: test room, battery, live proof (the live leg is the main seat's, after apply). This program delivers, per migration: design delta → isolated battery (full prior regression + new legs) → cold verification → land on main → ledger entry PENDING. Nothing here is applied to production by this lane.

**State at program start:** V1+V2+V3 LIVE in production (ledger 168 applied / 33 pending at `537e2073`). Surface package filed at `cbb71288`. The 42-action registry (surface spec §7): 11 function-bound, 14 table-bound, 17 gaps (G-01…G-17). This program builds the machinery for the 17.

---

## 1. The split — three migrations, and why

| Migration | File | Contents | Why here |
|---|---|---|---|
| **V4 — Keys, identity & the origin lock** | `20261219200000_smart_vault_keys_identity_v4.sql` | G-01, G-07, G-08, G-09, G-10, **G-04** | Keys first, per the Director. G-04 rides with keys because both halves answer the same question — *who may originate*: a key proves who is asking; the origin lock proves who started the ask. The saved-message tightening is an identity/origination control, not a content control. |
| **V5 — Collectives** | `20261219210000_smart_vault_collectives_v5.sql` | G-14 (+ the T-12b seam) | Self-contained: one new authority model (stewardship), one gate branch, one RLS repair family. It replaces `may_read_v2`, `vault_request_read`, and the lifecycle approvers once, as a set, so the collective semantics land atomically. |
| **V6 — Substance, lifecycle & delivery** | `20261219220000_smart_vault_lifecycle_delivery_v6.sql` | G-02, G-05, G-06, G-11, G-12, G-13, G-15, G-17, G-03 (vault-side), G-16 (vault-side) | Everything that touches the item body, the grant's shape after birth, or the citizen's awareness. Last because G-05/G-06/G-17 build on V5's authority helper, and G-11's alert writes ride the final gate replacement — one gate replacement per migration, each battery regressing all prior phases. |

Each migration is forward-only; V1/V2/V3 files are never edited. Each battery applies the full chain (V1 → … → Vn) to a fresh disposable cluster and runs **all** prior phases as regression plus its own new legs, stop-on-first-failure, exactly as runs 1–3 and the V3 run did.

## 2. Invariants carried, unweakened (checked in every battery)

Keys authenticate, grants authorize — no V4+ function returns substance or authority on a key alone. Every grant binds exact items + version pins + task + capped expiry. The gate writes every non-owner outcome to `vault_reads`; ledgers stay append-only. `vault_kind_is_sealed` stays exactly as V3 left it (empty sealed set at the vault layer; the seal *machinery* — function + three guards — intact). Owner means the proven session (`vault_session_alias()`), never a parameter. New tables follow the V2 S11 posture: RLS on, citizen-scoped SELECT where the surface needs it, no client writes, `revoke all … from service_role` + anon. No standing access is created anywhere: every new authority is session-bound, task-bound, or clock-bound.

**Deny vocabulary: unchanged.** No new `deny_reason` values. V5 gives `COLLECTIVE_NO_CONSENT` a narrower job (unregistered collective — see V5 delta §3) and every other collective outcome speaks through the existing ladder. A forged saved-message grant (seated only by the dashboard owner's hand) denies `NO_LIVE_GRANT` at the gate: no *lawful* live grant exists for it, and the receipt says exactly that.

## 3. The design decisions that matter (full reasoning in each delta)

1. **Keys are a slot, not a pile (V4).** V1's `unique (citizen_alias, naya_alias)` makes one row per citizen–Naya pair. Issue fills an empty or retired slot; rotate rewrites the slot's hash atomically; retire stamps it. The raw key exists exactly once — in the return value of issue/rotate — and is never stored, logged, or evented (events carry the Naya alias and the transition, never key material, not even the hash).
2. **G-04 semantics (V4): a saved-message grant can only be *born* from the citizen's own recorded ask.** The citizen records a specific ask (one message, one named Naya, one stated job) through an owner-session function; the grantee's `vault_request_read` must present that ask's id and consumes it in the same transaction; the grant carries the ask id; a trigger refuses to seat a saved-message grant item under any grant without one; the gate refuses saved-message reads under any grant without one. Grantee-initiated asks over a saved message therefore cannot produce a grant at all — there is nothing for the citizen to approve, because the ask could never be filed. Approval is still required after filing (the designed two-step: citizen initiates, citizen approves the filed grant — surface §5.5). The ask's *purpose text* remains caller-supplied at filing time and is shown to the citizen at approval — the same named limit as V2/V3, unchanged and restated in the delta.
3. **Collective authority is per-item-origin (V5).** Content the group created together (origin `GROUP`) is grantable by the steward (owner, or an admin the owner names). Content a member contributed from their own vault (origin `MEMBER`, stamped at the contribution act with the contributor's alias) is grantable only by that member — the steward's yes over it is machinery-refused at request, at seating, and at approval. One ask names one vault and one consent authority; mixed-authority asks refuse whole. Receipts for every collective grant/read land on the collective vault, and every current member can see them (member-visibility RLS) — "a receipt all members can see."
4. **The T-12b seam closes at the vault layer (V5).** V1's self-scoped RLS keys visibility on `items.alias = session alias`; a COLLECTIVE vault's alias is the team alias, so a team-alias session could read collective items directly, no grant, no receipt. V5 rewrites the affected policies: personal visibility stays alias-scoped; collective visibility requires *membership* (a citizen alias enrolled in `vault_collective_members`/stewards). The vault's own alias is never enrollable as a member, so the team-alias session sees nothing. The residual, named honestly: a session is only as trustworthy as the JWT that carries its `smart_alias` — alias issuance is the identity layer's (G-01's external leg), not the vault's.
5. **Amendments supersede; they never mutate (V6, G-05/G-06).** A change to a PENDING grant's items or mode creates a new grant and closes the old one `SUPERSEDED_BY_AMENDMENT`, both sides evented. Narrowing only: an amendment can remove items, never add — consent cannot grow without a new ask from the grantee. Extension of an ACTIVE grant is the one in-place change, and it is not silent: owner-session only, event-receipted, and never beyond the mode cap measured from `approved_at` — the cap the citizen already consented to as the outer wall.
6. **Substance gets one write road (V6, G-02).** `vault_bodies` holds substance behind the definer wall (no client policies at all). `vault_put_body` recomputes the hash and rewrites `body_ref` in the same transaction — the V2 guarded assumption ("every substance-writing path must write the recomputed hash in the same write") becomes a machinery fact for every write that uses the road. Stores outside the vault (the `body_ref.store` values other systems own) remain those systems' duty; the resolver returns nothing for foreign stores rather than guessing.
7. **Alerts are written by the machinery, never by callers (V6, G-11).** The gate writes a `DENIED_ATTEMPT` alert beside every denial receipt; the request writes the owner's `NEW_ASK` alert; lifecycle transitions write `GRANT_STATE` alerts. Citizens read and mark-seen only their own. An alert can therefore never be forged by the party it reports on.
8. **Attestation writes nothing to the evidence ledgers (V6, G-13).** `vault_prove_my_vault` runs read-only catalog + own-data checks and records its verdict in its own append-only table. It never touches `vault_reads` — a proof that writes denial rows into the citizen's receipt would be evidence of nothing but itself.

## 4. Per-gap closure verdicts (the honesty table)

Verdicts use three grades: **CLOSED** (machinery complete in this program), **VAULT-SIDE CLOSED** (everything the vault layer can honestly own is built; a named external leg remains, with its owner), **NOT CLOSED** (with reason). The final report re-issues this table against battery evidence.

| Gap | Verdict | Where | The external leg, if any |
|---|---|---|---|
| G-01 alias provisioning | VAULT-SIDE CLOSED | V4 | The host signup/repair flow must *call* `vault_provision_alias` (owner: host/identity lane). The function itself records the binding and, where `auth.users` is reachable, writes `app_metadata.smart_alias` in the same transaction. |
| G-02 body substance | CLOSED (vault store) | V6 | Foreign `body_ref` stores stay their owners' duty; the resolver declines them by name. |
| G-03 sealed inventory / retention / deletion proof | VAULT-SIDE CLOSED | V6 | The mail layer must run the clock, delete across its own stores/backups, and call `vault_record_deletion_receipt` (owner: mail lane). Vault side: citizen-readable inventory + clock state + append-only deletion-receipt ledger with a narrow service-path writer. |
| G-04 saved-message origin lock | CLOSED | V4 | — (semantics decided in the V4 delta). |
| G-05 change selection | CLOSED | V6 | Narrowing-only by design; widening remains decline + new ask (the grantee's road). |
| G-06 approval-time changes | CLOSED | V6 | Mode switch on an ACTIVE grant stays impossible by design (revoke + new ask); PENDING mode switch and within-cap extension are built. |
| G-07 key list | CLOSED | V4 | — |
| G-08 key issue | CLOSED | V4 | — |
| G-09 key rotate | CLOSED | V4 | — |
| G-10 key retire | CLOSED | V4 | — (consequence unchanged from the surface spec: retiring a key stops new asks/reads; existing grants are revoked separately.) |
| G-11 delivery + seen state | VAULT-SIDE CLOSED | V6 | Push/badge channels outside the surface are the host app's (owner: host lane). Vault side: machinery-written alerts + server-side seen state. |
| G-12 weekly summary delivery | VAULT-SIDE CLOSED | V6 | The sending channel is the host's. Vault side: the aggregate function + a delivery outbox the host drains; pg_cron registration is attempted only if the extension is present (guarded DO block) — scheduling inside a migration against an absent extension would fail the apply, so absence is a no-op, named here. |
| G-13 attestation | CLOSED | V6 | Backup/log isolation and hash-to-substance sampling of *foreign* stores are not vault-provable and are reported by the attestation as unproven, never as passed. |
| G-14 collective consent | CLOSED | V5 | The ruling is Shawn's (2026-12-19, resolves §10.5); machinery per the V5 delta. |
| G-15 share recall + evidence receipt | CLOSED | V6 | Consumed projections cannot be recalled — the RECALL receipt states exactly how many had already travelled. That is a fact about the world, recorded, not a defect repaired. |
| G-16 universal-save ingestion | VAULT-SIDE CLOSED | V6 | Every app must adopt `vault_ingest_item` as its save road (owner: each app's lane). The 9-kind vocabulary stands; new object classes need a kind-extension migration by the Director's word — named, not smuggled in. |
| G-17 area policies | CLOSED | V6 | Enforced at request time, per the program scoping; policies constrain future asks and never rewrite live grants. |

## 5. What this program does not do

No production applies (the main seat runs the dashboard route + live proof, as with V1–V3). No board posts. No sb-api. No edits to V1/V2/V3 files, on disk or in the repo. No new deny reasons. No client write path to any ledger. Nothing in any migration reaches outside the vault schema objects it owns (G-01's guarded `auth.users` write is the single, named exception — existence-checked, exception-wrapped, and a no-op where the table is unreachable).
