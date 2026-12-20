-- ═══════════════════════════════════════════════════════════════════
-- SMART VAULT V4 — KEYS, IDENTITY, AND THE ORIGIN LOCK
-- Migration: 20261219200000_smart_vault_keys_identity_v4
-- Status: DRAFT, DESIGN ONLY, NOT APPLIED. Forward-only; V1
-- (20261130120000), V2 (20261219180000), and V3 (20261219190000) are
-- untouched. Design: v4-design-delta.md; program: v4-program-design.md.
--
-- WHAT THIS DOES
--   S1. vault_access_keys learns a label (the citizen's own words).
--   S2. vault_events learns the KEY kind.
--   S3. The key operations (surface gaps G-07..G-10): issue, rotate,
--       retire, list -- SECURITY DEFINER, session-bound, hash-only.
--       The raw key is returned exactly once, at issue/rotate, and
--       is never stored, logged, or evented.
--   S4. Alias provisioning (G-01, vault-side): vault_alias_bindings
--       plus vault_provision_alias / vault_alias_for_user, callable
--       only from the service path; writes app_metadata.smart_alias
--       at its source where auth.users is reachable.
--   S5. The origin lock (G-04, invariant I-23): vault_saved_message_
--       asks + the citizen-ask functions. A saved-message grant can
--       only be born from the citizen's own recorded ask.
--   S6. vault_grants.saved_message_ask_id + the seating trigger that
--       refuses saved-message grant items without a consumed ask.
--   S7. vault_request_read: the six-argument signature is DROPPED
--       and recreated with p_saved_message_ask_id (default null).
--       Callers of the old signature fail closed, loudly.
--   S8. may_read_v2: body replaced; the ONLY change is the woven
--       origin predicate -- every grant the gate consults over a
--       saved_message item must carry a citizen ask. Signature and
--       every other behaviour are V2's, verbatim.
--   S9. Posture: S11 pattern on both new tables; key functions to
--       authenticated; provisioning functions to service_role.
--
-- ROLLBACK (design-time statement only; the Director's call once
-- applied and written to): DROP the S3/S4/S5 functions, the S6
-- trigger, vault_saved_message_asks, vault_alias_bindings, the
-- saved_message_ask_id column, the label column; restore the V2
-- vault_events kind CHECK, the V2 six-argument vault_request_read,
-- and the V2 may_read_v2 body.
-- ═══════════════════════════════════════════════════════════════════

-- ── S1. A label for keys: the citizen's own words ───────────────────
alter table public.vault_access_keys
  add column label text;

-- ── S2. vault_events learns the KEY kind ────────────────────────────
alter table public.vault_events
  drop constraint vault_events_kind;
alter table public.vault_events
  add constraint vault_events_kind check (event_kind in (
    'WRITE', 'SAVE', 'UNSAVE', 'VISIBILITY', 'ORGANIZE', 'LIFECYCLE',
    'PROJECTION', 'DELETE_BY_DIRECTOR', 'GRANT', 'KEY'));

-- ── S3. The key operations (G-07..G-10) ─────────────────────────────
-- Every function derives the citizen from the proven session. There
-- is no citizen parameter anywhere in this section: a parameter
-- proves nothing, and a key function that trusted one would let any
-- caller manage any citizen's keys.

-- S3a. Issue (G-08). The raw key is generated here, hashed here, and
-- returned exactly once. A live key for the pair refuses: replacing
-- a live key is rotate's job, under its own name.
create or replace function public.vault_issue_key(
  p_naya_alias text,
  p_label text default null
)
returns text
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_citizen text := public.vault_session_alias();
  v_vault_id uuid;
  v_raw text;
begin
  if v_citizen is null or p_naya_alias is null
     or btrim(p_naya_alias) = '' or p_naya_alias = v_citizen then
    return null;
  end if;
  select vault_id into v_vault_id from public.citizen_vaults
   where alias = v_citizen and kind = 'PERSONAL';
  if not found then
    return null;  -- No Node, no keys.
  end if;
  if exists (
    select 1 from public.vault_access_keys
     where citizen_alias = v_citizen and naya_alias = p_naya_alias
       and revoked_at is null
  ) then
    return null;  -- A live key exists; rotate is the honest name for replacing it.
  end if;
  v_raw := encode(extensions.gen_random_bytes(32), 'hex');
  insert into public.vault_access_keys (citizen_alias, naya_alias, key_hash, label)
  values (v_citizen, p_naya_alias,
          encode(extensions.digest(v_raw, 'sha256'), 'hex'), p_label)
  on conflict (citizen_alias, naya_alias) do update
    set key_hash = excluded.key_hash,
        label = excluded.label,
        created_at = now(),
        revoked_at = null;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_vault_id, 'KEY', v_citizen, jsonb_build_object(
    'transition', 'ISSUED', 'naya_alias', p_naya_alias));
  return v_raw;
