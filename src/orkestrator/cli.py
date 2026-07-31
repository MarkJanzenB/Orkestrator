"""CLI — WarBoss interface (Orky skin on stdout)."""

from __future__ import annotations

import argparse
import json
import signal
import sys
from pathlib import Path

from orkestrator import __version__
from orkestrator.adapters.mocks import default_registry as mock_registry
from orkestrator.adapters.registry import full_registry, real_crews
from orkestrator.adapters.traffic import set_traffic_path
from orkestrator.audit import audit_json, build_audit_export, find_job_snapshot, load_job_snapshot
from orkestrator.runtime import OrkestratorRuntime

DEFAULT_WORKSPACE = Path.cwd() / ".orkestrator"


def _registry(kind: str):
    if kind == "mock":
        return mock_registry()
    if kind == "real":
        return real_crews()
    return full_registry()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ork",
        description="Orkestrator AgentOS — WarBoss CLI",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        default=DEFAULT_WORKSPACE,
        help="Local workshop workspace (default: ./.orkestrator)",
    )
    parser.add_argument(
        "--registry",
        choices=("full", "mock", "real"),
        default="full",
        help="Crew registry: full (default), mock-only, or real-only",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Submit a Job")
    run_p.add_argument("request", nargs="+", help="WarBoss request text")
    run_p.add_argument("--foreman", default="mock-alpha", help="Crew for Foreman role")
    run_p.add_argument("--planner", default="mock-alpha", help="Crew for planner Mek")
    run_p.add_argument("--developer", default="mock-beta", help="Crew for developer Mek")
    run_p.add_argument("--reviewer", default="mock-alpha", help="Crew for reviewer Mek")
    run_p.add_argument(
        "--traffic",
        type=Path,
        default=None,
        help="Write ACP/provider traffic JSONL to this path",
    )
    run_p.add_argument("--json", action="store_true", help="Print job snapshot JSON")

    demo_p = sub.add_parser("demo", help="Run the MVP validation scenario (mocks)")
    demo_p.set_defaults(foreman="mock-alpha", planner="mock-alpha", developer="mock-beta", reviewer="mock-alpha")

    sub.add_parser("crews", help="List crews")

    exp_p = sub.add_parser("export", help="Export a redacted Job audit pack (local JSON)")
    exp_p.add_argument("job", help="Job id or path to jobs/<id>.json")
    exp_p.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Write audit JSON to this path (default: stdout)",
    )

    args = parser.parse_args(argv)

    def emit(s: str) -> None:
        print(s)
        print()

    if args.cmd == "export":
        try:
            path = find_job_snapshot(args.workspace, args.job)
            pack = build_audit_export(load_job_snapshot(path))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"export failed: {exc}", file=sys.stderr)
            return 1
        text = audit_json(pack)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote {args.output}")
        else:
            sys.stdout.write(text)
        return 0

    adapters = _registry(args.registry)

    if args.cmd == "crews":
        rt = OrkestratorRuntime(args.workspace, adapters=adapters, on_skin=emit)
        print(json.dumps(rt.list_crews(), indent=2))
        rt.shutdown()
        return 0

    if args.cmd == "demo":
        request = (
            "Build a hello-world CLI that greets the WarBoss and prints the request."
        )
        print("=== MVP VALIDATION SCENARIO ===\n")
        adapters = _registry("mock")
        foreman, planner, developer, reviewer = (
            "mock-alpha",
            "mock-alpha",
            "mock-beta",
            "mock-alpha",
        )
    elif args.cmd == "run":
        request = " ".join(args.request)
        foreman, planner, developer, reviewer = (
            args.foreman,
            args.planner,
            args.developer,
            args.reviewer,
        )
        if args.traffic:
            set_traffic_path(args.traffic)
    else:
        parser.error("unknown command")
        return 2

    role_map = {
        "planner": planner,
        "developer": developer,
        "reviewer": reviewer,
    }
    rt = OrkestratorRuntime(
        args.workspace,
        adapters=adapters,
        foreman_crew=foreman,
        role_crew_map=role_map,
        on_skin=emit,
    )

    def _on_sigint(_signum, _frame) -> None:
        # Cooperative: first Ctrl+C arms cancel; second abandons the process.
        if not rt.request_cancel(reason="SIGINT"):
            raise KeyboardInterrupt

    prev = signal.signal(signal.SIGINT, _on_sigint)
    try:
        job = rt.run_job(request)
    finally:
        signal.signal(signal.SIGINT, prev)

    print("--- RESULT ---")
    print(f"status: {job.status.value}")
    print(f"validation: {job.validation_passed}")
    print(f"session: {rt.session_dir}")
    print(f"logbook: {rt.logger.path}")
    if job.cancel_reason:
        print(f"cancel_reason: {job.cancel_reason}")
        print(f"cancel_stage: {job.cancel_stage}")
        print(f"retries_used: {job.budget.retries_used}")
    print(f"timeline_events: {len(job.timeline)}")
    if job.final_result:
        print()
        print(job.final_result)
    if job.error:
        print(f"error: {job.error}")
    if getattr(args, "json", False):
        print()
        print(json.dumps(job.to_dict(), indent=2))
    rt.shutdown()
    return 0 if job.status.value == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
