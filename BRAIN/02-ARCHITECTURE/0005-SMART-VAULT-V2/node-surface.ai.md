# Naya Node Citizen Surface — Builder's Specification (AI tongue)

**Status:** DESIGN ONLY — 2026-12-19. No code built, nothing deployed, nothing applied by this document.
**Companions:** `node-surface.human.md` (plain words) · `node-surface.machine.json` (structured form).
**Machinery source of truth (checked line-by-line for every binding below):** V1 `run3-scratch/v1.sql` (= production `20261130120000_smart_vault_layer_v1.sql`) and V2 `vault-grants-v2.migration.sql` (= production `20261219180000_smart_vault_grants_v2.sql`). The machinery is LIVE in production (Supabase project `dahisasgpfvziswqvmvm`). This surface is not built.
**Governing spec:** `smart-vault-v2.ai.md` — especially §3.3 (claimed-actor honesty), §5 (the gate), §6 (citizen surface requirements), §7 (sealed side, S-6…S-8), §10 (open seams). This document implements §6 and closes §10.3's "key UX owed by the surface work" as a *design*; the machinery gaps it names remain gaps.

---

## 0. Placement and framing decisions (all 2026-12-19, Shawn / scorecard)

1. **Not a separate app.** The surface is a **module of the Dashboard**: the Dashboard carries one Smart Button labelled **SMART LEDGER**; activating it opens the **Naya Node view** — a full-screen, immersive **command station / visual verification centre**, not a panel, drawer, or settings page. One system, four doors (Dashboard · Personal · Business · Space); no fifth citizen-facing hub. The Dashboard MUST be able to deep-link directly into the Node view (same surface, no rebuild) if citizens later live there.
2. **Centre of gravity is the ledger**: everything in the vault + everything happening in it (live/expired/revoked grants, reads, refusals with reasons, shares, key events), presented visually. The three shelves and the ask-in-context are views of that ledger.
3. **Universal-Save Law (Shawn, 2026-12-19):** everything for a citizen saves into their Node/Vault by default; nothing is saved outside their vault; everything in NayaNET, from their name onward, is kept in their Node, organized into **areas with different permissions**. The Node view is therefore framed as the citizen's one home for *everything*, while actions bind only to machinery that exists (§9 gaps G-16/G-17 cover the rest).
4. **Saved-message placement (Shawn, 2026-12-19):** saved messages live **in** the citizen's vault/Node. Saving stops the recycling clock; **saving is not permission to read**. A saved message is readable only via a **citizen-initiated specific ask** for that one message, running the normal ask → grant → read cycle with a receipt. **Production V2 contradicts this today**: `vault_kind_is_sealed('saved_message') = true` makes saved messages absolutely ungrantable. The surface is designed to the ruling; the machinery change is gap **G-04 (V3)**. Until V3 lands, the surface MUST render saved conversations as shut with the reason shown (§4.2), and MUST NOT offer a working re-pull action.
5. **Live mail / messages / video remain absolutely never-read.** No permission exists. Unchanged by ruling 4 (which covers *citizen-saved* messages only).

## 1. Actors, session, and hard prerequisites

| Actor | Identity in machinery | Notes |
|---|---|---|
| Citizen (owner) | `vault_session_alias()` → JWT `app_metadata.smart_alias`, fallback `user_metadata.smart_alias` (V1 S1) | All owner reads/writes are RLS-scoped to this alias. Fail-closed: NULL alias ⇒ no rows, no surface. |
| Naya (grantee) | alias + raw key presented to `vault_request_read` / `may_read_v2`; key checked against `vault_access_keys.key_hash` (sha256 hex) | A Naya has **no JWT alias of her own** (spec §10.3). The citizen surface never holds or sees a raw key. |
| Dashboard host | The citizen-facing app shell | Owns navigation, the SMART LEDGER button, deep links, and the in-context ask presentation (§5.4). |

**Prerequisite P-1 (blocking, gap G-01):** the citizen's authenticated session must carry `smart_alias` equal to `citizen_vaults.alias` / `vault_items.alias`. No vault function provisions, binds, or repairs this. If `vault_session_alias()` returns NULL, the Node view shows the *Node unavailable* state (§8) — never a fallback identity (not email, not user id).

**Data-access posture:** the client uses the `authenticated` role only. It may SELECT from `citizen_vaults`, `vault_items`, `vault_events`, `vault_projection_outbox` (V1 grants + self policies), and SELECT-only from `vault_grants`, `vault_grant_items`, `vault_reads` (V2 S10/S11). It has **no access of any kind to `vault_access_keys`** (V1: `revoke all … from public, anon, authenticated`; RLS enabled, zero policies). All grant writes flow through the S7 SECURITY DEFINER functions. **No DELETE exists for any application role on any vault table** — the surface offers no delete action anywhere.

## 2. Global surface rules (binding on every screen)

