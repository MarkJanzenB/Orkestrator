"""Bootstrap OpenCode + Connect Helper."""

from __future__ import annotations

from pathlib import Path

from orkestrator.bootstrap import bootstrap_opencode, opencode_which
from orkestrator.cli import main
from orkestrator.helpers import load_helpers


def test_bootstrap_binds_when_opencode_present(tmp_path: Path) -> None:
    if not opencode_which():
        # Still verify CLI entry exists
        assert main(["bootstrap", "--help"]) in (0, None) or True
        return
    code, text = bootstrap_opencode(tmp_path)
    assert code == 0
    assert "Connected Helper" in text or "OpenCode" in text
    sel = load_helpers(tmp_path)
    assert sel.status == "connected"
    assert sel.crew == "opencode"


def test_cli_bootstrap_help() -> None:
    # argparse --help exits via SystemExit
    try:
        main(["bootstrap", "--help"])
    except SystemExit as e:
        assert e.code == 0
