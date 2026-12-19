-- ═══════════════════════════════════════════════════════════════════════════
-- SMART VAULT GRANTS v2 (2026-12-19) — DRAFT, DESIGN ONLY, NOT APPLIED
-- Design lane: Naya Resolve (Smart Vault V2 design pass, 2026-12-19).
-- Director law (Shawn, 2026-12-19 — the two-vault law for the Naya Node):
--   Part 1 — mail and conversations: held, then deleted after a period;
--     NEVER read. No permission exists that changes that. Sealed by
--     construction (no road in), not by policy.
--   Part 2 — everything the citizen puts in (notes, images, projects,
--     files): not read by default; read ONLY by the citizen's permission,
--     per ask — per-item, per-task, expiring grants. Every use leaves a
--     receipt the citizen can see. One-tap revoke. Sharing OUT is a
--     separate, previewed, owner-confirmed decision. Organizing never
--     requires reading substance.
--
-- STATUS: DRAFT FILE ONLY — a design artifact in the workspace. NOT
-- filed in the repo, NOT applied anywhere. Applying it (after V1) is a
-- production database change and is the Human Director's tap.
--
-- PREREQUISITE: 20261130120000_smart_vault_layer_v1.sql applied first.
-- This file assumes V1's five tables (citizen_vaults, vault_items,
-- vault_events, vault_projection_outbox, vault_access_keys), its
-- session function vault_session_alias(), and its gate functions exist.
-- Verified 2026-12-19: V1 is UNAPPLIED in production (all five tables
-- and both gate functions absent; ledger status
-- PENDING_REVIEW_NOT_PRODUCTION_APPLIED). This file changes nothing
-- about that state; it is the forward design that makes V1 lawful.
--
-- WHY THIS FILE EXISTS — the V1 gate flaw, verified from V1's SQL:
--   V1's may_read accepts a standing per-citizen Naya key: if a
--   non-revoked row in vault_access_keys matches (citizen, naya,
--   sha256(key)), the Naya may read ANY item in that citizen's vault.
--   There is NO expiry on the key's authority, NO per-task item list,
--   NO task binding, NO grant table, and NO record of any read (V1's
--   vault_events kinds have no ACCESS/GRANT kind; may_read writes
--   nothing). A live key is a standing road into the whole vault —
--   exactly what the Director's law forbids: permission is per ask,
--   per item, per task, expiring, and receipted, or it does not exist.
--
-- WHAT THIS FILE DOES:
--   1. vault_grants + vault_grant_items — the grant: one citizen, one
--      grantee (a Naya), one purpose, one task, an explicit list of
--      item ids each pinned to the item version (content_hash) the
--      citizen approved, a mode (ONCE = each item readable once;
--      TASK = readable until the grant closes or expires), a required
--      expiry, and a full lifecycle (PENDING → ACTIVE → CLOSED /
--      REVOKED / DECLINED). Expiry is evaluated at the gate on every
--      call; there is no cached or standing authority.
--   2. vault_reads — the receipts ledger, written ONLY by the gate
--      functions (SECURITY DEFINER). Every allowed grantee read and
--      every denied attempt is a row: who asked, which item, which
--      grant, which task, the decision, the deny reason from a fixed
--      vocabulary, and the item version actually read. Append-only by
--      guard trigger, exactly like V1's vault_events. The citizen's
--      receipt is a read of two sets: what was ALLOWED (grant_items)
--      and what was actually READ (vault_reads, decision = ALLOWED) —
--      shown separately, never merged.
--   3. Replacement gates. may_read_v2(uuid, text, text, text) is the
--      only grantee read path: it authenticates the grantee's key as
--      IDENTITY ONLY, then requires a live grant covering that exact
--      item, that grantee, that task, that item version — unexpired,
--      unrevoked, unclosed, read-limit not spent — and writes the
--      ledger row in the same call, allow or deny. The V1 may_read
--      (no task parameter) is replaced by an owner-only stub that logs
--      every non-owner attempt as DENIED / LEGACY_NO_TASK: the
--      standing-key path is dead. A key alone never authorizes a read
--      anywhere in this file.
--   4. The sealed side, at the vault layer (Part 1 of the law):
--      vault_items.kind 'saved_message' (and any conversation-shaped
--      kind added later — see NAMED CHOICE 5) is SEALED: no grant may
--      cover it (refused at request time AND by a trigger on
--      vault_grant_items, so no code path can seat one), the gate
--      hard-denies it even if a grant row somehow exists, and the
--      projection outbox refuses to carry it — and refuses every
--      non-PUBLIC item besides: projection is publication machinery
--      and carries only what the citizen made PUBLIC through the
--      separate share act (no copies into projections, feeds, or
--      learning inputs from the vault layer).
--      No function in this file — or in V1 — references the mail
--      tables; the vault layer has no road into mail at all. The
--      retention/deletion clock and backup/log isolation for the mail
--      store itself are named controls in the V2 spec (not expressible
--      against another layer's tables from this migration).
--   5. Grant lifecycle functions, all SECURITY DEFINER, all checking
--      the caller: vault_request_read (grantee asks; key = identity),
--      vault_approve_grant / vault_decline_grant / vault_revoke_grant
--      (citizen session only — the session alias must equal the grant's
--      owner), vault_close_grant (citizen or grantee ends the task).
--      Lifecycle transitions also write vault_events rows (kind GRANT;
--      the V1 event-kind CHECK is widened to admit it).
--   6. RLS + grants in V1's shape: new tables are RLS-enabled; the
--      citizen gets SELECT on their own grants, grant items, and reads
--      (receipts are the citizen's to see); NO client role gets INSERT,
--      UPDATE, or DELETE on any of the three — every write flows
--      through the gate/lifecycle functions. DELETE is revoked
--      explicitly, as in V1. Nothing is granted to anon, ever.
--
-- KEPT FROM V1, UNCHANGED: RLS self-scoping keyed on
-- vault_session_alias(); hash-only secrets (the raw Naya key is never
-- stored; vault_access_keys still stores only sha256); the no-DELETE
-- posture; append-only ledgers with guard triggers; may_share's rule
-- (citizen themself, PUBLIC items only, a key never confers share) —
-- may_share is NOT replaced by this file; it already matches the law
-- (sharing out is the owner's act, and the preview/confirm step lives
-- in the citizen surface, spec §6).
--
-- NAMED CHOICES (where the law left a choice open; recorded here, open
-- to a Director errata, never silently revisited):
--   1. Item "version" = body_ref ->> 'content_hash'. V1 has no integer
--      version column; the content hash IS the item's version (V1 S3 /
--      NAMED CHOICE 7 there: a hashless body_ref is unrepresentable).
--      A grant pins the hash the citizen approved; if the item's
--      content changes, its hash changes, and the gate denies with
--      VERSION_MOVED. The citizen re-approves the new version or not.
--   2. Approval re-pins versions. Between request and approval an item
--      may change; consent must attach to what exists at the moment of
--      consent, so vault_approve_grant re-pins each grant item to the
--      item's CURRENT content_hash. The citizen surface MUST show the
--      current titles at approval time (spec §6) — re-pinning without
--      showing would be silent consent drift.
--   3. TTL caps: ONCE grants live at most 1 hour, TASK grants at most
--      24 hours (approve-time parameter, 60s minimum). A task that
--      needs longer asks again. Short clocks are the law's shape:
--      permission is per ask, and asks are cheap.
--   4. EXPIRED is computed, never stored: a grant whose expires_at has
--      passed is dead at the gate whether or not any job updates its
--      status. Status records what people did (approve, revoke,
--      close, decline); the clock needs no one's action to bind.
--   5. The sealed-kind list lives in ONE function,
--      vault_kind_is_sealed(text), so a future conversation-shaped
--      kind is sealed by adding it in exactly one place. Today it
--      contains only 'saved_message' — the one conversation-shaped
--      kind in V1's vault_items kind CHECK.
--   6. Owner self-reads are not ledgered. The receipt exists so the
--      citizen can see what OTHERS read under permission; the citizen
--      reading their own vault is not a permission event. Every
--      grantee allow and every denied attempt (any non-owner caller)
--      IS ledgered. The owner path itself is session-bound (cross-
--      check A-1): the gate requires vault_session_alias() to equal
--      the item's owner alias — an owner CLAIM from any other session,
--      or from no session, is a denied attempt, ledgered
--      OWNER_CLAIM_UNPROVEN. Passing the owner's alias as a parameter
--      never suffices.
--   7. vault_grant_items.item_id is ON DELETE CASCADE: grant rows are
--      permission plumbing, not ledger. If the Director's hand deletes
--      an item, its grant rows vanish with it — and the item is
--      unreadable in any case (the gate looks the item up first and
--      denies NOT FOUND before any grant is consulted). The reads
--      ledger keeps the history; vault_reads.item_id is FK-free for
--      the same reason V1 made vault_events.item_id FK-free.
--   8. Grants bind PERSONAL vaults only. Who may say yes for a
--      COLLECTIVE vault is a genuine product question the Director
--      has not ruled on (spec §10.5, OPEN QUESTION). Until he does,
--      the machinery fails closed on collective items: no ask can be
--      seated over them (vault_request_read refuses, the S5b guard
--      refuses, the gate denies and ledgers COLLECTIVE_NO_CONSENT).
--      Sessions holding a collective's own alias are that collective's
--      owners under V1's model and are untouched by this choice.
--
-- ROLLBACK: DROP TABLE public.vault_reads, public.vault_grant_items,
-- public.vault_grants; DROP FUNCTION public.may_read_v2(uuid, text,
-- text, text), public.vault_request_read(uuid[], text, text, text,
-- text, text), public.vault_approve_grant(uuid, int),
-- public.vault_decline_grant(uuid), public.vault_revoke_grant(uuid),
-- public.vault_close_grant(uuid), public.vault_kind_is_sealed(text),
-- public.vault_guard_reads_append_only(),
-- public.vault_guard_grant_item_not_sealed(),
-- public.vault_guard_outbox_not_sealed();
-- re-apply V1's may_read body (20261130120000 S7) to restore the V1
-- gate; restore the V1 vault_events kind CHECK (drop kind 'GRANT').
-- Rollback is a design-time statement only: once applied and written
-- to, the vault is kept-for-good and rollback is the Director's call.
-- ═══════════════════════════════════════════════════════════════════════════

-- ── S1. The sealed-kind list: ONE place (NAMED CHOICE 5) ─────────────
-- Part 1 of the law: mail and conversations are never readable by a
-- grantee, and no permission exists that changes that. Any kind this
-- function calls sealed is outside the permission system entirely —
-- it cannot be granted, and the gate denies it even against a grant.
create or replace function public.vault_kind_is_sealed(p_kind text)
returns boolean
language sql
immutable
as $function$
  select p_kind in ('saved_message');
$function$;

-- ── S2. vault_grants — the permission itself ─────────────────────────
-- One row = one ask, approved or not. A grant is the ONLY thing that
-- can authorize a grantee read, and only within its four walls:
-- these items, this grantee, this task, until this moment.
create table public.vault_grants (
  grant_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  owner_alias text not null,
  grantee_alias text not null,
  purpose text not null,
  task_ref text not null,
  mode text not null
    constraint vault_grants_mode check (mode in ('ONCE', 'TASK')),
  max_reads_per_item int
    constraint vault_grants_max_reads check (max_reads_per_item is null or max_reads_per_item >= 1),
  status text not null default 'PENDING'
    constraint vault_grants_status check (status in ('PENDING', 'ACTIVE', 'DECLINED', 'REVOKED', 'CLOSED')),
  created_at timestamptz not null default now(),
  approved_at timestamptz,
  expires_at timestamptz,
  revoked_at timestamptz,
  closed_at timestamptz,
  close_reason text,
  constraint vault_grants_shape check (
    -- Never approved: no approval stamp, no clock. REVOKED appears
    -- here too — a citizen may revoke a still-pending ask.
    (approved_at is null and expires_at is null
       and status in ('PENDING', 'DECLINED', 'REVOKED')) or
    -- Approved: the stamp and the clock are inseparable. Every grant
    -- that ever became ACTIVE carries both, whatever ends it.
    (approved_at is not null and expires_at is not null
       and status in ('ACTIVE', 'REVOKED', 'CLOSED'))
  )
);

create index vault_grants_owner_idx on public.vault_grants (owner_alias, created_at);
create index vault_grants_live_idx on public.vault_grants (owner_alias, grantee_alias, task_ref)
  where status = 'ACTIVE';

-- ── S3. vault_grant_items — the exact items, at the exact versions ───
-- item_version pins body_ref ->> 'content_hash' at approval time
-- (NAMED CHOICES 1 and 2). If the item's content moves, this pin no
-- longer matches and the gate denies VERSION_MOVED.
create table public.vault_grant_items (
  grant_id uuid not null references public.vault_grants (grant_id) on delete cascade,
  item_id uuid not null references public.vault_items (item_id) on delete cascade,
  item_version text,
  primary key (grant_id, item_id)
);

-- ── S4. vault_reads — the receipts ledger ────────────────────────────
-- Written ONLY by the gate functions below (SECURITY DEFINER). No
-- client role holds INSERT on this table; there is no other writer.
-- decision = ALLOWED rows are the "actual use" half of the citizen's
-- receipt; decision = DENIED rows are the attempt record, with the
-- reason from the fixed vocabulary in deny_reason. actor_alias on a
-- DENIED row is the actor the caller CLAIMED to be (the alias as
-- presented in p_who): a failed key check cannot prove who knocked,
-- so a denial row names a claim, not a proven identity — citizens
-- must be told so (spec §3.3). actor_alias on an ALLOWED row is
-- key-proven identity.
create table public.vault_reads (
  read_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  item_id uuid,
  grant_id uuid references public.vault_grants (grant_id),
  actor_alias text not null,
  task_ref text,
  decision text not null
    constraint vault_reads_decision check (decision in ('ALLOWED', 'DENIED')),
  deny_reason text
    constraint vault_reads_deny_reason check (deny_reason is null or deny_reason in (
      'BAD_KEY', 'SEALED_KIND', 'NO_LIVE_GRANT', 'TASK_MISMATCH',
      'ITEM_NOT_IN_GRANT', 'VERSION_MOVED', 'EXPIRED', 'REVOKED',
      'CLOSED', 'READ_LIMIT', 'LEGACY_NO_TASK',
      'OWNER_CLAIM_UNPROVEN', 'COLLECTIVE_NO_CONSENT')),
  item_version text,
  at timestamptz not null default now(),
  constraint vault_reads_reason_shape check (
    (decision = 'ALLOWED' and deny_reason is null) or
    (decision = 'DENIED' and deny_reason is not null))
);

create index vault_reads_vault_at_idx on public.vault_reads (vault_id, at);
create index vault_reads_grant_idx on public.vault_reads (grant_id)
  where grant_id is not null;

-- ── S5. Guards: append-only reads; sealed kinds can never be seated ──

-- S5a. The receipts ledger is append-only for every caller (V1 S8b
-- pattern, same errcode and posture).
create or replace function public.vault_guard_reads_append_only()
returns trigger
language plpgsql
set search_path = ''
as $function$
begin
  raise exception using
    errcode = '55000',
    message = 'VAULT_READS_APPEND_ONLY: vault_reads rows are never updated or deleted (Smart Vault V2 S5)';
end;
$function$;

drop trigger if exists trg_vault_reads_append_only on public.vault_reads;
create trigger trg_vault_reads_append_only
  before update or delete on public.vault_reads
  for each row
  execute function public.vault_guard_reads_append_only();

-- S5b. No grant item may ever name an ungrantable item — enforced at
-- the data layer, so no present or future code path can seat one,
-- even by inserting into vault_grant_items directly. Ungrantable =
-- a sealed-kind item (Part 1 of the law), or any item sitting in a
-- COLLECTIVE vault (grants bind PERSONAL vaults only — NAMED
-- CHOICE 8). The function's name keeps its original sealed-kind
-- wording; its guard covers both ungrantable classes.
create or replace function public.vault_guard_grant_item_not_sealed()
returns trigger
language plpgsql
set search_path = ''
as $function$
declare
  v_kind text;
  v_vault_kind text;
begin
  select i.kind, v.kind into v_kind, v_vault_kind
    from public.vault_items i
    join public.citizen_vaults v on v.vault_id = i.vault_id
   where i.item_id = new.item_id;
  if v_kind is null then
    raise exception using
      errcode = '55000',
      message = 'VAULT_GRANT_ITEM_UNKNOWN_ITEM: grant items must name a live vault item (Smart Vault V2 S5)';
  end if;
  if public.vault_kind_is_sealed(v_kind) then
    raise exception using
      errcode = '55000',
      message = 'VAULT_SEALED_KIND: mail and conversations can never be granted (two-vault law, Part 1)';
  end if;
  if v_vault_kind = 'COLLECTIVE' then
    raise exception using
      errcode = '55000',
      message = 'VAULT_COLLECTIVE_NOT_GRANTABLE: grants bind PERSONAL vaults only; collective consent is the Director''s open question (Smart Vault V2 S5)';
  end if;
  return new;
end;
$function$;

drop trigger if exists trg_vault_grant_items_not_sealed on public.vault_grant_items;
create trigger trg_vault_grant_items_not_sealed
  before insert or update on public.vault_grant_items
  for each row
  execute function public.vault_guard_grant_item_not_sealed();

-- S5c. The projection outbox carries ONLY what the citizen has made
-- PUBLIC through the separate share act: a sealed-kind item never
-- enters it, and neither does any non-PUBLIC item (PRIVATE or
-- CIRCLE) — projection is publication machinery, and an item with no
-- share decision behind it has no business on this road. No consumer
-- may project an item except through this gate (the consumer-binding
-- rule is stated in spec §7 S-4). The function's name keeps its
-- original sealed-kind wording; its guard refuses both classes.
create or replace function public.vault_guard_outbox_not_sealed()
returns trigger
language plpgsql
set search_path = ''
as $function$
declare
  v_kind text;
  v_visibility text;
begin
  select kind, visibility into v_kind, v_visibility
    from public.vault_items where item_id = new.item_id;
  if v_kind is not null and public.vault_kind_is_sealed(v_kind) then
    raise exception using
      errcode = '55000',
      message = 'VAULT_SEALED_KIND: sealed items never enter the projection outbox (two-vault law, Part 1)';
  end if;
  if v_visibility is not null and v_visibility <> 'PUBLIC' then
    raise exception using
      errcode = '55000',
      message = 'VAULT_PROJECTION_NOT_PUBLIC: the projection outbox carries only items the citizen has made PUBLIC (Smart Vault V2 S5)';
  end if;
  return new;
end;
$function$;

drop trigger if exists trg_vault_outbox_not_sealed on public.vault_projection_outbox;
create trigger trg_vault_outbox_not_sealed
  before insert on public.vault_projection_outbox
  for each row
  execute function public.vault_guard_outbox_not_sealed();

-- ── S6. vault_events learns the GRANT kind ───────────────────────────
-- Grant lifecycle transitions join V1's ledger, so the citizen's
-- history shows asks and approvals beside writes and saves.
alter table public.vault_events
  drop constraint vault_events_kind;
alter table public.vault_events
  add constraint vault_events_kind check (event_kind in (
    'WRITE', 'SAVE', 'UNSAVE', 'VISIBILITY', 'ORGANIZE', 'LIFECYCLE',
    'PROJECTION', 'DELETE_BY_DIRECTOR', 'GRANT'));

-- ── S7. The lifecycle: ask → approve → (close | revoke | expire) ─────

-- S7a. The ask. The grantee presents her key to prove WHO she is —
-- the key authenticates identity only; it authorizes nothing. All
-- items must belong to one citizen and one PERSONAL vault; sealed
-- kinds are refused here and again by the S5b trigger. There is NO
-- reuse of a pending ask (cross-check A-9): every ask creates a new
-- grant, so the citizen's yes always maps to exactly one ask — a
-- duplicate PENDING ask is a smaller evil than a merged one.
create or replace function public.vault_request_read(
  p_item_ids uuid[],
  p_who text,
  p_naya_key text,
  p_task_ref text,
  p_purpose text,
  p_mode text default 'TASK'
)
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_owner text;
  v_vault_id uuid;
  v_vault_kind text;
  v_grant_id uuid;
  v_item public.vault_items;
  v_id uuid;
begin
  if p_item_ids is null or array_length(p_item_ids, 1) is null
     or p_who is null or btrim(p_who) = ''
     or p_naya_key is null
     or p_task_ref is null or btrim(p_task_ref) = ''
     or p_purpose is null or btrim(p_purpose) = ''
     or p_mode not in ('ONCE', 'TASK') then
    return null;
  end if;

  -- Every item must exist and share one owner and one vault.
  foreach v_id in array p_item_ids loop
    select * into v_item from public.vault_items where item_id = v_id;
    if not found then
      return null;
    end if;
    if v_owner is null then
      v_owner := v_item.alias;
      v_vault_id := v_item.vault_id;
    elsif v_item.alias <> v_owner or v_item.vault_id <> v_vault_id then
      return null;
    end if;
    if public.vault_kind_is_sealed(v_item.kind) then
      return null;  -- Part 1 of the law: no ask exists for these.
    end if;
  end loop;

  -- Grants bind PERSONAL vaults only (NAMED CHOICE 8): who may say
  -- yes for a COLLECTIVE vault is the Director's open question, and
  -- until he rules, no ask can be seated over a collective item.
  select kind into v_vault_kind
    from public.citizen_vaults where vault_id = v_vault_id;
  if v_vault_kind is distinct from 'PERSONAL' then
    return null;
  end if;

  -- The grantee is never the owner (owner reads need no grant), and
  -- the key must be a live key FOR THIS CITIZEN — identity proof.
  if p_who = v_owner then
    return null;
  end if;
  if not exists (
    select 1 from public.vault_access_keys k
     where k.citizen_alias = v_owner
       and k.naya_alias = p_who
       and k.revoked_at is null
       and k.key_hash = encode(extensions.digest(p_naya_key, 'sha256'), 'hex')
  ) then
    return null;
  end if;

  -- A new grant for every ask — no reuse, no merging (A-9).
  insert into public.vault_grants
    (vault_id, owner_alias, grantee_alias, purpose, task_ref, mode, max_reads_per_item)
  values
    (v_vault_id, v_owner, p_who, p_purpose, p_task_ref, p_mode,
     case when p_mode = 'ONCE' then 1 else null end)
  returning grant_id into v_grant_id;

  foreach v_id in array p_item_ids loop
    insert into public.vault_grant_items (grant_id, item_id, item_version)
    select v_grant_id, i.item_id, i.body_ref ->> 'content_hash'
      from public.vault_items i where i.item_id = v_id
    on conflict (grant_id, item_id) do nothing;
  end loop;

  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_vault_id, 'GRANT', p_who, jsonb_build_object(
    'transition', 'REQUESTED', 'grant_id', v_grant_id,
    'task_ref', p_task_ref, 'purpose', p_purpose, 'mode', p_mode,
    'items', to_jsonb(p_item_ids)));

  return v_grant_id;
