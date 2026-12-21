# Speech-to-Text Studio

## Current implementation

The first integrated increment adds a Gradio transcription tab backed by a provider adapter and a resumable chunk runner.

- Input: uploaded audio or microphone recording through Gradio.
- Provider: Gemini audio transcription using the existing `GEMINI_API_KEY` secret.
- Language: automatic, Persian, English, Arabic or Turkish.
- Long audio: FFmpeg-based mono 16 kHz WAV chunks with configurable overlap.
- Resume: completed chunk transcripts are checkpointed and reused when the source hash, provider and language match.
- Outputs: UTF-8 `transcript.txt`, `transcript.srt` (SubRip), structured `transcript.json` and `transcription_manifest.json`.

## Important capability boundaries

This increment does not claim word-level timestamps, accurate speaker diarization, SRT alignment, live streaming, or automatic audio enhancement. JSON segment times currently describe processing chunks, not sentence or word boundaries. Add a dedicated diarization and forced-alignment provider before exposing those features as accurate.

## Runtime requirements

- Python environment used by Applio.
- FFmpeg and ffprobe available on PATH.
- `google-genai` installed (already included by `requirements-narration-gemini.txt`).
- `GEMINI_API_KEY` configured in Colab Secrets or the runtime environment.
- Set `GEMINI_STT_MODEL` to a supported audio-capable Gemini model if the default model is not enabled for the project.

## Run

Open the **Speech to Text** workspace tab, upload an audio file, select language and chunk settings, then start transcription. The output directory is `logs/transcriptions/<project-name>/` by default.

## Operational notes

The API key is read only from the environment and is not stored in the project manifest. The manifest contains the source path and SHA-256, so protect the output folder. A failed chunk pauses the job; rerunning the same project with the same source/provider/language reuses completed chunks.
