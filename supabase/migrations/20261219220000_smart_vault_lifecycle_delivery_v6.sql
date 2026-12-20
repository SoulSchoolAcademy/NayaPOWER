-- ═══════════════════════════════════════════════════════════════════
-- SMART VAULT V6 — LIFECYCLE & DELIVERY
-- Migration name (when landed): 20261219220000_smart_vault_lifecycle_delivery_v6
-- Status: DRAFT, DESIGN ONLY — proven in the isolated battery
-- (isolated-run-report-v6.md) and NOT production-applied by this file.
--
-- Contents:
--   S1  G-02  the substance seam: vault_bodies + put/open/resolve
--   S2  G-05/G-06  amend (supersede-and-receipt) + extend
--   S3  G-11  vault_alerts, written by triggers on the ledgers
--   S4  G-12  the weekly summary + the host's delivery outbox
--   S5  G-13  Prove My Vault: vault_attestations
--   S6  G-15  the share act: vault_shares (publish/unpublish/recall)
--   S7  G-17  area policies + the request-time weave
--   S8  G-03/G-16 vault-side: deletion receipts + the ingestion road
--   S9  grants
--
-- Invariants preserved: keys authenticate, grants authorize; no
-- function mutates a grant's terms (change is supersede-and-receipt);
-- the gate writes every outcome to vault_reads; ledgers append-only;
-- service_role gains NO new direct table rights; no standing access.
-- ═══════════════════════════════════════════════════════════════════

-- ── S1. G-02: the substance seam ──────────────────────────────────
-- Vault-stored substance lives here, behind the definer wall. For
-- anything stored here, the body and its content_hash move in the
-- same write or not at all (V2's guarded assumption, closed for the
-- vault store).
create table public.vault_bodies (
  item_id uuid primary key references public.vault_items (item_id) on delete cascade,
  body text not null,
  content_hash text not null,
  updated_at timestamptz not null default now()
);

alter table public.vault_bodies enable row level security;
revoke all on public.vault_bodies from public, anon, authenticated;
revoke all on public.vault_bodies from service_role;

-- Who may write/read an item's substance directly: the owner for a
-- personal item; the contributor or a collective authority for a
-- collective item. (Grantees never use this — they use resolve.)
create or replace function public.vault_body_authority(p_item public.vault_items)
returns boolean
language plpgsql
stable
security definer
set search_path = ''
as $fn$
declare
  v_kind text;
  v_actor text := public.vault_session_alias();
begin
  if v_actor is null then
    return false;
  end if;
  select kind into v_kind from public.citizen_vaults where vault_id = p_item.vault_id;
  if v_kind = 'COLLECTIVE' then
    return public.vault_collective_is_authority(p_item.vault_id, v_actor)
        or (p_item.provenance ->> 'contributor') = v_actor;
  end if;
  return p_item.alias = v_actor;
end;
$fn$;

create or replace function public.vault_put_body(
  p_item_id uuid,
  p_body text
)
returns text
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_item public.vault_items;
  v_hash text;
begin
  if p_body is null then
    return null;
  end if;
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found or not public.vault_body_authority(v_item) then
    return null;
  end if;
  v_hash := encode(extensions.digest(p_body, 'sha256'), 'hex');
  insert into public.vault_bodies (item_id, body, content_hash, updated_at)
  values (p_item_id, p_body, v_hash, now())
  on conflict (item_id) do update
    set body = excluded.body, content_hash = excluded.content_hash, updated_at = now();
  -- The pin moves in the SAME write: body and hash can no longer
  -- drift apart for vault-stored substance.
  update public.vault_items
     set body_ref = coalesce(body_ref, '{}'::jsonb)
         || jsonb_build_object('store', 'vault', 'content_hash', v_hash)
   where item_id = p_item_id;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_item.vault_id, 'WRITE', public.vault_session_alias(), jsonb_build_object(
    'transition', 'BODY_WRITTEN', 'item_id', p_item_id, 'content_hash', v_hash));
  return v_hash;
end;
$fn$;

create or replace function public.vault_open_body(p_item_id uuid)
returns text
language plpgsql
stable
security definer
set search_path = ''
as $fn$
declare
  v_item public.vault_items;
begin
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found or not public.vault_body_authority(v_item) then
    return null;
  end if;
  if (v_item.body_ref ->> 'store') is distinct from 'vault' then
    return null;  -- foreign store: not this vault's substance to open
  end if;
  return (select body from public.vault_bodies where item_id = p_item_id);
end;
$fn$;

create or replace function public.vault_resolve_body(
  p_item_id uuid,
  p_who text,
  p_naya_key text,
  p_task_ref text
)
returns text
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_item public.vault_items;
begin
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found then
    return null;
  end if;
  if (v_item.body_ref ->> 'store') is distinct from 'vault' then
    return null;  -- foreign store: the vault receipts what IT serves;
                  -- a foreign store's reads are its owner's duty.
  end if;
  if not public.may_read_v2(p_item_id, p_who, p_naya_key, p_task_ref) then
    return null;  -- the gate has ledgered the outcome, as always
  end if;
  return (select body from public.vault_bodies where item_id = p_item_id);
end;
$fn$;

-- ── S2. G-05/G-06: amend + extend ─────────────────────────────────
-- No function mutates a grant's terms. An amendment closes the old
-- grant SUPERSEDED_BY_AMENDMENT and seats its successor, with events
-- on both sides naming each other.
create or replace function public.vault_amend_grant_items(
  p_grant_id uuid,
  p_item_ids uuid[]
)
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_old public.vault_grants;
  v_new_id uuid;
  v_actor text := public.vault_session_alias();
