"""Gemini audio transcription adapter.

The adapter returns verbatim transcription text only. It deliberately does not
invent word timestamps or speaker identities; those require a dedicated aligner
and diarization provider.
"""
import os
from pathlib import Path
from typing import Any


class GeminiTranscriptionProvider:
    provider_id = "gemini-audio"

    def __init__(self, client: Any = None, model_id: str | None = None):
        self.client = client
        self.model_id = model_id or os.getenv("GEMINI_STT_MODEL", "gemini-2.5-flash")

    def _get_client(self):
        if self.client is not None:
            return self.client
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("برای استفاده از Gemini، متغیر GEMINI_API_KEY را در Secrets تنظیم کنید.")
        try:
            from google import genai
        except ImportError as exc:
            raise RuntimeError("وابستگی Google GenAI نصب نیست؛ requirements-narration-gemini.txt را نصب کنید.") from exc
        self.client = genai.Client(api_key=key)
        return self.client

    def transcribe(self, audio_path: Path, language: str = "auto") -> str:
        path = Path(audio_path)
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"فایل صوتی معتبر نیست: {path}")
        try:
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("وابستگی Google GenAI نصب نیست.") from exc
        language_instruction = (
            "Transcribe the speech in its original language. Preserve the original wording."
            if language == "auto"
            else f"Transcribe the speech in {language}. Preserve the original wording."
        )
        prompt = (
            "You are a precise speech transcription engine. " + language_instruction +
            " Return only the spoken words. Do not summarize, translate, explain, add speaker labels, "
            "or invent words. Use punctuation where appropriate. Keep Persian wording and names faithful."
        )
        data = path.read_bytes()
        mime_type = "audio/wav"
        response = self._get_client().models.generate_content(
            model=self.model_id,
            contents=[prompt, types.Part.from_bytes(data=data, mime_type=mime_type)],
        )
        text = (getattr(response, "text", None) or "").strip()
        if not text:
            raise RuntimeError("مدل Gemini متن قابل استفاده‌ای برنگرداند.")
        return text
