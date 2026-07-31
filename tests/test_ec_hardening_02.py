"""EC-HARDENING-02 — adversarial / gap tests for ADR phases."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.artifacts import ArtifactPathError, safe_artifact_path
from orkestrator.runtime import AdmissionError, OrkestratorRuntime
from orkestrator.state import Job, Mek, MekStatus, Mob


# --- ADR-SEC-01 ---


def test_sec01_correct_role_accepted(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    msg = AcpMessage(
        type=AcpType.MOB_CREATE,
        job_id=job.id,
        from_role="attacker",  # spoof ignored
        proposal=True,
        payload={"roles": ["planner", "developer", "reviewer"]},
    )
    rt.admit_proposal(job, msg, expected_role="foreman")
    assert job.mob is not None
    assert len(job.mob.meks) == 3
    rt.shutdown()


def test_sec01_missing_identity_rejected(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    msg = AcpMessage(
        type=AcpType.STATUS,
        job_id=job.id,
        from_role="foreman",
        proposal=True,
        payload={"text": "hi"},
    )
    with pytest.raises(AdmissionError, match="expected_role"):
        rt.admit_proposal(job, msg, expected_role="")
    with pytest.raises(AdmissionError, match="expected_role"):
        rt.admit_and_execute(job, msg)
    rt.shutdown()


# --- ADR-COMP-01 ---


def test_comp01_valid_completion_accepted(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    job.mob = Mob(meks=[Mek(role="planner")])
    msg = AcpMessage(
        type=AcpType.MEK_COMPLETE,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"role": "planner"},
    )
    rt.admit_proposal(job, msg, expected_role="mek:planner")
    assert job.mob.meks[0].status == MekStatus.COMPLETED
    rt.shutdown()


def test_comp01_duplicate_completion_idempotent(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    job.mob = Mob(meks=[Mek(role="planner", status=MekStatus.COMPLETED)])
    msg = AcpMessage(
        type=AcpType.MEK_COMPLETE,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"role": "planner"},
    )
    rt.admit_proposal(job, msg, expected_role="mek:planner")
    rt.admit_proposal(job, msg, expected_role="mek:planner")
    assert job.mob.meks[0].status == MekStatus.COMPLETED
    rt.shutdown()


# --- ADR-SEC-02 ---


def test_sec02_absolute_path_rejected(tmp_path: Path):
    arts = tmp_path / "artifacts"
    arts.mkdir()
    with pytest.raises(ArtifactPathError):
        safe_artifact_path(arts, "/tmp/evil.md")
    with pytest.raises(ArtifactPathError):
        safe_artifact_path(arts, r"C:\evil.md")


def test_sec02_valid_artifact(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    msg = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"name": "plan.md", "body": "# Plan\n"},
    )
    rt.admit_proposal(job, msg, expected_role="mek:planner")
    assert job.artifacts["plan.md"] == "# Plan\n"
    assert (rt.session_dir / "artifacts" / "plan.md").is_file()
    rt.shutdown()


def test_sec02_duplicate_artifact_name_rejected(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    first = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"name": "plan.md", "body": "one"},
    )
    rt.admit_proposal(job, first, expected_role="mek:planner")
    second = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"name": "plan.md", "body": "two"},
    )
    with pytest.raises(AdmissionError, match="duplicate artifact"):
        rt.admit_proposal(job, second, expected_role="mek:planner")
    assert job.artifacts["plan.md"] == "one"
    rt.shutdown()


# --- ADR-BUDGET-01 timeout ---


def test_budget_time_exhausted(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    job.budget.time_seconds = 1
    job.started_monotonic = time.monotonic() - 5
    with pytest.raises(AdmissionError, match="time budget"):
        rt._check_time_budget(job)
    rt.shutdown()


def test_budget_token_exhausted(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    job.budget.token = 10
    job.budget.context = 10_000
    msg = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"name": "plan.md", "body": "x" * 20},
    )
    with pytest.raises(AdmissionError, match="token budget"):
        rt.admit_proposal(job, msg, expected_role="mek:planner")
    rt.shutdown()


# --- ADR-LIFE-01 session isolation ---


def test_life01_session_isolation(tmp_path: Path):
    a = OrkestratorRuntime(tmp_path)
    b = OrkestratorRuntime(tmp_path)
    assert a.session_id != b.session_id
    assert a.session_dir != b.session_dir
    ja = a.run_job("a")
    jb = b.run_job("b")
    assert (a.session_dir / "jobs" / f"{ja.id}.json").exists()
    assert not (a.session_dir / "jobs" / f"{jb.id}.json").exists()
    assert (b.session_dir / "jobs" / f"{jb.id}.json").exists()
    a.shutdown()
    b.shutdown()


# --- ADR-VAL-01 regression hook ---


def test_val01_structured_revise_beats_text(tmp_path: Path):
    from orkestrator.validation.boss import run_boss_check

    job = Job(warboss_request="x")
    job.mob = Mob(
        meks=[
            Mek(role="planner", status=MekStatus.COMPLETED),
            Mek(role="developer", status=MekStatus.COMPLETED),
            Mek(role="reviewer", status=MekStatus.COMPLETED),
        ]
    )
    job.artifacts = {
        "plan.md": "p",
        "deliverable.md": "d",
        "review.md": "Verdict: ACCEPT\n",
    }
    job.reviewer_verdict = "REVISE"
    result = run_boss_check(job)
    assert result.ok is False
