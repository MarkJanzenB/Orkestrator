"""Provider adapter interface — single contract for all Crews."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from orkestrator.acp import AcpMessage
from orkestrator.contracts import RoleContract


@dataclass
class AdapterContext:
    """Everything a provider may see. No privileged mutation handles."""

    job_id: str
    role: RoleContract
    warboss_request: str
    artifacts: dict[str, str] = field(default_factory=dict)
    available_crews: tuple[str, ...] = ()
    extras: dict[str, Any] = field(default_factory=dict)


@dataclass
class AdapterResult:
    """Provider returns proposals and optional artifact text — never commits state."""

    proposals: list[AcpMessage]
    artifact_name: str | None = None
    artifact_body: str | None = None
    notes: str = ""


class ProviderAdapter(ABC):
    """Crew adapter. Interchangeable. No provider-specific privileges in runtime."""

    name: str
    capabilities: tuple[str, ...]

    @abstractmethod
    def health(self) -> bool:
        """True if crew can accept work."""

    @abstractmethod
    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        """Execute a role contract. Must only return proposals + content."""
