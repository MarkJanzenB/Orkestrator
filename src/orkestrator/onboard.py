"""First-time operator copy — presentation only (Level 1 Lite).

Production-first: doctor -> detect -> Connect Helper -> conversation.
Practice Workshop is Advanced (CI/offline) only — not a production peer.
Never silently switches modes — Detected != selected.
"""

from __future__ import annotations

from pathlib import Path

DEFAULT_WORKSPACE = Path.cwd() / ".orkestrator"

WHAT_IS = """\
Orkestrator coordinates real AI helpers to work a request for you.
Helpers propose. Orkestrator checks and saves the result.
You stay in control — helpers are Detected on PATH, not Selected, until you Connect Helper.
"""

_CORE_STEPS = """\
Production-first path

1. Install & check
   python -m pip install -e ".[dev]"
   ork --version

2. Readiness (start here)
   ork doctor

3. See installed helpers
   ork crews --registry real

4. Connect Helper (explicit, provider-agnostic)
   ork bootstrap
   ork connect
   ork connect claude-code
   Persists Connected Helper in helpers.json (Detected != selected).
   Or pass user roles: --foreman/--planner/--developer/--reviewer

5. Work
   ork run "Your request"
   ork tui
   ork jobs
   ork export latest -o .orkestrator/exports/first.json
"""

_LIVE_NEXT = """\
--------------------------------
Helpers detected on this machine

Still No Helper Configured until you connect (Detected != selected).

Next:
   ork connect
   ork connect claude-code|cursor|ollama|…
   ork run "Your request"
   # or: ork tui -> /connect
"""

_PRACTICE_NEXT = """\
--------------------------------
No supported live helpers detected on PATH

Next:
   Install a helper CLI (OpenCode, Claude Code, Cursor, …), then:
   ork connect
   ork connect claude-code|cursor|…

Or pass user role flags when you know crew ids:
   ork run "…" --foreman … --planner … --developer … --reviewer …

Advanced (CI/offline only): ork practice
"""

_FOOTER = """\
Need commands?  ork --help   |   ork tui -> /help
Product rules:  docs/product/PRODUCT_PRINCIPLES.md
"""


def helpers_detected(workspace: Path | None = None) -> bool:
    """True when doctor sees OpenCode on PATH. Presentation only — not selection."""
    from orkestrator.workspace_ops import doctor_report

    report = doctor_report(workspace or DEFAULT_WORKSPACE)
    return bool(report.get("opencode_on_path"))


def build_onboard_text(workspace: Path | None = None) -> str:
    """CLI + TUI shared onboard. Branches on detection; never auto-selects live."""
    branch = _LIVE_NEXT if helpers_detected(workspace) else _PRACTICE_NEXT
    return WHAT_IS + "\n" + _CORE_STEPS + "\n" + branch + "\n" + _FOOTER


ONBOARD_TEXT = WHAT_IS + "\n" + _CORE_STEPS + "\n" + _PRACTICE_NEXT + "\n" + _FOOTER
FIVE_MINUTE = _CORE_STEPS
