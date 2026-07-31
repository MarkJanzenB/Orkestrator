"""ALPHA-007 — bounded REVISE → Foreman replan under Budget.retry."""

from __future__ import annotations

from pathlib import Path

from orkestrator.adapters.mocks import default_registry
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.state import JobStatus
from orkestrator.validation.framework import ValidationIssue, ValidationResult


def test_revise_once_replans_then_completes(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("__REVISE_ONCE__ Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert job.status == JobStatus.COMPLETED
    assert job.validation_passed is True
    assert job.reviewer_verdict == "ACCEPT"
    assert job.budget.retries_used == 1


def test_always_revise_exhausts_retry_and_fails(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("__ALWAYS_REVISE__ never accept")
    rt.shutdown()
    assert job.status == JobStatus.FAILED
    assert job.validation_passed is False
    assert job.reviewer_verdict == "REVISE"
    assert job.budget.retries_used == job.budget.retry
    assert job.error and "REVISE" in job.error


def test_should_replan_only_for_revise_verdict(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    from orkestrator.state import Job

    job = Job(warboss_request="x")
    job.reviewer_verdict = "REVISE"
    ok_revise = ValidationResult(
        ok=False,
        issues=[ValidationIssue(code="SEM_VERDICT_REVISE", message="reviewer verdict REVISE")],
        stage="boss_check",
    )
    assert rt._should_replan(job, ok_revise) is True

    job2 = Job(warboss_request="x")
    job2.reviewer_verdict = None
    other = ValidationResult(
        ok=False,
        issues=[ValidationIssue(code="SEM_MISSING_ARTIFACT", message="no plan.md")],
        stage="boss_check",
    )
    assert rt._should_replan(job2, other) is False
    rt.shutdown()
