"""ALPHA-010 — packaging / version reporting smoke (no runtime behavior)."""

from __future__ import annotations

import pytest

from orkestrator import __version__
from orkestrator.cli import main


def test_package_version_is_set() -> None:
    assert __version__
    assert __version__ == "0.1.0"


def test_cli_version_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    out = capsys.readouterr().out.strip()
    assert out == f"Orkestrator {__version__}"
