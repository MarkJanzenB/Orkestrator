"""Hardening regression tests — Critical/High findings from validation."""

from __future__ import annotations

from pathlib import Path

import pytest

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter
from orkestrator.adapters.mocks import MockAlphaAdapter, default_registry
from orkestrator.artifacts import ArtifactPathError, safe_artifact_path
from orkestrator.contracts import FOREMAN, PLANNER
from orkestrator.limits import MAX_ARTIFACT_BYTES, MAX_FOREMAN_PROPOSALS
from orkestrator.runtime import AdmissionError, OrkestratorRuntime
from orkestrator.state import Job, JobStatus, Mek, MekStatus, Mob


# --- SEC-01 identity binding ---


def test_sec01_spoofed_foreman_role_ignored(tmp_path: Path):
    """Planner-tagged execution cannot get MOB_CREATE even if message claims foreman."""
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    spoof = AcpMessage(
        type=AcpType.MOB_CREATE,
        job_id=job.id,
        from_role="foreman",  # claim
        proposal=True,
        payload={"roles": ["planner", "developer", "reviewer"]},
    )
    with pytest.raises(AdmissionError):
        # Bound as mek:planner — cannot create mob
        rt.admit_proposal(job, spoof, expected_role="mek:planner")
    assert job.mob is None
    rt.shutdown()


def test_sec01_forged_runtime_via_admit_and_execute_rejected(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    forged = AcpMessage(
        type=AcpType.VALIDATE_RESULT,
        job_id=job.id,
        from_role="runtime",
        proposal=False,
        payload={"ok": True},
    )
    with pytest.raises(AdmissionError, match="runtime commit path"):
        rt.admit_and_execute(job, forged)
    rt.shutdown()


def test_sec04_runtime_commit_requires_runtime_role(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    with pytest.raises(AdmissionError):
        rt._runtime_commit(
            job,
            AcpMessage(
                type=AcpType.STATUS,
                job_id=job.id,
                from_role="foreman",
                proposal=False,
                payload={},
            ),
        )
    rt.shutdown()


# --- ST-01 / SEC-02 path traversal ---


def test_st01_path_traversal_rejected(tmp_path: Path):
    arts = tmp_path / "artifacts"
    arts.mkdir()
    with pytest.raises(ArtifactPathError):
        safe_artifact_path(arts, "../../../evil.md")
    with pytest.raises(ArtifactPathError):
        safe_artifact_path(arts, "sub/evil.md")


def test_st01_traversal_via_admit(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    bad = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"name": "../evil.md", "body": "pwn"},
    )
    with pytest.raises(AdmissionError):
        rt.admit_proposal(job, bad, expected_role="mek:planner")
    assert not list((rt.session_dir / "artifacts").glob("evil.md"))
    # ensure nothing escaped session
    assert not (tmp_path / "evil.md").exists()
    rt.shutdown()


# --- SEC-03 size ---


def test_sec03_oversized_artifact_rejected(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    body = "x" * (MAX_ARTIFACT_BYTES + 1)
    msg = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"name": "big.md", "body": body},
    )
    with pytest.raises(AdmissionError, match="MAX_ARTIFACT_BYTES"):
        rt.admit_proposal(job, msg, expected_role="mek:planner")
    rt.shutdown()


# --- SEC-05 / COMP-01 ---


def test_sec05_cross_role_mek_complete_rejected(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    job.mob = Mob(
        meks=[
            Mek(role="planner"),
            Mek(role="developer"),
        ]
    )
    msg = AcpMessage(
        type=AcpType.MEK_COMPLETE,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"role": "developer"},  # mismatch
    )
    with pytest.raises(AdmissionError, match="must match"):
        rt.admit_proposal(job, msg, expected_role="mek:planner")
    rt.shutdown()


# --- MS-01 budgets ---


def test_ms01_context_budget_enforced(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    job.budget.context = 100
    job.budget.token = 10_000
    msg = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={"name": "plan.md", "body": "y" * 150},
    )
    with pytest.raises(AdmissionError, match="context budget"):
        rt.admit_proposal(job, msg, expected_role="mek:planner")
    rt.shutdown()


def test_ms02_foreman_proposal_cap(tmp_path: Path):
    class FloodForeman(ProviderAdapter):
        name = "flood"
        capabilities = ("foreman", "plan", "code", "review")

        def health(self) -> bool:
            return True

        def run_role(self, ctx: AdapterContext) -> AdapterResult:
            if ctx.role.name != "foreman":
                return MockAlphaAdapter().run_role(ctx)
            props = [
                AcpMessage(
                    type=AcpType.STATUS,
                    job_id=ctx.job_id,
                    from_role="foreman",
                    proposal=True,
                    payload={"text": str(i)},
                )
                for i in range(MAX_FOREMAN_PROPOSALS + 5)
            ]
            return AdapterResult(proposals=props)

    reg = default_registry()
    reg["flood"] = FloodForeman()
    rt = OrkestratorRuntime(tmp_path, adapters=reg, foreman_crew="flood")
    job = rt.run_job("flood")
    assert job.status == JobStatus.FAILED
    assert job.error and "proposal cap" in job.error
    rt.shutdown()


# --- ST-02 persistence ---


