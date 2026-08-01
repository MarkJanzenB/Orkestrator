"""TUI intent translation + conversational presentation (presentation only).

Maps operator language → CLI argv. Never imports Runtime or adapters.
Never executes Jobs — callers still invoke cli.main via run_cli.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Orkiness Level 1 (Lite) default for chat chrome.
ORKINESS = "Lite"


def run_argv(request: str, *, live: bool, want_json: bool) -> list[str]:
    """Build `ork run` argv. Prefer saved helpers.json; one-shot live still passes roles."""
    if live:
        # One-shot / explicit live Job with Supported pair (CLI flags).
        argv = [
            "--registry",
            "real",
            "run",
            request,
            "--foreman",
            "opencode",
            "--planner",
            "opencode",
            "--developer",
            "opencode-alt",
            "--reviewer",
            "opencode",
        ]
    else:
        # Uses helpers.json (Connected Helper or Practice Workshop) via CLI.
        argv = ["run", request]
    if want_json:
        argv.append("--json")
    return argv


@dataclass(frozen=True)
class Intent:
    """Presentation result: CLI argv, meta directive, or ask-for-clarify."""

    kind: str  # "cli" | "meta" | "clarify" | "quit" | "noop"
    argv: list[str]
    message: str = ""


def _ops_match(text: str) -> Intent | None:
    """Map clear ops phrases → CLI. None = not an ops intent (caller may Job-run)."""
    t = text.strip()
    low = t.lower()

    if low in {"help", "?", "what can you do", "commands"} or re.fullmatch(
        r"(show\s+)?help( me)?", low
    ):
        return Intent("meta", ["__help__"])

    if re.search(r"\b(onboard|get started|first.?run|five.?minute)\b", low):
        return Intent("meta", ["__onboard__"])

    if re.search(
        r"\b(health\s*check|run\s+doctor|check\s+(the\s+)?(workspace|health|readiness)"
        r"|workspace\s+ready|readiness|doctor)\b",
        low,
    ) and not re.search(r"\b(build|create|implement|write|scaffold)\b", low):
        return Intent("cli", ["doctor"])

    if low in {"jobs", "show jobs", "list jobs", "my jobs", "running jobs"} or (
        re.search(r"\b((show|list)\s+(my\s+)?(running\s+)?jobs?|what\s+jobs)\b", low)
        and not re.search(r"\b(create|build|start)\s+(a\s+)?job\b", low)
    ):
        return Intent("cli", ["jobs"])

    if low in {
        "helpers",
        "crews",
        "show helpers",
        "list helpers",
        "show crews",
        "list crews",
        "available helpers",
    } or re.fullmatch(
        r"(show|list)\s+(my\s+)?(helpers?|crews?)|what\s+(helpers?|crews?)(\s+are\s+available)?",
        low,
    ):
        return Intent("cli", ["crews"])

    if re.search(
        r"\b(export\s+(the\s+)?(latest|last)|export\s+job|where\s+(are\s+)?(my\s+)?reports?"
        r"|show\s+exports?|saved\s+reports?)\b",
        low,
    ):
        return Intent("cli", ["export", "latest"])

    if low in {
        "retry",
        "retry latest",
        "retry last",
        "resume",
        "resume latest",
        "resume last",
        "retry last job",
        "resume last job",
        "run it again",
        "try again",
    } or re.fullmatch(r"(retry|resume)(\s+(latest|last|job))?", low):
        return Intent("cli", ["retry", "latest"])
    m = re.fullmatch(r"(retry|resume)\s+([0-9a-fA-F-]{8,})", low)
    if m:
        return Intent("cli", ["retry", m.group(2)])

    if low in {"live mode", "go live", "use opencode", "switch to live", "connect helper", "connect"}:
        return Intent("cli", ["connect"])
    if low.startswith("connect ") and len(low.split()) == 2:
        from orkestrator.helpers import normalize_connect_name

        name = low.split()[1]
        canon = normalize_connect_name(name)
        if canon:
            return Intent("cli", ["connect", canon])
    if low in {
        "practice mode",
        "use mocks",
        "switch to practice",
        "go practice",
        "practice workshop",
    }:
        return Intent("meta", ["__practice_ws__"])

    # Offline Practice Mode Job (not chat-mode switch)
    if low in {
        "demo",
        "run demo",
        "run the demo",
        "mvp demo",
        "practice",
        "run practice",
        "ork practice",
        "practice job",
        "offline job",
        "run practice job",
    }:
        return Intent("cli", ["practice"])

    if low in {"status", "show status", "session", "workspace", "where am i"}:
        return Intent("meta", ["__status__"])

    if low in {"run", "export", "check", "show", "list", "do something"}:
        return Intent(
            "clarify",
            [],
            "What should I run?\n"
            "Examples: health check · show jobs · show helpers · export latest\n"
            "Or /connect then describe a Job. Or pass user role flags on CLI.",
        )

    return None


def resolve_natural(text: str, *, live: bool, want_json: bool) -> Intent:
    """Natural language → Intent. Ops first; else Job run. Never guesses ops."""
    ops = _ops_match(text)
    if ops is not None:
        if ops.kind == "cli" and want_json and ops.argv and ops.argv[0] in {
            "doctor",
            "jobs",
            "crews",
        }:
            return Intent("cli", [*ops.argv, "--json"])
        return ops

    return Intent("cli", run_argv(text.strip(), live=live, want_json=want_json))


def present_result(
    argv: list[str],
    code: int,
    out: str,
    err: str,
    *,
    want_json: bool,
    skip_progress: bool = False,
) -> str:
    """CLI stdout/stderr → conversational block. /json keeps engineering dump."""
    raw = (out or "") + (("\n" + err) if err and err.strip() else "")
    if want_json:
        body = raw.strip() or f"(exit {code})"
        return body + ("\n" if not body.endswith("\n") else "")

    cmd = _cmd_name(argv)
    if code != 0:
        return _present_error(cmd, code, out, err)

    if cmd == "doctor":
        return _present_doctor(out)
    if cmd == "jobs":
        return _present_jobs(out)
    if cmd == "crews":
        return _present_crews(out)
    if cmd == "export":
        return _present_export(out)
    if cmd == "connect":
        return _present_connect(out)
    if cmd in {"run", "practice", "demo", "retry", "resume"}:
        return _present_job(
            out, request=_request_from_argv(argv), skip_progress=skip_progress
        )

    body = out.strip() or "(no output)"
    return (
        "────────────────────────────────\n"
        f"{body}\n"
        "\n"
        f"{_next_actions(cmd)}\n"
        "────────────────────────────────\n"
    )


def _cmd_name(argv: list[str]) -> str:
    skip_take_next = {
        "--workspace",
        "--registry",
        "--foreman",
        "--planner",
        "--developer",
        "--reviewer",
        "--traffic",
    }
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in skip_take_next:
            i += 2
            continue
        if a.startswith("--"):
            i += 1
            continue
        return a
    return "?"


def _request_from_argv(argv: list[str]) -> str:
    """Operator request text from run/practice argv (presentation only)."""
    skip_take_next = {
        "--workspace",
        "--registry",
        "--foreman",
        "--planner",
        "--developer",
        "--reviewer",
        "--traffic",
    }
    parts: list[str] = []
    i = 0
    seen_cmd = False
    while i < len(argv):
        a = argv[i]
        if a in skip_take_next:
            i += 2
            continue
        if a.startswith("--"):
            i += 1
            continue
        if not seen_cmd:
            seen_cmd = True
            i += 1
            continue
        parts.append(a)
        i += 1
    return " ".join(parts)


# Level-2 Mek ticker. Keys = presentation genres; values map Runtime stages → lines.
# Runtime Mob is always foreman→planner→developer→reviewer — only the words change.
# ponytail: keyword genre only; smarter classify later if operators need it.
_MEK_LINES: dict[str, dict[str, str]] = {
    "default": {
        "start": "Orkestrator Mek delegating tasks…",
        "foreman": "Foreman Mek lining up the Mob…",
        "planner": "Planner Mek shaping the plan…",
        "developer": "Coder Mek doing the work…",
        "reviewer": "Reviewer Mek checking the results…",
        "done": "Oi boss — the Job's done!",
    },
    "web": {
        "start": "Orkestrator Mek delegating the site work…",
        "foreman": "Foreman Mek scoping the pages…",
        "planner": "Planner Mek laying out the site…",
        "developer": "Coder Mek building the pages…",
        "reviewer": "Reviewer Mek checking UI and flow…",
        "done": "Oi boss — the site Job's done!",
    },
    "security": {
        "start": "Orkestrator Mek delegating a hardened Job…",
        "foreman": "Foreman Mek setting the security brief…",
        "planner": "Planner Mek mapping threats and controls…",
        "developer": "Coder Mek implementing the hardened path…",
        "reviewer": "Reviewer Mek checking for vulnerabilities…",
        "done": "Oi boss — the hardened Job's done!",
    },
    "docs": {
        "start": "Orkestrator Mek delegating the write-up…",
        "foreman": "Foreman Mek scoping the document…",
        "planner": "Planner Mek outlining the sections…",
        "developer": "Scribe Mek writing the pages…",
        "reviewer": "Reviewer Mek proofing clarity and structure…",
        "done": "Oi boss — the docs Job's done!",
    },
    "cli": {
        "start": "Orkestrator Mek delegating a CLI Job…",
        "foreman": "Foreman Mek scoping the commands…",
        "planner": "Planner Mek designing the interface…",
        "developer": "Coder Mek wiring the commands…",
        "reviewer": "Reviewer Mek checking flags and help text…",
        "done": "Oi boss — the CLI Job's done!",
    },
}

_GENRE_HINTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "security",
        ("secur", "vulnerab", "owasp", "xss", "cve", "auth", "oauth", "encrypt"),
    ),
    (
        "web",
        (
            "website",
            "web site",
            "webpage",
            "landing",
            "frontend",
            "html",
            "css",
            "react",
            "vue",
            "animation",
            "banner",
            " page",
            "site ",
            "site.",
        ),
    ),
    ("docs", ("readme", "document", "docs ", "guide", "write-up", "writeup", "spec.md")),
    ("cli", ("cli", "command line", "argparse", "terminal tool", "subcommand")),
)


def guess_genre(request: str) -> str:
    """Pick a phrase bank from operator request text (presentation only)."""
    low = f" {request.lower()} "
    for genre, keys in _GENRE_HINTS:
        if any(k in low for k in keys):
            return genre
    return "default"


def _mek_bank(request: str) -> dict[str, str]:
    return _MEK_LINES.get(guess_genre(request), _MEK_LINES["default"])


def live_agent_line(line: str, *, request: str = "") -> tuple[str | None, str | None]:
    """Map one CLI stdout line → (display text, stage key). None display = skip.

    Presentation only — provider-agnostic Agent log / active-Mek beats.
    """
    from orkestrator.helpers import helper_display

    s = line.strip()
    if not s:
        return None, None
    if s.startswith("-- Result --"):
        return None, "result"
    if s.startswith(
        (
            "Finished successfully",
            "Did not succeed",
            "Cancelled",
            "Quality check:",
            "Job reference:",
            "Timeline events:",
            "Files produced:",
            "Saved under:",
            "Logbook:",
            "Next:",
            "Tip:",
            "Details:",
        )
    ):
        return None, None
    if s.startswith("- ") and ":" not in s[:3]:
        return None, None

    role_ui = {
        "planner": ("Planner Mek", "planning"),
        "developer": ("Coder Mek", "building"),
        "reviewer": ("Reviewer Mek", "reviewing"),
        "foreman": ("Foreman Mek", "delegating"),
    }

    def _active(role: str, crew: str, mek_id: str) -> str:
        label, verb = role_ui.get(role, (f"{role.title()} Mek", "working"))
        short = (mek_id or "?").replace("-", "")[:12]
        return f"({label} - {helper_display(crew)} - {short}: {verb}…)"

    m = re.search(
        r"(planner|developer|reviewer)\s+is working \(helper:\s*([^,]+),\s*mek:\s*([^)]+)\)",
        s,
        re.I,
    )
    if m:
        role, crew, mid = m.group(1).lower(), m.group(2).strip(), m.group(3).strip()
        return _active(role, crew, mid), role

    # Legacy skin without mek_id
    m = re.search(
        r"(planner|developer|reviewer)\s+is working \(helper:\s*([^)]+)\)",
        s,
        re.I,
    )
    if m:
        role, crew = m.group(1).lower(), m.group(2).strip()
        return _active(role, crew, ""), role

    m = re.search(
        r"Team lead is ready \(helper:\s*([^,]+)(?:,\s*mek:\s*([^)]+))?\)",
        s,
        re.I,
    )
    if m:
        crew, mid = m.group(1).strip(), (m.group(2) or "").strip()
        return _active("foreman", crew, mid), "foreman"

    bank = _mek_bank(request)
    low = s.lower()
    if "got your request" in low or "starting the team" in low:
        return bank["start"], "start"
    if "team is set" in low:
        return bank["developer"], "developer"
    if "checking the results" in low:
        return bank["reviewer"], "reviewer"
    if low.startswith("practice workshop") or low.startswith("connected helper"):
        return s, "helper"
    if low.startswith("starting a new job") or low.startswith("request:"):
        return s, "retry"
    if "proposal was rejected" in low or low.startswith("this job did not"):
        return s, "warn"
    return s, "log"


_STAGE_BAR = {
    "start": 1,
    "helper": 1,
    "retry": 1,
    "foreman": 1,
    "planner": 2,
    "developer": 3,
    "reviewer": 4,
    "result": 4,
    "warn": 4,
    "log": 0,
}


def stage_status(stage: str | None, *, active: str | None = None) -> str:
    """Footer strip: active Mek detail + [■■□□], or working · stage."""
    n = _STAGE_BAR.get(stage or "", 0)
    bar = ("■" * n + "□" * (4 - n)) if n > 0 else ""
    if active and active.startswith("("):
        return f"{active}  [{bar}]" if bar else active
    if not stage or stage == "log":
        return "working…"
    if n <= 0:
        return "working…"
    labels = {
        "start": "Orkestrator Mek",
        "helper": "Helper",
        "retry": "Retry",
        "foreman": "Foreman Mek",
        "planner": "Planner Mek",
        "developer": "Coder Mek",
        "reviewer": "Reviewer Mek",
        "result": "Finishing",
        "warn": "Issue",
    }
    return f"working · {labels.get(stage, stage)}  [{bar}]"


def _next_actions(cmd: str) -> str:
    """Discoverability: what to do next (Lite)."""
    if cmd in {"run", "practice", "demo", "retry", "resume"}:
        items = [
            "inspect report — export latest",
            "list jobs — show jobs",
            "retry latest — /retry",
            "health check — /doctor",
        ]
    elif cmd == "doctor":
        items = [
            "connect helper — /connect",
            "connect named — /connect claude-code",
            "begin work — describe a Job",
        ]
    elif cmd == "jobs":
        items = [
            "retry latest — /retry",
            "export latest — export latest",
            "health check — /doctor",
        ]
    elif cmd == "export":
        items = [
            "retry latest — /retry",
            "list jobs — show jobs",
        ]
    elif cmd == "crews":
        items = [
            "connect helper — /connect",
            "begin work — describe a Job",
        ]
    elif cmd == "connect":
        items = [
            "begin work — describe a Job",
            "open chat — keep typing",
        ]
    else:
        items = ["help — /help", "status — /status"]
    lines = ["Next", ""]
    for item in items:
        lines.append(f"• {item}")
    return "\n".join(lines)


def _failure_reason(out: str, err: str, code: int) -> str:
    """Pick a real failure line — never the skin boot banner."""
    if err.strip():
        return err.strip().splitlines()[0]
    lines = [ln.strip() for ln in (out or "").splitlines() if ln.strip()]
    for s in lines:
        low = s.lower()
        if low.startswith("no helper configured"):
            return "No Helper Configured."
        if low.startswith("did not succeed") or low.startswith("this job did not succeed"):
            return s
        if low.startswith("details:"):
            return s.split(":", 1)[1].strip() or s
        if low.startswith("quality check: did not pass"):
            return "Quality check did not pass."
        if low.startswith("cancelled"):
            return s
        if "proposal was rejected" in low:
            return s
        if low.startswith("helpers.json unreadable"):
            return s
    skip_starts = (
        "orkestrator is ready",
        "got your request",
        "starting the team",
        "team lead is ready",
        "team is set",
        "checking the results",
        "all good",
        "session closed",
        "-- result --",
        "finished successfully",
        "quality check:",
        "job reference:",
        "timeline events:",
        "files produced:",
        "saved under:",
        "logbook:",
        "next:",
        "tip:",
        "practice workshop",
        "connected helper",
    )
    for s in lines:
        low = s.lower()
        if any(low.startswith(p) for p in skip_starts):
            continue
        if " is working (" in low:
            continue
        if low.startswith("- "):
            continue
        return s
    return f"exit {code}"


def _present_error(cmd: str, code: int, out: str, err: str) -> str:
    reason = _failure_reason(out, err, code)
    tip = "Try: health check   or   /doctor"
    if cmd == "export":
        tip = "Try: show jobs   then   export latest"
    elif cmd in {"run", "practice", "demo", "retry", "resume"}:
        if reason.startswith("No Helper Configured"):
            tip = "Try: /connect [opencode|claude-code|cursor|…]  or pass role flags"
        else:
            tip = "Try: /connect then describe the Job, or pass user role flags"
    return (
        "────────────────────────────────\n"
        "Couldn't complete that request.\n"
        "\n"
        "What happened\n"
        f"{reason}\n"
        "\n"
        "Suggestion\n"
        f"{tip}\n"
        "\n"
        f"{_next_actions(cmd)}\n"
        "\n"
        "Engineering detail: /json on\n"
        "────────────────────────────────\n"
    )


def _present_doctor(out: str) -> str:
    ready = "PASS"
    if "Not ready" in out:
        ready = "FAIL"
    elif "Mostly ready" in out or "warnings" in out.lower():
        ready = "PASS (warnings)"
    elif "Everything looks ready" in out:
        ready = "PASS"

    ws = "?"
    jobs = "?"
    for line in out.splitlines():
        if line.startswith("Your workspace:"):
            ws = line.split(":", 1)[1].strip()
        elif line.startswith("Saved jobs:"):
            jobs = line.strip()

    helper = "No Helper Configured"
    if "OpenCode helper: found" in out:
        helper = "Helper detected on PATH (not selected) — /connect"
    elif "OpenCode helper: not found" in out:
        helper = "OpenCode not on PATH — try other helpers or role flags"

    lines = [
        "────────────────────────────────",
        "Workshop check complete.",
        "",
        "Workspace",
        f"  {ws}",
        "",
        "Runtime Health",
        f"  {ready}",
        "",
        "Helper",
        f"  {helper}",
        "",
        "Jobs / sessions",
        f"  {jobs}",
        "",
    ]
    if "Not ready" in out:
        lines.extend(["Issues", ""])
        for line in out.splitlines():
            if line.startswith("Problem:") or line.startswith("Warning:"):
                lines.append(f"• {line}")
        lines.append("")
    lines.append(_next_actions("doctor"))
    lines.append("────────────────────────────────")
    return "\n".join(lines) + "\n"


def _present_jobs(out: str) -> str:
    if "No jobs yet" in out:
        return (
            "────────────────────────────────\n"
            "No jobs yet.\n"
            "\n"
            f"{_next_actions('jobs')}\n"
            "────────────────────────────────\n"
        )
    # Keep list, add next actions
    body = out.strip()
    # Drop trailing Tip: lines from skin
    cleaned = "\n".join(
        ln for ln in body.splitlines() if not ln.startswith("Tip:")
    )
    return (
        "────────────────────────────────\n"
        "Your jobs\n"
        "\n"
        f"{cleaned}\n"
        "\n"
        f"{_next_actions('jobs')}\n"
        "────────────────────────────────\n"
    )


def _present_crews(out: str) -> str:
    cleaned = "\n".join(
        ln for ln in out.strip().splitlines() if not ln.startswith("Tip:")
    )
    return (
        "────────────────────────────────\n"
        "Helpers\n"
        "\n"
        f"{cleaned}\n"
        "\n"
        f"{_next_actions('crews')}\n"
        "────────────────────────────────\n"
    )


def _present_export(out: str) -> str:
    cleaned = out.strip()
    return (
        "────────────────────────────────\n"
        "Export ready.\n"
        "\n"
        f"{cleaned}\n"
        "\n"
        "Saved\n"
        "  workspace exports/ folder\n"
        "\n"
        f"{_next_actions('export')}\n"
        "────────────────────────────────\n"
    )


def _present_connect(out: str) -> str:
    return (
        "────────────────────────────────\n"
        "Helper selection updated.\n"
        "\n"
        f"{out.strip()}\n"
        "\n"
        f"{_next_actions('connect')}\n"
        "────────────────────────────────\n"
    )


def _summarize_progress(progress: str, *, request: str = "") -> str:
    """Rephrase CLI skin progress into Mek ticker lines (presentation only)."""
    bank = _mek_bank(request)
    low = progress.lower()
    beats: list[str] = []
    # Only emit stages that actually appeared in CLI skin output.
    if "got your request" in low or "starting the team" in low:
        beats.append(bank["start"])
    if "team lead is ready" in low:
        beats.append(bank["foreman"])
    if "planner is working" in low:
        beats.append(bank["planner"])
    if "developer is working" in low:
        beats.append(bank["developer"])
    elif "team is set" in low and "developer is working" not in low:
        # Mob built but per-role lines missing — still acknowledge coder stage.
        beats.append(bank["developer"])
    if "reviewer is working" in low or "checking the results" in low:
        beats.append(bank["reviewer"])
    if not beats and progress.strip():
        beats.append(bank["start"])
    if not beats:
        return ""
    return "\n".join(beats) + "\n\n"


def _present_job(out: str, *, request: str = "", skip_progress: bool = False) -> str:
    """Wrap CLI job result into a production conversation block."""
    progress = ""
    result = out
    if "-- Result --" in out:
        progress, _, result = out.partition("-- Result --")

    status = "Finished"
    quality = "—"
    ref = "?"
    saved = "?"
    files: list[str] = []
    in_files = False
    for line in result.splitlines():
        s = line.strip()
        if not s:
            in_files = False
            continue
        if s.startswith("Finished successfully") or s == "Finished successfully":
            status = "Finished successfully."
        elif s.startswith("Did not succeed"):
            status = "Did not succeed."
        elif s.startswith("Cancelled"):
            status = s if s.endswith(".") else s + "."
        elif s.startswith("Quality check: passed"):
            quality = "PASS"
        elif s.startswith("Quality check: did not pass"):
            quality = "FAIL"
        elif s.startswith("Quality check:"):
            quality = "—"
        elif s.startswith("Job reference:"):
            ref = s.split(":", 1)[1].strip()
            if len(ref) > 8:
                ref = ref[:8].upper()
        elif s.startswith("Saved under:"):
            saved = s.split(":", 1)[1].strip()
        elif s.startswith("Files produced:"):
            in_files = True
        elif in_files and s.startswith("- "):
            files.append(s[2:].strip())
        elif s.startswith("Tip:") or s.startswith("Next:"):
            break

    # retry prints "Request: …" before skin — prefer that for genre lines
    for line in progress.splitlines():
        if line.startswith("Request: "):
            request = line[len("Request: ") :].strip() or request
            break
    phases = "" if skip_progress else _summarize_progress(progress, request=request)
    bank = _mek_bank(request)
    closer = (
        bank["done"]
        if status.startswith("Finished successfully")
        else "Ready for your next request."
    )
    lines = ["────────────────────────────────", ""]
    if phases:
        lines.append(phases.rstrip())
        lines.append("")
    lines.append(status)
    lines.append("")
    lines.append("Quality")
    lines.append(f"  {quality}")
    lines.append("")
    if files:
        lines.append("Created")
        for f in files:
            lines.append(f"• {f}")
        lines.append("")
    lines.append("Saved")
    lines.append(f"  {saved}")
    lines.append("")
    lines.append("Reference")
    lines.append(f"  {ref}")
    lines.append("")
    lines.append(closer)
    lines.append("")
    lines.append(_next_actions("run"))
    lines.append("────────────────────────────────")
    return "\n".join(lines) + "\n"


def readiness_checks(
    fields: dict[str, str], *, helper_label: str = "No Helper Configured"
) -> str:
    """Startup checkmark block (Lite). Operator essentials first."""
    workspace = fields.get("Workspace", "?")
    runtime = fields.get("Runtime", "?")
    ok_runtime = "Not ready" not in runtime
    jobs = fields.get("Jobs", "?")
    sessions = fields.get("Session", "?")

    if "Connected Helper" in helper_label:
        helper_line = f"✓ {helper_label}"
    elif helper_label == "Practice Workshop":
        helper_line = f"✓ {helper_label}"
    else:
        helper_line = f"— {helper_label}"

    jobs_line = f"{jobs} saved" if jobs != "?" else "none yet"
    session_line = f"{sessions} sessions" if sessions != "?" else "none yet"

    return "\n".join(
        [
            "Workspace",
            f"  ✓ Workspace Ready — {workspace}",
            "",
            "Connected Helper",
            f"  {helper_line}",
            "",
            "Runtime Health",
            f"  {'✓ Healthy' if ok_runtime else '✗ Issues'} — {runtime}",
            "",
            "Session",
            f"  ✓ Active — {session_line}",
            "",
            "Jobs",
            f"  ✓ {jobs_line}",
            "",
            "────────────────────────────────",
            "",
            "Ready, WarBoss.",
            "",
        ]
    )


def status_footer(
    fields: dict[str, str],
    *,
    live: bool,
    jobs_hint: str = "?",
    helper_label: str = "No Helper Configured",
) -> str:
    """One-line persistent status (Lite)."""
    rt = "Healthy" if "Not ready" not in fields.get("Runtime", "") else "Issues"
    jobs = fields.get("Jobs", jobs_hint)
    if jobs != "?" and not str(jobs).endswith("saved"):
        jobs = f"{jobs} saved"
    return (
        f"Workspace: Ready · Helper: {helper_label} · Runtime: {rt} · "
        f"Jobs: {jobs} · Session: Active"
    )
