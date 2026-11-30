-- 20261130120000_smart_vault_layer_v1.sql
-- Smart Vault layer v1: the per-citizen vault tables, the gate, and the
-- kept-for-good structures (Backend-Finish step 2, build slice 1).
--
-- SOURCE: BRAIN/02-ARCHITECTURE/0004-SMART-VAULT-LAYER-V1.ai.md (PROPOSED,
-- landed b1750ee0), sections 1-5 + build step 7.2. The spec is law for this
-- file: record shapes are section 2 verbatim, enforcement is section 3,
-- the gate is section 4.1. Where the spec left a choice open, the choice
-- taken is named under NAMED CHOICES below; nothing in the spec's meaning
-- was changed.
--
-- STATUS: FILE ONLY -- NOT APPLIED anywhere. Applying this migration is a
-- production database change and is the Human Director's tap (spec 7.2).
-- Registered PENDING_REVIEW_NOT_PRODUCTION_APPLIED.
-- Live execution of tests/sql/smart_vault_layer_verify.sql is a
-- reviewer-verified step before apply (no PostgreSQL in the loop VM;
-- this file is parse-verified under the genuine PostgreSQL parser,
-- pglast, and statically asserted by tests/test_smart_vault_migration.py).
--
-- WHAT THIS MIGRATION DOES:
--   1. public.vault_session_alias() -- the session's citizen alias, read
--      from the JWT exactly as the Smart Mail RLS hardening reads it
--      (20261023190000: app_metadata.smart_alias, user_metadata fallback).
--      Fail-closed: any error or absence yields NULL, and NULL matches no
--      vault, so every policy below denies.
--   2. Four spec tables: citizen_vaults, vault_items, vault_events,
--      vault_projection_outbox (spec 2.1-2.4), plus ONE supporting table,
--      vault_access_keys (see NAMED CHOICE 1).
--   3. RLS on all five tables with the spec 4.1 access shape: a citizen
--      reaches only their own vault's rows, keyed on the session alias.
--      No policy exists for any other reader and no policy exists for
--      DELETE on any table. The vault tables are granted to
--      `authenticated` only -- never to anon (spec 4.2: the vault tables
--      are never exposed to anon PostgREST reads). A citizen's Naya does
--      NOT read these tables directly: she acts through the gate
--      functions (below) and the vault-write endpoint (spec step 7.4,
--      a later slice), never through a surface table read (spec 0).
--   4. Gate functions public.may_read / public.may_share (spec 4.1):
--      default deny, checked per call. may_read: the citizen themself,
--      or their own Naya presenting that citizen's non-revoked key
--      (only the key's sha256 is stored). may_share: only the citizen
--      themself, and only an item they have made PUBLIC -- an item
--      leaves a vault only as a Smart Note the citizen chose to publish
--      (SHARE BY SMART NOTE ONLY); a Naya key never confers share, and
--      no key can raise visibility (no grant below allows it either).
--   5. Kept-for-good structures (spec 3): NO DELETE grant to any
--      application role on any vault table (plus an explicit REVOKE so
--      the posture is testable, not implicit); vault_events is
--      append-only by grants AND by a guard trigger that refuses UPDATE
--      and DELETE for every caller; the saved-lock trigger refuses any
--      lifecycle transition away from ACTIVE for a saved item (spec
--      3.3); an AFTER DELETE trigger records every item deletion as a
--      DELETE_BY_DIRECTOR event, so even the Director's dashboard hand
--      (the only DELETE path, spec 3.1) leaves its ledger trace.
--   6. Grants per spec 3.1 exactly: SELECT/INSERT on the spec tables,
--      UPDATE on named mutable columns only (vault_items: organized,
--      visibility, saved, lifecycle_state; citizen_vaults: display_name;
--      outbox: consumed_at -- NAMED CHOICE 4). vault_events receives no
--      UPDATE grant at all.
--
-- NAMED CHOICES (where the spec was silent; each is recorded in the
-- build record and open to a spec errata, never silently revisited):
--   1. vault_access_keys is a fifth table. Spec 2 names four tables;
--      spec 4.1 mandates "a per-citizen, per-Naya, revocable key" --
--      a key must live somewhere, and a hash-only keys table is the
--      smallest store that satisfies it. It holds no item data, is
--      granted to no client role, and is read only by the gate
--      functions (SECURITY DEFINER). Rotation replaces key_hash;
--      revocation sets revoked_at. Raw keys are never stored.
--   2. vault_events.item_id carries NO foreign key. The ledger must be
--      able to record a deletion of the very item it references (the
--      DELETE_BY_DIRECTOR event is written after the item row is
--      gone); an FK would make the Director's deletion fail on its own
--      audit write. vault_id keeps its FK: a vault with events cannot
--      be deleted out from under its ledger.
--   3. vault_projection_outbox.item_id is ON DELETE CASCADE: outbox
--      rows are projection plumbing, and projections are disposable
--      (spec 3.5); a stale queue row must never block the Director's
--      deletion hand.
--   4. The outbox receives UPDATE (consumed_at) for `authenticated`:
--      spec 3.1's named-column list predates the outbox's consumption
--      mark; hop 4 (spec 5) cannot work without it. No other outbox
--      column is updatable by any application role.
--   5. citizen_vaults.item_count / last_write_at are maintained by an
--      AFTER INSERT OR DELETE trigger on vault_items. Spec 2.1 calls
--      them denormalized and write-path-maintained, and grants no
--      UPDATE on them to any application role; the trigger is the
--      write path's mechanism, so the counters cannot drift from the
--      items they count and cannot be hand-edited.
--   6. Exactly one COLLECTIVE vault is enforced by a partial unique
--      index (spec 1: exactly one for Team Naya), not left to callers.
--   7. vault_items.body_ref must carry a content_hash key (CHECK
--      body_ref ? 'content_hash'): spec 2.2 makes the hash part of the
--      shape ("a mismatch is a defect, never a silent state"); the
--      CHECK makes a hashless body_ref unrepresentable.
--   8. The hub_smart_notes projection source columns (spec 4.2:
--      vault_item_id + content hash stamp, additive only) are NOT in
--      this file: hub_smart_notes has no CREATE in the migration chain
--      (live-only table), so its alteration rides the backfill script
--      (tools/vault_backfill_collective.py) as a conditional DO block,
--      the schema-packet pattern for live-only tables
--      (20261121183000). This file stays exactly spec 7.2's contents.
--
-- ROLLBACK: DROP TABLE public.vault_projection_outbox,
-- public.vault_events, public.vault_items, public.vault_access_keys,
-- public.citizen_vaults; DROP FUNCTION public.may_read(uuid, text,
-- text), public.may_share(uuid, text, text),
-- public.vault_session_alias(). (Trigger functions drop with their
-- tables' triggers; drop them explicitly if the tables are kept.)
-- Rollback is a design-time statement only: once applied and written
-- to, the vault is kept-for-good and rollback is the Director's call.

-- S1. The session alias: who is calling, in the vault's key namespace.
create or replace function public.vault_session_alias()
returns text
language plpgsql
stable
security definer
set search_path = ''
as $function$
declare
  v text;
begin
  begin
    v := coalesce(
      auth.jwt() -> 'app_metadata' ->> 'smart_alias',
      auth.jwt() -> 'user_metadata' ->> 'smart_alias'
    );
  exception when others then
    v := null;
  end;
  return v;
end;
$function$;

-- S2. citizen_vaults -- one row per vault (spec 2.1, the box).
create table public.citizen_vaults (
  vault_id uuid primary key default gen_random_uuid(),
  alias text not null,
  kind text not null
    constraint citizen_vaults_kind check (kind in ('PERSONAL', 'COLLECTIVE')),
  display_name text,
  state text not null default 'ACTIVE'
    constraint citizen_vaults_state check (state in ('ACTIVE', 'DORMANT')),
  schema_version int not null default 1,
  item_count int not null default 0,
  last_write_at timestamptz,
  created_at timestamptz not null default now(),
  constraint citizen_vaults_alias_kind_unique unique (alias, kind)
);

-- Exactly one COLLECTIVE vault exists (spec 1; NAMED CHOICE 6).
create unique index citizen_vaults_one_collective
  on public.citizen_vaults ((1))
  where kind = 'COLLECTIVE';

-- S3. vault_items -- one row per thing (spec 2.2, the MAP).
create table public.vault_items (
  item_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  alias text not null,
  ib_id text not null,
  kind text not null
    constraint vault_items_kind check (kind in (
      'smart_note', 'naya_note', 'walkthrough_answer', 'saved_message',
      'file', 'save', 'connection', 'calendar_note', 'page_copy')),
  title text,
  nutshell text,
  body_ref jsonb not null
    constraint vault_items_body_ref_hash check (body_ref ? 'content_hash'),
  visibility text not null default 'PRIVATE'
    constraint vault_items_visibility check (visibility in ('PRIVATE', 'CIRCLE', 'PUBLIC')),
  saved boolean not null default false,
  lifecycle_state text not null default 'ACTIVE'
    constraint vault_items_lifecycle check (lifecycle_state in ('ACTIVE', 'DISTILLED', 'RETIRED', 'SUPERSEDED')),
  source text not null,
  provenance jsonb not null default '{}'::jsonb,
  organized jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint vault_items_vault_ib_unique unique (vault_id, ib_id)
);

create index vault_items_alias_idx on public.vault_items (alias);
create index vault_items_vault_idx on public.vault_items (vault_id);
create index vault_items_public_idx on public.vault_items (vault_id)
  where visibility = 'PUBLIC';

-- S4. vault_events -- the append-only ledger (spec 2.3).
-- item_id is deliberately FK-free (NAMED CHOICE 2).
create table public.vault_events (
  event_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  item_id uuid,
  event_kind text not null
    constraint vault_events_kind check (event_kind in (
      'WRITE', 'SAVE', 'UNSAVE', 'VISIBILITY', 'ORGANIZE', 'LIFECYCLE',
      'PROJECTION', 'DELETE_BY_DIRECTOR')),
  actor_alias text,
  before_hash text,
  after_hash text,
  detail jsonb not null default '{}'::jsonb,
  at timestamptz not null default now()
);

create index vault_events_vault_at_idx on public.vault_events (vault_id, at);
create index vault_events_item_idx on public.vault_events (item_id)
  where item_id is not null;

-- S5. vault_projection_outbox -- the transactional outbox (spec 2.4).
create table public.vault_projection_outbox (
  event_id uuid primary key default gen_random_uuid(),
  item_id uuid not null references public.vault_items (item_id) on delete cascade,
  vault_id uuid not null references public.citizen_vaults (vault_id),
  enqueued_at timestamptz not null default now(),
  consumed_at timestamptz
);

create index vault_outbox_pending_idx on public.vault_projection_outbox (enqueued_at)
  where consumed_at is null;

-- S6. vault_access_keys -- the Naya plug (spec 4.1; NAMED CHOICE 1).
-- Hash-only: key_hash = sha256 hex of the raw key. No client role is
-- granted anything on this table; RLS is enabled with no policies, so
-- the only readers are the SECURITY DEFINER gate functions.
create table public.vault_access_keys (
  key_id uuid primary key default gen_random_uuid(),
  citizen_alias text not null,
  naya_alias text not null,
  key_hash text not null,
  created_at timestamptz not null default now(),
  revoked_at timestamptz,
  constraint vault_access_keys_pair_unique unique (citizen_alias, naya_alias)
);

-- S7. The gate (spec 4.1): default deny, checked on every call.
create or replace function public.may_read(
  p_item_id uuid,
  p_who text,
  p_naya_key text default null
)
returns boolean
language plpgsql
stable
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
  -- The citizen themself (for the COLLECTIVE vault: the team alias).
  if p_who = v_item.alias then
    return true;
  end if;
  -- The citizen's own Naya, presenting that citizen's live key.
  if p_naya_key is not null and exists (
    select 1
      from public.vault_access_keys k
     where k.citizen_alias = v_item.alias
       and k.naya_alias = p_who
       and k.revoked_at is null
       and k.key_hash = encode(extensions.digest(p_naya_key, 'sha256'), 'hex')
  ) then
    return true;
  end if;
  -- Everyone else: no path exists (spec 4.1).
  return false;
end;
$function$;

create or replace function public.may_share(
  p_item_id uuid,
  p_who text,
  p_naya_key text default null
)
returns boolean
language plpgsql
stable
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
  -- SHARE BY SMART NOTE ONLY: the citizen themself, and only an item
  -- they have made PUBLIC. A Naya key never confers share (spec 4.1:
  -- she cannot change visibility upward; only the citizen publishes).
  return p_who = v_item.alias and v_item.visibility = 'PUBLIC';
end;
$function$;

-- S8. Kept-for-good triggers (spec 3.2, 3.3) + write-path maintenance.

-- S8a. The saved lock (spec 3.3): a saved item never leaves ACTIVE by
-- transition. Distillation writes NEW essence items instead; originals
-- move only after an unsave, on the Director's go-ahead, as LIFECYCLE
-- events written by the write path.
create or replace function public.vault_guard_saved_lifecycle()
returns trigger
language plpgsql
set search_path = ''
as $function$
begin
  if old.saved
     and old.lifecycle_state = 'ACTIVE'
     and new.lifecycle_state is distinct from old.lifecycle_state then
    raise exception using
      errcode = '55000',
      message = 'VAULT_SAVED_LOCK: a saved item never leaves ACTIVE by transition (spec 0004 S3.3)';
  end if;
  return new;
end;
$function$;

drop trigger if exists trg_vault_items_saved_lock on public.vault_items;
create trigger trg_vault_items_saved_lock
  before update of lifecycle_state on public.vault_items
  for each row
  execute function public.vault_guard_saved_lifecycle();

-- S8b. The ledger is append-only for every caller (spec 3.2).
create or replace function public.vault_guard_events_append_only()
returns trigger
language plpgsql
set search_path = ''
as $function$
begin
  raise exception using
    errcode = '55000',
    message = 'VAULT_EVENTS_APPEND_ONLY: vault_events rows are never updated or deleted (spec 0004 S3.2)';
end;
$function$;

drop trigger if exists trg_vault_events_append_only on public.vault_events;
create trigger trg_vault_events_append_only
  before update or delete on public.vault_events
  for each row
  execute function public.vault_guard_events_append_only();

-- S8c. Every item deletion leaves its ledger trace (spec 2.3:
-- DELETE_BY_DIRECTOR is the only deletion-shaped event). The deleting
-- hand is the dashboard owner role (no application role holds DELETE,
-- S9); this trigger fires for that hand too.
create or replace function public.vault_record_item_delete()
returns trigger
language plpgsql
security definer
set search_path = ''
as $function$
begin
  insert into public.vault_events
    (vault_id, item_id, event_kind, actor_alias, before_hash, detail)
  values
    (old.vault_id, old.item_id, 'DELETE_BY_DIRECTOR',
     coalesce(public.vault_session_alias(), current_user),
     old.body_ref ->> 'content_hash',
     jsonb_build_object('ib_id', old.ib_id, 'kind', old.kind, 'title', old.title));
  return old;
end;
$function$;

drop trigger if exists trg_vault_items_delete_event on public.vault_items;
create trigger trg_vault_items_delete_event
  after delete on public.vault_items
  for each row
  execute function public.vault_record_item_delete();

-- S8d. Denormalized vault stats, maintained by the write path's own
-- mechanism (NAMED CHOICE 5); no application role can update them.
create or replace function public.vault_touch_vault_stats()
returns trigger
language plpgsql
security definer
set search_path = ''
as $function$
begin
  if tg_op = 'INSERT' then
    update public.citizen_vaults
       set item_count = item_count + 1, last_write_at = now()
     where vault_id = new.vault_id;
    return new;
  elsif tg_op = 'DELETE' then
    update public.citizen_vaults
       set item_count = greatest(item_count - 1, 0), last_write_at = now()
     where vault_id = old.vault_id;
    return old;
  end if;
  return null;
end;
$function$;

drop trigger if exists trg_vault_items_stats on public.vault_items;
create trigger trg_vault_items_stats
  after insert or delete on public.vault_items
  for each row
  execute function public.vault_touch_vault_stats();

-- S8e. updated_at is the write path's, never the caller's.
create or replace function public.vault_touch_item_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $function$
begin
  new.updated_at := now();
  return new;
end;
$function$;

drop trigger if exists trg_vault_items_updated_at on public.vault_items;
create trigger trg_vault_items_updated_at
  before update on public.vault_items
  for each row
  execute function public.vault_touch_item_updated_at();

-- S9. Row-level security: the spec 4.1 access shape, nothing wider.
alter table public.citizen_vaults enable row level security;
alter table public.vault_items enable row level security;
alter table public.vault_events enable row level security;
alter table public.vault_projection_outbox enable row level security;
alter table public.vault_access_keys enable row level security;

-- citizen_vaults: a citizen sees and births only their own PERSONAL
-- vault. The COLLECTIVE vault row is created by the backfill under the
-- Director's hand, never by a client insert.
create policy citizen_vaults_self_select on public.citizen_vaults
  for select to authenticated
  using (alias = public.vault_session_alias());

create policy citizen_vaults_self_insert on public.citizen_vaults
  for insert to authenticated
  with check (alias = public.vault_session_alias() and kind = 'PERSONAL');

create policy citizen_vaults_self_update on public.citizen_vaults
  for update to authenticated
  using (alias = public.vault_session_alias())
  with check (alias = public.vault_session_alias());

-- vault_items: own rows only. No DELETE policy exists for any role.
create policy vault_items_self_select on public.vault_items
  for select to authenticated
  using (alias = public.vault_session_alias());

create policy vault_items_self_insert on public.vault_items
  for insert to authenticated
  with check (alias = public.vault_session_alias());

create policy vault_items_self_update on public.vault_items
  for update to authenticated
  using (alias = public.vault_session_alias())
  with check (alias = public.vault_session_alias());

-- vault_events: own vault's ledger, readable and appendable (the write
-- path appends in the same transaction as the mutation, spec 5 hop 2).
-- No UPDATE or DELETE policy exists; the S8b trigger refuses both for
-- every caller regardless.
create policy vault_events_self_select on public.vault_events
  for select to authenticated
  using (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_events.vault_id
       and v.alias = public.vault_session_alias()));

