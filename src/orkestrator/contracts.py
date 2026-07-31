"""Role contracts — behavior definitions enforced by the runtime."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class RoleContract:
    """Defines what a role may do. Providers execute roles; runtime enforces."""

    name: str
    mission: str
    responsibilities: tuple[str, ...]
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    allowed_actions: tuple[str, ...]
    forbidden_actions: tuple[str, ...]
    communication_format: str
    completion_criteria: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "mission": self.mission,
            "responsibilities": list(self.responsibilities),
            "inputs": list(self.inputs),
            "outputs": list(self.outputs),
            "allowed_actions": list(self.allowed_actions),
            "forbidden_actions": list(self.forbidden_actions),
            "communication_format": self.communication_format,
            "completion_criteria": list(self.completion_criteria),
        }

    def allows(self, action: str) -> bool:
        if action in self.forbidden_actions:
            return False
        return action in self.allowed_actions or action == "propose_acp"


# --- MVP built-in contracts ---

FOREMAN = RoleContract(
    name="foreman",
    mission="Propose a Mob and coordination plan for the Job. Never mutate runtime state.",
    responsibilities=(
        "Interpret WarBoss request at planning level",
        "Propose Mob composition",
        "Propose Mek spawn and assignment",
        "Propose validation when work is ready",
    ),
    inputs=("job_request", "available_crews", "budgets"),
    outputs=("acp_proposals",),
    allowed_actions=(
        "propose_mob_create",
        "propose_mek_spawn",
        "propose_mek_assign",
        "propose_validate",
        "propose_status",
        "propose_escalate",
        "propose_job_complete",
    ),
    forbidden_actions=(
        "spawn_process",
        "write_state",
        "skip_boss_check",
        "mutate_permissions",
        "execute_privileged",
    ),
    communication_format="ACP proposals only (JSON)",
    completion_criteria=("Mob proposed", "Assignments proposed", "Await runtime admission"),
)

PLANNER = RoleContract(
    name="planner",
    mission="Produce a short implementation plan for the Job.",
    responsibilities=("Break request into steps", "Define acceptance checks"),
    inputs=("job_request", "role_contract"),
    outputs=("plan_artifact",),
    allowed_actions=("propose_artifact", "propose_mek_complete", "propose_status"),
    forbidden_actions=("spawn_process", "write_state", "approve_job"),
    communication_format="ACP proposals + artifact text",
    completion_criteria=("Plan artifact produced",),
)

DEVELOPER = RoleContract(
    name="developer",
    mission="Produce the primary deliverable for the Job.",
    responsibilities=("Implement according to plan", "Emit artifact"),
    inputs=("job_request", "plan_artifact", "role_contract"),
    outputs=("deliverable_artifact",),
    allowed_actions=("propose_artifact", "propose_mek_complete", "propose_status"),
    forbidden_actions=("spawn_process", "write_state", "approve_job"),
    communication_format="ACP proposals + artifact text",
    completion_criteria=("Deliverable artifact produced",),
)

REVIEWER = RoleContract(
    name="reviewer",
    mission="Review plan and deliverable; emit review verdict.",
    responsibilities=("Check completeness", "Flag defects", "Recommend accept or revise"),
    inputs=("job_request", "plan_artifact", "deliverable_artifact", "role_contract"),
    outputs=("review_artifact",),
    allowed_actions=("propose_artifact", "propose_mek_complete", "propose_status", "propose_escalate"),
    forbidden_actions=("spawn_process", "write_state", "approve_job"),
    communication_format="ACP proposals + artifact text",
    completion_criteria=("Review artifact produced",),
)

MVP_MOB_ROLES: tuple[RoleContract, ...] = (PLANNER, DEVELOPER, REVIEWER)

CONTRACTS_BY_NAME: dict[str, RoleContract] = {
    c.name: c for c in (FOREMAN, PLANNER, DEVELOPER, REVIEWER)
}
