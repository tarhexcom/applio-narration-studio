"""Resumable, chunked transcription jobs using FFmpeg and provider adapters."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Callable

from .providers.gemini import GeminiTranscriptionProvider


def _atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _duration(path: Path) -> float:
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            check=True, capture_output=True, text=True, timeout=30,
        )
        return float(result.stdout.strip())
    except FileNotFoundError as exc:
        raise RuntimeError("FFmpeg و ffprobe باید روی Worker نصب باشند.") from exc
    except (ValueError, subprocess.CalledProcessError) as exc:
        raise RuntimeError("مدت فایل صوتی قابل تشخیص نیست؛ فایل یا FFmpeg را بررسی کنید.") from exc


def _make_chunks(source: Path, folder: Path, duration: float, chunk_seconds: int, overlap_seconds: int):
    folder.mkdir(parents=True, exist_ok=True)
    step = max(1, chunk_seconds - overlap_seconds)
    chunks = []
    start = 0.0
    index = 0
    while start < duration:
        length = min(float(chunk_seconds), duration - start)
        target = folder / f"chunk_{index + 1:04d}.wav"
        # Refresh temporary chunks from the current source. Transcript checkpoints
        # are reused separately and guarded by source/config fingerprints.
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-i", str(source),
             "-t", f"{length:.3f}", "-vn", "-ac", "1", "-ar", "16000",
             "-c:a", "pcm_s16le", str(target)],
            check=True, capture_output=True, timeout=max(120, int(length * 4)),
        )
        chunks.append({"index": index, "start_seconds": start, "end_seconds": start + length,
                       "path": str(target)})
        if start + length >= duration:
            break
        start += step
        index += 1
    return chunks


def _merge_overlap(parts: list[str]) -> str:
    merged = ""
    for part in parts:
        part = re.sub(r"\s+", " ", part).strip()
        if not part:
            continue
        if not merged:
            merged = part
            continue
        left = merged.split()
        right = part.split()
        max_overlap = min(80, len(left), len(right))
        overlap = 0
        for size in range(max_overlap, 0, -1):
            if [w.casefold().strip("،.!؟?؛:") for w in left[-size:]] == [w.casefold().strip("،.!؟?؛:") for w in right[:size]]:
                overlap = size
                break
        merged = (merged + " " + " ".join(right[overlap:])).strip()
    return merged


def _srt_timestamp(seconds: float) -> str:
    milliseconds = max(0, round(float(seconds) * 1000))
    hours, remainder = divmod(milliseconds, 3600000)
    minutes, remainder = divmod(remainder, 60000)
    whole_seconds, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{millis:03d}"


def build_srt(segments: list[dict]) -> str:
    """Build SRT cues from chunk-level time ranges (not word alignment)."""
    lines = []
    cue_index = 0
    for item in segments:
        caption = re.sub(r"\\s+", " ", str(item.get("text", ""))).strip()
        if not caption:
            continue
        cue_index += 1
        start = max(0.0, float(item["start_seconds"]))
        end = max(start + 0.25, float(item["end_seconds"]))
        lines.extend([str(cue_index), f"{_srt_timestamp(start)} --> {_srt_timestamp(end)}", caption, ""])
    return "\n".join(lines)

def run_transcription_job(
    audio_path: str | Path,
    output_dir: str | Path,
    *,
    language: str = "auto",
    chunk_seconds: int = 60,
    overlap_seconds: int = 3,
    provider=None,
    on_progress: Callable[[int, int, str], None] | None = None,
) -> dict:
    source = Path(audio_path).expanduser().resolve()
    if not source.is_file() or source.stat().st_size == 0:
        raise ValueError("فایل صوتی ورودی وجود ندارد یا خالی است.")
    if chunk_seconds < 15 or overlap_seconds < 0 or overlap_seconds >= chunk_seconds:
        raise ValueError("تنظیمات تقسیم فایل معتبر نیست.")
    out = Path(output_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "transcription_manifest.json"
    source_hash = _sha256(source)
    provider = provider or GeminiTranscriptionProvider()
    duration = _duration(source)
    chunks = _make_chunks(source, out / "chunks", duration, chunk_seconds, overlap_seconds)
    provider_model = getattr(provider, "model_id", None)
    manifest = {"version": 1, "source": str(source), "source_sha256": source_hash,
                "provider": provider.provider_id, "provider_model": provider_model,
                "language": language, "duration_seconds": duration,
                "chunk_seconds": chunk_seconds, "overlap_seconds": overlap_seconds,
                "chunks": [], "status": "running"}
    old = {}
    if manifest_path.is_file():
        try:
            previous = json.loads(manifest_path.read_text(encoding="utf-8"))
            if (previous.get("source_sha256") == source_hash
                    and previous.get("provider") == provider.provider_id
                    and previous.get("provider_model") == provider_model
                    and previous.get("language") == language
                    and previous.get("chunk_seconds") == chunk_seconds
                    and previous.get("overlap_seconds") == overlap_seconds):
                old = {item["index"]: item for item in previous.get("chunks", []) if "index" in item}
        except (ValueError, OSError, KeyError):
            old = {}
    results = []
    for position, chunk in enumerate(chunks, start=1):
        prior = old.get(chunk["index"], {})
        text_path = out / "chunks" / f"chunk_{chunk['index'] + 1:04d}.txt"
        if prior.get("status") == "completed" and prior.get("text") and text_path.is_file():
            text = text_path.read_text(encoding="utf-8")
            state = "بازیابی قطعه تکمیل‌شده"
        else:
            try:
                text = provider.transcribe(Path(chunk["path"]), language=language)
                text_path.write_text(text, encoding="utf-8")
                state = "قطعه پردازش شد"
            except Exception as exc:
                manifest["chunks"] = results + [{**chunk, "status": "failed", "error": f"{type(exc).__name__}: {exc}"}]
                manifest["status"] = "paused"
                _atomic_json(manifest_path, manifest)
                raise
        results.append({**chunk, "status": "completed", "text": text, "text_path": str(text_path)})
        manifest["chunks"] = results
        _atomic_json(manifest_path, manifest)
        if on_progress:
            on_progress(position, len(chunks), state)
    transcript = _merge_overlap([item["text"] for item in results])
    txt_path = out / "transcript.txt"
    json_path = out / "transcript.json"
    srt_path = out / "transcript.srt"
    txt_path.write_text(transcript, encoding="utf-8")
    segments = [
        {"index": item["index"], "start_seconds": item["start_seconds"],
         "end_seconds": item["end_seconds"], "text": item["text"]}
        for item in results
    ]
    # Split overlap at its midpoint so adjacent subtitle cues do not overlap.
    for index in range(len(segments) - 1):
        boundary = (segments[index]["end_seconds"] + segments[index + 1]["start_seconds"]) / 2
        segments[index]["end_seconds"] = boundary
        segments[index + 1]["start_seconds"] = boundary
    srt_path.write_text(build_srt(segments), encoding="utf-8-sig")
    payload = {"language": language, "duration_seconds": duration, "provider": provider.provider_id,
               "text": transcript, "segments": segments,
               "timing_precision": "chunk-level only; word timestamps require alignment provider"}
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["status"] = "completed"
    manifest["transcript_path"] = str(txt_path)
    manifest["json_path"] = str(json_path)
    manifest["srt_path"] = str(srt_path)
    _atomic_json(manifest_path, manifest)
    return {"text": transcript, "files": [str(txt_path), str(srt_path), str(json_path), str(manifest_path)],
            "duration_seconds": duration, "chunks": len(results), "provider": provider.provider_id}
