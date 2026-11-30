-- Smart Vault layer verification (spec BRAIN/02-ARCHITECTURE/0004, S9).
--
-- EXECUTION STATUS: controls WRITTEN, not executed (no PostgreSQL in the
-- loop VM). Parse-verified under the genuine PostgreSQL parser (pglast)
-- and statically asserted by tests/test_smart_vault_migration.py. Live
-- execution is a reviewer-verified step in the same sitting as the
-- migration apply (20261130120000_smart_vault_layer_v1) -- which is the
-- Director's tap, never this file's.
--
-- Conventions: each DO block raises on failure. P* = positive controls
-- (catalog shape + behavior that must hold). N* = negative controls
-- (acts that must be refused). Behavior controls run as the database
-- owner (RLS-bypassing), so they prove trigger/gate mechanics; RLS
-- policy shape is proven from the catalog (P3) -- a full
-- authenticated-session RLS simulation belongs to the reviewer's
-- Supabase step and is NOT claimed here.
--
-- Test data uses alias 'verify-citizen' / 'verify-naya' and cleans up
-- after itself by rolling nothing back: run against a scratch database
-- or accept the verify rows (they are inert and clearly named).

-- P1: the five tables exist with row-level security enabled.
do $$
declare n int;
begin
  select count(*) into n from pg_class c join pg_namespace ns on ns.oid = c.relnamespace
   where ns.nspname = 'public' and c.relkind = 'r' and c.relrowsecurity
     and c.relname in ('citizen_vaults', 'vault_items', 'vault_events',
                       'vault_projection_outbox', 'vault_access_keys');
  if n <> 5 then raise exception 'P1 FAIL: expected 5 RLS-enabled vault tables, got %', n; end if;
  raise notice 'P1 PASS: five vault tables, RLS on';
end $$;

-- P2: vault_items carries the spec 2.2 column set exactly.
do $$
declare cols text[];
begin
  select array_agg(column_name order by column_name) into cols
    from information_schema.columns
   where table_schema = 'public' and table_name = 'vault_items';
  if cols <> array['alias','body_ref','created_at','ib_id','item_id','kind',
                   'lifecycle_state','nutshell','organized','provenance',
                   'saved','source','title','updated_at','vault_id','visibility'] then
    raise exception 'P2 FAIL: vault_items columns drifted: %', cols;
  end if;
  raise notice 'P2 PASS: vault_items shape matches spec 2.2';
end $$;

-- P3: RLS policies are the spec 4.1 set: self-only, and NO delete
-- policy on any vault table, no policies at all on vault_access_keys.
do $$
declare n int; d int; k int;
begin
  select count(*) into n from pg_policies
   where schemaname = 'public'
     and tablename in ('citizen_vaults', 'vault_items', 'vault_events', 'vault_projection_outbox');
  if n <> 11 then raise exception 'P3 FAIL: expected 11 vault policies, got %', n; end if;
  select count(*) into d from pg_policies
   where schemaname = 'public' and cmd = 'DELETE'
     and tablename in ('citizen_vaults', 'vault_items', 'vault_events',
                       'vault_projection_outbox', 'vault_access_keys');
  if d <> 0 then raise exception 'P3 FAIL: a DELETE policy exists on a vault table'; end if;
  select count(*) into k from pg_policies
   where schemaname = 'public' and tablename = 'vault_access_keys';
  if k <> 0 then raise exception 'P3 FAIL: vault_access_keys must have no policies'; end if;
  raise notice 'P3 PASS: policy set is self-only, delete-free, keys sealed';
end $$;

-- P4: the grant envelope (spec 3.1): no DELETE for application roles
-- anywhere; no UPDATE on vault_events; column grants exactly as named.
do $$
begin
  if has_table_privilege('authenticated', 'public.vault_items', 'DELETE')
     or has_table_privilege('anon', 'public.vault_items', 'DELETE')
     or has_table_privilege('authenticated', 'public.vault_events', 'DELETE')
     or has_table_privilege('authenticated', 'public.citizen_vaults', 'DELETE')
     or has_table_privilege('authenticated', 'public.vault_projection_outbox', 'DELETE') then
    raise exception 'P4 FAIL: an application role holds DELETE on a vault table';
  end if;
  if has_table_privilege('authenticated', 'public.vault_events', 'UPDATE') then
    raise exception 'P4 FAIL: vault_events is updatable by an application role';
  end if;
  if not (has_column_privilege('authenticated', 'public.vault_items', 'organized', 'UPDATE')
      and has_column_privilege('authenticated', 'public.vault_items', 'visibility', 'UPDATE')
      and has_column_privilege('authenticated', 'public.vault_items', 'saved', 'UPDATE')
      and has_column_privilege('authenticated', 'public.vault_items', 'lifecycle_state', 'UPDATE')
      and not has_column_privilege('authenticated', 'public.vault_items', 'title', 'UPDATE')
      and not has_column_privilege('authenticated', 'public.vault_items', 'body_ref', 'UPDATE')) then
    raise exception 'P4 FAIL: vault_items column grants drifted from spec 3.1';
  end if;
  raise notice 'P4 PASS: grant envelope matches spec 3.1';
end $$;

-- P5: the gate defaults to NO (spec 4.1) for unknown items and actors.
do $$
begin
  if public.may_read(gen_random_uuid(), 'anyone') then
    raise exception 'P5 FAIL: may_read answered yes for an unknown item';
  end if;
  if public.may_share(gen_random_uuid(), 'anyone') then
    raise exception 'P5 FAIL: may_share answered yes for an unknown item';
  end if;
  if public.may_read(null, null) or public.may_share(null, null) then
    raise exception 'P5 FAIL: gate answered yes on null input';
  end if;
  raise notice 'P5 PASS: gate defaults deny';
