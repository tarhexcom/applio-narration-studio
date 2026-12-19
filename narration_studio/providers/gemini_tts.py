"""Direct Google Gemini TTS adapter; no local model or GPU required."""
import os
from pathlib import Path
from typing import Any
from .base import TTSProvider, SynthesisRequest, SynthesisResult

class GeminiTTSProvider(TTSProvider):
    provider_id = "gemini-flash-lite-tts"
    display_name = "Google Gemini Flash-Lite TTS"
    supported_languages = ("fa", "fa-IR", "multilingual")
    supports_voice_cloning = False
    recommended_chunk_chars = 3500

    def __init__(self, client: Any = None, model_id: str = "gemini-3.8-flash-lite-tts", voice: str = "Kore"):
        self._client, self.model_id, self.voice = client, model_id, voice

    def _load(self):
        if self._client is None:
            if not os.getenv("GEMINI_API_KEY"):
                raise RuntimeError("Set GEMINI_API_KEY to use Gemini TTS")
            try:
                from google import genai
            except ImportError as exc:
                raise RuntimeError("Install requirements-narration-gemini.txt") from exc
            self._client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        return self._client

    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        out = Path(request.output_path); out.parent.mkdir(parents=True, exist_ok=True)
        style = request.style or "Natural, clear Persian narration. Keep a consistent voice and moderate pace."
        response = self._load().models.generate_content(
            model=self.model_id,
            contents=[{"role": "user", "parts": [{"text": style + "\\n\\n" + request.text}]}],
            config={"response_modalities": ["AUDIO"], "speech_config": {"voice_config": {"voice": self.voice}}},
        )
        audio = None
        for part in response.candidates[0].content.parts:
            inline = getattr(part, "inline_data", None)
            if inline is not None and getattr(inline, "data", None):
                audio = inline.data; break
        if audio is None: raise RuntimeError("Gemini TTS response did not contain audio data")
        out.write_bytes(audio)
        return SynthesisResult(audio_path=out, sample_rate=24000, provider=self.provider_id,
                               metadata={"model_id": self.model_id, "voice": self.voice})
