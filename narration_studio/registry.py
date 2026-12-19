"""Small explicit registry; providers are imported/constructed by the caller."""
from typing import Dict, Iterable
from .providers.base import TTSProvider

class ProviderRegistry:
    def __init__(self):
        self._providers: Dict[str, TTSProvider] = {}

    def register(self, provider: TTSProvider) -> None:
        key = provider.provider_id.strip().lower()
        if not key or key == "abstract":
            raise ValueError("Provider must define a concrete provider_id")
        if key in self._providers:
            raise ValueError(f"Provider already registered: {key}")
        self._providers[key] = provider

    def get(self, provider_id: str) -> TTSProvider:
        try:
            return self._providers[provider_id.strip().lower()]
        except KeyError as exc:
            raise KeyError(f"Unknown TTS provider: {provider_id}") from exc

    def list(self) -> Iterable[dict]:
        return [
            {"id": p.provider_id, "name": p.display_name,
             "languages": list(p.supported_languages),
             "voice_cloning": bool(p.supports_voice_cloning)}
            for p in self._providers.values()
        ]
