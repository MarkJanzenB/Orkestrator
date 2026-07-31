"""ALPHA-008 — cooperative cancellation at phase boundaries."""

from __future__ import annotations

from pathlib import Path

from orkestrator.adapters.mocks import MockAlphaAdapter, default_registry
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.state import JobStatus


def test_cancel_before_execution(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    assert rt.request_cancel(reason="before_exec") is True
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert job.status == JobStatus.CANCELLED
    assert job.cancel_reason == "before_exec"
    assert job.cancel_stage == "pre_foreman"
    assert job.mob is None or job.mob.dissolved
    assert job.final_result is None


def test_cancel_during_execution(tmp_path: Path) -> None:
    adapters = default_registry()
    alpha = adapters["mock-alpha"]
    assert isinstance(alpha, MockAlphaAdapter)
    orig = alpha.run_role

    def run_role(ctx):
        result = orig(ctx)
        if ctx.role.name == "planner":
            # Cancel after planner returns; developer must not start / admit.
            rt.request_cancel(ctx.job_id, reason="mid_mek")
        return result

    alpha.run_role = run_role  # type: ignore[method-assign]
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=adapters)
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert job.status == JobStatus.CANCELLED
    assert job.cancel_reason == "mid_mek"
    assert job.cancel_stage == "post_mek_planner"
    assert "plan.md" not in job.artifacts  # discarded — fail closed
    by_role = {m.role: m.status.value for m in (job.mob.meks if job.mob else [])}
    assert by_role.get("developer") != "completed"
    assert by_role.get("reviewer") != "completed"


def test_cancel_after_completion_noop(tmp_path: Path) -> None:
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=default_registry())
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    assert job.status == JobStatus.COMPLETED
    assert rt.request_cancel(job.id, reason="too_late") is False
    assert job.status == JobStatus.COMPLETED
    assert job.cancel_requested is False
    rt.shutdown()


def test_repeated_cancel_requests(tmp_path: Path) -> None:
    adapters = default_registry()
    alpha = adapters["mock-alpha"]
    orig = alpha.run_role
    seen: list[bool] = []

    def run_role(ctx):
        if ctx.role.name == "planner":
            assert rt.request_cancel(ctx.job_id, reason="first") is True
            assert rt.request_cancel(ctx.job_id, reason="second") is True
            seen.append(True)
        return orig(ctx)

    alpha.run_role = run_role  # type: ignore[method-assign]
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=adapters)
    job = rt.run_job("Build a hello-world CLI for the WarBoss")
    rt.shutdown()
    assert seen == [True]
    assert job.status == JobStatus.CANCELLED
    assert job.cancel_reason == "first"  # first wins
    assert rt.request_cancel(job.id, reason="again") is False


def test_cancel_interacts_with_revise_replan(tmp_path: Path) -> None:
    adapters = default_registry()
    alpha = adapters["mock-alpha"]
    orig = alpha.run_role

    def run_role(ctx):
        # ALWAYS_REVISE → first cycle REVISE → retry consumed → cancel on replan Mek cycle
        if ctx.role.name == "planner" and int(ctx.extras.get("replan_cycle") or 0) >= 1:
            rt.request_cancel(ctx.job_id, reason="during_revise")
        return orig(ctx)

    alpha.run_role = run_role  # type: ignore[method-assign]
    rt = OrkestratorRuntime(tmp_path / "ws", adapters=adapters)
    job = rt.run_job("__ALWAYS_REVISE__ never accept")
    rt.shutdown()
    assert job.status == JobStatus.CANCELLED
    assert job.cancel_reason == "during_revise"
    assert job.budget.retries_used >= 1
    assert job.cancel_stage in ("pre_mek_planner", "post_mek_planner")
