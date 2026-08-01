"""PRODUCTION-UX-01 + TUI-PRODUCTION-02 — presentation wrappers (no Runtime)."""

from __future__ import annotations

import ast
from pathlib import Path

from orkestrator.tui import render_splash
from orkestrator.tui_intent import (
    present_result,
    readiness_checks,
    status_footer,
)


def test_present_job_production_block() -> None:
    raw = (
        "Got your request.\nStarting the team...\n"
        "Team lead is ready (helper: mock-alpha).\n"
        "Team is set: planner, developer, and reviewer.\n"
        "planner is working (helper: mock-alpha)...\n"
        "Checking the results...\n"
        "-- Result --\n"
        "Finished successfully\n"
        "Quality check: passed\n"
        "Job reference: a45fff66-1234-5678\n"
        "Timeline events: 4\n"
        "Files produced:\n"
        "  - plan.md\n"
        "  - deliverable.md\n"
        "  - review.md\n"
        "\n"
        "Saved under: workspace/.orkestrator/sessions/s1\n"
        "Logbook: workspace/.orkestrator/sessions/s1/logbook\n"
        "Next: ork export latest  |  ork jobs  |  ork doctor\n"
    )
    text = present_result(["run", "build login"], 0, raw, "", want_json=False)
    assert "Finished successfully." in text
    assert "Quality" in text and "PASS" in text
    assert "• plan.md" in text
    assert "• deliverable.md" in text
    assert "Saved" in text and "sessions/s1" in text
    assert "Reference" in text and "A45FFF66" in text
    assert "Oi boss" in text or "Ready for your next request" in text
    assert "Next" in text and "export latest" in text
    assert "Orkestrator Mek" in text or "delegating" in text
    assert "Coder Mek" in text or "Planner Mek" in text
    assert "Reviewer Mek" in text
    # wrap, don't dump Tip/CLI chrome
    assert "-- Result --" not in text
    assert "Timeline events" not in text


def test_mek_genre_web_and_security() -> None:
    from orkestrator.tui_intent import guess_genre

    assert guess_genre("Simple website with animations and a banner") == "web"
    assert guess_genre("Audit auth for XSS vulnerabilities") == "security"
    raw = (
        "Got your request.\nStarting the team...\n"
        "Team lead is ready (helper: x).\n"
        "developer is working (helper: x)...\n"
        "Checking the results...\n"
        "-- Result --\nFinished successfully\nQuality check: passed\n"
        "Job reference: deadbeef-0000\nSaved under: /tmp/s\n"
    )
    text = present_result(
        ["run", "Simple website with animations and a banner"],
        0,
        raw,
        "",
        want_json=False,
    )
    assert "site" in text.lower()
    assert "Coder Mek building the pages" in text
    assert "Oi boss — the site Job's done!" in text
    sec = present_result(
        ["run", "fix auth for XSS vulnerabilities"],
        0,
        raw,
        "",
        want_json=False,
    )
    assert "vulnerabilities" in sec


def test_present_doctor_next_actions() -> None:
    plain = (
        "Orkestrator version 0.1.0\n\nEverything looks ready.\n\n"
        "Your workspace: /tmp/ws\nSaved jobs: 0  |  Sessions: 1\n"
        "OpenCode helper: not found on PATH (other helpers may still work)\n"
    )
    text = present_result(["doctor"], 0, plain, "", want_json=False)
    assert "Workshop check complete" in text
    assert "Runtime Health" in text
    assert "PASS" in text
    assert "Next" in text
    assert "/connect" in text or "connect helper" in text.lower()


def test_present_jobs_and_export_next() -> None:
    jobs = present_result(["jobs"], 0, "No jobs yet.\nStart with: ork doctor\n", "", want_json=False)
    assert "Next" in jobs
    assert "•" in jobs
    exp = present_result(["export", "latest"], 0, "Wrote report to exports/x.md\n", "", want_json=False)
    assert "Export ready" in exp
    assert "Next" in exp


def test_readiness_dashboard_labels() -> None:
    fields = {
        "Workspace": "/tmp/ws",
        "Runtime": "Ready (ork 0.1.0)",
        "Jobs": "2",
        "Session": "1",
    }
    text = readiness_checks(fields, helper_label="No Helper Configured")
    assert "Workspace Ready" in text
    assert "Connected Helper" in text
    assert "No Helper Configured" in text
    assert "Runtime Health" in text
    assert "Session" in text and "Jobs" in text
    assert "Ready, WarBoss" in text
    footer = status_footer(fields, live=False, helper_label="Practice Workshop")
    assert "Helper: Practice Workshop" in footer
    assert "mock-alpha" not in footer


def test_splash_hides_mock_ids() -> None:
    text = render_splash(workspace=Path("."))
    assert "mock-alpha" not in text
    assert "mock-beta" not in text
    assert "Ready, WarBoss" in text
    assert "Workspace" in text
    assert "Runtime Health" in text or "Connected Helper" in text


def test_json_passthrough_unchanged() -> None:
    raw = '{"ok": true, "crew": "mock-alpha"}\n'
    text = present_result(["doctor", "--json"], 0, raw, "", want_json=True)
    assert text == raw


def test_tui_modules_no_runtime_imports() -> None:
    root = Path(__file__).resolve().parents[1] / "src" / "orkestrator"
    for name in ("tui.py", "tui_chat.py", "tui_intent.py", "helpers.py", "skin.py"):
        tree = ast.parse((root / name).read_text(encoding="utf-8"))
        imports: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        assert not any("runtime" in i for i in imports), name
        assert not any(i.endswith(".adapters") or ".adapters." in i for i in imports), name


def test_present_error_has_next() -> None:
    text = present_result(["run", "x"], 2, "", "No Helper Configured", want_json=False)
    assert "What happened" in text
    assert "Next" in text


def test_present_error_skips_boot_banner() -> None:
    out = (
        "Orkestrator is ready.\n\n"
        "Got your request.\nStarting the team...\n"
        "Did not succeed\n"
        "Details: adapter timeout\n"
        "Quality check: did not pass\n"
    )
    text = present_result(["run", "build site"], 1, out, "", want_json=False)
    assert "Orkestrator is ready" not in text.split("What happened", 1)[1].split("Suggestion", 1)[0]
    assert "Did not succeed" in text or "adapter timeout" in text
