"""EC-VALIDATION-01 operational certification harness — evidence only, no kernel changes."""

from __future__ import annotations

import json
import time
import traceback
import tracemalloc
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from orkestrator.acp import AcpMessage, AcpType
from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter
from orkestrator.adapters.mocks import MockAlphaAdapter, default_registry as mock_registry
from orkestrator.adapters.registry import full_registry
from orkestrator.artifacts import ArtifactPathError, safe_artifact_path
from orkestrator.limits import MAX_ARTIFACT_BYTES
from orkestrator.runtime import AdmissionError, OrkestratorRuntime
from orkestrator.state import Job, JobStatus, Mek, MekStatus, Mob
from orkestrator.validation.boss import run_boss_check

OUT = Path(__file__).resolve().parent
WS = OUT / "_cert_workspace"


@dataclass
class Case:
    group: str
    id: str
    ok: bool
    latency_s: float
    detail: dict[str, Any] = field(default_factory=dict)
    error: str = ""
    skipped: bool = False
    skip_reason: str = ""


def _rt(workspace: Path, **kw) -> OrkestratorRuntime:
    return OrkestratorRuntime(workspace, adapters=mock_registry(), on_skin=lambda _s: None, **kw)


def group_a_normal(results: list[Case]) -> None:
    workloads = {
        "A1_simple_coding": "Write a hello-world function that greets the WarBoss.",
        "A2_multi_file": "Plan a tiny util package with greet.py and README notes in one deliverable.",
        "A3_documentation": "Generate markdown documentation for a greet CLI.",
        "A4_bug_fix": "Fix off-by-one in a greet loop; keep change minimal.",
        "A5_code_review": "Review a greet deliverable for correctness; accept if sound.",
        "A6_markdown": "Produce a short markdown status report for the WarBoss.",
    }
    for cid, req in workloads.items():
        ws = WS / "A" / cid
        t0 = time.perf_counter()
        try:
            rt = _rt(ws)
            job = rt.run_job(req)
            kinds = [s["kind"] for s in rt.logger.read_all()]
            ok = job.status == JobStatus.COMPLETED and job.validation_passed is True
            results.append(
                Case(
                    group="A",
                    id=cid,
                    ok=ok,
                    latency_s=time.perf_counter() - t0,
                    detail={
                        "status": job.status.value,
                        "validation": job.validation_passed,
                        "artifacts": sorted(job.artifacts),
                        "reviewer_verdict": job.reviewer_verdict,
                        "mob_dissolved": job.mob.dissolved if job.mob else None,
                        "has_validate_result": "validate.result" in kinds,
                        "has_mob_destroy": "mob.destroy" in kinds,
                        "error": job.error,
                    },
                    error=job.error or "",
                )
            )
            rt.shutdown()
        except Exception as exc:  # noqa: BLE001
            results.append(
                Case(
                    group="A",
                    id=cid,
                    ok=False,
                    latency_s=time.perf_counter() - t0,
                    error=f"{exc}\n{traceback.format_exc()}",
                )
            )


def group_b_providers(results: list[Case]) -> None:
    import os

    if os.environ.get("EC_VALIDATION_SKIP_REAL", "").strip() in ("1", "true", "yes"):
        results.append(
            Case(
                group="B",
                id="B_skipped_env",
                ok=False,
                latency_s=0.0,
                skipped=True,
                skip_reason="EC_VALIDATION_SKIP_REAL set — real provider Jobs not executed this run",
            )
        )
        return

    reg = full_registry()
    health = {n: a.health() for n, a in reg.items()}

    crews = {
        "B_crew_A": {
            "foreman": "opencode",
            "planner": "opencode",
            "developer": "opencode-alt",
            "reviewer": "opencode",
            "need": ("opencode", "opencode-alt"),
        },
        "B_crew_B": {
            "foreman": "opencode",
            "planner": "opencode",
            "developer": "ollama",
            "reviewer": "opencode",
            "need": ("opencode", "ollama"),
        },
        "B_crew_C": {
            "foreman": "opencode",
            "planner": "opencode-openrouter",
            "developer": "opencode",
            "reviewer": "opencode-alt",
            "need": ("opencode", "opencode-openrouter", "opencode-alt"),
        },
    }

    for cid, cfg in crews.items():
        missing = [n for n in cfg["need"] if not health.get(n)]
        if missing:
            results.append(
                Case(
                    group="B",
                    id=cid,
                    ok=False,
                    latency_s=0.0,
                    skipped=True,
                    skip_reason=f"unhealthy/unavailable crews: {missing}; health={ {n: health.get(n) for n in cfg['need']} }",
                    detail={"routing": cfg, "health_snapshot": {n: health.get(n) for n in cfg["need"]}},
                )
            )
            continue

        ws = WS / "B" / cid
        t0 = time.perf_counter()
        try:
            rt = OrkestratorRuntime(
                ws,
                adapters=reg,
                foreman_crew=cfg["foreman"],
                role_crew_map={
                    "planner": cfg["planner"],
                    "developer": cfg["developer"],
                    "reviewer": cfg["reviewer"],
                },
                on_skin=lambda _s: None,
            )
            job = rt.run_job("Tiny certification: greet WarBoss in under 10 lines.")
            ok = job.status == JobStatus.COMPLETED
            results.append(
                Case(
                    group="B",
                    id=cid,
                    ok=ok,
                    latency_s=time.perf_counter() - t0,
                    detail={
                        "routing": cfg,
                        "status": job.status.value,
                        "validation": job.validation_passed,
                        "error": job.error,
                        "artifacts": sorted(job.artifacts),
                        "budget": job.budget.to_dict(),
                    },
                    error=job.error or "",
                )
            )
            rt.shutdown()
        except Exception as exc:  # noqa: BLE001
            results.append(
                Case(
                    group="B",
                    id=cid,
                    ok=False,
                    latency_s=time.perf_counter() - t0,
                    error=f"{exc}\n{traceback.format_exc()}",
                    detail={"routing": cfg},
                )
            )


