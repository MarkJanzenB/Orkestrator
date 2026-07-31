"""EC-001A.5 provider characterization harness — evidence only, no kernel changes."""

from __future__ import annotations

import json
import statistics
import time
import traceback
from dataclasses import asdict, dataclass, field
from pathlib import Path

from orkestrator.acp import AcpType
from orkestrator.adapters.base import AdapterContext
from orkestrator.adapters.parse import extract_json_object
from orkestrator.adapters.registry import real_crews
from orkestrator.adapters.traffic import set_traffic_path
from orkestrator.contracts import CONTRACTS_BY_NAME, DEVELOPER, FOREMAN, PLANNER, REVIEWER

OUT = Path(__file__).resolve().parents[2] / "docs" / "ec001a5"
TRIALS = 2  # per role for healthy crews — enough for rates, keeps wall-clock sane
ROLES = {
    "foreman": FOREMAN,
    "planner": PLANNER,
    "developer": DEVELOPER,
    "reviewer": REVIEWER,
}
REQUESTS = {
    "foreman": "Tiny job: greet CLI.",
    "planner": "Plan a 3-line greet(name) function.",
    "developer": "Implement greet(name) returning Hello, {name}! Keep under 8 lines.",
    "reviewer": "Review greet deliverable; include Verdict: ACCEPT or REVISE.",
}


@dataclass
class Trial:
    crew: str
    role: str
    trial: int
    ok: bool
    latency_s: float
    notes: str = ""
    failure_class: str | None = None
    json_valid: bool | None = None
    acp_ok: bool | None = None
    contract_ok: bool | None = None
    has_complete: bool | None = None
    artifact_ok: bool | None = None
    nested_fence: bool | None = None
    response_chars: int = 0
    proposal_types: list[str] = field(default_factory=list)
    error: str = ""


def classify_failure(notes: str, error: str, json_valid: bool | None, has_complete: bool | None) -> str | None:
    blob = f"{notes} {error}".lower()
    if "timeout" in blob or "timed out" in blob:
        return "timeout"
    if "malformed" in blob or json_valid is False:
        return "malformed_json"
    if has_complete is False:
        return "missing_mek_complete"
    if "forbid" in blob or "contract" in blob:
        return "unexpected_escalation_or_contract"
    if "connectionrefused" in blob or "api error" in blob or "401" in blob:
        return "provider_auth_or_network"
    if "model not found" in blob or "providermodelnotfound" in blob:
        return "model_not_found"
    if error or notes:
        return "provider_failure"
    return None


def check_acp(result, role: str) -> tuple[bool, bool, bool, bool, list[str]]:
    """Returns acp_ok, contract_ok, has_complete, artifact_ok, types."""
    types = [p.type.value for p in result.proposals]
    contract = CONTRACTS_BY_NAME[role]
    contract_ok = True
    for p in result.proposals:
        action = {
            AcpType.MOB_CREATE: "propose_mob_create",
            AcpType.MEK_SPAWN: "propose_mek_spawn",
            AcpType.MEK_ASSIGN: "propose_mek_assign",
            AcpType.VALIDATE_REQUEST: "propose_validate",
            AcpType.STATUS: "propose_status",
            AcpType.ESCALATE: "propose_escalate",
            AcpType.JOB_COMPLETE: "propose_job_complete",
            AcpType.ARTIFACT_REF: "propose_artifact",
            AcpType.MEK_COMPLETE: "propose_mek_complete",
        }.get(p.type, "propose_acp")
        if not contract.allows(action):
            contract_ok = False
    has_complete = any(p.type == AcpType.MEK_COMPLETE for p in result.proposals)
    if role == "foreman":
        acp_ok = AcpType.MOB_CREATE.value in types or any(
            p.type == AcpType.ESCALATE for p in result.proposals
        )
        # empty failure is ok path for unhealthy response handling
        if not result.proposals and result.notes:
            acp_ok = False
        artifact_ok = True
        if role != "foreman" and result.proposals and not has_complete and "mek" in f"mek:{role}":
            pass
    else:
        artifact_ok = bool(result.artifact_name and result.artifact_body is not None)
        acp_ok = artifact_ok and has_complete
        if result.artifact_body and "```" in result.artifact_body:
            # nested fence risk flag handled separately
            pass
    nested = bool(result.artifact_body and "```" in (result.artifact_body or ""))
    if role == "foreman":
        has_complete = None  # type: ignore
        artifact_ok = None  # type: ignore
        nested = None  # type: ignore
        acp_ok = bool(result.proposals) and contract_ok and all(
            p.type
            in {
                AcpType.MOB_CREATE,
                AcpType.MEK_SPAWN,
                AcpType.MEK_ASSIGN,
                AcpType.VALIDATE_REQUEST,
                AcpType.STATUS,
                AcpType.ESCALATE,
                AcpType.JOB_COMPLETE,
            }
            for p in result.proposals
        )
    return acp_ok, contract_ok, has_complete, artifact_ok, types


