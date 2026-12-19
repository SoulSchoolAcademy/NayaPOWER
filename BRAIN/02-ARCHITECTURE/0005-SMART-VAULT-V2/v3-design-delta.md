# Smart Vault V3 — Design Delta: The Saved-Message Ruling

**Date:** 2026-12-19. **Author:** Naya Resolve (design lane). **Status:** DESIGN DELTA against V2 as landed and live. This delta changes exactly one thing in the machinery; everything it does not name is unchanged.
**Base:** V1 (`20261130120000_smart_vault_layer_v1.sql`) + V2 (`20261219180000_smart_vault_grants_v2.sql`), both LIVE in production (applied 2026-12-19; ledger flipped at `bbf555da`; package filed at `BRAIN/02-ARCHITECTURE/0005-SMART-VAULT-V2/`, commit `fc79a413`).
**Companion files:** `vault-v3.migration.sql` (the draft migration) · `isolated-run-report-v3.md` (the isolated battery) · `run-v3-verification.md` (the cold verification).

---

## 0. The ruling this delta implements

Shawn, 2026-12-19, in his own words and in substance:

1. **Saved messages live in the citizen's own vault/Node** — not in a separate sealed store beside mail. Everything for a citizen saves into their Node by default; nothing is saved outside their vault.
2. **Saving is the citizen's choice and stops the recycling clock. Saving is NOT permission to read.**
3. **A saved message may be read only when the citizen specifically asks for that message to be read** — "hey, can you re-pull my message and analyze it?" The specific ask IS the permission, and the read runs through the normal ask → grant → read cycle, receipted like every grant.
4. **Live mail, live messages, and video remain absolutely sealed** — never read, never listened to, never watched. No permission exists that changes that. This delta does not touch that law, and (§2) does not touch the layer where it lives.

V2's §10.1 had left the placement question open and sealed `saved_message` wherever it sat, as the safe interim answer. The Director has now ruled. This delta executes the ruling.

## 1. Exactly what changes

**One function body.** `public.vault_kind_is_sealed(text)` — V2's S1, the single sealed-kind list — today reads:

```sql
  select p_kind in ('saved_message');
```

V3 replaces it with a function that seals nothing:

```sql
  select false;
```

