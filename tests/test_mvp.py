"""MVP tests — architecture validation, not production coverage."""

from __future__ import annotations

from pathlib import Path

import pytest

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.adapters.mocks import MockAlphaAdapter, MockBetaAdapter, default_registry
from orkestrator.contracts import FOREMAN
from orkestrator.runtime import AdmissionError, OrkestratorRuntime
from orkestrator.state import JobStatus


def test_adapters_share_interface():
    a = MockAlphaAdapter()
    b = MockBetaAdapter()
    assert a.name != b.name
    assert set(a.capabilities) == set(b.capabilities)


def test_mvp_happy_path(tmp_path: Path):
    skins: list[str] = []
    rt = OrkestratorRuntime(
        tmp_path,
        foreman_crew="mock-alpha",
        role_crew_map={
            "planner": "mock-alpha",
            "developer": "mock-beta",
            "reviewer": "mock-alpha",
        },
        on_skin=skins.append,
    )
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()

    assert job.status == JobStatus.COMPLETED
    assert job.validation_passed is True
    assert "plan.md" in job.artifacts
    assert "deliverable.md" in job.artifacts
    assert "review.md" in job.artifacts
    assert job.mob is not None
    assert {m.role for m in job.mob.meks} == {"planner", "developer", "reviewer"}
    assert {m.crew for m in job.mob.meks} == {"mock-alpha", "mock-beta"}
    assert job.foreman_crew == "mock-alpha"

    shouts = rt.logger.read_all()
    kinds = [s["kind"] for s in shouts]
    assert "session.start" in kinds
    assert "acp.admit" in kinds
    assert "artifact.commit" in kinds
    assert "validate.result" in kinds
    assert "session.shutdown" in kinds
    assert (rt.session_dir / "job.json").exists()
    assert (rt.session_dir / "jobs" / f"{job.id}.json").exists()
    assert job.mob is not None and job.mob.dissolved is True
    assert "mob.destroy" in kinds
    assert "foreman.destroy" in kinds
    assert any("Orkestrator is ready" in s or "Team lead" in s for s in skins)


def test_foreman_swap_by_config(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path, foreman_crew="mock-beta")
    job = rt.run_job("Swap foreman crew")
    rt.shutdown()
    assert job.foreman_crew == "mock-beta"
    assert job.status == JobStatus.COMPLETED


def test_reject_illegal_foreman_proposal(tmp_path: Path):
    from orkestrator.state import Job

    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    bad = AcpMessage(
        type=AcpType.ARTIFACT_REF,  # foreman may not propose artifacts in MVP allow-list
        job_id=job.id,
        from_role="foreman",
        proposal=True,
        payload={"name": "secret.md", "body": "nope"},
    )
    with pytest.raises(AdmissionError):
        rt.admit_proposal(job, bad, expected_role="foreman")
    assert "secret.md" not in job.artifacts
    rt.shutdown()


def test_unhealthy_crew_fails_observably(tmp_path: Path):
    rt = OrkestratorRuntime(
        tmp_path,
        foreman_crew="mock-fail",
    )
    job = rt.run_job("Should fail health")
    rt.shutdown()
    assert job.status == JobStatus.FAILED
    assert job.error and "unhealthy" in job.error


def test_providers_never_in_registry_privilege():
    """No adapter is special-cased by name in capability routing helpers."""
    reg = default_registry()
    assert "mock-alpha" in reg and "mock-beta" in reg
    # Foreman contract forbids privileged actions
    assert not FOREMAN.allows("spawn_process")
    assert not FOREMAN.allows("write_state")
