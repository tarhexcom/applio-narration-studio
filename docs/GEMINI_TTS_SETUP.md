# Gemini TTS runtime setup

The Narration Studio defaults to Gemini 3.8 Flash-Lite TTS. In Google Colab,
add a secret named `GEMINI_API_KEY` to use one authorized Google Cloud project.
The notebook reads this secret into the server process environment without
printing or committing its value.

For an explicitly authorized multi-project pool, add a Colab Secret named
`GEMINI_TTS_ACCOUNTS_JSON` containing metadata only, for example:

```json
[
  {
    "account_id": "primary",
    "project_id": "your-google-cloud-project-id",
    "key_env": "GEMINI_API_KEY_PRIMARY",
    "owner_label": "Primary project",
    "consent_confirmed": true,
    "enabled": true,
    "allowed_models": ["gemini-3.8-flash-lite-tts"]
  }
]
```

Then add a separate Colab Secret named `GEMINI_API_KEY_PRIMARY` containing
that project's API key. Every enabled project must be distinct and explicitly
authorized. The pool pauses globally on quota exhaustion; it does not fail over
to another project to evade quota. Resume only after operator review.

The two local engines remain optional isolated-worker integrations. Install
`requirements-narration-chatterbox.txt` or
`requirements-narration-parsvoice.txt` only in a dedicated Python 3.11 worker
environment after validating its Torch/Transformers compatibility. Do not
install either dependency set into Applio's pinned runtime.