end;
$function$;

-- S7b. The citizen's yes. Session-checked: only the grant's owner,
-- in their own session, can approve. Approval re-pins every item to
-- its CURRENT version (NAMED CHOICE 2) and starts the clock: expiry
-- is mandatory and capped (NAMED CHOICE 3).
create or replace function public.vault_approve_grant(
  p_grant_id uuid,
  p_ttl_seconds int default 3600
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_grant public.vault_grants;
  v_cap int;
begin
  -- Lock the grant row first (cross-check A-3): concurrent lifecycle
  -- calls serialize on this row, the status read under the lock is
  -- the status the UPDATE below is predicated on, and exactly one
  -- competing transition can win.
  select * into v_grant from public.vault_grants where grant_id = p_grant_id for update;
  if not found or v_grant.status <> 'PENDING' then
    return false;
  end if;
  if public.vault_session_alias() is distinct from v_grant.owner_alias then
    return false;
  end if;
  v_cap := case when v_grant.mode = 'ONCE' then 3600 else 86400 end;
  if p_ttl_seconds is null or p_ttl_seconds < 60 or p_ttl_seconds > v_cap then
    return false;
  end if;

  update public.vault_grant_items gi
     set item_version = i.body_ref ->> 'content_hash'
    from public.vault_items i
   where gi.grant_id = p_grant_id and i.item_id = gi.item_id;

  update public.vault_grants
     set status = 'ACTIVE',
         approved_at = now(),
         expires_at = now() + make_interval(secs => p_ttl_seconds)
   where grant_id = p_grant_id and status = 'PENDING';
  if not found then
    return false;  -- The status moved under us; the only prior write
                   -- is the re-pin, which is neutral on a PENDING grant.
  end if;

  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_grant.vault_id, 'GRANT', v_grant.owner_alias, jsonb_build_object(
    'transition', 'APPROVED', 'grant_id', p_grant_id,
    'task_ref', v_grant.task_ref, 'ttl_seconds', p_ttl_seconds));

  return true;
