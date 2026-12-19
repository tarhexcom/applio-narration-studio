# Phase 1 — Narration Studio Foundation

## Goal
Build a stable, dependency-light foundation for multiple Persian TTS engines and long-form narration. This increment does not install model weights or import heavyweight TTS packages into the Applio host process.

## Included
- Shared provider contract: TTSProvider, SynthesisRequest and SynthesisResult.
- Conservative Persian text normalization for Arabic/Persian glyph variants, Arabic-Indic digits, tatweel, whitespace and punctuation spacing.
- Sentence-aware chunking with a configurable character ceiling.
- Atomic JSON manifest read/write primitives for resumable jobs.
- Unit tests for normalization, chunking and manifest persistence.

## Planned provider order
1. Chatterbox Persian Expressive — primary local voice-cloning provider.
2. ParsVoice XTTS-v2 — second local provider and quality comparison.
3. Audio8 Persian — experimental provider, isolated from the host environment.
4. Google Gemini TTS — direct cloud TTS provider, separate from RVC.
5. Applio RVC — optional post-TTS voice conversion stage, not itself a TTS engine.

Qwen3-TTS and GPT-SoVITS remain research candidates until Persian quality, inference API, runtime compatibility and licenses are verified.

## Runtime isolation
Model adapters should load lazily or run in isolated worker processes/environments. The Applio process must remain usable when an optional model dependency is absent. Do not install competing Torch/Transformers/XTTS stacks into the main environment without a compatibility test matrix.

## Next increment
A job manifest should track normalized source, provider/model identity, voice-reference fingerprint, chunk text and order, output paths, per-chunk status, retry count and final assembly status. Resume must reuse only chunks whose inputs and provider configuration still match.

## Not yet claimed
No TTS model is integrated or executed by this foundation commit. No GPU inference, voice-similarity benchmark, audio seam quality check or end-to-end long narration test has been performed.

## Run unit tests
Run from the repository root:

    python -m unittest discover -s tests -v