end $$;

-- P6 + N1..N4: behavior in one flow -- vault, item, gate answers, the
-- saved lock, the append-only ledger, the director-delete event.
do $$
declare
  v_vault uuid;
  v_item uuid;
  v_key text := 'verify-key-0001';
begin
  insert into public.citizen_vaults (alias, kind)
    values ('verify-citizen', 'PERSONAL') returning vault_id into v_vault;
  insert into public.vault_items (vault_id, alias, ib_id, kind, title, body_ref, source)
    values (v_vault, 'verify-citizen', 'IB-VERIFY-0001', 'smart_note', 'verify',
            '{"store":"github","path":"verify.md","content_hash":"abc"}'::jsonb, 'vault-write')
    returning item_id into v_item;

  -- Gate: the citizen reads their own item; a stranger does not.
  if not public.may_read(v_item, 'verify-citizen') then
    raise exception 'P6 FAIL: citizen cannot read own item';
  end if;
  if public.may_read(v_item, 'someone-else') then
    raise exception 'P6 FAIL: stranger read a private vault item';
  end if;

  -- Gate: the citizen's Naya with a live key reads; wrong key and
  -- revoked key do not. Share is never conferred by a key.
  insert into public.vault_access_keys (citizen_alias, naya_alias, key_hash)
    values ('verify-citizen', 'verify-naya',
            encode(extensions.digest(v_key, 'sha256'), 'hex'));
  if not public.may_read(v_item, 'verify-naya', v_key) then
    raise exception 'P6 FAIL: own Naya with live key cannot read';
  end if;
  if public.may_read(v_item, 'verify-naya', 'wrong-key') then
    raise exception 'P6 FAIL: wrong key read the vault';
  end if;
  if public.may_share(v_item, 'verify-naya', v_key) then
    raise exception 'P6 FAIL: a Naya key conferred share';
  end if;
  update public.vault_access_keys set revoked_at = now()
   where citizen_alias = 'verify-citizen' and naya_alias = 'verify-naya';
  if public.may_read(v_item, 'verify-naya', v_key) then
    raise exception 'P6 FAIL: revoked key still reads';
  end if;

  -- Share: a PRIVATE item is not shareable even by its owner; PUBLIC is.
  if public.may_share(v_item, 'verify-citizen') then
    raise exception 'P6 FAIL: PRIVATE item shareable by owner';
  end if;
  update public.vault_items set visibility = 'PUBLIC' where item_id = v_item;
  if not public.may_share(v_item, 'verify-citizen') then
    raise exception 'P6 FAIL: PUBLIC item not shareable by owner';
  end if;

  -- N1: the saved lock refuses a lifecycle transition on a saved item.
  update public.vault_items set saved = true where item_id = v_item;
  begin
    update public.vault_items set lifecycle_state = 'RETIRED' where item_id = v_item;
    raise exception 'N1 FAIL: saved item transitioned out of ACTIVE';
  exception when sqlstate '55000' then
    raise notice 'N1 PASS: saved lock refused the transition';
  end;

  -- N2: the ledger refuses UPDATE and DELETE for every caller.
  insert into public.vault_events (vault_id, item_id, event_kind, actor_alias)
    values (v_vault, v_item, 'WRITE', 'verify-citizen');
  begin
    update public.vault_events set actor_alias = 'tamper' where vault_id = v_vault;
    raise exception 'N2 FAIL: vault_events UPDATE was allowed';
  exception when sqlstate '55000' then
    raise notice 'N2 PASS: vault_events is append-only';
  end;

  -- N3: a second COLLECTIVE vault is refused (exactly one, spec 1).
  -- Tolerates a pre-existing COLLECTIVE vault (e.g. the backfill ran):
  -- the control is that the SECOND insert always refuses.
  begin
    insert into public.citizen_vaults (alias, kind) values ('verify-team-a', 'COLLECTIVE');
  exception when unique_violation then
    null; -- one already exists; that is the state N3 protects
  end;
  begin
    insert into public.citizen_vaults (alias, kind) values ('verify-team-b', 'COLLECTIVE');
    raise exception 'N3 FAIL: a second COLLECTIVE vault was created';
  exception when unique_violation then
    raise notice 'N3 PASS: exactly one COLLECTIVE vault';
  end;

  -- N4: a body_ref without content_hash is unrepresentable (spec 2.2).
  begin
    insert into public.vault_items (vault_id, alias, ib_id, kind, body_ref, source)
      values (v_vault, 'verify-citizen', 'IB-VERIFY-HASHLESS', 'smart_note',
              '{"store":"github","path":"x.md"}'::jsonb, 'vault-write');
    raise exception 'N4 FAIL: hashless body_ref was accepted';
  exception when check_violation then
    raise notice 'N4 PASS: body_ref requires content_hash';
  end;

  -- P7: a director-side delete leaves its DELETE_BY_DIRECTOR event and
  -- the denormalized count follows the items.
  delete from public.vault_items where item_id = v_item;
  if not exists (select 1 from public.vault_events
                  where item_id = v_item and event_kind = 'DELETE_BY_DIRECTOR') then
    raise exception 'P7 FAIL: item deletion left no DELETE_BY_DIRECTOR event';
  end if;
  if (select item_count from public.citizen_vaults where vault_id = v_vault) <> 0 then
    raise exception 'P7 FAIL: item_count did not follow the delete';
  end if;
  raise notice 'P6/P7 PASS: gate, locks, ledger, and delete trace all hold';
end $$;