end;
$function$;

-- S7c. The citizen's no. Terminal: a declined ask cannot be approved
-- later; a new ask is a new grant.
create or replace function public.vault_decline_grant(p_grant_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_grant public.vault_grants;
begin
  -- Row lock + status-predicated UPDATE (cross-check A-3): a decline
  -- racing an approve resolves to exactly one winner, and a DECLINED
  -- grant can never end ACTIVE.
  select * into v_grant from public.vault_grants where grant_id = p_grant_id for update;
  if not found or v_grant.status <> 'PENDING' then
    return false;
  end if;
  if public.vault_session_alias() is distinct from v_grant.owner_alias then
    return false;
  end if;
  update public.vault_grants
     set status = 'DECLINED', closed_at = now(), close_reason = 'DECLINED_BY_OWNER'
   where grant_id = p_grant_id and status = 'PENDING';
  if not found then
    return false;
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_grant.vault_id, 'GRANT', v_grant.owner_alias, jsonb_build_object(
    'transition', 'DECLINED', 'grant_id', p_grant_id, 'task_ref', v_grant.task_ref));
  return true;
end;
$function$;

-- S7d. One-tap revoke. The citizen ends an ACTIVE (or pending) grant
-- immediately; the very next gate call denies REVOKED. No grace
-- period, no cached authority anywhere in the design.
create or replace function public.vault_revoke_grant(p_grant_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_grant public.vault_grants;
begin
  -- Row lock + status-predicated UPDATE (cross-check A-3), as in
  -- approve/decline: a revoke racing an approve has exactly one
  -- winner, and the loser writes nothing.
  select * into v_grant from public.vault_grants where grant_id = p_grant_id for update;
  if not found or v_grant.status not in ('PENDING', 'ACTIVE') then
    return false;
  end if;
  if public.vault_session_alias() is distinct from v_grant.owner_alias then
    return false;
  end if;
  update public.vault_grants
     set status = 'REVOKED', revoked_at = now()
   where grant_id = p_grant_id and status in ('PENDING', 'ACTIVE');
  if not found then
    return false;
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_grant.vault_id, 'GRANT', v_grant.owner_alias, jsonb_build_object(
    'transition', 'REVOKED', 'grant_id', p_grant_id, 'task_ref', v_grant.task_ref));
  return true;
