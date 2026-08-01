"""CLI — Boss interface (Orky skin on stdout)."""

from __future__ import annotations

import argparse
import json
import signal
import sys
import threading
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
from orkestrator.skin import format_crews, format_doctor, format_job_result, format_jobs
from orkestrator.workspace_ops import doctor_report, list_jobs, resolve_job_ref

DEFAULT_WORKSPACE = Path.cwd() / ".orkestrator"

_EPILOG = """examples:
  ork bootstrap
  ork doctor
  ork onboard
  ork crews --registry real
  ork connect
  ork connect claude-code
  ork tui
  ork run "Your request"

notes:
  crew = helper (provider adapter). Detected on PATH != selected until connect/bootstrap.
  Fast start: ork bootstrap  (install OpenCode if needed + bind Supported pair)
  Or: ork doctor → ork connect [opencode|claude-code|cursor|…]
  Or pass user roles: --foreman/--planner/--developer/--reviewer
  Connected Helper is stored in workspace helpers.json (explicit only).
  Advanced (CI/offline): ork practice
  --registry and --workspace may appear before or after the command.
  --json keeps the technical dump; default output is plain language.
  ork tui is a Boss skin only — it drives CLI commands; Runtime still owns Jobs.
  First time? ork bootstrap   or   ork onboard
"""


def _registry(kind: str):
    if kind == "mock":
        return mock_registry()
    if kind == "real":
        return real_crews()
    return full_registry()


