"""Plain-language CLI presentation (skin only)."""

from __future__ import annotations

from orkestrator.skin import format_crews, format_doctor, format_jobs, skin
from orkestrator.workspace_ops import JobRecord


def test_skin_progress_is_plain() -> None:
    assert "Orkestrator is ready" in skin("boot")
    assert "OI WARBOSS" not in skin("boot")


def test_format_doctor_hides_jargon() -> None:
    text = format_doctor(
        {
            "orkestrator_version": "0.1.0",
            "severity": "ok",
            "summary": "x",
            "workspace": "C:/ws",
            "sessions": 1,
            "jobs": 2,
            "job_status_counts": {"completed": 2},
            "latest_job_id": "abcdef12-9999",
            "latest_job_status": "completed",
            "opencode_on_path": True,
            "exports_dir_exists": True,
            "corrupt_jobs": 0,
            "corrupt_job_details": [],
            "checks": [],
        }
    )
    assert "Everything looks ready" in text
    assert "severity:" not in text
    assert "runtime_authority" not in text
    assert "OpenCode helper: found" in text
    assert "Detected != selected" in text


def test_format_crews_groups_ready() -> None:
    text = format_crews(
        [
            {"name": "opencode", "capabilities": ["plan"], "healthy": True},
            {"name": "cursor", "capabilities": ["plan"], "healthy": False},
        ]
    )
    assert "Ready to use:" in text
    assert "opencode" in text
    assert "Not ready" in text
    assert "cursor" in text
    assert "ork connect" in text
    assert "role flags" in text or "claude-code" in text


def test_format_jobs_short_ids() -> None:
    row = JobRecord(
        job_id="abcdef12-3456-7890",
        status="completed",
        session_id="sess",
        path=__import__("pathlib").Path("."),
        mtime=1.0,
        warboss_request="Tiny greeting",
        validation_passed=True,
    )
    text = format_jobs([row])
    assert "Finished successfully" in text
    assert "abcdef12" in text
    assert "abcdef12-3456-7890" not in text


def test_format_job_result_timeline_and_logbook() -> None:
    from pathlib import Path
    from types import SimpleNamespace

    from orkestrator.skin import format_job_result

    job = SimpleNamespace(
        status=SimpleNamespace(value="completed"),
        validation_passed=True,
        id="abcdef12-3456",
        timeline=[{"event": "job.created"}, {"event": "boss_check"}],
        cancel_reason=None,
        artifacts={"plan.md": "x"},
        final_result="ok",
        error=None,
    )
    text = format_job_result(
        job,
        session_dir=Path("sess"),
        logbook=Path("sess/logbook"),
    )
    assert "Timeline events: 2" in text
    assert "Logbook:" in text
    assert "Quality check: passed" in text
    assert "ork export latest" in text


def test_cli_registry_flag_either_side() -> None:
    from orkestrator.cli import main

    assert main(["--registry", "mock", "crews", "--json"]) == 0
    assert main(["crews", "--registry", "mock", "--json"]) == 0


def test_cli_help_mentions_detected_not_selected() -> None:
    from orkestrator.cli import main
    import io
    from contextlib import redirect_stdout

    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            main(["--help"])
    except SystemExit as e:
        assert e.code == 0
    text = buf.getvalue()
    assert "Detected on PATH != selected" in text
    assert "ork connect" in text
