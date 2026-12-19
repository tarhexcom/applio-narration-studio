"""Factories for optional providers; model dependencies remain lazy."""
from .registry import ProviderRegistry
from .providers.chatterbox_persian import ChatterboxPersianProvider
from .providers.parsvoice_xtts import ParsVoiceXTTSProvider
from .providers.gemini_tts import GeminiTTSProvider


def create_default_registry(device: str = "auto", include_cloud: bool = True,
                           gemini_account_pool=None) -> ProviderRegistry:
    """Create providers; optionally inject an authorized Google project pool.

    The pool is caller-configured so API secrets and owner-consent records never
    need to be stored in this repository or in the factory.
    """
    registry = ProviderRegistry()
    registry.register(ChatterboxPersianProvider(device=device))
    registry.register(ParsVoiceXTTSProvider(gpu=(device != "cpu")))
    if include_cloud:
        registry.register(GeminiTTSProvider(account_pool=gemini_account_pool))
    return registry
