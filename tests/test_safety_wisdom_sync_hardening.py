"""Safety regression tests for the wisdom-today sync migration + worker.

Live-verified 2026-12-16 (read-only): hub_daily_intelligence_reports is
anon-readable (qual=true), the migration was not yet applied, and all
smart_note_events rows are PRIVATE. Applying the migration unhardened
would publish per-citizen private note bodies and leave the
security-definer composer PUBLIC-executable. These tests pin the
fail-closed shape so a future edit cannot silently reopen either hole.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATION = ROOT / "supabase/migrations/20261216130000_wisdom_today_sync_v1.sql"
WORKER = ROOT / "wisdomtoday-app/src/worker.js"


def _migration():
    return MIGRATION.read_text()


def test_compose_function_not_public_executable():
    sql = _migration()
    assert "revoke execute on function public.compose_daily_reports(date)" in sql
    assert "from public, anon, authenticated" in sql
    assert "grant execute on function public.compose_daily_reports(date) to service_role" in sql


def test_trigger_functions_not_public_executable():
    sql = _migration()
    assert "revoke execute on function public.stage_wisdom_from_event()" in sql
    assert "revoke execute on function public.stage_wisdom_from_naya_note()" in sql


def test_shelf_table_fail_closed_grants():
    sql = _migration()
    assert "revoke all on table public.wisdom_today_items from public, anon" in sql
    assert "grant select on table public.wisdom_today_items to authenticated" in sql


def test_anon_report_read_scoped_away_from_per_citizen_rows():
    sql = _migration()
    assert 'drop policy if exists "reports are publicly readable"' in sql
    assert "create policy reports_public_read" in sql
    assert "coalesce(source_path, '') <> 'supabase:public.wisdom_today_items'" in sql
    assert "report_id like 'DIR-NAYANET-%'" in sql
    assert "revoke insert, update, delete, truncate, references, trigger" in sql


def test_system_report_aggregates_non_private_only():
    sql = _migration()
    # Both the existence check and the aggregate must carry the filter.
    assert sql.count("privacy_state <> 'PRIVATE'") >= 2


def test_no_anon_grants_introduced():
    sql = _migration().lower()
    for line in sql.splitlines():
        stripped = line.strip()
        if stripped.startswith("grant"):
            assert " to anon" not in stripped, line
            assert " to public" not in stripped, line


def test_worker_never_queries_private_rows():
    js = WORKER.read_text()
    # Shelf query and capture-door fallback both filter PRIVATE out, so
    # even a future anon policy cannot surface private notes publicly.
    assert js.count("privacy_state=neq.PRIVATE") == 2


# ── Forward fix (2026-12-17): v1 + correction were applied live unhardened.
# Editing applied migrations cannot fix live; the forward migration is the
# operative bytes. Live proof (counts only): 1 PRIVATE shelf item composed
# into DIR-NAYANET-2026-12-16; anon SELECT+TRUNCATE on reports and EXECUTE
# on the composer all true.
FORWARD = ROOT / "supabase/migrations/20261217040000_wisdom_today_sync_safety_forward_fix.sql"


def _forward():
    return FORWARD.read_text()


def test_forward_composer_filters_private_on_every_shelf_read():
    sql = _forward()
    # count + lessons aggregate + 3 compose loops + marker update
    assert sql.count("privacy_state <> 'PRIVATE'") >= 6


def test_forward_revokes_public_execute_and_anon_writes():
    sql = _forward()
    assert "revoke execute on function public.compose_daily_reports(date)" in sql
    assert "revoke execute on function public.stage_wisdom_from_event()" in sql
    assert "revoke execute on function public.stage_wisdom_from_naya_note()" in sql
    assert "revoke insert, update, delete, truncate, references, trigger" in sql
    assert "revoke all on table public.wisdom_today_items from public, anon" in sql


def test_forward_scopes_anon_read_and_remediates_contaminated_reports():
    sql = _forward()
    assert 'drop policy if exists "reports are publicly readable"' in sql
    assert "create policy reports_public_read" in sql
    assert "delete from public.hub_daily_intelligence_reports" in sql
    assert "p.privacy_state = 'PRIVATE'" in sql


def test_forward_introduces_no_anon_or_public_grants():
    for line in _forward().lower().splitlines():
        stripped = line.strip()
        if stripped.startswith("grant"):
            assert " to anon" not in stripped, line
            assert " to public" not in stripped, line