end;
$function$;

-- S3b. Rotate (G-09). One act: the hash is replaced in place, so the
-- old key dies at the same instant the new one is born. There is no
-- window holding two live keys and none holding zero.
create or replace function public.vault_rotate_key(
  p_naya_alias text,
  p_label text default null
)
returns text
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_citizen text := public.vault_session_alias();
  v_vault_id uuid;
  v_raw text;
begin
  if v_citizen is null or p_naya_alias is null or btrim(p_naya_alias) = '' then
    return null;
  end if;
  v_raw := encode(extensions.gen_random_bytes(32), 'hex');
  update public.vault_access_keys
     set key_hash = encode(extensions.digest(v_raw, 'sha256'), 'hex'),
         created_at = now(),
         label = coalesce(p_label, label)
   where citizen_alias = v_citizen and naya_alias = p_naya_alias
     and revoked_at is null;
  if not found then
    return null;  -- Nothing live to rotate.
  end if;
  select vault_id into v_vault_id from public.citizen_vaults
   where alias = v_citizen and kind = 'PERSONAL';
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_vault_id, 'KEY', v_citizen, jsonb_build_object(
    'transition', 'ROTATED', 'naya_alias', p_naya_alias));
  return v_raw;
end;
$function$;

-- S3c. Retire (G-10). Stamps revoked_at. A retired key files no new
-- asks and passes no gate (both V2 checks require revoked_at null).
-- Grants already live are NOT touched: the citizen revokes those
-- separately, in the open, one by one.
create or replace function public.vault_retire_key(p_naya_alias text)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_citizen text := public.vault_session_alias();
  v_vault_id uuid;
begin
  if v_citizen is null or p_naya_alias is null or btrim(p_naya_alias) = '' then
    return false;
  end if;
  update public.vault_access_keys
     set revoked_at = now()
   where citizen_alias = v_citizen and naya_alias = p_naya_alias
     and revoked_at is null;
  if not found then
    return false;
  end if;
  select vault_id into v_vault_id from public.citizen_vaults
   where alias = v_citizen and kind = 'PERSONAL';
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_vault_id, 'KEY', v_citizen, jsonb_build_object(
    'transition', 'RETIRED', 'naya_alias', p_naya_alias));
  return true;
end;
$function$;

-- S3d. List (G-07). The citizen's own keys, metadata only -- the
-- hash is never returned: it is a credential-equivalent for offline
-- guessing and the surface has no use for it. last_activity_at is
-- derived from the citizen's own ledgers, never stored.
create or replace function public.vault_list_keys()
returns table (
  naya_alias text,
  label text,
  created_at timestamptz,
  revoked_at timestamptz,
  status text,
  last_activity_at timestamptz
)
language plpgsql
stable
security definer
set search_path = ''
as $function$
declare
  v_citizen text := public.vault_session_alias();
begin
  if v_citizen is null then
    return;
  end if;
  return query
  select k.naya_alias, k.label, k.created_at, k.revoked_at,
         case when k.revoked_at is null then 'LIVE' else 'RETIRED' end,
         greatest(
           (select max(r.at) from public.vault_reads r
             join public.citizen_vaults v on v.vault_id = r.vault_id
            where v.alias = v_citizen and r.actor_alias = k.naya_alias),
           (select max(e.at) from public.vault_events e
             join public.citizen_vaults v on v.vault_id = e.vault_id
            where v.alias = v_citizen and e.actor_alias = k.naya_alias)
         )
    from public.vault_access_keys k
   where k.citizen_alias = v_citizen
   order by k.created_at, k.naya_alias;
