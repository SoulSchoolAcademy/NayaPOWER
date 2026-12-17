-- ═══ ROLLBACK for 20261217190000_rls_repair_six_tables_v1.sql ═══
-- Restores the policy + grant state read live by the verification seat on
-- 2026-12-17 (STEP-1-FINDING-CONFIRMATION.md). Policy definitions are
-- reproduced exactly as quoted there (all PERMISSIVE, qual/with_check
-- `true`). Run as one transaction. After running, read back pg_policies
-- and role_table_grants and diff against Step 1 before declaring the
-- rollback complete.
--
-- Grant note (AMENDED 2026-12-17, captain's call ~12:05 MST): as first
-- filed, this rollback restored 43/57 grants against the Stage B
-- pre-migration snapshot (stage-b/prod-grants.json · prod-policies.json):
-- it revoked authenticated DML on connections / connection_lists and
-- never re-granted it, and it re-granted authenticated only DML on
-- project_intel_items / work_items, leaving REFERENCES / TRIGGER /
-- TRUNCATE unrestored — 14 rows, every one in the more-closed
-- direction, verified on the branch in Stage B. The four corrective
-- grants marked AMENDMENT below restore the snapshot EXACTLY: 57/57
-- grants, 25/25 policies, proven by text accounting against the
-- snapshot of record (stage-b/amendment-accounting.py). A rollback is
-- the thing you run under pressure; it restores exactly, not
-- approximately.

begin;

-- ── remove the repair's citizen policies ────────────────────────────
drop policy if exists connections_owner_select    on public.connections;
drop policy if exists connections_owner_insert    on public.connections;
drop policy if exists connections_owner_update    on public.connections;
drop policy if exists connections_owner_delete    on public.connections;
drop policy if exists connection_lists_owner_select on public.connection_lists;
drop policy if exists connection_lists_owner_insert on public.connection_lists;
drop policy if exists connection_lists_owner_update on public.connection_lists;
drop policy if exists connection_lists_owner_delete on public.connection_lists;
revoke select, insert, update, delete on public.connections    from authenticated;
revoke select, insert, update, delete on public.connection_lists from authenticated;

-- ── project_intel_items: restore anon + authenticated sets ─────────
grant delete, insert, references, select, trigger, truncate, update
  on public.project_intel_items to anon;
grant select, insert, update, delete
  on public.project_intel_items to authenticated;
-- AMENDMENT 2026-12-17 (captain's call): corrective grant — see header note.
grant references, trigger, truncate on public.project_intel_items to authenticated;
create policy project_intel_items_sel_anon on public.project_intel_items
  for select to anon using (true);
create policy project_intel_items_ins_anon on public.project_intel_items
  for insert to anon with check (true);
create policy project_intel_items_upd_anon on public.project_intel_items
  for update to anon using (true) with check (true);
create policy project_intel_items_del_anon on public.project_intel_items
  for delete to anon using (true);
create policy project_intel_items_sel_authenticated on public.project_intel_items
  for select to authenticated using (true);
create policy project_intel_items_ins_authenticated on public.project_intel_items
  for insert to authenticated with check (true);
create policy project_intel_items_upd_authenticated on public.project_intel_items
  for update to authenticated using (true) with check (true);
create policy project_intel_items_del_authenticated on public.project_intel_items
  for delete to authenticated using (true);

-- ── work_items: restore anon + authenticated sets ───────────────────
grant delete, insert, references, select, trigger, truncate, update
  on public.work_items to anon;
grant select, insert, update, delete
  on public.work_items to authenticated;
-- AMENDMENT 2026-12-17 (captain's call): corrective grant — see header note.
grant references, trigger, truncate on public.work_items to authenticated;
create policy work_items_sel_anon on public.work_items
  for select to anon using (true);
create policy work_items_ins_anon on public.work_items
  for insert to anon with check (true);
create policy work_items_upd_anon on public.work_items
  for update to anon using (true) with check (true);
create policy work_items_del_anon on public.work_items
  for delete to anon using (true);
create policy work_items_sel_authenticated on public.work_items
  for select to authenticated using (true);
create policy work_items_ins_authenticated on public.work_items
  for insert to authenticated with check (true);
create policy work_items_upd_authenticated on public.work_items
  for update to authenticated using (true) with check (true);
create policy work_items_del_authenticated on public.work_items
  for delete to authenticated using (true);

-- ── connections: restore the single anon ALL policy ─────────────────
grant delete, insert, select, update on public.connections to anon;
-- AMENDMENT 2026-12-17 (captain's call): corrective grant — see header note.
grant select, insert, update, delete on public.connections to authenticated;
create policy anon_all_connections on public.connections
  for all to anon using (true) with check (true);

-- ── connection_lists: restore the single anon ALL policy ────────────
grant delete, insert, references, select, trigger, truncate, update
  on public.connection_lists to anon;
-- AMENDMENT 2026-12-17 (captain's call): corrective grant — see header note.
grant select, insert, update, delete on public.connection_lists to authenticated;
create policy anon_all_connection_lists on public.connection_lists
  for all to anon using (true) with check (true);

-- ── smart_spaces / smart_space_members: restore pass2 anon SELECT ───
grant select on public.smart_spaces to anon;
create policy pass2_anon_select_smart_spaces on public.smart_spaces
  for select to anon using (true);
grant select on public.smart_space_members to anon;
create policy pass2_anon_select_smart_space_members on public.smart_space_members
  for select to anon using (true);

commit;
