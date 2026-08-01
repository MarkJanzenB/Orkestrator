"""WarBoss TUI skin — presentation only.

Flow: User → Conversational TUI → CLI (cli.main) → Runtime → adapters.
Never imports Runtime for Job execution. Never talks to providers.
"""

from __future__ import annotations

import io
import re
import shutil
import sys
from collections.abc import Callable
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from orkestrator import __version__
from orkestrator.onboard import build_onboard_text
from orkestrator.tui_intent import (
    ORKINESS,
    present_result,
    readiness_checks,
    resolve_natural,
    run_argv,
    status_footer,
)

DEFAULT_WORKSPACE = Path.cwd() / ".orkestrator"

SPLASH_ART = """\
⠀⠀⠀⣠⣿⣧⣤⣶⣶⣶⢷⡀⠀⠀⠀⠀⠀⠀
⠀⠀⣾⣿⣄⣨⣿⣿⣷⣶⣾⣿⣄⠀⠀⠀⠀⠀
⠀⠸⣿⣿⣿⣿⣿⣤⣿⣿⣿⣿⠃⢀⠀⠀⠀⠀
⠀⢀⡌⠻⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣦⠀⠀⠀
⠀⣸⡇⠀⣿⣿⣿⣿⣿⣿⣿⡇⠀⢸⣿⣷⠀⠀
⠀⣿⣿⡀⢹⣿⣿⣿⣿⣿⣿⣿⠀⢸⣿⣿⡄⠀
⢠⣿⣿⣇⠈⠟⠙⠿⠟⠛⣿⣿⠀⣼⣿⣿⣷⠀
⢸⣿⣿⣿⡄⢀⣦⠀⢀⣄⠈⠟⠀⣿⣿⣿⣿⡆
⣸⣿⣿⣿⣷⣾⣿⣧⣾⣿⡄⠀⣼⣿⣿⣿⣿⠷
⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣾⣿⣿⣿⣿⣿⡄
⠿⣿⡿⠿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠇"""

TAGLINE = """\
ORK

Runtime owns reality.
Workers only propose.
Runtime decides."""

_HELP = """\
Talk naturally — Orkestrator translates to CLI. Runtime stays in charge.

Production-first:
  health check / doctor          → ork doctor
  show helpers                   → ork crews
  /connect [helper]              → Connect Helper (opencode|claude-code|cursor|…)
  describe a Job                 → ork run "…" (uses Connected Helper)
  export latest / where reports  → ork export latest

Slash shortcuts:
  /connect · /mode · /onboard · /doctor · /jobs · /crews · /retry
  /export [ref] · /history · /workspace · /crew · /session · /settings
  /status · /palette · /json on|off · /help · /quit

Detected on PATH != selected until you /connect.
Advanced (CI/offline): /practice · ork practice
Orkiness: Lite. Engineering detail: /json on
"""

_SETTINGS = """\
Helper selection (persisted in helpers.json):

  /connect [name]       Connect Helper (opencode|claude-code|cursor|ollama|…)
  /json on|off          Engineering dump after commands

CLI: ork doctor · ork connect · ork run …
Advanced (CI/offline): ork practice
"""


def _term_width() -> int:
    try:
        return max(40, shutil.get_terminal_size(fallback=(80, 24)).columns)
    except OSError:
        return 80


