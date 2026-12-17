-- ═══ ROLLBACK for 20261217190000_rls_repair_six_tables_v1.sql ═══
-- Restores the policy + grant state read live by the verification seat on
-- 2026-12-17 (STEP-1-FINDING-CONFIRMATION.md). Policy definitions are
-- reproduced exactly as quoted there (all PERMISSIVE, qual/with_check
-- `true`). Run as one transaction. After running, read back pg_policies
-- and role_table_grants and diff against Step 1 before declaring the
-- rollback complete.
--
-- Grant note: the Step-1 read enumerated anon privileges per table in
-- full. The `authenticated` privilege set on the two operator tables was
-- not enumerated in that read (their policies were); the rollback
-- re-grants authenticated the same DML set the policies imply
-- (SELECT/INSERT/UPDATE/DELETE). On the isolated branch, verify the
-- restored grant set against a pre-migration snapshot taken in the same
-- pass (Stage B procedure) — that snapshot, not this note, is the proof.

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
create policy anon_all_connections on public.connections
  for all to anon using (true) with check (true);

-- ── connection_lists: restore the single anon ALL policy ────────────
grant delete, insert, references, select, trigger, truncate, update
  on public.connection_lists to anon;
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
