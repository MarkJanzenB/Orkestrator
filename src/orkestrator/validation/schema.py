"""ACP schema validation — structure only, no semantics (EC-001B Stage 2)."""

from __future__ import annotations

from typing import Any

from orkestrator.acp import AcpType
from orkestrator.validation.framework import (
    ValidationContext,
    ValidationIssue,
    ValidationResult,
)

_KNOWN = {t.value: t for t in AcpType}

# Required payload keys by type (evidence: ACP usage + XC/PC). Empty = no required keys.
_REQUIRED_PAYLOAD: dict[AcpType, tuple[str, ...]] = {
    AcpType.MOB_CREATE: (),  # roles optional (runtime default)
    AcpType.MEK_SPAWN: ("role",),
    AcpType.MEK_ASSIGN: ("mek_id", "role", "crew"),
    AcpType.MEK_COMPLETE: ("role",),
    AcpType.ARTIFACT_REF: ("name",),
    AcpType.VALIDATE_REQUEST: (),
    AcpType.VALIDATE_RESULT: ("ok",),
    AcpType.ESCALATE: (),
    AcpType.STATUS: (),
    AcpType.JOB_COMPLETE: (),
    AcpType.FOREMAN_LAUNCH: (),
    AcpType.FOREMAN_DESTROY: (),
    AcpType.JOB_CREATE: (),
    AcpType.SHUTDOWN: (),
}


class AcpSchemaValidator:
    """Structural ACP envelope checks — provider-neutral."""

    name = "acp_schema"

    def validate(self, ctx: ValidationContext) -> ValidationResult:
        msg = ctx.message
        if msg is None:
            return ValidationResult(
                ok=False,
                issues=[
                    ValidationIssue(
                        code="SCHEMA_NO_MESSAGE",
                        message="no ACP message in validation context",
                        stage=self.name,
                    )
                ],
                stage=self.name,
            )
        issues: list[ValidationIssue] = []

        if not isinstance(msg.type, AcpType):
            issues.append(
                ValidationIssue(
                    code="SCHEMA_TYPE",
                    message="message.type must be AcpType",
                    path="type",
                    stage=self.name,
                )
            )
            return ValidationResult(ok=False, issues=issues, stage=self.name)

        if msg.type.value not in _KNOWN:
            issues.append(
                ValidationIssue(
                    code="SCHEMA_UNKNOWN_TYPE",
                    message=f"unknown ACP type {msg.type}",
                    path="type",
                    stage=self.name,
                )
            )

        if not isinstance(msg.payload, dict):
            issues.append(
                ValidationIssue(
                    code="SCHEMA_PAYLOAD_TYPE",
                    message="payload must be a dict",
                    path="payload",
                    stage=self.name,
                )
            )
            return ValidationResult(ok=False, issues=issues, stage=self.name)

        for key in _REQUIRED_PAYLOAD.get(msg.type, ()):
            if key not in msg.payload:
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_MISSING_FIELD",
                        message=f"payload missing required field '{key}' for {msg.type.value}",
                        path=f"payload.{key}",
                        stage=self.name,
                    )
                )

        # Type-specific structural checks
        if msg.type == AcpType.ARTIFACT_REF:
            name = msg.payload.get("name")
            if name is not None and not isinstance(name, str):
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_FIELD_TYPE",
                        message="artifact.ref name must be str",
                        path="payload.name",
                        stage=self.name,
                    )
                )
            body = msg.payload.get("body")
            if body is not None and not isinstance(body, str):
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_FIELD_TYPE",
                        message="artifact.ref body must be str when present",
                        path="payload.body",
                        stage=self.name,
                    )
                )
            if isinstance(name, str) and ("/" in name or "\\" in name or name in (".", "..")):
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_ARTIFACT_NAME",
                        message="artifact name must be a single path segment",
                        path="payload.name",
                        stage=self.name,
                    )
                )

        if msg.type == AcpType.MEK_COMPLETE:
            role = msg.payload.get("role")
            if role is not None and not isinstance(role, str):
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_FIELD_TYPE",
                        message="mek.complete role must be str",
                        path="payload.role",
                        stage=self.name,
                    )
                )
            verdict = msg.payload.get("verdict")
            if verdict is not None:
                if not isinstance(verdict, str) or verdict not in ("ACCEPT", "REVISE"):
                    issues.append(
                        ValidationIssue(
                            code="SCHEMA_VERDICT",
                            message="mek.complete verdict must be ACCEPT|REVISE when present",
                            path="payload.verdict",
                            stage=self.name,
                        )
                    )

        if msg.type == AcpType.MOB_CREATE:
            roles = msg.payload.get("roles")
            if roles is not None and not isinstance(roles, list):
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_FIELD_TYPE",
                        message="mob.create roles must be a list when present",
                        path="payload.roles",
                        stage=self.name,
                    )
                )
            elif isinstance(roles, list) and not all(isinstance(r, str) for r in roles):
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_FIELD_TYPE",
                        message="mob.create roles entries must be str",
                        path="payload.roles",
                        stage=self.name,
                    )
                )

        if msg.type == AcpType.VALIDATE_RESULT:
            ok = msg.payload.get("ok")
            if ok is not None and not isinstance(ok, bool):
                issues.append(
                    ValidationIssue(
                        code="SCHEMA_FIELD_TYPE",
                        message="validate.result ok must be bool",
                        path="payload.ok",
                        stage=self.name,
                    )
                )

        ok = not any(i.severity == "error" for i in issues)
        return ValidationResult(ok=ok, issues=issues, stage=self.name)


def schema_issues_as_admission_error(result: ValidationResult) -> str:
    return "; ".join(result.reasons) if result.reasons else "schema validation failed"