def run_trial(crew_name: str, adapter, role: str, n: int) -> Trial:
    ctx = AdapterContext(
        job_id=f"char-{crew_name}-{role}-{n}",
        role=ROLES[role],
        warboss_request=REQUESTS[role],
        artifacts={},
        available_crews=(crew_name,),
    )
    if role == "developer":
        ctx.artifacts["plan.md"] = "# Plan\nImplement greet(name).\n"
    if role == "reviewer":
        ctx.artifacts["plan.md"] = "# Plan\nok\n"
        ctx.artifacts["deliverable.md"] = "# Deliverable\n```python\ndef greet(n): return f'Hello, {n}!'\n```\n"

    t0 = time.perf_counter()
    try:
        result = adapter.run_role(ctx)
        latency = time.perf_counter() - t0
    except Exception as exc:  # noqa: BLE001
        latency = time.perf_counter() - t0
        return Trial(
            crew=crew_name,
            role=role,
            trial=n,
            ok=False,
            latency_s=round(latency, 3),
            failure_class="provider_crash",
            error=f"{type(exc).__name__}: {exc}",
            notes=traceback.format_exc()[-400:],
        )

    body = result.artifact_body or ""
    # Reconstruct whether raw would parse — we only see AdapterResult; use notes
    json_valid = "malformed" not in (result.notes or "").lower()
    if result.proposals or (result.artifact_name and result.artifact_body is not None):
        json_valid = True
    if not result.proposals and "malformed" in (result.notes or "").lower():
        json_valid = False

    acp_ok, contract_ok, has_complete, artifact_ok, types = check_acp(result, role)
    nested = bool(body and "```" in body)
    ok = bool(acp_ok and contract_ok and (role == "foreman" or (has_complete and artifact_ok)))
    if not result.proposals and result.notes:
        ok = False
        json_valid = "malformed" not in result.notes.lower() and "timeout" not in result.notes.lower()
        if "timeout" in result.notes.lower():
            json_valid = None
        if "malformed" in result.notes.lower():
            json_valid = False

    fail = None if ok else classify_failure(result.notes, "", json_valid, has_complete)
    return Trial(
        crew=crew_name,
        role=role,
        trial=n,
        ok=ok,
        latency_s=round(latency, 3),
        notes=(result.notes or "")[:300],
        failure_class=fail,
        json_valid=json_valid,
        acp_ok=acp_ok,
        contract_ok=contract_ok,
        has_complete=has_complete,
        artifact_ok=artifact_ok,
        nested_fence=nested if role != "foreman" else None,
        response_chars=len(body) + sum(len(json.dumps(p.to_dict())) for p in result.proposals),
        proposal_types=types,
    )


