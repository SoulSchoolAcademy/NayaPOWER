-- ═══════════════════════════════════════════════════════════════════════════
-- SIX-TABLE RLS CLOSURE v1 (2026-12-17)
-- P0 security closure lane (board #2823); accountable owner: Naya Resolve.
-- Director order (Shawn, 2026-12-17): fix the anonymous-authorization
-- weaknesses and make the system secure.
--
-- THE FINDING (Dec-17 10-Star Watch, independently re-verified live by
-- this lane 2026-12-17 with count-only anonymous PostgREST probes — no
-- row content read, no write probes attempted):
--   Six production tables have RLS enabled but UNCONDITIONAL policies
--   (qual true) for the anon role:
--     project_intel_items   anon SELECT+UPDATE   569 rows anon-countable
--     work_items            anon SELECT+UPDATE  1169 rows anon-countable
--     connections           anon SELECT+UPDATE    13 rows anon-countable
--     connection_lists      anon SELECT+UPDATE     6 rows anon-countable
--     smart_spaces          anon SELECT            7 rows anon-countable
--     smart_space_members   anon SELECT            2 rows anon-countable
--   Enabling security is not enforcing security. These are
--   configuration weaknesses; there is no evidence of an actual breach.
--
-- WHY THE POLICY DROPS ARE DYNAMIC: none of these six tables' live
-- policies exist in this repo's migration chain (the tables and their
-- permissive policies were created outside migrations; project default
-- privileges hand anon broad grants). Their live policy NAMES are
-- therefore not in the repo to drop by name. Each block below
-- enumerates the table's live policies from pg_policies at apply time
-- and drops every one, then re-asserts RLS and rebuilds the grant
-- shape explicitly. Idempotent: a re-run drops the (zero) policies
-- this file leaves behind and re-asserts the same grants.
--
-- CLASSIFICATION (from the code that actually uses each table):
--   project_intel_items — OPERATOR. The team's Project Intelligence
--     board. Consumers: Nitro's hub-stack candidate (browser CRUD via
--     anon — a candidate build, not a governed road), the PI keeper's
--     read path, PI writes routed server-side via Nitro. No citizen
--     data; no public-by-design content. Anon/authenticated: nothing.
--   work_items — OPERATOR. The team's execution board. Consumers:
--     HUB/hub-worker.js reads it server-side (SUPABASE_READ_KEY worker
--     secret); TEAM-NITRO/os/board-machine.py --publish upserts it
--     (today with the ANON key — see DEPENDENCY below); the ledger
--     trigger fires on state changes (owner context, unaffected).
--     Anon/authenticated: nothing.
--   connections — PRIVATE CITIZEN data. Alias-keyed relationship rows
--     (owner_alias, connected_alias, status pending/accepted).
--     Consumer: Nitro's Connections-room candidate via browser anon
--     REST filtered by alias — anyone who knows two aliases can read
--     or forge connection state today; that pattern is the exposure,
--     not a workflow to preserve. There is no uid<->alias link in this
--     database (the same fact 20261217120000 records), so no honest
--     authenticated owner policy can be written yet. Anon/
--     authenticated: nothing. The governed relationship store is
--     public.nayanet_connections (owner-scoped policies, untouched).
--   connection_lists — PRIVATE CITIZEN data. A citizen's lists and
--     scheduling notes about other people (owner_alias, kind,
--     alias, list_name, context, when_at, note). Same consumer shape
--     and same reasoning as connections. Anon/authenticated: nothing.
--   smart_spaces — PARTICIPANT data (space records). No live client
--     consumer found in the repo; the governed store is
--     public.nayanet_spaces (untouched). Anon/authenticated: nothing.
--   smart_space_members — PARTICIPANT data (who belongs to which
--     space — membership is privacy-sensitive). No live client
--     consumer found; governed equivalent nayanet_space_members is
--     untouched. Anon/authenticated: nothing.
--   Where a table's legitimate road is server-side, access continues
--   through service_role (which bypasses RLS and receives explicit
--   grants below). No table here is public-by-design; nothing in this
--   file grants anon or PUBLIC anything (safety-grant-gate clean).
--
-- DEPENDENCIES FLAGGED FOR THE APPLY HANDOFF (not solved by SQL):
--   * board-machine.py --publish currently writes work_items with the
--     ANON key. After this migration it must use a service-role key or
--     board publishing stops (by design — the anon write path IS the
--     vulnerability). Sequence the key change with the apply.
--   * HUB/hub-worker.js reads work_items with SUPABASE_READ_KEY. If
--     that secret is the anon key, the board route will return
--     upstream_denied after apply until the secret is rotated to a
--     service-role or dedicated read role key. Re-prove the route
--     immediately after apply (handoff carries the probe).
--   * The Connections-room candidate reads/writes connections and
--     connection_lists from the browser with the anon key. Under
--     closure it needs a server-side road (the Hub-reads-the-shelf
--     pattern) before it can ship. That build is Nitro's lane.
--
-- ROLLBACK (SQL Editor): rollback re-opens the vulnerability and is
-- recorded here only for completeness — per table, re-create the
-- permissive policy and re-grant, e.g.:
--   create policy "anon_all" on public.<table> for all to anon
--     using (true) with check (true);
--   grant select, insert, update, delete on public.<table> to anon;
-- Prefer a scoped forward fix over rollback in every case.
--
-- POST-APPLY VERIFICATION (in the apply handoff): anonymous count
-- probes on all six tables must return 0 / permission-denied, and
-- pg_policies must show no permissive policy for anon or public.
-- ═══════════════════════════════════════════════════════════════════════════

