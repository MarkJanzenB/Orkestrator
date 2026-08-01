"""Provider-agnostic Connect Helper."""

from __future__ import annotations

from pathlib import Path

from orkestrator.cli import main
from orkestrator.helpers import (
    connect_helper,
    helper_display,
    load_helpers,
    roles_for_connected,
)


def test_helper_display_agnostic() -> None:
    assert helper_display("opencode") == "OpenCode"
    assert helper_display("opencode-alt") == "OpenCode"
    assert helper_display("claude-code") == "Claude Code"
    assert helper_display("cursor") == "Cursor"
    assert helper_display("ollama") == "Ollama"
    assert "Freecode" in helper_display("freecode") or helper_display("freecode") == "Freecode"


def test_connect_claude_and_cursor(tmp_path: Path) -> None:
    assert main(["--workspace", str(tmp_path), "connect", "claude-code"]) == 0
    sel = load_helpers(tmp_path)
    assert sel.status == "connected"
    assert sel.crew == "claude-code"
    assert sel.helper == "Claude Code"
    assert roles_for_connected("claude-code")["developer"] == "claude-code"

    assert main(["--workspace", str(tmp_path), "connect", "cursor"]) == 0
    sel = load_helpers(tmp_path)
    assert sel.crew == "cursor"
    assert roles_for_connected("cursor")["foreman"] == "cursor"


def test_connect_unknown_lists_options(tmp_path: Path) -> None:
    assert main(["--workspace", str(tmp_path), "connect", "freecode"]) == 2


def test_connect_opencode_keeps_supported_pair(tmp_path: Path) -> None:
    connect_helper(tmp_path, "opencode")
    roles = load_helpers(tmp_path).role_map()
    assert roles is not None
    assert roles["developer"] == "opencode-alt"
    assert roles["planner"] == "opencode"