end;
$function$;

-- ── S4. Alias provisioning (G-01, vault-side) ───────────────────────
-- The registry of which auth user carries which smart_alias. RLS on,
-- no policies, no client grants: the two functions below are the
-- only road, and both refuse any citizen session and any role but
-- the service path / owner. A citizen can never provision or repair
-- an alias -- their own or anyone's.
create table public.vault_alias_bindings (
  user_id uuid primary key,
  alias text not null unique,
  provisioned_by text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.vault_alias_bindings enable row level security;

create or replace function public.vault_provision_alias(
  p_user_id uuid,
  p_alias text
)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_role text;
  v_other_user uuid;
  v_other_alias text;
  v_auth_ok boolean;
  v_rows int;
begin
  if p_user_id is null or p_alias is null or btrim(p_alias) = '' then
    return false;
  end if;
  -- Service path only: no citizen session may be present, and the
  -- caller must carry the service_role JWT claim -- the same claim
  -- source vault_session_alias reads identity from. (current_role
  -- cannot serve here: inside a SECURITY DEFINER function it names
  -- the function's owner, not the caller. Proven in the V4 battery,
  -- leg V4-N5, first full run: an authenticated-role call provisioned
  -- successfully because the guard saw the owner. The claim is the
  -- caller; the role is the costume.)
  if public.vault_session_alias() is not null then
    return false;
  end if;
  begin
    v_role := auth.jwt() ->> 'role';
  exception when others then
    v_role := null;
  end;
  if coalesce(v_role, '') <> 'service_role' then
    return false;
  end if;
  -- Conflicts refuse; the same pair is idempotent. A rebind is a
  -- repair decision for the identity lane, never a silent overwrite.
  select user_id into v_other_user from public.vault_alias_bindings
   where alias = p_alias;
  if found and v_other_user <> p_user_id then
    return false;
  end if;
  select alias into v_other_alias from public.vault_alias_bindings
   where user_id = p_user_id;
  if found and v_other_alias <> p_alias then
    return false;
  end if;
  -- Write the claim at its source, where reachable, FIRST -- so a
  -- failure here leaves nothing half-written. Zero rows updated
  -- means no such user: refuse.
  v_auth_ok := true;
  if to_regclass('auth.users') is not null then
    begin
      execute 'update auth.users
                  set raw_app_meta_data =
                        coalesce(raw_app_meta_data, ''{}''::jsonb)
                        || jsonb_build_object(''smart_alias'', $1)
                where id = $2'
        using p_alias, p_user_id;
      get diagnostics v_rows = row_count;
      if v_rows = 0 then
        v_auth_ok := false;
      end if;
    exception when others then
      v_auth_ok := false;
    end;
    if not v_auth_ok then
      return false;
    end if;
  end if;
  insert into public.vault_alias_bindings (user_id, alias, provisioned_by)
  values (p_user_id, p_alias, current_role)
  on conflict (user_id) do update
    set updated_at = now();
  return true;
end;
$function$;

create or replace function public.vault_alias_for_user(p_user_id uuid)
returns text
language plpgsql
stable
security definer
set search_path = ''
as $function$
declare
  v_alias text;
  v_role text;
begin
  if public.vault_session_alias() is not null then
    return null;
  end if;
  begin
    v_role := auth.jwt() ->> 'role';
  exception when others then
    v_role := null;
  end;
  if coalesce(v_role, '') <> 'service_role' then
    return null;
  end if;
  select alias into v_alias from public.vault_alias_bindings
   where user_id = p_user_id;
  return v_alias;
end;
$function$;

-- ── S5. The citizen's recorded ask (G-04) ───────────────────────────
-- One row = the citizen, in their own session, saying: this one
-- saved message, this Naya, this job. Written only by the function
-- below; consumed exactly once, by the filing it authorizes.
create table public.vault_saved_message_asks (
  ask_id uuid primary key default gen_random_uuid(),
  vault_id uuid not null references public.citizen_vaults (vault_id),
  owner_alias text not null,
  item_id uuid not null references public.vault_items (item_id),
  grantee_alias text not null,
  purpose text not null,
  state text not null default 'OPEN'
    constraint vault_saved_message_asks_state
      check (state in ('OPEN', 'CONSUMED', 'CANCELLED')),
  consumed_grant_id uuid references public.vault_grants (grant_id),
  created_at timestamptz not null default now(),
  consumed_at timestamptz,
  cancelled_at timestamptz,
  constraint vault_saved_message_asks_shape check (
    (state = 'OPEN' and consumed_grant_id is null
       and consumed_at is null and cancelled_at is null) or
    (state = 'CONSUMED' and consumed_grant_id is not null
       and consumed_at is not null and cancelled_at is null) or
    (state = 'CANCELLED' and cancelled_at is not null
       and consumed_grant_id is null and consumed_at is null)
  )
);

alter table public.vault_saved_message_asks enable row level security;

create policy vault_saved_message_asks_self_select
  on public.vault_saved_message_asks
  for select to authenticated
  using (owner_alias = public.vault_session_alias());

-- S5a. The citizen records the ask. Owner session only -- the
-- session must BE the item's owner; a parameter proves nothing.
create or replace function public.vault_citizen_ask_saved_message(
  p_item_id uuid,
  p_grantee_alias text,
  p_purpose text
)
returns uuid
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_session text := public.vault_session_alias();
  v_item public.vault_items;
  v_ask_id uuid;
begin
  if v_session is null or p_item_id is null
     or p_grantee_alias is null or btrim(p_grantee_alias) = ''
     or p_grantee_alias = v_session
     or p_purpose is null or btrim(p_purpose) = '' then
    return null;
  end if;
  select * into v_item from public.vault_items where item_id = p_item_id;
  if not found or v_item.alias <> v_session
     or v_item.kind <> 'saved_message' then
    return null;
  end if;
  if not exists (
    select 1 from public.citizen_vaults
     where vault_id = v_item.vault_id and kind = 'PERSONAL'
  ) then
    return null;
  end if;
  insert into public.vault_saved_message_asks
    (vault_id, owner_alias, item_id, grantee_alias, purpose)
  values (v_item.vault_id, v_session, p_item_id, p_grantee_alias, p_purpose)
  returning ask_id into v_ask_id;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_item.vault_id, 'GRANT', v_session, jsonb_build_object(
    'transition', 'CITIZEN_ASK_SAVED_MESSAGE', 'ask_id', v_ask_id,
    'item_id', p_item_id, 'grantee_alias', p_grantee_alias,
    'purpose', p_purpose));
  return v_ask_id;
