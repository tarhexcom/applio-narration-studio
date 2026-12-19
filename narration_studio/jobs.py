"""Resumable, sequential long-form narration job runner."""
import hashlib
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from .chunking import split_narration
from .manifest import load_manifest, save_manifest
from .providers.base import SynthesisRequest, TTSProvider
from .text import normalize_persian_text


def _file_fingerprint(path: Optional[Path]) -> Optional[str]:
    if path is None:
        return None
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Reference audio not found: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _chunk_key(text: str, provider: TTSProvider, reference_hash: Optional[str], settings: Dict[str, Any]) -> str:
    payload = "\\0".join((provider.provider_id, text, reference_hash or "", repr(sorted(settings.items()))))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def run_narration_job(
    text: str,
    provider: TTSProvider,
    output_dir: Path,
    manifest_path: Path,
    *,
    language: str = "fa",
    reference_audio: Optional[Path] = None,
    max_chars: Optional[int] = None,
    settings: Optional[Dict[str, Any]] = None,
    style: Optional[str] = None,
    on_chunk: Optional[Callable[[int, int, str], None]] = None,
) -> Dict[str, Any]:
    """Synthesize chunks in order and checkpoint each completed chunk atomically.

    A chunk is reused only when its deterministic input key matches and its file
    still exists. Failed synthesis is marked failed and re-raised for safe resume.
    """
    normalized = normalize_persian_text(text)
    if not normalized:
        raise ValueError("Narration text is empty")
    if not provider.provider_id or provider.provider_id == "abstract":
        raise ValueError("A concrete TTS provider is required")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = Path(manifest_path)
    manifest = load_manifest(manifest_path)
    settings = dict(settings or {})
    reference_hash = _file_fingerprint(reference_audio)
    effective_max_chars = max_chars if max_chars is not None else getattr(provider, "recommended_chunk_chars", 700)
    chunks = split_narration(normalized, max_chars=effective_max_chars)
    old_chunks = {item.get("index"): item for item in manifest.get("chunks", [])
                  if isinstance(item.get("index"), int) and 0 <= item.get("index") < len(chunks)}
    manifest.update({"version": 1, "provider": provider.provider_id,
                     "language": language, "source_sha256": hashlib.sha256(normalized.encode("utf-8")).hexdigest(),
                     "reference_sha256": reference_hash, "chunk_count": len(chunks)})
    completed = []
    for index, chunk_text in enumerate(chunks):
        key = _chunk_key(chunk_text, provider, reference_hash, settings)
        output_path = output_dir / f"chunk_{index + 1:04d}.wav"
        previous = old_chunks.get(index, {})
        if previous.get("input_key") == key and previous.get("status") == "completed" and output_path.is_file() and output_path.stat().st_size > 0:
            completed.append(str(output_path))
            if on_chunk:
                on_chunk(index + 1, len(chunks), "skipped")
            continue
        entry = {"index": index, "input_key": key, "text": chunk_text,
                 "output_path": str(output_path), "status": "running", "error": None}
        old_chunks[index] = entry
        manifest["chunks"] = [old_chunks[i] for i in sorted(old_chunks)]
        save_manifest(manifest_path, manifest)
        try:
            result = provider.synthesize(SynthesisRequest(
                text=chunk_text, output_path=output_path, language=language,
                reference_audio=Path(reference_audio) if reference_audio else None,
                style=style,
                metadata=settings,
            ))
            produced = Path(result.audio_path)
            if not produced.is_file() or produced.stat().st_size == 0:
                raise RuntimeError("Provider returned without creating a non-empty audio file")
            if produced.resolve() != output_path.resolve():
                output_path.parent.mkdir(parents=True, exist_ok=True)
                produced.replace(output_path)
            entry["status"] = "completed"
            entry["sample_rate"] = result.sample_rate
            entry["duration_seconds"] = result.duration_seconds
            entry["provider_metadata"] = result.metadata
            completed.append(str(output_path))
            if on_chunk:
                on_chunk(index + 1, len(chunks), "completed")
        except Exception as exc:
            entry["status"] = "failed"
            entry["error"] = f"{type(exc).__name__}: {exc}"
            manifest["chunks"] = [old_chunks[i] for i in sorted(old_chunks)]
            manifest["status"] = "paused"
            save_manifest(manifest_path, manifest)
            raise
        manifest["chunks"] = [old_chunks[i] for i in sorted(old_chunks)]
        manifest["status"] = "running"
        save_manifest(manifest_path, manifest)
    manifest["status"] = "completed"
    manifest["outputs"] = completed
    save_manifest(manifest_path, manifest)
    return manifest
