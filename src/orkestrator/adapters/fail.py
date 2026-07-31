"""Failure proposals respecting Role Contracts (no kernel change)."""

from __future__ import annotations

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.adapters.base import AdapterContext, AdapterResult
from orkestrator.contracts import CONTRACTS_BY_NAME


def failure_result(ctx: AdapterContext, reason: str, *, crew: str) -> AdapterResult:
    """Return admissible failure signal. Prefer escalate when contract allows."""
    role_name = ctx.role.name
    contract = CONTRACTS_BY_NAME.get(role_name)
    from_role = "foreman" if role_name == "foreman" else f"mek:{role_name}"
    if contract and contract.allows("propose_escalate"):
        return AdapterResult(
            proposals=[
                AcpMessage(
                    type=AcpType.ESCALATE,
                    job_id=ctx.job_id,
                    from_role=from_role,
                    proposal=True,
                    payload={"reason": reason, "crew": crew},
                )
            ],
            notes=reason,
        )
    # Planner/Developer: escalate forbidden — empty proposals → runtime fails
    # on missing mek.complete (existing gate). Record reason in notes only.
    return AdapterResult(proposals=[], notes=reason)