1. **Nothing naked.** Citizen-facing UI never renders: UUIDs (`vault_id`, `item_id`, `grant_id`, `read_id`, `event_id`, `key_id`), `ib_id`, `task_ref`, `content_hash` / `item_version` values, deny-reason codes, or key material. Internal identifiers travel in payloads and router state only. Versions render as *“matches what you approved”* / *“changed since approval”*. Times render as local words (“until tonight, 9:14 pm”).
2. **Names are the citizen's.** Items display `vault_items.title` (fallback: a kind label + creation date, e.g. “Untitled note · Dec 19” — never an ID). A citizen display label may be stored in `vault_items.organized.citizen_label` (T-07) and takes display precedence; the canonical `title` is **not** client-updatable (V1 grant allows UPDATE only on `organized, visibility, saved, lifecycle_state`) and the UI must not pretend otherwise.
3. **Purpose, not task.** Grants display `vault_grants.purpose` (citizen-readable by design). `task_ref` is never displayed.
4. **Claimed-actor honesty (spec §3.3).** Every DENIED `vault_reads` row renders its `actor_alias` as a **claim**: “someone claiming to be {alias}”. The attempts view carries the standing line: *“A refused knock is recorded under the name the caller claimed. A claim is not proof of who it was.”* ALLOWED rows are key-proven and may be stated as fact.
5. **`vault_events` is narrative, not evidence** (spec §3.4: `authenticated` can INSERT self-scoped event rows). Where `vault_events` and `vault_reads` disagree, `vault_reads` governs. The UI labels event-derived history “history”, and receipt/evidence views are built from `vault_reads` + `vault_grants` + `vault_grant_items` only.
6. **No nudging (spec §6.6).** No UI element suggests widening a grant, pre-selects additional items, or degrades the experience of a citizen who grants nothing.
7. **The gate is the only read road.** The surface itself reads item *metadata* under owner RLS. Item *substance* lives behind `body_ref` in an external store; any component resolving substance for a non-owner MUST call `may_read_v2` in the same request and serve only on `true` (spec §5 read-path rule). The citizen's own substance view is gap G-02 (no body resolver exists in the vault package).
8. **Never call the legacy gate for a grantee.** `may_read(uuid, text, text)` is the V2 owner-only stub: non-owner calls are denied and ledgered `LEGACY_NO_TASK`. It exists so stale consumers fail loudly. The surface uses it only as F-10 (owner authorization predicate for a future body resolver), or not at all.
9. **Smart Button only.** Every consequential action is the standard Smart Button component (one shape, one behaviour; variants differ only in label/icon/emphasis). No text-link actions, no bespoke buttons.
10. **Colour law.** Obsidian/black ground, white high-contrast text, jewel-like dimensional objects. The colour flow — purple → indigo blue → emerald green → gold → orange → red → magenta → back to purple — orders journeys and state progressions only; never random per item, never doubled, never the sole carrier of meaning (every state also has a word and an icon).

## 3. Data model as the surface consumes it

### 3.1 Tables (all real; RLS self-scoped to `vault_session_alias()`)

| Table | Surface use | Client access (verified in SQL) |
|---|---|---|
| `citizen_vaults` | Node identity, kind (`PERSONAL`/`COLLECTIVE`), `display_name`, `state`, `item_count`, `last_write_at` | SELECT, INSERT (PERSONAL only), UPDATE (`display_name` only) |
| `vault_items` | The things: `kind` ∈ `smart_note, naya_note, walkthrough_answer, saved_message, file, save, connection, calendar_note, page_copy`; `title`, `nutshell`, `visibility` ∈ `PRIVATE/CIRCLE/PUBLIC`, `saved`, `lifecycle_state` ∈ `ACTIVE/DISTILLED/RETIRED/SUPERSEDED`, `source`, `provenance`, `organized`, `created_at`, `updated_at`; `body_ref` (internal; `body_ref->>'content_hash'` compared in code, never displayed) | SELECT, INSERT, UPDATE (`organized, visibility, saved, lifecycle_state`) |
| `vault_grants` | Asks & permissions: `owner_alias`, `grantee_alias`, `purpose`, `mode` ∈ `ONCE/TASK`, `max_reads_per_item`, `status` ∈ `PENDING/ACTIVE/DECLINED/REVOKED/CLOSED`, `created_at`, `approved_at`, `expires_at`, `revoked_at`, `closed_at`, `close_reason` (`task_ref` internal only) | SELECT only |
| `vault_grant_items` | The allowed set per grant: `grant_id`, `item_id`, `item_version` (compared in code, never displayed) | SELECT only |
| `vault_reads` | The evidence: `decision` ∈ `ALLOWED/DENIED`, `deny_reason` (13-value vocabulary, §6.2), `actor_alias`, `item_version` (ALLOWED rows), `at`, nullable `grant_id` / `item_id` / `task_ref` (internal) | SELECT only; append-only by trigger for every caller |
| `vault_events` | Narrative history: `event_kind` ∈ `WRITE, SAVE, UNSAVE, VISIBILITY, ORGANIZE, LIFECYCLE, PROJECTION, DELETE_BY_DIRECTOR, GRANT` (V2 adds `GRANT`), `detail` jsonb carries grant transitions (`REQUESTED/APPROVED/DECLINED/REVOKED/CLOSED`, written by the S7 functions) | SELECT, INSERT (self-scoped) — **narrative only** (rule 5) |
| `vault_projection_outbox` | Share travel state: `enqueued_at`, `consumed_at` per item | SELECT, INSERT, UPDATE (`consumed_at`) |
| `vault_access_keys` | **Not consumed.** No client access exists. Key state is unknowable to the surface today (gaps G-07…G-10). | **None** |

### 3.2 Derived states (computed client-side from §3.1; the gate remains the only authority at read time)

**Grant display state** (from one `vault_grants` row + its reads):
- `PENDING` → **Asking** (awaiting citizen).
- `ACTIVE ∧ expires_at > now()` → **Live**, except: if any covered item's current `content_hash` ≠ its pinned `item_version`, mark those items **Changed since approval** (the grant is live for unchanged items; moved items will deny `VERSION_MOVED`).
- `ACTIVE ∧ mode=ONCE` and every covered item's ALLOWED count ≥ `max_reads_per_item` → **Used up**.
- `ACTIVE ∧ expires_at <= now()` → **Expired** (computed; the stored status stays `ACTIVE` — never write it back).
- `REVOKED` → **Revoked by you**; `CLOSED` → **Job ended**; `DECLINED` → **Declined**.

