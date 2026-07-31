"""Role-aware semantic validation — evidence-based, provider-neutral (EC-001B Stage 3)."""

from __future__ import annotations

from orkestrator.acp import FOREMAN_ALLOWED_PROPOSALS, MEK_ALLOWED_PROPOSALS, AcpType
from orkestrator.contracts import CONTRACTS_BY_NAME, FOREMAN
from orkestrator.limits import REQUIRED_MOB_ROLES
from orkestrator.validation.framework import (
    ValidationContext,
    ValidationIssue,
    ValidationResult,
)


def _action_for(t: AcpType) -> str:
    return {
        AcpType.MOB_CREATE: "propose_mob_create",
        AcpType.MEK_SPAWN: "propose_mek_spawn",
        AcpType.MEK_ASSIGN: "propose_mek_assign",
        AcpType.VALIDATE_REQUEST: "propose_validate",
        AcpType.STATUS: "propose_status",
        AcpType.ESCALATE: "propose_escalate",
        AcpType.JOB_COMPLETE: "propose_job_complete",
        AcpType.ARTIFACT_REF: "propose_artifact",
        AcpType.MEK_COMPLETE: "propose_mek_complete",
    }.get(t, "propose_acp")


class RoleProposalValidator:
    """Proposal legality vs Role Contracts + ACP allow-lists (XC/PC evidence)."""

    name = "role_proposal"

    def validate(self, ctx: ValidationContext) -> ValidationResult:
        msg = ctx.message
        role = ctx.expected_role or (msg.from_role if msg else None)
        if msg is None or not role:
            return ValidationResult(
                ok=False,
                issues=[
                    ValidationIssue(
                        code="SEM_NO_ROLE",
                        message="role proposal validation requires message and role",
                        stage=self.name,
                    )
                ],
                stage=self.name,
            )
        issues: list[ValidationIssue] = []
        if role == "foreman":
            if msg.type not in FOREMAN_ALLOWED_PROPOSALS:
                issues.append(
                    ValidationIssue(
                        code="SEM_ROLE_ACP",
                        message=f"foreman may not propose {msg.type.value}",
                        stage=self.name,
                    )
                )
            if not FOREMAN.allows(_action_for(msg.type)):
                issues.append(
                    ValidationIssue(
                        code="SEM_ROLE_CONTRACT",
                        message=f"foreman contract forbids {msg.type.value}",
                        stage=self.name,
                    )
                )
        elif role.startswith("mek:"):
            if msg.type not in MEK_ALLOWED_PROPOSALS:
                issues.append(
                    ValidationIssue(
                        code="SEM_ROLE_ACP",
                        message=f"mek may not propose {msg.type.value}",
                        stage=self.name,
                    )
                )
            mek_role = role.split(":", 1)[1]
            contract = CONTRACTS_BY_NAME.get(mek_role)
            if contract is None:
                issues.append(
                    ValidationIssue(
                        code="SEM_UNKNOWN_ROLE",
                        message=f"unknown mek role {mek_role}",
                        stage=self.name,
                    )
                )
            else:
                if not contract.allows(_action_for(msg.type)):
                    issues.append(
                        ValidationIssue(
                            code="SEM_ROLE_CONTRACT",
                            message=f"contract {mek_role} forbids {msg.type.value}",
                            stage=self.name,
                        )
                    )
                if msg.type == AcpType.MEK_COMPLETE:
                    payload_role = msg.payload.get("role")
                    if payload_role != mek_role:
                        issues.append(
                            ValidationIssue(
                                code="SEM_COMPLETE_BIND",
                                message="mek.complete role must match from_role (ADR-COMP-01)",
                                path="payload.role",
                                stage=self.name,
                            )
                        )
        else:
            issues.append(
                ValidationIssue(
                    code="SEM_UNKNOWN_PROPOSER",
                    message=f"unknown proposer {role}",
                    stage=self.name,
                )
            )
        return ValidationResult(
            ok=not any(i.severity == "error" for i in issues),
            issues=issues,
            stage=self.name,
        )


