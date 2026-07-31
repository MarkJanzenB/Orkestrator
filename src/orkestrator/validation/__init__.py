"""Semantic / Boss Check validation — EC-001B framework.

Backward compatible: `validate_job_outputs` + `ValidationResult.reasons`.
"""

from __future__ import annotations

from orkestrator.state import Job
from orkestrator.validation.boss import run_boss_check
from orkestrator.validation.framework import (
    ValidationContext,
    ValidationIssue,
    ValidationPipeline,
    ValidationResult,
    ValidatorRegistry,
)

__all__ = [
    "ValidationContext",
    "ValidationIssue",
    "ValidationPipeline",
    "ValidationResult",
    "ValidatorRegistry",
    "validate_job_outputs",
    "run_boss_check",
]


def validate_job_outputs(job: Job) -> ValidationResult:
    """Boss Check via validation framework (text fallback retained inside)."""
    return run_boss_check(job)
