"""TUI-UX-001 — conversational intent + presentation (no Runtime)."""

from __future__ import annotations

import ast
from io import StringIO
from pathlib import Path

from orkestrator.tui import parse_line, render_splash, run_tui
from orkestrator.tui_intent import present_result, resolve_natural


def test_nl_health_check_maps_to_doctor() -> None:
    assert parse_line("run a health check", want_json=False) == ["doctor"]
    assert parse_line("show my running jobs", want_json=False) == ["jobs"]
    assert parse_line("export the latest job", want_json=False) == ["export", "latest"]
    assert parse_line("show helpers", want_json=False) == ["crews"]
    assert parse_line("where are my reports", want_json=False) == ["export", "latest"]


def test_nl_job_request_still_runs() -> None:
    assert parse_line("Build a hello", want_json=False) == ["run", "Build a hello"]


def test_nl_ambiguous_asks_clarify() -> None:
    cmd = parse_line("show", want_json=False)
    assert cmd is not None and cmd[0] == "__clarify__"


def test_slash_history_and_crew() -> None:
    assert parse_line("/history", want_json=False) == ["jobs"]
    assert parse_line("/crew", want_json=False) == ["crews"]
    assert parse_line("/workspace", want_json=False) == ["__status__"]
    assert parse_line("/settings", want_json=False) == ["__settings__"]


def test_present_doctor_is_conversational() -> None:
    plain = (
        "Orkestrator version 0.1.0\n\nEverything looks ready.\n\n"
        "Your workspace: /tmp/ws\nSaved jobs: 0  |  Sessions: 1\n"
        "OpenCode helper: not found on PATH (other helpers may still work)\n"
    )
    text = present_result(["doctor"], 0, plain, "", want_json=False)
    assert "Workshop check complete" in text
    assert "Runtime Health" in text
    assert "Next" in text
    assert "{" not in text or "severity" not in text


def test_present_error_friendly() -> None:
    text = present_result(["export", "latest"], 2, "", "no jobs", want_json=False)
    assert "Couldn't complete" in text
    assert "Suggestion" in text


def test_intent_modules_no_runtime_imports() -> None:
    root = Path(__file__).resolve().parents[1] / "src" / "orkestrator"
    for name in ("tui.py", "tui_chat.py", "tui_intent.py"):
        tree = ast.parse((root / name).read_text(encoding="utf-8"))
        imports: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        assert not any("runtime" in i for i in imports), name
        assert not any(i.endswith(".adapters") or ".adapters." in i for i in imports), name


def test_classic_nl_doctor_then_quit(tmp_path: Path) -> None:
    stdin = StringIO("run a health check\n/quit\n")
    stdout = StringIO()
    assert run_tui(workspace=tmp_path, stdin=stdin, stdout=stdout) == 0
    text = stdout.getvalue()
    assert "Workshop check complete" in text or "doctor" in text.lower()
    assert "Ready, WarBoss" in text
    assert "→ ork" in text or "doctor" in text


def test_splash_ready_warboss() -> None:
    text = render_splash(workspace=Path("."))
    assert "Ready, WarBoss" in text
    assert "ORK" in text
    assert "/connect" in text or "Practice Workshop" in text or "No Helper" in text


def test_resolve_natural_help() -> None:
    intent = resolve_natural("help", live=False, want_json=False)
    assert intent.kind == "meta"
    assert intent.argv == ["__help__"]


def test_nl_practice_job_maps_to_practice() -> None:
    assert parse_line("run practice", want_json=False) == ["practice"]
    assert parse_line("run the demo", want_json=False) == ["practice"]
    assert parse_line("/demo", want_json=False) == ["practice"]