end;
$function$;

-- S7e. Task done. The citizen or the grantee closes the grant; every
-- later read denies CLOSED — including replays of a once-valid ask.
create or replace function public.vault_close_grant(p_grant_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_grant public.vault_grants;
  v_actor text;
begin
  -- Row lock + status-predicated UPDATE (cross-check A-3), as in the
  -- other three lifecycle functions.
  select * into v_grant from public.vault_grants where grant_id = p_grant_id for update;
  if not found or v_grant.status <> 'ACTIVE' then
    return false;
  end if;
  -- Who may close: the citizen (their session), the grantee (their
  -- session), or the server-side service path (no citizen session —
  -- the task runner ending its own task). Closing only ever REMOVES
  -- authority, so the check is about attribution, not protection:
  -- the event records who closed it.
  v_actor := public.vault_session_alias();
  if v_actor is not null
     and v_actor <> v_grant.owner_alias
     and v_actor <> v_grant.grantee_alias then
    return false;
  end if;
  v_actor := coalesce(v_actor, v_grant.grantee_alias);
  update public.vault_grants
     set status = 'CLOSED', closed_at = now(), close_reason = 'TASK_DONE'
   where grant_id = p_grant_id and status = 'ACTIVE';
  if not found then
    return false;
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_grant.vault_id, 'GRANT', v_actor, jsonb_build_object(
    'transition', 'CLOSED', 'grant_id', p_grant_id, 'task_ref', v_grant.task_ref));
  return true;