begin
  select * into v_old from public.vault_grants where grant_id = p_grant_id for update;
  if not found or v_old.status <> 'PENDING' then
    return null;  -- only a pending ask can be amended
  end if;
  if not public.vault_grant_session_authorized(v_old) then
    return null;
  end if;
  if p_item_ids is null or array_length(p_item_ids, 1) is null then
    return null;  -- narrowing to nothing is a decline, not an amendment
  end if;
  if (select count(*) from (select distinct unnest(p_item_ids)) d)
     <> array_length(p_item_ids, 1) then
    return null;  -- no duplicates
  end if;
  -- Narrowing only: every named item is already in the grant.
  if exists (
    select 1 from unnest(p_item_ids) x(id)
     where not exists (
       select 1 from public.vault_grant_items gi
        where gi.grant_id = p_grant_id and gi.item_id = x.id)
  ) then
    return null;  -- widening is a new ask, never an amendment
  end if;
  insert into public.vault_grants
    (vault_id, owner_alias, grantee_alias, purpose, task_ref, mode,
     max_reads_per_item, saved_message_ask_id, status)
  values
    (v_old.vault_id, v_old.owner_alias, v_old.grantee_alias, v_old.purpose,
     v_old.task_ref, v_old.mode, v_old.max_reads_per_item,
     v_old.saved_message_ask_id, 'PENDING')
  returning grant_id into v_new_id;
  insert into public.vault_grant_items (grant_id, item_id, item_version)
  select v_new_id, i.item_id, i.body_ref ->> 'content_hash'
    from public.vault_items i
   where i.item_id = any (p_item_ids);
  -- The V2 shape law reserves CLOSED for grants that were approved;
  -- a superseded PENDING grant lands REVOKED, with the reason
  -- carrying the precise meaning.
  update public.vault_grants
     set status = 'REVOKED', closed_at = now(), close_reason = 'SUPERSEDED_BY_AMENDMENT'
   where grant_id = p_grant_id and status = 'PENDING';
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_old.vault_id, 'GRANT', v_actor, jsonb_build_object(
    'transition', 'AMENDED_OUT', 'grant_id', p_grant_id, 'superseded_by', v_new_id)),
         (v_old.vault_id, 'GRANT', v_actor, jsonb_build_object(
    'transition', 'AMENDMENT_CREATED', 'grant_id', v_new_id, 'supersedes', p_grant_id));
  return v_new_id;
end;
$fn$;

create or replace function public.vault_amend_grant_mode(
  p_grant_id uuid,
  p_mode text
)
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_old public.vault_grants;
  v_new_id uuid;
  v_actor text := public.vault_session_alias();
begin
  if p_mode is distinct from 'ONCE' and p_mode is distinct from 'TASK' then
    return null;
  end if;
  select * into v_old from public.vault_grants where grant_id = p_grant_id for update;
  if not found or v_old.status <> 'PENDING' then
    return null;
  end if;
  if not public.vault_grant_session_authorized(v_old) then
    return null;
  end if;
  insert into public.vault_grants
    (vault_id, owner_alias, grantee_alias, purpose, task_ref, mode,
     max_reads_per_item, saved_message_ask_id, status)
  values
    (v_old.vault_id, v_old.owner_alias, v_old.grantee_alias, v_old.purpose,
     v_old.task_ref, p_mode,
     case when p_mode = 'ONCE' then 1 else null end,
     v_old.saved_message_ask_id, 'PENDING')
  returning grant_id into v_new_id;
  insert into public.vault_grant_items (grant_id, item_id, item_version)
  select v_new_id, gi.item_id, i.body_ref ->> 'content_hash'
    from public.vault_grant_items gi
    join public.vault_items i on i.item_id = gi.item_id
   where gi.grant_id = p_grant_id;
  -- The V2 shape law reserves CLOSED for grants that were approved;
  -- a superseded PENDING grant lands REVOKED, with the reason
  -- carrying the precise meaning.
  update public.vault_grants
     set status = 'REVOKED', closed_at = now(), close_reason = 'SUPERSEDED_BY_AMENDMENT'
   where grant_id = p_grant_id and status = 'PENDING';
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_old.vault_id, 'GRANT', v_actor, jsonb_build_object(
    'transition', 'AMENDED_OUT', 'grant_id', p_grant_id, 'superseded_by', v_new_id)),
         (v_old.vault_id, 'GRANT', v_actor, jsonb_build_object(
    'transition', 'AMENDMENT_CREATED', 'grant_id', v_new_id, 'supersedes', p_grant_id,
    'mode', p_mode));
  return v_new_id;
end;
$fn$;

create or replace function public.vault_extend_grant(
  p_grant_id uuid,
  p_additional_seconds int
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_grant public.vault_grants;
  v_cap int;
  v_new_exp timestamptz;
begin
  select * into v_grant from public.vault_grants where grant_id = p_grant_id for update;
  if not found or v_grant.status <> 'ACTIVE' then
    return false;
  end if;
  if not public.vault_grant_session_authorized(v_grant) then
    return false;
  end if;
  if p_additional_seconds is null or p_additional_seconds < 1 then
    return false;
  end if;
  v_cap := case when v_grant.mode = 'ONCE' then 3600 else 86400 end;
  v_new_exp := v_grant.expires_at + make_interval(secs => p_additional_seconds);
  if v_new_exp > v_grant.approved_at + make_interval(secs => v_cap) then
    return false;  -- refused whole, never silently clamped
  end if;
  update public.vault_grants set expires_at = v_new_exp
   where grant_id = p_grant_id and status = 'ACTIVE';
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_grant.vault_id, 'GRANT', public.vault_session_alias(), jsonb_build_object(
    'transition', 'EXTENDED', 'grant_id', p_grant_id,
    'old_expires_at', v_grant.expires_at, 'new_expires_at', v_new_exp));
  return true;
