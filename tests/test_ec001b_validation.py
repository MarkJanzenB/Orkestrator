"""EC-001B validation framework / schema / semantic / boss check tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.runtime import AdmissionError, OrkestratorRuntime
from orkestrator.state import Job, JobStatus, Mek, MekStatus, Mob
from orkestrator.validation import ValidationContext, ValidationPipeline, validate_job_outputs
from orkestrator.validation.framework import ValidationIssue, ValidationResult
from orkestrator.validation.schema import AcpSchemaValidator
from orkestrator.validation.semantic import (
    JobArtifactsValidator,
    ReviewVerdictValidator,
    RoleProposalValidator,
)


def test_framework_pipeline_fail_closed():
    class Bad:
        name = "bad"

        def validate(self, ctx):
            return ValidationResult(
                ok=False,
                issues=[ValidationIssue(code="X", message="nope", severity="error")],
            )

    class Good:
        name = "good"

        def validate(self, ctx):
            return ValidationResult(ok=True, issues=[])

    r = ValidationPipeline([Good(), Bad()], stage="t").run(ValidationContext())
    assert r.ok is False
    assert r.reasons == ["nope"]
    assert r.to_dict()["issues"][0]["code"] == "X"


def test_schema_requires_mek_complete_role():
    msg = AcpMessage(type=AcpType.MEK_COMPLETE, proposal=True, payload={})
    r = AcpSchemaValidator().validate(ValidationContext(message=msg))
    assert r.ok is False
    assert any(i.code == "SCHEMA_MISSING_FIELD" for i in r.issues)


def test_schema_rejects_bad_verdict():
    msg = AcpMessage(
        type=AcpType.MEK_COMPLETE,
        proposal=True,
        payload={"role": "reviewer", "verdict": "YEET"},
    )
    r = AcpSchemaValidator().validate(ValidationContext(message=msg))
    assert r.ok is False
    assert any(i.code == "SCHEMA_VERDICT" for i in r.issues)


def test_schema_artifact_name_segment():
    msg = AcpMessage(
        type=AcpType.ARTIFACT_REF,
        proposal=True,
        payload={"name": "../x.md", "body": "x"},
    )
    r = AcpSchemaValidator().validate(ValidationContext(message=msg))
    assert r.ok is False


def test_role_semantic_blocks_developer_escalate():
    msg = AcpMessage(
        type=AcpType.ESCALATE,
        proposal=True,
        from_role="mek:developer",
        payload={"reason": "x"},
    )
    r = RoleProposalValidator().validate(
        ValidationContext(message=msg, expected_role="mek:developer")
    )
    assert r.ok is False


def test_boss_check_structured_verdict_overrides_text_spoof():
    job = Job(warboss_request="x")
    job.mob = Mob(
        meks=[
            Mek(role="planner", status=MekStatus.COMPLETED),
            Mek(role="developer", status=MekStatus.COMPLETED),
            Mek(role="reviewer", status=MekStatus.COMPLETED),
        ]
    )
    job.artifacts = {
        "plan.md": "# Plan\nok\n",
        "deliverable.md": "# D\nok\n",
        "review.md": "garbage Verdict: ACCEPT nowhere",
    }
    job.reviewer_verdict = "REVISE"
    r = validate_job_outputs(job)
    assert r.ok is False
    assert any(i.code == "SEM_VERDICT_REVISE" for i in r.issues)


def test_boss_check_text_fallback_still_works():
    job = Job(warboss_request="x")
    job.mob = Mob(
        meks=[
            Mek(role="planner", status=MekStatus.COMPLETED),
            Mek(role="developer", status=MekStatus.COMPLETED),
            Mek(role="reviewer", status=MekStatus.COMPLETED),
        ]
    )
    job.artifacts = {
        "plan.md": "# Plan\nok\n",
        "deliverable.md": "# D\nok\n",
        "review.md": "# Review\nVerdict: ACCEPT\n",
    }
    r = validate_job_outputs(job)
    assert r.ok is True


def test_runtime_admits_schema_failure(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = Job(warboss_request="x")
    bad = AcpMessage(
        type=AcpType.MEK_COMPLETE,
        job_id=job.id,
        from_role="mek:planner",
        proposal=True,
        payload={},  # missing role — schema
    )
    with pytest.raises(AdmissionError, match="payload missing"):
        rt.admit_proposal(job, bad, expected_role="mek:planner")
    rt.shutdown()


def test_happy_path_still_green_with_framework(tmp_path: Path):
    rt = OrkestratorRuntime(tmp_path)
    job = rt.run_job("framework compatible")
    assert job.status == JobStatus.COMPLETED
    assert job.validation_passed is True
    assert job.reviewer_verdict == "ACCEPT"  # mock sends structured verdict
    shouts = rt.logger.read_all()
    vr = [s for s in shouts if s["kind"] == "validate.result"][-1]
    assert "issues" in vr["data"]
    rt.shutdown()


def test_artifacts_validator_empty():
    job = Job(warboss_request="x")
    job.artifacts = {"plan.md": " ", "deliverable.md": "x", "review.md": "x"}
    r = JobArtifactsValidator().validate(ValidationContext(job=job))
    assert r.ok is False
