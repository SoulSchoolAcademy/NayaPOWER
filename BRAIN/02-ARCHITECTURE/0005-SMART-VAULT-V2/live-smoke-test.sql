-- ═══════════════════════════════════════════════════════════════════
-- SMART VAULT — LIVE PRODUCTION SMOKE TEST (2026-12-19, v3)
-- A full citizen journey against the REAL production machinery:
-- claims plumbing, vault creation, ingest, body store, key issue,
-- the ask -> approve -> read -> spent journey, the saved-message
-- origin lock, key rotation/retirement, the collective steward rule
-- (incl. the member-origin law), prove-my-vault, weekly summary.
-- The journey uses BOTH doors as designed: vault_request_read files
-- the ask (seats the grant); may_read_v2 is the gate that decides
-- and writes the receipt in vault_reads. Receipts are read by
-- set-difference (ids seen before vs after), never by timestamp —
-- the battery's observer rule.
-- Actors are clearly named smoke-* citizens in a pre-launch system;
-- every receipt the journey writes is a TRUE record of a read that
-- really happened, and stays in the append-only ledgers by design.
-- Verdicts land in public.vault_smoke_results (scratch; dropped by
-- the operator after read-out). Run as ONE batch in the SQL editor.
-- ═══════════════════════════════════════════════════════════════════

drop table if exists public.vault_smoke_results;
create table public.vault_smoke_results (
  n int primary key, step text not null, ok boolean not null, detail text
);
create temp table smoke_state (k text primary key, v text);
create temp table smoke_seen (read_id uuid primary key);
-- Steps act under SET ROLE authenticated; the scratch tables must be
-- writable in that costume too (caught in rehearsal, 2026-12-19).
grant all on public.vault_smoke_results to authenticated;
grant all on smoke_state to authenticated;
grant all on smoke_seen to authenticated;

-- ── S01: the sign-in claim plumbing ─────────────────────────────
do $$
declare v text;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  v := public.vault_session_alias();
  insert into public.vault_smoke_results values
    (1, 'S01 claim resolves to the citizen alias', coalesce(v = 'smoke-alice', false),
     'alias=' || coalesce(v, 'NULL'));
  perform set_config('request.jwt.claims', '', false);
  v := public.vault_session_alias();
  insert into public.vault_smoke_results values
    (2, 'S01 no claims means no citizen session', v is null, 'alias=' || coalesce(v, 'NULL'));