-- ── project_intel_items — OPERATOR ─────────────────────────────────────────
do $$
declare pol record;
begin
  for pol in select policyname from pg_policies
              where schemaname = 'public' and tablename = 'project_intel_items'
  loop
    execute format('drop policy if exists %I on public.project_intel_items', pol.policyname);
  end loop;
end $$;
alter table public.project_intel_items enable row level security;
revoke all on table public.project_intel_items from anon, authenticated, public;
grant all on table public.project_intel_items to service_role;

-- ── work_items — OPERATOR ──────────────────────────────────────────────────
do $$
declare pol record;
begin
  for pol in select policyname from pg_policies
              where schemaname = 'public' and tablename = 'work_items'
  loop
    execute format('drop policy if exists %I on public.work_items', pol.policyname);
  end loop;
end $$;
alter table public.work_items enable row level security;
revoke all on table public.work_items from anon, authenticated, public;
grant all on table public.work_items to service_role;

-- ── connections — PRIVATE CITIZEN (alias-keyed) ────────────────────────────
do $$
declare pol record;
begin
  for pol in select policyname from pg_policies
              where schemaname = 'public' and tablename = 'connections'
  loop
    execute format('drop policy if exists %I on public.connections', pol.policyname);
  end loop;
end $$;
alter table public.connections enable row level security;
revoke all on table public.connections from anon, authenticated, public;
grant all on table public.connections to service_role;

-- ── connection_lists — PRIVATE CITIZEN (alias-keyed) ───────────────────────
do $$
declare pol record;
begin
  for pol in select policyname from pg_policies
              where schemaname = 'public' and tablename = 'connection_lists'
  loop
    execute format('drop policy if exists %I on public.connection_lists', pol.policyname);
  end loop;
end $$;
alter table public.connection_lists enable row level security;
revoke all on table public.connection_lists from anon, authenticated, public;
grant all on table public.connection_lists to service_role;

-- ── smart_spaces — PARTICIPANT ─────────────────────────────────────────────
do $$
declare pol record;
begin
  for pol in select policyname from pg_policies
              where schemaname = 'public' and tablename = 'smart_spaces'
  loop
    execute format('drop policy if exists %I on public.smart_spaces', pol.policyname);
  end loop;
end $$;
alter table public.smart_spaces enable row level security;
revoke all on table public.smart_spaces from anon, authenticated, public;
grant all on table public.smart_spaces to service_role;

-- ── smart_space_members — PARTICIPANT ──────────────────────────────────────
do $$
declare pol record;
begin
  for pol in select policyname from pg_policies
              where schemaname = 'public' and tablename = 'smart_space_members'
  loop
    execute format('drop policy if exists %I on public.smart_space_members', pol.policyname);
  end loop;
end $$;
alter table public.smart_space_members enable row level security;
revoke all on table public.smart_space_members from anon, authenticated, public;
grant all on table public.smart_space_members to service_role;
