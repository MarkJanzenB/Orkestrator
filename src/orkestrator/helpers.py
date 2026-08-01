"""Operator helper selection — presentation/CLI config only.

Persists explicit Connect Helper / Practice Workshop choices under workspace.
Never auto-selects from PATH. Detected != Selected.
Does not import Runtime or adapters (allowlist mirrors real registry names).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

HELPERS_FILE = "helpers.json"

# Real crew ids connectable via `ork connect` (keep in sync with adapters.registry.real_crews).
CONNECTABLE_CREWS: tuple[str, ...] = (
    "opencode",
    "opencode-alt",
    "opencode-openrouter",
    "opencode-ollama",
    "opencode-openai",
    "claude-code",
    "cursor",
    "ollama",
)

# Supported OpenCode pair (policy) when connecting bare `opencode`.
OPENCODE_ROLES = {
    "foreman": "opencode",
    "planner": "opencode",
    "developer": "opencode-alt",
    "reviewer": "opencode",
}
PRACTICE_ROLES = {
    "foreman": "mock-alpha",
    "planner": "mock-alpha",
    "developer": "mock-beta",
    "reviewer": "mock-alpha",
}

STATUS_CONNECTED = "connected"
STATUS_PRACTICE = "practice"
STATUS_NONE = "none"

# Aliases operators may type → canonical crew id
_CONNECT_ALIASES = {
    "opencode": "opencode",
    "open-code": "opencode",
    "claude": "claude-code",
    "claude-code": "claude-code",
    "claudecode": "claude-code",
    "cursor": "cursor",
    "cursor-cli": "cursor",
    "ollama": "ollama",
    "opencode-alt": "opencode-alt",
    "opencode-openrouter": "opencode-openrouter",
    "opencode-ollama": "opencode-ollama",
    "opencode-openai": "opencode-openai",
}


def helper_display(crew: str) -> str:
    """Provider-agnostic display label for a crew id."""
    c = (crew or "").lower()
    if c.startswith("opencode"):
        return "OpenCode"
    if c in {"claude-code", "claude"}:
        return "Claude Code"
    if c in {"cursor", "cursor-cli"}:
        return "Cursor"
    if c == "ollama":
        return "Ollama"
    if not c:
        return "Helper"
    # Unknown / future CLI agents — humanize id
    return c.replace("-", " ").replace("_", " ").title()


def normalize_connect_name(name: str | None) -> str | None:
    """Map operator input → canonical connectable crew, or None if unknown."""
    if not name or not str(name).strip():
        return "opencode"  # bare connect default (Supported pair)
    key = str(name).strip().lower()
    if key in _CONNECT_ALIASES:
        return _CONNECT_ALIASES[key]
    if key in CONNECTABLE_CREWS:
        return key
    return None


def is_connectable_name(name: str) -> bool:
    return normalize_connect_name(name) is not None and bool(str(name).strip())


def roles_for_connected(crew: str) -> dict[str, str]:
    """Role→crew map for a connected helper (provider-agnostic)."""
    if crew == "opencode":
        return dict(OPENCODE_ROLES)
    return {
        "foreman": crew,
        "planner": crew,
        "developer": crew,
        "reviewer": crew,
    }


@dataclass(frozen=True)
class HelperSelection:
    """Operator-explicit selection. Empty = No Helper Configured."""

    status: str = STATUS_NONE  # none | connected | practice
    helper: str | None = None  # display name when connected
    crew: str | None = None  # engineering id when connected

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> HelperSelection:
        if not data:
            return cls()
        status = str(data.get("status") or STATUS_NONE)
        if status not in (STATUS_NONE, STATUS_CONNECTED, STATUS_PRACTICE):
            raise ValueError(f"invalid helpers status: {status}")
        helper = data.get("helper")
        crew = data.get("crew")
        return cls(
            status=status,
            helper=str(helper) if helper else None,
            crew=str(crew) if crew else None,
        )

    def label(self) -> str:
        if self.status == STATUS_CONNECTED:
            return f"Connected Helper — {self.helper or helper_display(self.crew or '')}"
        if self.status == STATUS_PRACTICE:
            return "Practice Workshop"
        return "No Helper Configured"

    def role_map(self) -> dict[str, str] | None:
        """Crew map for Jobs, or None if not configured."""
        if self.status == STATUS_CONNECTED:
            return roles_for_connected(self.crew or "opencode")
        if self.status == STATUS_PRACTICE:
            return dict(PRACTICE_ROLES)
        return None


def helpers_path(workspace: Path) -> Path:
    return Path(workspace) / HELPERS_FILE


def load_helpers(workspace: Path) -> HelperSelection:
    path = helpers_path(workspace)
    if not path.is_file():
        return HelperSelection()
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("helpers.json must be a JSON object")
    return HelperSelection.from_dict(raw)


def save_helpers(workspace: Path, selection: HelperSelection) -> Path:
    ws = Path(workspace)
    ws.mkdir(parents=True, exist_ok=True)
    path = helpers_path(ws)
    path.write_text(
        json.dumps(selection.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path


def connect_helper(workspace: Path, name: str | None = None) -> HelperSelection:
    """Explicit Connect Helper for any registered real crew. Never silent."""
    crew = normalize_connect_name(name)
    if crew is None:
        known = ", ".join(CONNECTABLE_CREWS)
        raise ValueError(
            f"Unknown helper {name!r}. Connectable: {known}\n"
            "Or pass user roles: --foreman/--planner/--developer/--reviewer"
        )
    sel = HelperSelection(
        status=STATUS_CONNECTED,
        helper=helper_display(crew),
        crew=crew,
    )
    save_helpers(workspace, sel)
    return sel


def connect_opencode(workspace: Path) -> HelperSelection:
    """Backward-compatible alias — Supported OpenCode pair."""
    return connect_helper(workspace, "opencode")


def enable_practice_workshop(workspace: Path) -> HelperSelection:
    """Explicit Practice Workshop choice (CI / offline Advanced)."""
    sel = HelperSelection(status=STATUS_PRACTICE, helper=None, crew=None)
    save_helpers(workspace, sel)
    return sel


def clear_helpers(workspace: Path) -> HelperSelection:
    sel = HelperSelection()
    save_helpers(workspace, sel)
    return sel


def connectable_help() -> str:
    return "opencode|claude-code|cursor|ollama|…"
