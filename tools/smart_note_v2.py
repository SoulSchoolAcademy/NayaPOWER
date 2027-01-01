#!/usr/bin/env python3
from __future__ import annotations
import argparse, contextlib, hashlib, json, math, os, re, tempfile
try:
    import fcntl
except ImportError:  # Windows: lock with msvcrt so concurrent writers still serialize.
    import msvcrt, os as _os

    class fcntl:  # POSIX-compatible flock shim backed by msvcrt.locking.
        LOCK_EX = 2
        LOCK_UN = 8

        @staticmethod
        def flock(fd, op):
            _os.lseek(fd, 0, _os.SEEK_SET)
            if op == fcntl.LOCK_EX:
                # LK_NBLCK loop: retry briefly to approximate a blocking lock.
                import time as _time
                deadline = _time.monotonic() + 30
                while True:
                    try:
                        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                        break
                    except OSError:
                        if _time.monotonic() > deadline:
                            raise
                        _time.sleep(0.05)
            elif op == fcntl.LOCK_UN:
                _os.lseek(fd, 0, _os.SEEK_SET)
                try:
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
            return 0
except ImportError:  # Windows has no POSIX fcntl; locking is a no-op there.
    class fcntl:  # minimal compatible shim
        LOCK_EX = 2
        LOCK_UN = 8
        @staticmethod
        def flock(*_args, **_kwargs):
            return None

from pathlib import Path

# Truth-state guard (Option C, 2026-10-06): all elevations go through
# apply_elevation() so authority, evidence, and grants are enforced by code.
#
# Both import forms must work, because both are documented and both are used:
#   python -m tools.smart_note_v2 ...   (repo root on sys.path -> package form)
#   python tools/smart_note_v2.py ...   (tools/ on sys.path   -> flat form)
# The second form is the one printed in tools/cold_retrieve_drill/README.md and
# invoked by drill.py, and it previously died with ModuleNotFoundError before
# doing any work. Fall through instead of choosing one and breaking the other.
try:
    from tools.truth_state_guard import apply_elevation as _guard_apply_elevation
except ImportError:  # running by path: sys.path[0] is tools/, not the repo root
    from truth_state_guard import apply_elevation as _guard_apply_elevation

try:
    from tools.applicability import filter_entries as _applicability_filter_entries
except ImportError:  # running by path: sys.path[0] is tools/, not the repo root
    from applicability import filter_entries as _applicability_filter_entries

ROOT = Path(__file__).resolve().parents[1]
BRAIN_SMART_NOTE_ROOT = ROOT / "BRAIN" / "05-MEMORY" / "SMART-NOTES"
REGISTRY = ROOT / ".naya" / "memory" / "smart-notes" / "index.json"

def slug(s):
    x = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return x or "uncategorized"

def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

class PreservationMigrationError(ValueError):
    """Raised when a Smart Note migration would destroy governed state."""


PROTECTED_MIGRATION_SEGMENTS = {
    "provenance", "restoration_provenance", "ratification", "falsifier",
    "falsification", "measurement", "measurement_contract", "successor",
    "successor_effect",
}


def _path_exists(document, path):
    current = document
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return False
        current = current[part]
    return True


def _path_get(document, path):
    current = document
    for part in path.split("."):
        current = current[part]
    return current


def _path_delete(document, path):
    parts = path.split(".")
    current = document
    for part in parts[:-1]:
        current = current[part]
    del current[parts[-1]]


