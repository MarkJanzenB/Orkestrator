"""BETA-HARDENING-05 — malformed config / ops honesty regressions."""

from __future__ import annotations

import json
from pathlib import Path

from orkestrator.adapters.mocks import default_registry
from orkestrator.cli import main as cli_main
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.workspace_ops import DOCTOR_FAIL, doctor_report


def test_malformed_retention_show_fails_closed(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "retention.json").write_text("{not-json", encoding="utf-8")
    assert cli_main(["--workspace", str(ws), "retention", "show"]) == 1
    report = doctor_report(ws)
    assert report["severity"] == "fail"
    assert report["exit_code"] == DOCTOR_FAIL
    assert any(c.get("code") == "retention_invalid" for c in report.get("checks") or [])


def test_malformed_retention_mode_fails_closed(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "retention.json").write_text(
        json.dumps({"mode": "forever", "last_n": 1}),
        encoding="utf-8",
    )
    assert cli_main(["--workspace", str(ws), "retention", "show"]) == 1
    assert cli_main(["--workspace", str(ws), "gc"]) == 1


def test_cancel_then_export_latest_after_malformed_retention(tmp_path: Path) -> None:
    """Job path stays healthy even when retention.json is broken."""
    ws = tmp_path / "ws"
    rt = OrkestratorRuntime(ws, adapters=default_registry())
    rt.request_cancel(reason="bh05")
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert job.status.value == "cancelled"
    (ws / "retention.json").write_text("{broken", encoding="utf-8")
    out = ws / "exports" / "pack.json"
    assert cli_main(["--workspace", str(ws), "export", "latest", "-o", str(out)]) == 0
    assert "orkestrator.audit.v1" in out.read_text(encoding="utf-8")
    assert cli_main(["--workspace", str(ws), "retention", "show"]) == 1
