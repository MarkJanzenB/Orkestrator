"""ALPHA-013 — workspace jobs index, doctor, export latest."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from orkestrator.adapters.mocks import default_registry
from orkestrator.cli import main as cli_main
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.workspace_ops import doctor_report, list_jobs, resolve_job_ref


def test_list_jobs_and_latest_export(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    rows = list_jobs(ws)
    assert any(r.job_id == job.id for r in rows)
    assert rows[0].job_id == job.id
    path = resolve_job_ref(ws, "latest")
    assert path.name == f"{job.id}.json"
    out = tmp_path / "exports" / "a.json"
    assert cli_main(["--workspace", str(ws), "export", "latest", "-o", str(out)]) == 0
    assert out.is_file()
    assert "orkestrator.audit.v1" in out.read_text(encoding="utf-8")


def test_doctor_report(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    report = doctor_report(ws)
    assert report["workspace_exists"] is True
    assert report["jobs"] >= 1
    assert report["sessions"] >= 1
    assert report["latest_job_id"]
    assert "Runtime owns" in report["runtime_authority"]
    assert cli_main(["--workspace", str(ws), "doctor", "--json"]) == 0
    assert cli_main(["--workspace", str(ws), "jobs", "--json"]) == 0


def test_jobs_ordering_deterministic(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    now = time.time()
    # Two synthetic sessions/jobs with known mtimes
    for i, sid in enumerate(("s-old", "s-new")):
        d = ws / "sessions" / sid / "jobs"
        d.mkdir(parents=True)
        jid = f"job-{i}"
        jp = d / f"{jid}.json"
        jp.write_text(
            json.dumps({"id": jid, "status": "completed", "warboss_request": f"req-{i}"}),
            encoding="utf-8",
        )
        os.utime(jp, (now - 100 + i * 50, now - 100 + i * 50))
    rows = list_jobs(ws)
    assert [r.job_id for r in rows] == ["job-1", "job-0"]
