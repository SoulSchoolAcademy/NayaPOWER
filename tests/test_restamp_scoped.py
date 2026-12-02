"""Tests for tools/restamp_scoped.py — the scoped page-hash restamp.

Fixtures build a tiny repo root in tmp_path: three index entries under an
allowed projection root, pages on disk, a manifest computed INDEPENDENTLY
(plain hashlib in this file — the test must not grade the tool with the
tool's own functions).
"""
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "restamp_scoped", ROOT / "tools" / "restamp_scoped.py")
rs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rs)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _manifest(entries) -> str:
    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _make_fixture(tmp_path, stale=("SN-0002",), manifest_stale=False):
    """A 3-entry index. SN-0001/SN-0003 current, SN-0002 stale by default."""
    root = tmp_path / "repo"
    pages = {}
    entries = []
    for sid, day in (("SN-0001", "24"), ("SN-0002", "25"), ("SN-0003", "26")):
        rel = (f"BRAIN/05-MEMORY/SMART-NOTES/2026/11/{day}/REPORT/{sid}/"
               f"IB-{sid.lower()}.md")
        page = root / rel
        page.parent.mkdir(parents=True, exist_ok=True)
        body = f"# {sid} page body v1\n".encode()
        page.write_bytes(body)
        pages[sid] = (rel, body)
        entries.append({
            "smart_note_id": sid,
            "intelligent_block_id": f"IB-{sid.lower()}",
            "projection_path": rel,
            "page_hash": _sha(body),
            "lifecycle_state": "ACTIVE",
        })
    for sid in stale:
        e = next(e for e in entries if e["smart_note_id"] == sid)
        e["page_hash"] = "0" * 64  # stale: not the disk hash
        # rewrite the page so disk bytes differ from the stale hash
        rel, body = pages[sid]
        (root / rel).write_bytes(body + b"tail-clean rewrite\n")
    manifest = _manifest(entries)
    if manifest_stale:
        manifest = "f" * 64
    registry = {"schema": "naya.smart-note-projection-index.v1",
                "entries": entries, "corpus_manifest_hash": manifest}
    index_path = root / ".naya" / "memory" / "smart-notes" / "index.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(registry, indent=2), encoding="utf-8")
    return root, index_path, entries, pages


def _load(index_path):
    return json.loads(Path(index_path).read_text(encoding="utf-8"))


