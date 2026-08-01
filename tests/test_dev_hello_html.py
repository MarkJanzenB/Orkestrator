"""Dev HTML Job — LIVE production path (Connected Helper), not Practice Workshop.

Workspace: D:\\Others\\Personal\\Orkestrator Tests\\.orkestrator

Run (slow — calls OpenCode):
  python -m pytest tests/test_dev_hello_html.py -q
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from orkestrator.helpers import connect_helper, load_helpers
from orkestrator.tui import run_cli
from orkestrator.tui_intent import live_agent_line, present_result, stage_status
from orkestrator.workspace_ops import list_jobs

DEV_ROOT = Path(r"D:\Others\Personal\Orkestrator Tests")
DEV_WORKSPACE = DEV_ROOT / ".orkestrator"

REQUEST = (
    "Generate a simple hello world HTML page. Write a complete index.html with "
    "DOCTYPE, title Hello World, and an h1 saying Hello, WarBoss. "
    "Put the full HTML source in deliverable.md."
)


@pytest.mark.slow
def test_dev_hello_html_live_job_succeeds() -> None:
    """Production path: Connect OpenCode + live Job must complete with HTML."""
    DEV_ROOT.mkdir(parents=True, exist_ok=True)
    DEV_WORKSPACE.mkdir(parents=True, exist_ok=True)
    connect_helper(DEV_WORKSPACE, "opencode")
    assert load_helpers(DEV_WORKSPACE).status == "connected"

    agent_log: list[str] = []
    bars: list[str] = []

    def on_line(line: str) -> None:
        s = line.strip()
        if not s:
            return
        display, stage = live_agent_line(s, request=REQUEST)
        if display is None or stage is None or stage == "result":
            if stage == "result":
                bars.append(stage_status("result"))
            return
        agent_log.append(display)
        bars.append(
            stage_status(stage, active=display if display.startswith("(") else None)
        )

    code, out, err = run_cli(
        ["--workspace", str(DEV_WORKSPACE), "run", REQUEST],
        on_stdout_line=on_line,
    )
    assert code == 0, f"Live Job failed:\n{out}\n{err}"
    assert agent_log, "expected live Agent log"
    assert any("■" in b for b in bars)

    presented = present_result(
        ["run", REQUEST], 0, out, err, want_json=False, skip_progress=True
    )
    assert "Finished successfully" in presented
    assert "PASS" in presented

    jobs = list_jobs(DEV_WORKSPACE)
    assert jobs and jobs[0].status == "completed"
    assert jobs[0].validation_passed is True

    snap = json.loads(jobs[0].path.read_text(encoding="utf-8"))
    arts = snap.get("artifacts") or {}
    body = "\n".join(str(v) for v in arts.values())
    assert "<html" in body.lower() or "<!doctype" in body.lower()
    assert "hello" in body.lower() and "warboss" in body.lower()

    m = re.search(r"```html\s*(.*?)```", body, re.S | re.I)
    assert m, "expected fenced HTML in deliverable"
    html_path = DEV_ROOT / "index.html"
    html_path.write_text(m.group(1).strip() + "\n", encoding="utf-8")
    assert html_path.is_file()
    assert "<h1>Hello, WarBoss</h1>" in html_path.read_text(encoding="utf-8")