end;
$fn$;

-- ── S3. G-11: alerts ──────────────────────────────────────────────
-- Written ONLY by triggers on the ledgers themselves: every denial,
-- every new ask, every grant transition becomes an alert by
-- construction — no call site can forget, and no caller can forge
-- one (client roles cannot write the ledger tables at all).
create table public.vault_alerts (
  alert_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  citizen_alias text not null,
  alert_kind text not null
    constraint vault_alerts_kind check (alert_kind in ('DENIED_ATTEMPT', 'NEW_ASK', 'GRANT_STATE')),
  item_id uuid,
  grant_id uuid,
  detail jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  seen_at timestamptz
);

alter table public.vault_alerts enable row level security;

create policy vault_alerts_self_select on public.vault_alerts
  for select to authenticated
  using (citizen_alias = public.vault_session_alias());

revoke all on public.vault_alerts from public, anon, authenticated;
revoke all on public.vault_alerts from service_role;
grant select on public.vault_alerts to authenticated;

-- The consent authority of a vault: the citizen for a personal
-- vault; the steward and every ACTIVE admin for a collective.
create or replace function public.vault_alert_authorities(p_vault_id uuid)
returns setof text
language sql
stable
security definer
set search_path = ''
as $fn$
  select v.alias from public.citizen_vaults v
   where v.vault_id = p_vault_id and v.kind = 'PERSONAL'
  union
  select m.member_alias from public.vault_collective_members m
   where m.vault_id = p_vault_id and m.state = 'ACTIVE' and m.role in ('STEWARD', 'ADMIN');
$fn$;

create or replace function public.vault_alert_on_denial()
returns trigger
language plpgsql
security definer
set search_path = ''
as $fn$
declare
  v_who text;
begin
  if new.decision <> 'DENIED' then
    return new;
  end if;
  for v_who in select public.vault_alert_authorities(new.vault_id) loop
    insert into public.vault_alerts (vault_id, citizen_alias, alert_kind, item_id, grant_id, detail)
    values (new.vault_id, v_who, 'DENIED_ATTEMPT', new.item_id, new.grant_id, jsonb_build_object(
      'task_ref', new.task_ref, 'deny_reason', new.deny_reason, 'actor_alias', new.actor_alias));
  end loop;
  return new;
end;
$fn$;

drop trigger if exists trg_vault_reads_alert on public.vault_reads;
create trigger trg_vault_reads_alert
  after insert on public.vault_reads
  for each row
  execute function public.vault_alert_on_denial();

create or replace function public.vault_alert_on_grant()
returns trigger
language plpgsql
security definer
set search_path = ''
as $fn$
declare
  v_who text;
begin
  if tg_op = 'INSERT' then
    for v_who in select public.vault_alert_authorities(new.vault_id) loop
      insert into public.vault_alerts (vault_id, citizen_alias, alert_kind, grant_id, detail)
      values (new.vault_id, v_who, 'NEW_ASK', new.grant_id, jsonb_build_object(
        'task_ref', new.task_ref, 'grantee_alias', new.grantee_alias, 'mode', new.mode));
    end loop;
    return new;
  end if;
  if old.status is distinct from new.status then
    for v_who in select public.vault_alert_authorities(new.vault_id) loop
      insert into public.vault_alerts (vault_id, citizen_alias, alert_kind, grant_id, detail)
      values (new.vault_id, v_who, 'GRANT_STATE', new.grant_id, jsonb_build_object(
        'task_ref', new.task_ref, 'from_status', old.status, 'to_status', new.status));
    end loop;
  end if;
  return new;
end;
$fn$;

drop trigger if exists trg_vault_grants_alert_insert on public.vault_grants;
create trigger trg_vault_grants_alert_insert
  after insert on public.vault_grants
  for each row
  execute function public.vault_alert_on_grant();

drop trigger if exists trg_vault_grants_alert_update on public.vault_grants;
create trigger trg_vault_grants_alert_update
  after update of status on public.vault_grants
  for each row
  execute function public.vault_alert_on_grant();

