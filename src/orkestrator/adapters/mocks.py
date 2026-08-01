"""Example / mock Crew adapters — interchangeable through ProviderAdapter."""

from __future__ import annotations

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter


class MockAlphaAdapter(ProviderAdapter):
    """Simulates Crew Alpha (e.g. stand-in for OpenCode-shaped AI crew)."""

    name = "mock-alpha"
    capabilities = ("plan", "code", "review", "foreman")

    def health(self) -> bool:
        return True

    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        role = ctx.role.name
        if role == "foreman":
            return self._foreman(ctx)
        if role == "planner":
            return self._planner(ctx)
        if role == "developer":
            return self._developer(ctx)
        if role == "reviewer":
            return self._reviewer(ctx)
        return AdapterResult(
            proposals=[
                AcpMessage(
                    type=AcpType.ESCALATE,
                    job_id=ctx.job_id,
                    from_role=f"mek:{role}",
                    proposal=True,
                    payload={"reason": f"unknown role {role}"},
                )
            ],
            notes="unknown role",
        )

    def _foreman(self, ctx: AdapterContext) -> AdapterResult:
        proposals = [
            AcpMessage(
                type=AcpType.MOB_CREATE,
                job_id=ctx.job_id,
                from_role="foreman",
                proposal=True,
                payload={
                    "roles": ["planner", "developer", "reviewer"],
                    "reason": "Software Job needs plan, build, review",
                },
            ),
            AcpMessage(
                type=AcpType.MEK_SPAWN,
                job_id=ctx.job_id,
                from_role="foreman",
                proposal=True,
                payload={"role": "planner", "preferred_capability": "plan"},
            ),
            AcpMessage(
                type=AcpType.MEK_SPAWN,
                job_id=ctx.job_id,
                from_role="foreman",
                proposal=True,
                payload={"role": "developer", "preferred_capability": "code"},
            ),
            AcpMessage(
                type=AcpType.MEK_SPAWN,
                job_id=ctx.job_id,
                from_role="foreman",
                proposal=True,
                payload={"role": "reviewer", "preferred_capability": "review"},
            ),
            AcpMessage(
                type=AcpType.VALIDATE_REQUEST,
                job_id=ctx.job_id,
                from_role="foreman",
                proposal=True,
                payload={"stage": "mob_ready"},
            ),
        ]
        return AdapterResult(proposals=proposals, notes="foreman plan via mock-alpha")

    def _planner(self, ctx: AdapterContext) -> AdapterResult:
        body = (
            f"# Plan\n"
            f"Request: {ctx.warboss_request}\n\n"
            f"1. Clarify acceptance: greets WarBoss.\n"
            f"2. Implement minimal deliverable.\n"
            f"3. Self-check output.\n"
            f"Crew: {self.name}\n"
        )
        return AdapterResult(
            proposals=[
                AcpMessage(
                    type=AcpType.ARTIFACT_REF,
                    job_id=ctx.job_id,
                    from_role="mek:planner",
                    proposal=True,
                    payload={"name": "plan.md"},
                ),
                AcpMessage(
                    type=AcpType.MEK_COMPLETE,
                    job_id=ctx.job_id,
                    from_role="mek:planner",
                    proposal=True,
                    payload={"role": "planner"},
                ),
            ],
            artifact_name="plan.md",
            artifact_body=body,
        )

    def _developer(self, ctx: AdapterContext) -> AdapterResult:
        # Test hook (BETA-HARDENING-02): empty proposals → Runtime fails closed
        if "__EMPTY_DEVELOPER__" in ctx.warboss_request:
            return AdapterResult(proposals=[], notes="injected empty developer")
        plan = ctx.artifacts.get("plan.md", "(no plan)")
        body = (
            f"# Deliverable\n"
            f"```\n"
            f"#!/usr/bin/env python3\n"
            f"print('OI WARBOSS.')\n"
            f"print({ctx.warboss_request!r})\n"
            f"```\n\n"
            f"Based on plan excerpt:\n{plan[:240]}\n"
            f"Crew: {self.name}\n"
        )
        return AdapterResult(
            proposals=[
                AcpMessage(
                    type=AcpType.ARTIFACT_REF,
                    job_id=ctx.job_id,
                    from_role="mek:developer",
                    proposal=True,
                    payload={"name": "deliverable.md"},
                ),
                AcpMessage(
                    type=AcpType.MEK_COMPLETE,
                    job_id=ctx.job_id,
                    from_role="mek:developer",
                    proposal=True,
                    payload={"role": "developer"},
                ),
            ],
            artifact_name="deliverable.md",
            artifact_body=body,
        )

    def _reviewer(self, ctx: AdapterContext) -> AdapterResult:
        has_plan = "plan.md" in ctx.artifacts
        has_del = "deliverable.md" in ctx.artifacts
        replan_cycle = int(ctx.extras.get("replan_cycle") or 0)
        # Test hooks (ALPHA-007): force REVISE paths without changing production defaults
        if "__ALWAYS_REVISE__" in ctx.warboss_request:
            ok = False
        elif "__REVISE_ONCE__" in ctx.warboss_request and replan_cycle == 0:
            ok = False
        else:
            ok = has_plan and has_del
        body = (
            f"# Review\n"
            f"Plan present: {has_plan}\n"
            f"Deliverable present: {has_del}\n"
            f"Verdict: {'ACCEPT' if ok else 'REVISE'}\n"
            f"Crew: {self.name}\n"
            f"replan_cycle: {replan_cycle}\n"
        )
        return AdapterResult(
            proposals=[
                AcpMessage(
                    type=AcpType.ARTIFACT_REF,
                    job_id=ctx.job_id,
                    from_role="mek:reviewer",
                    proposal=True,
                    payload={"name": "review.md"},
                ),
                AcpMessage(
                    type=AcpType.MEK_COMPLETE,
                    job_id=ctx.job_id,
                    from_role="mek:reviewer",
                    proposal=True,
                    payload={"role": "reviewer", "verdict": "ACCEPT" if ok else "REVISE"},
                ),
            ],
            artifact_name="review.md",
            artifact_body=body,
        )


class MockBetaAdapter(ProviderAdapter):
    """Simulates Crew Beta — different wording, same adapter contract."""

    name = "mock-beta"
    capabilities = ("plan", "code", "review", "foreman")

    def health(self) -> bool:
        return True

    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        # Reuse Alpha logic but stamp a different crew identity in artifacts
        # by wrapping — proves interchangeability without privileged paths.
        inner = MockAlphaAdapter().run_role(ctx)
        notes = f"foreman/worker via mock-beta | {inner.notes}"
        body = inner.artifact_body
        if body:
            body = body.replace("mock-alpha", "mock-beta")
            body = f"(Crew Beta style)\n{body}"
        # Re-tag proposals from_role unchanged; crew is selected by runtime
        return AdapterResult(
            proposals=list(inner.proposals),
            artifact_name=inner.artifact_name,
            artifact_body=body,
            notes=notes,
        )


class FailingAdapter(ProviderAdapter):
    """Unhealthy crew — for failure observability tests."""

    name = "mock-fail"
    capabilities = ("plan",)

    def health(self) -> bool:
        return False

    def run_role(self, ctx: AdapterContext) -> AdapterResult:
        raise RuntimeError("crew refused work")


def default_registry() -> dict[str, ProviderAdapter]:
    adapters: list[ProviderAdapter] = [
        MockAlphaAdapter(),
        MockBetaAdapter(),
        FailingAdapter(),
    ]
    return {a.name: a for a in adapters}
