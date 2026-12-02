#!/usr/bin/env python3
"""Scoped page-hash restamp for the smart-note retrieval index (2026-12-02).

The gap it closes: tools/backfill_b51_index_hashes.py is full-corpus-only —
its diff census refuses any apply that does not change EVERY entry. A
direct-push page edit (tail-clean rewrite, door write) that touches one page
therefore has no durable repair path: the next cold retrieve raises
INDEX_CORRUPT:PAGE_HASH_MISMATCH until someone hand-edits the index or
re-runs the whole-corpus backfill. PR #3540 was exactly that hand-edit
(4 stale page hashes, SN-4866/4908/4910/4911).

This tool restamps ONLY the entries it is told to — by smart-note id
(--ids) or by the pages a commit range touched (--since) — re-anchors
corpus_manifest_hash in the same apply (writer contract), and proves the
write before it lands. It reuses the single hashing authority in
tools/smart_note_v2.py: one derivation, never two cross-checks.

Scope discipline (what this tool does NOT do): it does NOT run the
full-corpus validator, because a scoped repair cannot heal drift outside
its target set and must not refuse on it. Its pre-write proof is scoped:
every targeted entry's new hash matches disk, the manifest recomputes over
the full entry list, and no non-target entry's bytes changed. Full-corpus
validation stays the cold probe's job — after this restamp the probe is
what proves the corpus clean.

Refusals are loud (RESTAMP_REFUSED:<code>) and always precede the write.
Exit codes: 0 = applied / no-op / check all-current; 2 = --check found
stale entries (a detection signal, not an error); 1 = refusal.

Id addressing: smart-note ids are NOT unique in the live index (24
duplicated ids at the 2026-12-02 tip — mostly a live entry plus a
RETIRED/SUPERSEDED twin, but SN-1904/SN-2648/SN-2650 carry TWO live
entries each; the validator checks IB/path uniqueness, not id
uniqueness, so it passes them). An id with exactly one live entry
targets it; an id with several live entries refuses as ambiguous
(DUPLICATE_ID); an id with no live entry refuses ENTRY_INACTIVE. Scope
proofs are position-keyed, never id-keyed, for the same reason.

Usage:
  python3 tools/restamp_scoped.py --ids SN-4866 SN-4908
  python3 tools/restamp_scoped.py --since <old-tip-sha>
  python3 tools/restamp_scoped.py --ids SN-4866 --check
  python3 tools/restamp_scoped.py --since <sha> --allow-unregistered
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "tools"))

import smart_note_v2 as m  # noqa: E402


def _canonical(entry) -> str:
    return json.dumps(entry, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def _manifest(entries) -> str:
    """Independent manifest derivation for the scoped proof (not the
    writer's function: the proof must not grade its own homework)."""
    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _resolve_ids(entries, ids):
    """Map requested smart-note ids to entries.

    The live index legitimately carries duplicated ids across lifecycle
    states (a live entry plus a RETIRED/SUPERSEDED twin — the validator
    skips inactive entries and checks IB/path uniqueness, not id
    uniqueness). So: an id with exactly one live entry targets it; an id
    with several live entries is genuinely ambiguous and refuses
    (DUPLICATE_ID); an id with no live entry resolves to an inactive twin
    so the caller can refuse ENTRY_INACTIVE with the id named. Unknown
    ids refuse — an operator typo must never silently restamp nothing."""
    by_id = {}
    for e in entries:
        by_id.setdefault(e.get("smart_note_id"), []).append(e)
    targets, unknown = [], []
    for sid in ids:
        matches = by_id.get(sid)
        if not matches:
            unknown.append(sid)
            continue
        eligible = [e for e in matches
                    if str(e.get("lifecycle_state", "ACTIVE")).upper()
                    not in m.INDEX_VALIDATION_INACTIVE_STATES]
        if len(eligible) > 1:
            raise SystemExit(
                f"RESTAMP_REFUSED:DUPLICATE_ID:{sid} has "
                f"{len(eligible)} live entries — an id-addressed restamp "
                "is ambiguous")
        targets.append(eligible[0] if eligible else matches[0])
    if unknown:
        raise SystemExit(
            f"RESTAMP_REFUSED:UNKNOWN_ID:no index entry for {', '.join(unknown)}")
    return targets


def _resolve_since(repo_root, since):
    """Pages a commit range touched, mapped to index entries.

    Returns (targets, unregistered_paths). A changed page with no index
    entry is registration drift, not a stale hash — reported, never
    silently skipped; the apply refuses unless --allow-unregistered."""
    proc = subprocess.run(
        ["git", "diff", "--name-only", f"{since}..HEAD"],
        cwd=str(repo_root), capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(
            f"RESTAMP_REFUSED:BAD_RANGE:git diff {since}..HEAD failed: "
            f"{proc.stderr.strip()}")
    return [p for p in proc.stdout.splitlines() if p]


def _scoped_validate(registry, targets, repo_root):
    """Scoped pre-write proof: targeted hashes match disk, the manifest
    recomputes over the full entry list. Raises SystemExit on failure."""
    for e in targets:
        actual = m._page_file_hash(repo_root / e["projection_path"])
        if actual != e.get("page_hash"):
            raise SystemExit(
                "RESTAMP_REFUSED:SCOPED_VALIDATION_FAILED:"
                f"{e.get('smart_note_id')}: restamped hash does not match disk")
    if registry.get("corpus_manifest_hash") != _manifest(registry["entries"]):
        raise SystemExit(
            "RESTAMP_REFUSED:SCOPED_VALIDATION_FAILED:"
            "manifest does not recompute over the entry list")


def apply(index_path, repo_root, ids=None, since=None,
          allow_unregistered=False, check_only=False):
    """Run the scoped restamp against index_path (testable entry point).

    Mutates only the targeted entries in place, re-anchors
    corpus_manifest_hash in the SAME apply when anything changed, proves
    the to-commit registry with the scoped validation BEFORE the write
    lands, writes atomically, then re-proves the landed bytes with a
    post-write tripwire. Any refusal raises SystemExit(RESTAMP_REFUSED:...)
    BEFORE the write lands. Returns the receipt dict (also printed by
    main()).
    """
    try:
        registry = json.loads(Path(index_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"RESTAMP_REFUSED:INDEX_UNREADABLE:{exc}") from None
    entries = registry.get("entries")
    if not isinstance(entries, list):
        raise SystemExit("RESTAMP_REFUSED:INDEX_UNREADABLE:index has no entries list")

    # Resolve the target set: explicit ids, plus pages a range touched.
    targets, unregistered = [], []
    if ids:
        targets.extend(_resolve_ids(entries, ids))
    if since:
        by_path = {e.get("projection_path"): e for e in entries}
        for path in _resolve_since(repo_root, since):
            if path in by_path:
                if by_path[path] not in targets:
                    targets.append(by_path[path])
            elif path.endswith(".md"):
                unregistered.append(path)
        if unregistered and not allow_unregistered:
            raise SystemExit(
                "RESTAMP_REFUSED:UNREGISTERED_PAGE:changed pages with no "
                f"index entry: {', '.join(unregistered)}")
    if not targets and not unregistered:
        # A --since range with no page changes is a clean no-op, not a
        # refusal; explicit --ids that resolve to nothing already refused
        # in _resolve_ids. An empty call (no --ids, no --since) is a
        # usage error, caught by main().
        return {"tool": "restamp-scoped", "targets": [], "restamped": [],
                "unchanged": [], "manifest_changed": False,
                "manifest": registry.get("corpus_manifest_hash"),
                "unregistered_pages": unregistered,
                "scoped_validation": "PASS", "write": "NONE"}

    before = [_canonical(e) for e in entries]
    target_objs = {id(e) for e in targets}
    target_pos = [i for i, e in enumerate(entries) if id(e) in target_objs]
    old_manifest = registry.get("corpus_manifest_hash")

    restamped, unchanged = [], []
    for e in targets:
        sid = e.get("smart_note_id")
        if str(e.get("lifecycle_state", "ACTIVE")).upper() in m.INDEX_VALIDATION_INACTIVE_STATES:
            raise SystemExit(
                f"RESTAMP_REFUSED:ENTRY_INACTIVE:{sid} is "
                f"{e.get('lifecycle_state')} — inactive entries never enter "
                "a candidate pool, so there is nothing to restamp")
        pp = e.get("projection_path")
        if not isinstance(pp, str) or not pp:
            raise SystemExit(
                f"RESTAMP_REFUSED:ENTRY_UNVALIDATABLE:{sid} has no "
                "projection_path, so no page can be bound")
        page = Path(repo_root) / pp
        if not page.is_file():
            raise SystemExit(
                f"RESTAMP_REFUSED:PROJECTION_ABSENT:{sid}: {pp}")
        new_hash = m._page_file_hash(page)
        old_hash = e.get("page_hash")
        if new_hash == old_hash:
            unchanged.append(sid)
        else:
            e["page_hash"] = new_hash
            restamped.append({"smart_note_id": sid, "old": old_hash,
                              "new": new_hash, "path": pp})

    if check_only:
        return {"tool": "restamp-scoped", "check_only": True,
                "targets": [e.get("smart_note_id") for e in targets],
                "stale": [r["smart_note_id"] for r in restamped],
                "current": unchanged,
                "unregistered_pages": unregistered,
                "scoped_validation": "NOT_RUN"}

    # Scope proof: no non-target entry's bytes changed. Position-keyed,
    # not id-keyed — the live index carries duplicated ids across
    # lifecycle states, and an id-keyed proof would compare a twin
    # against the wrong entry.
    for e, b in zip(entries, before):
        if id(e) not in target_objs:
            if _canonical(e) != b:
                raise SystemExit(
                    "RESTAMP_REFUSED:SCOPE_BREACH:a non-target entry changed")

    manifest_changed = False
    if restamped:
        registry["corpus_manifest_hash"] = m._corpus_manifest_hash(entries)
        manifest_changed = (
            registry["corpus_manifest_hash"] != old_manifest)

    _scoped_validate(registry, targets, repo_root)
    if restamped:
        m._atomic_write_json(index_path, registry)
        # Post-write tripwire on the same disk bytes. Targets re-selected
        # by position — ids are not unique in the live index.
        reloaded = json.loads(Path(index_path).read_text(encoding="utf-8"))
        reloaded_targets = [reloaded["entries"][i] for i in target_pos]
        _scoped_validate(reloaded, reloaded_targets, repo_root)

    return {"tool": "restamp-scoped",
            "targets": [e.get("smart_note_id") for e in targets],
            "restamped": restamped, "unchanged": unchanged,
            "manifest_changed": manifest_changed,
            "manifest_before": old_manifest,
            "manifest": registry.get("corpus_manifest_hash"),
            "tree_pin": m._corpus_tree_pin(entries, repo_root),
            "unregistered_pages": unregistered,
            "scoped_validation": "PASS",
            "write": "ATOMIC" if restamped else "NONE"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Scoped page-hash restamp for the smart-note index.")
    parser.add_argument("--ids", nargs="+", default=None,
                        help="smart-note ids to restamp (e.g. SN-4866)")
    parser.add_argument("--since", default=None,
                        help="restamp entries whose pages changed in "
                             "<since>..HEAD (commit SHA)")
    parser.add_argument("--index", default=None,
                        help="index path (default: repo .naya index)")
    parser.add_argument("--root", default=None,
                        help="repo root (default: this tool's repo)")
    parser.add_argument("--check", action="store_true",
                        help="report stale/current per target, write nothing")
    parser.add_argument("--allow-unregistered", action="store_true",
                        help="proceed when the range touched pages with no "
                             "index entry (they are listed in the receipt)")
    args = parser.parse_args(argv)
    if not args.ids and not args.since:
        parser.error("nothing to restamp: pass --ids and/or --since")
    repo_root = Path(args.root) if args.root else REPO_ROOT
    index_path = (Path(args.index) if args.index else
                  repo_root / ".naya" / "memory" / "smart-notes" / "index.json")
    try:
        receipt = apply(index_path, repo_root, ids=args.ids,
                        since=args.since,
                        allow_unregistered=args.allow_unregistered,
                        check_only=args.check)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(receipt, indent=2))
    if args.check and receipt.get("stale"):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
