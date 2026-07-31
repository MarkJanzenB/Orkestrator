"""Job / Mob / Mek state — runtime is sole writer."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4


class JobStatus(str, Enum):
    DRAFT = "draft"
    PLANNED = "planned"
    EXECUTING = "executing"
    WAITING_REVIEW = "waiting_review"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLING = "cancelling"
    CANCELLED = "cancelled"
    SHUTDOWN = "shutdown"


class MekStatus(str, Enum):
    PROPOSED = "proposed"
    ASSIGNED = "assigned"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Budget:
    retry: int = 2
    token: int = 50_000
    time_seconds: int = 120
    context: int = 32_000

    retries_used: int = 0
    tokens_used: int = 0
    context_used: int = 0

    def retry_ok(self) -> bool:
        return self.retries_used < self.retry

    def consume_retry(self) -> None:
        self.retries_used += 1

    def accept_bytes(self, nbytes: int) -> None:
        """Charge token + context meters (UTF-8 byte proxy). Raises ValueError if exceeded."""
        if self.tokens_used + nbytes > self.token:
            raise ValueError("token budget exhausted")
        if self.context_used + nbytes > self.context:
            raise ValueError("context budget exhausted")
        self.tokens_used += nbytes
        self.context_used += nbytes

    def to_dict(self) -> dict[str, Any]:
        return {
            "retry": self.retry,
            "token": self.token,
            "time_seconds": self.time_seconds,
            "context": self.context,
            "retries_used": self.retries_used,
            "tokens_used": self.tokens_used,
            "context_used": self.context_used,
            # ponytail: phase-boundary wall-clock only (no mid-adapter preempt); upgrade = adapter-polled cancel
            "time_enforced": True,
        }


@dataclass
class Mek:
    role: str
    id: str = field(default_factory=lambda: str(uuid4()))
    crew: str | None = None
    status: MekStatus = MekStatus.PROPOSED
    artifact_names: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "role": self.role,
            "crew": self.crew,
            "status": self.status.value,
            "artifact_names": list(self.artifact_names),
        }


@dataclass
class Mob:
    id: str = field(default_factory=lambda: str(uuid4()))
    meks: list[Mek] = field(default_factory=list)
    dissolved: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "meks": [m.to_dict() for m in self.meks],
            "dissolved": self.dissolved,
        }


@dataclass
class Job:
    warboss_request: str
    id: str = field(default_factory=lambda: str(uuid4()))
    status: JobStatus = JobStatus.DRAFT
    mob: Mob | None = None
    foreman_crew: str | None = None
    artifacts: dict[str, str] = field(default_factory=dict)
    budget: Budget = field(default_factory=Budget)
    validation_passed: bool | None = None
    final_result: str | None = None
    error: str | None = None
    reviewer_verdict: str | None = None  # structured ADR-VAL-01 when mek.complete carries verdict
    started_monotonic: float | None = None  # runtime wall-clock; not persisted
    cancel_requested: bool = False
    cancel_reason: str | None = None
    cancel_stage: str | None = None
    timeline: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "warboss_request": self.warboss_request,
            "status": self.status.value,
            "foreman_crew": self.foreman_crew,
            "mob": self.mob.to_dict() if self.mob else None,
            "artifacts": dict(self.artifacts),
            "budget": self.budget.to_dict(),
            "validation_passed": self.validation_passed,
            "final_result": self.final_result,
            "error": self.error,
            "reviewer_verdict": self.reviewer_verdict,
            "cancel_requested": self.cancel_requested,
            "cancel_reason": self.cancel_reason,
            "cancel_stage": self.cancel_stage,
            "retries_used": self.budget.retries_used,
            "timeline": list(self.timeline),
        }