exception when others then
  insert into public.vault_smoke_results values (1, 'S01 claims plumbing', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S02: alias provisioning refuses a user that does not exist ──
do $$
declare v boolean;
begin
  perform set_config('request.jwt.claims', '{"role":"service_role"}', false);
  v := public.vault_provision_alias('99999999-9999-9999-9999-999999999999', 'smoke-ghost');
  insert into public.vault_smoke_results values
    (3, 'S02 provisioning a nonexistent user refuses', coalesce(v = false, false),
     'returned=' || coalesce(v::text, 'NULL'));
  perform set_config('request.jwt.claims', '', false);
exception when others then
  insert into public.vault_smoke_results values (3, 'S02 provision refusal', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S03: both citizens create their vaults via the citizen path ─
do $$
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  insert into public.citizen_vaults (vault_id, alias, kind, display_name)
  values ('aaaaaaaa-0000-0000-0000-000000000001', 'smoke-alice', 'PERSONAL', 'Smoke Alice');
  reset role;
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-bob"}}', false);
  set role authenticated;
  insert into public.citizen_vaults (vault_id, alias, kind, display_name)
  values ('bbbbbbbb-0000-0000-0000-000000000001', 'smoke-bob', 'PERSONAL', 'Smoke Bob');
  reset role;
  insert into public.vault_smoke_results values
    (4, 'S03 citizens create their vaults under their own claims', true,
     'alice + bob vault rows inserted under RLS');
exception when others then
  reset role;
  insert into public.vault_smoke_results values (4, 'S03 vault creation', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S04/S05: ingest + the body store ────────────────────────────
do $$
declare v_item uuid; v_hash text; v_body text;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_item := public.vault_ingest_item('smoke-test', 'IB-SMOKE-NOTE-1', 'smart_note',
              'Smoke note one', '{"store":"smoke","content_hash":"hash-smoke-note-1-v1"}'::jsonb,
              'the first smoke note', 'PRIVATE');
  insert into smoke_state values ('note1', v_item::text);
  insert into public.vault_smoke_results values
    (5, 'S04 ingest seats a note in Alice''s vault', v_item is not null,
     'item=' || coalesce(v_item::text, 'NULL'));
  v_item := public.vault_ingest_item('smoke-test', 'IB-SMOKE-NOTE-2', 'smart_note',
              'Smoke note two', '{"store":"smoke","content_hash":"hash-smoke-note-2-v1"}'::jsonb,
              'the second smoke note', 'PRIVATE');
  insert into smoke_state values ('note2', v_item::text);
  v_hash := public.vault_put_body((select v::uuid from smoke_state where k = 'note1'), 'SMOKE BODY ONE');
  v_body := public.vault_open_body((select v::uuid from smoke_state where k = 'note1'));
  insert into public.vault_smoke_results values
    (6, 'S05 body store round-trips and returns its fingerprint',
     coalesce(v_hash is not null and v_body = 'SMOKE BODY ONE', false),
     'hash=' || coalesce(v_hash, 'NULL') || ' body_ok=' || coalesce((v_body = 'SMOKE BODY ONE')::text, 'NULL'));
  reset role;
exception when others then
  reset role;
  insert into public.vault_smoke_results values (5, 'S04/S05 ingest + body', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S06: Alice issues a key for the grantee ─────────────────────
do $$
declare v_key text;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_key := public.vault_issue_key('smoke-naya', 'smoke journey key');
  insert into smoke_state values ('key1', v_key);
  insert into public.vault_smoke_results values
    (7, 'S06 issuing a key returns the raw key exactly once',
     coalesce(v_key is not null and length(v_key) > 10, false),
     'key_len=' || coalesce(length(v_key)::text, 'NULL'));
  reset role;
exception when others then
  reset role;
  insert into public.vault_smoke_results values (7, 'S06 key issue', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S07/S08: the ask seats a PENDING grant; the gate refuses ────
do $$
declare v_g uuid; v_ok boolean; v_dec text; v_reason text; v_status text;
begin
  perform set_config('request.jwt.claims', '', false);
  v_g := public.vault_request_read(
           array[(select v::uuid from smoke_state where k = 'note1')],
           'smoke-naya', (select v from smoke_state where k = 'key1'),
           'smoke-task', 'Smoke test read', 'ONCE', null);
  insert into smoke_state values ('grant1', v_g::text);
  select status into v_status from public.vault_grants where grant_id = v_g;
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_ok := public.may_read_v2((select v::uuid from smoke_state where k = 'note1'),
            'smoke-naya', (select v from smoke_state where k = 'key1'), 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen)
     and item_id = (select v::uuid from smoke_state where k = 'note1')
   limit 1;
  insert into public.vault_smoke_results values
    (8, 'S07 the ask seats a PENDING grant; the gate refuses NO_LIVE_GRANT',
     coalesce(v_g is not null and v_status = 'PENDING' and v_ok = false
              and v_dec = 'DENIED' and v_reason = 'NO_LIVE_GRANT', false),
     'grant=' || coalesce(v_g::text, 'NULL') || ' status=' || coalesce(v_status, 'NULL')
       || ' gate=' || coalesce(v_ok::text, 'NULL')
       || ' decision=' || coalesce(v_dec, 'NULL') || ' reason=' || coalesce(v_reason, 'NULL'));
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_ok := public.may_read_v2((select v::uuid from smoke_state where k = 'note1'),
            'smoke-naya', (select v from smoke_state where k = 'key1'), 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen)
     and item_id = (select v::uuid from smoke_state where k = 'note1')
   limit 1;
  insert into public.vault_smoke_results values
    (9, 'S08 while PENDING, the gate still refuses', coalesce(v_ok = false and v_dec = 'DENIED', false),
     'gate=' || coalesce(v_ok::text, 'NULL') || ' decision=' || coalesce(v_dec, 'NULL')
       || ' reason=' || coalesce(v_reason, 'NULL'));
exception when others then
  insert into public.vault_smoke_results values (8, 'S07/S08 the ask + gate', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S09: a wrong key refuses at the gate ────────────────────────
do $$
declare v_ok boolean; v_dec text; v_reason text;
begin
  perform set_config('request.jwt.claims', '', false);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_ok := public.may_read_v2((select v::uuid from smoke_state where k = 'note1'),
            'smoke-naya', 'not-a-real-key', 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen)
     and item_id = (select v::uuid from smoke_state where k = 'note1')
   limit 1;
  insert into public.vault_smoke_results values
    (10, 'S09 a wrong key refuses at the gate (reason recorded)',
     coalesce(v_ok = false and v_dec = 'DENIED', false),
     'gate=' || coalesce(v_ok::text, 'NULL') || ' decision=' || coalesce(v_dec, 'NULL')
       || ' reason=' || coalesce(v_reason, 'NULL'));
exception when others then
  insert into public.vault_smoke_results values (10, 'S09 wrong key', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S10–S12: approval opens the gate exactly once (ONCE mode) ───
do $$
declare v_ok boolean; v_gate boolean; v_dec text; v_reason text;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_ok := public.vault_approve_grant((select v::uuid from smoke_state where k = 'grant1'), 3600);
  reset role;
  insert into public.vault_smoke_results values
    (11, 'S10 the owner approves the ask', coalesce(v_ok = true, false),
     'returned=' || coalesce(v_ok::text, 'NULL'));
  perform set_config('request.jwt.claims', '', false);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2((select v::uuid from smoke_state where k = 'note1'),
              'smoke-naya', (select v from smoke_state where k = 'key1'), 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen)
     and item_id = (select v::uuid from smoke_state where k = 'note1')
   limit 1;
  insert into public.vault_smoke_results values
    (12, 'S11 the approved read opens at the gate',
     coalesce(v_gate = true and v_dec = 'ALLOWED', false),
     'gate=' || coalesce(v_gate::text, 'NULL') || ' decision=' || coalesce(v_dec, 'NULL')
       || ' reason=' || coalesce(v_reason, 'NULL'));
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2((select v::uuid from smoke_state where k = 'note1'),
              'smoke-naya', (select v from smoke_state where k = 'key1'), 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen)
     and item_id = (select v::uuid from smoke_state where k = 'note1')
   limit 1;
  insert into public.vault_smoke_results values
    (13, 'S12 a ONCE grant is spent after one read',
     coalesce(v_gate = false and v_dec = 'DENIED' and v_reason in ('READ_LIMIT', 'NO_LIVE_GRANT'), false),
     'gate=' || coalesce(v_gate::text, 'NULL') || ' decision=' || coalesce(v_dec, 'NULL')
       || ' reason=' || coalesce(v_reason, 'NULL'));
exception when others then
  reset role;
  insert into public.vault_smoke_results values (11, 'S10-S12 approve + read', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S13–S15: the saved-message origin lock ──────────────────────
do $$
declare v_item uuid; v_ask uuid; v_g uuid; v_gate boolean; v_dec text; v_reason text; v_ok boolean;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_item := public.vault_ingest_item('smoke-test', 'IB-SMOKE-MSG-1', 'saved_message',
              'Smoke saved message', '{"store":"smoke","content_hash":"hash-smoke-msg-1-v1"}'::jsonb,
              'a saved smoke message', 'PRIVATE');
  insert into smoke_state values ('msg1', v_item::text);
  reset role;
  perform set_config('request.jwt.claims', '', false);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2(v_item, 'smoke-naya',
              (select v from smoke_state where k = 'key1'), 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen) and item_id = v_item
   limit 1;
  insert into public.vault_smoke_results values
    (14, 'S13 a saved message refuses without the citizen''s own ask',
     coalesce(v_gate = false and v_dec = 'DENIED', false),
     'gate=' || coalesce(v_gate::text, 'NULL') || ' decision=' || coalesce(v_dec, 'NULL')
       || ' reason=' || coalesce(v_reason, 'NULL'));
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_ask := public.vault_citizen_ask_saved_message(v_item, 'smoke-naya', 'smoke citizen ask');
  insert into smoke_state values ('ask1', v_ask::text);
  insert into public.vault_smoke_results values
    (15, 'S14 the citizen''s own ask is recorded', v_ask is not null,
     'ask=' || coalesce(v_ask::text, 'NULL'));
  reset role;
  perform set_config('request.jwt.claims', '', false);
  v_g := public.vault_request_read(array[v_item], 'smoke-naya',
           (select v from smoke_state where k = 'key1'),
           'smoke-task', 'Smoke message read', 'TASK', v_ask);
  insert into smoke_state values ('grant2', v_g::text);
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_ok := public.vault_approve_grant(v_g, 3600);
  reset role;
  perform set_config('request.jwt.claims', '', false);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2(v_item, 'smoke-naya',
              (select v from smoke_state where k = 'key1'), 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen) and item_id = v_item
   limit 1;
  insert into public.vault_smoke_results values
    (16, 'S15 with the citizen''s ask + approval, the saved message opens',
     coalesce(v_ok = true and v_gate = true and v_dec = 'ALLOWED', false),
     'approved=' || coalesce(v_ok::text, 'NULL') || ' gate=' || coalesce(v_gate::text, 'NULL')
       || ' decision=' || coalesce(v_dec, 'NULL') || ' reason=' || coalesce(v_reason, 'NULL'));
exception when others then
  reset role;
  insert into public.vault_smoke_results values (14, 'S13-S15 saved message', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S16/S17: key lifecycle — list, rotate, retire ───────────────
do $$
declare v_key2 text; v_ok boolean; v_gate boolean; v_dec text; v_reason text; v_n int;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  select count(*) into v_n from public.vault_list_keys();
  v_key2 := public.vault_rotate_key('smoke-naya', 'smoke journey key (rotated)');
  insert into smoke_state values ('key2', v_key2);
  v_ok := public.vault_retire_key('smoke-naya');
  reset role;
  insert into public.vault_smoke_results values
    (17, 'S16 keys list, rotate to a fresh key, and retire',
     coalesce(v_n >= 1 and v_key2 is not null
              and v_key2 <> (select v from smoke_state where k = 'key1') and v_ok = true, false),
     'listed=' || coalesce(v_n::text, 'NULL') || ' retired=' || coalesce(v_ok::text, 'NULL'));
  perform set_config('request.jwt.claims', '', false);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2((select v::uuid from smoke_state where k = 'note2'),
              'smoke-naya', v_key2, 'smoke-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen)
     and item_id = (select v::uuid from smoke_state where k = 'note2')
   limit 1;
  insert into public.vault_smoke_results values
    (18, 'S17 a retired key refuses as BAD_KEY',
     coalesce(v_gate = false and v_dec = 'DENIED' and v_reason = 'BAD_KEY', false),
     'gate=' || coalesce(v_gate::text, 'NULL') || ' decision=' || coalesce(v_dec, 'NULL')
       || ' reason=' || coalesce(v_reason, 'NULL'));
exception when others then
  reset role;
  insert into public.vault_smoke_results values (17, 'S16/S17 key lifecycle', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S18: the collective — steward rule end to end ───────────────
do $$
declare v_ok boolean; v_item uuid; v_key text; v_g uuid; v_gate boolean; v_dec text; v_reason text;
begin
  insert into public.citizen_vaults (vault_id, alias, kind, display_name)
  values ('cccccccc-0000-0000-0000-000000000001', 'smoke-team', 'COLLECTIVE', 'Smoke Team');
  -- Registration is a service-path act (host registers, names the steward).
  perform set_config('request.jwt.claims', '{"role":"service_role"}', false);
  v_ok := public.vault_collective_register('cccccccc-0000-0000-0000-000000000001', 'smoke-alice');
  insert into public.vault_smoke_results values
    (19, 'S18 the collective registers with its steward (service path)',
     coalesce(v_ok = true, false), 'returned=' || coalesce(v_ok::text, 'NULL'));
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_ok := public.vault_collective_set_member('cccccccc-0000-0000-0000-000000000001', 'smoke-bob', 'ADMIN');
  insert into public.vault_smoke_results values
    (20, 'S18 the steward seats Bob as admin', coalesce(v_ok = true, false),
     'returned=' || coalesce(v_ok::text, 'NULL'));
  reset role;
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-bob"}}', false);
  set role authenticated;
  v_item := public.vault_collective_create_item('cccccccc-0000-0000-0000-000000000001',
              'IB-SMOKE-TEAM-1', 'smart_note', 'Smoke team plan',
              '{"content_hash":"hash-smoke-team-v1","store":"smoke","body":"TEAM PLAN"}'::jsonb, 'PRIVATE');
  insert into smoke_state values ('teamitem', v_item::text);
  v_key := public.vault_issue_key('smoke-naya', 'smoke team key');
  insert into smoke_state values ('teamkey', v_key);
  reset role;
  insert into public.vault_smoke_results values
    (21, 'S18 a member creates group content; an admin issues its key',
     coalesce(v_item is not null and v_key is not null, false),
     'item=' || coalesce(v_item::text, 'NULL'));
  perform set_config('request.jwt.claims', '', false);
  v_g := public.vault_request_read(array[v_item], 'smoke-naya', v_key,
           'smoke-team-task', 'Plan with the smoke team', 'TASK', null);
  insert into smoke_state values ('grant3', v_g::text);
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_ok := public.vault_approve_grant(v_g, 3600);
  reset role;
  perform set_config('request.jwt.claims', '', false);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2(v_item, 'smoke-naya', v_key, 'smoke-team-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen) and item_id = v_item
   limit 1;
  insert into public.vault_smoke_results values
    (22, 'S18 group content opens on the steward''s approval',
     coalesce(v_ok = true and v_gate = true and v_dec = 'ALLOWED', false),
     'approved=' || coalesce(v_ok::text, 'NULL') || ' gate=' || coalesce(v_gate::text, 'NULL')
       || ' decision=' || coalesce(v_dec, 'NULL') || ' reason=' || coalesce(v_reason, 'NULL'));
exception when others then
  reset role;
  insert into public.vault_smoke_results values (19, 'S18 collective journey', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S19: member-origin content — only the contributor's yes ─────
do $$
declare v_item uuid; v_contrib uuid; v_g uuid; v_key text; v_ok boolean;
        v_gate boolean; v_dec text; v_reason text;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-bob"}}', false);
  set role authenticated;
  v_item := public.vault_ingest_item('smoke-test', 'IB-SMOKE-BOB-1', 'smart_note',
              'Bob private note', '{"store":"smoke","content_hash":"hash-smoke-bob-1-v1"}'::jsonb,
              'bob own note', 'PRIVATE');
  insert into smoke_state values ('bobnote', v_item::text);
  v_contrib := public.vault_collective_contribute_item(v_item,
                 'cccccccc-0000-0000-0000-000000000001', 'IB-SMOKE-CONTRIB-1');
  insert into smoke_state values ('contrib', v_contrib::text);
  insert into public.vault_smoke_results values
    (23, 'S19 Bob contributes his own note to the team vault', v_contrib is not null,
     'contributed_item=' || coalesce(v_contrib::text, 'NULL'));
  reset role;
  -- The collective road refuses the ask over member-origin content.
  perform set_config('request.jwt.claims', '', false);
  v_g := public.vault_request_read(array[v_contrib], 'smoke-naya',
           (select v from smoke_state where k = 'teamkey'),
           'smoke-team-task', 'Read the contributed note', 'TASK', null);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2(v_contrib, 'smoke-naya',
             (select v from smoke_state where k = 'teamkey'), 'smoke-team-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen) and item_id = v_contrib
   limit 1;
  insert into public.vault_smoke_results values
    (24, 'S19 the collective road cannot open a member''s own content',
     coalesce(v_g is null and v_gate = false and v_dec = 'DENIED', false),
     'ask_returned=' || coalesce(v_g::text, 'NULL')
       || ' gate=' || coalesce(v_gate::text, 'NULL')
       || ' decision=' || coalesce(v_dec, 'NULL') || ' reason=' || coalesce(v_reason, 'NULL'));
  -- The contributor's own yes, over the original, on the personal road.
  -- Bob already holds a key row for this grantee (issued as team admin
  -- in S18): issue is first-issuance only, so the road is rotation —
  -- fresh raw material for the same citizen-grantee pair.
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-bob"}}', false);
  set role authenticated;
  v_key := public.vault_rotate_key('smoke-naya', 'bob personal key');
  reset role;
  perform set_config('request.jwt.claims', '', false);
  v_g := public.vault_request_read(array[v_item], 'smoke-naya', v_key,
           'smoke-bob-task', 'Bob shares his own note', 'TASK', null);
  insert into smoke_state values ('grant5', v_g::text);
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-bob"}}', false);
  set role authenticated;
  v_ok := public.vault_approve_grant(v_g, 3600);
  reset role;
  perform set_config('request.jwt.claims', '', false);
  insert into smoke_seen select read_id from public.vault_reads on conflict do nothing;
  v_gate := public.may_read_v2(v_item, 'smoke-naya', v_key, 'smoke-bob-task');
  select decision, deny_reason into v_dec, v_reason
    from public.vault_reads
   where read_id not in (select read_id from smoke_seen) and item_id = v_item
   limit 1;
  insert into public.vault_smoke_results values
    (25, 'S19 the contributor''s own yes opens the original',
     coalesce(v_g is not null and v_ok = true and v_gate = true and v_dec = 'ALLOWED', false),
     'ask=' || coalesce(v_g::text, 'NULL')
       || ' contributor_approve=' || coalesce(v_ok::text, 'NULL')
       || ' gate=' || coalesce(v_gate::text, 'NULL')
       || ' decision=' || coalesce(v_dec, 'NULL') || ' reason=' || coalesce(v_reason, 'NULL'));
exception when others then
  reset role;
  insert into public.vault_smoke_results values (23, 'S19 member-origin rule', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S20: prove my vault + the weekly summary ────────────────────
do $$
declare v_att uuid; v_sum jsonb; v_n int; v_cnt int;
begin
  perform set_config('request.jwt.claims',
    '{"role":"authenticated","app_metadata":{"smart_alias":"smoke-alice"}}', false);
  set role authenticated;
  v_att := public.vault_prove_my_vault();
  v_sum := public.vault_weekly_summary();
  reset role;
  select count(*) into v_n from public.vault_attestations
   where vault_id = 'aaaaaaaa-0000-0000-0000-000000000001';
  insert into public.vault_smoke_results values
    (26, 'S20 prove-my-vault writes a server attestation',
     coalesce(v_att is not null and v_n >= 1, false),
     'attestation=' || coalesce(v_att::text, 'NULL') || ' rows=' || coalesce(v_n::text, 'NULL'));
  insert into public.vault_smoke_results values
    (27, 'S20 the weekly summary computes for the citizen', v_sum is not null,
     'summary_is_jsonb=' || coalesce((v_sum is not null)::text, 'NULL'));
  perform set_config('request.jwt.claims', '', false);
  v_cnt := public.vault_enqueue_weekly_summaries();
  insert into public.vault_smoke_results values
    (28, 'S20 the weekly summary enqueue runs', v_cnt is not null,
     'enqueued_or_existing=' || coalesce(v_cnt::text, 'NULL'));
exception when others then
  reset role;
  insert into public.vault_smoke_results values (26, 'S20 attestation + summary', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S21: receipts integrity — exactly one ALLOWED read of note 1 ─
do $$
declare v_allowed int; v_total int;
begin
  select count(*) filter (where decision = 'ALLOWED'), count(*) into v_allowed, v_total
    from public.vault_reads
   where item_id = (select v::uuid from smoke_state where k = 'note1');
  insert into public.vault_smoke_results values
    (29, 'S21 the ledger tells the truth: note 1 opened exactly once',
     coalesce(v_allowed = 1, false),
     'allowed=' || coalesce(v_allowed::text, 'NULL') || ' total_receipts=' || coalesce(v_total::text, 'NULL'));
exception when others then
  insert into public.vault_smoke_results values (29, 'S21 receipts integrity', false, 'ERROR ' || sqlerrm);
end $$;

-- ── S22: scheduling census (informational) ──────────────────────
do $$
declare v_ext boolean; v_jobs text;
begin
  select exists (select 1 from pg_extension where extname = 'pg_cron') into v_ext;
  if v_ext then
    select string_agg(jobname || ' @ ' || schedule || ' active=' || active::text, '; ')
      into v_jobs from cron.job
     where jobname ilike '%vault%' or jobname ilike '%summar%' or command ilike '%vault%';
  end if;
  insert into public.vault_smoke_results values
    (30, 'S22 scheduling census (informational)', true,
     'pg_cron_installed=' || v_ext::text || ' vault_jobs=' || coalesce(v_jobs, 'none'));
exception when others then
  insert into public.vault_smoke_results values (30, 'S22 scheduling census', true, 'ERROR ' || sqlerrm);
end $$;

select n, step, ok, detail from public.vault_smoke_results order by n;
select 'SMOKE_TOTALS' as marker, count(*) as steps,
       count(*) filter (where ok) as passed,
       count(*) filter (where not ok) as failed
  from public.vault_smoke_results;