def _canonical(entry):
    return json.dumps(entry, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def test_scoped_restamp_changes_only_targets(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path)
    before = _load(index_path)
    before_by_id = {e["smart_note_id"]: _canonical(e)
                    for e in before["entries"]}
    receipt = rs.apply(index_path, root, ids=["SN-0002"])
    after = _load(index_path)
    after_by_id = {e["smart_note_id"]: e for e in after["entries"]}
    # Only SN-0002 changed; the others are byte-identical canonically.
    assert [r["smart_note_id"] for r in receipt["restamped"]] == ["SN-0002"]
    assert receipt["unchanged"] == []
    for sid in ("SN-0001", "SN-0003"):
        assert _canonical(after_by_id[sid]) == before_by_id[sid]
    # The restamped hash matches disk bytes, recomputed independently.
    page = root / after_by_id["SN-0002"]["projection_path"]
    assert after_by_id["SN-0002"]["page_hash"] == _sha(page.read_bytes())
    # Manifest re-anchors, recomputed independently.
    assert after["corpus_manifest_hash"] == _manifest(after["entries"])
    assert receipt["manifest_changed"] is True
    assert receipt["write"] == "ATOMIC"
    assert receipt["scoped_validation"] == "PASS"


def test_noop_when_current_writes_nothing(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path, stale=())
    before_bytes = index_path.read_bytes()
    before_manifest = _load(index_path)["corpus_manifest_hash"]
    receipt = rs.apply(index_path, root, ids=["SN-0001"])
    assert receipt["restamped"] == []
    assert receipt["unchanged"] == ["SN-0001"]
    assert receipt["manifest_changed"] is False
    assert receipt["write"] == "NONE"
    assert index_path.read_bytes() == before_bytes
    assert _load(index_path)["corpus_manifest_hash"] == before_manifest


def test_missing_page_refuses_without_write(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path)
    victim = next(e for e in _load(index_path)["entries"]
                  if e["smart_note_id"] == "SN-0002")
    (root / victim["projection_path"]).unlink()
    before_bytes = index_path.read_bytes()
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:PROJECTION_ABSENT"):
        rs.apply(index_path, root, ids=["SN-0002"])
    assert index_path.read_bytes() == before_bytes


def test_unknown_id_refuses_without_write(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path)
    before_bytes = index_path.read_bytes()
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:UNKNOWN_ID"):
        rs.apply(index_path, root, ids=["SN-9999"])
    assert index_path.read_bytes() == before_bytes


def test_check_mode_reports_stale_without_write(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path)
    before_bytes = index_path.read_bytes()
    receipt = rs.apply(index_path, root, ids=["SN-0001", "SN-0002"],
                       check_only=True)
    assert receipt["stale"] == ["SN-0002"]
    assert receipt["current"] == ["SN-0001"]
    assert index_path.read_bytes() == before_bytes


def test_inactive_entry_refuses(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path)
    reg = _load(index_path)
    reg["entries"][0]["lifecycle_state"] = "SUPERSEDED"
    index_path.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:ENTRY_INACTIVE"):
        rs.apply(index_path, root, ids=["SN-0001"])


def test_manifest_heals_when_prior_manifest_stale(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path, manifest_stale=True)
    receipt = rs.apply(index_path, root, ids=["SN-0002"])
    after = _load(index_path)
    assert after["corpus_manifest_hash"] == _manifest(after["entries"])
    assert receipt["manifest_changed"] is True


def _git(cwd, *args):
    subprocess.run(["git", "-c", "user.email=naya5@test",
                    "-c", "user.name=Naya 5", *args],
                   cwd=str(cwd), check=True, capture_output=True, text=True)


def test_duplicate_id_live_pair_refuses(tmp_path):
    # Two LIVE entries share one id: id-addressed restamp is ambiguous.
    root, index_path, _, _ = _make_fixture(tmp_path, stale=())
    reg = _load(index_path)
    twin = dict(reg["entries"][1])
    twin["intelligent_block_id"] = "IB-sn0002-twin"
    twin["projection_path"] = (
        "BRAIN/05-MEMORY/SMART-NOTES/2026/11/25/REPORT/SN-0002/"
        "IB-sn0002-twin.md")
    twin_page = root / twin["projection_path"]
    twin_page.parent.mkdir(parents=True, exist_ok=True)
    twin_page.write_bytes(b"# SN-0002 twin page\n")
    twin["page_hash"] = _sha(twin_page.read_bytes())
    reg["entries"].append(twin)
    reg["corpus_manifest_hash"] = _manifest(reg["entries"])
    index_path.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    before_bytes = index_path.read_bytes()
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:DUPLICATE_ID"):
        rs.apply(index_path, root, ids=["SN-0002"])
    assert index_path.read_bytes() == before_bytes


def test_duplicate_id_live_plus_retired_targets_live(tmp_path):
    # One live entry + one RETIRED twin: restamp targets the live one.
    root, index_path, _, _ = _make_fixture(tmp_path)
    reg = _load(index_path)
    twin = dict(reg["entries"][1])
    twin["intelligent_block_id"] = "IB-sn0002-retired"
    twin["lifecycle_state"] = "RETIRED"
    twin["projection_path"] = (
        "BRAIN/05-MEMORY/SMART-NOTES/2026/11/25/REPORT/SN-0002/"
        "IB-sn0002-retired.md")
    reg["entries"].append(twin)
    reg["corpus_manifest_hash"] = _manifest(reg["entries"])
    index_path.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    receipt = rs.apply(index_path, root, ids=["SN-0002"])
    assert [r["smart_note_id"] for r in receipt["restamped"]] == ["SN-0002"]
    after = _load(index_path)
    retired = next(e for e in after["entries"]
                   if e["intelligent_block_id"] == "IB-sn0002-retired")
    assert retired["page_hash"] == "0" * 64  # untouched twin


def test_since_mode_derives_targets_from_range(tmp_path):
    root, index_path, _, pages = _make_fixture(tmp_path, stale=())
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "base")
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root),
                          check=True, capture_output=True,
                          text=True).stdout.strip()
    # Tail-clean rewrite of exactly one page, committed.
    rel, body = pages["SN-0003"]
    (root / rel).write_bytes(body + b"tail-clean rewrite\n")
    _git(root, "commit", "-qam", "tail-clean SN-0003")
    receipt = rs.apply(index_path, root, since=base)
    assert [r["smart_note_id"] for r in receipt["restamped"]] == ["SN-0003"]
    after = _load(index_path)
    assert after["corpus_manifest_hash"] == _manifest(after["entries"])


def test_since_mode_unregistered_page_refuses(tmp_path):
    root, index_path, _, _ = _make_fixture(tmp_path, stale=())
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "base")
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root),
                          check=True, capture_output=True,
                          text=True).stdout.strip()
    stray = root / "BRAIN/05-MEMORY/SMART-NOTES/2026/11/27/stray.md"
    stray.parent.mkdir(parents=True, exist_ok=True)
    stray.write_text("# stray, never registered\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "add stray page")
    with pytest.raises(SystemExit, match="RESTAMP_REFUSED:UNREGISTERED_PAGE"):
        rs.apply(index_path, root, since=base)
    # --allow-unregistered proceeds and lists the page in the receipt.
    receipt = rs.apply(index_path, root, since=base, allow_unregistered=True)
    assert receipt["restamped"] == []
    assert receipt["unregistered_pages"] == [
        "BRAIN/05-MEMORY/SMART-NOTES/2026/11/27/stray.md"]