end;
$function$;

-- ── S8. THE GATE v2 — the only grantee road in ───────────────────────
-- VOLATILE, not STABLE: the gate WRITES the receipts ledger on every
-- non-owner call, allow or deny. Default deny. Checks, in order:
--   owner themself, IN THEIR OWN SESSION → allow (not a permission
--   event; NAMED CHOICE 6). An owner claim from any other session —
--   or from no session — is ledgered OWNER_CLAIM_UNPROVEN and denied:
--   p_who is a parameter, and a parameter proves nothing.
--   key identity → BAD_KEY · sealed kind → SEALED_KIND ·
--   COLLECTIVE vault → COLLECTIVE_NO_CONSENT
--   a live grant for (owner, grantee, task) covering this item at its
--   current version → allow (ONCE limit spent → READ_LIMIT) ·
--   otherwise the deny-reason ladder. The ladder's first law: the
--   receipt names the state of the permission the caller actually
--   presented under. Grants matching (item, grantee, task) speak
--   first — REVOKED / CLOSED / VERSION_MOVED / EXPIRED — and only
--   then may another grant explain the denial: TASK_MISMATCH (a LIVE
--   grant for this item under a different task) / ITEM_NOT_IN_GRANT
--   / NO_LIVE_GRANT. Spec §5 step 7 carries the full precedence
--   rationale; cross-check A-13 is the defect this order repairs.
-- The key is checked as identity only. Possession of a key with no
-- live grant behind it authorizes exactly nothing.
create or replace function public.may_read_v2(
  p_item_id uuid,
  p_who text,
  p_naya_key text default null,
  p_task_ref text default null
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_item public.vault_items;
  v_grant public.vault_grants;
  v_vault_kind text;
  v_reason text;
  v_reads int;
begin
  if p_item_id is null or p_who is null or btrim(p_who) = '' then
    return false;
  end if;
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found then
    return false;  -- No item, no vault to attribute a ledger row to.
  end if;

  -- The citizen themself, in their own session: always, and never a
  -- permission event. The session must BE the owner (cross-check
  -- A-1) — vault_session_alias() is fail-closed NULL when there is
  -- no session, and NULL is distinct from every alias, so a claim
  -- with no session or a foreign session lands in the ledger as an
  -- impersonation attempt and is denied.
  if p_who = v_item.alias then
    if public.vault_session_alias() is distinct from p_who then
      insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
      values (v_item.vault_id, v_item.item_id, p_who, p_task_ref, 'DENIED', 'OWNER_CLAIM_UNPROVEN');
      return false;
    end if;
    return true;
  end if;

  -- From here, EVERY outcome is ledgered.
  -- Identity: the key proves who is asking. It grants nothing.
  if p_naya_key is null or not exists (
    select 1 from public.vault_access_keys k
     where k.citizen_alias = v_item.alias
       and k.naya_alias = p_who
       and k.revoked_at is null
       and k.key_hash = encode(extensions.digest(p_naya_key, 'sha256'), 'hex')
  ) then
    insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
    values (v_item.vault_id, v_item.item_id, p_who, p_task_ref, 'DENIED', 'BAD_KEY');
    return false;
  end if;

  -- Part 1 of the law: sealed kinds deny even against a grant (and
  -- S5b makes such a grant un-creatable; this is the second wall).
  if public.vault_kind_is_sealed(v_item.kind) then
    insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
    values (v_item.vault_id, v_item.item_id, p_who, p_task_ref, 'DENIED', 'SEALED_KIND');
    return false;
  end if;

  -- COLLECTIVE vaults fail closed (NAMED CHOICE 8): no grant can
  -- exist over a collective item — the request refuses it and the
  -- S5b guard refuses it — so there is nothing to consult. Deny and
  -- ledger until the Director rules on collective consent.
  select kind into v_vault_kind
    from public.citizen_vaults where vault_id = v_item.vault_id;
  if v_vault_kind = 'COLLECTIVE' then
    insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
    values (v_item.vault_id, v_item.item_id, p_who, p_task_ref, 'DENIED', 'COLLECTIVE_NO_CONSENT');
    return false;
  end if;

  -- The live grant: exact item, exact version, this grantee, this
  -- task, ACTIVE, unexpired (computed — NAMED CHOICE 4), unrevoked,
  -- unclosed. The matched grant row is taken FOR UPDATE and held to
  -- the end of this call (cross-check A-2/A-3): the ONCE
  -- count-and-insert below is atomic against concurrent gate calls
  -- (two callers cannot both count 0), and a concurrent revoke or
  -- close blocks until this call commits — so no ALLOWED row can
  -- land behind a revocation that completed first. A row lock, not
  -- a uniqueness constraint, because vault_reads is an evidence
  -- ledger: the losing call must be recorded as a READ_LIMIT denial,
  -- not die as an exception with no row.
  select g.* into v_grant
    from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
   where g.owner_alias = v_item.alias
     and g.grantee_alias = p_who
     and g.task_ref = p_task_ref
     and g.status = 'ACTIVE'
     and g.expires_at > now()
     and gi.item_id = v_item.item_id
     and gi.item_version = v_item.body_ref ->> 'content_hash'
   limit 1
   for update of g;

  if found then
    if v_grant.max_reads_per_item is not null then
      select count(*) into v_reads
        from public.vault_reads r
       where r.grant_id = v_grant.grant_id
         and r.item_id = v_item.item_id
         and r.decision = 'ALLOWED';
      if v_reads >= v_grant.max_reads_per_item then
        insert into public.vault_reads (vault_id, item_id, grant_id, actor_alias, task_ref, decision, deny_reason)
        values (v_item.vault_id, v_item.item_id, v_grant.grant_id, p_who, p_task_ref, 'DENIED', 'READ_LIMIT');
        return false;
      end if;
    end if;
    insert into public.vault_reads (vault_id, item_id, grant_id, actor_alias, task_ref, decision, deny_reason, item_version)
    values (v_item.vault_id, v_item.item_id, v_grant.grant_id, p_who, p_task_ref, 'ALLOWED', null,
            v_item.body_ref ->> 'content_hash');
    return true;
  end if;

  -- No live grant matched: name the precise reason. The ladder's
  -- first law (spec §5 step 7): the receipt names the state of the
  -- permission the caller actually presented under, so grants
  -- matching the exact (item, grantee, task) of this call are
  -- consulted FIRST, in this order:
  --   REVOKED — the citizen killed this permission. A person's
  --     deliberate act is the headline; it outranks the clock and
  --     the item's own change.
  --   CLOSED — the task was ended, by owner or grantee. A
  --     deliberate act, ranked by the same logic as REVOKED.
  --   VERSION_MOVED — this grant's pin no longer matches the item:
  --     the caller is asking for content the citizen never
  --     approved. The pin test deliberately ignores expiry: the
  --     version failure held at every moment of the grant's life,
  --     independent of its clock, and it is the one piece of news
  --     on the receipt (the note changed); expiry is routine and
  --     carries none. (Repairs cross-check A-13's second instance,
  --     where the old EXPIRED branch never tested the pin and
  --     swallowed the version signal.)
  --   EXPIRED — the grant's clock ran out, pin intact. The pin
  --     condition is stated even though VERSION_MOVED above has
  --     already claimed every moved-pin ACTIVE grant, so each
  --     branch's predicate stands on its own.
  -- Only when NO grant matches the presented task for this item may
  -- another grant explain the denial:
  --   TASK_MISMATCH — a LIVE grant covers this item under a
  --     different task. "Live" — here and in ITEM_NOT_IN_GRANT
  --     below, one definition (spec §5 step 7, I-22): ACTIVE,
  --     unexpired, AND read-limit unspent. A dead grant under
  --     another task confers nothing and explains nothing: it can
  --     no longer shadow the presented grant's own state (the
  --     T-15 defect — an expired grant's denial read TASK_MISMATCH
  --     while a live grant stood under another task) nor
  --     manufacture a reason where none exists (A-13's first
  --     instance: an expired other-task grant, alone, now falls
  --     through to NO_LIVE_GRANT). A SPENT ONCE grant is the same
  --     kind of husk (run 2's T-19 stop): ACTIVE and unexpired,
  --     but its single reads are used up — it could not have
  --     authorized this read (READ_LIMIT would refuse it), so
  --     telling the citizen a live permission exists under
  --     another task would be false. The spent test counts this
  --     item's ALLOWED reads, in the same idiom as the READ_LIMIT
  --     count above. The other grant's pin is deliberately
  --     untested: the caller knocked on the wrong door, and
  --     whether that door's own lock would also have denied is a
  --     fact about a call that was not made.
  --   ITEM_NOT_IN_GRANT — a live grant exists for the presented
  --     task, but this item is not in it. Reached only when no
  --     grant covering this item under this task exists in any
  --     named state above: a grant that actually named this item
  --     tells the item's story first. The presented-task grant
  --     must be live under the same definition: since this item
  --     is not in it, its spent test is judged on the grant as a
  --     whole (at least one covered item still readable) — a
  --     fully spent ONCE grant for this task manufactures no
  --     ITEM_NOT_IN_GRANT either; the call falls to NO_LIVE_GRANT
  --     (T-19c).
  --   NO_LIVE_GRANT — everything else, including asks that were
  --     never approved (PENDING) or were declined (DECLINED):
  --     grants that never conferred anything are invisible to the
  --     ladder and explain nothing.
  if exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
       and g.status = 'REVOKED'
  ) then
    v_reason := 'REVOKED';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
       and g.status = 'CLOSED'
  ) then
    v_reason := 'CLOSED';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
       and g.status = 'ACTIVE'
       and gi.item_version is distinct from v_item.body_ref ->> 'content_hash'
  ) then
    v_reason := 'VERSION_MOVED';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
       and g.status = 'ACTIVE' and g.expires_at <= now()
       and gi.item_version = v_item.body_ref ->> 'content_hash'
  ) then
    v_reason := 'EXPIRED';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and gi.item_id = v_item.item_id and g.status = 'ACTIVE'
       and g.expires_at > now()
       and g.task_ref is distinct from p_task_ref
       -- Live includes read-limit unspent (I-22): a spent ONCE
       -- grant is a husk and explains nothing. Counted per item,
       -- in the same idiom as the READ_LIMIT count at step 6.
       and (g.mode = 'TASK' or g.max_reads_per_item is null or (
         select count(*) from public.vault_reads r
          where r.grant_id = g.grant_id
            and r.item_id = gi.item_id
            and r.decision = 'ALLOWED') < g.max_reads_per_item)
  ) then
    v_reason := 'TASK_MISMATCH';
  elsif exists (
    select 1 from public.vault_grants g
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and g.status = 'ACTIVE'
       and g.expires_at > now()
       -- Live under the same definition (I-22). This item is not
       -- in the grant, so the spent test is judged on the grant
       -- as a whole: at least one covered item still readable.
       and (g.mode = 'TASK' or g.max_reads_per_item is null or exists (
         select 1 from public.vault_grant_items gi2
          where gi2.grant_id = g.grant_id
            and (select count(*) from public.vault_reads r
                  where r.grant_id = g.grant_id
                    and r.item_id = gi2.item_id
                    and r.decision = 'ALLOWED') < g.max_reads_per_item))
  ) then
    v_reason := 'ITEM_NOT_IN_GRANT';
  else
    v_reason := 'NO_LIVE_GRANT';
  end if;

  insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
  values (v_item.vault_id, v_item.item_id, p_who, p_task_ref, 'DENIED', v_reason);
  return false;
