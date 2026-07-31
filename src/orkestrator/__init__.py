"""Orkestrator AgentOS MVP package."""

from __future__ import annotations

try:
    from importlib.metadata import PackageNotFoundError, version
except ImportError:  # pragma: no cover
    from importlib_metadata import PackageNotFoundError, version  # type: ignore

try:
    __version__ = version("orkestrator")
except PackageNotFoundError:  # source tree without install
    __version__ = "0.1.0"

__all__ = ["__version__"]
