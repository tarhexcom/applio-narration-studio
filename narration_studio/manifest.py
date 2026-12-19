"""Crash-safe JSON manifest persistence for resumable narration jobs."""
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Dict

def load_manifest(path: Path) -> Dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return {"version": 1, "job_id": path.stem, "chunks": []}
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or not isinstance(data.get("chunks"), list):
        raise ValueError("Invalid narration manifest structure")
    return data

def save_manifest(path: Path, manifest: Dict[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(manifest, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