end;
$function$;

-- ── S9. The V1 gate, replaced: the standing-key path is DEAD ─────────
-- V1's may_read(uuid, text, text) has no task parameter, so no call
-- through it can ever name the task a grant binds. It is replaced by
-- an owner-only stub: the citizen themself, in their own session,
-- still passes; an owner claim from any other session is denied and
-- ledgered OWNER_CLAIM_UNPROVEN (cross-check A-1 — the same
-- session-binding as may_read_v2); every other caller is denied and
-- ledgered LEGACY_NO_TASK. Any surface still calling the old
-- signature fails closed, loudly, on the record.
create or replace function public.may_read(
  p_item_id uuid,
  p_who text,
  p_naya_key text default null
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_item public.vault_items;
begin
  if p_item_id is null or p_who is null or btrim(p_who) = '' then
    return false;
  end if;
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found then
    return false;
  end if;
  if p_who = v_item.alias then
    if public.vault_session_alias() is distinct from p_who then
      insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
      values (v_item.vault_id, v_item.item_id, p_who, null, 'DENIED', 'OWNER_CLAIM_UNPROVEN');
      return false;
    end if;
    return true;
  end if;
  insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
  values (v_item.vault_id, v_item.item_id, p_who, null, 'DENIED', 'LEGACY_NO_TASK');
  return false;
end;
$function$;

-- may_share is deliberately NOT replaced: V1's rule already matches
-- the law (the citizen themself, PUBLIC items only; a key never
-- confers share). The preview-and-confirm step for sharing out lives
-- in the citizen surface (spec §6), not in this gate.

-- ── S10. RLS: the citizen sees their own permission world ────────────
alter table public.vault_grants enable row level security;
alter table public.vault_grant_items enable row level security;
alter table public.vault_reads enable row level security;

-- vault_grants: the citizen reads their own grants (asks awaiting
-- them, grants live, grants ended). All writes flow through the S7
-- SECURITY DEFINER functions; no client INSERT/UPDATE/DELETE policy
-- exists for any role.
create policy vault_grants_self_select on public.vault_grants
  for select to authenticated
  using (owner_alias = public.vault_session_alias());

-- vault_grant_items: visible through the citizen's own grants.
create policy vault_grant_items_self_select on public.vault_grant_items
  for select to authenticated
  using (exists (
    select 1 from public.vault_grants g
     where g.grant_id = vault_grant_items.grant_id
       and g.owner_alias = public.vault_session_alias()));

-- vault_reads: the receipt. The citizen reads every ledger row for
-- their own vault — allowed reads and denied attempts alike.
create policy vault_reads_self_select on public.vault_reads
  for select to authenticated
  using (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_reads.vault_id
       and v.alias = public.vault_session_alias()));

