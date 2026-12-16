-- ═══════════════════════════════════════════════════════════════════════════
-- WISDOM TODAY SYNC v1 — CORRECTION (2026-12-16, takeover pass)
--
-- Found by behaviour, the day v1 was applied: compose_daily_reports()
-- as landed in 20261216130000 assumed hub_daily_intelligence_reports
-- could hold one report PER CITIZEN plus the system report for a date.
-- The live table's PRIMARY KEY is (report_date) — ONE report per day —
-- so the first hand-run composed nothing and rolled back on a
-- duplicate-key violation (23505).
--
-- This correction keeps the same name, signature and callers (the
-- pg_cron job is untouched) and composes the day's ONE report:
--   • no report stands for the date  → insert the system report
--     (DIR-NAYANET-<date>) built from the day's whole shelf;
--   • the standing row is this sync's own → rebuild it from the shelf
--     (idempotent re-runs, backfills);
--   • a report from the standing pipeline holds the date → the day's
--     shelf notes join it as their own section; the standing report
--     is otherwise untouched.
-- Applied live 2026-12-16 via the Management API and proven by
-- behaviour: test note → shelf → compose → DIR-NAYANET-2026-12-16.
-- ═══════════════════════════════════════════════════════════════════════════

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
  -- Count what is waiting to be composed for this date.
  select count(*) into v_count
    from public.wisdom_today_items
   where note_date = p_date and composed_report_id is null;
  if v_count = 0 then
    return 0;
  end if;

  -- The day's lessons list + headline come from the whole shelf of the day.
  select string_agg('- ' || coalesce(nutshell, subject, '(note)'), E'\n' order by source_created_at),
         (array_agg(coalesce(nutshell, subject) order by source_created_at))[1]
    into v_lessons, v_head
    from public.wisdom_today_items
   where note_date = p_date;

  v_rid := 'DIR-NAYANET-' || to_char(p_date, 'YYYY-MM-DD');

  select report_id, source_path into v_existing
    from public.hub_daily_intelligence_reports
   where report_date = p_date;

  if not found then
    -- No report stands for this date: compose the day's one report.
    v_body := '# Daily Intelligence Report — ' || to_char(p_date, 'YYYY-MM-DD') || E'\n\n'
           || '## IN A NUTSHELL' || E'\n\n' || coalesce(v_head, '') || E'\n';
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date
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
    -- Our own report: rebuild it from the day's full shelf (idempotent).
    v_body := '# Daily Intelligence Report — ' || to_char(p_date, 'YYYY-MM-DD') || E'\n\n'
           || '## IN A NUTSHELL' || E'\n\n' || coalesce(v_head, '') || E'\n';
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date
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
    -- A report from the standing pipeline already holds this date (the
    -- table carries ONE report per day): the day's shelf notes join it
    -- as their own section, and the standing report is otherwise untouched.
    v_body := E'\n## WISDOM TODAY — THE DAY''S NOTES' || E'\n';
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date and composed_report_id is null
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
   where note_date = p_date and composed_report_id is null;

  return v_count;
end;
$$;
