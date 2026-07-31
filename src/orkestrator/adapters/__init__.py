"""Compatibility exports — default registry includes real crews (EC-001A)."""

from orkestrator.adapters.base import AdapterContext, AdapterResult, ProviderAdapter
from orkestrator.adapters.registry import default_registry, full_registry, real_crews

__all__ = [
    "AdapterContext",
    "AdapterResult",
    "ProviderAdapter",
    "default_registry",
    "full_registry",
    "real_crews",
]
