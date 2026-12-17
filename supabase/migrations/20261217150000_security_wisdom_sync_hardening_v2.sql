-- ═══════════════════════════════════════════════════════════════════════════
-- WISDOM SYNC — SECURITY HARDENING v2 (2026-12-17)
-- P0 security closure lane (board #2823); accountable owner: Naya Resolve.
--
-- WHY THIS FILE EXISTS — live state, verified read-only 2026-12-17:
--   * 20261216130000 (v1) and 20261216140000 (fix) were applied live
--     2026-12-16 UNHARDENED. The fix-version composer carries no privacy
--     filter and no grant revokes.
--   * 20261217120000 (per-citizen reports, Shawn-directed 2026-12-17) was
--     applied live the same day: citizen_alias exists, standing rows are
--     seated 'nayanet', and the live composer is the per-citizen version.
--     Its PERSONAL leg is correct (a citizen's own items, incl. PRIVATE,
--     compose into that citizen's own report, which anon cannot read).
--     Its COLLECTIVE leg, however, reads the shelf with NO privacy
--     filter — PRIVATE note bodies compose into the collective-seat
--     report, which the anon policy ("reports collective seat is
--     publicly readable", citizen_alias = 'nayanet') makes world-
--     readable through PostgREST and the Daily Reports worker.
--   * Proven live (read-only, counts only): shelf = 1 item, PRIVATE,
--     already composed into DIR-NAYANET-2026-12-16; that report row is
--     anon-visible today (63 anon-countable rows incl. the sync-owned
--     one). Anon also holds write-class grants on the reports table
--     (incl. TRUNCATE, which RLS does not govern) and PUBLIC EXECUTE on
--     compose_daily_reports(date) — anon can trigger composition for
--     any date via RPC, and pg_cron would keep composing nightly.
--
-- RELATION TO PR #3562 (Naya 5, Safety): her evidence and her hardening
-- sections are adopted here. Her forward fix (20261217040000) is NOT
-- applied by this lane: it predates the per-citizen landing, and its
-- composer replacement would delete the per-citizen leg Shawn directed
-- hours later. This file is the reconciled operative fix — per-citizen
-- composer preserved verbatim, privacy filter added to the COLLECTIVE
-- leg only, plus her revokes, grants and remediation (adapted to the
-- citizen_alias shape, and completed so remediated PRIVATE items can
-- still reach their owner's personal report).
--
-- WHAT THIS FILE DOES (production write — Shawn's gate, via the apply
-- handoff; nothing here is applied by the filing of this migration):
--   1. compose_daily_reports: per-citizen version with
--      privacy_state <> 'PRIVATE' on EVERY collective-leg shelf read
--      (aggregate, all three compose branches, and the marker update).
--      Private notes are never composed into the collective report.
--      The personal leg is byte-identical to 20261217120000.
--   2. EXECUTE on the composer and both trigger functions revoked from
--      public/anon/authenticated; composer EXECUTE granted to
--      service_role only. pg_cron (owner context) is unaffected.
--   3. Fail-closed grants: shelf — revoke all from public/anon,
--      authenticated SELECT (owner policy still scopes rows),
--      service_role all. Reports — anon/public/authenticated lose
--      write-class grants (INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/
--      TRIGGER). PUBLIC is named because a grant TO public flows to
--      anon; revoking anon alone would not close a PUBLIC grant.
--   4. Remediation: collective-seat reports composed from a PRIVATE
--      item are deleted; their non-PRIVATE items are unmarked for a
--      clean recompose; their PRIVATE items are then unmarked too, so
--      the personal leg can still deliver them to their owner (the
--      collective leg will never take them — section 1).
--
-- ROLLBACK (SQL Editor): re-apply 20261217120000 (restores the prior
-- composer and policy); re-grant execute on the three functions to
-- public; re-grant write-class on hub_daily_intelligence_reports to
-- anon. Deleted contaminated reports are NOT restored by rollback —
-- they contained private note bodies and must stay deleted; a clean
-- recompose regenerates the collective report from non-PRIVATE items.
-- ═══════════════════════════════════════════════════════════════════════════

-- ── 1. Composer: per-citizen version + privacy filter on the collective leg
create or replace function public.compose_daily_reports(p_date date)
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare
  r_owner   record;
  r_item    record;
  v_body    text;
  v_lessons text;
  v_head    text;
  v_rid     text;
  v_existing record;
  v_count   integer := 0;
  v_waiting integer := 0;
  v_total   integer := 0;
begin
  -- Count what is waiting to be composed for this date.
  select count(*) into v_waiting
    from public.wisdom_today_items
   where note_date = p_date and composed_report_id is null;
  if v_waiting = 0 then
    return 0;
  end if;

  -- ── THE PERSONAL LEG (the product) — unchanged from 20261217120000 ──
  -- One report per citizen, from that citizen's own uncomposed items
  -- only, seated under their own account. Owners with no identity at
  -- all are skipped here; their items join the collective below.
  for r_owner in
    select coalesce(owner_alias, member_id::text) as owner_key
      from public.wisdom_today_items
     where note_date = p_date and composed_report_id is null
       and coalesce(owner_alias, member_id::text) is not null
     group by coalesce(owner_alias, member_id::text)
  loop
    v_body := '';
    v_lessons := '';
    v_head := null;
    v_count := 0;
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date and composed_report_id is null
         and coalesce(owner_alias, member_id::text) = r_owner.owner_key
       order by source_created_at asc
    loop
      if v_head is null then
        v_head := coalesce(r_item.nutshell, r_item.subject, 'The day, distilled.');
      end if;
      v_lessons := v_lessons || '- ' || coalesce(r_item.nutshell, r_item.subject, '(note)') || E'\n';
      v_body := v_body || E'\n## ' || coalesce(r_item.subject, 'Note') || E'\n\n'
             || coalesce(r_item.body, r_item.nutshell, '') || E'\n';
      v_count := v_count + 1;
    end loop;

    if v_count > 0 then
      v_rid := 'DIR-' || upper(regexp_replace(r_owner.owner_key, '[^a-zA-Z0-9]+', '-', 'g'))
               || '-' || to_char(p_date, 'YYYY-MM-DD');
      if not exists (select 1 from public.hub_daily_intelligence_reports where report_id = v_rid) then
        insert into public.hub_daily_intelligence_reports
          (report_date, report_id, citizen_alias, headline, lessons_summary, body_md, source_path)
        values (
          p_date, v_rid, r_owner.owner_key, v_head,
          '## THE DAY''S NOTES' || E'\n\n' || v_lessons,
          '# Daily Intelligence Report — ' || to_char(p_date, 'YYYY-MM-DD') || E'\n\n'
          || '## IN A NUTSHELL' || E'\n\n' || v_head || E'\n'
          || v_body,
          'supabase:public.wisdom_today_items');
      end if;
      update public.wisdom_today_items
         set composed_report_id = v_rid
       where note_date = p_date and composed_report_id is null
         and coalesce(owner_alias, member_id::text) = r_owner.owner_key;
      v_total := v_total + v_count;
    end if;
  end loop;

  -- ── THE COLLECTIVE LEG — the fix version's three branches, scoped to
  --    the system's own seat, with the privacy filter on EVERY read:
  --    PRIVATE items are never composed into the public report. ──
  select string_agg('- ' || coalesce(nutshell, subject, '(note)'), E'\n' order by source_created_at),
         (array_agg(coalesce(nutshell, subject) order by source_created_at))[1]
    into v_lessons, v_head
    from public.wisdom_today_items
   where note_date = p_date and privacy_state <> 'PRIVATE';

  v_rid := 'DIR-NAYANET-' || to_char(p_date, 'YYYY-MM-DD');

  select report_id, source_path into v_existing
    from public.hub_daily_intelligence_reports
   where report_date = p_date and citizen_alias = 'nayanet';

  if not found then
    v_body := '# Daily Intelligence Report — ' || to_char(p_date, 'YYYY-MM-DD') || E'\n\n'
           || '## IN A NUTSHELL' || E'\n\n' || coalesce(v_head, '') || E'\n';
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date and privacy_state <> 'PRIVATE'
       order by source_created_at asc
    loop
      v_body := v_body || E'\n## ' || coalesce(r_item.subject, 'Note') || E'\n\n'
             || coalesce(r_item.body, r_item.nutshell, '') || E'\n';
    end loop;
    insert into public.hub_daily_intelligence_reports
      (report_date, report_id, citizen_alias, headline, lessons_summary, body_md, source_path)
    values (
      p_date, v_rid, 'nayanet', coalesce(v_head, 'The system''s day, distilled.'),
      '## THE SYSTEM''S NOTES TODAY' || E'\n\n' || coalesce(v_lessons, ''),
      v_body,
      'supabase:public.wisdom_today_items');
  elsif v_existing.source_path = 'supabase:public.wisdom_today_items' then
    -- Our own report: rebuild it from the day's non-PRIVATE shelf
    -- (idempotent).
    v_body := '# Daily Intelligence Report — ' || to_char(p_date, 'YYYY-MM-DD') || E'\n\n'
           || '## IN A NUTSHELL' || E'\n\n' || coalesce(v_head, '') || E'\n';
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date and privacy_state <> 'PRIVATE'
       order by source_created_at asc
    loop
      v_body := v_body || E'\n## ' || coalesce(r_item.subject, 'Note') || E'\n\n'
             || coalesce(r_item.body, r_item.nutshell, '') || E'\n';
    end loop;
    update public.hub_daily_intelligence_reports
       set headline = coalesce(v_head, headline),
           lessons_summary = '## THE SYSTEM''S NOTES TODAY' || E'\n\n' || coalesce(v_lessons, ''),
           body_md = v_body,
           updated_at = now()
     where report_date = p_date and citizen_alias = 'nayanet';
    v_rid := v_existing.report_id;
  else
    -- A report from the standing pipeline already holds this date at
    -- the collective seat: the day's non-PRIVATE shelf notes join it
    -- as their own section, and the standing report is otherwise
    -- untouched.
    v_body := E'\n## WISDOM TODAY — THE DAY''S NOTES' || E'\n';
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date and composed_report_id is null
         and privacy_state <> 'PRIVATE'
       order by source_created_at asc
    loop
      v_body := v_body || E'\n## ' || coalesce(r_item.subject, 'Note') || E'\n\n'
             || coalesce(r_item.body, r_item.nutshell, '') || E'\n';
    end loop;
    update public.hub_daily_intelligence_reports
       set body_md = body_md || v_body,
           updated_at = now()
     where report_date = p_date and citizen_alias = 'nayanet';
    v_rid := v_existing.report_id;
  end if;

  -- Still-uncomposed items (identity-less owners) are marked with the
  -- collective report they joined — non-PRIVATE only: a PRIVATE item
  -- with no citizen identity is never marked into a public report and
  -- stays uncomposed rather than leaking.
  update public.wisdom_today_items
     set composed_report_id = v_rid
   where note_date = p_date and composed_report_id is null
     and privacy_state <> 'PRIVATE';

  return v_waiting;
end;
$$;

-- ── 2. Close public EXECUTE on the security-definer functions ─────────────
revoke execute on function public.compose_daily_reports(date)
  from public, anon, authenticated;
grant execute on function public.compose_daily_reports(date) to service_role;
revoke execute on function public.stage_wisdom_from_event()
  from public, anon, authenticated;
revoke execute on function public.stage_wisdom_from_naya_note()
  from public, anon, authenticated;

-- ── 3. Fail-closed table grants ────────────────────────────────────────────
revoke all on table public.wisdom_today_items from public, anon;
grant select on table public.wisdom_today_items to authenticated;
grant all on table public.wisdom_today_items to service_role;
revoke insert, update, delete, truncate, references, trigger
  on table public.hub_daily_intelligence_reports from public, anon, authenticated;
grant all on table public.hub_daily_intelligence_reports to service_role;

-- ── 4. Remediate collective reports composed from PRIVATE items ────────────
-- Unmark their non-PRIVATE items first so a clean recompose can occur.
update public.wisdom_today_items i
   set composed_report_id = null
 where i.privacy_state <> 'PRIVATE'
   and i.composed_report_id in (
     select r.report_id
       from public.hub_daily_intelligence_reports r
      where r.citizen_alias = 'nayanet'
        and r.source_path = 'supabase:public.wisdom_today_items'
        and exists (
          select 1 from public.wisdom_today_items p
           where p.composed_report_id = r.report_id
             and p.privacy_state = 'PRIVATE'));
-- Delete the contaminated collective reports themselves (their bodies
-- contain private note text; they must not survive in the public table).
delete from public.hub_daily_intelligence_reports r
 where r.citizen_alias = 'nayanet'
   and r.source_path = 'supabase:public.wisdom_today_items'
   and exists (
     select 1 from public.wisdom_today_items p
      where p.composed_report_id = r.report_id
        and p.privacy_state = 'PRIVATE');
-- Finally unmark PRIVATE items whose report no longer exists, so the
-- personal leg can still deliver them to their owner. The collective
-- leg (section 1) will never take them.
update public.wisdom_today_items i
   set composed_report_id = null
 where i.privacy_state = 'PRIVATE'
   and i.composed_report_id is not null
   and not exists (
     select 1 from public.hub_daily_intelligence_reports r
      where r.report_id = i.composed_report_id);