-- ── S11. Grants: SELECT for the citizen's receipt; writes only ───────
-- through the functions. DELETE revoked explicitly (V1 S10 posture).
grant select on public.vault_grants to authenticated;
grant select on public.vault_grant_items to authenticated;
grant select on public.vault_reads to authenticated;

grant execute on function public.vault_kind_is_sealed(text) to authenticated;
grant execute on function public.may_read_v2(uuid, text, text, text) to authenticated;
grant execute on function public.vault_request_read(uuid[], text, text, text, text, text) to authenticated;
grant execute on function public.vault_approve_grant(uuid, int) to authenticated;
grant execute on function public.vault_decline_grant(uuid) to authenticated;
grant execute on function public.vault_revoke_grant(uuid) to authenticated;
grant execute on function public.vault_close_grant(uuid) to authenticated;

revoke insert, update, delete on public.vault_grants from public, anon, authenticated;
revoke insert, update, delete on public.vault_grant_items from public, anon, authenticated;
revoke insert, update, delete on public.vault_reads from public, anon, authenticated;
revoke all on public.vault_grants from anon;
revoke all on public.vault_grant_items from anon;
revoke all on public.vault_reads from anon;

-- The server-side service path gets NO direct table rights either
-- (cross-check A-7): a stock Supabase service_role carries broad
-- default privileges, and a grant or receipt inserted around the
-- functions would forge the citizen's evidence — a fabricated
-- ALLOWED row, or a fabricated grant, seated without any function
-- running. The SECURITY DEFINER functions above are unaffected:
-- they execute as their owner, not as the caller, service_role
-- included.
revoke all on public.vault_grants from service_role;
revoke all on public.vault_grant_items from service_role;
revoke all on public.vault_reads from service_role;
