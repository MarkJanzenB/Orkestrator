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
from orkestrator.audit import (
    audit_json,
    build_audit_export,
    load_job_snapshot,
    validate_audit_pack,
)
from orkestrator.runtime import OrkestratorRuntime
from orkestrator.workspace_ops import doctor_report, list_jobs, resolve_job_ref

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
    exp_p.add_argument(
        "job",
        help="Job id, path to jobs/<id>.json, or alias: latest|last",
    )
    exp_p.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Write audit JSON to this path (default: stdout)",
    )

    jobs_p = sub.add_parser("jobs", help="List Jobs in the workspace (newest first)")
    jobs_p.add_argument("--limit", type=int, default=50, help="Max rows (default 50)")
    jobs_p.add_argument("--json", action="store_true", help="JSON array output")

    doc_p = sub.add_parser("doctor", help="Workspace / tooling readiness check")
    doc_p.add_argument("--json", action="store_true", help="JSON report")

    ret_p = sub.add_parser("retention", help="Show or set local session retention policy")
    ret_sub = ret_p.add_subparsers(dest="retention_cmd", required=True)
    ret_sub.add_parser("show", help="Print retention policy JSON")
    set_p = ret_sub.add_parser("set", help="Write retention.json under workspace")
    set_mode = set_p.add_mutually_exclusive_group(required=True)
    set_mode.add_argument("--all", action="store_true", help="Retain everything")
    set_mode.add_argument("--last-n", type=int, metavar="N", help="Retain last N sessions")
    set_mode.add_argument("--days", type=int, metavar="D", help="Retain sessions newer than D days")
    set_p.add_argument(
        "--gc-on-shutdown",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="Run GC on runtime shutdown (default: off)",
    )

    gc_p = sub.add_parser("gc", help="Garbage-collect old sessions per retention policy")
    gc_p.add_argument(
        "--dry-run",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Report deletions without removing (default: dry-run on)",
    )
    gc_p.add_argument("--json", action="store_true", help="Print plan/report as JSON")

    args = parser.parse_args(argv)

    def emit(s: str) -> None:
        print(s)
        print()

    if args.cmd == "doctor":
        report = doctor_report(args.workspace)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True))
        else:
            print(f"orkestrator: {report['orkestrator_version']}")
            print(f"severity: {report['severity']} (exit={report['exit_code']})")
            print(f"summary: {report['summary']}")
            print(f"workspace: {report['workspace']} (exists={report['workspace_exists']})")
            print(f"sessions: {report['sessions']}  jobs: {report['jobs']}  corrupt: {report['corrupt_jobs']}")
            print(f"job_status_counts: {report['job_status_counts']}")
            print(f"latest: {report['latest_job_id']} ({report['latest_job_status']})")
            print(f"retention: {report['retention']}")
            print(f"exports_dir: {report['exports_dir']} (exists={report['exports_dir_exists']})")
            print(f"opencode_on_path: {report['opencode_on_path']}")
            print(f"runtime_authority: {report['runtime_authority']}")
            print("certification: false (doctor is readiness, not provider cert)")
            for c in report["checks"]:
                print(f"  [{c['level']}] {c['code']}: {c['detail']}")
            for d in report.get("corrupt_job_details") or []:
                print(f"  [corrupt] {d['reason']}: {d['path']}")
        return int(report["exit_code"])

    if args.cmd == "jobs":
        rows = list_jobs(args.workspace)[: max(0, args.limit)]
        if args.json:
            print(json.dumps([r.to_dict() for r in rows], indent=2, sort_keys=True))
        else:
            if not rows:
                print("(no jobs)")
            for r in rows:
                preview = r.warboss_request.replace("\n", " ")[:60]
                print(f"{r.job_id}  {r.status:12}  sess={r.session_id[:8]}…  {preview}")
        return 0

    if args.cmd == "retention":
        from orkestrator.retention import RetentionPolicy, load_policy, save_policy

        if args.retention_cmd == "show":
            print(json.dumps(load_policy(args.workspace).to_dict(), indent=2, sort_keys=True))
            return 0
        if args.retention_cmd == "set":
            if args.all:
                pol = RetentionPolicy(mode="all", gc_on_shutdown=args.gc_on_shutdown)
            elif args.last_n is not None:
                pol = RetentionPolicy(
                    mode="last_n",
                    last_n=args.last_n,
                    gc_on_shutdown=args.gc_on_shutdown,
                )
            else:
                pol = RetentionPolicy(
                    mode="max_age_days",
                    max_age_days=args.days,
                    gc_on_shutdown=args.gc_on_shutdown,
                )
            path = save_policy(args.workspace, pol)
            print(json.dumps(pol.to_dict(), indent=2, sort_keys=True))
            print(f"wrote {path}")
            return 0
        parser.error("unknown retention command")
        return 2

    if args.cmd == "gc":
        from orkestrator.retention import run_gc

        try:
            report = run_gc(args.workspace, dry_run=args.dry_run)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"gc failed: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True))
        else:
            mode = "dry-run" if report["dry_run"] else "apply"
            print(f"gc ({mode})")
            print(f"policy: {report['policy']}")
            print(f"would_delete: {len(report['delete'])}" if report["dry_run"] else f"deleted: {len(report['deleted'])}")
            for p in report["delete"]:
                print(f"  - {p}")
            if report["skipped_active"]:
                print(f"skipped_active: {len(report['skipped_active'])}")
        return 0

    if args.cmd == "export":
        try:
            path = resolve_job_ref(args.workspace, args.job)
            pack = build_audit_export(load_job_snapshot(path))
            validate_audit_pack(pack)
        except (OSError, ValueError, json.JSONDecodeError, FileNotFoundError) as exc:
            print(f"export failed: {exc}", file=sys.stderr)
            return 1
        text = audit_json(pack)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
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
