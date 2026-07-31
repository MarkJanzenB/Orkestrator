"""Beta Hardening batch — doctor trust signals + export validation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from orkestrator.adapters.mocks import default_registry
from orkestrator.audit import (
    AUDIT_SCHEMA,
    build_audit_export,
    validate_audit_pack,
)
from orkestrator.cli import main as cli_main
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.workspace_ops import (
    DOCTOR_FAIL,
    DOCTOR_OK,
    DOCTOR_WARN,
    doctor_report,
    list_corrupt_jobs,
    list_jobs,
)


def test_doctor_ok_on_healthy_workspace(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    report = doctor_report(ws)
    assert report["severity"] == "ok"
    assert report["exit_code"] == DOCTOR_OK
    assert report["certification"] is False
    assert "completed" in report["job_status_counts"]
    assert cli_main(["--workspace", str(ws), "doctor", "--json"]) == DOCTOR_OK


def test_doctor_fail_missing_workspace(tmp_path: Path) -> None:
    missing = tmp_path / "nope"
    report = doctor_report(missing)
    assert report["severity"] == "fail"
    assert report["exit_code"] == DOCTOR_FAIL
    assert any(c["code"] == "workspace_missing" for c in report["checks"])
    assert cli_main(["--workspace", str(missing), "doctor"]) == DOCTOR_FAIL


def test_doctor_warn_corrupt_job_json(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    jobs = ws / "sessions" / "s1" / "jobs"
    jobs.mkdir(parents=True)
    good = {"id": "job-good", "status": "completed", "warboss_request": "x"}
    (jobs / "job-good.json").write_text(json.dumps(good), encoding="utf-8")
    (jobs / "job-bad.json").write_text("{not-json", encoding="utf-8")
    (jobs / "job-incomplete.json").write_text(
        json.dumps({"status": "completed"}), encoding="utf-8"
    )
    assert len(list_corrupt_jobs(ws)) == 2
    assert [r.job_id for r in list_jobs(ws)] == ["job-good"]
    report = doctor_report(ws)
    assert report["severity"] == "warn"
    assert report["exit_code"] == DOCTOR_WARN
    assert report["corrupt_jobs"] == 2
    assert cli_main(["--workspace", str(ws), "doctor"]) == DOCTOR_WARN


def test_doctor_fail_bad_retention(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "retention.json").write_text(
        json.dumps({"mode": "not-a-mode"}), encoding="utf-8"
    )
    report = doctor_report(ws)
    assert report["severity"] == "fail"
    assert report["exit_code"] == DOCTOR_FAIL
    assert any(c["code"] == "retention_invalid" for c in report["checks"])


def test_export_rejects_incomplete_snapshot(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="missing id"):
        build_audit_export({"status": "completed"})
    with pytest.raises(ValueError, match="missing status"):
        build_audit_export({"id": "j1"})
    pack = build_audit_export(
        {
            "id": "j1",
            "status": "completed",
            "warboss_request": "x",
            "timeline": [],
            "budget": {"retry": 2, "retries_used": 0},
        }
    )
    validate_audit_pack(pack)
    assert pack["schema"] == AUDIT_SCHEMA


def test_export_cli_rejects_corrupt_job(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    jobs = ws / "sessions" / "s1" / "jobs"
    jobs.mkdir(parents=True)
    path = jobs / "broken.json"
    path.write_text(json.dumps({"status": "failed"}), encoding="utf-8")
    assert cli_main(["--workspace", str(ws), "export", str(path)]) == 1


def test_validate_audit_pack_rejects_tamper() -> None:
    with pytest.raises(ValueError, match="schema"):
        validate_audit_pack({"schema": "wrong", "job": {"id": "a", "status": "x"}})
    with pytest.raises(ValueError, match="timeline"):
        validate_audit_pack(
            {
                "schema": AUDIT_SCHEMA,
                "job": {"id": "a", "status": "completed"},
                "outcome": {},
                "validation": {},
                "retries": {},
                "cancellation": None,
                "timeline": "nope",
            }
        )
