"""ACP — Agent Communication Protocol (MVP).

Control messages only. Content lives in artifacts / Logbook refs.
Providers propose ACP; runtime validates and executes.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4


class AcpType(str, Enum):
    JOB_CREATE = "job.create"
    JOB_COMPLETE = "job.complete"
    FOREMAN_LAUNCH = "foreman.launch"
    FOREMAN_DESTROY = "foreman.destroy"
    MOB_CREATE = "mob.create"
    MEK_SPAWN = "mek.spawn"
    MEK_ASSIGN = "mek.assign"
    MEK_COMPLETE = "mek.complete"
    ARTIFACT_REF = "artifact.ref"
    VALIDATE_REQUEST = "validate.request"
    VALIDATE_RESULT = "validate.result"
    ESCALATE = "escalate"
    STATUS = "status"
    SHUTDOWN = "shutdown"


@dataclass(frozen=True)
class AcpMessage:
    type: AcpType
    payload: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    job_id: str | None = None
    from_role: str | None = None  # e.g. foreman, mek:planner, runtime
    proposal: bool = False  # True = untrusted proposal awaiting admission

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["type"] = self.type.value
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AcpMessage:
        return cls(
            type=AcpType(data["type"]),
            payload=dict(data.get("payload") or {}),
            id=data.get("id") or str(uuid4()),
            job_id=data.get("job_id"),
            from_role=data.get("from_role"),
            proposal=bool(data.get("proposal", False)),
        )


# Proposal types the Foreman may emit (MVP allow-list)
FOREMAN_ALLOWED_PROPOSALS: frozenset[AcpType] = frozenset(
    {
        AcpType.MOB_CREATE,
        AcpType.MEK_SPAWN,
        AcpType.MEK_ASSIGN,
        AcpType.VALIDATE_REQUEST,
        AcpType.STATUS,
        AcpType.ESCALATE,
        AcpType.JOB_COMPLETE,
    }
)

# Mek proposals (workers report completion / artifacts)
MEK_ALLOWED_PROPOSALS: frozenset[AcpType] = frozenset(
    {
        AcpType.ARTIFACT_REF,
        AcpType.MEK_COMPLETE,
        AcpType.STATUS,
        AcpType.ESCALATE,
    }
)
