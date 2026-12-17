-- ═══════════════════════════════════════════════════════════════════════════
-- PER-CITIZEN REPORTS v1 — the Daily Intelligence Report is composed
-- PER CITIZEN at midnight, from their own day, archived under their own
-- account. The collective (network) report also stands, under the
-- system's own seat — it is a collector report, never the substitute
-- for a citizen's own report.
--
-- Directed by Shawn Vibert, live call 2026-12-17: the schema gate opened
-- with his word "100%." His gloss, carried exactly: "It should have never
-- been the other way. I guess we could have a collector report, but the
-- intention of the Daily Intelligence Reports is for everyone personally."
-- Where any choice trades the personal leg against the collective one,
-- the personal leg wins.
--
-- Built against the LIVE schema of project dahisasgpfvziswqvmvm, verified
-- 2026-12-17 by read-only inspection (no names invented):
--   public.hub_daily_intelligence_reports — 63 rows, 63 distinct days
--     (2026-09-27 … 2026-12-16); PRIMARY KEY (report_date); report_id
--     UNIQUE; RLS on with one policy "reports are publicly readable"
--     (anon SELECT, all rows). 62 rows are the standing pipeline's
--     GitHub-filed system reports (DIR-NAYAPOWER-*); 1 row is the
--     shelf-composed DIR-NAYANET-2026-12-16.
--   public.compose_daily_reports(date) — the live function is the
--     20261216140000 fix version: ONE report per day for the whole
--     network (the v1 per-citizen inserts rolled back on the
--     (report_date) key; the fix composes the day's one report, with a
--     rebuild branch for its own rows and an append branch for the
--     standing pipeline's rows). pg_cron job 'compose-daily-reports'
--     (5 0 * * *) calls it nightly for the day just ended — unchanged.
--   The two report workers (dailyreports / wisdomtoday) read this table
--     through the ANON key and render every row they can see as a day
--     chapter — so a citizen's personal report must never be
--     anon-visible, or it would stand on the public page as a "day."
--
-- WHAT THIS FILE DOES
--   1. Adds citizen_alias to hub_daily_intelligence_reports and seats
--      every standing row under the system's own seat ('nayanet') — the
--      collective archive, unchanged in content. New rows default to
--      that seat, so the standing pipeline's inserts keep landing
--      exactly as they land today; a citizen's row is only ever seated
--      by the composition naming the citizen.
--   2. The key becomes (report_date, citizen_alias): one collective
--      report and one personal report per citizen can stand on the
--      same day. report_id stays UNIQUE (DIR-<ALIAS>-<DATE> /
--      DIR-NAYANET-<DATE>).
--   3. RLS: the blanket anon read is replaced by an anon read of the
--      collective seat ONLY. The public Daily Reports page sees exactly
--      the 63 archive rows it serves today; a citizen's personal report
--      is never anon-readable and never stands on the public page.
--      (No authenticated blanket read is added: there is no uid→alias
--      link in this database to scope one by, and an unscoped read
--      would widen access to every citizen's report. Citizen rows are
--      read through the server-side roads, as the Hub reads the shelf.)
--   4. compose_daily_reports gains the per-citizen leg (the v1 leg,
--      restored on the new key): for each citizen with uncomposed shelf
--      items that day, their own report is composed from THEIR items
--      only — headline from their lead note's nutshell, lessons from
--      their nutshells, body in the standing DIR shape (IN A NUTSHELL,
--      then one block per note, their own words) — seated under their
--      alias with report_id DIR-<ALIAS>-<DATE>, and their shelf items
--      are marked with THEIR report id. The collective leg keeps the
--      fix version's three branches verbatim, scoped to the collective
--      seat's row. Citizens with no material that day get no report —
--      an empty report is never composed. Shelf items with no citizen
--      identity at all (no alias, no member) join the collective only;
--      no anonymous "citizen" report is minted.
--
-- HOW TO APPLY: the team's standing Supabase management road (SQL API),
-- in one pass, then read back. Idempotent in effect: re-running the
-- function replace is safe; the DDL guards on existence where the
-- grammar allows.
--
-- ROLLBACK (SQL Editor / management road):
--   restore the fix-version compose_daily_reports body;
--   drop policy "reports collective seat is publicly readable"
--     on public.hub_daily_intelligence_reports;
--   create policy "reports are publicly readable"
--     on public.hub_daily_intelligence_reports for select to anon
--     using (true);
--   alter table public.hub_daily_intelligence_reports
--     drop constraint hub_daily_intelligence_reports_pkey,
--     add primary key (report_date);   -- only valid once no date
--                                     -- carries a citizen row
--   alter table public.hub_daily_intelligence_reports
--     drop column citizen_alias;
-- ═══════════════════════════════════════════════════════════════════════════

-- ── 1. The citizen seat on the row ──────────────────────────────────────────
alter table public.hub_daily_intelligence_reports
  add column if not exists citizen_alias text;

update public.hub_daily_intelligence_reports
   set citizen_alias = 'nayanet'
 where citizen_alias is null;

alter table public.hub_daily_intelligence_reports
  alter column citizen_alias set default 'nayanet',
  alter column citizen_alias set not null;

-- ── 2. The key: one report per citizen per day ──────────────────────────────
alter table public.hub_daily_intelligence_reports
  drop constraint hub_daily_intelligence_reports_pkey,
  add primary key (report_date, citizen_alias);

create index if not exists hub_daily_reports_citizen_idx
  on public.hub_daily_intelligence_reports (citizen_alias, report_date desc);

-- ── 3. Who may read: the collective archive is public; a citizen's
--       personal report is not ──────────────────────────────────────────────
drop policy if exists "reports are publicly readable"
  on public.hub_daily_intelligence_reports;

create policy "reports collective seat is publicly readable"
  on public.hub_daily_intelligence_reports
  for select to anon
  using (citizen_alias = 'nayanet');

-- ── 4. The composition: personal leg first, collective leg preserved ────────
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

  -- ── THE PERSONAL LEG (the product) ──────────────────────────────────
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

  -- ── THE COLLECTIVE LEG (the collector report — the fix version's
  --    three branches, scoped to the system's own seat) ───────────────
  select string_agg('- ' || coalesce(nutshell, subject, '(note)'), E'\n' order by source_created_at),
         (array_agg(coalesce(nutshell, subject) order by source_created_at))[1]
    into v_lessons, v_head
    from public.wisdom_today_items
   where note_date = p_date;

  v_rid := 'DIR-NAYANET-' || to_char(p_date, 'YYYY-MM-DD');

  select report_id, source_path into v_existing
    from public.hub_daily_intelligence_reports
   where report_date = p_date and citizen_alias = 'nayanet';

  if not found then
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
      (report_date, report_id, citizen_alias, headline, lessons_summary, body_md, source_path)
    values (
      p_date, v_rid, 'nayanet', coalesce(v_head, 'The system''s day, distilled.'),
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
     where report_date = p_date and citizen_alias = 'nayanet';
    v_rid := v_existing.report_id;
  else
    -- A report from the standing pipeline already holds this date at
    -- the collective seat: the day's shelf notes join it as their own
    -- section, and the standing report is otherwise untouched.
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
     where report_date = p_date and citizen_alias = 'nayanet';
    v_rid := v_existing.report_id;
  end if;

  -- Any still-uncomposed items (identity-less owners) are marked with
  -- the collective report they joined. The return keeps the standing
  -- contract: the number of items that were waiting when the run began.
  update public.wisdom_today_items
     set composed_report_id = v_rid
   where note_date = p_date and composed_report_id is null;

  return v_waiting;
end;
$$;