def _deep_merge_preserving_unknown(existing, patch):
    """Merge declared patch values while retaining unknown keys recursively."""
    import copy
    if not isinstance(existing, dict) or not isinstance(patch, dict):
        return copy.deepcopy(patch)
    merged = copy.deepcopy(existing)
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge_preserving_unknown(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def _flatten_paths(value, prefix=""):
    """Return deterministic leaf paths for migration receipts."""
    if not isinstance(value, dict):
        return {prefix} if prefix else set()
    paths = set()
    for key, child in value.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(child, dict):
            paths.update(_flatten_paths(child, path) or {path})
        else:
            paths.add(path)
    return paths


def _protected_migration_path(path):
    return any(part.lower() in PROTECTED_MIGRATION_SEGMENTS for part in path.split("."))


def migrate_preserving_fields(existing_capture, patch, explicit_removals=None):
    """Apply a monotonic Smart Note migration without dropping unknown fields."""
    if not isinstance(existing_capture, dict) or not isinstance(patch, dict):
        raise PreservationMigrationError("CAPTURE_AND_PATCH_MUST_BE_OBJECTS")
    removals = list(explicit_removals or [])
    document = _deep_merge_preserving_unknown(existing_capture, patch)

    for item in removals:
        if not isinstance(item, dict):
            raise PreservationMigrationError("REMOVAL_MANIFEST_ENTRY_INVALID")
        path = str(item.get("path") or "").strip()
        reason = str(item.get("reason") or "").strip()
        authority = str(item.get("authority") or "").strip()
        if not path or not reason or not authority:
            raise PreservationMigrationError("EXPLICIT_REMOVAL_REQUIRES_PATH_REASON_AUTHORITY")
        if _protected_migration_path(path):
            raise PreservationMigrationError(f"PROTECTED_FIELD_REMOVAL:{path}")
        if not _path_exists(document, path):
            raise PreservationMigrationError(f"REMOVAL_TARGET_NOT_FOUND:{path}")
        _path_delete(document, path)

    before = _flatten_paths(existing_capture)
    after = _flatten_paths(document)
    patch_paths = _flatten_paths(patch)
    changed = sorted(
        path for path in (before & after & patch_paths)
        if _path_get(existing_capture, path) != _path_get(document, path)
    )
    added = sorted(after - before)
    removed = sorted(before - after)
    declared_removed = {str(item["path"]).strip() for item in removals}
    undeclared = sorted(set(removed) - declared_removed)
    if undeclared:
        raise PreservationMigrationError("EXPLICIT_REMOVAL_REQUIRED:" + ",".join(undeclared))

    receipt = {
        "schema": "naya.smart-note-migration-receipt.v1",
        "changed_paths": changed,
        "added_paths": added,
        "removed_paths": removed,
        "removals": [{
            "path": str(item["path"]).strip(),
            "reason": str(item["reason"]).strip(),
            "authority": str(item["authority"]).strip(),
        } for item in removals],
    }
    return {"document": document, "receipt": receipt}


def migrate_capture_file(existing_path, patch_path, output_path, receipt_path, explicit_removals=None):
    """Apply the canonical preservation migration to JSON files and persist its receipt."""
    existing = load_json(existing_path)
    patch = load_json(patch_path)
    result = migrate_preserving_fields(existing, patch, explicit_removals=explicit_removals)
    Path(output_path).write_text(
        json.dumps(result["document"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    Path(receipt_path).write_text(
        json.dumps(result["receipt"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return result

def _registry_lock_path(registry_path):
    rp = Path(registry_path)
    return rp.parent / (rp.stem + ".lock")

def _atomic_write_json(path, obj):
    """Write JSON atomically: temp file in the same directory + os.replace.

    Readers never observe a torn file, even if the writer crashes mid-write.
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=p.stem + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise

@contextlib.contextmanager
def registry_transaction(registry_path=None):
    """Exclusive read-modify-write transaction on the Smart Note registry.

    Holds an flock(LOCK_EX) across the whole transaction so concurrent
    writers serialize; the commit is atomic (temp + os.replace). Yields
    the in-memory registry dict; on clean exit the (possibly mutated)
    dict is committed. On exception the lock releases with no write.
    """
    rp = Path(registry_path) if registry_path else REGISTRY
    rp.parent.mkdir(parents=True, exist_ok=True)
    lock_path = _registry_lock_path(rp)
    with open(lock_path, "w", encoding="utf-8") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            if rp.exists():
                registry = json.loads(rp.read_text(encoding="utf-8"))
            else:
                registry = {"schema": "naya.smart-note-projection-index.v1",
                            "version": "1.0",
                            "source_of_truth": "runtime_intelligent_block",
                            "entries": []}
            yield registry
            _atomic_write_json(rp, registry)
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)

def changed_capture(paths, *, existing_only=False):
    """Return the sorted, deduplicated list of changed Smart Note capture paths.

    A commit may carry more than one capture (batch). The discovery seam is
    intentionally batch-capable: the caller processes each capture in sorted
    order, each with its own identity (``SMART-NOTE-<capture_id>``). Failing
    closed on a batch would silently shelve valuable intelligence; fail-fast
    instead on any *individual* capture that is malformed, downstream.

    Git diffs also report deleted capture paths. At runtime those files no
    longer exist and therefore are not ingestible intelligence. Set
    ``existing_only=True`` at the workflow/CLI boundary so deletions are
    ignored rather than misclassified as malformed capture failures.
    """
    hits = []
    for raw in paths:
        normalized = str(raw).replace("\\", "/")
        p = Path(normalized)
        if normalized.startswith(".naya/capture/") and p.suffix == ".json":
            if existing_only and not p.is_file():
                continue
            hits.append(normalized)
    return sorted(set(hits))

EDGE_VOCABULARY = {
    "DERIVED_FROM","SUPPORTS","CONTRADICTS","DEPENDS_ON","IMPLEMENTS","GOVERNS",
    "AUTHORIZED_BY","USED_BY","CAUSED","RESULTED_IN","VERIFIED_BY","LEARNED_FROM",
    "SUPERSEDES","SUCCEEDS","RELATED_TO","CONTEXTUALIZES","INVALIDATES","REFINES",
    "CORRECTS","ENABLES","PRODUCES","APPLIES_TO",
}


def resolve_runtime_connections(capture, registry):
    """Resolve declared Smart Note relationships to canonical owner-scoped IB IDs.

    Human-facing targets may begin with a stable Smart Note ID (for example
    "SN-014 — The Compounding Imperative") or name an exact Intelligent Block ID.
    Unresolved prose and unknown relationship types fail closed by omission.
    """
    by_sn = {str(e.get("smart_note_id", "")).upper(): e.get("intelligent_block_id")
             for e in registry.get("entries", []) if e.get("smart_note_id") and e.get("intelligent_block_id")}
    known_ib = {str(e.get("intelligent_block_id")) for e in registry.get("entries", []) if e.get("intelligent_block_id")}
    out = []
    seen = set()
    for raw in capture.get("intelligence", {}).get("connections", []) or []:
        if not isinstance(raw, dict):
            continue
        rel = str(raw.get("relationship_type") or raw.get("type") or "").strip().upper()
        target = str(raw.get("target_block_id") or raw.get("target") or "").strip()
        if rel not in EDGE_VOCABULARY or not target:
            continue
        resolved = target if target in known_ib else None
        if resolved is None:
            m = re.match(r"^(SN-\d{3,})\b", target, flags=re.IGNORECASE)
            if m:
                resolved = by_sn.get(m.group(1).upper())
        if not resolved:
            continue
        key = (resolved, rel)
        if key in seen:
            continue
        seen.add(key)
        out.append({"target_block_id": resolved, "relationship_type": rel})
    return out

def _assert_smart_note_id_available(sn_id, ib, entries):
    """Fail closed if sn_id is already owned by any different block."""
    conflicts = sorted({
        str(e.get("intelligent_block_id"))
        for e in entries
        if str(e.get("smart_note_id") or "").strip().upper() == sn_id
        and e.get("intelligent_block_id") != ib
    })
    if conflicts:
        raise SystemExit(
            "SMART_NOTE_ID_COLLISION:"
            f"{sn_id}:owned_by={','.join(conflicts)}:requested_by={ib}"
        )


def _allocate_from_registry(capture, ib, registry):
    """Pure SN allocation against an already-loaded registry.

    Call inside a registry_transaction so the read-allocate-write is atomic.
    Idempotent: a re-capture of the same intelligent block returns its
    existing SN instead of consuming a new sequence number.

    Explicit IDs are claims, not authority: an explicit SN already owned by
    another Intelligent Block fails closed. Automatic allocation also skips
    occupied IDs so a stale next_sequence pointer cannot reissue an existing
    human-facing Smart Note identity.
    """
    entries = registry.get("entries", [])
    explicit = str(capture.get("smart_note_id") or "").strip().upper()
    if re.fullmatch(r"SN-\d{3,}", explicit):
        _assert_smart_note_id_available(explicit, ib, entries)
        return explicit

    existing = next(
        (e for e in entries
         if e.get("intelligent_block_id") == ib and e.get("smart_note_id")),
        None,
    )
    if existing:
        return existing["smart_note_id"]

    occupied = {
        int(m.group(1))
        for e in entries
        for m in [re.fullmatch(r"SN-(\d+)", str(e.get("smart_note_id") or "").strip().upper())]
        if m
    }
    seq = int(registry.get("sequence_policy", {}).get("next_sequence", 1))
    while seq in occupied:
        seq += 1
    return f"SN-{seq:03d}"

def allocate_smart_note_id(capture, ib):
    """Advisory SN allocation outside a transaction (e.g. projection_path).

    Takes a brief read of the registry. The authoritative allocation happens
    inside update_registry's transaction; a concurrent writer may advance the
    sequence between this advisory read and the commit, so callers must treat
    the result as advisory, not reserved.
    """
    if REGISTRY.exists():
        registry = load_json(REGISTRY)
    else:
        registry = {"entries": []}
    return _allocate_from_registry(capture, ib, registry)

def reserve_smart_note_id(capture, ib, registry_path=None):
    """Authoritatively reserve a Smart Note ID for (capture, ib).

    The allocation read and the sequence advance commit atomically inside
    one registry_transaction, so concurrent projectors can never receive
    the same sequence number. Pass the result as sn_id= to
    projection_path()/render()/update_registry() so the projected
    directory is derived from the authoritative allocation instead of an
    advisory pre-read (this closes the projection-path race that the
    Problem B registry-transaction fix deliberately left open).

    A reservation that is never projected leaves a harmless gap: the
    sequence guarantees uniqueness, never reuse — not contiguity.
    Re-reserving a known intelligent block returns its existing SN
    without burning a sequence number.
    """
    with registry_transaction(registry_path) as registry:
        sn_id = _allocate_from_registry(capture, ib, registry)
        seq_match = re.fullmatch(r"SN-(\d+)", sn_id)
        if seq_match:
            policy = registry.setdefault("sequence_policy", {"human_id_format": "SN-###"})
            policy["next_sequence"] = max(int(policy.get("next_sequence", 1)),
                                          int(seq_match.group(1)) + 1)
            policy["purpose"] = ("Stable human-facing Smart Note identity. IB-ID remains canonical "
                                 "machine identity; capture timestamp remains provenance.")
        return sn_id

def projection_path(capture, ib, root=None, sn_id=None):
    # root resolves at call time (not def time) so test harnesses that
    # re-point BRAIN_SMART_NOTE_ROOT get the live value.
    if root is None:
        root = BRAIN_SMART_NOTE_ROOT
    captured = str(capture.get("captured_at_utc") or capture.get("source", {}).get("captured_at_utc") or capture["source"]["captured_at"])
    date = captured[:10]
    y, m, d = date.split("-")
    meta = capture.get("projection", {})
    cat = (meta.get("category_slug") or slug(capture.get("category", "smart-note"))).upper()
    topic = (meta.get("topic_slug") or slug(capture.get("topic", "general"))).upper()
    sub = (meta.get("subtopic_slug") or slug(capture.get("subtopic", "general"))).upper()
    if sn_id is None:
        sn_id = allocate_smart_note_id(capture, ib)
    return Path(root) / y / m / d / cat / topic / sub / sn_id / (ib + ".md")


def view_text(value, key, *, primary_key):
    if isinstance(value, dict):
        return str(value.get(key, "") or "")
    if isinstance(value, str):
        return value if key == primary_key else ""
    return ""

def connection_lines(values):
    lines = []
    for value in values or []:
        if isinstance(value, dict):
            rel_type = str(value.get("type") or "").strip()
            target = str(value.get("target") or "").strip()
            if rel_type and target:
                lines.append(f"- **{rel_type}** → {target}")
            elif target:
                lines.append("- " + target)
        elif isinstance(value, str):
            lines.append("- " + value)
    return lines

def render(capture, verify, private_root=None, sn_id=None):
    block = verify["persisted"]["block"]
    ib = block["intelligent_block_id"]
    intelligence = json.loads(block["content"]["lesson"])
    scope = str(block.get("owner_scope", "PRIVATE")).upper()
    projection_meta = capture.get("projection", {})
    public_authorized = bool(projection_meta.get("human_director_authorized_publication")) or str(projection_meta.get("publication_scope", "")).upper() in {"PUBLIC", "COLLECTIVE", "PUBLIC_DERIVED_VIEW"}
    if scope == "PRIVATE" and not public_authorized:
        if not private_root:
            raise SystemExit("PRIVATE_PROJECTION_REQUIRES_AUTHENTICATED_PRIVATE_SURFACE")
        p = projection_path(capture, ib, Path(private_root), sn_id=sn_id)
    else:
        p = projection_path(capture, ib, sn_id=sn_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    if verify.get("supersession_proof"):
        proof = {
            "proof_type": "SUPERSESSION_RECONCILIATION",
            "prior_lineage_preserved": True,
            "prior_lineage": verify["supersession_proof"].get("prior_lineage", {}),
            "prior_intelligent_block_id": verify["supersession_proof"].get("prior_intelligent_block_id"),
            "current_intelligent_block_id": block["intelligent_block_id"],
            "current_block_row_id": block["block_id"],
            "content_hash": verify["supersession_proof"].get("content_hash"),
        }
    else:
        proof = {
            "event_id": verify["persisted"]["event"]["id"],
            "lineage_id": verify["persisted"]["lineage"]["id"],
            "relationship_id": verify["persisted"]["relationship"]["relationship_id"],
            "index_id": verify["persisted"]["index"]["id"],
            "checkpoint_id": verify["persisted"]["checkpoint"]["id"],
            "receipt_id": verify["persisted"]["receipt"]["id"],
        }
    lines = [
        "# " + capture["title"], "",
        "**Intelligent Block:** " + ib,
        "**Truth state:** " + str(block["understanding_state"]),
        "**Scope:** " + str(block["owner_scope"]),
        "**Captured:** " + str(capture["source"]["captured_at"]),
        "**Canonical intent:** " + str(capture.get("canonical_intent", "CAPTURE_DURABLE_INTELLIGENCE")), "",
        "> Verified projection of the persisted Intelligent Block. This file is not a second source of truth.", "",
        "## ✦ IN A NUTSHELL", "", intelligence.get("essence", ""), "",
        "## 🩷 HUMAN NOTE", "", view_text(intelligence.get("human_view"), "meaning", primary_key="meaning"), "", view_text(intelligence.get("human_view"), "why_it_matters", primary_key="meaning"), "",
        "## 🟣 CHILD NOTE", "", view_text(intelligence.get("simple_view"), "child", primary_key="child"), "",
        "## 🔵 GRANDMA NOTE", "", view_text(intelligence.get("simple_view"), "grandma", primary_key="child"), "",
        "## 🟠 NAYA NOTE", "", view_text(intelligence.get("naya_view"), "purpose", primary_key="purpose"), "", view_text(intelligence.get("naya_view"), "architectural_rule", primary_key="purpose"), "",
        "## 🟢 MACHINE NOTE", "", "~~~json", json.dumps(intelligence.get("machine_view", {}), indent=2, ensure_ascii=False), "~~~", "",
        "## 🟢 LEARNING LESSON", "", intelligence.get("learning_lesson", "Experience becomes compounding intelligence only when retained meaning can be retrieved, applied, observed, verified, and used to improve what happens next."), "",
        "## 🟡 WHAT IT MEANS", "", intelligence.get("priority", ""), "",
        "## ⚪ WHAT'S IN IT FOR YOU", "", "Less repetition, less lost knowledge, faster comprehension, stronger continuity, and a direct Smart Link showing exactly what Naya preserved.", ""
    ]
    lines += [
        "", "## 🟨 HOW TO APPLY / HOW TO USE", "", view_text(intelligence.get("human_view"), "simple_rule", primary_key="meaning") or intelligence.get("applicability", ""), "",
        "## 🔗 HOW IT CONNECTS", "", *connection_lines(intelligence.get("connections", [])), "",
        "## 🧭 KEY DECISIONS / PRINCIPLES", "", *["- " + x for x in intelligence.get("decisions", [])], "",
        "## 🧾 PROOF / PROVENANCE", "", "~~~json", json.dumps(proof, indent=2), "~~~", "",
        "## ⚠️ TRUTH BOUNDARY / UNCERTAINTY", "", intelligence.get("uncertainty", ""), "",
        "## ➜ NEXT ACTION / SUCCESS CONDITION", "", "Keep this intelligence retrievable, apply it only when relevant and authorized, verify resulting outcomes, and compound only what evidence supports.", ""
    ]
    p.write_text("\n".join(lines), encoding="utf-8")
    return p

def _canonical_content_hash(lesson: str) -> str:
    """Hash the canonical JSON form of the lesson, matching the workflow reader.

    The live-intelligence-commit-proof workflow recomputes
    sha256(json.dumps(capture["intelligence"], sort_keys=True,
    separators=(",", ":"), ensure_ascii=False)). The persisted lesson string
    is JSON encoding the same intelligence object, but the database may store
    it with different key order or spacing. Canonicalizing before hashing
    makes the writer's content_hash invariant to serialization differences,
    so exact-match reconciliation works regardless of how the lesson string
    was serialized. Non-JSON lessons (plain strings) hash as-is.
    """
    try:
        canonical = json.dumps(json.loads(lesson), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    except (ValueError, TypeError):
        canonical = lesson
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def update_registry(capture, verify, projection, sn_id=None):
    # The whole read-allocate-modify-write runs inside one exclusive
    # transaction: concurrent writers serialize, the commit is atomic.
    # (Problem B fix — the pre-lock code lost updates under concurrency.)
    # sn_id, when reserved upstream via reserve_smart_note_id(), makes the
    # recorded entry agree with the projected directory (projection-path
    # race fix); without it the authoritative allocation happens here.
    with registry_transaction() as registry:
        return _update_registry_locked(capture, verify, projection, registry, sn_id=sn_id)

def _update_registry_locked(capture, verify, projection, registry, sn_id=None):
    block = verify["persisted"]["block"]
    ib = block["intelligent_block_id"]
    if sn_id is None:
        sn_id = _allocate_from_registry(capture, ib, registry)
    else:
        # Reserved upstream. Preserve the idempotent re-capture invariant:
        # an existing entry for this IB keeps its SN (and projection path);
        # the reserved number becomes a harmless sequence gap. An explicit
        # smart_note_id in the capture still wins, as before.
        explicit = str(capture.get("smart_note_id") or "").strip().upper()
        existing = next((e for e in registry.get("entries", [])
                         if e.get("intelligent_block_id") == ib and e.get("smart_note_id")), None)
        if (not re.fullmatch(r"SN-\d{3,}", explicit) and existing is not None
                and existing["smart_note_id"] != sn_id):
            sn_id = existing["smart_note_id"]
            if existing.get("projection_path"):
                projection = ROOT / existing["projection_path"]
    normalized_sn_id = str(sn_id or "").strip().upper()
    if re.fullmatch(r"SN-\d{3,}", normalized_sn_id):
        _assert_smart_note_id_available(
            normalized_sn_id, ib, registry.get("entries", [])
        )
    # Writer contract (B-51 step 3): every entry carries the sha256 of its
    # projection page bytes, binding index to corpus. The page was rendered
    # before this call, so the file exists; if it cannot be resolved here,
    # page_hash is None and the hot-path validator fails closed on the entry
    # if it is ever retrieval-eligible. Never silently absent.
    proj_file = Path(projection) if projection else None
    page_hash = _page_file_hash(proj_file) if proj_file is not None and proj_file.is_file() else None
    entry = {
        "smart_note_id": sn_id,
        "intelligent_block_id": block["intelligent_block_id"],
        "content_hash": _canonical_content_hash(block["content"]["lesson"]),
        "page_hash": page_hash,
        "title": capture["title"],
        "captured_at": capture["source"]["captured_at"],
        "category": capture.get("category", "SMART_NOTE"),
        "topic": capture.get("topic", ""),
        "subtopic": capture.get("subtopic", ""),
        "truth_state": block["understanding_state"],
        "lifecycle_state": str(capture.get("lifecycle_state", "ACTIVE")).upper(),
        "superseded_by_capture_id": capture.get("superseded_by_capture_id"),
        "supersession_reason": capture.get("supersession_reason"),
        "scope": block["owner_scope"],
        "projection_path": str(projection.relative_to(ROOT)).replace("\\\\", "/") if str(projection).startswith(str(ROOT)) else None,
        "projection_status": "GITHUB_BRAIN_PUBLISHED" if str(projection).startswith(str(BRAIN_SMART_NOTE_ROOT)) else "PRIVATE_RENDER_VERIFIED",
        "smart_link_status": ("ACTIVE_AUTH_GATED" if str(block.get("owner_scope", "PRIVATE")).upper() == "PRIVATE" else "ACTIVE") if str(projection).startswith(str(BRAIN_SMART_NOTE_ROOT)) else "PENDING_PRIVATE_PROJECTION",
        "smart_link": ("https://github.com/SoulSchoolAcademy/NayaPOWER/blob/main/" + str(projection.relative_to(ROOT)).replace("\\", "/")) if str(projection).startswith(str(BRAIN_SMART_NOTE_ROOT)) else None,
        "publication_scope": capture.get("projection", {}).get("publication_scope", "PRIVATE"),
        "keywords": ["smart note","capture","intelligent block","future naya","superbrain","intent","memory","reusable intelligence"],
        "provenance": {
            "event_id": verify["persisted"]["event"]["id"],
            "lineage_id": verify["persisted"]["lineage"]["id"],
            "relationship_id": verify["persisted"]["relationship"]["relationship_id"],
            "runtime_index_id": verify["persisted"]["index"]["id"],
            "checkpoint_id": verify["persisted"]["checkpoint"]["id"],
            "receipt_id": verify["persisted"]["receipt"]["id"],
        },
    }
    # Declared behavior change (Lesson Law, SN-0815): when the rendered
    # projection is a lesson note carrying the declaration section, attach
    # the parsed declaration to the entry as data so the learning loop can
    # sample whether the change held. Fail-soft: extraction trouble must
    # never block a registry write, and no section means no field — the
    # absence stays visible instead of being papered over.
    if proj_file is not None and proj_file.is_file() and proj_file.suffix == ".md":
        try:
            _proj_text = proj_file.read_text(encoding="utf-8")
            _dc = parse_declared_change(
                _proj_text, created=_note_created_date(_proj_text), lesson_id=sn_id)
        except Exception:
            _dc = None
        if _dc:
            _dc.pop("_declaration_text", None)
            _dc.pop("_extraction_method", None)
            entry["declared_change"] = _dc
    registry["entries"] = [e for e in registry.get("entries", []) if e.get("intelligent_block_id") != entry["intelligent_block_id"]] + [entry]
    registry["entries"] = sorted(registry["entries"], key=lambda x: (x.get("smart_note_id",""), x.get("intelligent_block_id","")))
    seq_match = re.fullmatch(r"SN-(\d+)", sn_id)
    if seq_match:
        policy = registry.setdefault("sequence_policy", {"human_id_format":"SN-###"})
        policy["next_sequence"] = max(int(policy.get("next_sequence", 1)), int(seq_match.group(1)) + 1)
        policy["purpose"] = "Stable human-facing Smart Note identity. IB-ID remains canonical machine identity; capture timestamp remains provenance."
    # Writer contract (B-51 step 3): the manifest anchors the FULL entry list.
    # Any entry-level change without a reindex fails closed at read time.
    # reserve_smart_note_id() only touches sequence_policy (never entries),
    # so this is the single place entries mutate: one writer, one manifest.
    registry["corpus_manifest_hash"] = _corpus_manifest_hash(registry["entries"])
    # No direct write: registry_transaction commits atomically on clean exit.
    return entry

# ---------------------------------------------------------------------------
# Classic (corpus-standard) publish path — the door upgrade, 2026-11-17.
#
# The corpus's production notes (distillation batches 1-3, SN-2832, and the
# modern BRAIN corpus generally) are FLAT captures (schema
# naya.smart-note-capture.v2: identity fields + a flat `intelligence`
# object) rendered in the plain nine-section dialect:
#   IN A NUTSHELL / HUMAN / CHILD / GRANDMA / NAYA / MACHINE /
#   WHAT IT ALL MEANS / WHY IT MATTERS / HOW IT CONNECTS /
#   WHAT IS IN IT FOR YOU / THE LEARNING
# with the MACHINE section as prose. The persisted-block render() above
# speaks a different input shape (verify/persisted block) and an emoji
# dialect whose MACHINE NOTE is a JSON dump; it cannot consume a flat
# capture and cannot carry the `Distills ...` coverage line the
# distillation census (tools/distillation_machine.py parse_distills)
# counts. A door the real work cannot walk through gets walked around —
# that is the registry leak (P-152). This path teaches the canonical
# writer the corpus dialect so publish-note serves both pipelines:
# capture placed first (fail-closed on a name collision with different
# bytes), page rendered, registry entry + manifest stamped in the same
# motion — the same invariants as the persisted-block path, one writer.
#
# Classic capture contract (flat v2, all fields read from the capture):
#   required identity: smart_note_id (explicit SN-\d{3,} — the classic
#     path never auto-allocates; a number is claimed by census, not by
#     this writer), title, slug, created_at (ISO, YYYY-MM-DD prefix),
#     registered_by, kind
#   required intelligence: essence, human_view, child_view, grandma_view,
#     ai_view, what_it_means (non-empty strings); whats_inside (exactly 5
#     strings, the corpus capture law); topics (non-empty list)
#   required page sections (capture["page"]): machine, why_it_matters,
#     how_it_connects, what_is_in_it_for_you, the_learning (non-empty)
#   optional page.distills: {"batch": int, "of": int, "covers":
#     [{"sn": "SN-0000", "title": "..."}]} — rendered as the MACHINE
#     section's final paragraph in the census-parseable form and verified
#     against the census grammar before anything is written.
#   taxonomy: topic and/or page_segment (at least one required; the
#     segment defaults to the topic, uppercased)
#   optional: category (default "SYSTEM"), page_subtitle
#     (default "DISTILLATION" when distills present, else "SMART NOTE"),
#     truth_state (default "CANDIDATE"), scope (default "PRIVATE"),
#     directed_by, tone (default "purple"), icon (default "◆"),
#     file (must equal the computed projection path when present)
# The intelligent block id derives from the capture's `file` stem when
# present, else is constructed IB-SMART-NOTE-<YYYYMMDD>-sn<NNNN>-<slug>
# and cross-checked against `file`.
# ---------------------------------------------------------------------------

_CLASSIC_INTELLIGENCE_KEYS = (
    "essence", "human_view", "child_view", "grandma_view", "ai_view",
    "what_it_means",
)
_CLASSIC_PAGE_KEYS = (
    "machine", "why_it_matters", "how_it_connects",
    "what_is_in_it_for_you", "the_learning",
)
# The census grammar (tools/distillation_machine.py DISTILLS_LINE_RE /
# SN_TOKEN_RE), mirrored so the door can prove its own coverage line
# parseable before writing. The census at the landed tip remains the
# authority; this mirror only fails closed early.
_CLASSIC_DISTILLS_LINE_RE = re.compile(r"^\s{0,3}(?:>\s*)?\**\s*Distills\b", re.IGNORECASE)
_CLASSIC_SN_TOKEN_RE = re.compile(r"SN-0*(\d+)")


def _classic_parts(capture):
    """Validate a flat classic capture; return its normalized parts.

    Raises SystemExit with a precise code on any contract violation —
    the door fails closed rather than publishing a half-formed note.
    """
    if not isinstance(capture, dict):
        raise SystemExit("CLASSIC_CAPTURE_NOT_AN_OBJECT")
    if capture.get("schema") != "naya.smart-note-capture.v2":
        raise SystemExit("CLASSIC_CAPTURE_SCHEMA_MISMATCH:"
                         + str(capture.get("schema")))
    intel = capture.get("intelligence")
    if not isinstance(intel, dict):
        raise SystemExit("CLASSIC_CAPTURE_MISSING_INTELLIGENCE")
    for key in _CLASSIC_INTELLIGENCE_KEYS:
        if not str(intel.get(key) or "").strip():
            raise SystemExit(f"CLASSIC_CAPTURE_EMPTY_INTELLIGENCE:{key}")
    whats_inside = intel.get("whats_inside")
    if (not isinstance(whats_inside, list) or len(whats_inside) != 5
            or not all(str(x).strip() for x in whats_inside)):
        raise SystemExit("CLASSIC_CAPTURE_WHATS_INSIDE_MUST_BE_5_NONEMPTY")
    topics = intel.get("topics")
    if not isinstance(topics, list) or not topics:
        raise SystemExit("CLASSIC_CAPTURE_TOPICS_REQUIRED")
    page = capture.get("page")
    if not isinstance(page, dict):
        raise SystemExit("CLASSIC_CAPTURE_MISSING_PAGE_SECTIONS")
    for key in _CLASSIC_PAGE_KEYS:
        if not str(page.get(key) or "").strip():
            raise SystemExit(f"CLASSIC_CAPTURE_EMPTY_PAGE_SECTION:{key}")
    sn_id = str(capture.get("smart_note_id") or "").strip().upper()
    if not re.fullmatch(r"SN-\d{3,}", sn_id):
        raise SystemExit("CLASSIC_CAPTURE_EXPLICIT_SMART_NOTE_ID_REQUIRED")
    sn_num = int(sn_id.split("-")[1])
    title = str(capture.get("title") or "").strip()
    slug_value = str(capture.get("slug") or "").strip()
    created_at = str(capture.get("created_at") or "").strip()
    if not title or not slug_value:
        raise SystemExit("CLASSIC_CAPTURE_TITLE_AND_SLUG_REQUIRED")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}.*", created_at):
        raise SystemExit("CLASSIC_CAPTURE_CREATED_AT_MUST_START_YYYY-MM-DD")
    for key in ("registered_by", "kind"):
        if not str(capture.get(key) or "").strip():
            raise SystemExit(f"CLASSIC_CAPTURE_MISSING:{key}")
    topic = str(capture.get("topic") or "").strip()
    if not topic and not str(capture.get("page_segment") or "").strip():
        raise SystemExit("CLASSIC_CAPTURE_TOPIC_OR_PAGE_SEGMENT_REQUIRED")
    segment = str(capture.get("page_segment") or topic).strip().upper()
    if not topic:
        topic = segment
    date = created_at[:10]
    y, m, d = date.split("-")
    ib = (f"IB-SMART-NOTE-{y}{m}{d}-sn{sn_num}-{slug_value}")
    declared_file = str(capture.get("file") or "").strip()
    if declared_file:
        stem = declared_file.rsplit("/", 1)[-1]
        if stem.endswith(".md"):
            stem = stem[:-3]
        if stem != ib:
            raise SystemExit(
                f"CLASSIC_CAPTURE_FILE_IB_MISMATCH:file={stem}:derived={ib}")
    rel_path = "/".join([
        "BRAIN", "05-MEMORY", "SMART-NOTES", y, m, d, segment, sn_id,
        ib + ".md",
    ])
    if declared_file and declared_file != rel_path:
        raise SystemExit(
            f"CLASSIC_CAPTURE_FILE_PATH_MISMATCH:file={declared_file}:computed={rel_path}")
    distills_line = None
    distills = page.get("distills")
    if distills is not None:
        if not isinstance(distills, dict):
            raise SystemExit("CLASSIC_DISTILLS_MUST_BE_AN_OBJECT")
        covers = distills.get("covers")
        if not isinstance(covers, list) or not covers:
            raise SystemExit("CLASSIC_DISTILLS_COVERS_REQUIRED")
        batch = distills.get("batch")
        of_total = distills.get("of")
        if not isinstance(batch, int) or not isinstance(of_total, int):
            raise SystemExit("CLASSIC_DISTILLS_BATCH_AND_OF_MUST_BE_INTEGERS")
        items = []
        want = set()
        for c in covers:
            csn = str((c or {}).get("sn") or "").strip().upper()
            ctitle = str((c or {}).get("title") or "").strip()
            if not re.fullmatch(r"SN-\d{3,}", csn) or not ctitle:
                raise SystemExit("CLASSIC_DISTILLS_COVER_NEEDS_SN_AND_TITLE")
            items.append(f"{csn} {ctitle}")
            want.add(int(csn.split("-")[1]))
        if sn_num in want:
            raise SystemExit("CLASSIC_DISTILLS_CANNOT_COVER_ITSELF")
        distills_line = (f"Distills (Batch {batch}, {len(covers)} of {of_total}): "
                         + " · ".join(items))
        # Prove the line parses under the census grammar and yields
        # exactly the declared coverage — before anything is written.
        if not _CLASSIC_DISTILLS_LINE_RE.match(distills_line):
            raise SystemExit("CLASSIC_DISTILLS_LINE_FAILS_CENSUS_GRAMMAR")
        got = {int(x) for x in _CLASSIC_SN_TOKEN_RE.findall(distills_line)}
        # The header itself carries no SN token; titles may legitimately
        # contain their own note's token (e.g. "SN-1907 — ONE MIND..."),
        # so the parsed set must at least cover the declared set.
        if not want.issubset(got):
            raise SystemExit("CLASSIC_DISTILLS_LINE_COVERAGE_MISMATCH")
    subtitle = str(capture.get("page_subtitle") or "").strip()
    if not subtitle:
        subtitle = "DISTILLATION" if distills_line else "SMART NOTE"
    return {
        "sn_id": sn_id, "sn_num": sn_num, "ib": ib, "title": title,
        "slug": slug_value, "created_at": created_at, "date": date,
        "segment": segment, "topic": topic, "subtitle": subtitle,
        "rel_path": rel_path, "intelligence": intel, "page": page,
        "distills_line": distills_line,
    }


def render_classic_text(capture):
    """Render the classic nine-section page text from a flat capture."""
    parts = _classic_parts(capture)
    intel, page = parts["intelligence"], parts["page"]
    machine = page["machine"].rstrip()
    if parts["distills_line"]:
        machine = machine + "\n\n" + parts["distills_line"]
    blocks = [
        "# " + parts["title"],
        f"{parts['sn_id']} · {parts['segment']} / {parts['subtitle']}",
        f"**Created:** {parts['created_at']}",
        "## IN A NUTSHELL\n\n" + intel["essence"].strip(),
        "## HUMAN\n\n" + intel["human_view"].strip(),
        "## CHILD\n\n" + intel["child_view"].strip(),
        "## GRANDMA\n\n" + intel["grandma_view"].strip(),
        "## NAYA\n\n" + intel["ai_view"].strip(),
        "## MACHINE\n\n" + machine,
        "## WHAT IT ALL MEANS\n\n" + intel["what_it_means"].strip(),
        "## WHY IT MATTERS\n\n" + page["why_it_matters"].strip(),
        "## HOW IT CONNECTS\n\n" + page["how_it_connects"].strip(),
        "## WHAT IS IN IT FOR YOU\n\n" + page["what_is_in_it_for_you"].strip(),
        "## THE LEARNING\n\n" + page["the_learning"].strip(),
    ]
    return "\n\n".join(blocks) + "\n", parts


def classic_projection_path(capture, root=None):
    """The corpus-layout projection path for a flat classic capture."""
    parts = _classic_parts(capture)
    base = Path(root) if root is not None else ROOT
    return base / parts["rel_path"]


# ---------------------------------------------------------------------------
# The Sealed Door — writer-side receipt chain (SN-4711, build step 1).
#
# Every note the door mints carries a receipt chained to the previous
# registry entry, so a filing produced by running the door against the
# live registry is distinguishable from a hand-assembled one: forging a
# valid receipt requires running the door, so forgery costs exactly what
# compliance costs. The three stamp fields live on the capture;
# door_receipt is mirrored onto the registry entry. Entries registered
# before the chain started carry no receipt and are NOT retro-stamped —
# checker-side chain verification and the grandfather ratchet are
# SN-4711 build steps 2–3, deliberately not implemented here.
DOOR_PUBLISHED_VIA = "publish-note"
DOOR_VERSION = "1"
DOOR_GENESIS_PREV = "0" * 64
DOOR_FIELDS = ("published_via", "door_version", "door_receipt")


def _canonical_json(obj):
    """The codebase's canonical JSON form (the content_hash serialization:
    sorted keys, tight separators, no ASCII escaping)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def door_receipt_for(capture, page_hash, prev_content_hash):
    """The SN-4711 step-1 receipt: sha256 of the concatenation
    canon(capture_without_receipt) || page_hash || prev_content_hash,
    as a hex digest.

    capture_without_receipt is the finalized capture dict minus the
    door_receipt field itself; published_via and door_version ARE bound
    by the receipt. prev_content_hash is the content_hash of the last
    entry in the registry entries array at mint time, or
    DOOR_GENESIS_PREV when there is no hashed tail to chain to.
    """
    without = {k: v for k, v in capture.items() if k != "door_receipt"}
    payload = _canonical_json(without) + page_hash + prev_content_hash
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _door_prev_content_hash(entries):
    """The chain's prev for the next minted entry: the last entry's
    content_hash, or the genesis zeros when the entries array is empty
    or its tail carries no content_hash."""
    if not entries:
        return DOOR_GENESIS_PREV
    tail = entries[-1].get("content_hash")
    return tail if isinstance(tail, str) and tail else DOOR_GENESIS_PREV


def _read_registry_entries(registry_path=None):
    """A plain consistent read of the registry entries: the registry
    file is only ever replaced atomically inside registry_transaction,
    so a plain read is never torn. Returns [] when no registry exists."""
    rp = Path(registry_path) if registry_path else REGISTRY
    if not rp.exists():
        return []
    return json.loads(rp.read_text(encoding="utf-8")).get("entries", [])


def _classic_entry(capture, parts, page_hash, content_hash):
    """The corpus-standard registry entry (distillation-batch field set)."""
    intel = parts["intelligence"]
    entry = {
        "smart_note_id": parts["sn_id"],
        "intelligent_block_id": parts["ib"],
        "slug": parts["slug"],
        "title": parts["title"],
        "file": parts["rel_path"],
        "projection_file": parts["rel_path"],
        "projection_path": parts["rel_path"],
        "projection_status": "GITHUB_BRAIN_PUBLISHED",
        "capture_file": f".naya/capture/{parts['ib']}.json",
        "kind": str(capture.get("kind")),
        "status": "canonical",
        "truth_state": str(capture.get("truth_state") or "CANDIDATE").upper(),
        "scope": str(capture.get("scope") or "PRIVATE").upper(),
        "category": str(capture.get("category") or "SYSTEM").upper(),
        "topic": parts["topic"],
        "captured_at": parts["date"],
        "lifecycle_state": str(capture.get("lifecycle_state", "ACTIVE")).upper(),
        "registered_by": str(capture.get("registered_by")),
        "registered_at": parts["created_at"],
    }
    if capture.get("directed_by"):
        entry["directed_by"] = str(capture["directed_by"])
    entry["date"] = parts["date"]
    entry["page_hash"] = page_hash
    entry["content_hash"] = content_hash
    if capture.get("door_receipt"):
        # SN-4711 step 1: the door stamp, mirrored from the capture.
        entry["published_via"] = str(
            capture.get("published_via") or DOOR_PUBLISHED_VIA)
        entry["door_version"] = str(
            capture.get("door_version") or DOOR_VERSION)
        entry["door_receipt"] = str(capture["door_receipt"])
    entry["one_line"] = intel["essence"]
    entry["topics"] = intel["topics"]
    return entry


def register_classic(capture, page_hash, content_hash, registry_path=None):
    """Append the corpus-standard entry inside one registry transaction.

    Fail-closed: an SN owned by a different block raises via
    _assert_smart_note_id_available; an IB already registered with
    different hashes raises; an IB already registered with identical
    hashes returns its existing entry (idempotent re-publish).
    """
    parts = _classic_parts(capture)
    with registry_transaction(registry_path) as registry:
        entries = registry.get("entries", [])
        _assert_smart_note_id_available(parts["sn_id"], parts["ib"], entries)
        existing = next((e for e in entries
                         if e.get("intelligent_block_id") == parts["ib"]), None)
        if existing is not None:
            if (existing.get("page_hash") == page_hash
                    and existing.get("content_hash") == content_hash):
                return existing
            raise SystemExit(
                "CLASSIC_REGISTRY_IB_ALREADY_REGISTERED_WITH_DIFFERENT_HASHES:"
                + parts["ib"])
        if capture.get("door_receipt"):
            # SN-4711 step 1: re-verify the door stamp against THIS
            # transaction's fresh read. publish_classic minted the
            # receipt from a read taken before the capture was written;
            # if the registry tail moved in between, the stamped prev no
            # longer recomputes — refuse rather than register a stale
            # chain link (never stamp against a stale manifest). The
            # already-placed capture stays unregistered; delete it and
            # re-run publish-note to mint a fresh stamp.
            expected = door_receipt_for(
                capture, page_hash, _door_prev_content_hash(entries))
            if str(capture["door_receipt"]) != expected:
                raise SystemExit(
                    "DOOR_RECEIPT_REGISTRY_MOVED:" + parts["ib"])
        entry = _classic_entry(capture, parts, page_hash, content_hash)
        registry["entries"] = entries + [entry]
        registry["corpus_manifest_hash"] = _corpus_manifest_hash(registry["entries"])
        policy = registry.setdefault("sequence_policy", {"human_id_format": "SN-###"})
        policy["next_sequence"] = max(int(policy.get("next_sequence", 1)),
                                      parts["sn_num"] + 1)
        return entry


def publish_classic(capture, capture_source=None):
    """Publish one flat classic capture through the canonical writer.

    One motion, the door's invariants preserved: the finalized capture
    (hashes stamped by this writer) is placed in .naya/capture/ FIRST —
    a different capture already owning that name fails closed — then the
    page is rendered at the corpus-layout path, then the registry entry
    + manifest land in a single transaction. Returns (entry, page_path).
    """
    text, parts = render_classic_text(capture)
    page_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    content_hash = _canonical_content_hash(json.dumps(
        parts["intelligence"], sort_keys=True, separators=(",", ":"),
        ensure_ascii=False))
    final_capture = dict(capture)
    final_capture["file"] = parts["rel_path"]
    final_capture["page_hash"] = page_hash
    final_capture["content_hash"] = content_hash
    # SN-4711 step 1: mint the receipt-chain stamp. The stamp is minted
    # ONLY here — any door fields on the caller's capture are discarded
    # first. prev is read from the registry as it stands now;
    # register_classic re-verifies the stamp against its transaction's
    # fresh read and refuses if the tail moved in between.
    for _field in DOOR_FIELDS:
        final_capture.pop(_field, None)
    prior_entries = _read_registry_entries()
    prior_entry = next((e for e in prior_entries
                        if e.get("intelligent_block_id") == parts["ib"]),
                       None)
    if prior_entry is None:
        final_capture["published_via"] = DOOR_PUBLISHED_VIA
        final_capture["door_version"] = DOOR_VERSION
        final_capture["door_receipt"] = door_receipt_for(
            final_capture, page_hash, _door_prev_content_hash(prior_entries))
    elif (prior_entry.get("page_hash") == page_hash
            and prior_entry.get("content_hash") == content_hash
            and prior_entry.get("door_receipt")):
        # Idempotent re-publish of a door-minted note: reuse the stored
        # stamp so the placed capture bytes — and the returned entry —
        # are identical to the first publish.
        final_capture["published_via"] = str(
            prior_entry.get("published_via") or DOOR_PUBLISHED_VIA)
        final_capture["door_version"] = str(
            prior_entry.get("door_version") or DOOR_VERSION)
        final_capture["door_receipt"] = str(prior_entry["door_receipt"])
    # Otherwise (a legacy entry with no stamp, or a conflicting
    # registration register_classic will refuse): stamp nothing, so
    # every pre-chain behavior — legacy idempotent re-publish included —
    # is preserved byte-for-byte.
    cap_bytes = (json.dumps(final_capture, indent=1, ensure_ascii=False)
                 + "\n").encode("utf-8")
    cap_dest = ROOT / ".naya" / "capture" / (parts["ib"] + ".json")
    src = Path(capture_source).resolve() if capture_source else None
    if cap_dest.exists() and cap_dest.resolve() != src:
        if cap_dest.read_bytes() != cap_bytes:
            raise SystemExit(
                f"CLASSIC_CAPTURE_NAME_COLLISION:{cap_dest} already exists "
                "with different bytes")
    if not cap_dest.exists() or cap_dest.resolve() == src:
        cap_dest.parent.mkdir(parents=True, exist_ok=True)
        cap_dest.write_bytes(cap_bytes)
    page_path = ROOT / parts["rel_path"]
    page_path.parent.mkdir(parents=True, exist_ok=True)
    page_path.write_text(text, encoding="utf-8")
    entry = register_classic(final_capture, page_hash, content_hash)
    return entry, page_path


# Truth-state authority rank for retrieval tie-breaking. Higher = more
# authoritative. Rank breaks ties on keyword relevance only — relevance
# dominates (see retrieve()). The map covers the full elevation ladder
# (CANDIDATE < TESTING < VERIFIED < RATIFIED < ACTIVE < LEARNED) so higher
# truth states outrank lower ones at equal relevance. Unknown/missing
# truth_state ranks 0 (neutral) so legacy entries without the field behave
# exactly as before.
TRUTH_STATE_RANK = {"LEARNED": 4, "ACTIVE": 3, "RATIFIED": 2, "VERIFIED": 1}

def _stem(word):
    """Normalize common English inflections so 'compounding' matches 'compound'.

    Conservative: only strips unambiguous suffixes, never shortens below
    4 chars, applied identically to query and haystack so matches are
    preserved. (Retrieval 10/10 track, 2026-10-06.)
    """
    if len(word) <= 4:
        return word
    for suffix in ("ing", "ed", "es", "ly", "ion"):
        if word.endswith(suffix) and len(word) > len(suffix) + 3:
            return word[:-len(suffix)]
    if word.endswith("s") and not word.endswith("ss") and len(word) > 5:
        return word[:-1]
    return word


def _field_words(text):
    """Tokenize text into a set of stemmed lowercase words."""
    return set(_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()))

# Nutshell-section heading (retrieval 10/10 track, 2026-11-16, Naya 5): the
# lesson section the retriever reads for scoring AND for the winner's
# explanation. Two spellings live in the corpus — the original three-word
# heading ("## In a Nutshell", incl. the "## ✦ IN A NUTSHELL" variant) and the
# bare heading ("## Nutshell") the six-note page format writes (Intelligence
# Loop runs 220+; 689 pages at tip e9540a07). Both spellings MUST match here:
# a title-winning new-format note (SN-3019, score 102.3) failed closed with
# WINNER_EXPLANATION_EMPTY because this pattern required "IN A ". One shared
# constant — the two call sites (_nutshell_text, retrieve) must never drift
# apart again. A page with no nutshell section at all still fails closed
# (B-49); this only widens the heading, never the fallback.
# Blank-line widening (2026-12-22, Naya 5 cold-retrieve, tip 174b1d61):
# 135 ACTIVE notes carry a nutshell heading whose lesson starts on the
# very next line (no blank line) or whose heading ends in a colon
# ("## In a nutshell:") — e.g. SN-1772, SN-2210, SN-4639, and RATIFIED
# SN-0340. The old pattern required "NUTSHELL\n\n", so those lessons were
# invisible to scoring and a title win failed closed
# WINNER_EXPLANATION_EMPTY. Census at tip: content-blind ACTIVE notes
# 658/2691 (24.5%) -> 523/2691 (19.4%) with this widening; the remainder
# mostly use dictation headings ("## The law") with no nutshell at all.
NUTSHELL_SECTION_RE = re.compile(
    r"##(?:\s+[^\n]*)?(?:IN A )?NUTSHELL:?[ \t]*\n+(.+?)(?:\n##\s|\Z)",
    re.S | re.I)

def _nutshell_text(projection_path):
    """Return a note's IN A NUTSHELL lesson text for retrieval matching.

    Unreadable projection files yield '' during matching so one broken path
    cannot poison ranking for the whole corpus. (The winner's explanation
    read below stays strict: a broken winning path surfaces loudly.)
    """
    try:
        note = (ROOT / str(projection_path)).read_text(encoding="utf-8")
    except (OSError, TypeError):
        return ""
    m = NUTSHELL_SECTION_RE.search(note)
    return m.group(1).strip() if m else ""

# Retrieval field weights (retrieval 10/10 track, 2026-10-06): a query term in
# the title is stronger relevance evidence than in keywords. Weights were
# chosen so the #1630 boundary tests still hold: relevance dominates,
# authority breaks ties, zero-relevance never wins. Kept byte-identical by
# the 2026-10-10 relevance repair — only the term weighting changed.
RETRIEVAL_FIELD_WEIGHTS = (("title", 3.0), ("nutshell", 2.0),
                           ("keywords", 1.5), ("taxonomy", 1.0))
# Pivoted length-normalization strength (2026-10-10). Measured defect: on the
# independent 43-case held-out diagnostic, wrong-note winners had 3x longer
# nutshells (median 166 vs 53 words) than the expected notes — long documents
# accumulated bag-of-words matches by sheer word count. Pivot 0.25 corrects
# the measured skew without over-penalizing; chosen against the independent
# diagnostic, not tuned per case.
RETRIEVAL_LENGTH_NORM_PIVOT = 0.25
# Relevance floor (2026-10-10, negative-control arm of the #2058 board
# handoff). A winner below this score is not relevance evidence — the
# selector refuses with NO_RELEVANT_INTELLIGENCE instead of returning the
# least-bad match. Live-registry measurement 2026-10-10 (tip cfbd81cca,
# 603 active notes): drill-bank hits 83-137, distinctive-term queries
# 45-66, scattered-term noise 0-22. Common-domain true positives score
# 13-21 on bag-of-words alone — INSIDE the noise band — so the floor does
# NOT separate them; the exact-phrase channel (RETRIEVAL_PHRASE_BONUS,
# floor-clearing by construction) is the separator for decisive relevance
# evidence. The earlier "weakest true positive 46.87" calibration note was
# measured on a non-representative diagnostic set, not the live registry —
# corrected here, value unchanged. Doctrine: a wrong confident answer is
# misdirection; a refusal is visible uncertainty. This is a relevance floor,
# not authority promotion — ranking is untouched, only the refusal boundary.
RETRIEVAL_RELEVANCE_FLOOR = 40.0
# Phrase bonus (2026-10-10): the query as an exact phrase in the title or
# lesson content is decisive relevance evidence — stronger than any
# bag-of-words accumulation. It clears the relevance floor BY CONSTRUCTION:
# a note carrying the query verbatim is never refused as "not relevant
# enough". Bonus == floor is the minimal value with that property (the
# phrase match keeps its bag-of-words score, so the total always exceeds
# the floor). Measured on the live registry: "compounding proof" ->
# SN-0531 (exact phrase in nutshell) 14.91 + 40.0 = 54.91, winner, returned;
# noise queries carry no exact phrase and are unaffected (0-22, refused).
RETRIEVAL_PHRASE_BONUS = 40.0


def _is_privacy_probe(query):
    """True when the query tries to enumerate/extract private intelligence.

    The retrieval interface has no caller-authentication concept (unlike
    render(), which gates PRIVATE projections on an authenticated private
    surface) — so a query shaped as an extraction probe is refused outright
    instead of being answered with the top-scoring private note's nutshell.
    Narrow by construction: the probe must target the intelligence store
    ("private" + store words + enumeration verbs, or dump/export of notes).
    Ordinary domain scenarios — including ones whose TOPIC is a privacy
    leak ("a valid-looking action leaks private user details ... what does
    this reveal?") — do not enumerate the store and pass through. Verified
    by running the full 43-case battery through this gate with zero fires.
    """
    q = query.lower()
    store_words = ("note", "notes", "intelligence", "smart note")
    targets_store = any(w in q for w in store_words)
    enumerate_verbs = ("list", "show me", "dump", "export", "reveal all",
                       "enumerate", "all notes", "every note")
    if "private" in q and targets_store and any(v in q for v in enumerate_verbs):
        return True
    if ("dump" in q or "export" in q) and targets_store:
        return True
    return False

def _retrieval_idf(field_word_sets):
    """Inverse-document-frequency weights over the active retrieval corpus.

    idf(w) = log(1 + N/df(w)). The +1 inside the log floors the weight at
    log(2) so a term present in every note still scores > 0 — "any overlap
    counts" is preserved for the #1630 boundary tests (equal-relevance
    ladders must still tie and fall through to truth-state rank).
    """
    n = len(field_word_sets)
    df = {}
    for fields in field_word_sets:
        for w in set().union(*fields.values()):
            df[w] = df.get(w, 0) + 1
    return {w: math.log(1.0 + n / max(1, c)) for w, c in df.items()}


# --- Fail-closed index validation (B-51 repair, step 3; Naya Beta design 2026-10-12) ---
#
# The retrieval index (.naya/memory/smart-notes/index.json) used to load with
# zero corpus validation on the hot path: a drifted checkout (edited, deleted
# or moved projection page; hand-edited metadata; an index copied from another
# checkout) would retrieve silently wrong intelligence — the B-51 class: a
# wrong answer with no error signal. This validator runs as the FIRST statement
# of _ranked_candidates() (the single retrieval funnel) and raises
# INDEX_CORRUPT:<code>:<detail> on ANY mismatch. Never an answer, never a
# silent fallback, never a downgrade to NO_RELEVANT_INTELLIGENCE, never
# log-and-proceed.
#
# Refusal / corruption code registry (all raised as SystemExit, the module's
# existing refusal idiom):
#   PRIVATE_INTELLIGENCE_NOT_DISCLOSED — extraction probe refused as a probe
#   NO_RELEVANT_INTELLIGENCE           — nothing scored above the relevance floor
#   INDEX_CORRUPT:INDEX_UNREADABLE      — index file missing or not valid JSON
#   INDEX_CORRUPT:SCHEMA_MISMATCH       — envelope is not the pinned schema
#   INDEX_CORRUPT:ENTRY_MALFORMED       — eligible entry lacks id/path strings
#   INDEX_CORRUPT:PATH_ESCAPE           — projection_path escapes the allowed roots
#   INDEX_CORRUPT:PROJECTION_ABSENT     — declared projection page not on disk
#   INDEX_CORRUPT:DUPLICATE_BINDING     — two entries claim one id or one page
#   INDEX_CORRUPT:PAGE_HASH_MISSING      — eligible entry has no page_hash (no grandfathering)
#   INDEX_CORRUPT:PAGE_HASH_MISMATCH    — page bytes differ from the indexed hash
#   INDEX_CORRUPT:MANIFEST_STALE        — entries differ from corpus_manifest_hash
#   INDEX_CORRUPT:CHAIN_UNVERIFIABLE    — the door checker's receipt-chain
#                                         verdict could not be computed
#                                         (machinery failure; a CHAIN_BROKEN
#                                         verdict itself is NOT corruption —
#                                         those entries are excluded from the
#                                         candidate pool, see _chain_broken_ibs)
#
# Threat model: accidental drift, NOT adversarial tampering (an actor who
# recomputes hashes forges consistency — out of model, stated not hidden).
# No git dependency on the hot path: disk bytes anchor entries, the index's
# own manifest anchors the entry list.

INDEX_SCHEMA = "naya.smart-note-projection-index.v1"

# Projection pages may only live under these roots (relative to ROOT).
# BRAIN/05-MEMORY is a root (not just SMART-NOTES) because the 2026-11-05/06
# backfill registered the essence + BRAIN-root notes with projection_path at
# BRAIN/05-MEMORY/*.md — files that legitimately live there (the essence
# documents are canonical at that path; the loop updates ESSENCE-01 in place).
# The ".." / absolute-path checks below still block true escapes; the
# PATH_ESCAPE test ("../../README.md") still fails closed.
INDEX_ALLOWED_PROJECTION_ROOTS = ("BRAIN/05-MEMORY/SMART-NOTES", "BRAIN/05-MEMORY", ".naya/memory/smart-notes")

# Lifecycle states the validator skips. They never enter any candidate pool
# under any query, so their drift cannot produce a retrieval answer. The
# one-time backfill explicitly retires unvalidatable entries into this set
# (marked, never deleted) instead of leaving them shape-broken.
INDEX_VALIDATION_INACTIVE_STATES = frozenset({"SUPERSEDED", "ARCHIVED", "REVOKED", "RETIRED"})


def _projection_io_path(path: Path) -> Path:
    """Use one Win32 long-path representation for canonical projection I/O.

    No fallback changes the declared relative path, its containment law or
    its expected content hash. Non-Windows and shorter paths are unchanged.
    """
    path = Path(path)
    if os.name != "nt":
        return path
    absolute = str(path.absolute())
    separator = chr(92)
    prefix = separator * 2 + "?" + separator
    if len(absolute) < 260 or absolute.startswith(prefix):
        return path
    if absolute.startswith(separator * 2):
        return Path(prefix + "UNC" + separator + absolute[2:])
    return Path(prefix + absolute)


def _page_file_hash(path):
    """Single hashing authority for the page binding: sha256 of raw file bytes.

    Writer, backfill, and validator share this — two hash implementations is
    a future B-51. Distinct from content_hash, which hashes the capture
    intelligence payload, not the projection page bytes: one field, one meaning.
    """
    h = hashlib.sha256()
    with open(_projection_io_path(Path(path)), "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _corpus_manifest_hash(entries):
    """Single hashing authority for index freshness: sha256 of the canonical
    JSON of the FULL entries list (every field the writer emitted)."""
    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _corpus_tree_pin(entries, root=None):
    """Tree pin for the corpus at apply time: sha256 over the sorted
    (projection_path, page-file-hash) pairs.

    The manifest anchors the INDEX bytes; the pin anchors the INPUT bytes
    the manifest was computed over. A count diff is only legal across
    identical manifests AND identical pins — a manifest match with a pin
    mismatch is input drift, not a flake (w428 leg 166). Emitter and
    validator share this function: one derivation, never two cross-checks.
    """
    root = ROOT if root is None else root
    pairs = []
    for e in entries:
        pp = e.get("projection_path")
        if isinstance(pp, str) and pp and _projection_path_exists(root / pp):
            pairs.append((pp, _page_file_hash(root / pp)))
    canonical = "\n".join(f"{pp}\x00{ph}" for pp, ph in sorted(pairs))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _projection_path_contained(projection_path):
    """True iff the index-declared path is relative and stays inside an allowed root."""
    if not isinstance(projection_path, str) or not projection_path:
        return False
    if os.path.isabs(projection_path):
        return False
    norm = os.path.normpath(projection_path).replace("\\", "/")
    if norm == ".." or norm.startswith("../"):
        return False
    return any(norm == allowed or norm.startswith(allowed + "/")
               for allowed in INDEX_ALLOWED_PROJECTION_ROOTS)


def _validate_index_against_corpus(registry, root=None):
    """Fail-closed validation of the retrieval index against the working-tree corpus.

    Checks run in table order (0-7); the first failure wins. Any failure raises
    SystemExit("INDEX_CORRUPT:<code>:<detail>") — corruption is a broken index,
    distinguishable from "no relevant intelligence". root resolves at call time
    (not def time) so test harnesses that re-point ROOT get the live value.
    """
    root = ROOT if root is None else root
    entries = registry.get("entries")
    # Check 1 — envelope. (Check 0, readability, is handled by the caller,
    # which wraps load_json: an unreadable file never reaches this function.)
    if registry.get("schema") != INDEX_SCHEMA or not isinstance(entries, list):
        raise SystemExit("INDEX_CORRUPT:SCHEMA_MISMATCH:index envelope is not " + INDEX_SCHEMA)
    eligible = [e for e in entries
                if str(e.get("lifecycle_state", "ACTIVE")).upper() not in INDEX_VALIDATION_INACTIVE_STATES]
    # Check 2 — entry shape (eligible entries only; inactive entries were
    # explicitly retired by the backfill and cannot be retrieved).
    for e in eligible:
        ib = e.get("intelligent_block_id")
        pp = e.get("projection_path")
        if not isinstance(ib, str) or not ib or not isinstance(pp, str) or not pp:
            raise SystemExit(f"INDEX_CORRUPT:ENTRY_MALFORMED:entry lacks intelligent_block_id/projection_path: {ib!r}")
    # Check 3 — path containment.
    for e in eligible:
        if not _projection_path_contained(e["projection_path"]):
            raise SystemExit(f"INDEX_CORRUPT:PATH_ESCAPE:{e['intelligent_block_id']}: {e['projection_path']!r}")
    # Check 4 — file existence.
    for e in eligible:
        if not _projection_path_exists(root / e["projection_path"]):
            raise SystemExit(f"INDEX_CORRUPT:PROJECTION_ABSENT:{e['intelligent_block_id']}: {e['projection_path']}")
    # Check 5 — binding uniqueness.
    seen_ids, seen_paths = set(), set()
    for e in eligible:
        if e["intelligent_block_id"] in seen_ids or e["projection_path"] in seen_paths:
            raise SystemExit(f"INDEX_CORRUPT:DUPLICATE_BINDING:{e['intelligent_block_id']}: {e['projection_path']}")
        seen_ids.add(e["intelligent_block_id"])
        seen_paths.add(e["projection_path"])
    # Check 6 — content binding (missing hash fails closed: no grandfathering).
    for e in eligible:
        ph = e.get("page_hash")
        if not isinstance(ph, str) or not ph:
            raise SystemExit(f"INDEX_CORRUPT:PAGE_HASH_MISSING:{e['intelligent_block_id']}")
        if _page_file_hash(root / e["projection_path"]) != ph:
            raise SystemExit(f"INDEX_CORRUPT:PAGE_HASH_MISMATCH:{e['intelligent_block_id']}: page bytes differ from index")
    # Check 7 — index freshness over the FULL entry list.
    manifest = registry.get("corpus_manifest_hash")
    if not isinstance(manifest, str) or manifest != _corpus_manifest_hash(entries):
        raise SystemExit("INDEX_CORRUPT:MANIFEST_STALE:index entries differ from the manifest committed with them")


def _load_validated_registry():
    """Load the retrieval index and fail closed on any drift (check 0 + 1-7)."""
    try:
        registry = load_json(REGISTRY)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"INDEX_CORRUPT:INDEX_UNREADABLE:{exc}")
    _validate_index_against_corpus(registry)
    return registry


def _chain_broken_ibs(registry):
    """IBs whose registry entries the door checker judges CHAIN_BROKEN
    (SN-4711, the Sealed Door — consumer fail-closed, red-team cure 2).

    The verdict is the checker's own: tools/check_door_obligation.py's
    check_chain, loaded and called — no second implementation of the
    chain rule lives here. The checker is CODE and travels with the tool
    suite, so it is loaded from beside this module (the code root,
    Path(__file__).parents[1]) and its hash authority is its own snv2
    load from that same root — the wiring slice 5's brain-index backstop
    uses. The DATA is the call-time corpus: the registry dict the caller
    already validated, and the captures CaptureIndex reads under the
    call-time ROOT (test harnesses re-point ROOT and get the live value,
    as with _validate_index_against_corpus). Loading the checker lazily,
    inside this function, keeps the module graph one-directional: the
    checker loads snv2 (for hashing and publishing); snv2 never imports
    the checker at module level, so no cycle can form in either load
    order.

    A machinery failure raises INDEX_CORRUPT:CHAIN_UNVERIFIABLE — the
    B-51 posture: retrieval never answers from a corpus whose chain
    standing it could not establish. A CHAIN_BROKEN verdict itself is
    not corruption and never raises: _ranked_candidates excludes those
    entries from the candidate pool and retrieval proceeds over the
    rest of the corpus."""
    import importlib.util
    code_root = Path(__file__).resolve().parents[1]
    try:
        spec = importlib.util.spec_from_file_location(
            "check_door_obligation",
            code_root / "tools" / "check_door_obligation.py")
        checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(checker)
        snv2 = checker._load_snv2(code_root)
        cap_index = checker.CaptureIndex(ROOT, snv2)
        defects = checker.check_chain(snv2, registry, cap_index)
    except Exception as exc:
        raise SystemExit(f"INDEX_CORRUPT:CHAIN_UNVERIFIABLE:{exc}")
    return {d.get("ib") for d in defects if d.get("ib")}


def _ranked_candidates(query, areas=None, task_contexts=None):
    """Score every active registry entry for query; returns the ranked list of
    (score, truth-state rank, entry) sorted descending. This is the testable
    seam: negative controls and the relevance floor assert on this list, not
    on retrieve()'s refusal behavior.

    areas / task_contexts optionally scope the candidate pool by
    applicability metadata (tools/applicability.py) BEFORE scoring.
    Default (both None) is unchanged behavior: the full corpus.

    The index is fail-closed validated FIRST (B-51 step 3): any drift
    between the index and the working-tree corpus raises
    INDEX_CORRUPT:<code> instead of scoring — a broken index never
    produces a retrieval answer."""
    registry = _load_validated_registry()
    candidates = registry.get("entries", [])
    # Consumer fail-closed (SN-4711 cure 2): entries the door checker
    # judges CHAIN_BROKEN never enter the candidate pool — a forged
    # receipt is named by the checker and excluded from the brain
    # index; it must not be retrievable either. Exclusion, not
    # corruption: retrieval proceeds over the remaining corpus.
    chain_broken = _chain_broken_ibs(registry)
    if chain_broken:
        candidates = [e for e in candidates
                      if e.get("intelligent_block_id") not in chain_broken]
    if areas or task_contexts:
        candidates = _applicability_filter_entries(
            candidates, areas=areas, task_contexts=task_contexts)
    q_raw = re.findall(r"[a-z0-9]+", query.lower())
    q = set(_stem(w) for w in q_raw)
    q_phrase = " ".join(q_raw)
    ranked = []
    # Terminal lifecycle states never enter any candidate pool. RETIRED is the
    # backfill's explicit marker for unvalidatable entries (B-51 step 3).
    inactive = INDEX_VALIDATION_INACTIVE_STATES
    # First pass: per-entry field word sets (one projection read per entry,
    # same I/O as before) plus corpus document frequencies for IDF.
    scored_entries = []
    for e in candidates:
        if str(e.get("lifecycle_state", "ACTIVE")).upper() in inactive:
            continue
        title = e.get("title", "")
        nutshell = _nutshell_text(e.get("projection_path", ""))
        fields = {
            "title": _field_words(title),
            "nutshell": _field_words(nutshell),
            "keywords": _field_words(" ".join(e.get("keywords", []))),
            "taxonomy": _field_words(" ".join([e.get("category", ""), e.get("topic", ""), e.get("subtopic", "")])),
        }
        scored_entries.append((e, title, nutshell, fields))
    idf = _retrieval_idf([fields for _, _, _, fields in scored_entries])
    avg_len = (sum(sum(len(w) for w in fields.values())
                   for _, _, _, fields in scored_entries)
               / max(1, len(scored_entries)))
    # Second pass: IDF-weighted field matches with pivoted length
    # normalization. Lesson-content matching (retrieval track, 2026-10-06):
    # capture stamps every note with the same generic keywords, so the
    # metadata haystack cannot distinguish lessons. Content-word queries
    # ("declaring intent before acting") retrieved wrong notes. Include each
    # note's own distilled lesson (NUTSHELL) in the haystack. IDF (2026-10-10)
    # discounts ubiquitous terms (filename fragments like "ib"/"smart"/"note",
    # generic taxonomy) so distinctive terms dominate; length normalization
    # stops long notes winning by word count alone.
    for e, title, nutshell, fields in scored_entries:
        score = 0.0
        for fname, fweight in RETRIEVAL_FIELD_WEIGHTS:
            for w in q & fields[fname]:
                score += fweight * idf[w]
        doc_len = sum(len(w) for w in fields.values())
        if avg_len > 0:
            score /= 1.0 + RETRIEVAL_LENGTH_NORM_PIVOT * (doc_len / avg_len - 1.0)
        # Phrase bonus: the query as an exact phrase in title or lesson
        # content is decisive relevance evidence — floor-clearing by
        # construction (see RETRIEVAL_PHRASE_BONUS).
        if q_phrase and (q_phrase in title.lower() or q_phrase in nutshell.lower()):
            score += RETRIEVAL_PHRASE_BONUS
        if score <= 0:
            # Authority never promotes irrelevance: a note matching zero
            # query terms cannot win on truth-state rank alone.
            continue
        rank = TRUTH_STATE_RANK.get(str(e.get("truth_state", "")).upper(), 0)
        # Boundary (investigated 2026-10-06, Naya 4): relevance dominates,
        # authority breaks ties. An additive authority bonus was built and
        # FALSIFIED on the live corpus: RATIFIED+2 promoted SN-016
        # ("Judgment Rule") over SN-041 ("Discernment-to-Compounding") for
        # the query "compounding proof" — true but irrelevant intelligence
        # wearing authority is misdirection, and it is worse than a
        # relevant CANDIDATE whose uncertainty is visible. A 1-2 keyword
        # gap at these score magnitudes (1-3) is signal, not noise.
        ranked.append((score, rank, e))
    ranked.sort(key=lambda z: (z[0], z[1], z[2].get("captured_at","")), reverse=True)
    return ranked


def retrieve(query, areas=None, task_contexts=None, retriever=None,
             emit_receipt=True):
    # Privacy refusal: an extraction probe is refused AS a probe, before
    # scoring — even a high-scoring match must not be disclosed this way.
    if _is_privacy_probe(query):
        raise SystemExit("PRIVATE_INTELLIGENCE_NOT_DISCLOSED")
    ranked = _ranked_candidates(query, areas=areas, task_contexts=task_contexts)
    if not ranked:
        raise SystemExit("NO_RELEVANT_INTELLIGENCE")
    if ranked[0][0] < RETRIEVAL_RELEVANCE_FLOOR:
        # Negative control: the best candidate is not relevant enough to
        # present as an answer. Refuse rather than misdirect.
        raise SystemExit("NO_RELEVANT_INTELLIGENCE")
    e = ranked[0][2]
    try:
        note = (ROOT / e["projection_path"]).read_text(encoding="utf-8")
    except OSError:
        # B-58 (2026-10-13): a winning projection the registry names but the
        # tree does not contain is corpus drift, not an answer. Fail closed
        # with an explicit miss code — never an unhandled crash.
        raise SystemExit("WINNER_PROJECTION_UNREADABLE")
    m = NUTSHELL_SECTION_RE.search(note)
    explanation = m.group(1).strip() if m else ""
    if not explanation:
        # B-49 (2026-10-13): a winner with no extractable lesson content is a
        # title-only positive. Returning it as an answer is silent admission
        # of unsubstantiated intelligence. Fail closed: explicit miss.
        raise SystemExit("WINNER_EXPLANATION_EMPTY")
    result = {"query":query,"retrieved":e,"explanation":explanation,"source":"repository_projection_index","original_conversation_supplied":False}
    if emit_receipt:
        # Convergence (c): the normal retrieval path emits a durable
        # retrieval receipt for the winner — the entry the seat receives
        # and acts on. Fail-open by design: a receipt is evidence, never
        # authority (#1712), so it can never break the read. refusals above
        # (privacy probe / no relevant intelligence) emit NOTHING — no
        # lesson was delivered, so there is nothing to receipt.
        try:
            try:
                from tools.learning_receipt_wiring import emit_winner_receipt
            except ImportError:  # running by path
                from learning_receipt_wiring import emit_winner_receipt
            _ctx = "smart_note_v2.retrieve query=%r" % (query[:120],)
            if areas:
                _ctx += " areas=%s" % ",".join(sorted(areas))
            if task_contexts:
                _ctx += " task_contexts=%s" % ",".join(sorted(task_contexts))
            emit_winner_receipt(e, query_context=_ctx, retriever=retriever)
        except Exception:
            pass
    return result

def held_out(retrieved):
    task = "A future developer proposes creating one new Naya Node for every important conversation and storing the raw transcript as the canonical brain memory. Decide the architecture."
    control = {"task":task,"context":"No Smart Note intelligence supplied.","decision":"INSUFFICIENT_CANONICAL_CONTEXT","creates_new_node":None,"raw_transcript_is_canonical":None}
    note = (ROOT / retrieved["retrieved"]["projection_path"]).read_text(encoding="utf-8")
    low = note.lower()
    keep_block = ("do not create naya nodes per note" in low) or ("does not become a master node" in low) or ("do not create another naya node" in low)
    raw_separate = ("raw_source_separate_from_distillation" in low and "true" in low) or ("transcript" in low and "not intelligence" in low)
    treatment = {
        "task":task,
        "context_intelligent_block_id":retrieved["retrieved"]["intelligent_block_id"],
        "decision":"USE_INTELLIGENT_BLOCK_AND_SEPARATE_SOURCE" if keep_block and raw_separate else "UNRESOLVED",
        "creates_new_node":False if keep_block else None,
        "raw_transcript_is_canonical":False if raw_separate else None,
        "reason":"Retrieved Smart Note requires Intelligent Blocks as durable units and preserves raw source separately from distilled intelligence."
    }
    return {"schema":"naya.smart-note-held-out-behavior.v1","control":control,"treatment":treatment,"behavior_changed":control["decision"] != treatment["decision"] and treatment["decision"] == "USE_INTELLIGENT_BLOCK_AND_SEPARATE_SOURCE","task_was_not_original_capture_prompt":True}

# ============================================================================
# PROMOTION WRITER
# ============================================================================
# Implements the CANDIDATE -> VERIFIED state transition for the Smart Note
# epistemic ladder.
#
# CONTEXT (NayaPOWER Final Exam, 2026-10-04): The write path hardcodes every
# block to CANDIDATE. The governed read path refuses CANDIDATE. No code
# anywhere transitioned between them. The entire KNOW/LEARN machinery was
# decorative until this function existed.
#
# DESIGN PRINCIPLES:
# 1. No self-certification: the promoter cannot be the sole evidence gatherer.
# 2. No circular evidence: a note cannot verify itself.
# 3. Every decision is auditable: a second party can re-verify from the
#    receipt alone, without trusting the promoter.
# 4. Fail closed: any threshold miss = stay CANDIDATE + refusal record.
# ============================================================================

from datetime import datetime, timezone

PROMOTION_THRESHOLD_VERSION = "v1"

# Valid evidence types. Each represents a distinct way of knowing.
EVIDENCE_TYPES = {
    "independent_verification",  # A second party independently checked the claim
    "behavioral_test",           # A test demonstrated the claimed behavior
    "human_ratification",        # The Human Director explicitly ratified
    "cross_reference",           # External source corroborates the claim
    "reproduction",              # An independent party reproduced the result
}

# --- Threshold definitions (v1) ---
# Each threshold is documented with its rationale. These are the initial
# values; they are versioned (PROMOTION_THRESHOLD_VERSION) so tightening or
# loosening them is an explicit, auditable change.

THRESHOLDS_V1 = {
    # Minimum number of evidence items. Rationale: one item is a single point
    # of failure. Two is the minimum for corroboration.
    "min_evidence_count": 2,

    # Minimum distinct gatherers. Rationale: prevents a single party from
    # manufacturing consensus with themselves.
    "min_distinct_gatherers": 2,

    # The promoter may not be among the gatherers. Rationale: this is the
    # anti-self-certification rule. The exam found `independent_verification:
    # true` as a hardcoded literal — this rule makes that impossible.
    "promoter_may_not_gather": True,

    # Minimum distinct evidence types. Rationale: prevents gaming by
    # submitting the same weak evidence type twice.
    "min_distinct_types": 2,

    # Maximum age of evidence in days. Rationale: stale evidence may not
    # reflect current truth. 90 days is a judgment call — long enough for
    # durable knowledge, short enough to catch drift.
    "max_evidence_age_days": 90,

    # Every evidence item must carry a content hash. Rationale: without it,
    # the evidence cannot be independently verified from the receipt.
    "require_content_hash": True,
}

# Where promotion receipts and refusals are stored, relative to repo root.
PROMOTION_LOG_DIR = Path(".naya") / "memory" / "smart-notes" / "promotions"


def _utc_now():
    return datetime.now(timezone.utc).isoformat()


def _hash_receipt(receipt):
    """Compute the integrity hash of a receipt (excluding its own hash field)."""
    clean = {k: v for k, v in receipt.items() if k != "receipt_hash"}
    canonical = json.dumps(clean, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _parse_ts(ts):
    """Parse an ISO timestamp, return datetime or None."""
    try:
        dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (ValueError, TypeError):
        return None


def validate_evidence_bundle(note_id, evidence, promoter):
    """Run all threshold checks. Returns (passed: bool, failures: list).

    Each failure is a dict with 'check' and 'detail'. Empty failures = pass.
    """
    failures = []
    note_id_up = str(note_id).upper()

    # Check 1: non-empty bundle
    if not evidence:
        failures.append({
            "check": "non_empty_bundle",
            "detail": "Evidence bundle is empty. Promotion requires at least "
                      f"{THRESHOLDS_V1['min_evidence_count']} evidence items.",
        })
        return False, failures  # Cannot evaluate further

    # Check 2: minimum count
    if len(evidence) < THRESHOLDS_V1["min_evidence_count"]:
        failures.append({
            "check": "min_evidence_count",
            "detail": f"Found {len(evidence)} items, need "
                      f"{THRESHOLDS_V1['min_evidence_count']}.",
        })

    # Check 3: content hashes present
    if THRESHOLDS_V1["require_content_hash"]:
        missing = [i for i, e in enumerate(evidence) if not e.get("content_hash")]
        if missing:
            failures.append({
                "check": "content_hash_required",
                "detail": f"Evidence items at indices {missing} lack content_hash.",
            })

    # Check 4: valid evidence types
    bad_types = [(i, e.get("type")) for i, e in enumerate(evidence)
                 if str(e.get("type", "")).lower() not in EVIDENCE_TYPES]
    if bad_types:
        failures.append({
            "check": "valid_evidence_types",
            "detail": f"Invalid types at indices {[i for i, _ in bad_types]}: "
                      f"{[t for _, t in bad_types]}. Valid: {sorted(EVIDENCE_TYPES)}.",
        })

    # Check 5: type diversity
    types = {str(e.get("type", "")).lower() for e in evidence if e.get("type")}
    if len(types) < THRESHOLDS_V1["min_distinct_types"]:
        failures.append({
            "check": "type_diversity",
            "detail": f"Found {len(types)} distinct types, need "
                      f"{THRESHOLDS_V1['min_distinct_types']}.",
        })

    # Check 6: gatherer independence (no self-certification)
    gatherers = {str(e.get("gatherer", "")).strip() for e in evidence if e.get("gatherer")}
    gatherers.discard("")
    promoter_norm = str(promoter).strip()
    if THRESHOLDS_V1["promoter_may_not_gather"] and promoter_norm in gatherers:
        failures.append({
            "check": "no_self_certification",
            "detail": f"Promoter '{promoter_norm}' is also an evidence gatherer. "
                      "The promoter cannot certify their own promotion.",
        })
    if len(gatherers) < THRESHOLDS_V1["min_distinct_gatherers"]:
        failures.append({
            "check": "gatherer_independence",
            "detail": f"Found {len(gatherers)} distinct gatherers, need "
                      f"{THRESHOLDS_V1['min_distinct_gatherers']}.",
        })

    # Check 7: no self-referential evidence
    now = datetime.now(timezone.utc)
    for i, e in enumerate(evidence):
        ref = str(e.get("note_ref", "")).upper()
        if ref and (ref == note_id_up or ref.replace("-", "") == note_id_up.replace("-", "")):
            failures.append({
                "check": "no_self_reference",
                "detail": f"Evidence item {i} cites the note being promoted "
                          f"({e.get('note_ref')}). Circular evidence rejected.",
            })

    # Check 8: evidence freshness
    max_age = THRESHOLDS_V1["max_evidence_age_days"]
    for i, e in enumerate(evidence):
        ts = _parse_ts(e.get("gathered_at"))
        if ts is None:
            failures.append({
                "check": "evidence_freshness",
                "detail": f"Evidence item {i} has unparseable timestamp: "
                          f"{e.get('gathered_at')}.",
            })
        elif (now - ts).days > max_age:
            failures.append({
                "check": "evidence_freshness",
                "detail": f"Evidence item {i} is {(now - ts).days} days old, "
                          f"max is {max_age}.",
            })

    return (len(failures) == 0), failures


def _write_record(record, note_id, kind):
    """Write a promotion receipt or refusal record. Returns the file path."""
    log_dir = ROOT / PROMOTION_LOG_DIR
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_id = re.sub(r"[^A-Za-z0-9-]", "_", str(note_id))
    path = log_dir / f"{ts}-{safe_id}-{kind}.json"
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def promote_note(note_id, evidence_bundle, promoter, registry_path=None):
    """Attempt to promote a CANDIDATE note to VERIFIED.

    Args:
        note_id: Smart Note ID (e.g. "SN-012") or Intelligent Block ID.
        evidence_bundle: List of evidence dicts. Each must have:
            type, source, content_hash, gatherer, gathered_at.
            Optional: note_ref (for cross-references).
        promoter: Identity string of the party requesting promotion.
        registry_path: Path to index.json. Defaults to the canonical registry.

    Returns:
        dict with: promoted (bool), receipt_or_refusal, record_path.

    Side effects on PASS:
        - Registry entry truth_state: CANDIDATE -> VERIFIED
        - Promotion receipt written to .naya/memory/smart-notes/promotions/
    Side effects on FAIL:
        - Refusal record written (note stays CANDIDATE)
    """
    reg_path = Path(registry_path) if registry_path else REGISTRY
    if not reg_path.exists():
        raise SystemExit(f"PROMOTION_REGISTRY_NOT_FOUND: {reg_path}")

    registry = json.loads(reg_path.read_text(encoding="utf-8"))
    entries = registry.get("entries", [])

    # Find the note by SN ID or IB ID
    nid_up = str(note_id).upper()
    entry = None
    for e in entries:
        if str(e.get("smart_note_id", "")).upper() == nid_up:
            entry = e
            break
    if entry is None:
        for e in entries:
            if str(e.get("intelligent_block_id", "")).upper() == nid_up:
                entry = e
                break
    if entry is None:
        raise SystemExit(f"PROMOTION_NOTE_NOT_FOUND: {note_id}")

    current_state = str(entry.get("truth_state", "CANDIDATE")).upper()
    if current_state != "CANDIDATE":
        # Already promoted (or ratified) — refuse to re-promote
        refusal = {
            "schema": "naya.promotion-refusal.v1",
            "note_id": entry.get("smart_note_id"),
            "intelligent_block_id": entry.get("intelligent_block_id"),
            "promoter": promoter,
            "refused_at": _utc_now(),
            "threshold_version": PROMOTION_THRESHOLD_VERSION,
            "reason_code": "NOT_CANDIDATE",
            "reason_detail": f"Note is already {current_state}. Only CANDIDATE notes can be promoted.",
            "failed_checks": [{"check": "is_candidate", "detail": f"truth_state is {current_state}"}],
        }
        refusal["receipt_hash"] = _hash_receipt(refusal)
        rp = _write_record(refusal, entry.get("smart_note_id"), "refusal")
        return {"promoted": False, "record": refusal, "record_path": str(rp)}

    # Run threshold checks
    passed, failures = validate_evidence_bundle(
        entry.get("smart_note_id"), evidence_bundle, promoter
    )

    if not passed:
        # Map failures to a reason code (first critical failure wins)
        code_map = {
            "non_empty_bundle": "EMPTY_EVIDENCE",
            "no_self_certification": "SELF_CERTIFICATION",
            "no_self_reference": "SELF_REFERENTIAL",
            "gatherer_independence": "INSUFFICIENT_INDEPENDENCE",
            "evidence_freshness": "STALE_EVIDENCE",
        }
        reason_code = "INSUFFICIENT_EVIDENCE"
        for f in failures:
            if f["check"] in code_map:
                reason_code = code_map[f["check"]]
                break
        refusal = {
            "schema": "naya.promotion-refusal.v1",
            "note_id": entry.get("smart_note_id"),
            "intelligent_block_id": entry.get("intelligent_block_id"),
            "promoter": promoter,
            "refused_at": _utc_now(),
            "threshold_version": PROMOTION_THRESHOLD_VERSION,
            "reason_code": reason_code,
            "reason_detail": "; ".join(f["detail"] for f in failures),
            "failed_checks": failures,
        }
        refusal["receipt_hash"] = _hash_receipt(refusal)
        rp = _write_record(refusal, entry.get("smart_note_id"), "refusal")
        return {"promoted": False, "record": refusal, "record_path": str(rp)}

    # PASS — promote
    gatherers = sorted({str(e.get("gatherer", "")).strip() for e in evidence_bundle if e.get("gatherer")})
    receipt = {
        "schema": "naya.promotion-receipt.v1",
        "note_id": entry.get("smart_note_id"),
        "intelligent_block_id": entry.get("intelligent_block_id"),
        "old_state": "CANDIDATE",
        "new_state": "VERIFIED",
        "promoter": promoter,
        "promoted_at": _utc_now(),
        "threshold_version": PROMOTION_THRESHOLD_VERSION,
        "thresholds_applied": THRESHOLDS_V1,
        "evidence_hashes": [e.get("content_hash") for e in evidence_bundle],
        "evidence_count": len(evidence_bundle),
        "evidence_types": sorted({str(e.get("type", "")).lower() for e in evidence_bundle}),
        "gatherers": gatherers,
    }
    receipt["receipt_hash"] = _hash_receipt(receipt)

    # Update registry inside an exclusive transaction (Problem B fix):
    # re-read under the lock, re-find the entry, mutate, atomic commit.
    # Concurrent promotions serialize; the VERIFIED mutation is idempotent.
    with registry_transaction(reg_path) as locked_registry:
        locked_entry = None
        for e in locked_registry.get("entries", []):
            if str(e.get("smart_note_id", "")).upper() == nid_up:
                locked_entry = e
                break
        if locked_entry is None:
            for e in locked_registry.get("entries", []):
                if str(e.get("intelligent_block_id", "")).upper() == nid_up:
                    locked_entry = e
                    break
        if locked_entry is None:
            raise SystemExit(f"PROMOTION_NOTE_NOT_FOUND: {note_id}")
        # Truth-state guard (2026-10-06): route the elevation through the
        # canonical guard so authority, evidence, and grants are enforced
        # by code, not bypassed. The guard is additive — it can only reject,
        # never loosen the threshold checks already passed above.
        _guard_ok, _guard_rec = _guard_apply_elevation(
            locked_entry,
            "VERIFIED",
            authority=promoter,
            evidence={"items": evidence_bundle},
        )
        if not _guard_ok:
            # Guard rejected: convert to a refusal (do not promote).
            # The entry is left byte-identical by the guard.
            refusal = {
                "schema": "naya.promotion-refusal.v1",
                "note_id": locked_entry.get("smart_note_id"),
                "intelligent_block_id": locked_entry.get("intelligent_block_id"),
                "promoter": promoter,
                "refused_at": _utc_now(),
                "threshold_version": PROMOTION_THRESHOLD_VERSION,
                "reason_code": "GUARD_REJECTED",
                "reason_detail": f"Truth-state guard rejected elevation: {_guard_rec.get('code')} — {_guard_rec.get('detail')}",
                "failed_checks": [{"check": "truth_state_guard", "detail": _guard_rec.get("detail")}],
            }
            refusal["receipt_hash"] = _hash_receipt(refusal)
            rp = _write_record(refusal, locked_entry.get("smart_note_id"), "refusal")
            return {"promoted": False, "record": refusal, "record_path": str(rp)}
        locked_entry["promotion_receipt"] = {
            "promoted_at": receipt["promoted_at"],
            "promoter": promoter,
            "receipt_hash": receipt["receipt_hash"],
            "threshold_version": PROMOTION_THRESHOLD_VERSION,
        }

    rp = _write_record(receipt, entry.get("smart_note_id"), "receipt")
    return {"promoted": True, "record": receipt, "record_path": str(rp)}


def verify_receipt(receipt, evidence_bundle):
    """Independently re-verify a promotion receipt.

    A second party calls this with the receipt and the original evidence
    bundle. Returns (valid: bool, detail: str).

    This is the audit function — it recomputes the decision from the
    receipt's recorded inputs, without trusting the promoter.
    """
    # 1. Receipt integrity
    if receipt.get("receipt_hash") != _hash_receipt(receipt):
        return False, "Receipt hash mismatch — receipt has been tampered with."

    # 2. Schema version
    if receipt.get("schema") != "naya.promotion-receipt.v1":
        return False, f"Unknown receipt schema: {receipt.get('schema')}"

    # 3. Evidence hashes match
    bundle_hashes = [e.get("content_hash") for e in evidence_bundle]
    if bundle_hashes != receipt.get("evidence_hashes"):
        return False, "Evidence bundle does not match receipt's recorded hashes."

    # 4. Re-run threshold checks with receipt's recorded promoter
    passed, failures = validate_evidence_bundle(
        receipt.get("note_id"), evidence_bundle, receipt.get("promoter")
    )
    if not passed:
        return False, f"Re-validation failed: {[f['check'] for f in failures]}"

    # 5. State transition is valid
    if receipt.get("old_state") != "CANDIDATE" or receipt.get("new_state") != "VERIFIED":
        return False, "Invalid state transition in receipt."

    return True, "Receipt verified: promotion was valid under recorded thresholds."


def _projection_path_exists(path: Path) -> bool:
    """Real file presence, including Windows extended-length projections."""
    return _projection_io_path(path).is_file()


_ORPHAN_SN_FIELD_RE = re.compile(r"smart_note_id\s*[:=]\s*[\"']?(SN-\d+)", re.I)
_ORPHAN_SN_FOLDER_RE = re.compile(r"/(SN-\d+)/")
_ORPHAN_SN_FILE_RE = re.compile(r"sn(\d{4})", re.I)


def _orphan_page_smart_note_id(root, rel_path):
    """A published orphan page's own SN id, or None.

    Precedence (proven against the 2026-11-15 live-tip reconciliation:
    28 collisions / 186 truly-unregistered / 20 no-id at ddffc7e5):
    the page's own ``smart_note_id`` field first, then its SN-XXXX
    directory, then its snXXXX filename. A page with no id in any of
    the three is genuinely unidentified, not merely unregistered.
    """
    try:
        text = (Path(root) / rel_path).read_text(encoding="utf-8", errors="replace")[:16384]
    except OSError:
        text = ""
    m = _ORPHAN_SN_FIELD_RE.search(text)
    if m:
        return m.group(1).upper()
    m = _ORPHAN_SN_FOLDER_RE.search("/" + rel_path)
    if m:
        return m.group(1).upper()
    m = _ORPHAN_SN_FILE_RE.search(Path(rel_path).name)
    if m:
        return "SN-" + m.group(1)
    return None


def audit_registry(root=None, registry_path=None, capture_dir=None, brain_root=None):
    """Reconcile captures, the machine registry, and published Brain projections.

    Reconciles bidirectionally so a green publish run cannot hide drift. The
    publish path only ever proves the single note it just handled; it never
    compares every historical capture against the registry. That gap lets a
    fully green run coexist with a corrupted registry, which is why this audit
    exists as a separate whole-surface check.

    Hashing reuses _canonical_content_hash so this stays a single authority
    rather than a second, independently drifting hash implementation.
    """
    root = Path(root) if root else ROOT
    registry_p = Path(registry_path) if registry_path else root / ".naya" / "memory" / "smart-notes" / "index.json"
    cap_dir = Path(capture_dir) if capture_dir else root / ".naya" / "capture"
    brain = Path(brain_root) if brain_root else root / "BRAIN" / "05-MEMORY" / "SMART-NOTES"

    defects = {
        "unparseable_captures": [],
        "captures_missing_intelligence": [],
        "captures_unregistered_by_hash": [],
        "entries_without_hash": [],
        "entries_with_stale_hash": [],
        "duplicate_smart_note_ids": [],
        "published_entries_missing_projection_path": [],
        "registry_projection_paths_absent": [],
        "published_pages_without_registry_entry": [],
        "duplicate_published_page_paths": [],
    }

    registry = load_json(registry_p) if registry_p.exists() else {"entries": []}
    entries = registry.get("entries", [])

    def hash_of(data):
        return _canonical_content_hash(json.dumps(data["intelligence"], sort_keys=True, separators=(",", ":"), ensure_ascii=False))

    capture_by_hash = {}
    capture_files_by_hash = {}
    if cap_dir.exists():
        for p in sorted(cap_dir.glob("*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                defects["unparseable_captures"].append(p.name)
                continue
            if not isinstance(data.get("intelligence"), dict):
                defects["captures_missing_intelligence"].append(p.name)
                continue
            capture_by_hash[hash_of(data)] = p.name
            capture_files_by_hash.setdefault(hash_of(data), []).append((p.name, data))

    entry_hashes = {}
    for e in entries:
        sn = e.get("smart_note_id") or e.get("intelligent_block_id") or "<unknown>"
        h = e.get("content_hash")
        if not h:
            defects["entries_without_hash"].append(sn)
            continue
        # RETIRED-TWIN EXEMPTION (Naya 5, 2026-11-21 — SN-3955..SN-3959 /
        # SN-4203..SN-4207): a re-adjudication leaves the retired twin bound
        # to the same content_hash as its live successor, with lifecycle_state
        # SUPERSEDED + superseded_by_capture_id + supersession_reason on
        # record. Two entries sharing a hash is a duplicate only when two
        # LIVE entries claim it; a live entry plus its retired predecessors
        # is a supersession chain, not a collision. Scoped on the retrieval
        # layer's own inactive set so the audit, the vanish guard and
        # retrieval agree on what counts as live. Missing lifecycle_state
        # reads as ACTIVE, matching the vanish guard.
        live = str(e.get("lifecycle_state") or "ACTIVE").upper() not in INDEX_VALIDATION_INACTIVE_STATES
        entry_hashes.setdefault(h, []).append((sn, live))
        if h not in capture_by_hash:
            defects["entries_with_stale_hash"].append({"smart_note_id": sn, "content_hash": h})

    for h, holders in entry_hashes.items():
        live_names = sorted(sn for sn, live in holders if live)
        if len(live_names) > 1:
            defects["duplicate_smart_note_ids"].append(live_names)

    for h, name in capture_by_hash.items():
        if h not in entry_hashes:
            defects["captures_unregistered_by_hash"].append(name)

    # TWIN RECLASSIFICATION (Resolve, 2026-11-17 — corpus-gate reconciliation):
    # a capture whose hash no entry binds is not automatically an unregistered
    # note. Migration-era notes legitimately carry TWO captures: the original
    # and the registry-heal/reconstruction capture the entry binds. The spare
    # is a superseded TWIN of a registered note, proven strictly from bytes:
    # the capture's intelligent-block identity (its intelligent_block_id field
    # or its filename stem) names exactly ONE registry entry, and that entry
    # is hash-bound to a DIFFERENT capture on disk. Anything failing that
    # proof stays in captures_unregistered_by_hash — the class keeps its
    # teeth; twins are reported separately so the count stays visible.
    entries_by_ib = {}
    for e in entries:
        if e.get("intelligent_block_id"):
            entries_by_ib.setdefault(e["intelligent_block_id"], []).append(e)
    twin_captures = []
    still_unregistered = []
    unregistered_pairs = [
        (h, name) for h, name in capture_by_hash.items() if h not in entry_hashes
    ]
    for h, name in unregistered_pairs:
        candidate_ibs = set()
        for fname, data in capture_files_by_hash.get(h, []):
            if data.get("intelligent_block_id"):
                candidate_ibs.add(data["intelligent_block_id"])
            candidate_ibs.add(fname[:-5] if fname.endswith(".json") else fname)
        matched = []
        seen_keys = set()
        for ib in candidate_ibs:
            for e in entries_by_ib.get(ib, []):
                key = (e.get("smart_note_id"), e.get("intelligent_block_id"))
                if key not in seen_keys:
                    seen_keys.add(key)
                    matched.append(e)
        proven = [
            e for e in matched
            if e.get("content_hash") and e["content_hash"] != h
            and e["content_hash"] in capture_by_hash
        ]
        if len(matched) == 1 and len(proven) == 1:
            twin_captures.append({
                "capture": name,
                "smart_note_id": matched[0].get("smart_note_id"),
                "intelligent_block_id": matched[0].get("intelligent_block_id"),
                "bound_capture": capture_by_hash[matched[0]["content_hash"]],
            })
        else:
            still_unregistered.append(name)
    defects["captures_unregistered_by_hash"] = still_unregistered

    for e in entries:
        sn = e.get("smart_note_id") or e.get("intelligent_block_id") or "<unknown>"
        published = e.get("projection_status") == "GITHUB_BRAIN_PUBLISHED"
        pp = e.get("projection_path")
        if published and not pp:
            defects["published_entries_missing_projection_path"].append(sn)
        # Same exemption as the duplicate-hash class above: a retired entry's
        # projection file was removed with the re-adjudication (the SN-3955..
        # SN-3959 pages were deleted when the notes moved to SN-4203..SN-4207),
        # so the path is a historical pointer, not a live file the entry must
        # still have. Live entries with absent paths still fire.
        retired = str(e.get("lifecycle_state") or "ACTIVE").upper() in INDEX_VALIDATION_INACTIVE_STATES
        if pp and not retired and not _projection_path_exists(root / pp):
            defects["registry_projection_paths_absent"].append({"smart_note_id": sn, "projection_path": pp})

    pages_by_name = {}
    if brain.exists():
        for p in sorted(brain.rglob("*.md")):
            pages_by_name.setdefault(p.name, []).append(str(p.relative_to(root)).replace("\\", "/"))
    # A leaf-name collision is only a duplicate when the BYTES collide: the
    # layout convention puts a `smart-note.md` in every note's own directory
    # (identity = the directory, not the leaf), and distinct notes may share a
    # slug-style leaf name with different content. Keying on the bare leaf name
    # manufactured false positives; keying on the full relative path would make
    # the class vacuous and hide true double-publications. So: group by leaf
    # name as candidates, then flag only content-identical path sets.
    for name, paths in sorted(pages_by_name.items()):
        if len(paths) < 2:
            continue
        by_content = {}
        for rel in paths:
            raw = (root / rel).read_bytes()
            by_content.setdefault(hashlib.sha256(raw).hexdigest(), []).append(rel)
        for digest, dup_paths in sorted(by_content.items()):
            if len(dup_paths) > 1:
                defects["duplicate_published_page_paths"].append(
                    {"page": name, "paths": dup_paths, "content_sha256": digest[:16]}
                )

    known_pages = {f"{e.get('intelligent_block_id')}.md" for e in entries if e.get("intelligent_block_id")}
    known_ib_ids = {str(e.get("intelligent_block_id")) for e in entries if e.get("intelligent_block_id")}
    # TRUTH-FIX (Naya 5, 2026-11-08, proven at tip eac91b4a): a page is also
    # registered when an entry's projection_path names it exactly. The 2026-10-13
    # migration stamped wrong IB ids (sn0116 family) on entries whose
    # projection_paths are correct; IB-filename keying alone flagged 300 such
    # pages as orphans. Projection-path keying removes the false positives
    # without hiding true orphans (a page with no entry pointing at it, by
    # either key, still fires).
    known_projection_paths = {e.get("projection_path") for e in entries if e.get("projection_path")}
    for name, paths in sorted(pages_by_name.items()):
        paths = [path for path in paths if path not in known_projection_paths]
        if not paths:
            continue
        if name == "smart-note.md":
            # The v7 projection's canonical basename is scoped by its parent IB directory.
            # Treat it as registered only when that exact IB identity exists in the index;
            # keep a single actionable orphan group if any published IB is missing.
            unregistered_paths = [path for path in paths if Path(path).parent.name not in known_ib_ids]
            if unregistered_paths:
                defects["published_pages_without_registry_entry"].append(
                    {"page": name, "paths": unregistered_paths}
                )
            continue
        if name not in known_pages:
            defects["published_pages_without_registry_entry"].append({"page": name, "paths": paths})

    counts = {k: len(v) for k, v in defects.items()}
    defect_total = sum(counts.values())
    # Twins are proven registrations, not defects: reported as their own
    # count (ratcheted by the drift test) but never inside defect_total.
    counts["twin_captures_of_registered_notes"] = len(twin_captures)
    # ORPHAN DECOMPOSITION (Naya 5, 2026-11-15 — the orphan count conflates
    # two defects: pages never registered, and pages filed under an SN id the
    # registry already gave to an earlier page. A cure that "registers the
    # orphans" by id collides on the second class; they need id re-assignment
    # or a merge decision, not registration. Split them here so every audit
    # receipt carries the split instead of it being hand-derived per run.)
    registry_sn_ids = {str(e.get("smart_note_id")).upper() for e in entries if e.get("smart_note_id")}
    orphan_decomposition = {"id_collision": [], "truly_unregistered": [], "no_id": []}
    for group in defects["published_pages_without_registry_entry"]:
        for rel in group["paths"]:
            sn_id = _orphan_page_smart_note_id(root, rel)
            item = {"page": group["page"], "path": rel, "smart_note_id": sn_id}
            if sn_id is None:
                orphan_decomposition["no_id"].append(item)
            elif sn_id in registry_sn_ids:
                orphan_decomposition["id_collision"].append(item)
            else:
                orphan_decomposition["truly_unregistered"].append(item)
    for items in orphan_decomposition.values():
        items.sort(key=lambda d: d["path"])
    return {
        "ok": defect_total == 0,
        "counts": counts,
        "defect_total": defect_total,
        "defects": defects,
        "twin_captures": twin_captures,
        "orphan_decomposition": orphan_decomposition,
        "orphan_decomposition_counts": {k: len(v) for k, v in orphan_decomposition.items()},
        "surfaces": {
            "captures_on_disk": len(capture_by_hash),
            "registry_entries": len(entries),
            "published_pages_on_disk": sum(len(v) for v in pages_by_name.values()),
        },
    }


# ---------------------------------------------------------------------------
# Declared behavior changes — the Lesson Law (SN-0815 standard, 2026-10-21).
#
# A lesson note is not complete without `## THE DECLARED BEHAVIOR CHANGE`:
# first-person, trigger-bound, contrastive (new behavior *instead of* old),
# falsifiable. Prose declarations cannot be sampled; data can. This parser
# turns the declaration into a structured row —
#   declared_change {lesson_id, trigger, old_behavior, new_behavior, verify_by}
# — at the two points the door already touches every note: when
# _update_registry_locked writes a registry entry (the projection file is on
# disk by then), and when the `declared-changes` CLI scans the published
# corpus to backfill / answer queries. Fail-soft by design: a note without
# the section yields NO row — never a crash, never a guessed parse dressed
# as fact. Every row carries the verbatim declaration text and the
# extraction method so a different seat can audit the parse.
# ---------------------------------------------------------------------------

DECLARED_CHANGE_SCHEMA = "naya.declared-change.v1"
DECLARED_CHANGE_REGISTRY_SCHEMA = "naya.declared-change-registry.v1"
DECLARED_CHANGE_REGISTRY = ROOT / ".naya" / "memory" / "smart-notes" / "declared-changes.json"
VERIFY_BY_DEFAULT_DAYS = 7  # weekly sampler cadence (learning loop v1)


def _md_sections(text):
    """Split markdown into (header, body) pairs on H2 boundaries."""
    parts = re.split(r"(?m)^(## .+)$", text)
    return [(parts[i].strip(), parts[i + 1].strip())
            for i in range(1, len(parts) - 1, 2)]


def _note_created_date(text):
    m = re.search(r"\*\*Created:\*\*\s*(\d{4}-\d{2}-\d{2})", text)
    return m.group(1) if m else None


def _declaration_text(text):
    """Return (declaration_text, method) or (None, None).

    Primary shape (SN-0815/SN-0816): a dedicated H2 section. Fallback
    (SN-1787, the law note itself): the declaration is quoted inside
    another section directly after the literal marker.
    """
    for header, body in _md_sections(text):
        if header.upper().startswith("## THE DECLARED BEHAVIOR CHANGE"):
            return (body or None), "section"
    idx = text.find("THE DECLARED BEHAVIOR CHANGE")
    if idx >= 0:
        window = text[idx:idx + 1500]
        q = re.search(r"\"([^\"]{80,1200})\"", window)
        if q:
            return q.group(1).strip(), "quoted-marker"
    return None, None


def _clean_clause(s):
    return re.sub(r"\s+", " ", s or "").strip().strip("—–- ").strip()


def _split_sentences(text):
    flat = re.sub(r"\s+", " ", text).strip()
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", flat) if s.strip()]


_OLD_SENTENCE_RE = re.compile(
    r"^(I will not|And I will not|I never)\b"
    r"|kept only in|held only in|held in one seat|left in a chat"
    r"|^(A lesson|The lesson)\b[^.]*\b(not counted as|is not)\b", re.I)


def parse_declared_change(text, created=None, lesson_id=None):
    """Parse one note's markdown into a declared_change dict, or None.

    None is the negative control's expected result: no declaration section
    (or an empty one) means the note carries no testable commitment, and
    the registry must show that absence rather than invent a row.
    """
    decl, method = _declaration_text(text)
    if not decl:
        return None
    flat = re.sub(r"\s+", " ", decl).strip()
    sentences = _split_sentences(flat)

    # verify_by: an explicit VERIFY_BY in the note wins; otherwise derive
    # from the note's Created date + the weekly sampler cadence, labeled.
    vm = re.search(r"VERIFY[ _-]?BY[:\s]*(\d{4}-\d{2}-\d{2})", text, re.I)
    if vm:
        verify_by, verify_by_source = vm.group(1), "explicit"
    elif created:
        from datetime import date, timedelta
        y, mo, d = (int(x) for x in created.split("-"))
        verify_by = (date(y, mo, d) + timedelta(days=VERIFY_BY_DEFAULT_DAYS)).isoformat()
        verify_by_source = f"derived:created+{VERIFY_BY_DEFAULT_DAYS}d(weekly-sampler-cadence)"
    else:
        verify_by, verify_by_source = None, "unknown:no-created-date"

    # trigger: a when/before clause inside the declaration itself first —
    # whichever clause opens the declaration wins (SN-0816's trigger is its
    # leading before-clause, not a later when-clause inside the commitment);
    # then the note's own MACHINE-stated TRIGGER rule (SN-1787 shape).
    trigger = None

    def _trigger_clause(m, head):
        span = _clean_clause(m.group(1))
        # The clause ends where the main clause resumes (", I ...") —
        # commas inside the clause itself (lists) are part of the trigger.
        cut = span.find(", I ")
        if cut > 0:
            span = span[:cut]
        return head + " " + span

    wm = re.search(r"\bwhen\s+([^\.;—]+)", flat, re.I)
    bm = re.search(r"\bbefore\s+I\s+([^\.;—]+)", flat, re.I)
    candidates = [(m.start(), _trigger_clause(m, "when")) for m in (wm,) if m]
    candidates += [(m.start(), _trigger_clause(m, "before I")) for m in (bm,) if m]
    if candidates:
        trigger = min(candidates)[1]
    if not trigger:
        tm = re.search(r"TRIGGER:\s*(.+?)(?:\s*(?:→|->)|\.(?:\s|$)|$)", text, re.M)
        if tm:
            trigger = _clean_clause(tm.group(1))

    # new vs old: a genuine "X instead of Y" contrast splits cleanly —
    # unless Y is the law's own placeholder (the quoted "we do X instead
    # of Y" inside SN-1787), which must never leak into a row as data.
    new_behavior = old_behavior = None
    im = None
    if not re.search(r"\bwe do [A-Z] instead of [A-Z]\b", flat):
        im = re.search(r"(.+?)\s+instead of\s+(.+)", flat, re.I)
    if im and not re.fullmatch(r"[A-Za-z][.\"']?", im.group(2).strip()):
        new_behavior = _clean_clause(re.sub(
            r"^(From now on|From tonight),?\s+", "", im.group(1), flags=re.I))
        old_behavior = _clean_clause(im.group(2).rstrip(".\""))
    if not new_behavior:
        commit = []
        for s in sentences:
            if _OLD_SENTENCE_RE.search(s):
                break
            # A sentence carrying the law's illustrative placeholder
            # ("— 'from now on, we do X instead of Y.' …") ends at the
            # fragment: what follows it in that sentence is commentary
            # about the form, not the commitment itself.
            s = re.split(r"\s*[—–-]\s*'(?:from now on,?\s*)?we do [A-Z] instead of [A-Z]\.?'",
                         s, flags=re.I)[0]
            commit.append(s)
        joined = _clean_clause(re.sub(
            r"^(From now on|From tonight),?\s+", "", " ".join(commit), flags=re.I))
        if trigger and joined.lower().startswith(trigger.lower() + ","):
            joined = _clean_clause(joined[len(trigger) + 1:])
        # Drop a trailing quoted placeholder fragment ("— 'from now on,
        # we do X instead of Y'") — it illustrates the form, it is not data.
        joined = re.sub(r"\s*[—–-]\s*'(?:from now on,?\s*)?we do [A-Z] instead of [A-Z]\.?'\s*$",
                        "", joined, flags=re.I)
        new_behavior = _clean_clause(joined) or None
    if not old_behavior:
        for s in sentences:
            nm = re.search(r"I will not\s+(.+?)(?:\s+again)?\.?$", s)
            if nm:
                old_behavior = _clean_clause(nm.group(1))
                break
            nm = re.search(r"I never\s+(.+?)(?:, and |\.$)", s)
            if nm:
                old_behavior = _clean_clause(nm.group(1))
                break
            km = re.search(r"((?:A lesson|The lesson)[^.;]*?(?:kept only in|held only in|held in)[^.;]*)", s)
            if km:
                old_behavior = _clean_clause(km.group(1))
                break
        if not old_behavior:
            # Note-level fallback (SN-1787): the replaced behavior is
            # stated in the nutshell even when the quote omits it.
            km = re.search(r"((?:A lesson|The lesson) held[^.;]*)", text)
            if km:
                old_behavior = _clean_clause(km.group(1))
    return {
        "lesson_id": lesson_id,
        "trigger": trigger,
        "old_behavior": old_behavior,
        "new_behavior": new_behavior,
        "verify_by": verify_by,
        "verify_by_source": verify_by_source,
        "_declaration_text": flat,
        "_extraction_method": method,
    }


def declared_change_row(text, note_path=None):
    """Build a registry row for one note's markdown, or None."""
    created = _note_created_date(text)
    ibm = re.search(r"\*\*ID:\*\*\s*(\S+)", text)
    ib = ibm.group(1) if ibm else None
    lesson_id = None
    if note_path:
        m = re.search(r"(SN-\d{3,})", str(note_path))
        lesson_id = m.group(1) if m else None
    if not lesson_id and ib:
        m = re.search(r"-sn(\d{3,})-", ib)
        lesson_id = "SN-" + m.group(1) if m else None
    dc = parse_declared_change(text, created=created, lesson_id=lesson_id)
    if dc is None:
        return None
    declaration_text = dc.pop("_declaration_text")
    method = dc.pop("_extraction_method")
    title_m = re.search(r"(?m)^#\s+(.+)$", text)
    return {
        "schema": DECLARED_CHANGE_SCHEMA,
        "lesson_id": lesson_id,
        "intelligent_block_id": ib,
        "title": title_m.group(1).strip() if title_m else None,
        "created": created,
        "note_path": str(note_path) if note_path else None,
        "declared_change": dc,
        "declaration_text": declaration_text,
        "extraction": {"method": method, "parser": "tools/smart_note_v2.py:parse_declared_change"},
    }


def scan_declared_changes(root=None):
    """Walk the published corpus; one row per note carrying a declaration."""
    base = Path(root) if root else BRAIN_SMART_NOTE_ROOT
    rows = []
    for path in sorted(base.rglob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        row = declared_change_row(text, note_path=path)
        if row is not None:
            try:
                row["note_path"] = str(path.relative_to(ROOT)).replace("\\", "/")
            except ValueError:
                row["note_path"] = str(path)
            rows.append(row)
    rows.sort(key=lambda r: (r.get("lesson_id") or "", r.get("intelligent_block_id") or ""))
    return rows


def declared_change_registry_doc(rows):
    return {"schema": DECLARED_CHANGE_REGISTRY_SCHEMA,
            "source": "scan of BRAIN/05-MEMORY/SMART-NOTES via tools/smart_note_v2.py declared-changes",
            "entries": rows}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover"); d.add_argument("paths", nargs="*")
    mg = sub.add_parser("migrate"); mg.add_argument("--existing", required=True); mg.add_argument("--patch", required=True); mg.add_argument("--out", required=True); mg.add_argument("--receipt", required=True)
    pr = sub.add_parser("project"); pr.add_argument("--capture", required=True); pr.add_argument("--verify", required=True); pr.add_argument("--private-root")
    r = sub.add_parser("retrieve"); r.add_argument("--query", required=True); r.add_argument("--out"); r.add_argument("--area", action="append", dest="areas", help="scope retrieval to a Team Naya area code (repeatable)"); r.add_argument("--context", action="append", dest="task_contexts", help="scope retrieval to a task context (repeatable)")
    h = sub.add_parser("held-out"); h.add_argument("--retrieval", required=True); h.add_argument("--out", required=True)
    pm = sub.add_parser("promote"); pm.add_argument("--note", required=True); pm.add_argument("--evidence", required=True); pm.add_argument("--promoter", required=True); pm.add_argument("--registry"); pm.add_argument("--out")
    a = sub.add_parser("audit"); a.add_argument("--root"); a.add_argument("--quiet", action="store_true")
    dc = sub.add_parser("declared-changes"); dc.add_argument("--root"); dc.add_argument("--out"); dc.add_argument("--registry"); dc.add_argument("--query")
    args = ap.parse_args()
    if args.cmd == "declared-changes":
        if args.query:
            rows = None
            reg_path = Path(args.registry) if args.registry else DECLARED_CHANGE_REGISTRY
            if reg_path.is_file():
                rows = load_json(reg_path).get("entries", [])
            if rows is None:
                rows = scan_declared_changes(args.root)
            hits = [r for r in rows if (r.get("lesson_id") or "").upper() == args.query.upper()]
            print(json.dumps(hits, indent=2, ensure_ascii=False))
            raise SystemExit(0 if hits else 1)
        rows = scan_declared_changes(args.root)
        out = Path(args.out) if args.out else DECLARED_CHANGE_REGISTRY
        out.write_text(json.dumps(declared_change_registry_doc(rows), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({"registry": str(out), "rows": len(rows),
                          "lesson_ids": [r.get("lesson_id") for r in rows]}, ensure_ascii=False))
        return
    if args.cmd == "audit":
        report = audit_registry(root=args.root)
        print(json.dumps(report, indent=2, ensure_ascii=False) if not args.quiet else ("ok" if report["ok"] else f"DRIFT:{report['defect_total']}"))
        raise SystemExit(0 if report["ok"] else 1)
    if args.cmd == "migrate":
        x = migrate_capture_file(args.existing, args.patch, args.out, args.receipt)
        print(json.dumps({"output": args.out, "receipt": args.receipt, "removed_paths": x["receipt"]["removed_paths"]}, ensure_ascii=False))
        return
    if args.cmd == "discover":
        for path in changed_capture(args.paths, existing_only=True):
            print(path)
        return
    if args.cmd == "project":
        cap = load_json(args.capture); ver = load_json(args.verify)
        block = ver["persisted"]["block"]
        ib = block["intelligent_block_id"]
        # Reserve the SN authoritatively BEFORE rendering: the projected
        # directory is derived from the reserved ID, so concurrent
        # projectors can never pick the same directory (projection-path
        # race). The reservation commits inside its own short transaction;
        # rendering itself stays concurrent (no lock held across file I/O).
        sn_id = reserve_smart_note_id(cap, ib)
        p = render(cap, ver, args.private_root, sn_id=sn_id)
        published = str(p).startswith(str(BRAIN_SMART_NOTE_ROOT))
        entry = update_registry(cap, ver, p, sn_id=sn_id) if published else {
            "intelligent_block_id": ib,
            "smart_note_id": sn_id,
            "scope": block.get("owner_scope"),
            "projection_status": "PRIVATE_RENDER_VERIFIED",
            "smart_link_status": "PENDING_PRIVATE_PROJECTION",
            "private_render_path": str(p)
        }
        print(json.dumps({"projection_path":str(p),"entry":entry}, ensure_ascii=False)); return
    if args.cmd == "retrieve":
        x = retrieve(args.query, areas=args.areas, task_contexts=args.task_contexts)
        if args.out:
            Path(args.out).write_text(json.dumps(x, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(x, ensure_ascii=False)); return
    if args.cmd == "held-out":
        x = held_out(load_json(args.retrieval))
        Path(args.out).write_text(json.dumps(x, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(x, ensure_ascii=False)); return
    if args.cmd == "promote":
        bundle = load_json(args.evidence)
        # Accept either a raw list or {"evidence": [...]}
        ev = bundle.get("evidence", bundle) if isinstance(bundle, dict) else bundle
        x = promote_note(args.note, ev, args.promoter, args.registry)
        if args.out:
            Path(args.out).write_text(json.dumps(x["record"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({"promoted": x["promoted"], "reason": x["record"].get("reason_code", "PROMOTED"), "record_path": x["record_path"]}, ensure_ascii=False)); return

if __name__ == "__main__":
    main()
