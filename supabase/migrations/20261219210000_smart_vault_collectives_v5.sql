-- ═══════════════════════════════════════════════════════════════════
-- SMART VAULT V5 — COLLECTIVES (G-14)
-- Migration name (when landed): 20261219210000_smart_vault_collectives_v5
-- Status: DRAFT, DESIGN ONLY — proven in the isolated battery
-- (isolated-run-report-v5.md) and NOT production-applied by this file.
--
-- Shawn's rule (2026-12-19) resolves spec S10.5: for content the
-- group created together, the group's steward — the owner, or an
-- admin the owner names — can grant, same rules as personal. Anything
-- a member contributed from their own vault still needs that member's
-- own yes — nobody else's yes opens it, ever. Every grant over group
-- content gets a receipt all members can see. Anything that doesn't
-- fit cleanly fails closed, refusal receipted.
--
-- Contents:
--   S1  the roster: vault_collective_members + stewardship functions
--   S2  origin: stamped at birth (GROUP / MEMBER), immutable
--   S3  one new deny reason (MEMBER_ORIGIN) + the seating trigger
--   S4  vault_request_read: the collective branch + refusal receipts
--   S5  lifecycle authority: steward/admin for collective grants
--   S6  may_read_v2: three weaves (owner, key, collective branch)
--   S7  may_read (legacy stub): collective items are never owner-true
--   S8  may_share: the collective branch
--   S9  visibility policies: member receipts; the team-alias road ends
--   S10 grants
--
-- Invariants preserved: keys authenticate, grants authorize; grants
-- bind exact items + version pins + task + capped expiry; the gate
-- writes every outcome to vault_reads; ledgers append-only; the
-- sealed machinery is exactly as V3 left it; service_role gains NO
-- new direct table rights; no standing access anywhere.
-- ═══════════════════════════════════════════════════════════════════

