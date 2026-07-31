"""Boss Check pipeline — framework-backed with text fallback (EC-001B Stage 4)."""

from __future__ import annotations

from orkestrator.state import Job
from orkestrator.validation.framework import ValidationContext, ValidationPipeline, ValidationResult
from orkestrator.validation.semantic import (
    JobArtifactsValidator,
    MobCompletionValidator,
    ReviewVerdictValidator,
)


def boss_check_pipeline() -> ValidationPipeline:
    return ValidationPipeline(
        [
            JobArtifactsValidator(),
            MobCompletionValidator(),
            ReviewVerdictValidator(),
        ],
        stage="boss_check",
    )


def run_boss_check(job: Job) -> ValidationResult:
    ctx = ValidationContext(
        job=job,
        extras={"reviewer_verdict": getattr(job, "reviewer_verdict", None)},
    )
    return boss_check_pipeline().run(ctx)
