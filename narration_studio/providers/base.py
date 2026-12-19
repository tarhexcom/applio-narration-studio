"""Provider contract shared by local and cloud TTS engines."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

@dataclass
class SynthesisRequest:
    text: str
    output_path: Path
    language: str = "fa"
    reference_audio: Optional[Path] = None
    speaker_id: Optional[str] = None
    style: Optional[str] = None
    speed: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SynthesisResult:
    audio_path: Path
    sample_rate: Optional[int] = None
    duration_seconds: Optional[float] = None
    provider: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

class TTSProvider(ABC):
    """Dependency-light contract; heavyweight libraries stay in optional workers."""
    provider_id = "abstract"
    display_name = "Abstract TTS Provider"
    supported_languages = ()
    supports_voice_cloning = False

    @abstractmethod
    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        raise NotImplementedError

    def health_check(self) -> Dict[str, Any]:
        return {"provider": self.provider_id, "available": True}
