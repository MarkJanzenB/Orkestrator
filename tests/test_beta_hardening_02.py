"""BETA-HARDENING-02 — failure injection + combo regression (Runtime Authority)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.adapters.mocks import MockAlphaAdapter, default_registry
from orkestrator.audit import (
    AUDIT_SCHEMA,
    ERR_SNAPSHOT_MISSING_ID,
    ERR_TIMELINE_ENTRY,
    build_audit_export,
    export_job_audit,
    validate_audit_pack,
)
from orkestrator.cli import main as cli_main
from orkestrator.retention import RetentionPolicy, run_gc, save_policy
from orkestrator.runtime import AdmissionError, OrkestratorRuntime
from orkestrator.state import Job, JobStatus
from orkestrator.workspace_ops import (
    DOCTOR_OK,
    DOCTOR_WARN,
    doctor_report,
    list_corrupt_job_details,
    list_jobs,
)


def test_revise_exhaust_plus_audit_export(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    job = rt.run_job("__ALWAYS_REVISE__ never accept")
    pack = export_job_audit(job)
    rt.shutdown()
    assert job.status == JobStatus.FAILED
    assert job.budget.retries_used == job.budget.retry
    validate_audit_pack(pack)
    assert pack["job"]["status"] == "failed"
    assert pack["retries"]["retries_used"] == job.budget.retry
    assert any(e.get("event") for e in pack["timeline"])
    out = tmp_path / "exports" / "failed.json"
    assert cli_main(["--workspace", str(ws), "export", job.id, "-o", str(out)]) == 0
    assert AUDIT_SCHEMA in out.read_text(encoding="utf-8")


def test_cancel_plus_export_plus_doctor(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    rt.request_cancel(reason="preflight")
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    pack = export_job_audit(job)
    rt.shutdown()
    assert job.status == JobStatus.CANCELLED
    assert pack["cancellation"]["cancel_reason"] == "preflight"
    validate_audit_pack(pack)
    report = doctor_report(ws)
    assert report["severity"] == "ok"
    assert report["exit_code"] == DOCTOR_OK
    assert report["job_status_counts"].get("cancelled", 0) >= 1
    assert "Runtime owns" in report["runtime_authority"]
    assert report["summary"]
    assert cli_main(["--workspace", str(ws), "export", "latest"]) == 0


def test_retention_gc_preserves_export(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    export_path = ws / "exports" / f"{job.id}.json"
    assert cli_main(["--workspace", str(ws), "export", job.id, "-o", str(export_path)]) == 0
    save_policy(ws, RetentionPolicy(mode="last_n", last_n=0))
    # last_n=0 would delete all terminal sessions; export must survive
    report = run_gc(ws, dry_run=False)
    assert export_path.is_file()
    assert AUDIT_SCHEMA in export_path.read_text(encoding="utf-8")
    assert "sessions" in str(report.get("deleted") or report.get("delete") or [])


def test_revise_then_cancel_combo(tmp_path: Path) -> None:
    adapters = default_registry()
    alpha = adapters["mock-alpha"]
    assert isinstance(alpha, MockAlphaAdapter)
    orig = alpha.run_role

    def run_role(ctx):
        if ctx.role.name == "planner" and int(ctx.extras.get("replan_cycle") or 0) >= 1:
            rt.request_cancel(ctx.job_id, reason="revise_cancel")
        return orig(ctx)

    alpha.run_role = run_role  # type: ignore[method-assign]
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=adapters)
    job = rt.run_job("__ALWAYS_REVISE__ combo")
    pack = export_job_audit(job)
    rt.shutdown()
    assert job.status == JobStatus.CANCELLED
    assert job.budget.retries_used >= 1
    validate_audit_pack(pack)
    stages = [e.get("stage") for e in pack["timeline"]]
    assert stages  # timeline committed by Runtime only


def test_empty_developer_fails_closed(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("__EMPTY_DEVELOPER__ Build a hello-world CLI for the WarBoss")
    pack = export_job_audit(job)
    rt.shutdown()
    assert job.status == JobStatus.FAILED
    assert job.validation_passed is not True
    validate_audit_pack(pack)
    assert pack["job"]["status"] == "failed"


def test_malformed_acp_admission_rejected(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = Job(warboss_request="x")
    bad = AcpMessage(
        type=AcpType.MEK_COMPLETE,
        job_id=job.id,
        from_role="mek:developer",
        proposal=True,
        payload={},  # missing role
    )
    with pytest.raises(AdmissionError):
        rt.admit_proposal(job, bad, expected_role="mek:developer")
    # Worker proposal did not become Job truth
    assert job.mob is None
    rt.shutdown()


def test_corrupt_timeline_export_fails_closed() -> None:
    with pytest.raises(ValueError, match=ERR_TIMELINE_ENTRY):
        build_audit_export(
            {
                "id": "j1",
                "status": "completed",
                "timeline": [{"stage": "x"}],  # missing event
            }
        )
    with pytest.raises(ValueError, match=ERR_TIMELINE_ENTRY):
        build_audit_export(
            {
                "id": "j1",
                "status": "completed",
                "timeline": ["not-an-object"],
            }
        )


def test_incomplete_snapshot_deterministic_error() -> None:
    with pytest.raises(ValueError, match=ERR_SNAPSHOT_MISSING_ID):
        build_audit_export({"status": "failed", "timeline": []})


def test_invalid_export_ref_and_missing_workspace(tmp_path: Path) -> None:
    missing = tmp_path / "gone"
    assert cli_main(["--workspace", str(missing), "export", "latest"]) == 1
    ws = tmp_path / "ws"
    ws.mkdir()
    assert cli_main(["--workspace", str(ws), "export", "no-such-job"]) == 1


def test_corrupt_session_doctor_and_jobs(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    jobs = ws / "sessions" / "s1" / "jobs"
    jobs.mkdir(parents=True)
    (jobs / "good.json").write_text(
        json.dumps(
            {
                "id": "good",
                "status": "completed",
                "warboss_request": "ok",
                "timeline": [{"ts": "t", "stage": "s", "event": "e"}],
            }
        ),
        encoding="utf-8",
    )
    (jobs / "bad.json").write_text("{broken", encoding="utf-8")
    details = list_corrupt_job_details(ws)
    assert any(d["reason"] == "json_invalid" for d in details)
    assert [r.job_id for r in list_jobs(ws)] == ["good"]
    report = doctor_report(ws)
    assert report["severity"] == "warn"
    assert report["exit_code"] == DOCTOR_WARN
    assert report["corrupt_job_details"]
    assert "not repaired" in report["checks"][0]["detail"]
    # Export good still works; corrupt path rejected
    assert cli_main(["--workspace", str(ws), "export", "good"]) == 0
    assert cli_main(["--workspace", str(ws), "export", str(jobs / "bad.json")]) == 1


def test_forged_runtime_cannot_commit(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = Job(warboss_request="x")
    forged = AcpMessage(
        type=AcpType.STATUS,
        job_id=job.id,
        from_role="foreman",
        proposal=False,
        payload={"ok": True},
    )
    with pytest.raises(AdmissionError):
        rt._runtime_commit(job, forged)
    rt.shutdown()
