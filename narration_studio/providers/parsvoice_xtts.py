"""Optional ParsVoice XTTS adapter."""
from pathlib import Path
from typing import Any
from .base import TTSProvider, SynthesisRequest, SynthesisResult
MODEL_ID = "MohammadJRanjbar/parsvoice-xtts-v2"
class ParsVoiceXTTSProvider(TTSProvider):
    provider_id = "parsvoice-xtts-v2"
    display_name = "ParsVoice XTTS-v2"
    supported_languages = ("fa",)
    supports_voice_cloning = True
    recommended_chunk_chars = 180
    def __init__(self, model: Any = None, gpu: bool = True):
        self._tts, self.gpu = model, gpu
    def _load(self):
        if self._tts is None:
            try:
                from TTS.api import TTS
            except ImportError as exc:
                raise RuntimeError("Install requirements-narration-parsvoice.txt in an isolated worker") from exc
            self._tts = TTS(MODEL_ID, gpu=self.gpu)
        return self._tts
    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        if request.language not in ("fa", "fa-IR", "persian"):
            raise ValueError("ParsVoice supports Persian only")
        if request.reference_audio is None or not Path(request.reference_audio).is_file():
            raise ValueError("ParsVoice requires a valid reference audio")
        out = Path(request.output_path); out.parent.mkdir(parents=True, exist_ok=True)
        self._load().tts_to_file(text=request.text, speaker_wav=str(request.reference_audio), language="fa", file_path=str(out))
        if not out.is_file() or out.stat().st_size == 0: raise RuntimeError("ParsVoice produced no audio")
        return SynthesisResult(audio_path=out, provider=self.provider_id, metadata={"model_id": MODEL_ID})