end;
$function$;

-- S5b. The citizen withdraws an unconsumed ask.
create or replace function public.vault_cancel_saved_message_ask(p_ask_id uuid)
returns boolean
language plpgsql
volatile
security definer
set search_path = ''
as $function$
declare
  v_session text := public.vault_session_alias();
  v_ask public.vault_saved_message_asks;
begin
  if v_session is null or p_ask_id is null then
    return false;
  end if;
  select * into v_ask from public.vault_saved_message_asks
   where ask_id = p_ask_id for update;
  if not found or v_ask.owner_alias <> v_session or v_ask.state <> 'OPEN' then
    return false;
  end if;
  update public.vault_saved_message_asks
     set state = 'CANCELLED', cancelled_at = now()
   where ask_id = p_ask_id and state = 'OPEN';
  if not found then
    return false;
  end if;
  insert into public.vault_events (vault_id, event_kind, actor_alias, detail)
  values (v_ask.vault_id, 'GRANT', v_session, jsonb_build_object(
    'transition', 'CITIZEN_ASK_CANCELLED', 'ask_id', p_ask_id,
    'item_id', v_ask.item_id));
  return true;
end;
$function$;

-- ── S6. The grant remembers its origin; the data layer checks it ────
alter table public.vault_grants
  add column saved_message_ask_id uuid
    references public.vault_saved_message_asks (ask_id);