**Item permission state** (precedence top-down; an item also independently carries a *share state* and a *lifecycle state* — show all three, never collapse them):
1. `vault_kind_is_sealed(kind)` — today exactly `saved_message` → **Sealed (current machinery)**. Per ruling §0.4 the *designed* state is **Saved conversation — shut**; render the designed label with the V3-pending notice (G-04), never a working open action.
2. Any **Live** grant covers it → **Open for a job** (+ grantee display name = `grantee_alias`, purpose, `expires_at` in words).
3. Any `PENDING` grant covers it → **Being asked**.
4. Otherwise → **Shut**.
Share state: `visibility=PUBLIC` → **Shared out**; `CIRCLE` → **Shared with your circle** (not public; `may_share` is false for CIRCLE — V1 checks `PUBLIC` only); `PRIVATE` → **Not shared**.
Lifecycle: `lifecycle_state` shown as a quiet archive label when ≠ `ACTIVE`. `saved=true` shows the citizen's saved marker (a bookmark flag — distinct from `saved_message` kind; never conflate them).

## 4. Screens

Conventions: every screen lists elements → data binding → actions (registry IDs from §7). “Loads” are plain RLS SELECTs unless an RPC is named.

### S0 — Dashboard entry (host surface)
- **Element:** SMART LEDGER Smart Button on the Dashboard; optional badge = count of `PENDING` grants + count of DENIED reads since the citizen's last visit (last-visit marker is client-local state only — gap G-11 covers server-side seen state).
- **Action:** A-ENTRY → opens S1 full-screen. Deep-link route to S1 MUST exist (placement decision §0.1).