create or replace function public.vault_mark_alert_seen(p_alert_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
begin
  update public.vault_alerts
     set seen_at = now()
   where alert_id = p_alert_id
     and citizen_alias = public.vault_session_alias()
     and seen_at is null;
  return found;
end;
$fn$;

-- ── S4. G-12: the weekly summary ──────────────────────────────────
create or replace function public.vault_weekly_summary_for(p_vault_id uuid)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $fn$
declare
  v_since timestamptz := now() - interval '7 days';
  v_denials jsonb;
begin
  select coalesce(jsonb_object_agg(deny_reason, n), '{}'::jsonb) into v_denials
    from (select deny_reason, count(*) as n from public.vault_reads
           where vault_id = p_vault_id and decision = 'DENIED' and at >= v_since
           group by deny_reason) s;
  return jsonb_build_object(
    'vault_id', p_vault_id,
    'window_days', 7,
    'window_since', v_since,
    'reads_allowed', (select count(*) from public.vault_reads
                       where vault_id = p_vault_id and decision = 'ALLOWED' and at >= v_since),
    'reads_denied', (select count(*) from public.vault_reads
                      where vault_id = p_vault_id and decision = 'DENIED' and at >= v_since),
    'denials_by_reason', v_denials,
    'asks_received', (select count(*) from public.vault_grants
                       where vault_id = p_vault_id and created_at >= v_since),
    'grants_active_now', (select count(*) from public.vault_grants
                           where vault_id = p_vault_id and status = 'ACTIVE'),
    'items_added', (select count(*) from public.vault_items
                     where vault_id = p_vault_id and created_at >= v_since),
    'key_events', (select count(*) from public.vault_events
                    where vault_id = p_vault_id and event_kind = 'KEY' and at >= v_since),
    'grant_events', (select count(*) from public.vault_events
                      where vault_id = p_vault_id and event_kind = 'GRANT' and at >= v_since));
end;
$fn$;

create or replace function public.vault_weekly_summary()
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $fn$
declare
  v_vault_id uuid;
begin
  select vault_id into v_vault_id from public.citizen_vaults
   where alias = public.vault_session_alias() and kind = 'PERSONAL';
  if v_vault_id is null then
    return null;
  end if;
  return public.vault_weekly_summary_for(v_vault_id);
end;
$fn$;

-- The host's delivery outbox: enqueue is the service path's act; the
-- host drains rows and stamps delivered_at through its owner path.
create table public.vault_summary_deliveries (
  delivery_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  summary jsonb not null,
  created_at timestamptz not null default now(),
  delivered_at timestamptz
);

alter table public.vault_summary_deliveries enable row level security;
revoke all on public.vault_summary_deliveries from public, anon, authenticated;
revoke all on public.vault_summary_deliveries from service_role;

create or replace function public.vault_enqueue_weekly_summaries()
returns int
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_claim_role text;
  v_vault record;
  v_n int := 0;
begin
  if public.vault_session_alias() is not null then
    return 0;  -- the service path only (V4/V5 claim pattern)
  end if;
  begin
    v_claim_role := auth.jwt() ->> 'role';
  exception when others then
    v_claim_role := null;
  end;
  if coalesce(v_claim_role, '') <> 'service_role' then
    return 0;
  end if;
  for v_vault in
    select distinct v.vault_id
      from public.citizen_vaults v
     where exists (select 1 from public.vault_reads r
                    where r.vault_id = v.vault_id and r.at >= now() - interval '7 days')
        or exists (select 1 from public.vault_events e
                    where e.vault_id = v.vault_id and e.at >= now() - interval '7 days')
  loop
    insert into public.vault_summary_deliveries (vault_id, summary)
    values (v_vault.vault_id, public.vault_weekly_summary_for(v_vault.vault_id));
    v_n := v_n + 1;
  end loop;
  return v_n;
end;
$fn$;

-- Scheduling: register the weekly job ONLY where pg_cron exists;
-- where it doesn't (including the battery room), this is a named
-- no-op and the enqueue function above is the deliverable.
do $$
begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    begin
      perform cron.schedule('vault-weekly-summary', '15 3 * * 1',
        'select public.vault_enqueue_weekly_summaries()');
    exception when others then
      raise notice 'vault weekly summary cron registration skipped: %', sqlerrm;
    end;
  end if;
end $$;

-- ── S5. G-13: Prove My Vault ──────────────────────────────────────
-- The attestation lives in its OWN append-only ledger. It never
-- writes to vault_reads: a proof that inscribed itself into the
-- evidence it checks would prove nothing.
create table public.vault_attestations (
  attestation_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  citizen_alias text not null,
  checks jsonb not null,
  verdict text not null
    constraint vault_attestations_verdict check (verdict in ('PASS', 'ISSUES_FOUND')),
  created_at timestamptz not null default now()
);

alter table public.vault_attestations enable row level security;

create policy vault_attestations_self_select on public.vault_attestations
  for select to authenticated
  using (citizen_alias = public.vault_session_alias());

revoke all on public.vault_attestations from public, anon, authenticated;
revoke all on public.vault_attestations from service_role;
grant select on public.vault_attestations to authenticated;

create or replace function public.vault_guard_append_only_v6()
returns trigger
language plpgsql
set search_path = ''
as $fn$
begin
  raise exception using
    errcode = '55000',
    message = 'VAULT_LEDGER_APPEND_ONLY: this ledger is evidence; rows are never updated or deleted (Smart Vault V6)';
end;
$fn$;

drop trigger if exists trg_vault_attestations_append_only on public.vault_attestations;
create trigger trg_vault_attestations_append_only
  before update or delete on public.vault_attestations
  for each row
  execute function public.vault_guard_append_only_v6();

create or replace function public.vault_prove_my_vault()
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_actor text := public.vault_session_alias();
  v_vault_id uuid;
  v_missing_pins int;
  v_body_drift int;
  v_cross_vault int;
  v_sealed_grants int;
  v_foreign int;
  v_checks jsonb;
  v_verdict text;
  v_id uuid;
begin
  select vault_id into v_vault_id from public.citizen_vaults
   where alias = v_actor and kind = 'PERSONAL';
  if v_vault_id is null then
    return null;
  end if;
  select count(*) into v_missing_pins from public.vault_items
   where vault_id = v_vault_id and (body_ref ->> 'content_hash') is null;
  select count(*) into v_body_drift
    from public.vault_bodies b
    join public.vault_items i on i.item_id = b.item_id
   where i.vault_id = v_vault_id
     and b.content_hash is distinct from (i.body_ref ->> 'content_hash');
  select count(*) into v_cross_vault
    from public.vault_grant_items gi
    join public.vault_grants g on g.grant_id = gi.grant_id
    join public.vault_items i on i.item_id = gi.item_id
   where g.vault_id = v_vault_id and i.vault_id <> g.vault_id;
  select count(*) into v_sealed_grants
    from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
    join public.vault_items i on i.item_id = gi.item_id
   where g.vault_id = v_vault_id and g.status = 'ACTIVE'
     and public.vault_kind_is_sealed(i.kind);
  select count(*) into v_foreign from public.vault_items
   where vault_id = v_vault_id and (body_ref ->> 'store') is distinct from 'vault';
  v_checks := jsonb_build_array(
    jsonb_build_object('check', 'every_item_carries_a_content_hash',
      'result', case when v_missing_pins = 0 then 'PASS' else 'FAIL' end,
      'detail', v_missing_pins),
    jsonb_build_object('check', 'vault_stored_bodies_match_their_pins',
      'result', case when v_body_drift = 0 then 'PASS' else 'FAIL' end,
      'detail', v_body_drift),
    jsonb_build_object('check', 'no_grant_seats_another_vaults_item',
      'result', case when v_cross_vault = 0 then 'PASS' else 'FAIL' end,
      'detail', v_cross_vault),
    jsonb_build_object('check', 'no_active_grant_names_a_sealed_kind',
      'result', case when v_sealed_grants = 0 then 'PASS' else 'FAIL' end,
      'detail', v_sealed_grants),
    jsonb_build_object('check', 'foreign_store_substance',
      'result', 'UNPROVEN',
      'detail', v_foreign,
      'note', 'substance held outside the vault store is its owner''s duty to prove'),
    jsonb_build_object('check', 'backup_and_log_isolation',
      'result', 'UNPROVEN',
      'detail', 'invisible from inside the database; the attestation says so rather than passing it'));
  v_verdict := case when v_missing_pins = 0 and v_body_drift = 0
                     and v_cross_vault = 0 and v_sealed_grants = 0
                    then 'PASS' else 'ISSUES_FOUND' end;
  insert into public.vault_attestations (vault_id, citizen_alias, checks, verdict)
  values (v_vault_id, v_actor, v_checks, v_verdict)
  returning attestation_id into v_id;
  return v_id;
end;
$fn$;

-- ── S6. G-15: the share act ───────────────────────────────────────
create table public.vault_shares (
  share_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  item_id uuid not null references public.vault_items (item_id),
  actor_alias text not null,
  action text not null
    constraint vault_shares_action check (action in ('PUBLISH', 'UNPUBLISH', 'RECALL')),
  detail jsonb not null default '{}'::jsonb,
  at timestamptz not null default now()
);

alter table public.vault_shares enable row level security;

create policy vault_shares_self_select on public.vault_shares
  for select to authenticated
  using (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_shares.vault_id
       and v.kind = 'PERSONAL'
       and v.alias = public.vault_session_alias())
         or public.vault_collective_role(vault_id, public.vault_session_alias()) is not null);

