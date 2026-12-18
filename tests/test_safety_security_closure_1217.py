"""Safety regression tests for the 2026-12-17 P0 security closure.

Live-verified 2026-12-17 (read-only, count-only anon probes): six
production tables were anon-readable (and four anon-updatable) under
unconditional RLS policies, and the wisdom sync's collective report
composed PRIVATE shelf items into an anon-readable table while the
security-definer composer stayed PUBLIC-executable. These tests pin
the fail-closed shape of the two closure migrations plus the Wisdom
Today worker filter, so a future edit cannot silently reopen the
holes. Static-shape tests in the same style as
tests/test_safety_wisdom_sync_hardening.py (PR #3562, whose hardening
sections this lane adopts); exercising the SQL against a live
database remains the production-apply gate's post-apply probes.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARDENING = ROOT / "supabase/migrations/20261217150000_security_wisdom_sync_hardening_v2.sql"
CLOSURE = ROOT / "supabase/migrations/20261217160000_security_six_table_rls_closure_v1.sql"
WORKER = ROOT / "wisdomtoday-app/src/worker.js"

SIX_TABLES = [
    "project_intel_items",
    "work_items",
    "connections",
    "connection_lists",
    "smart_spaces",
    "smart_space_members",
]


def _hardening():
    return HARDENING.read_text()


def _closure():
    return CLOSURE.read_text()


def _grant_lines(sql):
    for line in sql.lower().splitlines():
        stripped = line.strip()
        if stripped.startswith("grant"):
            yield stripped


def _code(sql):
    """SQL with comment lines removed (headers/rollback notes are prose,
    not statements — the counts below are about operative SQL only)."""
    return "\n".join(
        line for line in sql.splitlines() if not line.strip().startswith("--")
    )


# ── Wisdom sync hardening v2 (the #3562 seam, reconciled) ───────────────────

def test_hardening_keeps_per_citizen_leg():
    sql = _hardening()
    # The per-citizen product (20261217120000) must survive the fix.
    assert "citizen_alias" in sql
    assert "THE PERSONAL LEG" in sql
    assert "'DIR-' ||" in sql or "v_rid := 'DIR-' ||" in sql


def test_hardening_collective_leg_filters_private_on_every_read():
    sql = _hardening()
    # Collective aggregate + 3 compose branches + marker update >= 5,
    # on top of the personal-leg-independent occurrences.
    assert sql.count("privacy_state <> 'PRIVATE'") >= 6


def test_hardening_revokes_public_execute():
    sql = _hardening()
    assert "revoke execute on function public.compose_daily_reports(date)" in sql
    assert "revoke execute on function public.stage_wisdom_from_event()" in sql
    assert "revoke execute on function public.stage_wisdom_from_naya_note()" in sql
    assert "grant execute on function public.compose_daily_reports(date) to service_role" in sql


def test_hardening_fail_closed_grants():
    sql = _hardening()
    assert "revoke all on table public.wisdom_today_items from public, anon" in sql
    assert "revoke insert, update, delete, truncate, references, trigger" in sql
    assert "on table public.hub_daily_intelligence_reports from public, anon, authenticated" in sql


def test_hardening_remediates_contaminated_reports():
    sql = _hardening()
    assert "delete from public.hub_daily_intelligence_reports" in sql
    assert "p.privacy_state = 'PRIVATE'" in sql
    assert "r.citizen_alias = 'nayanet'" in sql


def test_hardening_introduces_no_anon_or_public_grants():
    for stripped in _grant_lines(_hardening()):
        assert " to anon" not in stripped, stripped
        assert " to public" not in stripped, stripped


# ── Six-table RLS closure ────────────────────────────────────────────────────

def test_closure_covers_all_six_tables():
    sql = _closure()
    for table in SIX_TABLES:
        assert f"public.{table}" in sql, table


def test_closure_drops_every_live_policy_dynamically():
    sql = _code(_closure())
    # Policy names are not in the repo (created outside migrations), so
    # each table's policies are enumerated from pg_policies at apply
    # time. One drop loop per table.
    assert sql.count("from pg_policies") == 6
    assert sql.count("drop policy if exists %I on public.") == 6
    for table in SIX_TABLES:
        assert f"tablename = '{table}'" in sql, table


def test_closure_revokes_all_client_grants_and_keeps_rls_on():
    sql = _closure()
    for table in SIX_TABLES:
        assert f"revoke all on table public.{table} from anon, authenticated, public" in sql, table
        assert f"alter table public.{table} enable row level security" in sql, table
        assert f"grant all on table public.{table} to service_role" in sql, table


def test_closure_creates_no_permissive_policy():
    sql = _code(_closure()).lower()
    # The closure grants access by removing client surface, never by
    # adding a policy — and certainly never a qual-true one.
    assert "create policy" not in sql
    assert "using (true)" not in sql
    assert "with check (true)" not in sql


def test_closure_introduces_no_anon_or_public_grants():
    for stripped in _grant_lines(_closure()):
        assert " to anon" not in stripped, stripped
        assert " to public" not in stripped, stripped
        assert " to authenticated" not in stripped, stripped


# ── Worker (adopted from PR #3562) ───────────────────────────────────────────

def test_worker_never_queries_private_rows():
    js = WORKER.read_text()
    # Shelf query and capture-door fallback both filter PRIVATE out, so
    # even a future anon policy cannot surface private notes publicly.
    assert js.count("privacy_state=neq.PRIVATE") == 2