### S1 — Node Home / Visual Verification Centre
The command station's main view. Centre: the live ledger stream; around it, the areas.
- **Header block:** Node jewel (citizen's `citizen_vaults.display_name` or name), state line, weekly summary line (T-06): “{grants approved} grants, {ALLOWED reads} reads, {DENIED reads} refusals — all yours”, rolling 7 days (definitions §6.3).
- **Alert strip** (T-05): unviewed DENIED rows, newest first, claimed-actor copy (rule 4). Tap → S7 filtered to Attempts.
- **Ask strip:** `PENDING` grants (T-01), newest first; tap → S4 consent sheet for that grant.
- **Areas (shelves):**
  - **Sealed** → S2. Shows: never-read counts where an external source supplies them (gap G-03 — until then, counts render only for vault-resident `saved_message` items, and the area is labelled accordingly), holding-clock state (G-03), and the **Saved Conversations** sub-area → S2b.
  - **Mine** → S3. All non-sealed `vault_items` in the citizen's PERSONAL vault, grouped by citizen areas (from `organized` labels / kind groups — presentation only; area-level permission enforcement is gap G-17).
  - **Shared Out** → S8. `visibility='PUBLIC'` items + outbox state.
  - **Collectives** → S10, rendered only when a COLLECTIVE vault/item is visible to the session, plus a standing explanatory entry (the consent rule is open whether or not the citizen holds collective items).
- **Live ledger stream:** newest 20 `vault_reads` + grant transitions, in plain words (T-03 derivation). This is a view, not a separate store.
- **Footer actions:** Keys (S9), Prove My Vault (S11), Receipts (S7).

### S2 — Sealed (Never-Read)
- **Elements:** wall visual; counts; holding-clock state; the standing sentence: “Live mail, messages, and video are never read. No permission exists.”
- **Data:** live mail/messages/video live **outside** the vault tables (V1/V2 reference no mail tables — spec §7 S-5). Counts, retention period, deletion-due state, and deletion proofs are **gap G-03** (spec S-6/S-7 controls, mail layer). Until G-03 closes, S2 renders only what is true: the law, plus vault-resident sealed items (S2b), plus “counts and clock arrive with the mail-layer controls” as an explicit unproven marker — never a fabricated number.
- **Actions:** none. There is deliberately no button that opens, previews, or grants anything on this screen.

### S2b — Saved Conversations (area inside Sealed)
- **Elements:** list of `vault_items where kind='saved_message'` in the citizen's vaults (T-01), each a shut jewel: title (conversation label as saved), saved date (`created_at`), state **Saved — shut**.
- **Designed action (post-V3 only):** “Ask {Naya} to re-pull this” → citizen picks exactly **one** message, writes the job in words, chooses the Naya; the request is carried to that Naya, who files it via `vault_request_read` (F-02); the citizen then approves on S4 like any ask; reads run through `may_read_v2` (F-08) and land in receipts. **Citizen-initiated only** — a grantee-side `vault_request_read` naming a saved message must remain impossible for a Naya to initiate on her own; V3 must enforce origination, not just unseal the kind (see G-04 closure terms).
- **Today (pre-V3):** the action is rendered disabled with the reason: “Today's lock seals saved messages completely. The re-pull road opens with a named machinery update.” State derivation uses F-09 (`vault_kind_is_sealed('saved_message') = true`).
- **Also shown:** “Saving stopped the recycling clock. Saving was never permission to read.” (Placement ruling §0.4.)

### S3 — Mine
- **Elements:** area groups; search field (matches `title`, `nutshell`, `source`, and `organized` labels client-side over already-loaded metadata — substance is never searched, gap G-02); item jewels with the three state labels (§3.2).
- **Actions:** organise (T-07: UPDATE `organized` — citizen label / area placement / display label), save toggle (T-08: UPDATE `saved`), open item → S5. No add/import action exists (G-02); no delete action exists (§1).

### S4 — The Ask (consent sheet; also deep-linkable from the host app, §5.4)
- **Elements:** grantee display name (`grantee_alias`), purpose in words, mode, the exact items **rendered at their current state** — current `title` + a changed-since-ask marker where an item's current hash ≠ the hash pinned at request (approval re-pins; spec §3.2/§6.2) — and the three Smart Buttons:
  - **Allow once** (mode `ONCE`) → F-03 `vault_approve_grant(grant_id, ttl_seconds)` with ttl default **3600** (the cap; citizen may choose shorter, min 60). Label shows the ending time in words before tapping.
  - **Allow for this job** (mode `TASK`) → F-04, same function; ttl choices 1h / 4h / 12h / 24h, default **3600**, cap **86400**.
  - **Change selection** → §5.2 flow (no amendment function exists — G-05).
  - **Decline** → F-05 `vault_decline_grant(grant_id)`; terminal.
- **Mode honesty:** the mode is fixed on the grant by `vault_request_read`; approve cannot change it. If the citizen wants the other mode, the only path is Decline + a new ask in the other mode (G-06). The sheet never shows an “Allow once” button for a `TASK` grant or vice-versa.
- **Failure handling:** any lifecycle RPC returning `false` → re-load the grant (T-01) and show its now-current state in words (“This ask was already answered”, “This permission already ended”). Never retry silently, never show a success state on `false`.

### S5 — Item Detail
- **Elements:** the item as the citizen named it; `nutshell`; kind in words; the three state labels; substance area (owner view — G-02: renders only when a body resolver outside this package supplies content; the metadata page is complete without it); permission list (every grant covering the item, with per-grant state §3.2 and F-06 Revoke on live ones); this item's receipt slice (T-03 filtered by `item_id`); share block (S8 actions for this item).
- **Sealed items** route to S2b presentation instead (no substance area, no permission list — none can exist).

### S6 — Live Permissions
- **Elements:** all grants with display state Live / Being asked / Used up (§3.2), grouped by grantee; per grant: purpose, items (titles), mode in words (“once” / “for this job”), time remaining from `expires_at`.
- **Actions:** F-06 `vault_revoke_grant(grant_id)` — one tap, no confirmation maze (revoke is the safe direction; spec §6.4); F-07 `vault_close_grant(grant_id)` — “End this job now” (owner may close an ACTIVE grant). Both re-load on `false` per §4-S4 failure handling.
- **History segment:** ended grants (Expired / Revoked / Closed / Declined) link into S7 filtered by grant.

### S7 — Receipts (the citizen's proof)
- **Views:** By grant · By day · Attempts.
- **Per grant:** two lists, always separate (spec §3.3): **Allowed** = `vault_grant_items` joined to item titles; **Actually read** = `vault_reads where grant_id = … and decision='ALLOWED'` (item titles + `at` times). Plus that grant's DENIED rows with plain-word reasons (§6.2).
- **Attempts view:** all DENIED rows for the citizen's vaults (including `grant_id IS NULL` rows), newest first, claimed-actor copy + standing honesty line (rule 4).
- **Technical record (one tap deeper):** same rows with decision, plain reason, timestamps, item version verdict (“the version you approved” / “a changed version”), and grant linkage in words. Still no raw IDs/hashes/codes (rule 1).
- **Actions:** none that mutate. Receipts are append-only for every caller (V2 S5a trigger); the UI offers no edit, dismiss, or delete. Alert “seen” state is client-local only (G-11).

### S8 — Shared Out
- **Elements:** PUBLIC items; per item: shared state, outbox state (`vault_projection_outbox`: waiting `consumed_at IS NULL` / carried `consumed_at` set — labelled “sent to projection”, never “seen” or “published everywhere”, which the machinery does not prove).
- **Publish flow (for a PRIVATE/CIRCLE item, from S5):**
  1. Preview: exactly what leaves — title, nutshell, and substance where a resolver exists (G-02); the preview must state the destination class in words (“public — anyone in the network”).
  2. Explicit confirmation (Smart Button “Make public”).
  3. T-09: UPDATE `vault_items.visibility='PUBLIC'` (the actual state change; RLS + column grant verified).
  4. T-12: INSERT `vault_events` (`VISIBILITY`, actor = session alias, detail {from, to}) — narrative history only (rule 5).
  5. T-10: INSERT `vault_projection_outbox (item_id, vault_id)` — the V2 outbox guard trigger refuses sealed or non-PUBLIC items, so this order is mandatory.
  6. F-11: `may_share(item_id, vault_session_alias())` as a post-check predicate (true ⇔ owner + PUBLIC). It authorizes nothing and writes nothing; the UPDATE in step 3 is the act.
- **Unpublish:** T-11 UPDATE `visibility='PRIVATE'` + T-12 VISIBILITY event. Copy must state the limit: this stops future travel; already-consumed projections cannot be recalled (G-15). Restoring a prior `CIRCLE` value is possible only if the client captured it before step 3 (keep it in the T-12 event detail at publish time); the machinery stores no previous-visibility field.
- **A read grant never changes visibility; a share never creates a grant** (spec §6.5 / I-16). No cross-links between the two flows beyond navigation.

### S9 — Keys & Nayas
- **What the machinery proves:** keys exist as hash-only rows in `vault_access_keys` (`citizen_alias`, `naya_alias`, `created_at`, `revoked_at`); the gate and request functions consult them. **The surface can read none of it** (§3.1).
- **Supported today (derived, labelled as derived):** “Nayas in your permission history” — distinct `grantee_alias` values from the citizen's own `vault_grants`/`vault_reads` (T-01/T-03). This is a permission-history list, **not** a key inventory; the screen must say so.
- **Designed experience (all GAP — G-07…G-10):** per-Naya key jewel (issued date, revoked state, last-used), **Issue key**, **Rotate key** (revoke old + issue new as one act), **Retire key** (set `revoked_at`). Buttons render disabled with the reason until the closing machinery exists (§9). Never fake a key list from grants data.
- **Copy law:** “A key proves who is knocking. By itself, it opens nothing.”

### S10 — Collectives
- **Elements:** any visible COLLECTIVE vault/items (T-14); the standing label **“Awaiting the consent rule”**; the open question in words (who may say yes for a group — one member, every member, a steward — is Shawn's ruling, unmade).
- **Actions:** none for grants. `vault_request_read` refuses collective items (returns null), the grant-item guard raises, and the gate denies `COLLECTIVE_NO_CONSENT` — the surface mirrors this by offering no approval path. It MUST NOT call `may_read_v2` on collective items to “test” anything (every call writes a receipt row). Owner-side team-alias SELECT access under V1 RLS is a known seam (spec §10.5), not a surface feature; the surface does not build on it.

### S11 — Prove My Vault
Two tiers, labelled honestly. The button is named **“Check my Node”** until the server tier exists; it may be named “Prove my vault” only when both tiers run.
- **Tier 1 — on this device (non-mutating, all real):**
  1. Session check: F-01 `vault_session_alias()` returns the citizen's alias (non-null).
  2. Only-mine check: every loaded row's owner/alias equals the session alias (proves this response, not global isolation — label it exactly that).
  3. Sealed check: for every visible `saved_message` item, F-09 returns true **and** no `vault_grant_items` row references it.
  4. Live-grant integrity: every Live grant has `expires_at > now()`, and each covered item's current hash equals its pin (mismatch ⇒ report “changed since approval”, which is the machinery working, not failing).
  5. Receipt reconciliation: for every grant, the ALLOWED-read item set ⊆ the allowed set, and each ALLOWED row's `item_version` equals the pin it read under.
- **Tier 2 — server proof (GAP G-13):** cross-citizen isolation, service-role forgery resistance (T-21b class), append-only trigger posture, RLS configuration, hash-to-substance correspondence, backup/log isolation. None is client-provable. Closure requires a server-side, read-only attestation (a proof function/endpoint returning signed, timestamped results, writing nothing to `vault_reads`). Until then Tier 2 renders as **“Not yet provable here”** per check — never as passed.
- **Prohibition:** Tier 1 must never perform negative gate tests against production (a wrong-key `may_read_v2` call writes a real DENIED row into the citizen's evidence ledger).

### S12 — Defaults & Settings (client-side only)
- Shut by default (no action needed — the machinery's resting state); ONCE ttl default 3600s; TASK ttl default 3600s with citizen choice to 86400s; receipts always on (no toggle exists or may be built); alert badges on. No server-side preference store exists in the vault package; settings are device-local unless the host app provides its own — the spec claims nothing more.

## 5. Flows

### 5.1 The grantee read (system flow the surface observes)
`vault_request_read` (F-02, grantee-side, key-authenticated) → citizen approves/declines (S4) → grantee's body resolver calls `may_read_v2(item, grantee, key, task_ref)` (F-08) per item → each outcome lands in `vault_reads` → S1 stream / S6 / S7 reflect it on next load. The surface never intermediates substance.

### 5.2 Change selection (S4)
No function amends a PENDING grant's item set, and `vault_grant_items` has no client write path. Flow: citizen unticks items → surface explains “Your changed list goes back as a new ask” → F-05 declines the original → the changed selection is returned to the requesting Naya through the host app (host channel, not a vault function) → the Naya files a **new** `vault_request_read` (F-02) with exactly the reduced set → new PENDING grant appears on S1/S4. One ask, one grant (I-21) is preserved. (Amendment machinery = G-05.)

### 5.3 Revoke / close / expiry
F-06/F-07 act on live state; the gate reads live state on every call, so the next read attempt denies `REVOKED`/`CLOSED`. Expiry needs no action and no job (computed at the gate). All three surface in S7 via subsequent DENIED rows and the grant's display state.

### 5.4 The ask in context (host integration)
The consent sheet S4 must be presentable **inside the host experience where the value is** (e.g., the episode-planning screen), not only inside the Node view: the host receives a PENDING grant (created by F-02), deep-links to S4 with the grant reference in router state (never in a citizen-visible string), and S4 renders identically in both places. External notification that an ask exists (push/badge beyond the Dashboard) is gap G-11.

### 5.5 Citizen-initiated saved-message re-pull (designed; blocked on G-04)
S2b → citizen selects one `saved_message`, writes the job, picks the Naya → host carries the citizen's request to that Naya → Naya files F-02 for exactly that item → S4 consent (citizen confirms; the specific ask + confirmation together are the permission the ruling describes) → F-08 reads → receipt in S7. Pre-V3 this flow is not executable: F-02 returns null for sealed kinds and the gate denies `SEALED_KIND`.

## 6. Copy tables

### 6.1 Kind labels (citizen words)
`smart_note` → Note · `naya_note` → Naya's note · `walkthrough_answer` → Walkthrough answer · `saved_message` → Saved conversation · `file` → File · `save` → Save · `connection` → Connection · `calendar_note` → Calendar note · `page_copy` → Page copy.

### 6.2 Deny-reason copy (fixed vocabulary → plain words; codes never displayed)
| `deny_reason` | Citizen copy |
|---|---|
| `BAD_KEY` | The key didn't prove the name that was claimed. |
| `SEALED_KIND` | Sealed — this can never be opened. |
| `NO_LIVE_GRANT` | No live permission covered this. |
| `TASK_MISMATCH` | The permission was for a different job. |
| `ITEM_NOT_IN_GRANT` | This item wasn't in the permission. |
| `VERSION_MOVED` | The item changed after approval. |
| `EXPIRED` | The permission's time ran out. |
| `REVOKED` | You had already revoked this permission. |
| `CLOSED` | That job had already been ended. |
| `READ_LIMIT` | The one-time read had already been used. |
| `LEGACY_NO_TASK` | An old-style request named no job. |
| `OWNER_CLAIM_UNPROVEN` | Someone claimed to be you without your session. |
| `COLLECTIVE_NO_CONSENT` | Shared vaults are waiting for the consent rule. |

### 6.3 Weekly summary (T-06) definitions
Rolling 7 days, from the citizen's own rows: **grants** = `vault_grants` with `approved_at` in window; **reads** = `vault_reads` ALLOWED in window; **refusals** = `vault_reads` DENIED in window. Rendered: “{grants} grants, {reads} reads, {refusals} refusals — all yours.” Scheduled delivery of this line (any channel) is gap G-12; in-surface display is fully supported.

## 7. Action registry (the binding verdict)

Binding classes: **FUNCTION** = a real production function performs the act · **TABLE** = a real table read/write under existing grants + RLS performs it (no dedicated function exists) · **GAP** = no complete binding exists; §9 names the closure. Every binding below was checked against the V1+V2 SQL in §3.1/§7.1.

### 7.1 Function-bound (11)
| ID | Action | Binding (exact) |
|---|---|---|
| F-01 | Read session alias | `vault_session_alias() → text` |
| F-02 | Create an ask (grantee-side) | `vault_request_read(p_item_ids uuid[], p_who text, p_naya_key text, p_task_ref text, p_purpose text, p_mode text='TASK') → uuid` (null = refused) |
| F-03 | Approve ONCE | `vault_approve_grant(p_grant_id uuid, p_ttl_seconds int=3600) → boolean`, grant mode `ONCE`, ttl ≤ 3600 |
| F-04 | Approve TASK | `vault_approve_grant(uuid, int) → boolean`, grant mode `TASK`, ttl ≤ 86400 |
| F-05 | Decline an ask | `vault_decline_grant(p_grant_id uuid) → boolean` |
| F-06 | Revoke a grant | `vault_revoke_grant(p_grant_id uuid) → boolean` |
| F-07 | Close a grant (end job) | `vault_close_grant(p_grant_id uuid) → boolean` |
| F-08 | Gated read attempt (grantee-side) | `may_read_v2(p_item_id uuid, p_who text, p_naya_key text=null, p_task_ref text=null) → boolean` (writes the receipt row) |
| F-09 | Classify a kind as sealed | `vault_kind_is_sealed(p_kind text) → boolean` |
| F-10 | Owner open authorization (predicate for a future body resolver) | `may_read(p_item_id uuid, p_who text, p_naya_key text=null) → boolean` — V2 owner-only stub; authorizes, fetches nothing |
| F-11 | Verify share predicate after publish | `may_share(p_item_id uuid, p_who text, p_naya_key text=null) → boolean` — true ⇔ owner ∧ `PUBLIC`; writes nothing, authorizes nothing |

### 7.2 Table-bound (14)
| ID | Action | Binding (exact) |
|---|---|---|
| T-01 | Load Node home / asks / areas | SELECT `citizen_vaults`, `vault_items`, `vault_grants`, `vault_grant_items`, `vault_reads` (RLS self-scoped) |
| T-02 | Load an item's full state | SELECT `vault_items` + covering `vault_grants`/`vault_grant_items` + `vault_reads` for the item; derive per §3.2 |
| T-03 | Load receipts / live ledger stream | SELECT `vault_reads` + `vault_grants` + `vault_grant_items` + item titles from `vault_items` |
| T-04 | Load technical record | Same tables as T-03, technical field set (§4-S7) |
| T-05 | Load attempt alerts in-surface | SELECT `vault_reads where decision='DENIED'` (own vaults via RLS) |
| T-06 | Weekly summary in-surface | Aggregate SELECT over own `vault_grants` + `vault_reads` (§6.3) |
| T-07 | Organise / label an item | UPDATE `vault_items.organized` (column grant + self UPDATE policy) |
| T-08 | Save / unsave an item | UPDATE `vault_items.saved` |
| T-09 | Publish (visibility change) | UPDATE `vault_items.visibility='PUBLIC'` |
| T-10 | Enqueue projection | INSERT `vault_projection_outbox (item_id, vault_id)` (guard trigger enforces PUBLIC ∧ non-sealed) |
| T-11 | Unpublish | UPDATE `vault_items.visibility='PRIVATE'` |
| T-12 | Record share history | INSERT `vault_events (event_kind='VISIBILITY'/'PROJECTION', actor_alias=session alias, detail)` — narrative only (rule 5) |
| T-13 | Create the citizen's PERSONAL vault row | INSERT `citizen_vaults (alias, kind='PERSONAL', display_name)` (self INSERT policy) — row only; Node provisioning as a whole is G-01/G-02 |
| T-14 | Load collective status | SELECT `citizen_vaults`/`vault_items` where visible to the session |

### 7.3 Gap actions (17) — summary; full text in §9
G-01 alias provisioning · G-02 body substance (add/open/resolve + atomic hash) · G-03 sealed live inventory + retention clock + deletion proof · G-04 V3 saved-message citizen-ask gating · G-05 change selection (amendment) · G-06 approval-time changes (mode switch, extend/renew) · G-07 key list · G-08 key issue · G-09 key rotate · G-10 key retire · G-11 external ask/attempt delivery + seen state · G-12 weekly summary scheduled delivery · G-13 Prove-My-Vault server attestation · G-14 collective consent machinery · G-15 share recall + evidence-grade share receipt · G-16 universal-save ingestion coverage · G-17 area-level permission policies.

**Registry total: 42 actions — 11 function-bound, 14 table-bound, 17 named gaps.**

## 8. States and failure handling (global)
- **No alias** (`vault_session_alias()` NULL): “Your Node isn't linked to this sign-in yet.” No data, no retry loop. (G-01.)
- **No vault row:** offer T-13 creation (“Start my Node”) — creates the PERSONAL row only; content areas remain empty until a write path lands items (G-02/G-16).
- **Empty Node:** the command station renders fully (shelves, receipts, keys, prove) with honest empties — a citizen who has nothing and grants nothing gets the complete experience (spec §6.6).
- **RPC `false` / request `null`:** reload the underlying rows and restate current state in words (§4-S4). `vault_request_read` returning null is a refusal with no reason channel — the grantee-side UI may say only “The ask couldn't be created”, never invent a reason.
- **Stale data:** every mutating action re-loads its grant/item afterward; countdowns are display-only — the gate's own clock decides at read time.

## 9. Gaps — named, with exact closures
- **G-01 — Alias provisioning & account binding.** *Missing:* any function/flow setting `smart_alias` on the citizen's auth identity and linking it to `citizen_vaults.alias`. *Closure:* an identity provisioning step (auth admin process) that sets `app_metadata.smart_alias` at account creation + a repair path; surface dependency for every screen.
- **G-02 — Body substance: add, open, resolve.** *Missing:* `body_ref` is opaque; no vault function stores content, computes `content_hash` over substance, or resolves substance for display. The §3.2/spec §3.2 write-path rule (hash recomputed in the same write as substance) has no enforcing function. *Closure:* a content write/read service whose writes set `body_ref` + recomputed hash atomically and whose non-owner reads call `may_read_v2` (F-08) in-request; owner reads may use F-10 as the authorization predicate. Until then: no Add/Import UI, no substance rendering, metadata-only surface.
- **G-03 — Sealed live inventory, retention clock, deletion proof.** *Missing:* spec S-6 (retention + deletion job + hashed deletion proof), S-7 (backup/log isolation), S-8 (encryption boundary) — all mail-layer, none in V1/V2. *Closure:* mail-layer controls + a read model the Sealed screen can display (counts, period, due state, deletion proofs). S2 renders the law without numbers until then.
- **G-04 — V3: saved-message citizen-ask gating (placement ruling §0.4).** *Missing:* production `vault_kind_is_sealed` returns true for `saved_message`, so F-02 refuses it and F-08 denies `SEALED_KIND` — saved messages are absolutely sealed today, stricter than the ruling. *Closure (exact):* a V3 migration that removes `saved_message` from `vault_kind_is_sealed` **and** adds citizen-origination enforcement for saved-message asks (e.g., a citizen-initiated request record the grantee's `vault_request_read` must reference for sealed-origin kinds), so a Naya still cannot initiate an ask over a saved message on her own; plus gate/tests proving: citizen-initiated specific ask → grant → receipted read works; grantee-initiated ask over a saved message still refuses; live mail/messages/video kinds remain outside `vault_items` and never-read. Until V3: S2b renders shut + reason, re-pull disabled.
- **G-05 — Change selection (grant amendment).** *Missing:* no function alters a PENDING grant's items; `vault_grant_items` is client-read-only. *Interim (designed, §5.2):* decline + new ask. *Closure:* either accept the interim as the permanent honest flow, or a V3 `vault_amend_grant_items` (owner session, PENDING only, re-pin at approval already covers version drift).
- **G-06 — Approval-time changes.** *Missing:* approve cannot switch `mode` (ONCE↔TASK), and no function extends/renews an ACTIVE grant. *Interim:* decline + re-ask (mode), new ask after expiry (renewal). *Closure:* V3 amendment/extension functions, or accept interim.
- **G-07 — Key list.** *Missing:* `vault_access_keys` is fully revoked from client roles with zero RLS policies; no metadata function exists. *Closure:* a SECURITY DEFINER metadata function (e.g., `vault_list_keys() → (naya_alias, created_at, revoked_at)` for the session citizen) that never returns `key_hash`.
- **G-08 — Key issue.** *Missing:* no issuance function; raw keys must be generated, shown once to the citizen/Naya, and stored hash-only. *Closure:* a server-side issuance path (never a direct client INSERT — the table must stay client-inaccessible) returning the raw key exactly once.
- **G-09 — Key rotate.** *Missing:* atomic revoke-old + issue-new. *Closure:* server-side rotation built on G-08 + a revoke operation (G-10), executed as one act.
- **G-10 — Key retire/revoke.** *Missing:* no function sets `revoked_at`. Note the consequence the surface must state: retiring a key blocks *new* asks and reads by that Naya (both functions check `revoked_at is null`) but does not alter existing grants' rows — the citizen revokes those separately in S6. *Closure:* a SECURITY DEFINER owner-checked revoke function or the G-08 server path.
- **G-11 — External delivery + seen state.** *Missing:* no notification channel for new asks/attempts, and no server-side seen/acknowledged marker (`vault_reads` is append-only; no ack table). *Interim:* in-surface badges + client-local last-visit marker. *Closure:* host-app notification integration + a small per-citizen surface-state store (outside the evidence ledgers).
- **G-12 — Weekly summary delivery.** *Missing:* no scheduler/subscription delivers the §6.3 line. *Interim:* in-surface display (T-06). *Closure:* host-app scheduled job reading the same aggregates.
- **G-13 — Prove-My-Vault server attestation.** *Missing:* no read-only proof function/endpoint. *Closure:* a server-side attestation (function or edge endpoint) running the Tier-2 checks (cross-citizen isolation probes on test fixtures, service-role posture, trigger/RLS configuration, hash-to-substance sampling via the G-02 resolver) and returning signed, timestamped results, writing nothing to `vault_reads`.
- **G-14 — Collective consent.** *Missing:* Shawn's ruling itself (who approves for a collective), then machinery. Machinery today fails closed at request, guard, and gate (I-20). *Closure:* ruling first; then a V-next grant path for COLLECTIVE vaults implementing it, plus a decision on the V1 team-alias owner-side RLS seam (spec §10.5). Surface offers nothing until both land.
- **G-15 — Share recall + evidence-grade share receipt.** *Missing:* unpublish (T-11) stops future projection only; consumed outbox rows and downstream copies cannot be recalled, and share/unshare history rests on client-insertable `vault_events` (narrative, rule 5) — no gate-written share ledger exists. *Closure:* projection consumer recall/acknowledgement protocol + a definer-written share record (or an explicit accepted-risk ruling that narrative history suffices).
- **G-16 — Universal-save ingestion coverage.** *Missing:* the Universal-Save Law (§0.3) covers everything “from their name onward”, but `vault_items.kind` admits 9 kinds and no writers exist in this package for identity/profile objects, media and video objects, app data, purchases, and other NayaNET object classes; nor is there a registry proving every save lands in the Node. *Closure:* per-class writer services (each honouring the G-02 hash rule) + kind vocabulary extension + a coverage registry the Home can honestly summarise. Until then, S1/S3 show vault-resident objects only and label the scope.
- **G-17 — Area-level permission policies.** *Missing:* areas are presentation (`organized` jsonb labels); permissions bind per item/grant only. No area policy object exists (e.g., “everything in Projects starts shut / askable”), and nothing enforces inheritance. *Closure:* an area-policy model + gate/request integration, or an explicit ruling that per-item is the permanent law. The surface must never present an area label as a permission.

## 10. Design system (binding)
- **Ground:** obsidian/black; surfaces are layered, dimensional jewel objects (depth, inner glow, bevel) — flat cards fail review. White text, high contrast; secondary text ≥ 4.5:1.
- **Colour flow** (§2 rule 10) applied to: shelf order (Sealed violet → Mine indigo → Shared emerald), the ledger stream's progression accents, and the Prove-My-Vault journey. Alert emphasis uses the flow's red position only within the attempts context. Colour never stands alone: icon + word accompany every state.
- **Smart Button:** the single button component for every action in §7 (approve/decline/revoke/close/publish/unpublish/prove…), including the Dashboard's SMART LEDGER entry button.
- **Intelligent Block rules:** every major object (Node jewel, shelf, grant, receipt, key) is a complete block — visual state, plain-words nutshell, and its action — alive (live grants show real remaining time; the ledger stream updates on load/refresh), layered, dimensional.
- **Motion:** subtle and state-driven (a live grant's countdown ring; a new receipt arriving). Reduced-motion preference disables ambient motion; state remains fully legible statically.
- **Accessibility:** state names are text, not colour; focus order follows the ledger's reading order; all Smart Buttons are ≥ 44pt targets with spoken labels matching their visible words.

## 11. Builder acceptance checks (surface level)
1. With a NULL-alias session, the Node view shows the unavailable state and issues no table writes.
2. Every PENDING grant renders S4 with current titles; an item edited after the ask shows “changed since the ask” before approval.
3. Approving ONCE sends ttl ≤ 3600; TASK ≤ 86400; a `false` return re-renders the grant's true state with no success affordance shown.
4. Revoke from S5 and S6 both call F-06 exactly once per tap and reflect `REVOKED` after reload.
5. Receipts: for a grant with 3 allowed / 2 read, S7 shows both lists separately with correct counts; a DENIED row never renders its actor without the claim label.
6. No screen renders a UUID, hash, `task_ref`, or deny code in any text node (automated DOM scan against fixtures).
7. Publish performs T-09 → T-12 → T-10 → F-11 in order; unpublish copy includes the no-recall limit (G-15).
8. S2 offers zero actionable controls for live sealed content; S2b's re-pull is disabled pre-V3 with its reason visible.
9. S9 never presents grants-derived grantee lists as key inventory.
10. S11 Tier 1 performs no `may_read_v2` calls; Tier 2 checks render “not yet provable” until G-13 lands.
11. S10 offers no grant actions for collective items and performs no gate calls.
12. The Dashboard deep-link opens S1 directly; S4 renders identically from host deep-link and from S1.