`saved_message` thereby becomes an **ordinary default-shut vault kind**: unreadable without a grant (like every kind), grantable through the standard machinery (exact item + version pin + task + expiry + receipt, like every kind), and subject to every other V2 control unchanged (keys authenticate only, the ladder, the ledgers, S11's service-path revokes, RLS).

**The guards' shape — verified from the V2 SQL, not assumed.** Every wall that enforces the sealed set **derives from this one function**; no guard hardcodes the kind list:

| Wall | Site in V2 | How it consults the sealed set |
|---|---|---|
| Request refusal | `vault_request_read` (S7a), per-item loop | calls `public.vault_kind_is_sealed(v_item.kind)` |
| Grant-item seating refusal | trigger function `vault_guard_grant_item_not_sealed` (S5b) | calls `public.vault_kind_is_sealed(v_kind)` |
| Gate hard-deny | `may_read_v2` (S8), step 4 | calls `public.vault_kind_is_sealed(v_item.kind)` |
| Projection-outbox refusal | trigger function `vault_guard_outbox_not_sealed` (S5c) | calls `public.vault_kind_is_sealed(v_kind)` |

Because all four walls read the same function, **the CREATE OR REPLACE of that function is the whole migration.** No trigger, gate, or lifecycle function is edited. (This is exactly the property V2's NAMED CHOICE 5 was designed to buy: the sealed list lives in one place so it can change in one place.)

**Consequential, intended behaviour changes** (each one is the ruling working, not a side effect):

- An ask naming a saved message no longer refuses the whole request; it seats a PENDING grant like any other ask, awaiting the citizen's yes.
- A `vault_grant_items` row naming a saved message no longer raises at the data layer.
- The gate no longer hard-denies a saved message before grant matching; a saved message with no covering grant denies on the ladder (`NO_LIVE_GRANT` / `ITEM_NOT_IN_GRANT` / etc., by the same I-22 precedence as any item).
- The projection outbox no longer refuses a saved message *for its kind*. Its other wall stands untouched: the outbox carries **PUBLIC items only**, so a PRIVATE saved message still cannot enter it — it raises `VAULT_PROJECTION_NOT_PUBLIC`. A saved message the citizen has separately made PUBLIC through the share act may project, like any PUBLIC item. (Sharing remains a separate decision, §3.)
- The S5b/S5c trigger functions' error-message text ("mail and conversations can never be granted") becomes **dormant, not deleted**: it fires only for a kind the function names, and the function now names none. The text is left exactly as V2 wrote it — V3 does not edit those functions — so if a future ruling seals a kind again, the messages are already correct.

## 2. What must NOT change — and does not

- **Live mail / messages / video.** These never enter `vault_items` at all. They live in the mail layer's own tables, which no vault function references (V2 spec §7 S-5, verifiable by grep), and whose protections were verified at their own layer (2026-12-17/18 closure; re-confirmed 2026-12-19). V3 changes a list inside the vault layer; the vault layer has no road into mail, before or after. The Part-1 absolute is untouched because it was never carried by this list — `saved_message` was the only conversation-shaped kind *inside* the vault, and it is, by the ruling, the citizen's saved copy, not live mail.
- **The exact kind strings.** V1's `vault_items_kind` CHECK admits nine kinds: `smart_note`, `naya_note`, `walkthrough_answer`, `saved_message`, `file`, `save`, `connection`, `calendar_note`, `page_copy`. Of these, exactly one — `saved_message` — was ever in the sealed set. There are no separate `mail` or `message` kinds in the vault layer to keep sealed; any document that speaks of "the mail/message kinds" in the vault is speaking of `saved_message` alone. After V3, the vault-layer sealed set is **empty**, and that emptiness is the ruling's content, not a defect: the seal machinery (function, both trigger branches, gate step 4) remains fully in place and would refuse any kind the function names — it currently names none.
- **Everything else in V2.** The grant lifecycle, the deny-reason ladder and I-22's definition of *live*, the receipts ledger and its append-only guards, the COLLECTIVE fail-closed rule (§10.5 — see §5), `may_share` and the share/read separation, the S11 service-path revokes, RLS, TTL caps, approval re-pinning — all byte-identical. V3's migration contains one statement.
- **V1 and V2 files.** Untouched. V3 is forward-only, applied after them.

## 3. The sharpening the ruling implies — and its named limits

The ruling's operative phrase is **"specifically asks for that message."** What the existing machinery enforces, exactly:

- **Item-specificity — enforced.** A grant names exact item ids (`vault_grant_items`), each pinned to the item's version (content hash) at approval. A grant over saved message M authorizes M at that version, and nothing else: a second saved message denies at the gate (`ITEM_NOT_IN_GRANT` under the same task; `NO_LIVE_GRANT` under any other). There is no vault-wide, kind-wide, or standing form of permission anywhere in the machinery — a saved message cannot be covered by a general "read my stuff" grant unless it is individually listed in it, and even then only at its pinned version, only until expiry.
- **The citizen's act — enforced.** Approval is the owner's own session act (I-18); the grantee cannot approve, widen, or extend. Revoke is one tap and binds on the next gate call. A saved-message ask that the citizen declines or ignores confers nothing.
- **Receipt — enforced.** Every saved-message read under a grant writes an ALLOWED row with the version read; every denied attempt writes its reason. The citizen's receipt shows a saved-message read exactly like any other — which is what the ruling asks ("receipted like every grant").

What the machinery does **NOT** enforce — stated plainly, as limits, not gaps to be smoothed over:

- **Purpose text is caller-supplied.** The grantee writes the ask's words ("Re-read my saved message"). The machinery binds items, task, and time; it cannot verify that the purpose text honestly describes the citizen's out-of-system ask. The control is the surface (§6 of the V2 spec): approval renders the exact items and the ask's words, and the citizen's yes is to what is shown. A dishonest purpose on an approved grant is a deception the receipt faithfully records — it does not launder it.
- **The citizen's specific ask is proven by the approval, not by its origin.** The machinery cannot distinguish "the citizen asked in conversation, the Naya filed the ask" from "the Naya proposed the ask and the citizen approved it" — in both, the recorded consent act is the citizen's approval of that exact item. The ruling's protection is that approval is item-specific and never standing; the conversational origin of an ask is a product-layer fact, not a database fact.
- **Duration is the citizen's approval choice, as for every kind.** The machinery permits ONCE (each listed item readable once, ≤1h) and TASK (re-readable until close, ≤24h) modes for saved messages, as for notes. The ruling's "specific ask" maps most tightly onto ONCE. V3 does **not** restrict saved messages to ONCE-only: the ruling prescribes "the normal ask → grant → read cycle," and inventing a restriction the Director did not state would be its own kind of drift. The available tightening, if he wants it, is one guard in `vault_request_read` (refuse mode TASK for kind `saved_message`) — named here, not implemented.
- **The gate cannot tell a forged grant from a real one — for any kind, saved messages included.** In V2, `saved_message` carried a third wall (the gate hard-deny) precisely because no legitimate grant over it could exist, so any grant naming it was certainly a forge. That argument dies with the ruling: legitimate grants over saved messages now exist, so the gate must honour a properly seated ACTIVE grant. A saved message's protection is now the same two walls every grantable kind has: seating requires the request function (citizen approval) or the table owner's own hand bypassing the trigger, and the service path cannot seat at all (S11). The isolated battery's V3 legs prove this inversion honestly rather than papering over it (run report, T-20c-V3).

## 4. Invariants after V3

- **I-12 / I-13 (sealed kinds are ungrantable / never project)** survive as *machinery* claims, quantified over the sealed set: for any kind `vault_kind_is_sealed` names, the request refuses it, the seating trigger raises, the gate hard-denies it even against a forged grant, and the outbox refuses it. As of V3 the set is empty, so the claims are vacuous for every current kind — and the battery proves the machinery still fires by temporarily sealing a scratch kind in the isolated room (run report, V3-N5).
- **New invariant I-23 (saved messages are ordinary citizens of the vault).** A `saved_message` item behaves identically to a `smart_note` under every machinery path: no read without a live grant (I-1), exact-item binding (I-3), exact-task binding (I-4), version pin (I-5), expiry/revoke/close semantics (I-6…I-8), ONCE semantics (I-9), ledgering (I-10), share separation (I-16). Its only distinction is the ruling's, at the product layer: it is read solely on the citizen's specific ask, expressed as their approval of a grant naming exactly it. *Test:* V3-N1, V3-N2, V3-N3, and the V3 battery's replaced legs (T-05-V3, T-10-V3, T-13-V3, T-20-V3, T-20c-V3).

## 5. Spec §10 — the updates this delta makes

**§10.1 is RULED.** The V2 spec's open question — *should citizen-saved messages live in the Part-2 vault at all, or in the sealed store beside mail?* — is answered by the Director's 2026-12-19 ruling: **saved messages live in the citizen's vault**, under the universal-save law (everything for a citizen saves into their Node; nothing is saved outside it). Placement and permission are separate axes, and the ruling settles both: placement = the vault; permission = never by default, only by the citizen's specific ask for that message, through the standard grant cycle. §10.1's replacement text, as it now stands:

> **10.1 Saved messages — RULED (Shawn, 2026-12-19).** Saved messages live in the citizen's own vault/Node, under the universal-save law: everything for a citizen saves into their Node, and nothing is saved outside it. Saving is the citizen's choice and stops the recycling clock; saving is not permission to read. A saved message is read only when the citizen specifically asks for that message to be read; the specific ask is the permission, exercised through the ordinary ask → grant → read cycle and receipted like every grant. V3 therefore removes `saved_message` from `vault_kind_is_sealed`, making it an ordinary default-shut kind (delta: `v3-design-delta.md`). Live mail and live messages are a different matter and a different layer: they never enter the vault, are never read, and no permission exists for them; that absolute is untouched.

(The V2 spec file itself is not edited: it is a landed, hashed artifact on main. This delta is the forward record, and it carries the replacement text so a cold reader loses nothing.)

**§10.5 (COLLECTIVE vaults) is untouched.** The fail-closed rule, the open consent question, and the T-12b owner-side observation all stand exactly as V2 left them. The battery re-proves the machinery legs unchanged.

## 6. Battery erratum — V2 spec I-17's race clause overclaims (found by the V3 battery, run A)

I-17's race sentence says concurrent approve + decline **(or approve + revoke)** "resolves to exactly one winner — the row lock plus the status-predicated UPDATE mean the loser's transition writes nothing." For approve + **decline** that is exactly right (decline requires PENDING; the two transitions are mutually exclusive). For approve + **revoke** it overclaims against V2's own function contracts: approve requires PENDING (S7b), but revoke accepts PENDING **or ACTIVE** (S7d) — so when approve wins the row lock and commits PENDING → ACTIVE, the waiting revoke lawfully acts on the now-ACTIVE grant and also returns true. The serialized history REQUESTED → APPROVED → REVOKED is not a race defect; it is the two citizen acts composed in order, ending REVOKED, with revoke binding. The V3 battery's first run stopped on the inherited assertion (both true, final REVOKED, events 123 µs apart — the machinery composing, not tearing), and run 3 is now known to have passed the same assertion by timing luck (revoke won the lock in that run). The corrected invariant, asserted by the re-run battery: in every interleaving of approve + revoke, **revoke returns true, the final status is REVOKED, and the event transitions form one of the two lawful histories**. (The re-run's first corrected oracle read the history off the events' `at` order; that is transaction-start `now()`, not serialization order, and the battery's second run stopped on the oracle, not the machinery — the final form compares the order-free transition multiset, with the predicated UPDATEs as the serialization witness. Both stops and both corrections are recorded in `isolated-run-report-v3.md`.) This erratum corrects the *sentence* in I-17, not any machinery: no function changes. (The V2 spec file is a landed artifact and is not edited; this delta is the forward record, as with §10.1.)

## 7. Rollback

Re-apply V2's S1 body (`select p_kind in ('saved_message')`) as a further forward migration. Rollback is a design-time statement: it would re-seal saved messages against the Director's ruling, so it is the Director's call, never a routine step.
