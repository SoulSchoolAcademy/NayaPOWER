-- ═══════════════════════════════════════════════════════════════════════════
-- WISDOM TODAY SYNC — SAFETY FORWARD FIX (2026-12-17)
--
-- Why a forward migration, not an edit: 20261216130000 (v1) and
-- 20261216140000 (correction) were BOTH applied live on 2026-12-16.
-- Editing either file cannot change the live database, and the correction
-- redefined compose_daily_reports() with no privacy filter, overwriting
-- any filter the v1 file might carry. This file is the operative fix.
--
-- Proven live 2026-12-17 (read-only, counts only): shelf = 1 item,
-- 1 PRIVATE, 1 composed; 1 sync-owned report (DIR-NAYANET-2026-12-16);
-- anon can SELECT and TRUNCATE hub_daily_intelligence_reports and can
-- EXECUTE compose_daily_reports(date). A PRIVATE note body therefore
-- sits in an anon-readable table, and pg_cron would keep composing
-- private notes into it daily.
--
-- This migration, when applied (production write — Shawn's gate):
--   1. Redefines compose_daily_reports() from the correction version with
--      privacy_state <> 'PRIVATE' on every shelf read and on the
--      composed-marker update. Private notes are never composed.
--   2. Revokes EXECUTE on the composer and both trigger functions from
--      public/anon/authenticated (service_role + pg_cron only).
--   3. Fail-closed grants on the shelf; anon loses write-class grants
--      (incl. TRUNCATE, which RLS does not govern) on reports.
--   4. Scopes the anon report-read policy away from sync-owned rows
--      except the DIR-NAYANET system report (now privacy-filtered).
--   5. Remediates already-contaminated sync-owned reports: any such
--      report composed from a PRIVATE item is deleted, and its
--      non-PRIVATE items are unmarked so a clean recompose can occur.
--      (A standing-pipeline report with an appended private section has
--      a different source_path and is NOT touched here; none exists
--      live as of 2026-12-17 — verified count of sync reports = 1.)
-- ═══════════════════════════════════════════════════════════════════════════

-- ── 1. Composer: correction logic + privacy filter on every shelf read ────
create or replace function public.compose_daily_reports(p_date date)
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare
  r_item   record;
  v_body   text;
  v_lessons text;
  v_head   text;
  v_rid    text;
  v_existing record;
  v_count  integer := 0;
begin
  -- Only non-PRIVATE shelf items are ever composed into a public report.
  select count(*) into v_count
    from public.wisdom_today_items
   where note_date = p_date and composed_report_id is null
     and privacy_state <> 'PRIVATE';
  if v_count = 0 then
    return 0;
  end if;

  select string_agg('- ' || coalesce(nutshell, subject, '(note)'), E'\n' order by source_created_at),
         (array_agg(coalesce(nutshell, subject) order by source_created_at))[1]
    into v_lessons, v_head
    from public.wisdom_today_items
   where note_date = p_date and privacy_state <> 'PRIVATE';

  v_rid := 'DIR-NAYANET-' || to_char(p_date, 'YYYY-MM-DD');

  select report_id, source_path into v_existing
    from public.hub_daily_intelligence_reports
   where report_date = p_date;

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
      (report_date, report_id, headline, lessons_summary, body_md, source_path)
    values (
      p_date, v_rid, coalesce(v_head, 'The system''s day, distilled.'),
      '## THE SYSTEM''S NOTES TODAY' || E'\n\n' || coalesce(v_lessons, ''),
      v_body,
      'supabase:public.wisdom_today_items');
  elsif v_existing.source_path = 'supabase:public.wisdom_today_items' then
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
     where report_date = p_date;
    v_rid := v_existing.report_id;
  else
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
     where report_date = p_date;
    v_rid := v_existing.report_id;
  end if;

  update public.wisdom_today_items
     set composed_report_id = v_rid
   where note_date = p_date and composed_report_id is null
     and privacy_state <> 'PRIVATE';

  return v_count;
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
  on table public.hub_daily_intelligence_reports from anon;

-- ── 4. Scope anon report reads away from sync-owned rows ──────────────────
drop policy if exists "reports are publicly readable"
  on public.hub_daily_intelligence_reports;
drop policy if exists reports_public_read
  on public.hub_daily_intelligence_reports;
create policy reports_public_read
  on public.hub_daily_intelligence_reports
  for select to anon
  using (coalesce(source_path, '') <> 'supabase:public.wisdom_today_items'
         or report_id like 'DIR-NAYANET-%');

-- ── 5. Remediate sync-owned reports composed from PRIVATE items ───────────
-- Unmark their non-PRIVATE items first so a clean recompose can occur;
-- PRIVATE items keep their marker and are never recomposed (section 1).
update public.wisdom_today_items i
   set composed_report_id = null
 where i.privacy_state <> 'PRIVATE'
   and i.composed_report_id in (
     select r.report_id
       from public.hub_daily_intelligence_reports r
      where r.source_path = 'supabase:public.wisdom_today_items'
        and exists (
          select 1 from public.wisdom_today_items p
           where p.composed_report_id = r.report_id
             and p.privacy_state = 'PRIVATE'));
delete from public.hub_daily_intelligence_reports r
 where r.source_path = 'supabase:public.wisdom_today_items'
   and exists (
     select 1 from public.wisdom_today_items p
      where p.composed_report_id = r.report_id
        and p.privacy_state = 'PRIVATE');
