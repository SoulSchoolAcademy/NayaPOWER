#!/usr/bin/env python3
"""Scoped restamp for the smart-note projection index (2026-12-02).

The hole it closes: a page edit that rewrites a projected note changes the
page bytes without restamping the index entry's page_hash, so the next
cold-retrieve probe fails INDEX_CORRUPT:PAGE_HASH_MISMATCH and cold
retrieve goes DOWN at the tip until someone hand-restamps the index by
hand (cure PR #3540, Dec 2026: 4 page hashes + manifest, hand-edited
after the SN-4866/SN-4908/SN-4910/SN-4911 tail-clean rewrites).

Neither existing tool does this job:
  * tools/backfill_b51_index_hashes.py is a FULL-corpus one-time backfill:
    its diff census requires EVERY entry's bytes to have changed, so a
    4-page fix is refused as a shortfall.
  * tools/check_door_obligation.py --fix restamps only inside the door
    cure path, for door writes.

This tool restamps ONLY the entries whose projection pages are in scope,
re-anchors corpus_manifest_hash in the same apply (writer contract), and
proves the index against the validator BEFORE the write lands and again
on the landed bytes. Any refusal happens before any write. A restamp
that would leave any OTHER entry stale is refused: the pre-write
validation covers the whole corpus, so the tool can never bless a
still-corrupt index.

Scope (exactly one required):
  --since REF      pages changed in `git diff --name-only REF` (worktree
                   vs REF: committed-since-REF plus uncommitted edits)
  --pages PATH...  explicit repo-relative projection paths
  --note-ids SN-...  explicit smart_note_ids (an id with several live
                   entries refuses as DUPLICATE_ID — ids are not unique;
                   an id with one live entry plus inactive twins resolves
                   to the live one)

--check: dry run — print the receipt, write nothing.

Exit 0 = restamped (or nothing stale) + validator PASS.
Exit 1 = RESTAMP_REFUSED:<reason> — no write landed.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "tools"))

import smart_note_v2 as m  # noqa: E402


def _changed_paths_since(repo_root: Path, ref: str) -> list[str]:
    """Repo-relative paths changed between REF and the working tree."""
    r = subprocess.run(
        ["git", "-C", str(repo_root), "diff", "--name-only", ref],
        capture_output=True, text=True, timeout=120,
    )
    if r.returncode != 0:
        raise SystemExit(
            f"RESTAMP_REFUSED:GIT_DIFF_FAILED:{ref}:{(r.stderr or '').strip()[:200]}"
        )
    return [line.strip() for line in r.stdout.splitlines() if line.strip()]


def resolve_scope(repo_root, since=None, pages=None, note_ids=None,
                  entries=None):
    """Resolve the scope flags to a set of repo-relative projection paths.

    entries (the registry's entry list) is required for --note-ids.
    Changed pages with no index entry are NOT an error here: a git range
    legitimately includes new pages the door flow has not indexed yet.
    They are reported in the receipt as unindexed_changed_pages.
    """
    given = [f for f in (since, pages, note_ids) if f]
    if len(given) != 1:
        raise SystemExit(
            "RESTAMP_REFUSED:SCOPE_REQUIRED:exactly one of "
            "--since/--pages/--note-ids is required"
        )
    if since is not None:
        return set(_changed_paths_since(repo_root, since))
    if pages is not None:
        return {p.lstrip("./") for p in pages}
    # --note-ids: an explicit id with no entry is a caller error — fail loud.
    # Ids are NOT unique in the live index: SN-1904/SN-2648/SN-2650 carry
    # two LIVE entries each at tip 09a59d0d (plus live + RETIRED/SUPERSEDED
    # twins elsewhere). An id with several live entries is ambiguous and
    # refuses; an id with exactly one live entry resolves to it even when
    # an inactive twin shares the id. A silent last-wins pick would
    # restamp one twin and leave the other stale.
    inactive = m.INDEX_VALIDATION_INACTIVE_STATES
    by_id = {}
    for e in (entries or []):
        by_id.setdefault(e.get("smart_note_id"), []).append(e)
    paths = set()
    for sn in note_ids:
        matches = by_id.get(sn)
        if not matches:
            raise SystemExit(f"RESTAMP_REFUSED:NOTE_UNINDEXED:{sn}")
        live = [e for e in matches
                if str(e.get("lifecycle_state", "ACTIVE")).upper()
                not in inactive]
        if not live:
            raise SystemExit(
                f"RESTAMP_REFUSED:NOTE_INACTIVE:{sn} has no live entry"
            )
        if len(live) > 1:
            raise SystemExit(
                f"RESTAMP_REFUSED:DUPLICATE_ID:{sn} has {len(live)} live "
                f"entries — restamp by --pages instead"
            )
        pp = live[0].get("projection_path")
        if pp:
            paths.add(pp)
    return paths


def apply(index_path, repo_root, scope_paths, check=False):
    """Restamp the in-scope entries of index_path (testable entry point).

    Mutates only entries whose projection_path is in scope_paths and whose
    page bytes differ from the stamped hash; re-anchors
    corpus_manifest_hash in the same apply; validates the would-be index
    BEFORE the write and re-validates the landed bytes after. Any refusal
    raises SystemExit(RESTAMP_REFUSED:...) BEFORE the write lands.

    Returns the receipt dict (also printed by main()).
    """
    index_path = Path(index_path)
    repo_root = Path(repo_root)
    registry = m.load_json(index_path)
    entries = registry.get("entries")
    if not isinstance(entries, list):
        raise SystemExit("RESTAMP_REFUSED: index has no entries list")

    inactive = m.INDEX_VALIDATION_INACTIVE_STATES
    by_path = {}
    for e in entries:
        pp = e.get("projection_path")
        if isinstance(pp, str) and pp:
            by_path.setdefault(pp, e)

    restamped, unchanged, skipped_inactive = [], [], []
    unindexed = sorted(p for p in scope_paths if p not in by_path)
    for pp in sorted(scope_paths):
        entry = by_path.get(pp)
        if entry is None:
            continue
        sn = entry.get("smart_note_id") or entry.get("intelligent_block_id")
        if str(entry.get("lifecycle_state", "ACTIVE")).upper() in inactive:
            skipped_inactive.append({"smart_note_id": sn, "projection_path": pp})
            continue
        page = repo_root / pp
        if not page.is_file():
            raise SystemExit(
                f"RESTAMP_REFUSED:PROJECTION_ABSENT:{sn}: {pp}"
            )
        new_hash = m._page_file_hash(page)
        old_hash = entry.get("page_hash")
        if new_hash == old_hash:
            unchanged.append({"smart_note_id": sn, "projection_path": pp})
            continue
        entry["page_hash"] = new_hash
        restamped.append({
            "smart_note_id": sn,
            "projection_path": pp,
            "old_page_hash": (old_hash or "")[:12],
            "new_page_hash": new_hash[:12],
        })

    # Writer contract: an index-mutating apply re-anchors the manifest in
    # the same apply, on the post-mutation entries (w440).
    new_manifest = m._corpus_manifest_hash(entries)
    manifest_changed = registry.get("corpus_manifest_hash") != new_manifest
    if manifest_changed:
        registry["corpus_manifest_hash"] = new_manifest

    # Pre-write validation on the exact registry that would land. This
    # covers the WHOLE corpus: an out-of-scope stale entry fails here,
    # so the tool refuses rather than blessing a still-corrupt index.
    try:
        m._validate_index_against_corpus(registry, root=repo_root)
    except SystemExit as exc:
        raise SystemExit(
            f"RESTAMP_REFUSED:VALIDATOR_REJECTED:{exc.code}"
        ) from None

    if not check and (restamped or manifest_changed):
        m._atomic_write_json(index_path, registry)
        # Post-write tripwire on the same disk bytes.
        reloaded = m.load_json(index_path)
        try:
            m._validate_index_against_corpus(reloaded, root=repo_root)
        except SystemExit as exc:
            raise SystemExit(
                f"RESTAMP_REFUSED:POST_WRITE_VALIDATOR_REJECTED:{exc.code}"
            ) from None

    return {
        "restamp": "scoped-index-restamp",
        "date": "2026-12-02",
        "check": check,
        "scope_paths": sorted(scope_paths),
        "restamped": restamped,
        "unchanged": unchanged,
        "skipped_inactive": skipped_inactive,
        "unindexed_changed_pages": unindexed,
        "corpus_manifest_hash": registry["corpus_manifest_hash"],
        "manifest_changed": manifest_changed,
        "validator": "PASS",
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Scoped restamp of the smart-note projection index.")
    ap.add_argument("--index", default=None,
                    help="index.json path (default: repo .naya/.../index.json)")
    ap.add_argument("--repo", default=None, help="repo root (default: auto)")
    ap.add_argument("--since", default=None,
                    help="restamp pages changed since git ref REF")
    ap.add_argument("--pages", nargs="*", default=None,
                    help="explicit repo-relative projection paths")
    ap.add_argument("--note-ids", nargs="*", default=None,
                    help="explicit smart_note_ids")
    ap.add_argument("--check", action="store_true",
                    help="dry run: print the receipt, write nothing")
    args = ap.parse_args()

    repo_root = Path(args.repo) if args.repo else REPO_ROOT
    index_path = (Path(args.index) if args.index else
                  repo_root / ".naya" / "memory" / "smart-notes" / "index.json")
    entries = None
    if args.note_ids is not None:
        entries = m.load_json(index_path).get("entries", [])
    scope = resolve_scope(repo_root, since=args.since, pages=args.pages,
                          note_ids=args.note_ids, entries=entries)
    receipt = apply(index_path, repo_root, scope, check=args.check)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