-- No grant item naming a saved message may be seated under a grant
-- that does not carry a consumed citizen ask for that very item and
-- grant. Enforced at the data layer, so no present or future code
-- path can seat what vault_request_read would refuse.
create or replace function public.vault_guard_grant_item_saved_origin()
returns trigger
language plpgsql
set search_path = ''
as $function$
declare
  v_kind text;
  v_ask_id uuid;
begin
  select i.kind into v_kind from public.vault_items i
   where i.item_id = new.item_id;
  if v_kind is distinct from 'saved_message' then
    return new;
  end if;
  select g.saved_message_ask_id into v_ask_id
    from public.vault_grants g where g.grant_id = new.grant_id;
  if v_ask_id is null then
    raise exception using
      errcode = '55000',
      message = 'VAULT_SAVED_MESSAGE_ORIGIN: a saved-message grant item requires a consumed citizen ask (Smart Vault V4 G-04)';
  end if;
  if not exists (
    select 1 from public.vault_saved_message_asks a
     where a.ask_id = v_ask_id and a.item_id = new.item_id
       and a.consumed_grant_id = new.grant_id and a.state = 'CONSUMED'
  ) then
    raise exception using
      errcode = '55000',
      message = 'VAULT_SAVED_MESSAGE_ORIGIN: the grant''s citizen ask does not name this item and grant (Smart Vault V4 G-04)';
  end if;
  return new;
end;
$function$;

drop trigger if exists trg_vault_grant_items_saved_origin
  on public.vault_grant_items;
create trigger trg_vault_grant_items_saved_origin
  before insert or update on public.vault_grant_items
  for each row
  execute function public.vault_guard_grant_item_saved_origin();

-- ── S7. The ask, with the origin lock (replaces V2 S7a) ─────────────
-- The six-argument signature is dropped: a caller still invoking it
-- fails closed with a function-does-not-exist error -- loud,
-- immediate, safe-sided. The body is V2's, verbatim, plus the saved-
-- message origin block and the consumption step (see the delta §4).
drop function if exists public.vault_request_read(uuid[], text, text, text, text, text);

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
  if v_vault_kind is distinct from 'PERSONAL' then
    return null;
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
     where k.citizen_alias = v_owner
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

-- ── S8. THE GATE v2.1 (replaces V2 S8; signature unchanged) ─────────
-- The ONLY change from V2's body: every grant consulted over a
-- saved_message item -- the live match and each ladder branch that
-- joins this item's grant items -- must carry a citizen ask
-- (saved_message_ask_id not null). A grant over a saved message
-- without citizen origin is no lawful grant, and the ladder ends at
-- NO_LIVE_GRANT for it. Everything else is V2, verbatim.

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
     and (v_item.kind <> 'saved_message' or g.saved_message_ask_id is not null)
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

-- ── S9. Posture (the V2 S11 pattern, applied to what's new) ─────────
grant select on public.vault_saved_message_asks to authenticated;
revoke insert, update, delete on public.vault_saved_message_asks
  from public, anon, authenticated;
revoke all on public.vault_saved_message_asks from anon;
-- The service path gets NO direct rights on the citizen-ask table:
-- a service-side insert could fabricate the citizen's origination --
-- the exact forgery the origin lock exists to prevent. The SECURITY
-- DEFINER functions are unaffected (they execute as their owner).
revoke all on public.vault_saved_message_asks from service_role;

revoke all on public.vault_alias_bindings from public, anon, authenticated;
revoke all on public.vault_alias_bindings from service_role;

grant execute on function public.vault_issue_key(text, text) to authenticated;
grant execute on function public.vault_rotate_key(text, text) to authenticated;
grant execute on function public.vault_retire_key(text) to authenticated;
grant execute on function public.vault_list_keys() to authenticated;
grant execute on function public.vault_citizen_ask_saved_message(uuid, text, text) to authenticated;
grant execute on function public.vault_cancel_saved_message_ask(uuid) to authenticated;
grant execute on function public.vault_request_read(uuid[], text, text, text, text, text, uuid) to authenticated;

-- Provisioning: the service path only. The functions' own role +
-- session guard is the enforcement (delta S4); no citizen role is
-- granted a road to them.
grant execute on function public.vault_provision_alias(uuid, text) to service_role;
grant execute on function public.vault_alias_for_user(uuid) to service_role;
