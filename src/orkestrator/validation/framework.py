"""Validation framework — interfaces, pipeline, structured results (EC-001B Stage 1)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from orkestrator.acp import AcpMessage
from orkestrator.state import Job


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    path: str = ""
    severity: str = "error"  # error | warning
    stage: str = ""


@dataclass
class ValidationResult:
    """Structured result. `.reasons` preserved for MVP callers."""

    ok: bool
    issues: list[ValidationIssue] = field(default_factory=list)
    stage: str = ""

    @property
    def reasons(self) -> list[str]:
        return [i.message for i in self.issues if i.severity == "error"]

    def merge(self, other: ValidationResult) -> ValidationResult:
        issues = list(self.issues) + list(other.issues)
        ok = self.ok and other.ok
        return ValidationResult(ok=ok, issues=issues, stage=other.stage or self.stage)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "stage": self.stage,
            "issues": [
                {
                    "code": i.code,
                    "message": i.message,
                    "path": i.path,
                    "severity": i.severity,
                    "stage": i.stage,
                }
                for i in self.issues
            ],
            "reasons": self.reasons,
        }


@dataclass
class ValidationContext:
    """Provider-neutral validation input. No vendor fields."""

    job: Job | None = None
    message: AcpMessage | None = None
    expected_role: str | None = None
    extras: dict[str, Any] = field(default_factory=dict)


class Validator(Protocol):
    name: str

    def validate(self, ctx: ValidationContext) -> ValidationResult: ...


class ValidatorRegistry:
    def __init__(self) -> None:
        self._items: dict[str, Validator] = {}

    def register(self, validator: Validator) -> None:
        self._items[validator.name] = validator

    def get(self, name: str) -> Validator | None:
        return self._items.get(name)

    def all(self) -> list[Validator]:
        return list(self._items.values())


class ValidationPipeline:
    """Runs validators in order. Fail-closed: any error severity fails ok."""

    def __init__(self, validators: list[Validator], *, stage: str = "") -> None:
        self.validators = list(validators)
        self.stage = stage

    def run(self, ctx: ValidationContext) -> ValidationResult:
        issues: list[ValidationIssue] = []
        for v in self.validators:
            part = v.validate(ctx)
            for issue in part.issues:
                issues.append(
                    ValidationIssue(
                        code=issue.code,
                        message=issue.message,
                        path=issue.path,
                        severity=issue.severity,
                        stage=issue.stage or v.name,
                    )
                )
        ok = not any(i.severity == "error" for i in issues)
        return ValidationResult(ok=ok, issues=issues, stage=self.stage)
