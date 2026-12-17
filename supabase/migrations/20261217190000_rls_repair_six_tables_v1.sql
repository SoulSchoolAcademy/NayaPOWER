-- ═══ 20261217190000_rls_repair_six_tables_v1.sql ═══
-- P0 SECURITY LANE — RLS repair for six production tables.
-- Source of the finding: Naya Tree's 2026-12-17 10-Star Watch report,
-- independently confirmed and extended by the verification seat's live
-- pg_policies read (security-verification-20261217/STEP-1-FINDING-CONFIRMATION.md).
-- Authority: Shawn's order 2026-12-17 — "solve this, fix it."
-- Classification: security-rls-repair-20261217/RETURN-A-COORDINATION-AND-CLASSIFICATION.md
--
-- End state per table:
--   project_intel_items, work_items  — OPERATOR: no anon/authenticated
--     policies or privileges; service_role (bypass) is the only road,
--     plus the PI worker's dedicated read-only role (provisioned by the
--     operator as companion precondition P1 — a role grant, not a policy).
--   connections                      — OWNER+PARTICIPANT: authenticated,
--     own rows; counterparty SELECT; claim = Mail's smart_alias predicate.
--   connection_lists                 — OWNER: authenticated own rows only;
--     the Dec-11 filed owner policies, claim reference corrected to
--     Mail's proven smart_alias shape (see RETURN-A §3).
--   smart_spaces, smart_space_members — OPERATOR: pass2 anon SELECT
--     dropped and revoked; no replacement policies.
-- Smart Mail tables are NOT named anywhere in this file. Their baseline
-- (zero anon anything; five participant policies) must read identical
-- after this migration.
--
-- Apply road: Supabase Management API, isolated branch first
-- (rls-repair-20261217), production only on the captain's authorization.
-- Rollback: rollback.sql filed beside this migration.

begin;

-- ────────────────────────────────────────────────────────────────────
-- 1 · project_intel_items — OPERATOR
-- ────────────────────────────────────────────────────────────────────
drop policy if exists project_intel_items_sel_anon          on public.project_intel_items;
drop policy if exists project_intel_items_ins_anon          on public.project_intel_items;
drop policy if exists project_intel_items_upd_anon          on public.project_intel_items;
drop policy if exists project_intel_items_del_anon          on public.project_intel_items;
drop policy if exists project_intel_items_sel_authenticated on public.project_intel_items;
drop policy if exists project_intel_items_ins_authenticated on public.project_intel_items;
drop policy if exists project_intel_items_upd_authenticated on public.project_intel_items;
drop policy if exists project_intel_items_del_authenticated on public.project_intel_items;
revoke all on public.project_intel_items from anon, authenticated;

-- ────────────────────────────────────────────────────────────────────
-- 2 · work_items — OPERATOR
-- ────────────────────────────────────────────────────────────────────
drop policy if exists work_items_sel_anon          on public.work_items;
drop policy if exists work_items_ins_anon          on public.work_items;
drop policy if exists work_items_upd_anon          on public.work_items;
drop policy if exists work_items_del_anon          on public.work_items;
drop policy if exists work_items_sel_authenticated on public.work_items;
drop policy if exists work_items_ins_authenticated on public.work_items;
drop policy if exists work_items_upd_authenticated on public.work_items;
drop policy if exists work_items_del_authenticated on public.work_items;
revoke all on public.work_items from anon, authenticated;

-- ────────────────────────────────────────────────────────────────────
-- 3 · connections — OWNER + PARTICIPANT (citizen-private)
-- Claim predicate = Smart Mail's, verbatim in shape:
--   COALESCE(auth.jwt()->'app_metadata'->>'smart_alias',
--            auth.jwt()->'user_metadata'->>'smart_alias')
-- ────────────────────────────────────────────────────────────────────
drop policy if exists anon_all_connections on public.connections;
revoke all on public.connections from anon;
grant select, insert, update, delete on public.connections to authenticated;

create policy connections_owner_select on public.connections
  for select to authenticated
  using (
    coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
             auth.jwt() -> 'user_metadata' ->> 'smart_alias') is not null
    and coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                 auth.jwt() -> 'user_metadata' ->> 'smart_alias') <> ''
    and (owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                                auth.jwt() -> 'user_metadata' ->> 'smart_alias')
         or connected_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                                       auth.jwt() -> 'user_metadata' ->> 'smart_alias'))
  );

create policy connections_owner_insert on public.connections
  for insert to authenticated
  with check (
    coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
             auth.jwt() -> 'user_metadata' ->> 'smart_alias') is not null
    and coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                 auth.jwt() -> 'user_metadata' ->> 'smart_alias') <> ''
    and owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                               auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  );

create policy connections_owner_update on public.connections
  for update to authenticated
  using (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  )
  with check (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  );

create policy connections_owner_delete on public.connections
  for delete to authenticated
  using (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  );

-- ────────────────────────────────────────────────────────────────────
-- 4 · connection_lists — OWNER (citizen-private)
-- The Dec-11 filed owner policies (real-source/connection_lists-migration.sql),
-- names kept; claim reference corrected from auth.jwt()->>'alias' to
-- Mail's proven smart_alias predicate (RETURN-A §3).
-- ────────────────────────────────────────────────────────────────────
drop policy if exists anon_all_connection_lists on public.connection_lists;
revoke all on public.connection_lists from anon;
grant select, insert, update, delete on public.connection_lists to authenticated;

create policy connection_lists_owner_select on public.connection_lists
  for select to authenticated
  using (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  );

create policy connection_lists_owner_insert on public.connection_lists
  for insert to authenticated
  with check (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  );

create policy connection_lists_owner_update on public.connection_lists
  for update to authenticated
  using (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  )
  with check (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  );

create policy connection_lists_owner_delete on public.connection_lists
  for delete to authenticated
  using (
    owner_alias = coalesce(auth.jwt() -> 'app_metadata' ->> 'smart_alias',
                           auth.jwt() -> 'user_metadata' ->> 'smart_alias')
  );

-- ────────────────────────────────────────────────────────────────────
-- 5 · smart_spaces — OPERATOR
-- ────────────────────────────────────────────────────────────────────
drop policy if exists pass2_anon_select_smart_spaces on public.smart_spaces;
revoke all on public.smart_spaces from anon;

-- ────────────────────────────────────────────────────────────────────
-- 6 · smart_space_members — OPERATOR
-- ────────────────────────────────────────────────────────────────────
drop policy if exists pass2_anon_select_smart_space_members on public.smart_space_members;
revoke all on public.smart_space_members from anon;

commit;
