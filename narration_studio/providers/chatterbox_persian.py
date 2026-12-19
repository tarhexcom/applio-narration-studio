"""Optional adapter for the Persian Expressive Chatterbox checkpoint.

Install this provider in a dedicated Python 3.11 worker environment. Imports of
Torch, Chatterbox and Hugging Face Hub are delayed until model initialization.
"""
from pathlib import Path
from typing import Any, Callable, Optional
from .base import SynthesisRequest, SynthesisResult, TTSProvider

MODEL_ID = "ramin-mahmoodi/Chatterbox-Persian-Expressive"
CHECKPOINT_FILE = "t3_fa_expressive.safetensors"

class ChatterboxPersianProvider(TTSProvider):
    provider_id = "chatterbox-persian-expressive"
    display_name = "Chatterbox Persian Expressive"
    supported_languages = ("fa",)
    supports_voice_cloning = True
    recommended_chunk_chars = 120

    def __init__(self, device: str = "auto", model: Any = None,
                 checkpoint_path: Optional[Path] = None,
                 audio_writer: Optional[Callable] = None):
        self.device = device
        self._model = model
        self._checkpoint_path = Path(checkpoint_path) if checkpoint_path else None
        self._audio_writer = audio_writer

    def _resolve_device(self) -> str:
        if self.device != "auto":
            return self.device
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    def _load(self):
        if self._model is not None:
            return self._model
        try:
            import torch
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS
            from huggingface_hub import hf_hub_download
            from safetensors.torch import load_file
        except ImportError as exc:
            raise RuntimeError(
                "Chatterbox worker dependencies are missing. Install the optional "
                "Chatterbox worker requirements in its isolated environment."
            ) from exc
        device = self._resolve_device()
        model = ChatterboxMultilingualTTS.from_pretrained(device=device)
        checkpoint = self._checkpoint_path or Path(hf_hub_download(
            repo_id=MODEL_ID, filename=CHECKPOINT_FILE))
        state = load_file(str(checkpoint), device="cpu")
        model.t3.load_state_dict(state, strict=True)
        model.t3.eval()
        self._model = model
        return model

    @staticmethod
    def _to_numpy(audio):
        if hasattr(audio, "detach"):
            audio = audio.detach()
        if hasattr(audio, "cpu"):
            audio = audio.cpu()
        if hasattr(audio, "numpy"):
            audio = audio.numpy()
        return audio.squeeze() if hasattr(audio, "squeeze") else audio

    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        if request.language not in ("fa", "fa-IR", "persian"):
            raise ValueError("Chatterbox Persian Expressive supports Persian input only")
        if request.reference_audio is None or not Path(request.reference_audio).is_file():
            raise ValueError("A valid 5–10 second reference_audio file is required for voice cloning")
        model = self._load()
        options = dict(request.metadata or {})
        allowed = {"exaggeration", "cfg_weight", "temperature", "repetition_penalty"}
        kwargs = {key: options[key] for key in allowed if key in options}
        audio = model.generate(
            request.text,
            language_id=None,
            audio_prompt_path=str(request.reference_audio),
            **kwargs,
        )
        request.output_path = Path(request.output_path)
        request.output_path.parent.mkdir(parents=True, exist_ok=True)
        writer = self._audio_writer
        if writer is None:
            try:
                import soundfile as sf
            except ImportError as exc:
                raise RuntimeError("soundfile is required by the Chatterbox worker") from exc
            writer = sf.write
        sample_rate = int(getattr(model, "sr", 24000))
        writer(str(request.output_path), self._to_numpy(audio), sample_rate)
        if not request.output_path.is_file() or request.output_path.stat().st_size == 0:
            raise RuntimeError("Chatterbox did not produce a non-empty audio file")
        return SynthesisResult(audio_path=request.output_path, sample_rate=sample_rate,
                               provider=self.provider_id,
                               metadata={"model_id": MODEL_ID, "device": self.device})
