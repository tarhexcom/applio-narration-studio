"""Google Gemini TTS adapter using the official Gemini 3.8 TTS request format."""
import os
from pathlib import Path
from typing import Any, Dict

from .base import TTSProvider, SynthesisRequest, SynthesisResult


class GeminiTTSProvider(TTSProvider):
    provider_id = "gemini-flash-lite-tts"
    display_name = "Google Gemini 3.8 Flash-Lite TTS"
    supported_languages = ("fa", "fa-IR", "multilingual")
    supports_voice_cloning = False
    recommended_chunk_chars = 3500

    def __init__(self, client: Any = None, model_id: str = "gemini-3.8-flash-lite-tts",
                 voice: str = "Kore", account_pool: Any = None):
        self._client = client
        self._clients: Dict[str, Any] = {}
        self.model_id, self.voice = model_id, voice
        self.account_pool = account_pool

    def _client_for_request(self):
        if self.account_pool is not None:
            account = self.account_pool.select_account(self.model_id)
            if account.account_id not in self._clients:
                try:
                    from google import genai
                except ImportError as exc:
                    raise RuntimeError("Install requirements-narration-gemini.txt") from exc
                self._clients[account.account_id] = genai.Client(api_key=account.api_key())
            return self._clients[account.account_id], account.account_id
        if self._client is None:
            if not os.getenv("GEMINI_API_KEY"):
                raise RuntimeError("Set GEMINI_API_KEY in the runtime secrets to use Gemini TTS")
            try:
                from google import genai
            except ImportError as exc:
                raise RuntimeError("Install requirements-narration-gemini.txt") from exc
            self._client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        return self._client, None

    @staticmethod
    def _is_quota_exhaustion(exc: Exception) -> bool:
        status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
        message = str(exc).lower()
        return status == 429 or "resource_exhausted" in message or "quota exceeded" in message

    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        out = Path(request.output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        client, account_id = self._client_for_request()
        text_part = {"text": request.text}
        if request.style:
            text_part["speech_metadata"] = {"style": request.style}
        try:
            response = client.models.generate_content(
                model=self.model_id,
                contents=[{"role": "user", "parts": [text_part]}],
                config={
                    "response_modalities": ["AUDIO"],
                    "speech_config": {
                        "language_code": "fa-IR",
                        "voice_config": {"voice": self.voice},
                    },
                },
            )
        except Exception as exc:
            if account_id and self.account_pool is not None and self._is_quota_exhaustion(exc):
                self.account_pool.mark_quota_exhausted(account_id, str(exc))
            raise

        audio = None
        for candidate in getattr(response, "candidates", []) or []:
            content = getattr(candidate, "content", None)
            for part in getattr(content, "parts", []) or []:
                inline = getattr(part, "inline_data", None)
                if inline is not None and getattr(inline, "data", None):
                    audio = inline.data
                    break
            if audio is not None:
                break
        if audio is None:
            raise RuntimeError("Gemini TTS response did not contain audio data")
        out.write_bytes(audio)
        metadata = {"model_id": self.model_id, "voice": self.voice, "format": "wav"}
        if account_id:
            metadata["project_account_id"] = account_id
        return SynthesisResult(audio_path=out, sample_rate=24000,
                               provider=self.provider_id, metadata=metadata)