def startup_probe(adapter) -> dict:
    t0 = time.perf_counter()
    healthy = adapter.health()
    return {"healthy": healthy, "health_latency_s": round(time.perf_counter() - t0, 4)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    set_traffic_path(OUT / "characterization_traffic.jsonl")
    crews = real_crews()
    summary: dict = {"crews": {}, "trials": [], "skipped": {}, "meta": {"trials_per_role": TRIALS}}

    for name, adapter in crews.items():
        start = startup_probe(adapter)
        entry = {
            "name": name,
            "capabilities": list(adapter.capabilities),
            **start,
            "skip_reason": None,
            "roles_run": [],
        }
        if not start["healthy"]:
            reasons = {
                "opencode-openrouter": "OPENROUTER_API_KEY absent",
                "opencode-openai": "OPENAI_API_KEY missing or dummy",
                "opencode-ollama": "OpenCode model registry missing ollama/* (often still health=True if binary only — recheck)",
                "claude-code": "ANTHROPIC_API_KEY absent / API refused",
                "cursor": "CURSOR_API_KEY / SDK absent",
            }
            # refine opencode-ollama: may be healthy due to binary-only check
            if name == "opencode-ollama" and start["healthy"]:
                # still try one trial — may fail model not found
                pass
            elif not start["healthy"]:
                entry["skip_reason"] = reasons.get(name, "health() false")
                summary["skipped"][name] = entry["skip_reason"]
                summary["crews"][name] = entry
                continue

        # Run characterization for healthy (and opencode-ollama even if healthy)
        roles = ["foreman", "planner", "developer", "reviewer"]
        # Ollama: fewer / skip foreman to save time? Still run all for evidence; timeout is data
        n_trials = TRIALS
        if name == "ollama":
            n_trials = 2  # slower
        if name == "opencode-ollama":
            n_trials = 1  # expect model_not_found

        for role in roles:
            entry["roles_run"].append(role)
            for i in range(1, n_trials + 1):
                print(f"RUN {name} {role} #{i}", flush=True)
                trial = run_trial(name, adapter, role, i)
                summary["trials"].append(asdict(trial))
                print(
                    f"  -> ok={trial.ok} {trial.latency_s}s class={trial.failure_class} notes={trial.notes[:80]}",
                    flush=True,
                )

        summary["crews"][name] = entry

    # Aggregate benchmarks
    benches: dict = {}
    for name in crews:
        ts = [t for t in summary["trials"] if t["crew"] == name]
        if not ts:
            benches[name] = {"n": 0}
            continue
        lats = [t["latency_s"] for t in ts]
        ok_n = sum(1 for t in ts if t["ok"])
        benches[name] = {
            "n": len(ts),
            "success_rate": round(ok_n / len(ts), 3),
            "failure_rate": round(1 - ok_n / len(ts), 3),
            "latency_avg_s": round(statistics.mean(lats), 3),
            "latency_p50_s": round(statistics.median(lats), 3),
            "latency_max_s": round(max(lats), 3),
            "latency_min_s": round(min(lats), 3),
            "json_valid_rate": round(
                sum(1 for t in ts if t.get("json_valid") is True)
                / max(1, sum(1 for t in ts if t.get("json_valid") is not None)),
                3,
            ),
            "acp_ok_rate": round(
                sum(1 for t in ts if t.get("acp_ok")) / len(ts),
                3,
            ),
            "contract_ok_rate": round(
                sum(1 for t in ts if t.get("contract_ok")) / len(ts),
                3,
            ),
            "timeout_count": sum(1 for t in ts if t.get("failure_class") == "timeout"),
            "malformed_count": sum(1 for t in ts if t.get("failure_class") == "malformed_json"),
            "avg_response_chars": round(
                statistics.mean([t["response_chars"] for t in ts]),
                1,
            ),
            "nested_fence_rate": round(
                sum(1 for t in ts if t.get("nested_fence"))
                / max(1, sum(1 for t in ts if t.get("nested_fence") is not None)),
                3,
            ),
            "failure_classes": {
                k: sum(1 for t in ts if t.get("failure_class") == k)
                for k in sorted({t.get("failure_class") for t in ts if t.get("failure_class")})
            },
        }

    summary["benchmarks"] = benches
    out_json = OUT / "characterization_raw.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("WROTE", out_json)


if __name__ == "__main__":
    main()
