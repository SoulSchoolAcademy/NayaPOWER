-- ═══════════════════════════════════════════════════════════════════════════
-- WISDOM TODAY SYNC v1 — every Smart Note that enters NayaNET also lands in
-- Wisdom Today and is saved toward the vault, staged for the midnight report.
--
-- Directed by Shawn Vibert, voice call 2026-12-16: "every single time a smart
-- note or wisdom note goes into NayaNET it is to go into Wisdom Today and
-- saved into the vault and ready to be the daily report to review at midnight
-- each night. You might have to do that [write the Supabase code]."
--
-- Built against the LIVE schema of project dahisasgpfvziswqvmvm, verified
-- 2026-12-16 by read-only inspection (no names invented):
--   public.smart_note_events  — THE capture door for Smart Notes
--     (id, member_id, subject, event_type='SMART_NOTE', source_context jsonb
--      carrying the canonical envelope: sn, nutshell, human_note, naya_note,
--      truth_state, scope; privacy_state, status, created_at, verified_at)
--     — written today by the Hub capture-inbox adapter (supabase-bridge.js).
--   public.naya_notes         — citizens' notes from the Hub Notes app
--     (id, owner_id, owner_alias, title, body, category, list_name,
--      source_context, created_at, updated_at).
--   public.hub_daily_intelligence_reports — where daily reports live
--     (report_date, report_id, headline, lessons_summary, body_md,
--      source_path, created_at, updated_at). Newest live row: 2026-12-14.
--   The Smart Vault layer (citizen_vaults / vault_items, migration
--   20261130120000) is NOT yet applied in production; the vault leg below is
--   guarded so it switches itself on the day that layer lands, and can never
--   break the note flow before then.
--
-- WHAT THIS FILE DOES
--   1. Creates public.wisdom_today_items — the staging shelf: one row per
--      note, per source, stamped with its calendar day.
--   2. AFTER INSERT triggers on smart_note_events and naya_notes stage every
--      new note onto the shelf (and into the vault, once the vault exists).
--   3. public.compose_daily_reports(p_date) rolls one day's shelf into
--      hub_daily_intelligence_reports: one report per citizen, plus the
--      whole-system report (report_id DIR-NAYANET-<date>) for the
--      super-admin view. Idempotent — safe to re-run for any date.
--   4. A pg_cron job runs the composition at 00:05 UTC every night for the
--      day just ended. NOTE: pg_cron fires on UTC. Per-citizen LOCAL
--      midnight is the product law; honouring each citizen's own timezone
--      is an application-layer refinement on top of this v1 (the shelf is
--      stamped with the note's UTC date; the composition is per-day and
--      re-runnable, so a timezone-aware caller can compose per citizen at
--      their local midnight using the same function).
--
-- HOW TO APPLY (Shawn's hand — production database change):
--   Supabase Dashboard → project dahisasgpfvziswqvmvm → SQL Editor →
--   paste this whole file → Run. It is idempotent; running it twice is safe.
--   Canonical home: supabase/migrations/20261216130000_wisdom_today_sync_v1.sql
--   in SoulSchoolAcademy/NayaPOWER (same bytes).
--
-- SAFETY HARDENING (2026-12-16, pre-apply review — verified live, read-only):
--   hub_daily_intelligence_reports is anon-readable today (policy
--   "reports are publicly readable", qual=true; 62 public repo-sourced rows).
--   Without section 5, applying this file would (a) write per-citizen
--   PRIVATE note bodies into that anon-readable table, and (b) leave the
--   security-definer compose_daily_reports() callable by PUBLIC (Postgres
--   default EXECUTE) via PostgREST RPC. Section 5 closes both, scopes the
--   anon read policy to public/system reports only, and the whole-system
--   report below aggregates non-PRIVATE rows only. Per-citizen reports stay
--   service-role/super-admin visible until a private report store exists;
--   citizens read their own shelf rows via wisdom_today_owner_read.
--
-- ROLLBACK (if ever needed, in the SQL Editor):
--   select cron.unschedule('compose-daily-reports');
--   drop trigger if exists trg_stage_wisdom_from_event on public.smart_note_events;
--   drop trigger if exists trg_stage_wisdom_from_naya_note on public.naya_notes;
--   drop function if exists public.stage_wisdom_from_event();
--   drop function if exists public.stage_wisdom_from_naya_note();
--   drop function if exists public.compose_daily_reports(date);
--   drop table if exists public.wisdom_today_items;
-- ═══════════════════════════════════════════════════════════════════════════

-- ── 1. The shelf ────────────────────────────────────────────────────────────
create table if not exists public.wisdom_today_items (
  id                uuid primary key default gen_random_uuid(),
  source_table      text not null,            -- 'smart_note_events' | 'naya_notes'
  source_id         uuid not null,
  member_id         uuid,                     -- citizen (auth uid) when known
  owner_alias       text,                     -- citizen alias when known
  note_date         date not null,            -- calendar day the note belongs to (UTC v1)
  subject           text,                     -- title / subject line
  nutshell          text,                     -- the in-a-nutshell line
  body              text,                     -- full note body
  privacy_state     text not null default 'PRIVATE',
  status            text,                     -- truth status from the source
  source_created_at timestamptz not null,
  staged_at         timestamptz not null default now(),
  composed_report_id text,                    -- set when rolled into a daily report
  constraint wisdom_today_items_source_unique unique (source_table, source_id)
);

create index if not exists wisdom_today_items_day_idx
  on public.wisdom_today_items (note_date);
create index if not exists wisdom_today_items_owner_idx
  on public.wisdom_today_items (member_id, owner_alias, note_date);

alter table public.wisdom_today_items enable row level security;

-- Citizens read their own shelf rows; nobody reads anyone else's; the
-- triggers (security definer) and the service role do the writing.
drop policy if exists wisdom_today_owner_read on public.wisdom_today_items;
create policy wisdom_today_owner_read on public.wisdom_today_items
  for select to authenticated
  using (member_id = auth.uid());

-- Fail closed on grants too (project default privileges may hand anon /
-- authenticated broad table rights; RLS alone should not be the only wall).
revoke all on table public.wisdom_today_items from public, anon;
grant select on table public.wisdom_today_items to authenticated;
grant all on table public.wisdom_today_items to service_role;

-- ── 2a. Stage from the Smart Note capture door ─────────────────────────────
create or replace function public.stage_wisdom_from_event()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if new.event_type is distinct from 'SMART_NOTE' then
    return new;
  end if;

  insert into public.wisdom_today_items (
    source_table, source_id, member_id, note_date,
    subject, nutshell, body, privacy_state, status, source_created_at)
  values (
    'smart_note_events', new.id, new.member_id,
    (new.created_at at time zone 'UTC')::date,
    new.subject,
    coalesce(new.source_context ->> 'nutshell', new.subject),
    coalesce(new.source_context ->> 'human_note',
             new.source_context ->> 'naya_note', new.subject),
    coalesce(new.privacy_state, 'PRIVATE'),
    new.status,
    new.created_at)
  on conflict (source_table, source_id) do nothing;

  return new;
end;
$$;

drop trigger if exists trg_stage_wisdom_from_event on public.smart_note_events;
create trigger trg_stage_wisdom_from_event
  after insert on public.smart_note_events
  for each row execute function public.stage_wisdom_from_event();

-- ── 2b. Stage from citizens' Naya Notes (+ the vault leg) ──────────────────
create or replace function public.stage_wisdom_from_naya_note()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  v_vault_id uuid;
  v_hash     text;
begin
  insert into public.wisdom_today_items (
    source_table, source_id, member_id, owner_alias, note_date,
    subject, nutshell, body, privacy_state, status, source_created_at)
  values (
    'naya_notes', new.id, new.owner_id, new.owner_alias,
    (new.created_at at time zone 'UTC')::date,
    new.title,
    new.title,
    new.body,
    'PRIVATE',
    new.category,
    new.created_at)
  on conflict (source_table, source_id) do nothing;

  -- VAULT LEG — "saved into the vault." Engages only when the Smart Vault
  -- layer (migration 20261130120000) exists; fully exception-guarded so the
  -- vault can never break note capture. Gets-or-creates the citizen's
  -- PERSONAL vault by alias and shelves the note as a vault item.
  if to_regclass('public.vault_items') is not null
     and to_regclass('public.citizen_vaults') is not null
     and new.owner_alias is not null then
    begin
      select vault_id into v_vault_id
        from public.citizen_vaults
       where alias = new.owner_alias and kind = 'PERSONAL'
       limit 1;
      if v_vault_id is null then
        insert into public.citizen_vaults (alias, kind, display_name)
        values (new.owner_alias, 'PERSONAL', new.owner_alias)
        returning vault_id into v_vault_id;
      end if;

      begin
        v_hash := encode(extensions.digest(coalesce(new.body, ''), 'sha256'), 'hex');
      exception when others then
        v_hash := md5(coalesce(new.body, '') || new.id::text);
      end;

      insert into public.vault_items (
        vault_id, alias, ib_id, kind, title, nutshell, body_ref,
        visibility, saved, source)
      values (
        v_vault_id, new.owner_alias, new.id::text, 'naya_note',
        new.title, new.title,
        jsonb_build_object('content_hash', v_hash, 'source_table', 'naya_notes',
                           'source_id', new.id::text),
        'PRIVATE', true, 'wisdom_today_sync')
      on conflict do nothing;

      update public.citizen_vaults
         set last_write_at = now()
       where vault_id = v_vault_id;
    exception when others then
      -- The vault leg is best-effort by design; the shelf row above is the
      -- guarantee. Never raise into the note insert.
      null;
    end;
  end if;

  return new;
end;
$$;

drop trigger if exists trg_stage_wisdom_from_naya_note on public.naya_notes;
create trigger trg_stage_wisdom_from_naya_note
  after insert on public.naya_notes
  for each row execute function public.stage_wisdom_from_naya_note();

-- ── 3. The midnight composition ─────────────────────────────────────────────
-- Rolls one day's shelf into hub_daily_intelligence_reports:
--   • one report per citizen  → report_id 'DIR-<ALIAS>-<DATE>'
--   • one whole-system report → report_id 'DIR-NAYANET-<DATE>'
--     (the super-admin's report of the whole — all citizens, system level)
-- Body shape follows the house law: opens with IN A NUTSHELL, then one
-- block per note, so the universal-template reader can walk it part by part.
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
  v_count   integer := 0;
  v_total   integer := 0;
begin
  -- Per-citizen reports
  for r_owner in
    select coalesce(owner_alias, member_id::text, 'unknown') as owner_key,
           bool_or(owner_alias is not null) as has_alias
      from public.wisdom_today_items
     where note_date = p_date and composed_report_id is null
     group by coalesce(owner_alias, member_id::text, 'unknown')
  loop
    v_body := '';
    v_lessons := '';
    v_head := null;
    for r_item in
      select * from public.wisdom_today_items
       where note_date = p_date and composed_report_id is null
         and coalesce(owner_alias, member_id::text, 'unknown') = r_owner.owner_key
       order by source_created_at asc
    loop
      if v_head is null then v_head := coalesce(r_item.nutshell, r_item.subject, 'The day, distilled.'); end if;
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
          (report_date, report_id, headline, lessons_summary, body_md, source_path)
        values (
          p_date, v_rid, v_head,
          '## THE DAY''S NOTES' || E'\n\n' || v_lessons,
          '# Daily Intelligence Report — ' || to_char(p_date, 'YYYY-MM-DD') || E'\n\n'
          || '## IN A NUTSHELL' || E'\n\n' || v_head || E'\n'
          || v_body,
          'supabase:public.wisdom_today_items');
      end if;
      update public.wisdom_today_items
         set composed_report_id = v_rid
       where note_date = p_date and composed_report_id is null
         and coalesce(owner_alias, member_id::text, 'unknown') = r_owner.owner_key;
      v_total := v_total + v_count;
      v_count := 0;
    end if;
  end loop;

  -- Whole-system report (super-admin altitude: the intelligence as a whole)
  v_rid := 'DIR-NAYANET-' || to_char(p_date, 'YYYY-MM-DD');
  if exists (select 1 from public.wisdom_today_items
              where note_date = p_date and privacy_state <> 'PRIVATE')
     and not exists (select 1 from public.hub_daily_intelligence_reports where report_id = v_rid) then
    select string_agg('- ' || coalesce(nutshell, subject, '(note)'), E'\n' order by source_created_at),
           (array_agg(coalesce(nutshell, subject) order by source_created_at))[1]
      into v_lessons, v_head
      from public.wisdom_today_items
     where note_date = p_date and privacy_state <> 'PRIVATE';
    insert into public.hub_daily_intelligence_reports
      (report_date, report_id, headline, lessons_summary, body_md, source_path)
    values (
      p_date, v_rid, coalesce(v_head, 'The system''s day, distilled.'),
      '## THE SYSTEM''S NOTES TODAY' || E'\n\n' || coalesce(v_lessons, ''),
      '# Daily Intelligence Report — System — ' || to_char(p_date, 'YYYY-MM-DD') || E'\n\n'
      || '## IN A NUTSHELL' || E'\n\n' || coalesce(v_head, '') || E'\n\n'
      || '## THE DAY AT SYSTEM LEVEL' || E'\n\n' || coalesce(v_lessons, ''),
      'supabase:public.wisdom_today_items');
  end if;

  return v_total;
end;
$$;

-- ── 4. The nightly job (00:05 UTC, for the day just ended) ─────────────────
create extension if not exists pg_cron;

select cron.unschedule('compose-daily-reports')
 where exists (select 1 from cron.job where jobname = 'compose-daily-reports');

select cron.schedule(
  'compose-daily-reports',
  '5 0 * * *',
  $$ select public.compose_daily_reports((now() at time zone 'UTC')::date - 1); $$
);

-- ── 5. Safety hardening: close the public-execute + public-read holes ─────
-- Postgres grants EXECUTE on new functions to PUBLIC by default; for a
-- security-definer composer that means anon could trigger report
-- composition for any date through PostgREST RPC. Revoke it; pg_cron and
-- the service role are the only callers. Trigger functions likewise.
revoke execute on function public.compose_daily_reports(date)
  from public, anon, authenticated;
grant execute on function public.compose_daily_reports(date) to service_role;
revoke execute on function public.stage_wisdom_from_event()
  from public, anon, authenticated;
revoke execute on function public.stage_wisdom_from_naya_note()
  from public, anon, authenticated;

-- The reports table is anon-readable for the public Daily Reports surface.
-- Scope that read so wisdom-composed per-citizen reports (private note
-- bodies, source_path marker below) are never anon-visible, while every
-- pre-existing public row and the DIR-NAYANET system report stay readable.
-- Anon also loses write-class grants it never needs (TRUNCATE is not
-- governed by RLS).
revoke insert, update, delete, truncate, references, trigger
  on table public.hub_daily_intelligence_reports from anon;
drop policy if exists "reports are publicly readable"
  on public.hub_daily_intelligence_reports;
drop policy if exists reports_public_read
  on public.hub_daily_intelligence_reports;
create policy reports_public_read
  on public.hub_daily_intelligence_reports
  for select to anon
  using (coalesce(source_path, '') <> 'supabase:public.wisdom_today_items'
         or report_id like 'DIR-NAYANET-%');
