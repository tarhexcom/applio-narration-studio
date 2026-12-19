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


## Chatterbox Persian Expressive adapter
The optional adapter is implemented in `narration_studio/providers/chatterbox_persian.py`. It loads the base multilingual Chatterbox runtime lazily, downloads the Persian expressive T3 checkpoint on first use (or accepts a local checkpoint path), applies the fine-tuned weights strictly, and synthesizes with `language_id=None` plus a reference audio prompt. It writes WAV output through SoundFile. The adapter's recommended chunk size is 120 characters, consistent with the Persian checkpoint's documented short-chunk guidance.

Install its optional requirements only in a separate Python 3.11 worker environment:

    python -m pip install -r requirements-narration-chatterbox.txt

The provider adapter's behavior is covered with a fake model/writer. This verifies the adapter contract and argument mapping without downloading multi-gigabyte weights or claiming real GPU/audio quality validation.


## Additional optional providers

The optional ParsVoice XTTS-v2 and Gemini Flash-Lite TTS adapters are now available in `narration_studio/providers/parsvoice_xtts.py` and `narration_studio/providers/gemini_tts.py`. Their runtime dependencies are isolated in `requirements-narration-parsvoice.txt` and `requirements-narration-gemini.txt`. The default registry registers both adapters without loading model weights or cloud SDKs. Audio8 Persian remains experimental and is not yet wired into the provider contract; its published quality notes and custom inference pipeline require a dedicated adapter and benchmark before enabling it.
