"""Sentence-aware chunking for long narration text."""
import re
from typing import List
from .text import normalize_persian_text

_SENTENCE_END = re.compile(r"(?<=[.!؟?؛…])\s+")

def split_narration(text: str, max_chars: int = 700, min_chars: int = 180) -> List[str]:
    """Split at sentence boundaries; never split a word or drop a long token."""
    if max_chars < 1 or min_chars < 0:
        raise ValueError("max_chars must be positive and min_chars non-negative")
    normalized = normalize_persian_text(text)
    if not normalized:
        return []
    sentences = []
    for paragraph in re.split(r"\n+", normalized):
        if paragraph.strip():
            sentences.extend(x.strip() for x in _SENTENCE_END.split(paragraph.strip()) if x.strip())
    chunks: List[str] = []
    current = ""
    for sentence in sentences:
        pieces = [sentence]
        if len(sentence) > max_chars:
            pieces, remaining = [], sentence
            while len(remaining) > max_chars:
                cut = remaining.rfind(" ", 0, max_chars + 1)
                if cut <= 0:
                    cut = remaining.find(" ", max_chars)
                    if cut < 0:
                        pieces.append(remaining)
                        remaining = ""
                        break
                pieces.append(remaining[:cut].strip())
                remaining = remaining[cut:].strip()
            if remaining:
                pieces.append(remaining)
        for piece in pieces:
            candidate = piece if not current else current + " " + piece
            if current and len(candidate) > max_chars:
                chunks.append(current)
                current = piece
            else:
                current = candidate
    if current:
        chunks.append(current)
    if len(chunks) > 1 and len(chunks[-1]) < min_chars:
        merged = chunks[-2] + " " + chunks[-1]
        if len(merged) <= max_chars:
            chunks[-2:] = [merged]
    return chunks