def _add_global_flags(p: argparse.ArgumentParser) -> None:
    """Allow --registry/--workspace after the subcommand without clobbering pre-command values."""
    p.add_argument(
        "--workspace",
        type=Path,
        default=argparse.SUPPRESS,
        help="Local workshop workspace (default: ./.orkestrator)",
    )
    p.add_argument(
        "--registry",
        choices=("full", "mock", "real"),
        default=argparse.SUPPRESS,
        help="Crew registry: full (default), mock-only, or real-only",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="Orkestrator",
        description="Orkestrator — Boss CLI (command shortcut: ork)",
        epilog=_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"Orkestrator {__version__}",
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

    run_p = sub.add_parser("run", help="Submit a Job", epilog=_EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    _add_global_flags(run_p)
    run_p.add_argument("request", nargs="+", help="Boss request text")
    run_p.add_argument(
        "--foreman",
        default=None,
        help="Crew for Foreman (omit to use Connected Helper / Practice Workshop)",
    )
    run_p.add_argument(
        "--planner",
        default=None,
        help="Crew for planner Mek (omit to use saved selection)",
    )
    run_p.add_argument(
        "--developer",
        default=None,
        help="Crew for developer Mek (omit to use saved selection)",
    )
    run_p.add_argument(
        "--reviewer",
        default=None,
        help="Crew for reviewer Mek (omit to use saved selection)",
    )
    run_p.add_argument(
        "--traffic",
        type=Path,
        default=None,
        help="Write ACP/provider traffic JSONL to this path",
    )
    run_p.add_argument("--json", action="store_true", help="Print job snapshot JSON")

    practice_p = sub.add_parser(
        "practice",
        aliases=["demo"],
        help="Practice Workshop: offline Job with workshop helpers",
    )
    _add_global_flags(practice_p)

    connect_p = sub.add_parser(
        "connect",
        help="Connect Helper — persist helper selection (Detected != selected)",
    )
    _add_global_flags(connect_p)
    connect_p.add_argument(
        "helper",
        nargs="?",
        default="opencode",
        help="Helper crew id (default: opencode Supported pair; also claude-code, cursor, ollama, …)",
    )
    connect_p.add_argument(
        "--install",
        action="store_true",
        help="If helper is opencode: install OpenCode CLI when missing, then connect",
    )
    connect_p.add_argument(
        "--clear",
        action="store_true",
        help="Clear Connected Helper / Practice Workshop selection",
    )
    connect_p.add_argument(
        "--show",
        action="store_true",
        help="Show current helper selection",
    )

    boot_p = sub.add_parser(
        "bootstrap",
        help="Install OpenCode if missing, then Connect Helper (Supported pair)",
    )
    _add_global_flags(boot_p)

    crews_p = sub.add_parser("crews", help="List helpers (crews)")
    _add_global_flags(crews_p)
    crews_p.add_argument("--json", action="store_true", help="Technical JSON list")

    exp_p = sub.add_parser("export", help="Export a redacted Job audit pack (local JSON)")
    _add_global_flags(exp_p)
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
    _add_global_flags(jobs_p)
    jobs_p.add_argument("--limit", type=int, default=50, help="Max rows (default 50)")
    jobs_p.add_argument("--json", action="store_true", help="JSON array output")

    retry_p = sub.add_parser(
        "retry",
        aliases=["resume"],
        help="Start a NEW Job from a prior Job's request (not mid-flight resume)",
    )
    _add_global_flags(retry_p)
    retry_p.add_argument(
        "job",
        nargs="?",
        default="latest",
        help="Job id, path, or latest|last (default: latest)",
    )
    retry_p.add_argument("--json", action="store_true", help="Print new job snapshot JSON")

    doc_p = sub.add_parser("doctor", help="Workspace / tooling readiness check")
    _add_global_flags(doc_p)
    doc_p.add_argument("--json", action="store_true", help="JSON report")

    ret_p = sub.add_parser("retention", help="Show or set local session retention policy")
    _add_global_flags(ret_p)
    ret_sub = ret_p.add_subparsers(dest="retention_cmd", required=True)
    show_p = ret_sub.add_parser("show", help="Print retention policy JSON")
    _add_global_flags(show_p)
    set_p = ret_sub.add_parser("set", help="Write retention.json under workspace")
    _add_global_flags(set_p)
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
    _add_global_flags(gc_p)
    gc_p.add_argument(
        "--dry-run",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Report deletions without removing (default: dry-run on)",
    )
    gc_p.add_argument("--json", action="store_true", help="Print plan/report as JSON")

    tui_p = sub.add_parser(
        "tui",
        help="Full-screen chat skin (Textual) — presentation only; drives CLI",
    )
    _add_global_flags(tui_p)
    tui_p.add_argument(
        "--classic",
        action="store_true",
        help="Use line-oriented REPL instead of full-screen chat",
    )

    sub.add_parser(
        "onboard",
        help="First-time operator tips (production-first path — no Job runs)",
    )

    args = parser.parse_args(argv)

    def emit(s: str) -> None:
        print(s)
        print()

    if args.cmd == "onboard":
        from orkestrator.onboard import build_onboard_text

        print(build_onboard_text(args.workspace))
        return 0

    if args.cmd == "bootstrap":
        from orkestrator.bootstrap import bootstrap_opencode

        code, text = bootstrap_opencode(args.workspace)
        print(text)
        return code

    if args.cmd == "connect":
        from orkestrator.helpers import (
            clear_helpers,
            connect_helper,
            load_helpers,
        )

        try:
            if args.clear:
                sel = clear_helpers(args.workspace)
                print("No Helper Configured.")
                print(f"Cleared selection under {args.workspace}")
                return 0
            if args.show:
                sel = load_helpers(args.workspace)
                print(sel.label())
                print(json.dumps(sel.to_dict(), indent=2, sort_keys=True))
                return 0
            if getattr(args, "install", False):
                name = (args.helper or "opencode").lower()
                if name not in {"opencode", "open-code"}:
                    print(
                        "--install only supports OpenCode (default helper).\n"
                        "For other helpers: install their CLI yourself, then ork connect <name>",
                        file=sys.stderr,
                    )
                    return 2
                from orkestrator.bootstrap import bootstrap_opencode

                code, text = bootstrap_opencode(args.workspace)
                print(text)
                return code
            try:
                sel = connect_helper(args.workspace, args.helper)
            except ValueError as exc:
                print(str(exc), file=sys.stderr)
                return 2
            print(sel.label())
            print("Detected != selected — this was an explicit Connect Helper.")
            print("Next: ork run \"Your request\"  |  ork tui")
            return 0
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"connect failed: {exc}", file=sys.stderr)
            return 1

    if args.cmd == "tui":
        from orkestrator.tui import run_tui

        return run_tui(workspace=args.workspace, classic=bool(args.classic))

    if args.cmd == "doctor":
        report = doctor_report(args.workspace)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True))
        else:
            print(format_doctor(report))
        return int(report["exit_code"])

    if args.cmd == "jobs":
        rows = list_jobs(args.workspace)[: max(0, args.limit)]
        if args.json:
            print(json.dumps([r.to_dict() for r in rows], indent=2, sort_keys=True))
        else:
            print(format_jobs(rows))
        return 0

    if args.cmd == "retention":
        from orkestrator.retention import RetentionPolicy, load_policy, save_policy

        try:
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
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"retention failed: {exc}", file=sys.stderr)
            print("Tip: run ork doctor — it reports invalid retention.json without crashing.", file=sys.stderr)
            return 1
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
            print(f"Saved report to: {args.output}")
        else:
            sys.stdout.write(text)
        return 0

    adapters = _registry(args.registry)

    if args.cmd == "crews":
        rt = OrkestratorRuntime(args.workspace, adapters=adapters, on_skin=emit)
        crews = rt.list_crews()
        if getattr(args, "json", False):
            print(json.dumps(crews, indent=2))
        else:
            print(format_crews(crews))
        rt.shutdown()
        return 0

    # retry/resume → NEW Job with same request (honest continue; not Runtime mid-flight).
    if args.cmd in {"retry", "resume"}:
        try:
            path = resolve_job_ref(args.workspace, args.job)
            snap = load_job_snapshot(path)
        except FileNotFoundError as exc:
            print(f"retry failed: {exc}", file=sys.stderr)
            return 2
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"retry failed: {exc}", file=sys.stderr)
            return 1
        req = (snap.get("boss_request") or snap.get("warboss_request") or "").strip()
        if not req:
            print("retry failed: prior Job has empty request", file=sys.stderr)
            return 2
        prior = str(snap.get("id") or path.stem)[:8]
        print(
            f"Starting a NEW Job from prior {prior}… "
            "(same request — not mid-flight resume).\n"
        )
        print(f"Request: {req}\n")
        args.cmd = "run"
        args.request = [req]
        args.foreman = None
        args.planner = None
        args.developer = None
        args.reviewer = None
        args.traffic = None

    if args.cmd in {"practice", "demo"}:
        from orkestrator.helpers import PRACTICE_ROLES, enable_practice_workshop

        request = (
            "Build a hello-world CLI that greets the Boss and prints the request."
        )
        enable_practice_workshop(args.workspace)
        print("Practice Workshop — offline Job with workshop helpers (not live AI).\n")
        adapters = _registry("mock")
        foreman = PRACTICE_ROLES["foreman"]
        planner = PRACTICE_ROLES["planner"]
        developer = PRACTICE_ROLES["developer"]
        reviewer = PRACTICE_ROLES["reviewer"]
    elif args.cmd == "run":
        from orkestrator.helpers import PRACTICE_ROLES, load_helpers

        request = " ".join(args.request)
        explicit = any(
            getattr(args, k) is not None
            for k in ("foreman", "planner", "developer", "reviewer")
        )
        if explicit:
            base = dict(PRACTICE_ROLES)
            if args.foreman:
                base["foreman"] = args.foreman
            if args.planner:
                base["planner"] = args.planner
            if args.developer:
                base["developer"] = args.developer
            if args.reviewer:
                base["reviewer"] = args.reviewer
            foreman = base["foreman"]
            planner, developer, reviewer = (
                base["planner"],
                base["developer"],
                base["reviewer"],
            )
        else:
            try:
                sel = load_helpers(args.workspace)
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                print(f"helpers.json unreadable: {exc}", file=sys.stderr)
                return 1
            roles = sel.role_map()
            if roles is None:
                print(
                    "No Helper Configured.\n"
                    "\n"
                    "Connect Helper:\n"
                    "  ork connect\n"
                    "  ork connect claude-code|cursor|ollama|…\n"
                    "\n"
                    "Or pass user roles:\n"
                    "  ork run \"…\" --foreman … --planner … --developer … --reviewer …\n"
                )
                return 2
            print(f"{sel.label()}\n")
            foreman = roles["foreman"]
            planner, developer, reviewer = (
                roles["planner"],
                roles["developer"],
                roles["reviewer"],
            )
            if sel.status == "connected":
                adapters = _registry("real")
            elif sel.status == "practice":
                adapters = _registry("mock")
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

    # signal.signal only works on the main thread (Textual @work thread=True).
    # ponytail: skip SIGINT install off-main; TUI cancel binding if operators need it.
    prev = None
    if threading.current_thread() is threading.main_thread():
        prev = signal.signal(signal.SIGINT, _on_sigint)
    try:
        job = rt.run_job(request)
    finally:
        if prev is not None:
            signal.signal(signal.SIGINT, prev)

    print(format_job_result(job, session_dir=rt.session_dir, logbook=rt.logger.path))
    if getattr(args, "json", False):
        print()
        print(json.dumps(job.to_dict(), indent=2))
    rt.shutdown()
    return 0 if job.status.value == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