revoke all on public.vault_shares from public, anon, authenticated;
revoke all on public.vault_shares from service_role;
grant select on public.vault_shares to authenticated;

drop trigger if exists trg_vault_shares_append_only on public.vault_shares;
create trigger trg_vault_shares_append_only
  before update or delete on public.vault_shares
  for each row
  execute function public.vault_guard_append_only_v6();

-- The share authority: may_share's rule, session-bound (an act is
-- done by someone, in their session — never by a claimed alias).
create or replace function public.vault_share_authority(p_item public.vault_items)
returns boolean
language plpgsql
stable
security definer
set search_path = ''
as $fn$
declare
  v_kind text;
  v_actor text := public.vault_session_alias();
begin
  if v_actor is null then
    return false;
  end if;
  select kind into v_kind from public.citizen_vaults where vault_id = p_item.vault_id;
  if v_kind = 'COLLECTIVE' then
    return public.vault_collective_role(p_item.vault_id, v_actor) is not null;
  end if;
  return p_item.alias = v_actor;
end;
$fn$;

create or replace function public.vault_publish_share(p_item_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_item public.vault_items;
begin
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found or not public.vault_share_authority(v_item) then
    return false;
  end if;
  if v_item.visibility <> 'PUBLIC' then
    return false;  -- publishing (visibility) is the citizen's separate
                   -- act; this is the SHARE act over a PUBLIC item.
  end if;
  if exists (select 1 from public.vault_projection_outbox
              where item_id = p_item_id and consumed_at is null) then
    return false;  -- already shared and still travelling
  end if;
  insert into public.vault_projection_outbox (item_id, vault_id)
  values (p_item_id, v_item.vault_id);
  insert into public.vault_shares (vault_id, item_id, actor_alias, action, detail)
  values (v_item.vault_id, p_item_id, public.vault_session_alias(), 'PUBLISH',
          jsonb_build_object('enqueued_projection', true));
  return true;
end;
$fn$;

create or replace function public.vault_unpublish_share(p_item_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_item public.vault_items;
  v_removed int;
  v_travelled int;
begin
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found or not public.vault_share_authority(v_item) then
    return false;
  end if;
  select count(*) into v_travelled from public.vault_projection_outbox
   where item_id = p_item_id and consumed_at is not null;
  delete from public.vault_projection_outbox
   where item_id = p_item_id and consumed_at is null;
  get diagnostics v_removed = row_count;
  if v_removed = 0 and v_travelled = 0 then
    return false;  -- nothing was shared
  end if;
  insert into public.vault_shares (vault_id, item_id, actor_alias, action, detail)
  values (v_item.vault_id, p_item_id, public.vault_session_alias(), 'UNPUBLISH',
          jsonb_build_object('removed_unconsumed', v_removed,
                             'already_travelled', v_travelled));
  return true;
end;
$fn$;

create or replace function public.vault_recall_share(p_item_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_item public.vault_items;
  v_removed int;
  v_travelled int;
begin
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found or not public.vault_share_authority(v_item) then
    return false;
  end if;
  select count(*) into v_travelled from public.vault_projection_outbox
   where item_id = p_item_id and consumed_at is not null;
  delete from public.vault_projection_outbox
   where item_id = p_item_id and consumed_at is null;
  get diagnostics v_removed = row_count;
  if v_removed = 0 and v_travelled = 0 and v_item.visibility <> 'PUBLIC' then
    return false;  -- nothing to recall
  end if;
  update public.vault_items set visibility = 'PRIVATE' where item_id = p_item_id;
  insert into public.vault_shares (vault_id, item_id, actor_alias, action, detail)
  values (v_item.vault_id, p_item_id, public.vault_session_alias(), 'RECALL',
          jsonb_build_object('removed_unconsumed', v_removed,
                             'already_travelled', v_travelled,
                             'note', 'projections that already travelled cannot be recalled; this receipt counts them'));
  return true;
end;
$fn$;

-- ── S7. G-17: area policies ───────────────────────────────────────
create table public.vault_area_policies (
  vault_id uuid not null references public.citizen_vaults (vault_id),
  area text not null default '',
  policy text not null
    constraint vault_area_policies_policy check (policy in ('OPEN', 'NO_GRANTS')),
  updated_at timestamptz not null default now(),
  primary key (vault_id, area)
);

alter table public.vault_area_policies enable row level security;

create policy vault_area_policies_self_select on public.vault_area_policies
  for select to authenticated
  using (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_area_policies.vault_id
       and v.kind = 'PERSONAL'
       and v.alias = public.vault_session_alias())
         or public.vault_collective_is_authority(vault_id, public.vault_session_alias()));

revoke all on public.vault_area_policies from public, anon, authenticated;
revoke all on public.vault_area_policies from service_role;
grant select on public.vault_area_policies to authenticated;

create or replace function public.vault_set_area_policy(
  p_vault_id uuid,
  p_area text,
  p_policy text
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_kind text;
  v_actor text := public.vault_session_alias();
begin
  if p_policy is distinct from 'OPEN' and p_policy is distinct from 'NO_GRANTS' then
    return false;
  end if;
  select kind into v_kind from public.citizen_vaults where vault_id = p_vault_id;
  if v_kind = 'PERSONAL' then
    if not exists (select 1 from public.citizen_vaults
                    where vault_id = p_vault_id and alias = v_actor) then
      return false;
    end if;
  elsif v_kind = 'COLLECTIVE' then
    if not public.vault_collective_is_authority(p_vault_id, v_actor) then
      return false;
    end if;
  else
    return false;
  end if;
  insert into public.vault_area_policies (vault_id, area, policy, updated_at)
  values (p_vault_id, coalesce(p_area, ''), p_policy, now())
  on conflict (vault_id, area)
  do update set policy = excluded.policy, updated_at = now();
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (p_vault_id, 'ORGANIZE', v_actor, jsonb_build_object(
    'transition', 'AREA_POLICY_SET', 'area', coalesce(p_area, ''), 'policy', p_policy));
  return true;
end;
$fn$;

-- The request-time weave (V5 body, carried): an ask naming any item
-- in a NO_GRANTS area refuses; for a collective the refusal is
-- receipted like every collective refusal.

create or replace function public.vault_request_read(
  p_item_ids uuid[],
  p_who text,
  p_naya_key text,
  p_task_ref text,
  p_purpose text,
  p_mode text default 'TASK',
  p_saved_message_ask_id uuid default null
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
  v_saved_item uuid;
  v_ask public.vault_saved_message_asks;
  v_refuse_reason text;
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
    if v_item.kind = 'saved_message' then
      if v_saved_item is not null then
        return null;  -- A citizen ask names exactly one message (V4 G-04).
      end if;
      v_saved_item := v_id;
    end if;
  end loop;

  -- Area policies (V6 G-17): the citizen's standing instruction for
  -- an area binds every future ask. Live grants are never rewritten
  -- by a policy change (revoke is the remedy, and it already exists).
  if exists (
    select 1 from public.vault_items i
    join public.vault_area_policies p
      on p.vault_id = i.vault_id
     and p.area = coalesce(i.organized ->> 'area', '')
     and p.policy = 'NO_GRANTS'
     where i.item_id = any (p_item_ids)
  ) then
    if exists (select 1 from public.citizen_vaults v
                where v.vault_id = v_vault_id and v.kind = 'COLLECTIVE') then
      insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
      values (v_vault_id, 'GRANT', p_who, jsonb_build_object(
        'transition', 'COLLECTIVE_ASK_REFUSED', 'reason', 'AREA_POLICY',
        'task_ref', p_task_ref, 'items', to_jsonb(p_item_ids)));
    end if;
    return null;
  end if;

  -- Grants bind PERSONAL vaults only (NAMED CHOICE 8): who may say
  -- yes for a COLLECTIVE vault is the Director's open question, and
  -- until he rules, no ask can be seated over a collective item.
  select kind into v_vault_kind
    from public.citizen_vaults where vault_id = v_vault_id;
  if v_vault_kind is distinct from 'PERSONAL' and v_vault_kind is distinct from 'COLLECTIVE' then
    return null;
  end if;

  -- The collective branch (V5, G-14): same rules as personal — these
  -- items, this job, expires on the clock — under the steward's
  -- authority, over GROUP content only. Anything that doesn't fit
  -- fails closed AND is receipted on the collective's own ledger,
  -- where every member can see it (Shawn's rule, 2026-12-19).
  if v_vault_kind = 'COLLECTIVE' then
    if public.vault_collective_steward(v_vault_id) is null then
      v_refuse_reason := 'UNREGISTERED';
    elsif exists (
      select 1 from public.vault_items i
       where i.item_id = any (p_item_ids)
         and coalesce(i.provenance ->> 'origin', '') <> 'GROUP'
    ) then
      select case when exists (
        select 1 from public.vault_items i
         where i.item_id = any (p_item_ids)
           and i.provenance ->> 'origin' = 'MEMBER'
      ) then 'MEMBER_ORIGIN' else 'UNSTAMPED_ORIGIN' end
        into v_refuse_reason;
    end if;
    if v_refuse_reason is not null then
      insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
      values (v_vault_id, 'GRANT', p_who, jsonb_build_object(
        'transition', 'COLLECTIVE_ASK_REFUSED', 'reason', v_refuse_reason,
        'task_ref', p_task_ref, 'items', to_jsonb(p_item_ids)));
      return null;
    end if;
  end if;

  -- The origin lock (V4 G-04, invariant I-23): a saved message may
  -- enter an ask only through the citizen's own recorded ask. The ask
  -- row is locked here so its consumption below is serialized against
  -- any competing filing; a consumed, cancelled, foreign, or
  -- wrong-item ask refuses the whole request, as every refusal in
  -- this function does. An ask id presented for a request that names
  -- no saved message also refuses: an origin token that explains
  -- nothing is rejected, never ignored.
  if v_saved_item is not null then
    if array_length(p_item_ids, 1) <> 1 or p_saved_message_ask_id is null then
      return null;
    end if;
    select * into v_ask from public.vault_saved_message_asks
     where ask_id = p_saved_message_ask_id for update;
    if not found or v_ask.state <> 'OPEN'
       or v_ask.item_id <> v_saved_item
       or v_ask.owner_alias <> v_owner
       or v_ask.grantee_alias <> p_who then
      return null;
    end if;
  elsif p_saved_message_ask_id is not null then
    return null;
  end if;

  -- The grantee is never the owner (owner reads need no grant), and
  -- the key must be a live key FOR THIS CITIZEN — identity proof.
  if p_who = v_owner then
    return null;
  end if;
  if not exists (
    select 1 from public.vault_access_keys k
     where (k.citizen_alias = v_owner
            or (v_vault_kind = 'COLLECTIVE'
                and public.vault_collective_is_authority(v_vault_id, k.citizen_alias)))
       and k.naya_alias = p_who
       and k.revoked_at is null
       and k.key_hash = encode(extensions.digest(p_naya_key, 'sha256'), 'hex')
  ) then
    return null;
  end if;

  -- A new grant for every ask — no reuse, no merging (A-9).
  insert into public.vault_grants
    (vault_id, owner_alias, grantee_alias, purpose, task_ref, mode, max_reads_per_item,
     saved_message_ask_id)
  values
    (v_vault_id, v_owner, p_who, p_purpose, p_task_ref, p_mode,
     case when p_mode = 'ONCE' then 1 else null end,
     p_saved_message_ask_id)
  returning grant_id into v_grant_id;

  -- Consume the citizen's ask in this same transaction, BEFORE the
  -- grant items are seated: the G-04 seating trigger verifies the
  -- consumption record. If this update misses, the whole request
  -- aborts -- no grant, no consumption, nothing half-born.
  if v_saved_item is not null then
    update public.vault_saved_message_asks
       set state = 'CONSUMED', consumed_at = now(),
           consumed_grant_id = v_grant_id
     where ask_id = p_saved_message_ask_id and state = 'OPEN';
    if not found then
      raise exception using
        errcode = '55000',
        message = 'VAULT_SAVED_MESSAGE_ORIGIN: citizen ask consumption failed (Smart Vault V4 G-04)';
    end if;
  end if;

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
    'saved_message_ask_id', p_saved_message_ask_id,
    'items', to_jsonb(p_item_ids)));

  return v_grant_id;
end;
$function$;

-- ── S8. G-03 / G-16, the vault-side halves ────────────────────────
-- Deletion receipts: the mail layer records deletions through ONE
-- narrow service-path writer. It can record a deletion; it cannot
-- cause one, and it cannot write anything else.
create table public.vault_deletion_receipts (
  receipt_id uuid primary key default gen_random_uuid(),
  vault_id uuid references public.citizen_vaults (vault_id),
  area text not null,
  subject_ref text,
  deleted_count int not null default 0,
  detail jsonb not null default '{}'::jsonb,
  recorded_by text not null default 'service_path',
  at timestamptz not null default now()
);

alter table public.vault_deletion_receipts enable row level security;

create policy vault_deletion_receipts_self_select on public.vault_deletion_receipts
  for select to authenticated
  using (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_deletion_receipts.vault_id
       and v.alias = public.vault_session_alias()));

revoke all on public.vault_deletion_receipts from public, anon, authenticated;
revoke all on public.vault_deletion_receipts from service_role;
grant select on public.vault_deletion_receipts to authenticated;

drop trigger if exists trg_vault_deletion_receipts_append_only on public.vault_deletion_receipts;
create trigger trg_vault_deletion_receipts_append_only
  before update or delete on public.vault_deletion_receipts
  for each row
  execute function public.vault_guard_append_only_v6();

create or replace function public.vault_record_deletion_receipt(
  p_vault_id uuid,
  p_area text,
  p_subject_ref text,
  p_deleted_count int,
  p_detail jsonb default '{}'::jsonb
)
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_claim_role text;
  v_id uuid;
begin
  if p_area is null or btrim(p_area) = '' then
    return null;
  end if;
  if public.vault_session_alias() is not null then
    return null;  -- the service path only (V4/V5 claim pattern)
  end if;
  begin
    v_claim_role := auth.jwt() ->> 'role';
  exception when others then
    v_claim_role := null;
  end;
  if coalesce(v_claim_role, '') <> 'service_role' then
    return null;
  end if;
  insert into public.vault_deletion_receipts
    (vault_id, area, subject_ref, deleted_count, detail)
  values
    (p_vault_id, p_area, p_subject_ref, coalesce(p_deleted_count, 0), coalesce(p_detail, '{}'::jsonb))
  returning receipt_id into v_id;
  return v_id;
end;
$fn$;

create or replace function public.vault_deletion_summary()
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $fn$
declare
  v_vault_id uuid;
begin
  select vault_id into v_vault_id from public.citizen_vaults
   where alias = public.vault_session_alias() and kind = 'PERSONAL';
  if v_vault_id is null then
    return null;
  end if;
  return jsonb_build_object(
    'vault_id', v_vault_id,
    'receipts', (select count(*) from public.vault_deletion_receipts where vault_id = v_vault_id),
    'deleted_total', (select coalesce(sum(deleted_count), 0) from public.vault_deletion_receipts
                       where vault_id = v_vault_id),
    'last_recorded_at', (select max(at) from public.vault_deletion_receipts where vault_id = v_vault_id),
    'by_area', (select coalesce(jsonb_object_agg(area, n), '{}'::jsonb)
                  from (select area, count(*) as n from public.vault_deletion_receipts
                         where vault_id = v_vault_id group by area) s));
end;
$fn$;

-- The ingestion road (G-16 vault-side): the single save path into a
-- citizen's personal vault, idempotent per (vault, ib_id), with the
-- coverage registry naming which sources actually save through it.
create table public.vault_ingestion_sources (
  source text primary key,
  first_seen_at timestamptz not null default now(),
  last_seen_at timestamptz not null default now(),
  item_count int not null default 0
);

alter table public.vault_ingestion_sources enable row level security;
revoke all on public.vault_ingestion_sources from public, anon, authenticated;
revoke all on public.vault_ingestion_sources from service_role;

create or replace function public.vault_ingest_item(
  p_source text,
  p_ib_id text,
  p_kind text,
  p_title text,
  p_body_ref jsonb,
  p_nutshell text default null,
  p_visibility text default 'PRIVATE'
)
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_actor text := public.vault_session_alias();
  v_vault_id uuid;
  v_id uuid;
begin
  if v_actor is null or p_source is null or btrim(p_source) = ''
     or p_ib_id is null or btrim(p_ib_id) = '' then
    return null;
  end if;
  if p_kind not in ('smart_note', 'naya_note', 'walkthrough_answer', 'saved_message',
                    'file', 'save', 'connection', 'calendar_note', 'page_copy') then
    return null;  -- the 9-kind vocabulary stands (program verdict G-16)
  end if;
  if p_body_ref is null or (p_body_ref ->> 'content_hash') is null then
    return null;  -- the version pin must exist from birth (V2 law)
  end if;
  select vault_id into v_vault_id from public.citizen_vaults
   where alias = v_actor and kind = 'PERSONAL';
  if v_vault_id is null then
    return null;
  end if;
  insert into public.vault_items
    (vault_id, alias, ib_id, kind, title, nutshell, body_ref, visibility, source, provenance)
  values
    (v_vault_id, v_actor, p_ib_id, p_kind, p_title, p_nutshell, p_body_ref,
     coalesce(p_visibility, 'PRIVATE'), p_source,
     jsonb_build_object('ingested_via', 'vault_ingest_item', 'source', p_source))
  on conflict (vault_id, ib_id) do nothing
  returning item_id into v_id;
  if v_id is null then
    -- Idempotent retry: the save already happened; return the item.
    select item_id into v_id from public.vault_items
     where vault_id = v_vault_id and ib_id = p_ib_id;
    return v_id;
  end if;
  insert into public.vault_ingestion_sources (source, item_count)
  values (p_source, 1)
  on conflict (source) do update
    set last_seen_at = now(), item_count = public.vault_ingestion_sources.item_count + 1;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_vault_id, 'WRITE', v_actor, jsonb_build_object(
    'transition', 'INGESTED', 'item_id', v_id, 'source', p_source, 'kind', p_kind));
  return v_id;
end;
$fn$;

-- ── S9. Grants ────────────────────────────────────────────────────
grant execute on function public.vault_put_body(uuid, text) to authenticated;
grant execute on function public.vault_open_body(uuid) to authenticated;
grant execute on function public.vault_resolve_body(uuid, text, text, text) to authenticated;
grant execute on function public.vault_amend_grant_items(uuid, uuid[]) to authenticated;
grant execute on function public.vault_amend_grant_mode(uuid, text) to authenticated;
grant execute on function public.vault_extend_grant(uuid, int) to authenticated;
grant execute on function public.vault_mark_alert_seen(uuid) to authenticated;
grant execute on function public.vault_weekly_summary() to authenticated;
grant execute on function public.vault_enqueue_weekly_summaries() to service_role;
grant execute on function public.vault_prove_my_vault() to authenticated;
grant execute on function public.vault_publish_share(uuid) to authenticated;
grant execute on function public.vault_unpublish_share(uuid) to authenticated;
grant execute on function public.vault_recall_share(uuid) to authenticated;
grant execute on function public.vault_set_area_policy(uuid, text, text) to authenticated;
grant execute on function public.vault_record_deletion_receipt(uuid, text, text, int, jsonb) to service_role;
grant execute on function public.vault_deletion_summary() to authenticated;
grant execute on function public.vault_ingest_item(text, text, text, text, jsonb, text, text) to authenticated;
