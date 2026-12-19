# TTS engine selection for free Colab

## Design priorities
1. Minimize cold-start time and avoid downloading local model weights unless selected.
2. Keep optional engines out of Applio's pinned environment.
3. Prefer one active model per worker; unload before switching engines to limit VRAM pressure.
4. Persist model caches and job outputs on Drive, but keep temporary audio on /content for faster I/O.

## Providers
- Gemini Flash-Lite: cloud API, lowest local setup and GPU footprint; requires an API key and may incur usage charges/quotas.
- Audio8 Persian: compact 0.6B experimental local model; promising for free T4-class sessions but quality/prosody and unseen-speaker cloning are still limited. Not enabled as a production default.
- Parsvoice XTTS-v2: Persian zero-shot voice-cloning comparison model; heavier worker and longer cold start than cloud TTS.
- Chatterbox Persian Expressive: primary expressive local voice-cloning engine; model loading and inference require GPU for practical speed.

## Colab performance rules
- Do not install all provider dependencies in one environment.
- Install only the selected worker requirements.
- Cache Hugging Face models under a persistent Drive cache.
- Download weights once, then reuse cache across sessions.
- Use sequential chunk synthesis; parallel local model workers can exhaust free-tier VRAM.
- Keep chunk outputs/checkpoints on local `/content` during the run and sync completed files to Drive.
- Report cold-start time, real-time factor (audio seconds / generation seconds), peak VRAM, and failures in benchmark runs.

## Important limitations
Gemini is not free merely because it runs from Colab; API billing/quotas apply. Audio8 Persian's published evaluation describes somewhat robotic prosody and limited unseen-speaker cloning. ParsVoice XTTS-v2 is a separate Persian fine-tune; do not assume stock XTTS-v2 supports Persian.


## Authorized Google API project pool

The optional Google API pool can round-robin new requests across distinct,
owner-authorized projects for fair workload dispatch and project isolation.
API keys are read from environment variables (use Colab Secrets), never stored
in source files. A confirmed quota-exhaustion response pauses the whole pool;
the failed request is not retried on another account. Transient service
capacity failures should use bounded backoff against the same project.
See [Google API Pool Manager](./GOOGLE_API_POOL.md).