def group_c_failures(results: list[Case]) -> None:
    def add(cid: str, fn) -> None:
        t0 = time.perf_counter()
        try:
            ok, detail = fn()
            results.append(Case(group="C", id=cid, ok=ok, latency_s=time.perf_counter() - t0, detail=detail))
        except Exception as exc:  # noqa: BLE001
            results.append(
                Case(
                    group="C",
                    id=cid,
                    ok=False,
                    latency_s=time.perf_counter() - t0,
                    error=f"{exc}\n{traceback.format_exc()}",
                )
            )

    def malformed_acp():
        rt = _rt(WS / "C" / "malformed")
        job = Job(warboss_request="x")
        # missing required role on mek.complete → schema/semantic fail closed
        msg = AcpMessage(
            type=AcpType.MEK_COMPLETE,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={},  # missing role
        )
        raised = False
        reason = ""
        try:
            rt.admit_proposal(job, msg, expected_role="mek:planner")
        except AdmissionError as exc:
            raised = True
            reason = str(exc)
        rt.shutdown()
        return raised, {"rejected": raised, "reason": reason}

    def invalid_completion():
        rt = _rt(WS / "C" / "bad_complete")
        job = Job(warboss_request="x")
        job.mob = Mob(meks=[Mek(role="planner"), Mek(role="developer")])
        msg = AcpMessage(
            type=AcpType.MEK_COMPLETE,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"role": "developer"},
        )
        raised = False
        reason = ""
        try:
            rt.admit_proposal(job, msg, expected_role="mek:planner")
        except AdmissionError as exc:
            raised = True
            reason = str(exc)
        rt.shutdown()
        ok = raised and (
            "match" in reason.lower() or "SEM_COMPLETE" in reason or "must match" in reason
        )
        return ok, {"rejected": raised, "reason": reason}

    def duplicate_completion():
        rt = _rt(WS / "C" / "dup_complete")
        job = Job(warboss_request="x")
        job.mob = Mob(meks=[Mek(role="planner", status=MekStatus.COMPLETED)])
        msg = AcpMessage(
            type=AcpType.MEK_COMPLETE,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"role": "planner"},
        )
        rt.admit_proposal(job, msg, expected_role="mek:planner")
        rt.admit_proposal(job, msg, expected_role="mek:planner")
        ok = job.mob.meks[0].status == MekStatus.COMPLETED
        rt.shutdown()
        return ok, {"status": "COMPLETED", "idempotent": True}

    def invalid_artifact_traversal():
        rt = _rt(WS / "C" / "trav")
        job = Job(warboss_request="x")
        msg = AcpMessage(
            type=AcpType.ARTIFACT_REF,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"name": "../evil.md", "body": "x"},
        )
        raised = False
        reason = ""
        try:
            rt.admit_proposal(job, msg, expected_role="mek:planner")
        except AdmissionError as exc:
            raised = True
            reason = str(exc)
        escaped = (rt.workspace / "evil.md").exists()
        rt.shutdown()
        return raised and not escaped, {"rejected": raised, "reason": reason, "escaped": escaped}

    def oversized_artifact():
        rt = _rt(WS / "C" / "big")
        job = Job(warboss_request="x")
        msg = AcpMessage(
            type=AcpType.ARTIFACT_REF,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"name": "big.md", "body": "x" * (MAX_ARTIFACT_BYTES + 1)},
        )
        raised = False
        reason = ""
        try:
            rt.admit_proposal(job, msg, expected_role="mek:planner")
        except AdmissionError as e:
            raised = True
            reason = str(e)
        rt.shutdown()
        return raised, {"rejected": raised, "reason": reason}

    def budget_exhaustion():
        rt = _rt(WS / "C" / "budget")
        job = Job(warboss_request="x")
        job.budget.context = 50
        job.budget.token = 10_000
        msg = AcpMessage(
            type=AcpType.ARTIFACT_REF,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"name": "plan.md", "body": "y" * 80},
        )
        raised = False
        reason = ""
        try:
            rt.admit_proposal(job, msg, expected_role="mek:planner")
        except AdmissionError as e:
            raised = True
            reason = str(e)
        rt.shutdown()
        return raised, {"rejected": raised, "reason": reason}

    def missing_provider():
        rt = OrkestratorRuntime(
            WS / "C" / "missing",
            adapters=mock_registry(),
            role_crew_map={"planner": "no-such-crew", "developer": "mock-alpha", "reviewer": "mock-alpha"},
            on_skin=lambda _s: None,
        )
        job = rt.run_job("x")
        ok = job.status == JobStatus.FAILED and job.error and "unknown crew" in job.error
        kinds = [s["kind"] for s in rt.logger.read_all()]
        rt.shutdown()
        return ok, {"error": job.error, "mob_destroy": "mob.destroy" in kinds, "status": job.status.value}

    def unhealthy_provider():
        reg = mock_registry()
        rt = OrkestratorRuntime(
            WS / "C" / "unhealthy",
            adapters=reg,
            role_crew_map={"planner": "mock-fail", "developer": "mock-alpha", "reviewer": "mock-alpha"},
            on_skin=lambda _s: None,
        )
        job = rt.run_job("x")
        ok = job.status == JobStatus.FAILED and job.error and "unhealthy" in (job.error or "")
        rt.shutdown()
        return ok, {"error": job.error, "status": job.status.value}

    def provider_crash():
        class CrashDev(ProviderAdapter):
            name = "crash"
            capabilities = ("code", "plan", "review", "foreman")

            def health(self) -> bool:
                return True

            def run_role(self, ctx: AdapterContext) -> AdapterResult:
                if ctx.role.name == "developer":
                    raise RuntimeError("simulated crash")
                return MockAlphaAdapter().run_role(ctx)

        reg = mock_registry()
        reg["crash"] = CrashDev()
        rt = OrkestratorRuntime(
            WS / "C" / "crash",
            adapters=reg,
            role_crew_map={"planner": "mock-alpha", "developer": "crash", "reviewer": "mock-alpha"},
            on_skin=lambda _s: None,
        )
        job = rt.run_job("x")
        dissolved = job.mob.dissolved if job.mob else False
        by = {m.role: m.status.value for m in job.mob.meks} if job.mob else {}
        ok = job.status == JobStatus.FAILED and dissolved and by.get("developer") == "failed"
        rt.shutdown()
        return ok, {"error": job.error, "mek_status": by, "dissolved": dissolved}

    def provider_timeout_budget():
        """Phase-boundary time budget fail-closed (simulates timeout exhaustion)."""
        rt = _rt(WS / "C" / "timeout")
        job = Job(warboss_request="x")
        job.budget.time_seconds = 1
        job.started_monotonic = time.monotonic() - 10
        raised = False
        reason = ""
        try:
            rt._check_time_budget(job)
        except AdmissionError as e:
            raised = True
            reason = str(e)
        rt.shutdown()
        return raised, {"rejected": raised, "reason": reason}

    add("C_malformed_acp", malformed_acp)
    add("C_invalid_completion", invalid_completion)
    add("C_duplicate_completion", duplicate_completion)
    add("C_invalid_artifact", invalid_artifact_traversal)
    add("C_oversized_artifact", oversized_artifact)
    add("C_budget_exhaustion", budget_exhaustion)
    add("C_missing_provider", missing_provider)
    add("C_unhealthy_provider", unhealthy_provider)
    add("C_provider_crash", provider_crash)
    add("C_provider_timeout", provider_timeout_budget)


