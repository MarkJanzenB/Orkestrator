"""Admission-time validation pipeline (schema + role semantics)."""

from __future__ import annotations

from orkestrator.acp import AcpMessage
from orkestrator.state import Job
from orkestrator.validation.framework import ValidationContext, ValidationPipeline, ValidationResult
from orkestrator.validation.schema import AcpSchemaValidator
from orkestrator.validation.semantic import RoleProposalValidator


def admission_pipeline() -> ValidationPipeline:
    return ValidationPipeline(
        [AcpSchemaValidator(), RoleProposalValidator()],
        stage="admission",
    )


def validate_admission(
    job: Job, msg: AcpMessage, *, expected_role: str
) -> ValidationResult:
    return admission_pipeline().run(
        ValidationContext(job=job, message=msg, expected_role=expected_role)
    )
