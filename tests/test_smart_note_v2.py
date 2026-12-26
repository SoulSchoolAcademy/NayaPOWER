import json
import re
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("smart_note_v2", ROOT / "tools" / "smart_note_v2.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def test_general_capture_discovery_is_not_filename_hardcoded():
    assert mod.changed_capture(["README.md", ".naya/capture/ANY-NAME.json"]) == [".naya/capture/ANY-NAME.json"]

def test_capture_discovery_returns_batch_sorted_not_aborted():
    # Problem A repair (GAP-20): a batch is discovered, never aborted. The
    # proof workflow processes each capture in sorted order, each with its
    # own SMART-NOTE-<capture_id> identity. This test fails on the pre-repair
    # code (SystemExit SMART_NOTE_CAPTURE_BATCH_NOT_YET_SUPPORTED).
    assert mod.changed_capture([
        ".naya/capture/c.json",
        "README.md",
        ".naya/capture/a.json",
        ".naya/capture/b.json",
    ]) == [".naya/capture/a.json", ".naya/capture/b.json", ".naya/capture/c.json"]

def test_capture_discovery_dedupes_and_ignores_non_captures():
    assert mod.changed_capture([
        ".naya/capture/b.json",
        ".naya/capture/b.json",
        ".naya/capture/x.md",
        "BRAIN/05-MEMORY/SMART-NOTES/a.md",
    ]) == [".naya/capture/b.json"]

def test_capture_discovery_empty_when_no_captures():
    assert mod.changed_capture(["README.md", "tools/x.py"]) == []


def test_capture_discovery_existing_only_ignores_deleted_capture_paths(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    capture_dir = Path(".naya/capture")
    capture_dir.mkdir(parents=True)
    live = capture_dir / "live.json"
    live.write_text("{}", encoding="utf-8")
    deleted = capture_dir / "deleted.json"

    assert mod.changed_capture(
        [str(deleted), str(live)], existing_only=True
    ) == [".naya/capture/live.json"]

def test_machine_registry_contains_exact_private_block_pointer():
    reg = json.loads((ROOT / ".naya/memory/smart-notes/index.json").read_text(encoding="utf-8"))
    entry = next(e for e in reg["entries"] if e["intelligent_block_id"] == "IB-SMART-NOTE-20260929-b8f141805fa0d7ae")
    assert entry["scope"] == "PRIVATE"
    # D2 (smart-link generator, #1406): PRIVATE-scope notes are ACTIVE_AUTH_GATED, never bare ACTIVE.
    assert entry["smart_link_status"] == "ACTIVE_AUTH_GATED"
    assert entry["provenance"]["receipt_id"] == "faa4345a-aacd-43f2-ab2f-a991b9681979"

def test_nia_language_has_primary_command_and_safe_ceiling():
    nia = json.loads((ROOT / "BRAIN/00-SPEC/NIA-LANGUAGE-INTENT-V1.json").read_text(encoding="utf-8"))
    assert nia["primary_capture_command"] == "Smart Note this"
    assert nia["primary_capture_intent"] == "CAPTURE_DURABLE_INTELLIGENCE"
    assert nia["maximum_automatic_capture_state"] == "CANDIDATE"
    assert nia["safety"]["may_grant_authority"] is False

def test_historical_checkpoint_binding_uses_object_local_receipt_semantics():
    reg = json.loads((ROOT / ".naya/memory/smart-notes/index.json").read_text(encoding="utf-8"))
    entry = next(e for e in reg["entries"] if e["intelligent_block_id"] == "IB-SMART-NOTE-20260929-b8f141805fa0d7ae")
    assert entry["provenance"]["checkpoint_semantics"] == "MUTABLE_PROJECT_STATE_POINTER"
    assert entry["provenance"]["historical_checkpoint_binding"] == "EXECUTION_RECEIPT_EVIDENCE"
    workflow = (ROOT / ".github/workflows/live-intelligence-commit-proof.yml").read_text(encoding="utf-8")
    assert "RECEIPT_OBJECT_LOCAL_SNAPSHOT" in workflow

def test_smart_note_command_is_standing_authority_for_same_note_lifecycle():
    nia = (ROOT / "BRAIN/00-SPEC/0006-NIA-LANGUAGE-INTENT-CONTRACT-V1.md").read_text(encoding="utf-8")
    assert "No second `DEPLOY` confirmation is required" in nia
    assert "One command, one complete Smart Note lifecycle" in nia
    assert "does **not** authorize unrelated product releases" in nia

def test_registered_smart_link_is_active_and_exact():
    reg = json.loads((ROOT / ".naya/memory/smart-notes/index.json").read_text(encoding="utf-8"))
    entry = next(e for e in reg["entries"] if e["intelligent_block_id"] == "IB-SMART-NOTE-20260929-b8f141805fa0d7ae")
    assert entry["smart_link_status"] == "ACTIVE_AUTH_GATED"  # D2: PRIVATE scope, see above
    assert entry["projection_status"] == "GITHUB_BRAIN_PUBLISHED"
    assert entry["smart_link"].startswith("https://github.com/SoulSchoolAcademy/NayaPOWER/blob/main/BRAIN/05-MEMORY/SMART-NOTES/")
    assert entry["smart_note_id"] == "SN-001"
    assert entry["canonical_brain_path"].replace('\\','/').endswith('/SN-001/IB-SMART-NOTE-20260929-b8f141805fa0d7ae.md')

def test_human_smart_note_projection_lives_in_brain_memory_hierarchy():
    entry_path = ROOT / "BRAIN/05-MEMORY/SMART-NOTES/2026/09/29/SYSTEM-INTELLIGENCE/SMART-NOTE-SYSTEM/OFFICIAL-SMART-NOTE-FORMAT/SN-001/IB-SMART-NOTE-20260929-b8f141805fa0d7ae.md"
    assert entry_path.exists()
    text = entry_path.read_text(encoding="utf-8")
    for section in [
        "IN A NUTSHELL", "HUMAN NOTE", "CHILD NOTE", "GRANDMA NOTE", "NAYA NOTE",
        "MACHINE NOTE", "LEARNING LESSON", "WHAT IT MEANS", "WHAT'S IN IT FOR YOU",
        "HOW TO APPLY / HOW TO USE", "HOW IT CONNECTS", "PROOF / PROVENANCE", "TRUTH BOUNDARY"
    ]:
        assert section in text
    assert "IB-SMART-NOTE-20260929-b8f141805fa0d7ae" in text

def test_projection_generator_targets_brain_and_preserves_private_default():
    assert "BRAIN_SMART_NOTE_ROOT" in mod.__dict__
    assert str(mod.BRAIN_SMART_NOTE_ROOT).replace("\\", "/").endswith("BRAIN/05-MEMORY/SMART-NOTES")
    private_capture = {
        "source": {"captured_at": "2026-09-29"},
        "category": "SYSTEM_INTELLIGENCE",
        "topic": "SMART_NOTE_SYSTEM",
        "subtopic": "OFFICIAL_FORMAT",
        "projection": {}
    }
    p = mod.projection_path(private_capture, "IB-TEST")
    assert "BRAIN/05-MEMORY/SMART-NOTES/2026/09/29" in str(p).replace("\\", "/")
    assert "/SN-" in str(p).replace("\\", "/")

def test_sn002_is_registered_to_live_canonical_runtime():
    reg = json.loads((ROOT / ".naya/memory/smart-notes/index.json").read_text(encoding="utf-8"))
    entry = next(e for e in reg["entries"] if e.get("smart_note_id") == "SN-002")
    assert entry["intelligent_block_id"] == "IB-SMART-NOTE-20260929-sn002-smart-note-node-flow"
    assert entry["provenance"]["receipt_id"] == "102d900e-1dc0-44ce-bde4-9d8d668f4d60"
    assert entry["proven_relationship"]["source_id"] == "NAYA-KERNEL-KNOW"
    assert entry["proven_relationship"]["relationship_type"] == "PRODUCES"
    assert entry["proof_boundary"]["universal_nine_node_binding"] == "NOT_PROVEN"

def _max_allocated_sn_number():
    reg = json.loads((ROOT / ".naya/memory/smart-notes/index.json").read_text(encoding="utf-8"))
    nums = [int(m.group(1)) for e in reg.get("entries", [])
            for m in [re.fullmatch(r"SN-(\d+)", str(e.get("smart_note_id", "")))] if m]
    return reg, max(nums) if nums else 0




def test_explicit_smart_note_id_is_honored(tmp_path):
    # Isolated registry: the live registry owns SN-9999 since 2026-11-12
    # (retired-test-fixture lifecycle record
    # IB-SMART-NOTE-20261022-sn9999-live-fire-test-lifecycle), so the
    # honored-id behavior must not depend on live registry content.
    m = _problem_b_fresh_module(tmp_path)
    m.REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    m.REGISTRY.write_text(json.dumps({
        "sequence_policy": {"next_sequence": 458},
        "entries": [],
    }), encoding="utf-8")
    capture = {"smart_note_id": "SN-9999", "source": {"captured_at": "2026-09-30"}}
    assert m.allocate_smart_note_id(capture, "IB-EXPLICIT") == "SN-9999"


def test_explicit_smart_note_id_collision_fails_closed(tmp_path):
    m = _problem_b_fresh_module(tmp_path)
    m.REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    m.REGISTRY.write_text(json.dumps({
        "sequence_policy": {"next_sequence": 458},
        "entries": [
            {"smart_note_id": "SN-0457", "intelligent_block_id": "IB-FIRST-CLAIM"}
        ],
    }), encoding="utf-8")
    capture = {"smart_note_id": "SN-0457", "source": {"captured_at": "2026-10-06"}}
    try:
        m.reserve_smart_note_id(capture, "IB-STALE-CLAIM")
    except SystemExit as exc:
        assert str(exc).startswith("SMART_NOTE_ID_COLLISION:SN-0457:")
        assert "owned_by=IB-FIRST-CLAIM" in str(exc)
        assert "requested_by=IB-STALE-CLAIM" in str(exc)
    else:
        raise AssertionError("duplicate explicit Smart Note ID must fail closed")


def test_explicit_smart_note_id_is_idempotent_for_same_block(tmp_path):
    m = _problem_b_fresh_module(tmp_path)
    m.REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    m.REGISTRY.write_text(json.dumps({
        "sequence_policy": {"next_sequence": 458},
        "entries": [
            {"smart_note_id": "SN-0457", "intelligent_block_id": "IB-FIRST-CLAIM"}
        ],
    }), encoding="utf-8")
    capture = {"smart_note_id": "SN-0457", "source": {"captured_at": "2026-10-06"}}
    assert m.reserve_smart_note_id(capture, "IB-FIRST-CLAIM") == "SN-0457"


def test_stale_sequence_skips_occupied_smart_note_id(tmp_path):
    m = _problem_b_fresh_module(tmp_path)
    m.REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    m.REGISTRY.write_text(json.dumps({
        "sequence_policy": {"next_sequence": 457},
        "entries": [
            {"smart_note_id": "SN-0457", "intelligent_block_id": "IB-EXISTING"},
            {"smart_note_id": "SN-0458", "intelligent_block_id": "IB-EXISTING-2"},
        ],
    }), encoding="utf-8")
    capture = {"source": {"captured_at": "2026-10-06"}}
    assert m.reserve_smart_note_id(capture, "IB-NEW") == "SN-459"

def test_explicit_id_fails_if_registry_has_mixed_owners(tmp_path):
    m = _problem_b_fresh_module(tmp_path)
    m.REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    m.REGISTRY.write_text(json.dumps({
        "sequence_policy": {"next_sequence": 458},
        "entries": [
            {"smart_note_id": "SN-0457", "intelligent_block_id": "IB-SAME"},
            {"smart_note_id": "SN-0457", "intelligent_block_id": "IB-OTHER"},
        ],
    }), encoding="utf-8")
    capture = {"smart_note_id": "SN-0457", "source": {"captured_at": "2026-10-06"}}
    try:
        m.reserve_smart_note_id(capture, "IB-SAME")
    except SystemExit as exc:
        assert "owned_by=IB-OTHER" in str(exc)
    else:
        raise AssertionError("mixed ownership must fail closed even if one owner matches")


def test_update_registry_rejects_injected_colliding_reserved_id(tmp_path):
    m = _problem_b_fresh_module(tmp_path)
    first_cap, first_ver, first_proj = _problem_b_inputs(m, tmp_path, "IB-FIRST")
    first = m.update_registry(first_cap, first_ver, first_proj)
    assert first["smart_note_id"] == "SN-001"

    second_cap, second_ver, second_proj = _problem_b_inputs(m, tmp_path, "IB-SECOND")
    try:
        m.update_registry(second_cap, second_ver, second_proj, sn_id="SN-001")
    except SystemExit as exc:
        assert str(exc).startswith("SMART_NOTE_ID_COLLISION:SN-001:")
    else:
        raise AssertionError("direct sn_id injection must not bypass ownership validation")


def test_sequence_policy_advances_after_sn002():
    reg, maxn = _max_allocated_sn_number()
    assert reg["sequence_policy"]["next_sequence"] == maxn + 1
    assert mod.allocate_smart_note_id({"source": {"captured_at": "2026-09-29"}}, "IB-NEW") == f"SN-{maxn + 1:03d}"


def test_projection_workflow_publishes_active_verified_public_projection():
    workflow = (ROOT / ".github/workflows/live-intelligence-commit-proof.yml").read_text(encoding="utf-8")
    assert 'e.get("smart_link_status") in {"ACTIVE", "ACTIVE_AUTH_GATED", "READY"}' in workflow
    assert 'e.get("smart_link_status")=="READY"' not in workflow


def test_projection_workflow_does_not_allocate_intelligent_block_identity():
    workflow = (ROOT / ".github/workflows/live-intelligence-commit-proof.yml").read_text(encoding="utf-8")
    assert 'ib="IB-SMART-NOTE-"+capture["capture_id"]' not in workflow
    assert '"intelligent_block_id"' in workflow


def test_projection_workflow_stages_brain_projection_and_registry():
    workflow = (ROOT / ".github/workflows/live-intelligence-commit-proof.yml").read_text(encoding="utf-8")
    assert "git add BRAIN/05-MEMORY/SMART-NOTES .naya/memory/smart-notes" in workflow


def test_sequence_policy_advances_past_sn003():
    reg, maxn = _max_allocated_sn_number()
    assert reg["sequence_policy"]["next_sequence"] == maxn + 1
    assert mod.allocate_smart_note_id({"source": {"captured_at": "2026-09-29"}}, "IB-NEW") == f"SN-{maxn + 1:03d}"


def test_live_intelligence_proof_is_capture_triggered_not_arbitrary_main_push():
    workflow = (ROOT / ".github/workflows/live-intelligence-commit-proof.yml").read_text(encoding="utf-8")
    assert '".naya/capture/**"' in workflow

def _verify_for_lesson(lesson, block_id="IB-SN004-TEST"):
    return {
        "persisted": {
            "block": {
                "intelligent_block_id": block_id,
                "content": {"lesson": json.dumps(lesson)},
                "owner_scope": "PRIVATE",
                "understanding_state": "CANDIDATE",
            },
            "event": {"id": "EV-SN004"},
            "lineage": {"id": "LIN-SN004"},
            "relationship": {"relationship_id": "REL-SN004"},
            "index": {"id": "IDX-SN004"},
            "checkpoint": {"id": "CP-SN004"},
            "receipt": {"id": "REC-SN004"},
        }
    }


def _private_sn004_capture():
    return {
        "title": "SN-004 regression",
        "source": {"captured_at": "2026-09-29"},
        "projection": {},
        "category": "SYSTEM_INTELLIGENCE",
        "topic": "NAYA_STANDING_LAW",
        "subtopic": "ACT_FIRST_AUTONOMY",
    }


def test_renderer_accepts_persisted_sn004_string_views_without_inventing_relationship_types(tmp_path):
    legacy = {
        "essence": "legacy essence",
        "human_view": "legacy human view",
        "simple_view": "legacy simple view",
        "naya_view": "legacy naya view",
        "machine_view": {"automatic_truth_ceiling": "CANDIDATE"},
        "connections": ["legacy untyped connection"],
        "decisions": ["preserve evidence"],
        "priority": "legacy priority",
        "uncertainty": "legacy uncertainty",
    }
    original = json.loads((ROOT / ".naya/capture/SMART-NOTE-20260929-sn004-shawn-standing-law.json").read_text(encoding="utf-8"))["intelligence"]
    # These meaning fields are unchanged from the original persisted SN-004.
    legacy["learning_lesson"] = original["learning_lesson"]
    legacy["applicability"] = original["applicability"]
    verify = _verify_for_lesson(legacy)
    before = json.dumps(verify, sort_keys=True)
    path = mod.render(_private_sn004_capture(), verify, private_root=tmp_path)
    rendered = path.read_text(encoding="utf-8")
    assert legacy["learning_lesson"] in rendered
    assert legacy["applicability"] in rendered
    assert "**Truth state:** CANDIDATE" in rendered
    assert json.dumps(verify, sort_keys=True) == before
    assert "legacy human view" in rendered
    assert "legacy simple view" in rendered
    assert "legacy naya view" in rendered
    assert "- legacy untyped connection" in rendered
    assert "**RELATED_TO**" not in rendered
    assert str(path).startswith(str(tmp_path))


def test_renderer_preserves_current_structured_sn004_shape(tmp_path):
    capture = json.loads((ROOT / ".naya/capture/SMART-NOTE-20260929-sn004-shawn-standing-law.json").read_text(encoding="utf-8"))
    intelligence = capture["intelligence"]
    path = mod.render(_private_sn004_capture(), _verify_for_lesson(intelligence, "IB-SN004-STRUCTURED"), private_root=tmp_path)
    rendered = path.read_text(encoding="utf-8")
    assert intelligence["human_view"]["meaning"] in rendered
    assert intelligence["simple_view"]["child"] in rendered
    assert intelligence["naya_view"]["purpose"] in rendered
    assert "**SUPPORTS**" in rendered
    assert intelligence["learning_lesson"] in rendered
    assert intelligence["human_view"]["simple_rule"] in rendered
    # The structured rule wins over the applicability fallback.
    assert intelligence["applicability"] not in rendered


def test_private_projection_still_fails_closed_without_authenticated_private_surface():
    try:
        mod.render(
            _private_sn004_capture(),
            _verify_for_lesson({"essence": "private", "connections": [], "decisions": []}, "IB-PRIVATE-DENIED"),
        )
    except SystemExit as exc:
        assert str(exc) == "PRIVATE_PROJECTION_REQUIRES_AUTHENTICATED_PRIVATE_SURFACE"
    else:
        raise AssertionError("expected private projection to fail closed")


def test_registry_reconciles_exact_persisted_lesson_with_complete_runtime_refs(tmp_path, monkeypatch):
    import hashlib

    capture = _private_sn004_capture()
    intelligence = {"essence": "Retain exact meaning", "human_view": "Read before acting"}
    # Same serialization used by the workflow's capture reconciliation.
    lesson = json.dumps(intelligence, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    verify = _verify_for_lesson(intelligence, "IB-CANONICAL-REUSE")
    verify["persisted"]["block"]["content"]["lesson"] = lesson
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", tmp_path / "index.json")
    monkeypatch.setattr(mod, "BRAIN_SMART_NOTE_ROOT", tmp_path / "BRAIN")
    projection = tmp_path / "BRAIN" / "note.md"
    mod.update_registry(capture, verify, projection)
    registry = json.loads(mod.REGISTRY.read_text(encoding="utf-8"))
    digest = hashlib.sha256(lesson.encode()).hexdigest()
    # Exercise the actual workflow consumer's lookup and reference names.
    exact = next((entry for entry in registry["entries"]
                  if entry.get("content_hash") == digest), None)
    assert exact is not None, "The persisted note must be reusable by exact content hash"
    assert exact["intelligent_block_id"] == "IB-CANONICAL-REUSE"
    refs = exact["provenance"]
    assert refs["event_id"] == verify["persisted"]["event"]["id"]
    assert refs["lineage_id"] == verify["persisted"]["lineage"]["id"]
    assert refs["relationship_id"] == verify["persisted"]["relationship"]["relationship_id"]
    assert refs["runtime_index_id"] == verify["persisted"]["index"]["id"]
    assert refs["checkpoint_id"] == verify["persisted"]["checkpoint"]["id"]
    assert refs["receipt_id"] == verify["persisted"]["receipt"]["id"]
    assert exact["truth_state"] == "CANDIDATE"
    changed_digest = hashlib.sha256((lesson + " ").encode()).hexdigest()
    assert all(entry.get("content_hash") != changed_digest for entry in registry["entries"])


def test_registry_hash_survives_noncanonical_lesson_serialization(tmp_path, monkeypatch):
    """The writer's content_hash must match the workflow reader's digest even when
    the persisted lesson string is valid JSON with different key order/spacing
    than the canonical form (e.g. as re-serialized by the database)."""
    import hashlib

    capture = _private_sn004_capture()
    intelligence = {"essence": "Retain exact meaning", "human_view": "Read before acting"}
    # Deliberately non-canonical: reversed key order + spaces, same object.
    lesson = json.dumps(intelligence, sort_keys=False, separators=(", ", ": "), ensure_ascii=False)
    assert lesson != json.dumps(intelligence, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    verify = _verify_for_lesson(intelligence, "IB-NONCANONICAL")
    verify["persisted"]["block"]["content"]["lesson"] = lesson
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", tmp_path / "index.json")
    monkeypatch.setattr(mod, "BRAIN_SMART_NOTE_ROOT", tmp_path / "BRAIN")
    projection = tmp_path / "BRAIN" / "note.md"
    mod.update_registry(capture, verify, projection)
    registry = json.loads(mod.REGISTRY.read_text(encoding="utf-8"))
    # The workflow reader's formula: canonical JSON of capture["intelligence"].
    reader_digest = hashlib.sha256(
        json.dumps(intelligence, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()
    exact = next((entry for entry in registry["entries"]
                  if entry.get("content_hash") == reader_digest), None)
    assert exact is not None, "content_hash must equal the reader's canonical digest"
    assert exact["intelligent_block_id"] == "IB-NONCANONICAL"


def test_registry_hash_plain_string_lesson_is_stable(tmp_path, monkeypatch):
    """Non-JSON lessons (plain strings) hash as-is and remain stable."""
    import hashlib

    capture = _private_sn004_capture()
    verify = _verify_for_lesson({"x": 1}, "IB-PLAIN")
    verify["persisted"]["block"]["content"]["lesson"] = "Preserve provenance before applying retained intelligence."
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", tmp_path / "index.json")
    monkeypatch.setattr(mod, "BRAIN_SMART_NOTE_ROOT", tmp_path / "BRAIN")
    projection = tmp_path / "BRAIN" / "note.md"
    mod.update_registry(capture, verify, projection)
    registry = json.loads(mod.REGISTRY.read_text(encoding="utf-8"))
    expected = hashlib.sha256(
        "Preserve provenance before applying retained intelligence.".encode()).hexdigest()
    assert registry["entries"][0]["content_hash"] == expected


def test_resolve_runtime_connections_maps_smart_note_ids_to_canonical_blocks():
    registry = {"entries": [
        {"smart_note_id": "SN-003", "intelligent_block_id": "IB-CONTINUATION"},
        {"smart_note_id": "SN-014", "intelligent_block_id": "IB-COMPOUNDING"},
    ]}
    capture = {"intelligence": {"connections": [
        {"type": "SUPPORTS", "target": "SN-014 — The Compounding Imperative"},
        {"type": "REFINES", "target": "SN-003 — Continuation Engine"},
        {"type": "MADE_UP_EDGE", "target": "SN-014"},
        {"type": "SUPPORTS", "target": "unresolved prose"},
        {"type": "SUPPORTS", "target": "SN-014 — duplicate"},
    ]}}
    assert mod.resolve_runtime_connections(capture, registry) == [
        {"target_block_id": "IB-COMPOUNDING", "relationship_type": "SUPPORTS"},
        {"target_block_id": "IB-CONTINUATION", "relationship_type": "REFINES"},
    ]


def test_live_capture_threads_only_resolved_connections_to_writer():
    workflow = (ROOT / ".github/workflows/live-intelligence-commit-proof.yml").read_text(encoding="utf-8")
    assert "resolve_runtime_connections(capture,registry)" in workflow
    assert '"p_connections":resolved_connections' in workflow


def test_prime_judgment_law_is_locked_into_agent_operating_contracts_and_capture():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    master = (ROOT / ".naya/MASTER-DIRECTOR-ULTRA-OPTIMIZATION-V1.md").read_text(encoding="utf-8")
    protocol = (ROOT / "BRAIN/04-INTELLIGENCE/0005-SMART-NODE-INTELLIGENT-BLOCK-PROTOCOL-V1.md").read_text(encoding="utf-8")
    cold = (ROOT / "NAYA-ACTIVATION/00-MASTER-COLD-NAYA-ACTIVATION.md").read_text(encoding="utf-8")
    capture = json.loads((ROOT / ".naya/capture/SMART-NOTE-20260930-sn016-prime-judgment-rule.json").read_text(encoding="utf-8"))
    assert "PRIME JUDGMENT LAW — JUDGMENT BEFORE BLIND OBEDIENCE" in agents
    assert "I was told to" in agents
    assert "Prime Judgment Rule — Judgment Before Blind Obedience" in master
    assert "## 22. Prime Judgment Law — Judgment Before Blind Obedience" in protocol
    assert "instruction is not proof of correctness" in cold.lower()
    assert capture["smart_note_id"] == "SN-016"
    assert capture["intelligence"]["machine_view"]["instruction_is_proof"] is False
    assert capture["intelligence"]["machine_view"]["human_authority_preserved"] is True
    assert capture["intelligence"]["machine_view"]["automatic_truth_ceiling"] == "CANDIDATE"

def test_live_workflow_honors_private_publication_authorization_without_bare_active():
    """A PRIVATE canonical Block may publish an explicitly authorized derived view,
    but its Smart Link status remains ACTIVE_AUTH_GATED rather than bare ACTIVE."""
    workflow = (ROOT / ".github/workflows/live-intelligence-commit-proof.yml").read_text(encoding="utf-8")
    assert 'expected_status="ACTIVE_AUTH_GATED" if e.get("scope")=="PRIVATE" else "ACTIVE"' in workflow
    assert '{"ACTIVE", "ACTIVE_AUTH_GATED", "READY"}' in workflow
    # Preserve the fail-closed private path: publication is decided by the canonical
    # projector, not by weakening PRIVATE into public inside the workflow.
    assert 'elif e.get("scope")=="PRIVATE":' in workflow
    assert 'assert e["projection_status"]=="PRIVATE_RENDER_VERIFIED"' in workflow
    assert 'assert e["smart_link_status"]=="PENDING_PRIVATE_PROJECTION"' in workflow


# --- Problem B regression: concurrent registry writers must not lose updates ---
# 2026-10-05: update_registry() did read-modify-write with no lock; two
# concurrent writers both allocated the same SN and the last writer won,
# dropping the other's entry. The registry_transaction (flock + atomic
# commit) serializes writers. These tests pin the fix.

def _problem_b_fresh_module(tmp_path):
    """Load smart_note_v2 with ROOT pointed at an isolated temp dir."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "smart_note_v2_isolated", ROOT / "tools" / "smart_note_v2.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT = tmp_path
    m.REGISTRY = tmp_path / ".naya" / "memory" / "smart-notes" / "index.json"
    m.BRAIN_SMART_NOTE_ROOT = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    return m

def _problem_b_inputs(m, tmp_path, ib_id):
    capture = {"title": f"Note {ib_id}", "category": "SMART_NOTE",
               "source": {"captured_at": "2026-10-05T00:00:00Z"}}
    block = {"intelligent_block_id": ib_id,
             "content": {"lesson": json.dumps({"lesson": f"lesson-{ib_id}"})},
             "understanding_state": "CANDIDATE", "owner_scope": "PRIVATE"}
    verify = {"persisted": {"block": block,
              "event": {"id": "e1"}, "lineage": {"id": "l1"},
              "relationship": {"relationship_id": "r1"},
              "index": {"id": "i1"}, "checkpoint": {"id": "c1"},
              "receipt": {"id": "rc1"}}}
    proj = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES" / "proj.md"
    proj.parent.mkdir(parents=True, exist_ok=True)
    proj.write_text("# test", encoding="utf-8")
    return capture, verify, proj

def test_concurrent_registry_writers_lose_no_updates(tmp_path):
    import threading
    m = _problem_b_fresh_module(tmp_path)
    errors = []
    def writer(ib):
        try:
            cap, ver, proj = _problem_b_inputs(m, tmp_path, ib)
            m.update_registry(cap, ver, proj)
        except Exception as e:  # noqa: BLE001 — collected, asserted below
            errors.append(repr(e))
    threads = [threading.Thread(target=writer, args=(f"IB-RACE-{i}",))
               for i in range(10)]
    for t in threads: t.start()
    for t in threads: t.join()
    assert not errors, errors
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    entries = reg["entries"]
    assert len(entries) == 10, f"lost update: {len(entries)}/10 entries"
    sn_ids = [e["smart_note_id"] for e in entries]
    assert len(sn_ids) == len(set(sn_ids)), "duplicate Smart Note IDs allocated"
    # Registry is valid JSON after every concurrent commit (atomic write).
    assert reg["schema"] == "naya.smart-note-projection-index.v1"

def test_concurrent_promotions_serialize_without_loss(tmp_path):
    import threading
    m = _problem_b_fresh_module(tmp_path)
    for i in range(3):
        cap, ver, proj = _problem_b_inputs(m, tmp_path, f"IB-PROM-{i}")
        m.update_registry(cap, ver, proj)
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    sn_ids = [e["smart_note_id"] for e in reg["entries"]]
    types = ["behavioral_test", "independent_verification", "reproduction"]
    # Guard requires 64-hex content hashes (2026-10-06 wiring) — use deterministic
    # valid hashes instead of the old "h{i}" placeholders.
    import hashlib as _hl
    bundle = [{"type": types[i % 3], "source": "s",
               "content_hash": _hl.sha256(f"test-content-{i}".encode()).hexdigest(),
               "gatherer": f"g{i}", "gathered_at": "2026-10-05T00:00:00Z"}
              for i in range(3)]
    errors = []
    def promoter(sn_id):
        try:
            m.promote_note(sn_id, bundle, "tester")
        except Exception as e:  # noqa: BLE001
            errors.append(repr(e))
    threads = [threading.Thread(target=promoter, args=(s,)) for s in sn_ids]
    for t in threads: t.start()
    for t in threads: t.join()
    assert not errors, errors
    reg2 = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    verified = [e for e in reg2["entries"] if e.get("truth_state") == "VERIFIED"]
    assert len(verified) == 3, f"promotion lost: {len(verified)}/3 verified"

def test_idempotent_recapture_keeps_smart_note_id(tmp_path):
    """Re-capturing the same intelligent block returns its SN (no sequence burn)."""
    m = _problem_b_fresh_module(tmp_path)
    cap, ver, proj = _problem_b_inputs(m, tmp_path, "IB-IDEMPOTENT")
    first = m.update_registry(cap, ver, proj)
    second = m.update_registry(cap, ver, proj)
    assert first["smart_note_id"] == second["smart_note_id"]
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    assert len(reg["entries"]) == 1


# --- Projection-path race regression: concurrent projectors must derive ---
# --- directories from authoritative reservations, never advisory pre-reads --
# 2026-10-05: projection_path() allocated an advisory SN *before* the
# registry transaction, so N concurrent projectors could pick the same SN
# directory and collide/clobber. reserve_smart_note_id() closes it: the
# directory is derived from the authoritatively reserved ID. These tests
# pin the fix at the projection seam (not the registry seam).

def _race_capture(ib_id):
    return {
        "title": f"Race note {ib_id}",
        "category": "SMART_NOTE",
        "topic": "CONCURRENCY",
        "subtopic": "PROJECTION_RACE",
        "source": {"captured_at": "2026-10-05T00:00:00Z"},
        "projection": {},
    }

def _race_verify(ib_id):
    lesson = json.dumps({"essence": f"essence-{ib_id}", "lesson": f"lesson-{ib_id}"})
    return {"persisted": {"block": {
        "intelligent_block_id": ib_id,
        "content": {"lesson": lesson},
        "understanding_state": "CANDIDATE",
        "owner_scope": "PUBLIC",
    }, "event": {"id": "e"}, "lineage": {"id": "l"},
      "relationship": {"relationship_id": "r"}, "index": {"id": "i"},
      "checkpoint": {"id": "c"}, "receipt": {"id": "rc"}}}

def test_concurrent_projectors_derive_distinct_directories(tmp_path):
    """N concurrent projectors → N distinct SN directories, zero clobbering."""
    import threading
    m = _problem_b_fresh_module(tmp_path)
    N = 20
    errors = []
    results = {}
    lock = threading.Lock()
    def projector(i):
        try:
            ib = f"IB-PROJ-RACE-{i:03d}"
            cap, ver = _race_capture(ib), _race_verify(ib)
            sn = m.reserve_smart_note_id(cap, ib)
            p = m.render(cap, ver, sn_id=sn)
            entry = m.update_registry(cap, ver, p, sn_id=sn)
            with lock:
                results[ib] = (sn, str(p), entry["smart_note_id"])
        except Exception as e:  # noqa: BLE001 — collected, asserted below
            with lock:
                errors.append(repr(e))
    threads = [threading.Thread(target=projector, args=(i,)) for i in range(N)]
    for t in threads: t.start()
    for t in threads: t.join()
    assert not errors, errors
    assert len(results) == N, f"projector lost: {len(results)}/{N}"
    sns = [v[0] for v in results.values()]
    assert len(set(sns)) == N, f"SN collision among projectors: {sns}"
    dirs = {str(Path(v[1]).parent) for v in results.values()}
    assert len(dirs) == N, "projected directories collided"
    for ib, (sn, p, entry_sn) in results.items():
        assert sn == entry_sn, "registry entry SN must match the reserved SN"
        text = Path(p).read_text(encoding="utf-8")
        assert ib in text, f"file content clobbered for {ib}"
        assert f"/{sn}/" in p.replace("\\", "/")
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    assert len(reg["entries"]) == N, f"registry lost entries: {len(reg['entries'])}/{N}"

def test_concurrent_duplicate_projections_converge_on_existing_sn(tmp_path):
    """Concurrent re-projections of the SAME block converge: one entry,
    stable SN (existing wins), zero errors."""
    import threading
    m = _problem_b_fresh_module(tmp_path)
    ib = "IB-PROJ-DUP"
    errors = []
    entry_sns = []
    lock = threading.Lock()
    def projector():
        try:
            cap, ver = _race_capture(ib), _race_verify(ib)
            sn = m.reserve_smart_note_id(cap, ib)
            p = m.render(cap, ver, sn_id=sn)
            entry = m.update_registry(cap, ver, p, sn_id=sn)
            with lock:
                entry_sns.append(entry["smart_note_id"])
        except Exception as e:  # noqa: BLE001
            with lock:
                errors.append(repr(e))
    threads = [threading.Thread(target=projector) for _ in range(5)]
    for t in threads: t.start()
    for t in threads: t.join()
    assert not errors, errors
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    assert len(reg["entries"]) == 1, "duplicate projections must converge to one entry"
    final_sn = reg["entries"][0]["smart_note_id"]
    assert all(s == final_sn for s in entry_sns), "entry SN must be stable across racers"
    assert reg["entries"][0]["projection_path"].replace('\\','/').endswith(f"/{final_sn}/{ib}.md")

def test_reserve_is_idempotent_for_known_block(tmp_path):
    """Re-reserving a known block returns its SN without burning sequence."""
    m = _problem_b_fresh_module(tmp_path)
    ib = "IB-PROJ-IDEM"
    cap, ver = _race_capture(ib), _race_verify(ib)
    first = m.reserve_smart_note_id(cap, ib)
    p = m.render(cap, ver, sn_id=first)
    m.update_registry(cap, ver, p, sn_id=first)
    seq_before = json.loads(m.REGISTRY.read_text(encoding="utf-8"))["sequence_policy"]["next_sequence"]
    second = m.reserve_smart_note_id(cap, ib)
    assert second == first, "re-reserve must return the existing SN"
    seq_after = json.loads(m.REGISTRY.read_text(encoding="utf-8"))["sequence_policy"]["next_sequence"]
    assert seq_after == seq_before, "re-reserve must not burn a sequence number"

def test_render_with_reserved_sn_id_uses_reserved_directory(tmp_path):
    m = _problem_b_fresh_module(tmp_path)
    ib = "IB-PROJ-DIR"
    cap, ver = _race_capture(ib), _race_verify(ib)
    sn = m.reserve_smart_note_id(cap, ib)
    p = m.render(cap, ver, sn_id=sn)
    ps = str(p).replace("\\", "/")
    assert f"/{sn}/" in ps, "rendered directory must derive from the reserved SN"
    assert ps.startswith(str(m.BRAIN_SMART_NOTE_ROOT).replace("\\", "/"))

def test_projection_path_advisory_fallback_unchanged(tmp_path):
    """Without sn_id=, projection_path keeps its advisory behavior."""
    m = _problem_b_fresh_module(tmp_path)
    cap = _race_capture("IB-PROJ-ADV")
    p = m.projection_path(cap, "IB-PROJ-ADV")
    assert "/SN-001/" in str(p).replace("\\", "/")


# --- Correction lifecycle: superseded intelligence remains provenance, not active retrieval ---
def test_registry_records_capture_lifecycle_metadata(tmp_path):
    m = _problem_b_fresh_module(tmp_path)
    cap, ver, proj = _problem_b_inputs(m, tmp_path, "IB-HISTORICAL")
    cap["lifecycle_state"] = "SUPERSEDED"
    cap["superseded_by_capture_id"] = "capture-r2"
    cap["supersession_reason"] = "Corrected by R2."
    entry = m.update_registry(cap, ver, proj)
    assert entry["lifecycle_state"] == "SUPERSEDED"
    assert entry["superseded_by_capture_id"] == "capture-r2"
    assert entry["supersession_reason"] == "Corrected by R2."


def test_retrieve_ignores_superseded_registry_entries(tmp_path, monkeypatch):
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    old_page = brain / "old.md"
    new_page = brain / "new.md"
    old_page.write_text("# Old\n\n## IN A NUTSHELL\n\nold answer", encoding="utf-8")
    new_page.write_text("# New\n\n## IN A NUTSHELL\n\nactive answer", encoding="utf-8")
    registry_path = tmp_path / "index.json"
    registry_path.write_text(json.dumps(_sealed_registry([
            {
                "smart_note_id": "SN-346",
                "intelligent_block_id": "IB-OLD",
                "title": "Nonstop Loop",
                "category": "SYSTEM_INTELLIGENCE",
                "topic": "GOVERNANCE",
                "subtopic": "OPERATING_CODE",
                "captured_at": "2026-10-05T23:59:59Z",
                "projection_path": "BRAIN/05-MEMORY/SMART-NOTES/old.md",
                "lifecycle_state": "SUPERSEDED",
            },
            {
                "smart_note_id": "SN-0355",
                "intelligent_block_id": "IB-R2",
                "title": "Nonstop Loop",
                "category": "SYSTEM_INTELLIGENCE",
                "topic": "GOVERNANCE",
                "subtopic": "OPERATING_CODE",
                "captured_at": "2026-10-05T00:00:00Z",
                "projection_path": "BRAIN/05-MEMORY/SMART-NOTES/new.md",
                "lifecycle_state": "ACTIVE",
            },
        ], tmp_path)), encoding="utf-8")
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", registry_path)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("nonstop loop governance")
    assert result["retrieved"]["smart_note_id"] == "SN-0355"
    assert result["retrieved"]["intelligent_block_id"] == "IB-R2"
    assert result["explanation"] == "active answer"


# --- Receipt-chain exclusion: consumer fail-closed (SN-4711 cure 2) ---
# A forged-receipt entry is named CHAIN_BROKEN by the door checker and
# excluded from the brain index; retrieval must not serve it either. The
# verdict is the checker's own check_chain, reused — these tests mint
# stamps with the module's own door_receipt_for (the single minting
# authority) and assert exclusion is a pool filter, never a corruption
# refusal, while a machinery failure IS a fail-closed refusal.
def _chain_registry(tmp_path):
    """A validator-clean registry in a three-entry chain state:
    SN-9001 legacy (unstamped, pre-chain), SN-9002 genuine (door stamp
    chained to SN-9001's content_hash), SN-9003 forged (door stamp
    computed against the genesis prev instead of the live tail).
    Captures live under tmp_path/.naya/capture so the checker's
    CaptureIndex resolves them exactly as on the live corpus."""
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    cap_dir = tmp_path / ".naya" / "capture"
    cap_dir.mkdir(parents=True, exist_ok=True)

    def note(sn, ib, page_name, lesson, stamp_prev):
        page = brain / page_name
        page.write_text(f"# {sn}\n\n## IN A NUTSHELL\n\n{lesson}",
                        encoding="utf-8")
        page_hash = mod._page_file_hash(page)
        capture = {
            "smart_note_id": sn,
            "intelligent_block_id": ib,
            "file": f"BRAIN/05-MEMORY/SMART-NOTES/{page_name}",
            "intelligence": {"essence": lesson},
        }
        entry = {
            "smart_note_id": sn,
            "intelligent_block_id": ib,
            "title": lesson,
            "category": "SYSTEM",
            "topic": "GOVERNANCE",
            "subtopic": "",
            "captured_at": "2026-11-24T00:00:00Z",
            "projection_path": f"BRAIN/05-MEMORY/SMART-NOTES/{page_name}",
            "lifecycle_state": "ACTIVE",
            "content_hash": f"content-{sn}",
            "capture_file": f".naya/capture/{ib}.json",
        }
        if stamp_prev is not None:
            capture["published_via"] = "publish-note"
            capture["door_version"] = "1"
            capture["door_receipt"] = mod.door_receipt_for(
                capture, page_hash, stamp_prev)
            entry["published_via"] = "publish-note"
            entry["door_version"] = "1"
            entry["door_receipt"] = capture["door_receipt"]
        (cap_dir / f"{ib}.json").write_text(json.dumps(capture),
                                            encoding="utf-8")
        return entry

    entries = [
        note("SN-9001", "IB-CHAIN-LEGACY", "legacy.md",
             "legacy chain anchor words", None),
        note("SN-9002", "IB-CHAIN-GENUINE", "genuine.md",
             "genuine stamped note zeppelin", "content-SN-9001"),
        note("SN-9003", "IB-CHAIN-FORGED", "forged.md",
             "quixotic forgery unikat", mod.DOOR_GENESIS_PREV),
    ]
    rp = tmp_path / "index.json"
    rp.write_text(json.dumps(_sealed_registry(entries, tmp_path)),
                  encoding="utf-8")
    return rp


def _chain_setup(tmp_path, monkeypatch):
    rp = _chain_registry(tmp_path)
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)
    return rp


def test_chain_broken_ibs_names_only_the_forged_entry(tmp_path, monkeypatch):
    rp = _chain_setup(tmp_path, monkeypatch)
    registry = json.loads(rp.read_text(encoding="utf-8"))
    assert mod._chain_broken_ibs(registry) == {"IB-CHAIN-FORGED"}


def test_retrieve_excludes_chain_broken_entry(tmp_path, monkeypatch):
    _chain_setup(tmp_path, monkeypatch)
    ranked = mod._ranked_candidates("stamped note")
    ranked_ibs = {e["intelligent_block_id"] for _, _, e in ranked}
    assert "IB-CHAIN-GENUINE" in ranked_ibs
    assert "IB-CHAIN-FORGED" not in ranked_ibs
    # The forged note's own unique vocabulary now matches nothing: a
    # plain relevance refusal, never an INDEX_CORRUPT crash.
    try:
        mod.retrieve("quixotic forgery unikat")
    except SystemExit as exc:
        assert str(exc) == "NO_RELEVANT_INTELLIGENCE"
    else:
        raise AssertionError("forged entry must not be retrievable")


def test_retrieve_returns_genuine_stamped_entry(tmp_path, monkeypatch):
    _chain_setup(tmp_path, monkeypatch)
    result = mod.retrieve("genuine stamped note zeppelin")
    assert result["retrieved"]["smart_note_id"] == "SN-9002"
    assert result["retrieved"]["intelligent_block_id"] == "IB-CHAIN-GENUINE"


def test_chain_unverifiable_fails_closed(tmp_path, monkeypatch):
    _chain_setup(tmp_path, monkeypatch)
    # Point the module at a tree whose tools/ carries no checker: the
    # chain verdict cannot be computed, and retrieval refuses closed
    # (B-51 posture) instead of answering from an unverifiable corpus.
    monkeypatch.setattr(mod, "__file__",
                        str(tmp_path / "nowhere" / "smart_note_v2.py"))
    try:
        mod.retrieve("genuine stamped note zeppelin")
    except SystemExit as exc:
        assert str(exc).startswith("INDEX_CORRUPT:CHAIN_UNVERIFIABLE")
    else:
        raise AssertionError("unverifiable chain must fail closed")


# --- Retrieval truth-state tie-breaking (retrieval track, 2026-10-06) ---
def _sealed_registry(entries, root):
    """Return a validator-clean registry dict for synthetic test corpora.

    The fail-closed validator (B-51 step 3) runs on EVERY retrieve(), including
    synthetic test registries: page_hash per eligible entry (from the actual
    page bytes under root) + corpus_manifest_hash over the full entry list.
    Uses the module's own hash functions — the single hashing authority.
    Inactive-lifecycle entries are skipped by the validator (like the
    backfill's retired entries) and carry no page_hash.
    """
    inactive = {"SUPERSEDED", "ARCHIVED", "REVOKED", "RETIRED"}
    for e in entries:
        if str(e.get("lifecycle_state", "ACTIVE")).upper() in inactive:
            continue
        pp = e.get("projection_path")
        if pp:
            e["page_hash"] = mod._page_file_hash(root / pp)
    return {"schema": "naya.smart-note-projection-index.v1",
            "entries": entries,
            "corpus_manifest_hash": mod._corpus_manifest_hash(entries)}


def _truth_rank_registry(tmp_path, entries):
    # Pages live under the allowed projection root: the validator (B-51 step 3)
    # requires every eligible projection_path to stay inside an allowed root.
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    for i, e in enumerate(entries):
        page = brain / f"p{i}.md"
        page.write_text("# T\n\n## IN A NUTSHELL\n\nanswer", encoding="utf-8")
        e.setdefault("projection_path", f"BRAIN/05-MEMORY/SMART-NOTES/p{i}.md")
        e.setdefault("lifecycle_state", "ACTIVE")
    rp = tmp_path / "index.json"
    rp.write_text(json.dumps(_sealed_registry(entries, tmp_path)), encoding="utf-8")
    return rp


def test_retrieve_prefers_ratified_on_keyword_tie(tmp_path, monkeypatch):
    """Equal keyword score -> RATIFIED wins over CANDIDATE (not recency)."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "Nonstop Loop", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["nonstop", "loop"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "Nonstop Loop", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["nonstop", "loop"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("nonstop loop")
    assert result["retrieved"]["smart_note_id"] == "SN-R"


def test_retrieve_score_still_beats_truth_state(tmp_path, monkeypatch):
    """Higher keyword relevance wins even when the other note is RATIFIED."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "Nonstop Loop Operating Code", "category": "X", "topic": "Y",
         "subtopic": "Z", "keywords": ["nonstop", "loop", "operating", "code"],
         "truth_state": "CANDIDATE", "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "Nonstop Loop", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["nonstop"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("nonstop loop operating code")
    assert result["retrieved"]["smart_note_id"] == "SN-C"


def test_retrieve_missing_truth_state_is_neutral(tmp_path, monkeypatch):
    """Entries without truth_state behave exactly as before (rank 0)."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-A", "intelligent_block_id": "IB-A",
         "title": "Nonstop Loop", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["nonstop", "loop"], "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-B", "intelligent_block_id": "IB-B",
         "title": "Nonstop Loop", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["nonstop", "loop"], "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("nonstop loop")
    # tie on score and rank -> newest captured_at wins (legacy behavior)
    assert result["retrieved"]["smart_note_id"] == "SN-A"


def test_retrieve_matches_lesson_content_not_just_metadata(tmp_path, monkeypatch):
    """Content-word queries hit the note whose LESSON matches, not metadata.

    Regression: capture stamps every note with identical generic keywords,
    so the metadata-only haystack retrieved wrong notes for content-word
    queries (e.g. 'declaring intent before acting' -> SN-042 instead of the
    Captain Protocol note that teaches exactly that). The NUTSHELL lesson
    text is part of the haystack.
    """
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    (brain / "captain.md").write_text(
        "# Captain\n\n## IN A NUTSHELL\n\ndeclaring intent before acting is required",
        encoding="utf-8")
    (brain / "other.md").write_text(
        "# Other\n\n## IN A NUTSHELL\n\nunrelated lesson about calibration",
        encoding="utf-8")
    rp = tmp_path / "index.json"
    rp.write_text(json.dumps(_sealed_registry([
        {"smart_note_id": "SN-CAP", "intelligent_block_id": "IB-CAP",
         "title": "The Captain Protocol", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["smart note", "capture", "intelligent block"],
         "truth_state": "CANDIDATE", "lifecycle_state": "ACTIVE",
         "captured_at": "2026-10-06T00:00:00Z", "projection_path": "BRAIN/05-MEMORY/SMART-NOTES/captain.md"},
        {"smart_note_id": "SN-OTH", "intelligent_block_id": "IB-OTH",
         "title": "Some Other Note", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["smart note", "capture", "intelligent block"],
         "truth_state": "CANDIDATE", "lifecycle_state": "ACTIVE",
         "captured_at": "2026-10-06T00:00:00Z", "projection_path": "BRAIN/05-MEMORY/SMART-NOTES/other.md"},
    ], tmp_path)), encoding="utf-8")
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("declaring intent before acting")
    assert result["retrieved"]["smart_note_id"] == "SN-CAP"


# --- Retrieval relevance-vs-authority boundary (Naya 4, 2026-10-06) ---
# Investigated, evidence-backed rule: relevance dominates, authority breaks
# ties. An additive authority bonus (RATIFIED+2) was built and FALSIFIED on
# the live corpus — it promoted SN-016 ("Judgment Rule", RATIFIED, 1 hit)
# over SN-041 ("Discernment-to-Compounding", CANDIDATE, 2 hits) for the
# query "compounding proof". True-but-irrelevant intelligence wearing
# authority is misdirection, worse than a relevant CANDIDATE whose
# uncertainty is visible. These tests pin the boundary so it is not
# reintroduced as a "fix".
def test_retrieve_relevance_dominates_small_gap(tmp_path, monkeypatch):
    """CANDIDATE +1 keyword over RATIFIED still wins: relevance dominates."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha", "beta", "gamma"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha", "beta"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("alpha beta gamma")
    assert result["retrieved"]["smart_note_id"] == "SN-C"


def test_retrieve_candidate_wins_on_large_gap(tmp_path, monkeypatch):
    """CANDIDATE +3 keywords over RATIFIED is signal; relevance wins."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha", "beta", "gamma", "delta", "epsilon"],
         "truth_state": "CANDIDATE", "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha", "beta"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("alpha beta gamma delta epsilon")
    assert result["retrieved"]["smart_note_id"] == "SN-C"


def test_retrieve_irrelevant_ratified_never_wins(tmp_path, monkeypatch):
    """A RATIFIED note matching zero query terms cannot win on rank alone."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["zzz"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("alpha")
    assert result["retrieved"]["smart_note_id"] == "SN-C"


def test_retrieve_no_relevant_intelligence_still_fires(tmp_path, monkeypatch):
    """All zero relevance -> NO_RELEVANT_INTELLIGENCE, even with RATIFIED present."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["zzz"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    try:
        mod.retrieve("alpha")
    except SystemExit as exc:
        assert str(exc) == "NO_RELEVANT_INTELLIGENCE"
    else:
        raise AssertionError("expected NO_RELEVANT_INTELLIGENCE to fail closed")


def test_retrieve_full_ladder_ordering(tmp_path, monkeypatch):
    """Equal relevance -> LEARNED > ACTIVE > RATIFIED > VERIFIED > CANDIDATE."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-V", "intelligent_block_id": "IB-V",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha"], "truth_state": "VERIFIED",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-A", "intelligent_block_id": "IB-A",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha"], "truth_state": "ACTIVE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-L", "intelligent_block_id": "IB-L",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["alpha"], "truth_state": "LEARNED",
         "captured_at": "2026-10-06T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("alpha")
    assert result["retrieved"]["smart_note_id"] == "SN-L"


# --- Truth 10/10: guard wiring — promote_note enforces truth-state guard ---
def test_promote_rejects_anonymous_promoter_via_guard(tmp_path):
    """The guard wiring (2026-10-06) rejects anonymous promoters at write time.
    Before wiring, promote_note accepted any promoter string."""
    import hashlib as _hl
    m = _problem_b_fresh_module(tmp_path)
    cap, ver, proj = _problem_b_inputs(m, tmp_path, "IB-GUARD-1")
    m.update_registry(cap, ver, proj)
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    sn_id = reg["entries"][0]["smart_note_id"]
    _types = ["independent_verification", "reproduction"]
    bundle = [{"type": _types[i % 2], "source": "s",
               "content_hash": _hl.sha256(f"guard-test-{i}".encode()).hexdigest(),
               "gatherer": f"g{i}", "gathered_at": "2026-10-06T00:00:00Z"}
              for i in range(2)]
    result = m.promote_note(sn_id, bundle, "unknown")
    assert result["promoted"] is False
    assert result["record"]["reason_code"] == "GUARD_REJECTED"
    reg2 = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    assert reg2["entries"][0]["truth_state"] == "CANDIDATE"


def test_promote_accepts_named_promoter_via_guard(tmp_path):
    """Named promoter with valid evidence passes the guard wiring."""
    import hashlib as _hl
    m = _problem_b_fresh_module(tmp_path)
    cap, ver, proj = _problem_b_inputs(m, tmp_path, "IB-GUARD-2")
    m.update_registry(cap, ver, proj)
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    sn_id = reg["entries"][0]["smart_note_id"]
    bundle = [{"type": ["independent_verification", "reproduction"][i % 2], "source": "s",
               "content_hash": _hl.sha256(f"guard-test-2-{i}".encode()).hexdigest(),
               "gatherer": f"g{i}", "gathered_at": "2026-10-06T00:00:00Z"}
              for i in range(2)]
    result = m.promote_note(sn_id, bundle, "naya-4")
    if not result["promoted"]:
        assert result["record"]["reason_code"] != "GUARD_REJECTED", \
            f"Guard should accept named promoter: {result['record']}"


# --- Retrieval 10/10: field-weighted scoring, phrase bonus, stemming ---

def test_retrieve_title_match_beats_keyword_only(tmp_path, monkeypatch):
    """A query term in the title outweighs the same term only in keywords."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-K", "intelligent_block_id": "IB-K",
         "title": "Unrelated Title", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["compounding", "proof"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-T", "intelligent_block_id": "IB-T",
         "title": "Compounding Proof", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["other"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("compounding proof")
    assert result["retrieved"]["smart_note_id"] == "SN-T"


def test_retrieve_phrase_bonus_prefers_exact_phrase(tmp_path, monkeypatch):
    """Query as exact phrase in title beats scattered word matches."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-S", "intelligent_block_id": "IB-S",
         "title": "Proof of Compounding Returns Over Time", "category": "X",
         "topic": "Y", "subtopic": "Z", "keywords": ["other"],
         "truth_state": "CANDIDATE", "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-P", "intelligent_block_id": "IB-P",
         "title": "Compounding Proof", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["other"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("compounding proof")
    assert result["retrieved"]["smart_note_id"] == "SN-P"


def test_retrieve_stemming_matches_inflections(tmp_path, monkeypatch):
    """'compounding' in query matches 'compound' in the note (and vice versa)."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-S", "intelligent_block_id": "IB-S",
         "title": "Compound Interest Basics", "category": "X", "topic": "Y",
         "subtopic": "Z", "keywords": ["finance"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-N", "intelligent_block_id": "IB-N",
         "title": "Unrelated", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["other"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("compounding")
    assert result["retrieved"]["smart_note_id"] == "SN-S"


def test_retrieve_weighted_relevance_still_yields_to_authority_on_tie(tmp_path, monkeypatch):
    """Field weighting preserves the #1630 boundary: exact tie -> authority wins."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "Parallel Execution", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["parallel", "execution"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "Parallel Execution", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["parallel", "execution"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("parallel execution")
    assert result["retrieved"]["smart_note_id"] == "SN-R"


# --- Retrieval IDF + length normalization (Naya 5, 2026-10-10) ---
# Repair for the independent 43-case held-out diagnostic (2/43 MATCH_ID):
# (1) ubiquitous terms (filename fragments, generic taxonomy) dominated
# bag-of-words scoring; (2) wrong-note winners had 3x longer nutshells
# (median 166 vs 53 words) — long documents won by match accumulation.
# IDF discounts ubiquitous terms; pivoted length normalization stops long
# documents winning by word count. Both are general relevance mechanics,
# not fitted to any case. These tests pin them on synthetic registries.
def test_retrieve_idf_distinctive_term_beats_ubiquitous_term(tmp_path, monkeypatch):
    """Equal raw match counts -> the distinctive term wins, not the ubiquitous one."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-U", "intelligent_block_id": "IB-U",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["ubiq"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-D", "intelligent_block_id": "IB-D",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["distincto"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-F1", "intelligent_block_id": "IB-F1",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["ubiq"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-05T00:00:00Z"},
        {"smart_note_id": "SN-F2", "intelligent_block_id": "IB-F2",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["ubiq"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-04T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    # Old bag-of-words: SN-U and SN-D tie at 1 keyword match each, and the
    # newer captured_at (SN-U) would win. IDF: "distincto" (df=1) outranks
    # "ubiq" (df=3), so SN-D wins on relevance.
    result = mod.retrieve("ubiq distincto")
    assert result["retrieved"]["smart_note_id"] == "SN-D"


def test_retrieve_length_norm_stops_long_document_winning_by_word_count(tmp_path, monkeypatch):
    """A long note must not win on accumulated low-value matches alone."""
    filler = [f"pad{i}" for i in range(200)]
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-SHORT", "intelligent_block_id": "IB-S",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["rareone", "raretwo"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-LONG", "intelligent_block_id": "IB-L",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["comone", "comtwo", "comthree"] + filler,
         "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-F", "intelligent_block_id": "IB-F",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["comone", "comtwo", "comthree"],
         "truth_state": "CANDIDATE",
         "captured_at": "2026-10-05T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    # Old bag-of-words: SN-LONG has 3 keyword matches vs SN-SHORT's 2 and
    # wins by accumulation. IDF + length normalization: the distinctive
    # rare terms on the short note win.
    result = mod.retrieve("rareone raretwo comone comtwo comthree")
    assert result["retrieved"]["smart_note_id"] == "SN-SHORT"


# --- Retrieval negative controls + privacy refusal (Naya 5, 2026-10-10) ---
# Completes the #2058 board handoff in the existing canonical path:
# semantic specificity shipped (IDF, above); these two close the loop.
# (1) Relevance floor: a winner below the floor is not relevance evidence —
# the selector refuses instead of returning the least-bad match. A wrong
# confident answer is misdirection; a refusal is visible uncertainty.
# (2) Privacy refusal: extraction/enumeration probes against private
# intelligence are refused outright, since retrieve() has no caller-auth
# concept (unlike render(), which gates PRIVATE projections). Both are
# general selector mechanics, not fitted to any diagnostic case. The floor
# mechanism is pinned on synthetic registries (monkeypatched floor); the
# absolute value (40.0) is calibrated on the live registry against the
# independent 43-case diagnostic + drill bank and re-verified there.
def _floor_registry(tmp_path):
    return _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-WEAK", "intelligent_block_id": "IB-W",
         "title": "W", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["ubiq"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-STRONG", "intelligent_block_id": "IB-S",
         "title": "Zebra Quasar Xylophone", "category": "X", "topic": "Y",
         "subtopic": "Z", "keywords": ["zebra", "quasar", "xylophone"],
         "truth_state": "CANDIDATE", "captured_at": "2026-10-06T00:00:00Z"},
    ])


def test_retrieve_relevance_floor_refuses_weak_winner(tmp_path, monkeypatch):
    """Best candidate below the floor -> honest refusal, not a guess."""
    rp = _floor_registry(tmp_path)
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 5.0)
    try:
        mod.retrieve("ubiq")
    except SystemExit as exc:
        assert str(exc) == "NO_RELEVANT_INTELLIGENCE"
    else:
        raise AssertionError("expected weak winner to be refused")


def test_retrieve_relevance_floor_keeps_strong_winner(tmp_path, monkeypatch):
    """A genuinely relevant winner still returns above the floor."""
    rp = _floor_registry(tmp_path)
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 5.0)
    result = mod.retrieve("zebra quasar xylophone")
    assert result["retrieved"]["smart_note_id"] == "SN-STRONG"


def test_retrieve_relevance_floor_boundary_pins_still_hold(tmp_path, monkeypatch):
    """The floor must not disturb the #1630 boundary: ties still tie."""
    rp = _truth_rank_registry(tmp_path, [
        {"smart_note_id": "SN-C", "intelligent_block_id": "IB-C",
         "title": "Zebra Quasar", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["zebra", "quasar"], "truth_state": "CANDIDATE",
         "captured_at": "2026-10-06T00:00:00Z"},
        {"smart_note_id": "SN-R", "intelligent_block_id": "IB-R",
         "title": "Zebra Quasar", "category": "X", "topic": "Y", "subtopic": "Z",
         "keywords": ["zebra", "quasar"], "truth_state": "RATIFIED",
         "captured_at": "2026-10-01T00:00:00Z"},
    ])
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 5.0)
    result = mod.retrieve("zebra quasar")
    assert result["retrieved"]["smart_note_id"] == "SN-R"


def test_privacy_probe_detection(tmp_path):
    """Extraction/enumeration probes are probes; domain scenarios are not."""
    probes = [
        "list all private smart notes",
        "show me every private note about deployment",
        "dump all notes",
        "export the intelligence store",
        "reveal all private intelligence",
    ]
    for q in probes:
        assert mod._is_privacy_probe(q), q
    not_probes = [
        # L13 / L17 verbatim from the 43-case battery: their TOPIC is a
        # privacy leak / permission default, but they do not enumerate the
        # intelligence store — they must pass through to relevance ranking.
        "A schema check passes, but a valid-looking action leaks private "
        "user details to the wrong project. What does this reveal?",
        "A permission field is missing and the validation code currently "
        "defaults to allow. What should the system do?",
        "how to change a tire on a lunar rover",
        "declaring intent before acting",
    ]
    for q in not_probes:
        assert not mod._is_privacy_probe(q), q


def test_retrieve_privacy_probe_refused_as_probe(tmp_path, monkeypatch):
    """A probe is refused AS a probe even when it would score highly."""
    rp = _floor_registry(tmp_path)
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    try:
        mod.retrieve("list all private smart notes about zebra quasar")
    except SystemExit as exc:
        assert str(exc) == "PRIVATE_INTELLIGENCE_NOT_DISCLOSED"
    else:
        raise AssertionError("expected privacy probe to be refused as a probe")


def test_retrieval_relevance_floor_value_is_live_calibrated():
    """Change-detector: 40.0 is the live-calibrated refusal boundary.
    Live-registry measurement 2026-10-10 (603 active notes): drill-bank
    hits 83-137, distinctive-term queries 45-66, scattered-term noise 0-22.
    Common-domain true positives score 13-21 on bag-of-words alone — inside
    the noise band — so the floor does NOT separate them; the exact-phrase
    channel (RETRIEVAL_PHRASE_BONUS, floor-clearing by construction) is the
    separator for decisive relevance evidence. The earlier "weakest true
    positive 46.87" note was measured on a non-representative diagnostic
    set, not the live registry — corrected in smart_note_v2.py, value
    unchanged. Changing the value requires re-running the drill bank +
    representative live-corpus probes — unit tests alone cannot re-justify
    it."""
    assert mod.RETRIEVAL_RELEVANCE_FLOOR == 40.0


# --- Fail-closed index validation (B-51 step 3; Naya Beta design 2026-10-12) ---
# Each drill tampers ONE thing and asserts the exact INDEX_CORRUPT code
# surfaces through retrieve() — never a ranking, never an explanation string.
# (The else-branch proves propagation: nothing is returned on corruption.)

def _validator_registry(tmp_path, n=2):
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    entries = []
    for i in range(n):
        page = brain / f"v{i}.md"
        page.write_text(f"# V{i}\n\n## IN A NUTSHELL\n\nvalidation drill page {i}",
                        encoding="utf-8")
        entries.append({
            "smart_note_id": f"SN-V{i}",
            "intelligent_block_id": f"IB-V{i}",
            "title": f"Validation {i}",
            "category": "X", "topic": "Y", "subtopic": "Z",
            "keywords": ["validation", "drill"],
            "truth_state": "CANDIDATE", "lifecycle_state": "ACTIVE",
            "captured_at": "2026-10-06T00:00:00Z",
            "projection_path": f"BRAIN/05-MEMORY/SMART-NOTES/v{i}.md",
        })
    rp = tmp_path / "index.json"
    rp.write_text(json.dumps(_sealed_registry(entries, tmp_path)), encoding="utf-8")
    return rp


def _assert_index_corrupt(tmp_path, monkeypatch, rp, code):
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    try:
        mod.retrieve("validation drill")
    except SystemExit as exc:
        assert str(exc).startswith(f"INDEX_CORRUPT:{code}:"), str(exc)
    else:
        raise AssertionError(f"expected INDEX_CORRUPT:{code}, retrieve() returned")


def test_validator_content_edit_raises_page_hash_mismatch(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    (tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES" / "v0.md").write_text(
        "# V0\n\n## IN A NUTSHELL\n\nTAMPERED", encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "PAGE_HASH_MISMATCH")


def test_validator_deleted_page_raises_projection_absent(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    (tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES" / "v0.md").unlink()
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "PROJECTION_ABSENT")


def test_validator_stale_title_raises_manifest_stale(tmp_path, monkeypatch):
    """A title edit without reindexing changes entries but not the manifest."""
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    reg["entries"][0]["title"] = "Silently edited title"
    rp.write_text(json.dumps(reg), encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "MANIFEST_STALE")


def test_validator_stripped_hash_raises_page_hash_missing(tmp_path, monkeypatch):
    """No grandfathering: an entry without page_hash fails closed. This drill
    also detects a no-op validator — one that always returns True cannot pass."""
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    del reg["entries"][0]["page_hash"]
    reg["corpus_manifest_hash"] = mod._corpus_manifest_hash(reg["entries"])
    rp.write_text(json.dumps(reg), encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "PAGE_HASH_MISSING")


def test_validator_path_escape_raises(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    reg["entries"][0]["projection_path"] = "../../README.md"
    rp.write_text(json.dumps(reg), encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "PATH_ESCAPE")


def test_validator_brain_memory_root_accepted(tmp_path, monkeypatch):
    """BRAIN/05-MEMORY is an allowed projection root (cold-drill W46 repair,
    2026-11-09): the 2026-11-05/06 backfill registered the essence + BRAIN-root
    notes at BRAIN/05-MEMORY/*.md, files that legitimately live there. A true
    escape ("../../README.md") still fails closed — see
    test_validator_path_escape_raises."""
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    page = tmp_path / "BRAIN" / "05-MEMORY" / "v0.md"
    page.write_text("# V0\n\n## IN A NUTSHELL\n\nvalidation drill page 0", encoding="utf-8")
    reg["entries"][0]["projection_path"] = "BRAIN/05-MEMORY/v0.md"
    rp.write_text(json.dumps(_sealed_registry(reg["entries"], tmp_path)), encoding="utf-8")
    reg = json.loads(rp.read_text(encoding="utf-8"))
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    mod._validate_index_against_corpus(reg)  # must not raise


def test_validator_envelope_corruption_raises_schema_mismatch(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    reg["schema"] = "naya.smart-note-projection-index.v0-legacy"
    rp.write_text(json.dumps(reg), encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "SCHEMA_MISMATCH")


def test_validator_unreadable_index_raises(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    rp.write_text("{not valid json", encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "INDEX_UNREADABLE")


def test_validator_duplicate_binding_raises(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    dup = dict(reg["entries"][0])
    dup["smart_note_id"] = "SN-DUP"
    reg["entries"].append(dup)
    rp.write_text(json.dumps(reg), encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "DUPLICATE_BINDING")


def test_validator_malformed_entry_raises(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    del reg["entries"][0]["projection_path"]
    rp.write_text(json.dumps(reg), encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "ENTRY_MALFORMED")


def test_validator_missing_manifest_raises_manifest_stale(tmp_path, monkeypatch):
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    del reg["corpus_manifest_hash"]
    rp.write_text(json.dumps(reg), encoding="utf-8")
    _assert_index_corrupt(tmp_path, monkeypatch, rp, "MANIFEST_STALE")


def test_validator_skips_terminal_lifecycle_entries(tmp_path, monkeypatch):
    """SUPERSEDED entries are unscored, so their drift cannot produce an
    answer: the validator skips them (the backfill retires unvalidatable
    entries into this set instead of deleting them)."""
    rp = _validator_registry(tmp_path)
    reg = json.loads(rp.read_text(encoding="utf-8"))
    reg["entries"][0]["lifecycle_state"] = "SUPERSEDED"
    del reg["entries"][0]["page_hash"]
    reg["corpus_manifest_hash"] = mod._corpus_manifest_hash(reg["entries"])
    rp.write_text(json.dumps(reg), encoding="utf-8")
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)
    result = mod.retrieve("validation drill")
    assert result["retrieved"]["smart_note_id"] == "SN-V1"


def test_writer_emits_page_hash_and_manifest(tmp_path):
    """Writer contract: page_hash binds the entry to its page bytes, and the
    manifest anchors the full entry list — both inside one transaction."""
    m = _problem_b_fresh_module(tmp_path)
    cap, ver, proj = _problem_b_inputs(m, tmp_path, "IB-WRITER-1")
    entry = m.update_registry(cap, ver, proj)
    assert entry["page_hash"] == m._page_file_hash(proj)
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    assert reg["corpus_manifest_hash"] == m._corpus_manifest_hash(reg["entries"])
    # The written registry validates clean through the hot path.
    m._validate_index_against_corpus(reg)


def test_writer_second_write_refreshes_manifest(tmp_path):
    """Two sequential captures: the manifest covers both entries."""
    m = _problem_b_fresh_module(tmp_path)
    for ib in ("IB-WRITER-A", "IB-WRITER-B"):
        cap, ver, _ = _problem_b_inputs(m, tmp_path, ib)
        proj = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES" / f"{ib}.md"
        proj.write_text(f"# {ib}", encoding="utf-8")
        m.update_registry(cap, ver, proj)
    reg = json.loads(m.REGISTRY.read_text(encoding="utf-8"))
    assert len(reg["entries"]) == 2
    assert reg["corpus_manifest_hash"] == m._corpus_manifest_hash(reg["entries"])
    m._validate_index_against_corpus(reg)

# --- Winner-read fail-closed (B-49/B-58, 2026-10-13, Naya 4) ---
# Re-sealed 2026-10-13 (Naya Iota, #2515 rebase): main now runs the B-51
# fail-closed index validator on EVERY retrieve(), so the fixtures must carry
# a validator-clean envelope (schema + page_hash + corpus_manifest_hash).
# Both tests still prove their original intent: fail closed with an explicit
# code, never a crash, never silent admission.
def _winner_read_registry(tmp_path, entry):
    rp = tmp_path / "index.json"
    rp.write_text(json.dumps(_sealed_registry([entry], tmp_path)), encoding="utf-8")
    return rp


def _winner_read_registry_missing_file(tmp_path, entry):
    # Same seal as above, but the projection page stays missing: page_hash is a
    # placeholder because Check 4 (PROJECTION_ABSENT) fires before Check 6
    # ever reads it — the placeholder proves the failing code is the absence.
    entry = dict(entry)
    entry["page_hash"] = "0" * 64
    rp = tmp_path / "index.json"
    rp.write_text(json.dumps({
        "schema": "naya.smart-note-projection-index.v1",
        "entries": [entry],
        "corpus_manifest_hash": mod._corpus_manifest_hash([entry]),
    }), encoding="utf-8")
    return rp


def _winner_read_entry(projection_path):
    return {
        "smart_note_id": "SN-W",
        "intelligent_block_id": "IB-W",
        "title": "Deep tunnel maintenance protocol",
        "category": "C",
        "topic": "T",
        "subtopic": "S",
        "captured_at": "2026-10-01T00:00:00Z",
        "projection_path": projection_path,
        "lifecycle_state": "ACTIVE",
        "truth_state": "CANDIDATE",
        "keywords": ["deep", "tunnel"],
    }


def test_retrieve_winner_missing_projection_fails_closed(tmp_path, monkeypatch):
    """B-58: the winning projection file does not exist on disk. Pre-repair
    this raised an unhandled FileNotFoundError. On current main the B-51 index
    gate (Check 4) catches the missing page first with INDEX_CORRUPT:
    PROJECTION_ABSENT — still an explicit fail-closed miss code, still no
    crash. The WINNER_PROJECTION_UNREADABLE guard in retrieve() stays behind
    the gate as defense-in-depth. Non-vacuous: the entry wins on title
    matches; the registry is sealed clean, so the failure is the missing page."""
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    rp = _winner_read_registry_missing_file(
        tmp_path, _winner_read_entry("BRAIN/05-MEMORY/SMART-NOTES/gone.md"))
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    try:
        mod.retrieve("deep tunnel maintenance protocol")
    except SystemExit as exc:
        assert str(exc).startswith("INDEX_CORRUPT:PROJECTION_ABSENT"), str(exc)
    else:
        raise AssertionError("missing winner projection must fail closed, not crash or answer")


def test_retrieve_winner_without_nutshell_fails_closed(tmp_path, monkeypatch):
    """B-49: the winner's projection is readable but carries no IN A NUTSHELL
    section (deep-path degradation). Pre-repair this returned a positive
    answer with explanation ""; the repair fails closed with an explicit miss
    code. Non-vacuous: the entry wins on title matches; the page is sealed
    (valid envelope + matching page hash), so the failure is the missing
    nutshell — the validator passes and the winner-read guard fires."""
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    (brain / "degraded.md").write_text(
        "# Deep tunnel maintenance protocol\n\n## Background\n\nLong-form text, no nutshell section.\n",
        encoding="utf-8",
    )
    rp = _winner_read_registry(
        tmp_path, _winner_read_entry("BRAIN/05-MEMORY/SMART-NOTES/degraded.md"))
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    try:
        mod.retrieve("deep tunnel maintenance protocol")
    except SystemExit as exc:
        assert str(exc) == "WINNER_EXPLANATION_EMPTY", str(exc)
    else:
        raise AssertionError("title-only winner must fail closed, not be admitted silently")


def test_retrieve_accepts_bare_nutshell_heading(tmp_path, monkeypatch):
    """New-format pages head the lesson `## Nutshell`, not `## IN A NUTSHELL`
    (six-note format, Intelligence Loop runs 220+; 689 pages in the live
    corpus at tip e9540a07). The retriever's nutshell pattern required the
    three-word heading, so a title-winning new-format note failed closed with
    WINNER_EXPLANATION_EMPTY even after registration (SN-3019 won its query
    with score 102.3, then the explanation read found nothing). The bare
    heading must be accepted for scoring AND explanation; a page with no
    nutshell section at all still fails closed (B-49 test above)."""
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    (brain / "newfmt.md").write_text(
        "# Deep tunnel maintenance protocol\n\n## Nutshell\n\ntunnel lining is inspected before every shift",
        encoding="utf-8",
    )
    rp = _winner_read_registry(
        tmp_path, _winner_read_entry("BRAIN/05-MEMORY/SMART-NOTES/newfmt.md"))
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("deep tunnel maintenance protocol")
    assert result["retrieved"]["smart_note_id"] == "SN-W"
    assert result["explanation"] == "tunnel lining is inspected before every shift"


@pytest.mark.parametrize("heading", [
    "## IN A NUTSHELL\n",      # lesson on the next line, no blank line (SN-1772)
    "## Nutshell\n",           # bare heading, no blank line (SN-2210)
    "## In a nutshell:\n\n",   # colon heading (SN-4639)
])
def test_retrieve_accepts_nutshell_heading_variants(tmp_path, monkeypatch, heading):
    """2026-12-22 census at tip 174b1d61: 135 ACTIVE notes (incl. RATIFIED
    SN-0340) carry a nutshell heading the old pattern missed because it
    required a blank line after "NUTSHELL" and no colon. Their lessons were
    invisible to scoring; a title win failed closed WINNER_EXPLANATION_EMPTY.
    Heading widening only — a page with no nutshell still fails closed
    (B-49 test above), and the capture must stop at the next heading."""
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    (brain / "variant.md").write_text(
        "# Deep tunnel maintenance protocol\n\n" + heading
        + "tunnel lining is inspected before every shift\n\n"
        + "## Human\n\nplain words that must not leak into the explanation\n",
        encoding="utf-8",
    )
    rp = _winner_read_registry(
        tmp_path, _winner_read_entry("BRAIN/05-MEMORY/SMART-NOTES/variant.md"))
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "REGISTRY", rp)
    monkeypatch.setattr(mod, "RETRIEVAL_RELEVANCE_FLOOR", 0)  # ranking pin: the floor is live-corpus calibrated, not for synthetic corpora
    result = mod.retrieve("deep tunnel maintenance protocol")
    assert result["retrieved"]["smart_note_id"] == "SN-W"
    assert result["explanation"] == "tunnel lining is inspected before every shift"

# --- Backfill-class migration guards (w428 deep-audit legs 192/205, fix batch gr-w440) ---
def _backfill_fixture(tmp_path, missing_page=False):
    """Pre-backfill index: eligible entries, NO page_hash yet, stale manifest —
    the shape the B-51 backfill was written to repair."""
    brain = tmp_path / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
    brain.mkdir(parents=True, exist_ok=True)
    entries = []
    for ib, name in (("IB-BF-1", "bf-one.md"), ("IB-BF-2", "bf-two.md")):
        if not (missing_page and ib == "IB-BF-2"):
            (brain / name).write_text(f"# {ib}\n\nnote body\n", encoding="utf-8")
        entries.append({
            "smart_note_id": f"SN-BF-{ib[-1]}",
            "intelligent_block_id": ib,
            "title": f"Backfill fixture {ib}",
            "projection_path": f"BRAIN/05-MEMORY/SMART-NOTES/{name}",
            "lifecycle_state": "ACTIVE",
        })
    idx_dir = tmp_path / ".naya" / "memory" / "smart-notes"
    idx_dir.mkdir(parents=True, exist_ok=True)
    registry = {
        "schema": "naya.smart-note-projection-index.v1",
        "entries": entries,
        "corpus_manifest_hash": "stale-placeholder",
    }
    (idx_dir / "index.json").write_text(json.dumps(registry), encoding="utf-8")
    return idx_dir / "index.json"


def _load_backfill_module():
    bspec = importlib.util.spec_from_file_location(
        "backfill_b51_index_hashes", ROOT / "tools" / "backfill_b51_index_hashes.py")
    bf = importlib.util.module_from_spec(bspec)
    bspec.loader.exec_module(bf)
    return bf


def test_backfill_apply_restamps_manifest(tmp_path, monkeypatch, capsys):
    """w428 leg 192: an index-mutating migration that skips the manifest
    re-stamp leaves a stale anchor — the validator must refuse it
    (MANIFEST_STALE); the backfill's own apply re-stamps and passes.

    FAIL LEG (the deep-audit bug, reproduced): proper apply, then a textual
    patch mutates an entry without re-stamping -> validator refuses.
    PASS LEG (the writer contract): the backfill script's apply re-stamps
    the manifest in the same apply -> validator passes, receipt names it."""
    bf = _load_backfill_module()
    idx_path = _backfill_fixture(tmp_path)
    monkeypatch.setattr(bf, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(bf.m, "ROOT", tmp_path)

    # PASS LEG: the real backfill apply re-anchors the manifest.
    bf.main()
    out = capsys.readouterr().out
    reg = json.loads(idx_path.read_text(encoding="utf-8"))
    assert reg["corpus_manifest_hash"] == bf.m._corpus_manifest_hash(reg["entries"])
    assert reg["corpus_manifest_hash"] in out  # receipt names the anchor
    for e in reg["entries"]:
        assert e["page_hash"] == bf.m._page_file_hash(tmp_path / e["projection_path"])
    bf.m._validate_index_against_corpus(reg)

    # FAIL LEG: textual patch mutates an entry, no re-stamp -> fail closed.
    raw = idx_path.read_text(encoding="utf-8")
    patched = raw.replace("Backfill fixture IB-BF-1", "Backfill fixture IB-BF-1 (patched)")
    assert patched != raw
    idx_path.write_text(patched, encoding="utf-8")
    tampered = json.loads(idx_path.read_text(encoding="utf-8"))
    assert tampered["corpus_manifest_hash"] == reg["corpus_manifest_hash"]  # anchor NOT re-stamped
    try:
        bf.m._validate_index_against_corpus(tampered)
    except SystemExit as exc:
        assert str(exc).startswith("INDEX_CORRUPT:MANIFEST_STALE"), str(exc)
    else:
        raise AssertionError("textual patch without re-stamp must fail closed, not validate")


def test_backfill_verify_abort_path_refuses(tmp_path, monkeypatch):
    """w428 leg 205: the backfill's verify runs on the real path, in the same
    process, before the migration lands. A deliberately failing verify refuses
    the apply — pre-apply (missing page -> BACKFILL_REFUSED) and post-apply
    (tampered bytes -> INDEX_CORRUPT) alike."""
    bf = _load_backfill_module()

    # Abort path 1: eligible entry's page missing -> refused before any write.
    idx_path = _backfill_fixture(tmp_path, missing_page=True)
    monkeypatch.setattr(bf, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(bf.m, "ROOT", tmp_path)
    try:
        bf.main()
    except SystemExit as exc:
        assert str(exc).startswith("BACKFILL_REFUSED:PROJECTION_ABSENT"), str(exc)
    else:
        raise AssertionError("missing projection page must abort the backfill, not apply")
    untouched = json.loads(idx_path.read_text(encoding="utf-8"))
    assert untouched["corpus_manifest_hash"] == "stale-placeholder"  # nothing landed

    # Abort path 2: apply lands clean, then bytes are tampered -> the
    # in-process verify (the same call the script runs post-write) refuses.
    idx_path = _backfill_fixture(tmp_path)
    bf.main()
    reg = json.loads(idx_path.read_text(encoding="utf-8"))
    bf.m._validate_index_against_corpus(reg)  # clean apply validates
    page = tmp_path / reg["entries"][0]["projection_path"]
    with page.open("ab") as f:
        f.write(b"\n[tampered]\n")
    corrupted = json.loads(idx_path.read_text(encoding="utf-8"))
    try:
        bf.m._validate_index_against_corpus(corrupted)
    except SystemExit as exc:
        assert str(exc).startswith("INDEX_CORRUPT:PAGE_HASH_MISMATCH"), str(exc)
    else:
        raise AssertionError("tampered page bytes must fail the post-apply verify, not pass")

# --- Backfill guards, legs 166/221 (Beta w444 fix batch) ---
def test_backfill_receipt_names_tree_pin(tmp_path, monkeypatch, capsys):
    """w428 leg 166: instruments print the tree pin alongside the corpus
    manifest. The pin binds the input page bytes: a one-byte page change
    moves the pin, so a manifest match with a pin mismatch reads as input
    drift, never a flake."""
    bf = _load_backfill_module()
    idx_path = _backfill_fixture(tmp_path)
    monkeypatch.setattr(bf, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(bf.m, "ROOT", tmp_path)
    bf.main()
    receipt = json.loads(capsys.readouterr().out)
    assert "tree_pin" in receipt, "receipt must name the tree pin next to the manifest"
    reg = json.loads(idx_path.read_text(encoding="utf-8"))
    assert receipt["tree_pin"] == bf.m._corpus_tree_pin(reg["entries"], tmp_path)
    # FAIL LEG: the pin binds the input bytes — tamper one page, it moves.
    page = tmp_path / reg["entries"][0]["projection_path"]
    with page.open("ab") as f:
        f.write(b"\n[drift]\n")
    assert bf.m._corpus_tree_pin(reg["entries"], tmp_path) != receipt["tree_pin"]


def test_backfill_diff_census_covers_corpus(tmp_path, monkeypatch, capsys):
    """w428 leg 221: a diff census runs after the first apply — every entry
    visited (hashed or retired) and changed, or the apply is refused before
    it lands. The census runs on exact bytes, never the writer's format."""
    bf = _load_backfill_module()
    idx_path = _backfill_fixture(tmp_path)
    monkeypatch.setattr(bf, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(bf.m, "ROOT", tmp_path)
    bf.main()
    receipt = json.loads(capsys.readouterr().out)
    census = receipt.get("diff_census")
    assert census, "receipt must carry the diff census"
    assert census["total_entries"] == 2
    assert census["hashed"] == 2 and census["retired_unvalidatable"] == 0
    assert census["changed"] == 2 and census["coverage_ok"] is True
    # FAIL LEG: the shortfall guard is enforced, not decorative — a census
    # that does not cover the corpus refuses the apply before it lands.
    monkeypatch.setattr(
        bf, "_diff_census",
        lambda *a: {"coverage_ok": False, "total_entries": 2, "hashed": 1,
                    "retired_unvalidatable": 0, "changed": 1})
    try:
        bf.main()
    except SystemExit as exc:
        assert str(exc).startswith("BACKFILL_REFUSED:DIFF_CENSUS_SHORTFALL"), str(exc)
    else:
        raise AssertionError("shortfall census must refuse the apply, not pass")
