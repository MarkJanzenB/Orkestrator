"""Crew registries — mocks + real providers. Kernel stays provider-agnostic."""

from __future__ import annotations

from orkestrator.adapters.base import ProviderAdapter
from orkestrator.adapters.claude_crew import ClaudeCodeAdapter
from orkestrator.adapters.cursor_crew import CursorAdapter
from orkestrator.adapters.mocks import default_registry as mock_registry
from orkestrator.adapters.ollama_crew import OllamaAdapter
from orkestrator.adapters.opencode_crew import (
    opencode_alt,
    opencode_default,
    opencode_ollama,
    opencode_openai,
    opencode_openrouter,
)


def real_crews() -> dict[str, ProviderAdapter]:
    crews: list[ProviderAdapter] = [
        opencode_default(),
        opencode_alt(),
        opencode_openrouter(),
        opencode_ollama(),
        opencode_openai(),
        OllamaAdapter(),
        ClaudeCodeAdapter(),
        CursorAdapter(),
    ]
    return {c.name: c for c in crews}


def full_registry() -> dict[str, ProviderAdapter]:
    reg = mock_registry()
    reg.update(real_crews())
    return reg


def default_registry() -> dict[str, ProviderAdapter]:
    """Install-time default: mocks + reals (unhealthy reals simply fail assign)."""
    return full_registry()