def test_st02_multi_job_persistence(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    j1 = rt.run_job("first")
    j2 = rt.run_job("second")
    assert j1.status == JobStatus.COMPLETED
    assert j2.status == JobStatus.COMPLETED
    p1 = rt.session_dir / "jobs" / f"{j1.id}.json"
    p2 = rt.session_dir / "jobs" / f"{j2.id}.json"
    assert p1.exists() and p2.exists()
    index = (rt.session_dir / "jobs" / "index.json").read_text(encoding="utf-8")
    assert j1.id in index and j2.id in index
    rt.shutdown()


# --- ST-03 / ST-04 / ST-05 lifecycle ---


def test_st04_st05_mob_dissolve_and_foreman_destroy(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = rt.run_job("lifecycle")
    assert job.mob is not None
    assert job.mob.dissolved is True
    kinds = [s["kind"] for s in rt.logger.read_all()]
    assert "mob.destroy" in kinds
    assert "foreman.destroy" in kinds
    rt.shutdown()


def test_st03_partial_failure_marks_meks_failed(tmp_path: Path):
    class BoomDev(ProviderAdapter):
        name = "boom"
        capabilities = ("code", "plan", "review", "foreman")

        def health(self) -> bool:
            return True

        def run_role(self, ctx: AdapterContext) -> AdapterResult:
            if ctx.role.name == "developer":
                raise RuntimeError("boom")
            return MockAlphaAdapter().run_role(ctx)

    reg = default_registry()
    reg["boom"] = BoomDev()
    rt = OrkestratorRuntime(
        tmp_path,
        adapters=reg,
        role_crew_map={"planner": "mock-alpha", "developer": "boom", "reviewer": "mock-alpha"},
    )
    job = rt.run_job("partial")
    assert job.status == JobStatus.FAILED
    assert job.mob is not None
    by = {m.role: m.status for m in job.mob.meks}
    assert by["planner"] == MekStatus.COMPLETED
    assert by["developer"] == MekStatus.FAILED
    assert by["reviewer"] == MekStatus.FAILED  # never started -> marked failed
    assert job.mob.dissolved is True
    rt.shutdown()


def test_st08_no_force_complete(tmp_path: Path):
    class NoComplete(ProviderAdapter):
        name = "nocomp"
        capabilities = ("plan", "code", "review", "foreman")

        def health(self) -> bool:
            return True

        def run_role(self, ctx: AdapterContext) -> AdapterResult:
            if ctx.role.name == "planner":
                return AdapterResult(
                    proposals=[
                        AcpMessage(
                            type=AcpType.ARTIFACT_REF,
                            job_id=ctx.job_id,
                            from_role="mek:planner",
                            proposal=True,
                            payload={"name": "plan.md"},
                        )
                    ],
                    artifact_name="plan.md",
                    artifact_body="# Plan\n",
                )
            return MockAlphaAdapter().run_role(ctx)

    reg = default_registry()
    reg["nocomp"] = NoComplete()
    rt = OrkestratorRuntime(
        tmp_path,
        adapters=reg,
        role_crew_map={"planner": "nocomp", "developer": "mock-alpha", "reviewer": "mock-alpha"},
    )
    job = rt.run_job("no complete")
    assert job.status == JobStatus.FAILED
    assert job.error and "did not propose mek.complete" in job.error
    rt.shutdown()


def test_st09_second_mob_create_rejected(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    first = AcpMessage(
        type=AcpType.MOB_CREATE,
        job_id=job.id,
        from_role="foreman",
        proposal=True,
        payload={"roles": ["planner", "developer", "reviewer"]},
    )
    rt.admit_proposal(job, first, expected_role="foreman")
    second = AcpMessage(
        type=AcpType.MOB_CREATE,
        job_id=job.id,
        from_role="foreman",
        proposal=True,
        payload={"roles": ["planner"]},
    )
    with pytest.raises(AdmissionError, match="already exists"):
        rt.admit_proposal(job, second, expected_role="foreman")
    assert len(job.mob.meks) == 3
    rt.shutdown()


def test_ms03_extra_mob_role_rejected(tmp_path: Path):
    class ExtraMob(ProviderAdapter):
        name = "extra"
        capabilities = ("foreman", "plan", "code", "review")

        def health(self) -> bool:
            return True

        def run_role(self, ctx: AdapterContext) -> AdapterResult:
            if ctx.role.name != "foreman":
                return MockAlphaAdapter().run_role(ctx)
            return AdapterResult(
                proposals=[
                    AcpMessage(
                        type=AcpType.MOB_CREATE,
                        job_id=ctx.job_id,
                        from_role="foreman",
                        proposal=True,
                        payload={
                            "roles": ["planner", "developer", "reviewer", "architect"],
                        },
                    )
                ]
            )

    reg = default_registry()
    reg["extra"] = ExtraMob()
    rt = OrkestratorRuntime(tmp_path, adapters=reg, foreman_crew="extra")
    job = rt.run_job("extra role")
    assert job.status == JobStatus.FAILED
    assert job.error and "exactly" in job.error
    rt.shutdown()


def test_happy_path_still_green(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = rt.run_job("still works")
    assert job.status == JobStatus.COMPLETED
    assert (rt.session_dir / "jobs" / f"{job.id}.json").exists()
    rt.shutdown()


def test_reject_illegal_foreman_still_works(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    bad = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        job_id=job.id,
        from_role="foreman",
        proposal=True,
        payload={"name": "secret.md", "body": "nope"},
    )
    with pytest.raises(AdmissionError):
        rt.admit_proposal(job, bad, expected_role="foreman")
    rt.shutdown()
