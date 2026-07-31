"""ALPHA-012 — session retention & deterministic GC."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from orkestrator.cli import main as cli_main
from orkestrator.retention import (
    EXPORTS_DIR,
    RetentionPolicy,
    apply_cleanup,
    load_policy,
    plan_cleanup,
    run_gc,
)


def _mk_session(ws: Path, sid: str, *, status: str = "completed", mtime: float) -> Path:
    d = ws / "sessions" / sid
    jobs = d / "jobs"
    jobs.mkdir(parents=True)
    (jobs / f"{sid}-job.json").write_text(
        json.dumps({"id": f"{sid}-job", "status": status, "timeline": []}),
        encoding="utf-8",
    )
    os.utime(d, (mtime, mtime))
    return d


def test_retain_last_n(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = 1_700_000_000.0
    _mk_session(ws, "s1", mtime=now - 300)
    _mk_session(ws, "s2", mtime=now - 200)
    _mk_session(ws, "s3", mtime=now - 100)
    pol = RetentionPolicy(mode="last_n", last_n=2)
    plan = plan_cleanup(ws, pol, now=now)
    assert [p.name for p in plan.delete] == ["s1"]
    assert {p.name for p in plan.keep} == {"s2", "s3"}
    report = apply_cleanup(plan, dry_run=False)
    assert not (ws / "sessions" / "s1").exists()
    assert (ws / "sessions" / "s2").exists()
    assert report["deleted"]


def test_retain_by_age(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = 1_700_000_000.0
    _mk_session(ws, "old", mtime=now - 10 * 86400)
    _mk_session(ws, "new", mtime=now - 1 * 86400)
    pol = RetentionPolicy(mode="max_age_days", max_age_days=7)
    plan = plan_cleanup(ws, pol, now=now)
    assert [p.name for p in plan.delete] == ["old"]
    assert [p.name for p in plan.keep] == ["new"]


def test_active_jobs_preserved(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = time.time()
    _mk_session(ws, "done", status="completed", mtime=now - 500)
    _mk_session(ws, "busy", status="executing", mtime=now - 400)
    pol = RetentionPolicy(mode="last_n", last_n=1)
    plan = plan_cleanup(ws, pol, now=now)
    # newest alone would be busy; done is older and eligible — but last_n=1 keeps newest (busy)
    # and active is always kept. done should be deleted.
    assert "busy" not in [p.name for p in plan.delete]
    assert (ws / "sessions" / "busy").name not in [p.name for p in plan.delete]
    apply_cleanup(plan, dry_run=False)
    assert (ws / "sessions" / "busy").exists()


def test_audit_exports_preserved(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = time.time()
    _mk_session(ws, "old", mtime=now - 1000)
    exp = ws / EXPORTS_DIR
    exp.mkdir(parents=True)
    pack = exp / "audit.json"
    pack.write_text('{"schema":"orkestrator.audit.v1"}', encoding="utf-8")
    pol = RetentionPolicy(mode="last_n", last_n=0)
    report = run_gc(ws, dry_run=False, policy=pol, now=now)
    assert not (ws / "sessions" / "old").exists()
    assert pack.is_file()
    assert pack.read_text(encoding="utf-8")


def test_deterministic_cleanup_order(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = 1_700_000_000.0
    _mk_session(ws, "a", mtime=now - 300)
    _mk_session(ws, "b", mtime=now - 200)
    _mk_session(ws, "c", mtime=now - 100)
    pol = RetentionPolicy(mode="last_n", last_n=1)
    plan = plan_cleanup(ws, pol, now=now)
    assert [p.name for p in plan.delete] == ["a", "b"]  # oldest first


def test_dry_run_behavior(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = time.time()
    _mk_session(ws, "x", mtime=now - 100)
    pol = RetentionPolicy(mode="last_n", last_n=0)
    report = run_gc(ws, dry_run=True, policy=pol, now=now)
    assert report["dry_run"] is True
    assert report["delete"]
    assert report["deleted"] == []
    assert (ws / "sessions" / "x").exists()


def test_cli_retention_and_gc(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = time.time()
    _mk_session(ws, "z", mtime=now - 50)
    assert cli_main(["--workspace", str(ws), "retention", "set", "--last-n", "0"]) == 0
    pol = load_policy(ws)
    assert pol.mode == "last_n" and pol.last_n == 0
    assert cli_main(["--workspace", str(ws), "retention", "show"]) == 0
    assert cli_main(["--workspace", str(ws), "gc", "--dry-run", "--json"]) == 0
    assert (ws / "sessions" / "z").exists()
    assert cli_main(["--workspace", str(ws), "gc", "--no-dry-run", "--json"]) == 0
    assert not (ws / "sessions" / "z").exists()


def test_protect_active_session_id(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = time.time()
    _mk_session(ws, "keep-me", mtime=now - 999)
    pol = RetentionPolicy(mode="last_n", last_n=0)
    plan = plan_cleanup(ws, pol, protect_session_ids={"keep-me"}, now=now)
    assert plan.delete == ()
    assert any(p.name == "keep-me" for p in plan.skipped_protected)
