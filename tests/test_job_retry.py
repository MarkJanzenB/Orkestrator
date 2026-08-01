"""Job retry/resume — NEW Job from prior request (not mid-flight)."""

from __future__ import annotations

from pathlib import Path

from orkestrator.cli import main
from orkestrator.helpers import enable_practice_workshop
from orkestrator.tui import parse_line
from orkestrator.tui_intent import present_result


def test_parse_retry_slash() -> None:
    assert parse_line("/retry", want_json=False) == ["retry", "latest"]
    assert parse_line("/resume", want_json=False) == ["retry", "latest"]
    assert parse_line("/retry deadbeef", want_json=False) == ["retry", "deadbeef"]
    assert parse_line("retry latest", want_json=False) == ["retry", "latest"]


def test_retry_latest_runs_new_job(tmp_path: Path) -> None:
    enable_practice_workshop(tmp_path)
    assert (
        main(
            [
                "--workspace",
                str(tmp_path),
                "run",
                "Build a tiny greeting for retry test",
            ]
        )
        == 0
    )
    code = main(["--workspace", str(tmp_path), "retry", "latest"])
    assert code == 0
    # two jobs on disk
    jobs = list(tmp_path.glob("sessions/*/jobs/*.json"))
    jobs = [p for p in jobs if p.name != "index.json"]
    assert len(jobs) >= 2


def test_jobs_next_mentions_retry() -> None:
    text = present_result(["jobs"], 0, "No jobs yet.\n", "", want_json=False)
    assert "/retry" in text or "retry latest" in text