def _center_block(text: str, width: int | None = None) -> str:
    w = width or _term_width()
    out: list[str] = []
    for line in text.splitlines():
        pad = max(0, (w - len(line)) // 2)
        out.append(" " * pad + line)
    return "\n".join(out)


def run_cli(
    argv: list[str],
    *,
    on_stdout_line: Callable[[str], None] | None = None,
    on_stderr_line: Callable[[str], None] | None = None,
) -> tuple[int, str, str]:
    """Invoke the WarBoss CLI in-process. Optional line callbacks for live TUI."""
    from orkestrator.cli import main as cli_main

    out: io.StringIO = _LineTee(on_stdout_line) if on_stdout_line else io.StringIO()
    err: io.StringIO = _LineTee(on_stderr_line) if on_stderr_line else io.StringIO()
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = int(cli_main(argv))
    except SystemExit as exc:
        code = int(exc.code) if isinstance(exc.code, int) else 1
    if isinstance(out, _LineTee):
        out.flush_rest()
    if isinstance(err, _LineTee):
        err.flush_rest()
    return code, out.getvalue(), err.getvalue()


class _LineTee(io.StringIO):
    """StringIO that also fires on each complete line (for live Agent log)."""

    def __init__(self, on_line: Callable[[str], None]) -> None:
        super().__init__()
        self._on_line = on_line
        self._partial = ""

    def write(self, s: str) -> int:  # type: ignore[override]
        n = super().write(s)
        if not s:
            return n
        self._partial += s
        while "\n" in self._partial:
            line, self._partial = self._partial.split("\n", 1)
            self._on_line(line)
        return n

    def flush_rest(self) -> None:
        if self._partial.strip():
            self._on_line(self._partial)
        self._partial = ""


def _parse_doctor_plain(text: str) -> dict[str, str]:
    """Best-effort readiness fields from plain doctor output (no JSON required)."""
    # ponytail: regex scrape of skin text; richer fields via /json
    ws = Runtime = jobs = sessions = "?"
    for line in text.splitlines():
        if line.startswith("Your workspace:"):
            ws = line.split(":", 1)[1].strip()
        elif line.startswith("Saved jobs:"):
            m = re.search(r"Sessions:\s*(\d+)", line)
            jm = re.search(r"Saved jobs:\s*(\d+)", line)
            if jm:
                jobs = jm.group(1)
            if m:
                sessions = m.group(1)
        elif "OpenCode helper: found" in line:
            pass  # helper detection surfaced via Connected Helper label
        elif "Everything looks ready" in line or "Mostly ready" in line or "Not ready" in line:
            Runtime = line.strip()
    return {
        "Workspace": ws,
        "Runtime": Runtime,
        "Jobs": jobs,
        "Session": sessions,
    }


def readiness_summary(workspace: Path | None = None) -> dict[str, str]:
    argv = ["doctor"]
    if workspace is not None:
        argv = ["--workspace", str(workspace), "doctor"]
    code, out, _err = run_cli(argv)
    fields = _parse_doctor_plain(out)
    if code >= 2:
        fields["Runtime"] = "Not ready — see /doctor"
    elif code == 1:
        fields["Runtime"] = fields.get("Runtime") or "Ready with warnings"
    else:
        fields["Runtime"] = fields.get("Runtime") or f"Ready (ork {__version__})"
    fields["Workspace"] = fields.get("Workspace") or str(workspace or DEFAULT_WORKSPACE)
    return fields


def render_splash(workspace: Path | None = None) -> str:
    width = _term_width()
    fields = readiness_summary(workspace)
    from orkestrator.helpers import load_helpers
    from orkestrator.onboard import helpers_detected

    try:
        helper_label = load_helpers(workspace or DEFAULT_WORKSPACE).label()
    except (OSError, ValueError):
        helper_label = "No Helper Configured"
    fields["Helper"] = helper_label

    if "Connected Helper" in helper_label:
        tip = f"{helper_label} — describe a Job to begin."
        tip2 = "Reconnect: /connect [helper]  ·  or pass role flags on CLI."
    elif "Practice Workshop" in helper_label:
        tip = "Advanced workshop mode — prefer /connect for production helpers."
        tip2 = "Production: /connect [opencode|claude-code|cursor|…]"
    elif helpers_detected(workspace):
        tip = "Helpers detected on PATH — No Helper Configured yet."
        tip2 = "Connect Helper: /connect   ·   /connect claude-code|cursor|…"
    else:
        tip = "No Helper Configured — Connect a helper or pass user role flags."
        tip2 = "/connect [opencode|claude-code|cursor|…] when a helper CLI is ready."
    return "\n".join(
        [
            _center_block(SPLASH_ART, width),
            "",
            _center_block(TAGLINE, width),
            "",
            readiness_checks(fields, helper_label=helper_label),
            "",
            tip,
            tip2,
            "",
        ]
    )


def parse_line(line: str, *, want_json: bool, live: bool = False) -> list[str] | None:
    """Map chat input → CLI argv / meta. None = quit. Empty = no-op tip."""
    raw = line.strip()
    if not raw:
        return []
    if raw in {"/quit", "/exit", ":q"}:
        return None

    if raw in {"/help", "/?", "/palette"}:
        return ["__help__"]
    if raw == "/onboard":
        return ["__onboard__"]
    if raw in {"/status", "/workspace", "/session"}:
        return ["__status__"]
    if raw == "/settings":
        return ["__settings__"]
    if raw == "/history":
        return ["jobs"] + (["--json"] if want_json else [])
    if raw in {"/crew", "/crews", "/helpers"}:
        return ["crews"] + (["--json"] if want_json else [])
    if raw == "/mode":
        return ["__mode__"]
    if raw in {"/practice", "/mock"}:
        return ["__practice_ws__"]
    if raw.startswith("/json"):
        return ["__json__", raw[5:].strip().lower()]
    if raw in {"/demo", "/practice-job"}:
        return ["practice"]
    if raw == "/doctor":
        return ["doctor"] + (["--json"] if want_json else [])
    if raw == "/jobs":
        return ["jobs"] + (["--json"] if want_json else [])
    if raw.startswith("/retry") or raw.startswith("/resume"):
        prefix = "/retry" if raw.startswith("/retry") else "/resume"
        ref = raw[len(prefix) :].strip() or "latest"
        return ["retry", ref]
    if raw.startswith("/export"):
        ref = raw[len("/export") :].strip() or "latest"
        return ["export", ref]
    if raw in {"/connect", "/connect on", "/live", "/live on"}:
        return ["connect"]
    if raw in {"/connect off", "/live off", "/live practice"}:
        return ["__practice_ws__"]
    if raw.startswith("/connect ") or raw.startswith("/live "):
        from orkestrator.helpers import normalize_connect_name

        prefix = "/connect " if raw.startswith("/connect ") else "/live "
        req = raw[len(prefix) :].strip()
        if req in {"on"} or not req:
            return ["connect"]
        if req in {"off", "practice"}:
            return ["__practice_ws__"]
        # Single-token registered helper → connect; else one-shot Job with OpenCode pair
        if " " not in req:
            canon = normalize_connect_name(req)
            if canon is not None:
                return ["connect", canon]
        return run_argv(req, live=True, want_json=want_json)
    if raw.startswith("/"):
        return ["__err__", f"Unknown command: {raw.split()[0]}. Try /help"]

    intent = resolve_natural(raw, live=live, want_json=want_json)
    if intent.kind == "clarify":
        return ["__clarify__", intent.message]
    if intent.kind == "meta":
        return intent.argv
    return intent.argv


def run_tui(
    *,
    workspace: Path | None = None,
    stdin=None,
    stdout=None,
    classic: bool = False,
) -> int:
    """Interactive TUI. Prefers full-screen chat (Textual); falls back to classic REPL."""
    if not classic and stdin is None and stdout is None:
        try:
            from orkestrator.tui_chat import run_chat_tui

            return run_chat_tui(workspace=workspace)
        except ImportError:
            stream = stdout or sys.stdout
            stream.write(
                "Full chat TUI needs Textual.\n"
                "  python -m pip install -e \".[tui]\"\n"
                "Starting classic REPL instead. (ork tui --classic forces this mode.)\n\n"
            )

    return run_classic_tui(workspace=workspace, stdin=stdin, stdout=stdout)


def run_classic_tui(
    *,
    workspace: Path | None = None,
    stdin=None,
    stdout=None,
) -> int:
    """Line-oriented conversational REPL (no Textual)."""
    inp = stdin or sys.stdin
    out = stdout or sys.stdout
    for stream in (out,):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass

    fields = readiness_summary(workspace)
    from orkestrator.helpers import load_helpers

    try:
        helper_label = load_helpers(workspace or DEFAULT_WORKSPACE).label()
    except (OSError, ValueError):
        helper_label = "No Helper Configured"
    out.write(render_splash(workspace))
    out.write("\n")
    out.write(f"[{status_footer(fields, live=False, helper_label=helper_label)}]\n\n")
    out.flush()

    want_json = False
    live = "Connected Helper" in helper_label

    while True:
        try:
            prompt = "> "
            out.write(prompt)
            out.flush()
            line = inp.readline()
        except KeyboardInterrupt:
            out.write("\n(Ctrl+C) Type /quit to leave, or continue.\n")
            continue
        if line == "":
            out.write("\n")
            return 0
        cmd = parse_line(line, want_json=want_json, live=live)
        if cmd is None:
            out.write("Session closed.\n")
            return 0
        if cmd == []:
            out.write("Next: health check · /connect · /help · /quit\n")
            continue
        if cmd[0] == "__help__":
            out.write(_HELP)
            continue
        if cmd[0] == "__onboard__":
            text = build_onboard_text(workspace)
            out.write(text)
            if not text.endswith("\n"):
                out.write("\n")
            continue
        if cmd[0] == "__settings__":
            out.write(_SETTINGS)
            continue
        if cmd[0] == "__clarify__":
            out.write(cmd[1] + "\n")
            continue
        if cmd[0] == "__status__":
            fields = readiness_summary(workspace)
            try:
                helper_label = load_helpers(workspace or DEFAULT_WORKSPACE).label()
            except (OSError, ValueError):
                helper_label = "No Helper Configured"
            out.write(readiness_checks(fields, helper_label=helper_label))
            out.write(f"Helper: {helper_label}\n")
            out.write(f"{status_footer(fields, live=live, helper_label=helper_label)}\n")
            continue
        if cmd[0] == "__mode__":
            try:
                helper_label = load_helpers(workspace or DEFAULT_WORKSPACE).label()
            except (OSError, ValueError):
                helper_label = "No Helper Configured"
            out.write(f"{helper_label}\n")
            continue
        if cmd[0] == "__connect__":
            code, captured, err = run_cli(
                ["--workspace", str(workspace or DEFAULT_WORKSPACE), "connect"]
                if workspace is not None
                else ["connect"]
            )
            out.write(captured or err or "Connected Helper — OpenCode\n")
            live = True
            helper_label = "Connected Helper — OpenCode"
            out.write(f"{status_footer(fields, live=live, helper_label=helper_label)}\n")
            continue
        if cmd[0] == "__practice_ws__":
            from orkestrator.helpers import enable_practice_workshop

            enable_practice_workshop(workspace or DEFAULT_WORKSPACE)
            live = False
            helper_label = "Practice Workshop"
            out.write("Practice Workshop — workshop helpers for offline Jobs.\n")
            out.write("Connect Helper anytime: /connect\n")
            out.write(f"{status_footer(fields, live=live, helper_label=helper_label)}\n")
            continue
        if cmd[0] == "__json__":
            arg = cmd[1] if len(cmd) > 1 else ""
            if arg in {"on", "1", "true"}:
                want_json = True
                out.write("Technical JSON: on\n")
            elif arg in {"off", "0", "false"}:
                want_json = False
                out.write("Technical JSON: off\n")
            else:
                out.write("Usage: /json on|off\n")
            continue
        if cmd[0] == "__err__":
            out.write(cmd[1] + "\n")
            continue

        argv = list(cmd)
        if workspace is not None:
            argv = ["--workspace", str(workspace), *argv]
        raw_line = line.strip()
        if not raw_line.startswith("/"):
            out.write(f"you> {raw_line}\n")
        out.write(f"[→ ork {' '.join(argv)}]\n")
        code, captured, err = run_cli(argv)
        out.write(present_result(argv, code, captured, err, want_json=want_json))
        if "doctor" in argv:
            fields = readiness_summary(workspace)
        try:
            helper_label = load_helpers(workspace or DEFAULT_WORKSPACE).label()
        except (OSError, ValueError):
            pass
        out.write(f"{status_footer(fields, live=live, helper_label=helper_label)}\n\n")
