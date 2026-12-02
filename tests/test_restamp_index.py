"""Tests for the scoped index restamp (tools/restamp_index.py, 2026-12-02).

The failure it prevents: a page edit rewrites a projected note without
restamping its index page_hash, so cold retrieve goes DOWN with
INDEX_CORRUPT:PAGE_HASH_MISMATCH (SN-4866/SN-4908/SN-4910/SN-4911,
Dec 2026; hand cure PR #3540). The full-corpus backfill cannot fix a
4-page drift (its diff census refuses), so the scoped tool is the seam.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

WORKTREE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORKTREE / "tools"))

import smart_note_v2 as m  # noqa: E402
import restamp_index as ri  # noqa: E402

PAGES_DIR = ".naya/memory/smart-notes/pages"


def _make_corpus(tmp_path, stale=("page1.md",)):
    """Temp repo layout: 3 pages + index; `stale` pages carry a wrong hash."""
    pages = tmp_path / PAGES_DIR
    pages.mkdir(parents=True)
    (pages / "page1.md").write_text("# page one\n", encoding="utf-8")
    (pages / "page2.md").write_text("# page two\n", encoding="utf-8")
    (pages / "page3.md").write_text("# page three\n", encoding="utf-8")
    entries = []
    for i, name in enumerate(("page1.md", "page2.md", "page3.md"), start=1):
        ph = m._page_file_hash(pages / name)
        if name in stale:
            ph = "0" * 64  # wrong on purpose: the drift shape
        entries.append({
            "intelligent_block_id": f"IB-TEST-{i:04d}",
            "smart_note_id": f"SN-TEST-{i}",
            "lifecycle_state": "ACTIVE",
            "projection_path": f"{PAGES_DIR}/{name}",
            "title": f"page {i}",
            "page_hash": ph,
        })
    registry = {
        "schema": m.INDEX_SCHEMA,
        "entries": entries,
        "corpus_manifest_hash": m._corpus_manifest_hash(entries),
    }
    index_path = tmp_path / ".naya" / "memory" / "smart-notes" / "index.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    return index_path, tmp_path


@pytest.fixture()
def corpus(tmp_path, monkeypatch):
    index_path, repo_root = _make_corpus(tmp_path)
    monkeypatch.setattr(m, "ROOT", repo_root)
    return index_path, repo_root


def _canon(entries):
    return [json.dumps(e, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False) for e in entries]


def test_restamp_repairs_only_stale_entries(corpus):
    index_path, repo_root = corpus
    before = m.load_json(index_path)
    receipt = ri.apply(index_path, repo_root,
                       {f"{PAGES_DIR}/page1.md"})
    after = m.load_json(index_path)
    assert [r["smart_note_id"] for r in receipt["restamped"]] == ["SN-TEST-1"]
    assert receipt["unchanged"] == []
    assert receipt["validator"] == "PASS"
    # Untouched entries are byte-identical (canonical JSON), not just equal.
    assert _canon(before["entries"])[1:] == _canon(after["entries"])[1:]
    # The repaired entry now hashes its page, and the manifest re-anchored.
    assert after["entries"][0]["page_hash"] == m._page_file_hash(
        repo_root / PAGES_DIR / "page1.md")
    assert after["corpus_manifest_hash"] == m._corpus_manifest_hash(
        after["entries"])
    m._validate_index_against_corpus(after, root=repo_root)


def test_restamp_note_ids_scope_is_exact(corpus, tmp_path):
    # Scope names only SN-TEST-1; the other stale page is out of scope and
    # the validator must refuse the write rather than bless a corrupt index.
    index_path2, repo_root2 = _make_corpus(
        tmp_path / "corpus2", stale=("page1.md", "page2.md"))
    before_bytes = index_path2.read_bytes()
    scope = ri.resolve_scope(
        repo_root2, note_ids=["SN-TEST-1"],
        entries=m.load_json(index_path2)["entries"])
    assert scope == {f"{PAGES_DIR}/page1.md"}
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:VALIDATOR_REJECTED"):
        ri.apply(index_path2, repo_root2, scope)
    assert index_path2.read_bytes() == before_bytes  # no write landed


def test_restamp_refuses_missing_page_before_write(corpus):
    index_path, repo_root = corpus
    (repo_root / PAGES_DIR / "page1.md").unlink()
    before_bytes = index_path.read_bytes()
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:PROJECTION_ABSENT"):
        ri.apply(index_path, repo_root, {f"{PAGES_DIR}/page1.md"})
    assert index_path.read_bytes() == before_bytes


def test_restamp_noop_when_nothing_stale(tmp_path, monkeypatch):
    index_path, repo_root = _make_corpus(tmp_path, stale=())
    monkeypatch.setattr(m, "ROOT", repo_root)
    before_bytes = index_path.read_bytes()
    receipt = ri.apply(index_path, repo_root, {f"{PAGES_DIR}/page1.md"})
    assert receipt["restamped"] == []
    assert receipt["unchanged"][0]["smart_note_id"] == "SN-TEST-1"
    assert receipt["validator"] == "PASS"
    assert index_path.read_bytes() == before_bytes  # no write at all


def test_restamp_check_writes_nothing(corpus):
    index_path, repo_root = corpus
    before_bytes = index_path.read_bytes()
    receipt = ri.apply(index_path, repo_root,
                       {f"{PAGES_DIR}/page1.md"}, check=True)
    assert receipt["check"] is True
    assert [r["smart_note_id"] for r in receipt["restamped"]] == ["SN-TEST-1"]
    assert index_path.read_bytes() == before_bytes


def test_restamp_scope_requires_exactly_one_flag(corpus):
    index_path, repo_root = corpus
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:SCOPE_REQUIRED"):
        ri.resolve_scope(repo_root)
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:SCOPE_REQUIRED"):
        ri.resolve_scope(repo_root, since="HEAD", pages=["x"])
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:NOTE_UNINDEXED"):
        ri.resolve_scope(repo_root, note_ids=["SN-NOPE"],
                         entries=m.load_json(index_path)["entries"])


def test_restamp_note_ids_refuses_duplicate_live_id(corpus):
    # Ids are not unique in the live index (SN-1904/SN-2648/SN-2650 carry
    # two live entries each at tip 09a59d0d). An id with several live
    # entries must refuse, never silently restamp one twin and leave the
    # other stale (the pre-fix dict comprehension picked last-wins).
    index_path, repo_root = corpus
    entries = m.load_json(index_path)["entries"]
    twin = dict(entries[0])
    twin["intelligent_block_id"] = "IB-TEST-0009"
    twin["projection_path"] = f"{PAGES_DIR}/page2.md"
    entries.append(twin)
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:DUPLICATE_ID"):
        ri.resolve_scope(repo_root, note_ids=["SN-TEST-1"], entries=entries)


def test_restamp_note_ids_resolves_live_entry_past_retired_twin(corpus):
    # One live entry plus a RETIRED twin sharing the id resolves to the
    # live entry's page.
    index_path, repo_root = corpus
    entries = m.load_json(index_path)["entries"]
    twin = dict(entries[0])
    twin["intelligent_block_id"] = "IB-TEST-0009"
    twin["lifecycle_state"] = "RETIRED"
    twin["projection_path"] = f"{PAGES_DIR}/page2.md"
    entries.append(twin)
    scope = ri.resolve_scope(repo_root, note_ids=["SN-TEST-1"],
                             entries=entries)
    assert scope == {f"{PAGES_DIR}/page1.md"}


@pytest.mark.skipif(shutil.which("git") is None, reason="git required")
def test_restamp_since_scope_from_git_diff(tmp_path, monkeypatch):
    """--since resolves to exactly the pages the range touched."""
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    subprocess.run(["git", "init", "-q", str(repo_root)], check=True)
    subprocess.run(["git", "-C", str(repo_root), "config", "user.email",
                    "test@naya.local"], check=True)
    subprocess.run(["git", "-C", str(repo_root), "config", "user.name",
                    "Test"], check=True)
    index_path, _ = _make_corpus(repo_root, stale=())
    monkeypatch.setattr(m, "ROOT", repo_root)
    subprocess.run(["git", "-C", str(repo_root), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo_root), "commit", "-qm", "base"],
                   check=True)
    # Rewrite page1 only (the drift shape) and leave the index stale.
    (repo_root / PAGES_DIR / "page1.md").write_text("# page one EDITED\n",
                                                    encoding="utf-8")
    scope = ri.resolve_scope(repo_root, since="HEAD")
    assert scope == {f"{PAGES_DIR}/page1.md"}
    receipt = ri.apply(index_path, repo_root, scope)
    assert [r["smart_note_id"] for r in receipt["restamped"]] == ["SN-TEST-1"]
    m._validate_index_against_corpus(m.load_json(index_path), root=repo_root)
