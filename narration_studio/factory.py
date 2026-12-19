"""Factories for optional built-in providers; no model dependencies load here."""
from .registry import ProviderRegistry
from .providers.chatterbox_persian import ChatterboxPersianProvider

def create_default_registry(device: str = "auto") -> ProviderRegistry:
    registry = ProviderRegistry()
    registry.register(ChatterboxPersianProvider(device=device))
    return registry
