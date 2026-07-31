"""Parse characterization log + finish remaining ollama trials; write raw JSON."""

from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

from orkestrator.adapters.base import AdapterContext
from orkestrator.adapters.ollama_crew import OllamaAdapter
from orkestrator.adapters.registry import real_crews
from orkestrator.adapters.traffic import set_traffic_path
from orkestrator.contracts import DEVELOPER, FOREMAN, PLANNER, REVIEWER

OUT = Path(__file__).resolve().parent
LOG = OUT / "_characterize.log"
ROLES = {"foreman": FOREMAN, "planner": PLANNER, "developer": DEVELOPER, "reviewer": REVIEWER}
REQ = {
    "foreman": "Tiny job: greet CLI.",
    "planner": "Plan a 3-line greet(name) function.",
    "developer": "Implement greet(name) returning Hello, {name}! Keep under 8 lines.",
    "reviewer": "Review greet deliverable; include Verdict: ACCEPT or REVISE.",
}


def productive_ok(crew: str, ok_raw: bool, notes: str, failure_class: str | None) -> bool:
    notes = notes or ""
    if notes.startswith("ollama error:"):
        return False
    if failure_class:
        return False
    return ok_raw


def parse_log() -> list[dict]:
    trials: list[dict] = []
    pending = None
    for line in LOG.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("RUN "):
            parts = line.split()
            pending = {"crew": parts[1], "role": parts[2], "trial": int(parts[3].lstrip("#"))}
        elif line.startswith("  -> ") and pending:
            body = line[5:]
            ok_raw = body.startswith("ok=True")
            rest = body[len("ok=True ") if ok_raw else len("ok=False ") :]
            lat_s, _, rem = rest.partition("s ")
            cls_part, _, notes = rem.partition(" notes=")
            cls = cls_part.replace("class=", "")
            if cls == "None":
                cls = None
            if (notes or "").startswith("ollama error:") and not cls:
                cls = "provider_failure"
            trials.append(
                {
                    "crew": pending["crew"],
                    "role": pending["role"],
                    "trial": pending["trial"],
                    "ok_raw": ok_raw,
                    "ok": productive_ok(pending["crew"], ok_raw, notes, cls),
                    "latency_s": float(lat_s),
                    "failure_class": cls,
                    "notes": notes,
                    "source": "characterize_log",
                }
            )
            pending = None
    return trials


def run_ollama(role: str, n: int) -> dict:
    a = OllamaAdapter(timeout=45.0)
    ctx = AdapterContext(
        job_id=f"fin-{role}-{n}",
        role=ROLES[role],
        warboss_request=REQ[role],
        artifacts={},
    )
    if role == "developer":
        ctx.artifacts["plan.md"] = "# Plan\nImplement greet.\n"
    if role == "reviewer":
        ctx.artifacts["plan.md"] = "# Plan\nok\n"
        ctx.artifacts["deliverable.md"] = (
            "# D\n```python\ndef greet(n): return f'Hello, {n}!'\n```\n"
        )
    t0 = time.perf_counter()
    r = a.run_role(ctx)
    lat = round(time.perf_counter() - t0, 3)
    types = [p.type.value for p in r.proposals]
    has_c = any(p.type.value == "mek.complete" for p in r.proposals)
    art = bool(r.artifact_name and r.artifact_body is not None)
    notes = r.notes or ""
    fail = None
    ok = art and has_c and "escalate" not in types and not notes.startswith("ollama error")
    if not ok:
        low = notes.lower()
        if "timeout" in low or "timed out" in low:
            fail = "timeout"
        elif "malformed" in low:
            fail = "malformed_json"
        elif "error" in low or "500" in notes:
            fail = "provider_failure"
        elif not has_c:
            fail = "missing_mek_complete"
        else:
            fail = "provider_failure"
    return {
        "crew": "ollama",
        "role": role,
        "trial": n,
        "ok_raw": bool(types or art),
        "ok": ok,
        "latency_s": lat,
        "failure_class": fail,
        "notes": notes[:300],
        "proposal_types": types,
        "has_complete": has_c,
        "artifact_ok": art,
        "source": "finalize_45s",
    }


