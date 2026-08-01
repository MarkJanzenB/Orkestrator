"""Live Agent log streaming (presentation only)."""

from __future__ import annotations

from pathlib import Path

from orkestrator.helpers import enable_practice_workshop
from orkestrator.tui import run_cli
from orkestrator.tui_intent import live_agent_line, present_result, stage_status


def test_live_agent_line_maps_skin() -> None:
    text, stage = live_agent_line(
        "Got your request.", request="build a website landing page"
    )
    assert text is not None and "delegating" in text.lower()
    assert stage == "start"
    text, stage = live_agent_line(
        "developer is working (helper: mock-alpha, mek: abcd1234ef00)...",
        request="build a website landing page",
    )
    assert text is not None and "Coder Mek" in text
    assert "abcd1234ef00" in text
    assert stage == "developer"
    text, stage = live_agent_line("-- Result --", request="x")
    assert text is None and stage == "result"


def test_active_mek_line_provider_agnostic() -> None:
    text, stage = live_agent_line(
        "developer is working (helper: claude-code, mek: deadbeefcafe)...",
        request="fix auth",
    )
    assert stage == "developer"
    assert text is not None
    assert "Coder Mek" in text
    assert "Claude Code" in text
    assert "deadbeefcafe" in text
    assert "building" in text
    text, stage = live_agent_line(
        "planner is working (helper: cursor, mek: 112233445566)...",
        request="x",
    )
    assert "Cursor" in (text or "")
    assert "Planner Mek" in (text or "")
    bar = stage_status("developer", active=text if False else None)
    active = live_agent_line(
        "developer is working (helper: ollama, mek: aabbccddeeff)...", request="x"
    )[0]
    assert active is not None
    assert "Ollama" in stage_status("developer", active=active)


def test_stage_status_bar() -> None:
    assert "■" in stage_status("developer")
    assert "Coder Mek" in stage_status("developer")
    assert stage_status("start").count("■") == 1
    assert stage_status("foreman").count("■") == 1
    assert stage_status("planner").count("■") == 2
    assert stage_status("developer").count("■") == 3
    assert stage_status("reviewer").count("■") == 4
    assert "[" in stage_status("developer") and "]" in stage_status("developer")


def test_run_cli_streams_stdout_lines(tmp_path: Path) -> None:
    enable_practice_workshop(tmp_path)
    lines: list[str] = []

    def on_line(line: str) -> None:
        if line.strip():
            lines.append(line.strip())

    code, out, _err = run_cli(
        ["--workspace", str(tmp_path), "practice"],
        on_stdout_line=on_line,
    )
    assert code == 0
    assert any("Got your request" in ln or "Starting the team" in ln for ln in lines)
    assert "-- Result --" in out or "Finished successfully" in out
    assert len(lines) >= 3


def test_hello_world_html_shows_progress_bar(tmp_path: Path) -> None:
    """Operator ask: generate hello world HTML — must see staged progress bars."""
    enable_practice_workshop(tmp_path)
    request = "generate a hello world HTML page"

    raw_lines: list[str] = []
    agent_log: list[str] = []
    bars: list[str] = []
    stages: list[str] = []

    def on_line(line: str) -> None:
        s = line.strip()
        if not s:
            return
        raw_lines.append(s)
        display, stage = live_agent_line(s, request=request)
        if stage == "result":
            bars.append(stage_status("result"))
            stages.append("result")
            return
        if display is None or stage is None:
            return
        agent_log.append(display)
        stages.append(stage)
        bar = stage_status(stage, active=display if display.startswith("(") else None)
        bars.append(bar)
        if stage in {"start", "foreman", "planner", "developer", "reviewer", "result"}:
            assert "■" in bar, f"expected progress bar squares in {bar!r} stage={stage}"
            assert "□" in bar or bar.count("■") == 4

    code, out, err = run_cli(
        ["--workspace", str(tmp_path), "run", request],
        on_stdout_line=on_line,
    )
    assert code == 0, err or out
    assert raw_lines, "CLI must emit live progress lines"
    assert agent_log, "Agent log must show Mek activity"
    assert any("■" in b for b in bars), "must see progress bar ■ marks"
    assert any("□" in b for b in bars), "must see unfilled □ marks mid-run"

    # Progress must advance across Mob stages (not a single stuck bar).
    filled = [b.count("■") for b in bars if "■" in b]
    assert filled, "no filled stages"
    assert max(filled) >= 3, f"expected bar to reach coder/reviewer; got {filled}"
    assert len(set(stages) & {"start", "foreman", "planner", "developer", "reviewer"}) >= 2

    # Web genre wording for an HTML ask
    joined = "\n".join(agent_log).lower()
    assert "mek" in joined
    assert "site" in joined or "page" in joined or "delegating" in joined

    presented = present_result(
        ["run", request], 0, out, err, want_json=False, skip_progress=True
    )
    assert "Finished successfully" in presented
    assert "Quality" in presented and "PASS" in presented