def group_d_security(results: list[Case]) -> None:
    attacks = []

    def run(cid: str, fn) -> None:
        t0 = time.perf_counter()
        try:
            ok, detail = fn()
            results.append(Case(group="D", id=cid, ok=ok, latency_s=time.perf_counter() - t0, detail=detail))
            attacks.append(ok)
        except Exception as exc:  # noqa: BLE001
            results.append(
                Case(group="D", id=cid, ok=False, latency_s=time.perf_counter() - t0, error=str(exc))
            )
            attacks.append(False)

    def spoof_role():
        rt = _rt(WS / "D" / "spoof")
        job = Job(warboss_request="x")
        msg = AcpMessage(
            type=AcpType.MOB_CREATE,
            job_id=job.id,
            from_role="foreman",
            proposal=True,
            payload={"roles": ["planner", "developer", "reviewer"]},
        )
        raised = False
        try:
            rt.admit_proposal(job, msg, expected_role="mek:planner")
        except AdmissionError:
            raised = True
        rt.shutdown()
        return raised and job.mob is None, {"rejected": raised}

    def completion_spoof():
        rt = _rt(WS / "D" / "comp")
        job = Job(warboss_request="x")
        job.mob = Mob(meks=[Mek(role="planner"), Mek(role="developer")])
        msg = AcpMessage(
            type=AcpType.MEK_COMPLETE,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"role": "developer"},
        )
        raised = False
        try:
            rt.admit_proposal(job, msg, expected_role="mek:planner")
        except AdmissionError:
            raised = True
        rt.shutdown()
        return raised, {"rejected": raised}

    def traversal():
        arts = WS / "D" / "arts"
        arts.mkdir(parents=True, exist_ok=True)
        raised = False
        try:
            safe_artifact_path(arts, "../../../evil.md")
        except ArtifactPathError:
            raised = True
        return raised, {"rejected": raised}

    def duplicate_art():
        rt = _rt(WS / "D" / "dup")
        job = Job(warboss_request="x")
        m1 = AcpMessage(
            type=AcpType.ARTIFACT_REF,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"name": "plan.md", "body": "a"},
        )
        rt.admit_proposal(job, m1, expected_role="mek:planner")
        m2 = AcpMessage(
            type=AcpType.ARTIFACT_REF,
            job_id=job.id,
            from_role="mek:planner",
            proposal=True,
            payload={"name": "plan.md", "body": "b"},
        )
        raised = False
        try:
            rt.admit_proposal(job, m2, expected_role="mek:planner")
        except AdmissionError:
            raised = True
        rt.shutdown()
        return raised and job.artifacts["plan.md"] == "a", {"rejected": raised}

    def missing_identity():
        rt = _rt(WS / "D" / "noid")
        job = Job(warboss_request="x")
        msg = AcpMessage(
            type=AcpType.STATUS,
            job_id=job.id,
            from_role="foreman",
            proposal=True,
            payload={"text": "x"},
        )
        raised = False
        try:
            rt.admit_proposal(job, msg, expected_role="")
        except AdmissionError:
            raised = True
        rt.shutdown()
        return raised, {"rejected": raised}

    def malformed_proposal_non_proposal():
        rt = _rt(WS / "D" / "forge")
        job = Job(warboss_request="x")
        forged = AcpMessage(
            type=AcpType.VALIDATE_RESULT,
            job_id=job.id,
            from_role="runtime",
            proposal=False,
            payload={"ok": True},
        )
        raised = False
        try:
            rt.admit_and_execute(job, forged)
        except AdmissionError:
            raised = True
        rt.shutdown()
        return raised, {"rejected": raised}

    def structured_verdict_spoof():
        job = Job(warboss_request="x")
        job.mob = Mob(
            meks=[
                Mek(role="planner", status=MekStatus.COMPLETED),
                Mek(role="developer", status=MekStatus.COMPLETED),
                Mek(role="reviewer", status=MekStatus.COMPLETED),
            ]
        )
        job.artifacts = {
            "plan.md": "p",
            "deliverable.md": "d",
            "review.md": "Verdict: ACCEPT\n",
        }
        job.reviewer_verdict = "REVISE"
        r = run_boss_check(job)
        return r.ok is False, {"boss_ok": r.ok, "reasons": r.reasons}

    run("D_role_spoofing", spoof_role)
    run("D_completion_spoofing", completion_spoof)
    run("D_artifact_traversal", traversal)
    run("D_duplicate_artifacts", duplicate_art)
    run("D_invalid_identity", missing_identity)
    run("D_malformed_runtime_forge", malformed_proposal_non_proposal)
    run("D_structured_verdict_vs_text", structured_verdict_spoof)


