"""Smart Vault layer migration contract.

Spec: BRAIN/02-ARCHITECTURE/0004-SMART-VAULT-LAYER-V1.ai.md (SS1-5, 9).
The migration (supabase/migrations/20261130120000_smart_vault_layer_v1.sql)
is FILE ONLY -- NOT APPLIED. There is no PostgreSQL in the loop VM, so
this suite proves the static contract with the genuine PostgreSQL
parser (pglast): the record shapes, the RLS policy set, the grant
envelope, the gate functions' deny-by-default shape, and the triggers.
Behavior on a live database is specified by
tests/sql/smart_vault_layer_verify.sql and is a reviewer-verified step
at apply time -- this suite never claims it ran.

The backfill generator (tools/vault_backfill_collective.py) is tested
for real: its mapping runs against a synthetic fixture and against the
live registry in this repo, with manifest parity recomputed.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest
from pglast import parse_sql
from pglast.ast import (
    AlterTableStmt,
    CreateFunctionStmt,
    CreatePolicyStmt,
    CreateStmt,
    CreateTrigStmt,
    GrantStmt,
    IndexStmt,
)

ROOT = Path(__file__).resolve().parents[1]
MIGRATION = ROOT / "supabase" / "migrations" / "20261130120000_smart_vault_layer_v1.sql"
LEDGER = ROOT / "supabase" / "PRODUCTION-MIGRATION-LEDGER-V1.json"
REGISTRY = ROOT / ".naya" / "memory" / "smart-notes" / "index.json"
VAULT_TABLES = {
    "citizen_vaults",
    "vault_items",
    "vault_events",
    "vault_projection_outbox",
    "vault_access_keys",
}

SQL = MIGRATION.read_text(encoding="utf-8")
STMTS = [s.stmt for s in parse_sql(SQL)]


def _load_tool(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


backfill = _load_tool("vault_backfill_collective", ROOT / "tools" / "vault_backfill_collective.py")


def _create_stmt(table: str) -> CreateStmt:
    for s in STMTS:
        if isinstance(s, CreateStmt) and s.relation.relname == table:
            return s
    raise AssertionError(f"no CREATE TABLE for {table}")


def _columns(table: str) -> dict[str, str]:
    out = {}
    for elt in _create_stmt(table).tableElts:
        if hasattr(elt, "colname"):
            out[elt.colname] = elt.typeName.names[-1].sval
    return out


def _function(name: str) -> CreateFunctionStmt:
    for s in STMTS:
        if isinstance(s, CreateFunctionStmt) and ".".join(x.sval for x in s.funcname) == f"public.{name}":
            return s
    raise AssertionError(f"no function public.{name}")


def _function_body(name: str) -> str:
    for opt in _function(name).options or []:
        if opt.defname == "as":
            return opt.arg[0].sval
    raise AssertionError(f"function {name} has no body")


def _is_security_definer(name: str) -> bool:
    for opt in _function(name).options or []:
        if opt.defname == "security":
            return bool(opt.arg.boolval)
    return False


# ---------------------------------------------------------------- shapes

def test_the_five_tables_are_created():
    created = {s.relation.relname for s in STMTS if isinstance(s, CreateStmt)}
    assert VAULT_TABLES <= created


def test_citizen_vaults_columns_match_spec_21():
    cols = _columns("citizen_vaults")
    assert set(cols) == {
        "vault_id", "alias", "kind", "display_name", "state",
        "schema_version", "item_count", "last_write_at", "created_at",
    }
    assert cols["vault_id"] == "uuid"
    assert cols["item_count"] == "int4"


def test_vault_items_columns_match_spec_22():
    cols = _columns("vault_items")
    assert set(cols) == {
        "item_id", "vault_id", "alias", "ib_id", "kind", "title",
        "nutshell", "body_ref", "visibility", "saved", "lifecycle_state",
        "source", "provenance", "organized", "created_at", "updated_at",
    }
    assert cols["body_ref"] == "jsonb"
    assert cols["provenance"] == "jsonb"
    assert cols["saved"] == "bool"


def test_vault_events_and_outbox_columns_match_spec_23_24():
    assert set(_columns("vault_events")) == {
        "event_id", "vault_id", "item_id", "event_kind", "actor_alias",
        "before_hash", "after_hash", "detail", "at",
    }
    assert set(_columns("vault_projection_outbox")) == {
        "event_id", "item_id", "vault_id", "enqueued_at", "consumed_at",
    }


def test_enum_vocabularies_are_the_specs():
    for token in ("'PERSONAL'", "'COLLECTIVE'", "'ACTIVE'", "'DORMANT'"):
        assert token in SQL
    for kind in ("smart_note", "naya_note", "walkthrough_answer", "saved_message",
                 "file", "save", "connection", "calendar_note", "page_copy"):
        assert f"'{kind}'" in SQL
    for vis in ("'PRIVATE'", "'CIRCLE'", "'PUBLIC'"):
        assert vis in SQL
    for life in ("'DISTILLED'", "'RETIRED'", "'SUPERSEDED'"):
        assert life in SQL
    for ev in ("'WRITE'", "'SAVE'", "'UNSAVE'", "'VISIBILITY'", "'ORGANIZE'",
               "'LIFECYCLE'", "'PROJECTION'", "'DELETE_BY_DIRECTOR'"):
        assert ev in SQL


def test_uniqueness_and_the_one_collective_rule():
    assert "unique (alias, kind)" in SQL
    assert "unique (vault_id, ib_id)" in SQL
    idx = [s for s in STMTS if isinstance(s, IndexStmt) and s.idxname == "citizen_vaults_one_collective"]
    assert len(idx) == 1 and idx[0].whereClause is not None


def test_body_ref_must_carry_a_content_hash():
    assert "body_ref ? 'content_hash'" in SQL


# ------------------------------------------------------------- RLS shape

def test_rls_enabled_on_all_five_tables():
    enabled = {
        s.relation.relname
        for s in STMTS
        if isinstance(s, AlterTableStmt)
        and any(c.subtype.name == "AT_EnableRowSecurity" for c in s.cmds)
    }
    assert VAULT_TABLES <= enabled


def test_policies_are_self_only_delete_free_and_authenticated():
    policies = [s for s in STMTS if isinstance(s, CreatePolicyStmt)]
    assert len(policies) == 11
    for p in policies:
        assert p.table.relname in VAULT_TABLES - {"vault_access_keys"}
        assert p.cmd_name != "delete"
        assert [r.rolename for r in p.roles] == ["authenticated"]
    by_table: dict[str, set[str]] = {}
    for p in policies:
        by_table.setdefault(p.table.relname, set()).add(p.cmd_name)
    assert by_table == {
        "citizen_vaults": {"select", "insert", "update"},
        "vault_items": {"select", "insert", "update"},
        "vault_events": {"select", "insert"},
        "vault_projection_outbox": {"select", "insert", "update"},
    }


# --------------------------------------------------------- grant envelope

def _grants():
    out = []
    for s in STMTS:
        if not isinstance(s, GrantStmt):
            continue
        objects = []
        for o in s.objects:
            if hasattr(o, "relname"):
                objects.append(o.relname)
            else:  # function grant: ObjectWithArgs
                objects.append(".".join(x.sval for x in o.objname))
        if s.privileges is None:  # GRANT/REVOKE ALL PRIVILEGES
            privs = {("all", ())}
        else:
            privs = {(p.priv_name, tuple(c.sval for c in (p.cols or []))) for p in s.privileges}
        grantees = [g.rolename for g in s.grantees]
        out.append((s.is_grant, objects, privs, grantees))
    return out


def test_no_delete_is_granted_and_anon_gets_nothing():
    for is_grant, objects, privs, grantees in _grants():
        if not is_grant:
            continue
        vault_objects = [o for o in objects if o in VAULT_TABLES]
        if vault_objects:
            assert all(name != "delete" for name, _ in privs), f"DELETE granted on {vault_objects}"
            assert "anon" not in grantees, f"anon granted on {vault_objects}"
            assert "public" not in [g.lower() for g in grantees if g]


def test_update_grants_are_exactly_the_named_columns():
    updates = {}
    for is_grant, objects, privs, grantees in _grants():
        if is_grant and grantees == ["authenticated"]:
            for name, cols in privs:
                if name == "update":
                    updates[objects[0]] = set(cols)
    assert updates == {
        "citizen_vaults": {"display_name"},
        "vault_items": {"organized", "visibility", "saved", "lifecycle_state"},
        "vault_projection_outbox": {"consumed_at"},
    }


def test_vault_events_has_no_update_grant_and_keys_no_grants():
    for is_grant, objects, privs, grantees in _grants():
        if is_grant and "vault_events" in objects:
            assert all(name in ("select", "insert") for name, _ in privs)
        if is_grant and "vault_access_keys" in objects:
            raise AssertionError("vault_access_keys must receive no grants")


def test_no_delete_posture_is_explicitly_revoked():
    revoked = set()
    for is_grant, objects, privs, grantees in _grants():
        if not is_grant:
            for o in objects:
                for name, _ in privs:
                    revoked.add((o, name))
    for table in ("citizen_vaults", "vault_items", "vault_events", "vault_projection_outbox"):
        assert (table, "delete") in revoked
    assert ("vault_access_keys", "all") in revoked


def test_gate_functions_are_executable_by_authenticated():
    execs = set()
    for is_grant, objects, privs, grantees in _grants():
        if is_grant and grantees == ["authenticated"]:
            for name, _ in privs:
                if name == "execute":
                    execs.update(objects)
    assert "public.vault_session_alias" in execs
    assert "public.may_read" in execs
    assert "public.may_share" in execs


# ------------------------------------------------------------------ gate

def test_gate_functions_are_security_definer_and_default_deny():
    for name in ("may_read", "may_share", "vault_session_alias"):
        assert _is_security_definer(name), f"{name} must be SECURITY DEFINER"
    body = _function_body("may_read")
    assert "return false" in body  # the fallthrough is NO (spec 4.1)
    assert "vault_access_keys" in body
    assert "revoked_at is null" in body
    assert "p_who = v_item.alias" in body


def test_may_share_is_citizen_and_public_only():
    body = _function_body("may_share")
    assert "visibility = 'PUBLIC'" in body
    assert "vault_access_keys" not in body  # a key never confers share


def test_triggers_cover_the_kept_for_good_structures():
    triggers = {
        (s.trigname, s.relation.relname)
        for s in STMTS
        if isinstance(s, CreateTrigStmt)
    }
    assert triggers == {
        ("trg_vault_items_saved_lock", "vault_items"),
        ("trg_vault_events_append_only", "vault_events"),
        ("trg_vault_items_delete_event", "vault_items"),
        ("trg_vault_items_stats", "vault_items"),
        ("trg_vault_items_updated_at", "vault_items"),
    }
    assert "VAULT_SAVED_LOCK" in _function_body("vault_guard_saved_lifecycle")
    assert "VAULT_EVENTS_APPEND_ONLY" in _function_body("vault_guard_events_append_only")
    assert "DELETE_BY_DIRECTOR" in _function_body("vault_record_item_delete")


# ---------------------------------------------------------------- ledger

def test_new_migration_is_registered_pending_with_matching_metadata():
    reconcile = _load_tool("reconcile_pending", ROOT / "tools" / "reconcile_pending_migration_ledger.py")
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    entries = [e for e in ledger["pending"] if e["version"] == "20261130120000"]
    assert len(entries) == 1
    entry = entries[0]
    assert entry["name"] == "smart_vault_layer_v1"
    assert entry["status"] == "PENDING_REVIEW_NOT_PRODUCTION_APPLIED"
    assert {k: entry[k] for k in ("sha256", "bytes", "statement_count")} == reconcile.metadata(MIGRATION)
    versions = [str(e["version"]) for e in ledger["pending"]]
    assert versions == sorted(versions)


# --------------------------------------------------------------- backfill

def _entry(**over):
    base = {
        "intelligent_block_id": "IB-TEST-1",
        "smart_note_id": "SN-TEST",
        "title": "t",
        "lifecycle_state": "ACTIVE",
        "scope": "PRIVATE",
        "publication_scope": None,
        "projection_path": "BRAIN/x.md",
        "canonical_brain_path": None,
        "capture_file": ".naya/capture/x.json",
        "page_hash": "ph",
        "content_hash": "ch",
        "published_via": None,
        "provenance": {"event_id": "e"},
    }
    base.update(over)
    return base


def test_backfill_fixture_mapping():
    assert backfill.map_entry(_entry())["visibility"] == "PRIVATE"
    assert backfill.map_entry(_entry(publication_scope="PUBLIC_DERIVED_VIEW"))["visibility"] == "PUBLIC"
    assert backfill.map_entry(
        _entry(publication_scope="PUBLIC_DERIVED_VIEW_BY_HUMAN_DIRECTOR_REQUEST")
    )["visibility"] == "PUBLIC"
    assert backfill.map_entry(_entry(publication_scope="PRIVATE"))["visibility"] == "PRIVATE"
    assert backfill.map_entry(_entry(scope="ALL_SEATS"))["visibility"] == "CIRCLE"
    assert backfill.map_entry(_entry(scope=None))["visibility"] == "PRIVATE"
    # hash precedence: page hash wins; content hash is the fallback kind.
    row = backfill.map_entry(_entry())
    assert row["body_ref"]["content_hash"] == "ph" and row["body_ref"]["hash_kind"] == "page"
    row = backfill.map_entry(_entry(page_hash=None))
    assert row["body_ref"]["content_hash"] == "ch" and row["body_ref"]["hash_kind"] == "content"
    # body path precedence: projection, then canonical, then capture.
    assert backfill.map_entry(_entry())["body_ref"]["path"] == "BRAIN/x.md"
    assert backfill.map_entry(_entry(projection_path=None))["body_ref"]["path"] == ".naya/capture/x.json"
    # source: the door's stamp survives; everything else is the backfill.
    assert backfill.map_entry(_entry(published_via="publish-note"))["source"] == "publish-note"
    assert backfill.map_entry(_entry())["source"] == "sync-backfill"
    # residue: no hash at all maps to nothing, and is named, not dropped.
    assert backfill.map_entry(_entry(page_hash=None, content_hash=None)) is None
    # unmapped vocabulary aborts, naming the value.
    with pytest.raises(ValueError):
        backfill.map_entry(_entry(publication_scope="SOMETHING_NEW"))
    with pytest.raises(ValueError):
        backfill.map_entry(_entry(lifecycle_state="SOMETHING_NEW"))


def test_backfill_duplicate_mapped_ib_aborts():
    with pytest.raises(ValueError):
        backfill.partition_entries([_entry(), _entry()])


def test_backfill_real_registry_parity():
    if not REGISTRY.is_file():
        pytest.skip("registry not present in this checkout")
    data = backfill.load_registry(REGISTRY)
    report = backfill.build_report(data["entries"], data["corpus_manifest_hash"], registry_dir=ROOT)
    assert report["manifest_parity"] is True
    assert report["entries"] == 3648
    assert report["mapped"] == 3642
    assert report["by_lifecycle"] == {"ACTIVE": 2681, "RETIRED": 927, "SUPERSEDED": 34}
    assert report["by_visibility"] == {"PUBLIC": 39, "PRIVATE": 3603}
    assert report["by_hash_kind"] == {"page": 3617, "content": 25}
    assert {r["smart_note_id"] for r in report["residue_no_hash"]} == {
        "SN-018", "SN-035", "SN-0501", "SN-0522", "SN-0523", "SN-0524",
    }
    assert len(report["body_missing_at_tip"]) == 6


def test_backfill_emitted_sql_parses_and_is_fail_closed():
    fixture = [
        _entry(),
        _entry(intelligent_block_id="IB-TEST-2", publication_scope="PUBLIC_DERIVED_VIEW"),
        _entry(intelligent_block_id="IB-TEST-3", page_hash=None, content_hash=None),
    ]
    manifest = backfill.canonical_manifest(fixture)
    sql = backfill.emit_sql(fixture, backfill.Q1_SENTINEL, manifest)
    parse_sql(sql)  # the genuine parser accepts the generated file
    assert "VAULT_BACKFILL_Q1_UNRESOLVED" in sql
    assert "VAULT_BACKFILL_PARITY_FAIL" in sql
    assert "SN-TEST" in sql
    named = backfill.emit_sql(fixture, "team-naya-named-by-shawn", manifest)
    parse_sql(named)
    assert "'team-naya-named-by-shawn'" in named