create policy vault_events_self_insert on public.vault_events
  for insert to authenticated
  with check (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_events.vault_id
       and v.alias = public.vault_session_alias()));

-- vault_projection_outbox: own vault's queue rows; consumption marks
-- its own rows. No DELETE policy exists.
create policy vault_outbox_self_select on public.vault_projection_outbox
  for select to authenticated
  using (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_projection_outbox.vault_id
       and v.alias = public.vault_session_alias()));

create policy vault_outbox_self_insert on public.vault_projection_outbox
  for insert to authenticated
  with check (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_projection_outbox.vault_id
       and v.alias = public.vault_session_alias()));

create policy vault_outbox_self_update on public.vault_projection_outbox
  for update to authenticated
  using (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_projection_outbox.vault_id
       and v.alias = public.vault_session_alias()))
  with check (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_projection_outbox.vault_id
       and v.alias = public.vault_session_alias()));

-- vault_access_keys: RLS enabled above with NO policies -- no client
-- role can read, write, or even enumerate keys. The gate functions
-- (SECURITY DEFINER) are the only readers.

-- S10. Grants (spec 3.1): authenticated only, never anon; UPDATE on
-- named mutable columns only; DELETE granted to no application role.
grant select, insert on public.citizen_vaults to authenticated;
grant update (display_name) on public.citizen_vaults to authenticated;

grant select, insert on public.vault_items to authenticated;
grant update (organized, visibility, saved, lifecycle_state) on public.vault_items to authenticated;

grant select, insert on public.vault_events to authenticated;

grant select, insert on public.vault_projection_outbox to authenticated;
grant update (consumed_at) on public.vault_projection_outbox to authenticated;

grant execute on function public.vault_session_alias() to authenticated;
grant execute on function public.may_read(uuid, text, text) to authenticated;
grant execute on function public.may_share(uuid, text, text) to authenticated;

-- The no-DELETE posture, made explicit and testable (spec 3.1): the
-- only DELETE path is the dashboard owner role -- the Director's hand.
revoke delete on public.citizen_vaults from public, anon, authenticated;
revoke delete on public.vault_items from public, anon, authenticated;
revoke delete on public.vault_events from public, anon, authenticated;
revoke delete on public.vault_projection_outbox from public, anon, authenticated;
revoke all on public.vault_access_keys from public, anon, authenticated;
