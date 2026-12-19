"""Factories for optional providers; model dependencies remain lazy."""
from .registry import ProviderRegistry
from .providers.chatterbox_persian import ChatterboxPersianProvider
from .providers.parsvoice_xtts import ParsVoiceXTTSProvider
from .providers.gemini_tts import GeminiTTSProvider

def create_default_registry(device: str = "auto", include_cloud: bool = True) -> ProviderRegistry:
    registry = ProviderRegistry()
    registry.register(ChatterboxPersianProvider(device=device))
    registry.register(ParsVoiceXTTSProvider(gpu=(device != "cpu")))
    if include_cloud:
        registry.register(GeminiTTSProvider())
    return registry
