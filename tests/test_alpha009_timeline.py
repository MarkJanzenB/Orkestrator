"""ALPHA-009 — Job timeline observability."""

from __future__ import annotations

import json
from pathlib import Path

from orkestrator.adapters.mocks import MockAlphaAdapter, default_registry
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.state import JobStatus


def _events(job) -> list[str]:
    return [e["event"] for e in job.timeline]


def test_successful_execution_timeline(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert job.status == JobStatus.COMPLETED
    events = _events(job)
    assert events[0] == "job.created"
    assert "foreman.start" in events
    assert "foreman.end" in events
    assert "planner.start" in events and "planner.end" in events
    assert "developer.start" in events and "developer.end" in events
    assert "reviewer.start" in events and "reviewer.end" in events
    assert "boss_check" in events
    assert events[-1] == "job.completed"
    # Metadata shape
    for entry in job.timeline:
        assert "ts" in entry and "stage" in entry and "event" in entry
    boss = next(e for e in job.timeline if e["event"] == "boss_check")
    assert boss["outcome"] == "pass"
    # Exposed via existing job JSON persist
    persisted = json.loads((rt.session_dir / "jobs" / f"{job.id}.json").read_text(encoding="utf-8"))
    assert [e["event"] for e in persisted["timeline"]] == events


def test_revise_timeline_entries(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("__REVISE_ONCE__ Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert job.status == JobStatus.COMPLETED
    events = _events(job)
    assert "revise" in events
    assert events.count("boss_check") >= 2
    revise = next(e for e in job.timeline if e["event"] == "revise")
    assert revise["outcome"] == "replan"
    assert revise["stage"] == "replan"
    # First boss_check should be revise, last pass
    boss_outcomes = [e["outcome"] for e in job.timeline if e["event"] == "boss_check"]
    assert boss_outcomes[0] == "revise"
    assert boss_outcomes[-1] == "pass"


def test_cancellation_timeline_entries(tmp_path: Path) -> None:
    adapters = default_registry()
    alpha = adapters["mock-alpha"]
    assert isinstance(alpha, MockAlphaAdapter)
    orig = alpha.run_role

    def run_role(ctx):
        result = orig(ctx)
        if ctx.role.name == "planner":
            rt.request_cancel(ctx.job_id, reason="mid_mek")
        return result

    alpha.run_role = run_role  # type: ignore[method-assign]
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=adapters)
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert job.status == JobStatus.CANCELLED
    events = _events(job)
    assert "job.created" in events
    assert "cancel.requested" in events
    assert events[-1] == "job.cancelled"
    assert "developer.start" not in events


def test_timeline_deterministic_ordering(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    a = rt.run_job("Build a hello-world CLI for the WarBoss")
    b = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert _events(a) == _events(b)
    expected = [
        "job.created",
        "foreman.start",
        "foreman.end",
        "planner.start",
        "planner.end",
        "developer.start",
        "developer.end",
        "reviewer.start",
        "reviewer.end",
        "boss_check",
        "job.completed",
    ]
    assert _events(a) == expected
    # Append order matches list index (monotonic chronology)
    for i in range(1, len(a.timeline)):
        assert a.timeline[i - 1]["event"] == expected[i - 1]
