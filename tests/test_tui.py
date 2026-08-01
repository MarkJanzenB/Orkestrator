"""ARCH-003 / PRODUCTION-READINESS-02 TUI skin — presentation only; drives CLI."""

from __future__ import annotations

import ast
from io import StringIO
from pathlib import Path

from orkestrator.tui import parse_line, render_splash, run_tui, SPLASH_ART


def test_splash_contains_ork_and_authority() -> None:
    text = render_splash(workspace=Path("."))
    assert "ORK" in text
    assert "Runtime owns reality" in text
    assert "Workers only propose" in text
    assert "Runtime decides" in text
    assert "/connect" in text or "Connect Helper" in text
    assert any(line.strip() for line in SPLASH_ART.splitlines())


def test_parse_plain_request_goes_to_run() -> None:
    assert parse_line("Build a hello", want_json=False) == ["run", "Build a hello"]


def test_parse_connect_and_live_alias() -> None:
    assert parse_line("/connect", want_json=False) == ["connect"]
    assert parse_line("/live", want_json=False) == ["connect"]
    assert parse_line("/connect claude-code", want_json=False) == ["connect", "claude-code"]
    assert parse_line("/connect cursor", want_json=False) == ["connect", "cursor"]


def test_parse_practice_workshop() -> None:
    assert parse_line("/practice", want_json=False) == ["__practice_ws__"]


def test_parse_plain_in_live_mode_uses_opencode() -> None:
    argv = parse_line("create a Vite site", want_json=False, live=True)
    assert argv is not None
    assert argv[:3] == ["--registry", "real", "run"]
    assert "create a Vite site" in argv
    assert "opencode-alt" in argv


def test_parse_live_oneshot_uses_supported_pair() -> None:
    argv = parse_line("/live Tiny greeting", want_json=False)
    assert argv is not None
    assert argv[:3] == ["--registry", "real", "run"]
    assert "opencode" in argv and "opencode-alt" in argv


def test_onboard_cli_prints_production_path() -> None:
    from orkestrator.cli import main
    import io
    from contextlib import redirect_stdout

    buf = io.StringIO()
    with redirect_stdout(buf):
        assert main(["onboard"]) == 0
    text = buf.getvalue()
    assert "Production-first" in text
    assert "ork doctor" in text
    assert "ork connect" in text or "Connect Helper" in text
    assert "claude-code" in text or "role flags" in text or "Detected" in text


def test_onboard_branches_on_helper_detection(tmp_path: Path, monkeypatch) -> None:
    from orkestrator import onboard

    monkeypatch.setattr(onboard, "helpers_detected", lambda workspace=None: True)
    live = onboard.build_onboard_text(tmp_path)
    assert "Helpers detected" in live
    assert "ork connect" in live

    monkeypatch.setattr(onboard, "helpers_detected", lambda workspace=None: False)
    practice = onboard.build_onboard_text(tmp_path)
    assert "No supported live helpers" in practice
    assert "ork connect" in practice
    assert "ork practice" in practice or "role flags" in practice or "Advanced" in practice


def test_format_jobs_empty_points_to_doctor() -> None:
    from orkestrator.skin import format_jobs

    text = format_jobs([])
    assert "No jobs yet" in text
    assert "ork doctor" in text
    assert "ork connect" in text
    assert "ork connect" in text or "ork onboard" in text


def test_parse_palette_is_help() -> None:
    assert parse_line("/palette", want_json=False) == ["__help__"]


def test_parse_onboard() -> None:
    assert parse_line("/onboard", want_json=False) == ["__onboard__"]


def test_run_cli_from_worker_thread_completes_practice(tmp_path: Path) -> None:
    """HOTFIX-TUI-001: Textual workers call run_cli off main thread; SIGINT must not crash."""
    import concurrent.futures

    from orkestrator.tui import run_cli

    def work() -> tuple[int, str, str]:
        return run_cli(["--workspace", str(tmp_path), "practice"])

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        code, out, err = pool.submit(work).result(timeout=120)
    blob = out + err
    assert "signal only works in main thread" not in blob
    assert code == 0
    assert "Practice Workshop" in out or "Finished successfully" in out


def test_demo_alias_still_works(tmp_path: Path) -> None:
    from orkestrator.tui import run_cli

    code, out, _err = run_cli(["--workspace", str(tmp_path), "demo"])
    assert code == 0
    assert "Practice Workshop" in out


def test_connect_persists_helper(tmp_path: Path) -> None:
    from orkestrator.cli import main
    from orkestrator.helpers import load_helpers
    import io
    from contextlib import redirect_stdout

    buf = io.StringIO()
    with redirect_stdout(buf):
        assert main(["--workspace", str(tmp_path), "connect"]) == 0
    assert "Connected Helper" in buf.getvalue()
    sel = load_helpers(tmp_path)
    assert sel.status == "connected"
    assert sel.helper == "OpenCode"


def test_run_without_helper_is_blocked(tmp_path: Path) -> None:
    from orkestrator.cli import main
    import io
    from contextlib import redirect_stdout

    buf = io.StringIO()
    with redirect_stdout(buf):
        code = main(["--workspace", str(tmp_path), "run", "hello"])
    assert code == 2
    assert "No Helper Configured" in buf.getvalue()


def test_parse_quit() -> None:
    assert parse_line("/quit", want_json=False) is None


def test_tui_module_does_not_import_runtime() -> None:
    """Skin must not bind Runtime for Job ownership."""
    root = Path(__file__).resolve().parents[1] / "src" / "orkestrator"
    for name in ("tui.py", "tui_chat.py", "tui_intent.py", "helpers.py"):
        tree = ast.parse((root / name).read_text(encoding="utf-8"))
        imports: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        assert not any("runtime" in i for i in imports), name
        assert not any(i.endswith(".adapters") or ".adapters." in i for i in imports), name


def test_tui_connect_then_practice(tmp_path: Path) -> None:
    stdin = StringIO("/connect\n/mode\n/practice\n/quit\n")
    stdout = StringIO()
    assert run_tui(workspace=tmp_path, stdin=stdin, stdout=stdout) == 0
    text = stdout.getvalue()
    assert "Connected Helper" in text or "OpenCode" in text
    assert "Practice Workshop" in text


def test_tui_onboard_then_quit(tmp_path: Path) -> None:
    stdin = StringIO("/onboard\n/quit\n")
    stdout = StringIO()
    assert run_tui(workspace=tmp_path, stdin=stdin, stdout=stdout) == 0
    text = stdout.getvalue()
    assert "Production-first" in text or "doctor" in text.lower() or "Connect" in text
    assert "practice" in text.lower() or "/connect" in text or "Helper" in text


def test_tui_chat_doctor_then_quit(tmp_path: Path) -> None:
    stdin = StringIO("/doctor\n/quit\n")
    stdout = StringIO()
    code = run_tui(workspace=tmp_path, stdin=stdin, stdout=stdout)
    assert code == 0
    text = stdout.getvalue()
    assert "ORK" in text
    assert ">" in text
    assert "doctor" in text.lower() or "Workspace" in text or "ready" in text.lower() or "Doctor" in text
