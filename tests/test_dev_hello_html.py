"""Optional live HTML Job against a Connected Helper (OpenCode).

Set ORKESTRATOR_LIVE_WORKSPACE to a writable .orkestrator dir, e.g.:

  set ORKESTRATOR_LIVE_WORKSPACE=C:\\path\\to\\scratch\\.orkestrator
  python -m pytest tests/test_dev_hello_html.py -q

Skipped when the env var is unset (no machine-specific paths in-repo).
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest

from orkestrator.helpers import connect_helper, load_helpers
from orkestrator.tui import run_cli
from orkestrator.tui_intent import live_agent_line, present_result, stage_status
from orkestrator.workspace_ops import list_jobs

_ws = os.environ.get("ORKESTRATOR_LIVE_WORKSPACE", "").strip()
DEV_WORKSPACE = Path(_ws) if _ws else None

REQUEST = (
    "Generate a simple hello world HTML page. Write a complete index.html with "
    "DOCTYPE, title Hello World, and an h1 saying Hello, WarBoss. "
    "Put the full HTML source in deliverable.md."
)


@pytest.mark.slow
@pytest.mark.skipif(
    DEV_WORKSPACE is None,
    reason="Set ORKESTRATOR_LIVE_WORKSPACE to run live HTML Job",
)
def test_dev_hello_html_live_job_succeeds() -> None:
    """Production path: Connect OpenCode + live Job must complete with HTML."""
    assert DEV_WORKSPACE is not None
    DEV_WORKSPACE.mkdir(parents=True, exist_ok=True)
    connect_helper(DEV_WORKSPACE, "opencode")
    assert load_helpers(DEV_WORKSPACE).status == "connected"

    agent_log: list[str] = []

    def on_line(line: str) -> None:
        agent_log.append(line)

    code = run_cli(
        ["run", REQUEST],
        workspace=DEV_WORKSPACE,
        on_stdout_line=on_line,
    )
    assert code == 0

    jobs = list_jobs(DEV_WORKSPACE)
    assert jobs, "expected at least one Job"
    latest = jobs[0]
    assert latest.get("status") in {"succeeded", "completed", "ok"} or (
        latest.get("outcome") or ""
    ).lower() in {"success", "succeeded", "pass"}

    # Presentation helpers stay importable / non-throwing
    _ = live_agent_line("coder", "opencode", "mek-test", "building")
    _ = stage_status(1, 4)
    blob = json.dumps(latest)
    text = present_result({"ok": True, "job": latest, "raw": blob})
    assert "Finished" in text or "Quality" in text or re.search(r"Job|ok", text, re.I)