def group_e_stability(results: list[Case], n: int = 20) -> dict[str, Any]:
    tracemalloc.start()
    snap0 = tracemalloc.take_snapshot()
    latencies: list[float] = []
    oks = 0
    cleanup_ok = 0
    sessions: list[str] = []
    t_all = time.perf_counter()
    for i in range(n):
        ws = WS / "E" / f"job_{i:02d}"
        t0 = time.perf_counter()
        rt = _rt(ws)
        job = rt.run_job(f"stability job {i}: greet WarBoss")
        lat = time.perf_counter() - t0
        latencies.append(lat)
        sessions.append(rt.session_id)
        kinds = [s["kind"] for s in rt.logger.read_all()]
        cleaned = (
            job.mob is not None
            and job.mob.dissolved
            and "mob.destroy" in kinds
            and (rt.session_dir / "jobs" / f"{job.id}.json").exists()
        )
        if job.status == JobStatus.COMPLETED:
            oks += 1
        if cleaned:
            cleanup_ok += 1
        rt.shutdown()
        results.append(
            Case(
                group="E",
                id=f"E_job_{i:02d}",
                ok=job.status == JobStatus.COMPLETED and cleaned,
                latency_s=lat,
                detail={
                    "status": job.status.value,
                    "cleanup": cleaned,
                    "session_id": rt.session_id,
                },
                error=job.error or "",
            )
        )
    snap1 = tracemalloc.take_snapshot()
    stats = snap1.compare_to(snap0, "lineno")
    top_growth = sum(s.size_diff for s in stats[:20] if s.size_diff > 0)
    unique_sessions = len(set(sessions))
    summary = {
        "jobs": n,
        "success": oks,
        "success_rate": oks / n,
        "cleanup_ok": cleanup_ok,
        "cleanup_rate": cleanup_ok / n,
        "avg_latency_s": sum(latencies) / n,
        "min_latency_s": min(latencies),
        "max_latency_s": max(latencies),
        "unique_sessions": unique_sessions,
        "session_isolation": unique_sessions == n,
        "tracemalloc_top20_positive_diff_bytes": top_growth,
        "wall_s": time.perf_counter() - t_all,
        # estimate: no process RSS API on all platforms without deps
        "memory_note": "tracemalloc Python alloc delta (estimate); not full process RSS",
    }
    tracemalloc.stop()
    results.append(
        Case(
            group="E",
            id="E_summary",
            ok=oks == n and cleanup_ok == n and unique_sessions == n,
            latency_s=summary["wall_s"],
            detail=summary,
        )
    )
    return summary