class JobArtifactsValidator:
    """Required MVP artifacts present (XC-ART-5 / Boss Check evidence)."""

    name = "job_artifacts"
    required = ("plan.md", "deliverable.md", "review.md")

    def validate(self, ctx: ValidationContext) -> ValidationResult:
        job = ctx.job
        if job is None:
            return ValidationResult(
                ok=False,
                issues=[
                    ValidationIssue(
                        code="SEM_NO_JOB",
                        message="job artifacts validation requires job",
                        stage=self.name,
                    )
                ],
                stage=self.name,
            )
        issues = []
        for name in self.required:
            if name not in job.artifacts:
                issues.append(
                    ValidationIssue(
                        code="SEM_MISSING_ARTIFACT",
                        message=f"missing artifact: {name}",
                        path=name,
                        stage=self.name,
                    )
                )
            elif not isinstance(job.artifacts[name], str) or not job.artifacts[name].strip():
                issues.append(
                    ValidationIssue(
                        code="SEM_EMPTY_ARTIFACT",
                        message=f"artifact empty: {name}",
                        path=name,
                        stage=self.name,
                    )
                )
        return ValidationResult(
            ok=not issues,
            issues=issues,
            stage=self.name,
        )


class MobCompletionValidator:
    """Mob exists with required roles; Meks completed (XC completion semantics)."""

    name = "mob_completion"

    def validate(self, ctx: ValidationContext) -> ValidationResult:
        job = ctx.job
        if job is None:
            return ValidationResult(
                ok=False,
                issues=[
                    ValidationIssue(
                        code="SEM_NO_JOB",
                        message="mob completion validation requires job",
                        stage=self.name,
                    )
                ],
                stage=self.name,
            )
        issues: list[ValidationIssue] = []
        if job.mob is None:
            issues.append(
                ValidationIssue(code="SEM_NO_MOB", message="no mob", stage=self.name)
            )
        else:
            roles = {m.role for m in job.mob.meks}
            if roles != REQUIRED_MOB_ROLES:
                issues.append(
                    ValidationIssue(
                        code="SEM_MOB_ROLES",
                        message=f"mob roles must be {sorted(REQUIRED_MOB_ROLES)}; got {sorted(roles)}",
                        stage=self.name,
                    )
                )
            from orkestrator.state import MekStatus

            for m in job.mob.meks:
                if m.status != MekStatus.COMPLETED:
                    issues.append(
                        ValidationIssue(
                            code="SEM_MEK_INCOMPLETE",
                            message=f"mek {m.role} not completed (status={m.status.value})",
                            path=m.role,
                            stage=self.name,
                        )
                    )
        return ValidationResult(ok=not issues, issues=issues, stage=self.name)


class ReviewVerdictValidator:
    """
    Structured verdict preferred (ADR-VAL-01); text Verdict: ACCEPT fallback.
    Evidence: EC-001A text spoof residual — structured wins when present.
    """

    name = "review_verdict"

    def validate(self, ctx: ValidationContext) -> ValidationResult:
        job = ctx.job
        if job is None:
            return ValidationResult(
                ok=False,
                issues=[
                    ValidationIssue(
                        code="SEM_NO_JOB",
                        message="review verdict validation requires job",
                        stage=self.name,
                    )
                ],
                stage=self.name,
            )
        # Structured: look at extras or scan mek reviewer completion in extras
        structured = ctx.extras.get("reviewer_verdict")
        if structured in ("ACCEPT", "REVISE"):
            if structured == "ACCEPT":
                return ValidationResult(ok=True, issues=[], stage=self.name)
            return ValidationResult(
                ok=False,
                issues=[
                    ValidationIssue(
                        code="SEM_VERDICT_REVISE",
                        message="reviewer verdict REVISE",
                        stage=self.name,
                    )
                ],
                stage=self.name,
            )

        review = job.artifacts.get("review.md", "")
        if "Verdict: ACCEPT" in review:
            return ValidationResult(ok=True, issues=[], stage=self.name)
        return ValidationResult(
            ok=False,
            issues=[
                ValidationIssue(
                    code="SEM_VERDICT_TEXT",
                    message="reviewer did not ACCEPT",
                    path="review.md",
                    stage=self.name,
                )
            ],
            stage=self.name,
        )
