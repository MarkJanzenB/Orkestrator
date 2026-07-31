"""ALPHA-011 — audit export + redaction."""

from __future__ import annotations

from pathlib import Path

from orkestrator.adapters.mocks import default_registry
from orkestrator.audit import (
    REDACTED,
    AUDIT_SCHEMA,
    audit_json,
    build_audit_export,
    export_job_audit,
    redact,
)
from orkestrator.cli import main as cli_main
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.state import JobStatus


def test_successful_export(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    pack = rt.export_audit(job)
    rt.shutdown()
    assert pack["schema"] == AUDIT_SCHEMA
    assert pack["job"]["id"] == job.id
    assert pack["job"]["status"] == "completed"
    assert pack["outcome"]["validation_passed"] is True
    assert pack["timeline"]
    assert pack["cancellation"] is None
    assert "artifacts" not in pack  # no parallel artifact dump


def test_deterministic_output(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    a = audit_json(export_job_audit(job))
    b = audit_json(rt.export_audit(job.id))
    rt.shutdown()
    assert a == b


def test_secret_redaction() -> None:
    snap = {
        "id": "j1",
        "status": "completed",
        "warboss_request": "use Authorization: Bearer super-secret-token please",
        "foreman_crew": "mock-alpha",
        "validation_passed": True,
        "reviewer_verdict": "ACCEPT",
        "error": None,
        "final_result": "OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyz",
        "retries_used": 0,
        "budget": {"retry": 2, "retries_used": 0},
        "timeline": [],
        "api_key": "should-not-leak",
        "headers": {"Authorization": "Bearer abc", "X-Trace": "ok"},
    }
    pack = build_audit_export(snap)
    blob = audit_json(pack)
    assert "super-secret-token" not in blob
    assert "sk-abcdefghijklmnopqrstuvwxyz" not in blob
    assert "should-not-leak" not in blob
    assert REDACTED in blob
    assert pack["job"]["warboss_request"].endswith(REDACTED) or REDACTED in pack["job"]["warboss_request"]
    # Non-secret header key preserved structurally via nested redact
    nested = redact({"Authorization": "Bearer x", "X-Trace": "ok"})
    assert nested["Authorization"] == REDACTED
    assert nested["X-Trace"] == "ok"


def test_export_cancelled_job(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    rt.request_cancel(reason="before_exec")
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    pack = export_job_audit(job)
    rt.shutdown()
    assert job.status == JobStatus.CANCELLED
    assert pack["job"]["status"] == "cancelled"
    assert pack["cancellation"] is not None
    assert pack["cancellation"]["cancel_reason"] == "before_exec"
    assert pack["timeline"][-1]["event"] == "job.cancelled"


def test_export_revise_job(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("__REVISE_ONCE__ Build a hello-world CLI for the WarBoss")
    pack = export_job_audit(job)
    rt.shutdown()
    assert job.status == JobStatus.COMPLETED
    assert pack["retries"]["retries_used"] == 1
    assert any(e.get("event") == "revise" for e in pack["timeline"])
    assert pack["validation"]["verdict"] == "ACCEPT"


def test_cli_export(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    out = tmp_path / "audit.json"
    rt.shutdown()
    assert cli_main(["--workspace", str(ws), "export", job.id, "-o", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert AUDIT_SCHEMA in text
    assert job.id in text