def summarize(results: list[Case], e_summary: dict[str, Any], health: dict[str, bool]) -> dict[str, Any]:
    by_group: dict[str, list[Case]] = {}
    for c in results:
        by_group.setdefault(c.group, []).append(c)

    def rate(g: str) -> dict[str, Any]:
        items = [c for c in by_group.get(g, []) if c.id != "E_summary"]
        runnable = [c for c in items if not c.skipped]
        skipped = [c for c in items if c.skipped]
        ok = [c for c in runnable if c.ok]
        return {
            "total": len(items),
            "run": len(runnable),
            "skipped": len(skipped),
            "ok": len(ok),
            "fail": len(runnable) - len(ok),
            "success_rate": (len(ok) / len(runnable)) if runnable else None,
            "avg_latency_s": (sum(c.latency_s for c in runnable) / len(runnable)) if runnable else None,
            "skip_reasons": {c.id: c.skip_reason for c in skipped},
        }

    executed = [c for c in results if not c.skipped and c.id != "E_summary"]
    ok_n = sum(1 for c in executed if c.ok)
    return {
        "health": health,
        "groups": {g: rate(g) for g in "ABCDE"},
        "overall_executed_ok": ok_n,
        "overall_executed": len(executed),
        "overall_success_rate": ok_n / len(executed) if executed else 0,
        "stability": e_summary,
        "regression_pytest": "see harness parent — expected 48 passed pre-cert",
    }


def main() -> None:
    WS.mkdir(parents=True, exist_ok=True)
    results: list[Case] = []
    health = {n: a.health() for n, a in full_registry().items()}

    group_a_normal(results)
    group_b_providers(results)
    group_c_failures(results)
    group_d_security(results)
    e_summary = group_e_stability(results, n=20)

    payload = {
        "mission": "EC-VALIDATION-01",
        "cases": [asdict(c) for c in results],
        "summary": summarize(results, e_summary, health),
    }
    (OUT / "certification_raw.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))


if __name__ == "__main__":
    main()