def benches(trials: list[dict]) -> dict:
    out = {}
    for name in sorted({t["crew"] for t in trials}):
        ts = [t for t in trials if t["crew"] == name]
        lats = [t["latency_s"] for t in ts]
        ok_n = sum(1 for t in ts if t.get("ok"))
        out[name] = {
            "n": len(ts),
            "success_rate": round(ok_n / len(ts), 3) if ts else 0,
            "failure_rate": round(1 - ok_n / len(ts), 3) if ts else 0,
            "latency_avg_s": round(statistics.mean(lats), 3) if lats else None,
            "latency_p50_s": round(statistics.median(lats), 3) if lats else None,
            "latency_max_s": round(max(lats), 3) if lats else None,
            "latency_min_s": round(min(lats), 3) if lats else None,
            "timeout_count": sum(1 for t in ts if t.get("failure_class") == "timeout"),
            "failure_classes": {
                k: sum(1 for t in ts if t.get("failure_class") == k)
                for k in sorted({t.get("failure_class") for t in ts if t.get("failure_class")})
            },
        }
    return out


def main() -> None:
    set_traffic_path(OUT / "characterization_traffic.jsonl")
    trials = parse_log()
    # Remove incomplete hanging planner#2 if present without pairing — already only complete lines
    # Finish ollama roles not productively done
    need = []
    for role in ("planner", "developer", "reviewer"):
        for n in (1, 2):
            existing = [t for t in trials if t["crew"] == "ollama" and t["role"] == role and t["trial"] == n]
            if role == "planner" and n == 1 and existing:
                continue  # keep log trial
            if existing and existing[0].get("ok"):
                continue
            # re-run failed/missing except keep planner#1 as historical failure evidence and also try refresh
            if role == "planner" and n == 1:
                continue
            if role == "planner" and n == 2:
                need.append((role, n))
            elif not existing:
                need.append((role, n))
            elif existing and not existing[0].get("ok") and role != "planner":
                # replace failed? keep both — use new trial numbers 3+
                need.append((role, n + 2))

    # Simpler: always run developer/reviewer 1..2 and planner 2
    for role, n in [("planner", 2), ("developer", 1), ("developer", 2), ("reviewer", 1), ("reviewer", 2)]:
        print(f"FINISH ollama {role} #{n}", flush=True)
        try:
            trials.append(run_ollama(role, n))
            t = trials[-1]
            print(f"  -> ok={t['ok']} {t['latency_s']}s class={t['failure_class']}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print("  -> CRASH", exc, flush=True)
            trials.append(
                {
                    "crew": "ollama",
                    "role": role,
                    "trial": n,
                    "ok_raw": False,
                    "ok": False,
                    "latency_s": 45.0,
                    "failure_class": "provider_crash",
                    "notes": str(exc)[:300],
                    "source": "finalize_45s",
                }
            )

    crews = real_crews()
    skipped = {}
    crew_meta = {}
    for name, a in crews.items():
        t0 = time.perf_counter()
        h = a.health()
        hl = round(time.perf_counter() - t0, 4)
        reason = None
        if not h:
            reason = {
                "opencode-openrouter": "OPENROUTER_API_KEY absent",
                "opencode-openai": "OPENAI_API_KEY missing or dummy",
                "claude-code": "ANTHROPIC_API_KEY absent",
                "cursor": "CURSOR_API_KEY / SDK absent",
            }.get(name, "health() false")
            skipped[name] = reason
        crew_meta[name] = {
            "name": name,
            "capabilities": list(a.capabilities),
            "healthy": h,
            "health_latency_s": hl,
            "skip_reason": reason,
        }

    summary = {
        "meta": {
            "mission": "EC-001A.5",
            "ok_definition": "Productive ACP success: meks need artifact+mek.complete; HTTP/escalate-only/errors are failures even if harness ok_raw=True",
            "historical": "Also cite docs/ec001a/ACP_TRAFFIC_REFERENCE.md and Job b14e6a94",
        },
        "crews": crew_meta,
        "skipped": skipped,
        "trials": trials,
        "benchmarks": benches(trials),
    }
    path = OUT / "characterization_raw.json"
    path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("WROTE", path, "trials", len(trials))


if __name__ == "__main__":
    main()