-- ── S1. The roster ────────────────────────────────────────────────
-- One steward, owner-named admins, members — all real citizens (each
-- owns a PERSONAL vault). The vault's own alias can never be enrolled:
-- that is what ends the shared-alias road.
create table public.vault_collective_members (
  vault_id uuid not null references public.citizen_vaults (vault_id),
  member_alias text not null,
  role text not null
    constraint vault_collective_members_role check (role in ('STEWARD', 'ADMIN', 'MEMBER')),
  state text not null default 'ACTIVE'
    constraint vault_collective_members_state check (state in ('ACTIVE', 'REMOVED')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  primary key (vault_id, member_alias)
);

-- At most one ACTIVE steward per collective.
create unique index vault_collective_one_steward
  on public.vault_collective_members (vault_id)
  where role = 'STEWARD' and state = 'ACTIVE';

alter table public.vault_collective_members enable row level security;

-- Members see their collective's roster. No write policies for any
-- role: the functions below are the only road.
create policy vault_collective_members_select on public.vault_collective_members
  for select to authenticated
  using (exists (
    select 1 from public.vault_collective_members m
     where m.vault_id = vault_collective_members.vault_id
       and m.member_alias = public.vault_session_alias()
       and m.state = 'ACTIVE'));

revoke all on public.vault_collective_members from public, anon, authenticated;
revoke all on public.vault_collective_members from service_role;
grant select on public.vault_collective_members to authenticated;

-- The events ledger learns the COLLECTIVE kind (roster history).
alter table public.vault_events
  drop constraint vault_events_kind;
alter table public.vault_events
  add constraint vault_events_kind check (event_kind in (
    'WRITE', 'SAVE', 'UNSAVE', 'VISIBILITY', 'ORGANIZE', 'LIFECYCLE',
    'PROJECTION', 'DELETE_BY_DIRECTOR', 'GRANT', 'KEY', 'COLLECTIVE'));

create or replace function public.vault_collective_role(
  p_vault_id uuid,
  p_alias text
)
returns text
language sql
stable
security definer
set search_path = ''
as $fn$
  select role from public.vault_collective_members
   where vault_id = p_vault_id and member_alias = p_alias and state = 'ACTIVE';
$fn$;

create or replace function public.vault_collective_is_authority(
  p_vault_id uuid,
  p_alias text
)
returns boolean
language sql
stable
security definer
set search_path = ''
as $fn$
  select coalesce(public.vault_collective_role(p_vault_id, p_alias) in ('STEWARD', 'ADMIN'), false);
$fn$;

create or replace function public.vault_collective_steward(p_vault_id uuid)
returns text
language sql
stable
security definer
set search_path = ''
as $fn$
  select member_alias from public.vault_collective_members
   where vault_id = p_vault_id and role = 'STEWARD' and state = 'ACTIVE';
$fn$;

-- Registration: the birth act. Service path only, proven exactly as
-- V4's provisioning (no citizen session + the service_role JWT role
-- claim). Seats the first steward; re-registration refuses (transfer
-- is the road).
create or replace function public.vault_collective_register(
  p_vault_id uuid,
  p_steward_alias text
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_claim_role text;
  v_kind text;
begin
  if p_vault_id is null or p_steward_alias is null or btrim(p_steward_alias) = '' then
    return false;
  end if;
  if public.vault_session_alias() is not null then
    return false;
  end if;
  begin
    v_claim_role := auth.jwt() ->> 'role';
  exception when others then
    v_claim_role := null;
  end;
  if coalesce(v_claim_role, '') <> 'service_role' then
    return false;
  end if;
  select kind into v_kind from public.citizen_vaults where vault_id = p_vault_id;
  if v_kind is distinct from 'COLLECTIVE' then
    return false;
  end if;
  if not exists (select 1 from public.citizen_vaults
                  where alias = p_steward_alias and kind = 'PERSONAL') then
    return false;  -- the steward is a real citizen with their own vault
  end if;
  if public.vault_collective_steward(p_vault_id) is not null then
    return false;  -- already registered; transfer is the road
  end if;
  insert into public.vault_collective_members (vault_id, member_alias, role, state)
  values (p_vault_id, p_steward_alias, 'STEWARD', 'ACTIVE')
  on conflict (vault_id, member_alias)
  do update set role = 'STEWARD', state = 'ACTIVE', updated_at = now();
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (p_vault_id, 'COLLECTIVE', p_steward_alias, jsonb_build_object(
    'transition', 'REGISTERED', 'steward', p_steward_alias));
  return true;
end;
$fn$;

create or replace function public.vault_collective_set_member(
  p_vault_id uuid,
  p_member_alias text,
  p_role text
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_actor text := public.vault_session_alias();
  v_vault_alias text;
begin
  if p_vault_id is null or p_member_alias is null or btrim(p_member_alias) = '' then
    return false;
  end if;
  if p_role is distinct from 'ADMIN' and p_role is distinct from 'MEMBER' then
    return false;  -- stewardship moves only by transfer
  end if;
  if public.vault_collective_role(p_vault_id, v_actor) is distinct from 'STEWARD' then
    return false;  -- only the steward names the roster
  end if;
  if p_member_alias = v_actor then
    return false;  -- the steward's own role is not settable here
  end if;
  select alias into v_vault_alias from public.citizen_vaults where vault_id = p_vault_id;
  if p_member_alias = v_vault_alias then
    return false;  -- the vault's own alias is never a member
  end if;
  if not exists (select 1 from public.citizen_vaults
                  where alias = p_member_alias and kind = 'PERSONAL') then
    return false;  -- members are real citizens with their own vaults
  end if;
  insert into public.vault_collective_members (vault_id, member_alias, role, state)
  values (p_vault_id, p_member_alias, p_role, 'ACTIVE')
  on conflict (vault_id, member_alias)
  do update set role = excluded.role, state = 'ACTIVE', updated_at = now();
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (p_vault_id, 'COLLECTIVE', v_actor, jsonb_build_object(
    'transition', 'MEMBER_SET', 'member', p_member_alias, 'role', p_role));
  return true;
end;
$fn$;

create or replace function public.vault_collective_remove_member(
  p_vault_id uuid,
  p_member_alias text
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_actor text := public.vault_session_alias();
begin
  if public.vault_collective_role(p_vault_id, v_actor) is distinct from 'STEWARD' then
    return false;
  end if;
  if p_member_alias = v_actor then
    return false;  -- the steward cannot remove themself
  end if;
  update public.vault_collective_members
     set state = 'REMOVED', updated_at = now()
   where vault_id = p_vault_id and member_alias = p_member_alias and state = 'ACTIVE';
  if not found then
    return false;
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (p_vault_id, 'COLLECTIVE', v_actor, jsonb_build_object(
    'transition', 'MEMBER_REMOVED', 'member', p_member_alias));
  return true;
end;
$fn$;

create or replace function public.vault_collective_transfer_stewardship(
  p_vault_id uuid,
  p_new_steward_alias text
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_actor text := public.vault_session_alias();
begin
  if public.vault_collective_role(p_vault_id, v_actor) is distinct from 'STEWARD' then
    return false;
  end if;
  if p_new_steward_alias = v_actor then
    return false;
  end if;
  if public.vault_collective_role(p_vault_id, p_new_steward_alias) is null then
    return false;  -- the new steward must already be an ACTIVE member
  end if;
  -- Caller steps down FIRST so the one-steward index never sees two.
  update public.vault_collective_members
     set role = 'MEMBER', updated_at = now()
   where vault_id = p_vault_id and member_alias = v_actor and state = 'ACTIVE';
  update public.vault_collective_members
     set role = 'STEWARD', updated_at = now()
   where vault_id = p_vault_id and member_alias = p_new_steward_alias and state = 'ACTIVE';
  if not found then
    raise exception using
      errcode = '40001',
      message = 'VAULT_STEWARDSHIP_TRANSFER_RACED: the target row moved; the transfer aborted whole';
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (p_vault_id, 'COLLECTIVE', v_actor, jsonb_build_object(
    'transition', 'STEWARDSHIP_TRANSFERRED', 'from', v_actor, 'to', p_new_steward_alias));
  return true;
end;
$fn$;

-- ── S2. Origin: stamped at birth, immutable ───────────────────────
-- GROUP = born in the collective (the create road). MEMBER = born in
-- a member's personal vault (the contribute road, or a direct insert
-- by a member — a member putting content in is that member
-- contributing it; it can never self-stamp GROUP). Anything else is
-- UNSTAMPED, and UNSTAMPED is not the steward's to give.
create or replace function public.vault_guard_collective_origin()
returns trigger
language plpgsql
security definer
set search_path = ''
as $fn$
declare
  v_vault_kind text;
  v_road text;
  v_actor text;
begin
  select kind into v_vault_kind from public.citizen_vaults where vault_id = new.vault_id;
  if v_vault_kind is distinct from 'COLLECTIVE' then
    return new;  -- personal items carry no collective origin
  end if;
  v_road := current_setting('vault.collective_road', true);
  v_actor := public.vault_session_alias();
  if tg_op = 'INSERT' then
    if v_road = 'GROUP' then
      new.provenance := coalesce(new.provenance, '{}'::jsonb)
        || jsonb_build_object('origin', 'GROUP', 'contributor', v_actor);
    elsif v_road = 'MEMBER' then
      new.provenance := coalesce(new.provenance, '{}'::jsonb)
        || jsonb_build_object('origin', 'MEMBER', 'contributor', v_actor);
    elsif v_actor is not null
          and public.vault_collective_role(new.vault_id, v_actor) is not null then
      new.provenance := coalesce(new.provenance, '{}'::jsonb)
        || jsonb_build_object('origin', 'MEMBER', 'contributor', v_actor);
    else
      new.provenance := coalesce(new.provenance, '{}'::jsonb)
        || jsonb_build_object('origin', 'UNSTAMPED');
    end if;
    return new;
  end if;
  -- UPDATE: origin and contributor are immutable off the roads (the
  -- roads never update provenance, so any change here is refused).
  if (new.provenance ->> 'origin') is distinct from (old.provenance ->> 'origin')
     or (new.provenance ->> 'contributor') is distinct from (old.provenance ->> 'contributor') then
    raise exception using
      errcode = '55000',
      message = 'VAULT_ORIGIN_IMMUTABLE: an item''s origin is stamped at birth and never rewritten (Smart Vault V5 S2)';
  end if;
  return new;
end;
$fn$;

drop trigger if exists trg_vault_items_collective_origin on public.vault_items;
create trigger trg_vault_items_collective_origin
  before insert or update on public.vault_items
  for each row
  execute function public.vault_guard_collective_origin();

-- The group creating together: any ACTIVE member may create a GROUP
-- item. A saved message can never be born here — it originates in one
-- person's mail and can only arrive as MEMBER content.
create or replace function public.vault_collective_create_item(
  p_vault_id uuid,
  p_ib_id text,
  p_kind text,
  p_title text,
  p_body_ref jsonb,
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
  v_vault_alias text;
  v_id uuid;
begin
  if v_actor is null or public.vault_collective_role(p_vault_id, v_actor) is null then
    return null;  -- members only
  end if;
  if p_kind = 'saved_message' then
    return null;  -- a saved message is member content by nature
  end if;
  if p_body_ref is null or (p_body_ref ->> 'content_hash') is null then
    return null;  -- the version pin must exist from birth (V2 law)
  end if;
  select alias into v_vault_alias from public.citizen_vaults
   where vault_id = p_vault_id and kind = 'COLLECTIVE';
  if v_vault_alias is null then
    return null;
  end if;
  perform set_config('vault.collective_road', 'GROUP', true);
  insert into public.vault_items
    (vault_id, alias, ib_id, kind, title, body_ref, visibility, source, provenance)
  values
    (p_vault_id, v_vault_alias, p_ib_id, p_kind, p_title, p_body_ref,
     coalesce(p_visibility, 'PRIVATE'), 'collective', '{}'::jsonb)
  returning item_id into v_id;
  perform set_config('vault.collective_road', '', true);
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (p_vault_id, 'COLLECTIVE', v_actor, jsonb_build_object(
    'transition', 'ITEM_CREATED_GROUP', 'item_id', v_id, 'kind', p_kind));
  return v_id;
end;
$fn$;

-- The member's own contribution: a copy of their personal item, born
-- MEMBER with the contributor stamped. The original never moves.
create or replace function public.vault_collective_contribute_item(
  p_source_item_id uuid,
  p_vault_id uuid,
  p_ib_id text
)
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $fn$
declare
  v_actor text := public.vault_session_alias();
  v_src public.vault_items;
  v_src_kind text;
  v_vault_alias text;
  v_id uuid;
begin
  if v_actor is null or public.vault_collective_role(p_vault_id, v_actor) is null then
    return null;  -- members only
  end if;
  select * into v_src from public.vault_items where item_id = p_source_item_id;
  if not found or v_src.alias is distinct from v_actor then
    return null;  -- you can only contribute what is yours
  end if;
  select kind into v_src_kind from public.citizen_vaults where vault_id = v_src.vault_id;
  if v_src_kind is distinct from 'PERSONAL' then
    return null;  -- the source lives in your own vault
  end if;
  select alias into v_vault_alias from public.citizen_vaults
   where vault_id = p_vault_id and kind = 'COLLECTIVE';
  if v_vault_alias is null then
    return null;
  end if;
  perform set_config('vault.collective_road', 'MEMBER', true);
  insert into public.vault_items
    (vault_id, alias, ib_id, kind, title, nutshell, body_ref, visibility, source, provenance)
  values
    (p_vault_id, v_vault_alias, p_ib_id, v_src.kind, v_src.title, v_src.nutshell,
     v_src.body_ref, v_src.visibility, 'contribution',
     jsonb_build_object('source_item', p_source_item_id))
  returning item_id into v_id;
  perform set_config('vault.collective_road', '', true);
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (p_vault_id, 'COLLECTIVE', v_actor, jsonb_build_object(
    'transition', 'ITEM_CONTRIBUTED', 'item_id', v_id,
    'source_item', p_source_item_id, 'kind', v_src.kind));
  return v_id;
end;
$fn$;

-- ── S3. MEMBER_ORIGIN joins the deny vocabulary ───────────────────
-- Exactly one new reason (delta S4): a forged grant over member
-- content must not be answered NO_LIVE_GRANT — a grant exists; it is
-- the content's origin that forbids it. A false receipt is worse than
-- a new word.
alter table public.vault_reads
  drop constraint vault_reads_deny_reason;
alter table public.vault_reads
  add constraint vault_reads_deny_reason check (deny_reason is null or deny_reason in (
    'BAD_KEY', 'SEALED_KIND', 'NO_LIVE_GRANT', 'TASK_MISMATCH',
    'ITEM_NOT_IN_GRANT', 'VERSION_MOVED', 'EXPIRED', 'REVOKED',
    'CLOSED', 'READ_LIMIT', 'LEGACY_NO_TASK',
    'OWNER_CLAIM_UNPROVEN', 'COLLECTIVE_NO_CONSENT', 'MEMBER_ORIGIN'));

-- The seating guard (V2 S5b body, carried): the blanket collective
-- refusal becomes origin-aware, and a grant may only ever seat items
-- of its OWN vault (a shape the request already assumes; the data
-- layer now states it for every item, personal included).

create or replace function public.vault_guard_grant_item_not_sealed()
returns trigger
language plpgsql
set search_path = ''
as $function$
declare
  v_kind text;
  v_vault_kind text;
  v_provenance jsonb;
  v_item_vault uuid;
  v_grant_vault uuid;
begin
  select i.kind, v.kind, i.provenance, i.vault_id, g.vault_id
    into v_kind, v_vault_kind, v_provenance, v_item_vault, v_grant_vault
    from public.vault_items i
    join public.citizen_vaults v on v.vault_id = i.vault_id
    join public.vault_grants g on g.grant_id = new.grant_id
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
  if v_grant_vault is distinct from v_item_vault then
    raise exception using
      errcode = '55000',
      message = 'VAULT_GRANT_ITEM_CROSS_VAULT: a grant seats only items of its own vault (Smart Vault V5 S3)';
  end if;
  if v_vault_kind = 'COLLECTIVE' then
    if public.vault_collective_steward(v_item_vault) is null then
      raise exception using
        errcode = '55000',
        message = 'VAULT_COLLECTIVE_NOT_GRANTABLE: this collective has no steward seated; nothing in it is grantable (Smart Vault V5 S3)';
    end if;
    if v_kind = 'saved_message'
       or coalesce(v_provenance ->> 'origin', '') <> 'GROUP' then
      raise exception using
        errcode = '55000',
        message = 'VAULT_MEMBER_ORIGIN: only content the group created together (origin GROUP) seats under a collective grant; member content needs the member''s own yes (Smart Vault V5 S3)';
    end if;
  end if;
  return new;
end;
$function$;

drop trigger if exists trg_vault_grant_items_not_sealed on public.vault_grant_items;
create trigger trg_vault_grant_items_not_sealed
  before insert or update on public.vault_grant_items
  for each row
  execute function public.vault_guard_grant_item_not_sealed();

-- ── S4. vault_request_read (V4 body, carried): the collective ─────
-- branch. Personal behaviour is byte-identical in shape: the branch
-- fires only for COLLECTIVE vaults, and the key check's first disjunct
-- is V2's original condition.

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

-- ── S5. Lifecycle authority (V2 bodies, carried) ──────────────────
-- One helper decides whose session may move a grant: the owner for a
-- personal grant (unchanged); the steward or an ACTIVE admin for a
-- collective grant. The lifecycle events record the acting session —
-- for personal grants the session IS the owner, so nothing changes;
-- for collective grants the receipt names the human who acted, never
-- the team alias.
create or replace function public.vault_grant_session_authorized(
  p_grant public.vault_grants
)
returns boolean
language plpgsql
stable
security definer
set search_path = ''
as $fn$
declare
  v_kind text;
begin
  if p_grant is null then
    return false;
  end if;
  select kind into v_kind from public.citizen_vaults where vault_id = p_grant.vault_id;
  if v_kind = 'COLLECTIVE' then
    return public.vault_collective_is_authority(p_grant.vault_id, public.vault_session_alias());
  end if;
  return public.vault_session_alias() is not distinct from p_grant.owner_alias;
end;
$fn$;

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
  if not public.vault_grant_session_authorized(v_grant) then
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
  values (v_grant.vault_id, 'GRANT', public.vault_session_alias(), jsonb_build_object(
    'transition', 'APPROVED', 'grant_id', p_grant_id,
    'task_ref', v_grant.task_ref, 'ttl_seconds', p_ttl_seconds));

  return true;
end;
$function$;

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
  if not public.vault_grant_session_authorized(v_grant) then
    return false;
  end if;
  update public.vault_grants
     set status = 'DECLINED', closed_at = now(), close_reason = 'DECLINED_BY_OWNER'
   where grant_id = p_grant_id and status = 'PENDING';
  if not found then
    return false;
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_grant.vault_id, 'GRANT', public.vault_session_alias(), jsonb_build_object(
    'transition', 'DECLINED', 'grant_id', p_grant_id, 'task_ref', v_grant.task_ref));
  return true;
end;
$function$;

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
  if not public.vault_grant_session_authorized(v_grant) then
    return false;
  end if;
  update public.vault_grants
     set status = 'REVOKED', revoked_at = now()
   where grant_id = p_grant_id and status in ('PENDING', 'ACTIVE');
  if not found then
    return false;
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_grant.vault_id, 'GRANT', public.vault_session_alias(), jsonb_build_object(
    'transition', 'REVOKED', 'grant_id', p_grant_id, 'task_ref', v_grant.task_ref));
  return true;
end;
$function$;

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
     and v_actor <> v_grant.grantee_alias
     and not public.vault_collective_is_authority(v_grant.vault_id, v_actor) then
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

-- ── S6. may_read_v2 (V4 body, carried): three weaves ──────────────
-- (1) the owner branch is PERSONAL-only; (2) the key check accepts a
-- steward/admin-issued key for collective items; (3) the collective
-- early-deny narrows to UNREGISTERED collectives, and origin is woven
-- into the live match + a MEMBER_ORIGIN ladder branch. Every other
-- line is the V4 gate, byte for byte.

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
  select kind into v_vault_kind
    from public.citizen_vaults where vault_id = v_item.vault_id;

  -- The owner branch is a PERSONAL-vault road (V5): the team alias is
  -- not a person, and no session owner-reads collective content —
  -- members and stewards read group content through grants, or not
  -- at all. (Item visibility for members is the S9 policies' matter,
  -- separate from this gate's substance read.)
  if p_who = v_item.alias and v_vault_kind = 'PERSONAL' then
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
     where (k.citizen_alias = v_item.alias
            or (v_vault_kind = 'COLLECTIVE'
                and public.vault_collective_is_authority(v_item.vault_id, k.citizen_alias)))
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
  if v_vault_kind = 'COLLECTIVE'
     and public.vault_collective_steward(v_item.vault_id) is null then
    insert into public.vault_reads (vault_id, item_id, actor_alias, task_ref, decision, deny_reason)
    values (v_item.vault_id, v_item.item_id, p_who, p_task_ref, 'DENIED', 'COLLECTIVE_NO_CONSENT');
    return false;
  end if;
  -- A registered collective proceeds to the ladder below: origin is
  -- woven into the live match and the MEMBER_ORIGIN branch (V5).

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
     and (v_item.kind <> 'saved_message' or g.saved_message_ask_id is not null)
     and (v_vault_kind <> 'COLLECTIVE'
          or coalesce(v_item.provenance ->> 'origin', '') = 'GROUP')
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
       and (v_item.kind <> 'saved_message' or g.saved_message_ask_id is not null)
  ) then
    v_reason := 'REVOKED';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
       and g.status = 'CLOSED'
       and (v_item.kind <> 'saved_message' or g.saved_message_ask_id is not null)
  ) then
    v_reason := 'CLOSED';
  elsif v_vault_kind = 'COLLECTIVE'
        and coalesce(v_item.provenance ->> 'origin', '') <> 'GROUP'
        and exists (
          select 1 from public.vault_grants g
          join public.vault_grant_items gi on gi.grant_id = g.grant_id
           where g.owner_alias = v_item.alias and g.grantee_alias = p_who
             and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
             and g.status = 'ACTIVE'
        ) then
    v_reason := 'MEMBER_ORIGIN';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
       and g.status = 'ACTIVE'
       and gi.item_version is distinct from v_item.body_ref ->> 'content_hash'
       and (v_item.kind <> 'saved_message' or g.saved_message_ask_id is not null)
  ) then
    v_reason := 'VERSION_MOVED';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and g.task_ref = p_task_ref and gi.item_id = v_item.item_id
       and g.status = 'ACTIVE' and g.expires_at <= now()
       and gi.item_version = v_item.body_ref ->> 'content_hash'
       and (v_item.kind <> 'saved_message' or g.saved_message_ask_id is not null)
  ) then
    v_reason := 'EXPIRED';
  elsif exists (
    select 1 from public.vault_grants g
    join public.vault_grant_items gi on gi.grant_id = g.grant_id
     where g.owner_alias = v_item.alias and g.grantee_alias = p_who
       and gi.item_id = v_item.item_id and g.status = 'ACTIVE'
       and g.expires_at > now()
       and g.task_ref is distinct from p_task_ref
       and (v_item.kind <> 'saved_message' or g.saved_message_ask_id is not null)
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
       and not (v_item.kind = 'saved_message'
                and g.saved_message_ask_id is null
                and exists (
                  select 1 from public.vault_grant_items gi9
                   where gi9.grant_id = g.grant_id
                     and gi9.item_id = v_item.item_id))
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

-- ── S7. may_read, the legacy stub (V2 body, carried) ──────────────
-- One weave: a collective item is never owner-true through the legacy
-- road; attempts ledger LEGACY_NO_TASK like any non-owner attempt.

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
  if p_who = v_item.alias
     and not exists (select 1 from public.citizen_vaults v
                      where v.vault_id = v_item.vault_id and v.kind = 'COLLECTIVE') then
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

-- ── S8. may_share (V1 body, carried): the collective branch ───────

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
  if exists (select 1 from public.citizen_vaults v
              where v.vault_id = v_item.vault_id and v.kind = 'COLLECTIVE') then
    -- Collective content (V5): an ACTIVE member, in their own session,
    -- sharing what the group made PUBLIC. The claimed-alias road does
    -- not apply to collective content.
    return v_item.visibility = 'PUBLIC'
       and public.vault_collective_role(v_item.vault_id, public.vault_session_alias()) is not null;
  end if;
  return p_who = v_item.alias and v_item.visibility = 'PUBLIC';
end;
$function$;

-- ── S9. Visibility: member receipts; the team-alias road ends ─────
-- Personal branches keep V1/V2's exact predicates. Collective
-- branches read the roster LIVE through the definer helper (never a
-- raw subquery on the roster table — no policy recursion, and a
-- removal takes effect the moment it lands).
drop policy citizen_vaults_self_select on public.citizen_vaults;
create policy citizen_vaults_self_select on public.citizen_vaults
  for select to authenticated
  using ((kind = 'PERSONAL' and alias = public.vault_session_alias())
         or (kind = 'COLLECTIVE'
             and public.vault_collective_role(vault_id, public.vault_session_alias()) is not null));

drop policy vault_items_self_select on public.vault_items;
create policy vault_items_self_select on public.vault_items
  for select to authenticated
  using ((exists (select 1 from public.citizen_vaults v
                    where v.vault_id = vault_items.vault_id
                      and v.kind = 'PERSONAL'
                      and v.alias = public.vault_session_alias()))
         or public.vault_collective_role(vault_id, public.vault_session_alias()) is not null);

drop policy vault_items_self_insert on public.vault_items;
create policy vault_items_self_insert on public.vault_items
  for insert to authenticated
  with check ((exists (select 1 from public.citizen_vaults v
                    where v.vault_id = vault_items.vault_id
                      and v.kind = 'PERSONAL'
                      and v.alias = public.vault_session_alias()))
              or (public.vault_collective_role(vault_id, public.vault_session_alias()) is not null
                  and alias = (select v.alias from public.citizen_vaults v
                                where v.vault_id = vault_items.vault_id)));

drop policy vault_items_self_update on public.vault_items;
create policy vault_items_self_update on public.vault_items
  for update to authenticated
  using ((exists (select 1 from public.citizen_vaults v
                    where v.vault_id = vault_items.vault_id
                      and v.kind = 'PERSONAL'
                      and v.alias = public.vault_session_alias()))
         or public.vault_collective_is_authority(vault_id, public.vault_session_alias()))
  with check ((exists (select 1 from public.citizen_vaults v
                    where v.vault_id = vault_items.vault_id
                      and v.kind = 'PERSONAL'
                      and v.alias = public.vault_session_alias()))
              or public.vault_collective_is_authority(vault_id, public.vault_session_alias()));

drop policy vault_events_self_select on public.vault_events;
create policy vault_events_self_select on public.vault_events
  for select to authenticated
  using (exists (
           select 1 from public.citizen_vaults v
            where v.vault_id = vault_events.vault_id
              and v.kind = 'PERSONAL'
              and v.alias = public.vault_session_alias())
         or public.vault_collective_role(vault_id, public.vault_session_alias()) is not null);

-- Collective events are written by the definer functions only; the
-- client insert road stays personal-shaped.
drop policy vault_events_self_insert on public.vault_events;
create policy vault_events_self_insert on public.vault_events
  for insert to authenticated
  with check (exists (
    select 1 from public.citizen_vaults v
     where v.vault_id = vault_events.vault_id
       and v.alias = public.vault_session_alias()
       and v.kind = 'PERSONAL'));

drop policy vault_outbox_self_select on public.vault_projection_outbox;
create policy vault_outbox_self_select on public.vault_projection_outbox
  for select to authenticated
  using (exists (
           select 1 from public.citizen_vaults v
            where v.vault_id = vault_projection_outbox.vault_id
              and v.kind = 'PERSONAL'
              and v.alias = public.vault_session_alias())
         or public.vault_collective_role(vault_id, public.vault_session_alias()) is not null);

drop policy vault_outbox_self_insert on public.vault_projection_outbox;
create policy vault_outbox_self_insert on public.vault_projection_outbox
  for insert to authenticated
  with check (exists (
           select 1 from public.citizen_vaults v
            where v.vault_id = vault_projection_outbox.vault_id
              and v.kind = 'PERSONAL'
              and v.alias = public.vault_session_alias())
         or public.vault_collective_is_authority(vault_id, public.vault_session_alias()));

drop policy vault_outbox_self_update on public.vault_projection_outbox;
create policy vault_outbox_self_update on public.vault_projection_outbox
  for update to authenticated
  using (exists (
           select 1 from public.citizen_vaults v
            where v.vault_id = vault_projection_outbox.vault_id
              and v.kind = 'PERSONAL'
              and v.alias = public.vault_session_alias())
         or public.vault_collective_is_authority(vault_id, public.vault_session_alias()))
  with check (exists (
           select 1 from public.citizen_vaults v
            where v.vault_id = vault_projection_outbox.vault_id
              and v.kind = 'PERSONAL'
              and v.alias = public.vault_session_alias())
         or public.vault_collective_is_authority(vault_id, public.vault_session_alias()));

drop policy vault_grants_self_select on public.vault_grants;
create policy vault_grants_self_select on public.vault_grants
  for select to authenticated
  using ((owner_alias = public.vault_session_alias()
          and exists (select 1 from public.citizen_vaults v
                       where v.vault_id = vault_grants.vault_id and v.kind = 'PERSONAL'))
         or public.vault_collective_role(vault_id, public.vault_session_alias()) is not null);

drop policy vault_grant_items_self_select on public.vault_grant_items;
create policy vault_grant_items_self_select on public.vault_grant_items
  for select to authenticated
  using (exists (
    select 1 from public.vault_grants g
     where g.grant_id = vault_grant_items.grant_id
       and ((g.owner_alias = public.vault_session_alias()
             and exists (select 1 from public.citizen_vaults v
                          where v.vault_id = g.vault_id and v.kind = 'PERSONAL'))
            or public.vault_collective_role(g.vault_id, public.vault_session_alias()) is not null)));

-- The receipt over group content belongs to every member.
drop policy vault_reads_self_select on public.vault_reads;
create policy vault_reads_self_select on public.vault_reads
  for select to authenticated
  using (exists (
           select 1 from public.citizen_vaults v
            where v.vault_id = vault_reads.vault_id
              and v.kind = 'PERSONAL'
              and v.alias = public.vault_session_alias())
         or public.vault_collective_role(vault_id, public.vault_session_alias()) is not null);

-- ── S10. Grants ───────────────────────────────────────────────────
grant execute on function public.vault_collective_role(uuid, text) to authenticated;
grant execute on function public.vault_collective_is_authority(uuid, text) to authenticated;
grant execute on function public.vault_collective_steward(uuid) to authenticated;
grant execute on function public.vault_collective_register(uuid, text) to service_role;
grant execute on function public.vault_collective_set_member(uuid, text, text) to authenticated;
grant execute on function public.vault_collective_remove_member(uuid, text) to authenticated;
grant execute on function public.vault_collective_transfer_stewardship(uuid, text) to authenticated;
grant execute on function public.vault_collective_create_item(uuid, text, text, text, jsonb, text) to authenticated;
grant execute on function public.vault_collective_contribute_item(uuid, uuid, text) to authenticated;
