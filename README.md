<h1 align="center">
  <a href="https://applio.org" target="_blank"><img src="https://github.com/IAHispano/Applio/assets/133521603/78e975d8-b07f-47ba-ab23-5a31592f322a" alt="Applio"></a>
</h1>

<p align="center">
    <img alt="Contributors" src="https://img.shields.io/github/contributors/iahispano/applio?style=for-the-badge&color=FFFFFF" />
    <img alt="Release" src="https://img.shields.io/github/release/iahispano/applio?style=for-the-badge&color=FFFFFF" />
    <img alt="Stars" src="https://img.shields.io/github/stars/iahispano/applio?style=for-the-badge&color=FFFFFF" />
    <img alt="Fork" src="https://img.shields.io/github/forks/iahispano/applio?style=for-the-badge&color=FFFFFF" />
    <img alt="Issues" src="https://img.shields.io/github/issues/iahispano/applio?style=for-the-badge&color=FFFFFF" />
</p>

<p align="center">A simple, high-quality voice conversion tool, focused on ease of use and performance.</p>

<p align="center">
  <a href="https://applio.org" target="_blank">🌐 Website</a>
  •
  <a href="https://docs.applio.org" target="_blank">📚 Documentation</a>
  •
  <a href="https://discord.gg/wY7gmqTyEV" target="_blank">☎️ Discord</a>
</p>

<p align="center">
  <a href="https://github.com/IAHispano/Applio-Plugins" target="_blank">🛒 Plugins</a>
  •
  <a href="https://huggingface.co/IAHispano/Applio/tree/main/Compiled" target="_blank">📦 Compiled</a>
  •
  <a href="https://applio.org/playground" target="_blank">🎮 Playground</a>
  •
  <a href="https://colab.research.google.com/github/iahispano/applio/blob/main/assets/Applio.ipynb" target="_blank">🔎 Google Colab (UI)</a>
  •
  <a href="https://colab.research.google.com/github/iahispano/applio/blob/main/assets/Applio_NoUI.ipynb" target="_blank">🔎 Google Colab (No UI)</a>
</p>

> [!NOTE]  
> Applio will no longer receive frequent updates. Going forward, development will focus mainly on security patches, dependency updates, and occasional feature improvements. This is because the project is already stable and mature with limited room for further improvements.

## Introduction

Applio is a powerful voice conversion tool focused on simplicity, quality, and performance. Whether you're an artist, developer, or researcher, Applio offers a straightforward platform for high-quality voice transformations. Its flexible design allows for customization through plugins and configurations, catering to a wide range of projects.

## Terms of Use and Commercial Usage

Using Applio responsibly is essential.

- Users must respect copyrights, intellectual property, and privacy rights.
- Applio is intended for lawful and ethical purposes, including personal, academic, and investigative projects.
- Commercial usage is permitted, provided users adhere to legal and ethical guidelines, secure appropriate rights and permissions, and comply with the [MIT license](./LICENSE).

The source code and model weights in this repository are licensed under the permissive [MIT license](./LICENSE), allowing modification, redistribution, and commercial use.

However, if you choose to use this official version of Applio (as provided in this repository, without significant modification), you must also comply with our [Terms of Use](./TERMS_OF_USE.md). These terms apply to our integrations, configurations, and default project behavior, and are intended to ensure responsible and ethical use without limiting their use in any way.

For commercial use, we recommend contacting us at [support@applio.org](mailto:support@applio.org) to ensure your usage aligns with ethical standards. All audio generated with Applio must comply with applicable copyright laws. If you find Applio helpful, consider supporting its development [through a donation](https://ko-fi.com/iahispano) or [on Patreon](https://www.patreon.com/iahispano).

By using the official version of Applio, you accept full responsibility for complying with both the MIT license and our Terms of Use. Applio and its contributors are not liable for misuse. For full legal details, see the [Terms of Use](./TERMS_OF_USE.md).

## Getting Started

### 1. Installation

Run the installation script based on your operating system:

- **Windows:** Double-click `run-install.bat`.
- **Linux/macOS:** Execute `run-install.sh`.

### 2. Running Applio

Start Applio using:

- **Windows:** Double-click `run-applio.bat`.
- **Linux/macOS:** Run `run-applio.sh`.

This launches the Gradio interface in your default browser.

For compiled Windows releases, close Applio and run `run-updater.bat` to install
the latest release while preserving models, logs, audio, presets and settings.
Older builds can add the updater once by extracting `ApplioUpdater.zip` from
the GitHub release assets into their existing folder.

### 3. Optional: TensorBoard Monitoring

To monitor training or visualize data:

- **Windows:** Run `run-tensorboard.bat`.
- **Linux/macOS:** Run `run-tensorboard.sh`.

For more detailed instructions, visit the [documentation](https://docs.applio.org).

## References

Applio is made possible thanks to these projects and their references:

- [gradio-screen-recorder](https://huggingface.co/spaces/gstaff/gradio-screen-recorder) by gstaff
- [rvc-cli](https://github.com/blaisewf/rvc-cli) by blaisewf

### Contributors

<a href="https://github.com/IAHispano/Applio/graphs/contributors" target="_blank">
  <img src="https://contrib.rocks/image?repo=IAHispano/Applio" />
</a>


## Applio Narration Studio — Google Drive Batch (Colab)

A dedicated Colab notebook is available for batch voice conversion of long narration files directly from Google Drive:

- Notebook: [Applio Narration Studio Drive Batch](./assets/Applio_Narration_Studio_Drive_Batch.ipynb)
- Input folder: `/content/drive/MyDrive/Narrations/input`
- Output folder: `/content/drive/MyDrive/Narrations/output`
- Supports MP3, WAV, FLAC, OGG and other audio formats accepted by the Applio inference engine.
- Supports MP3/WAV/FLAC/OGG/M4A export through Applio's inference CLI.
- Batch processing runs one file at a time and can skip existing outputs to resume after an interrupted session.

Open the notebook in Google Colab using this link:

[Open the unified Applio + Narration Studio Gradio UI in Colab](https://colab.research.google.com/github/tarhexcom/applio-narration-studio/blob/feature/unified-gradio-narration/assets/Applio.ipynb)

[Open Applio Narration Studio Drive Batch in Colab](https://colab.research.google.com/github/tarhexcom/applio-narration-studio/blob/feature/unified-gradio-narration/assets/Applio_Narration_Studio_Drive_Batch.ipynb)

Before running batch conversion, set the exact `.pth` model path and optional `.index` path in section 3B. Use only voice models you own or are authorized to use.


## Applio Narration Studio (Phase 1)

The initial Narration Studio foundation is available in [docs/PHASE_1_FOUNDATION.md](./docs/PHASE_1_FOUNDATION.md). It introduces a dependency-light TTS provider contract, conservative Persian text normalization, sentence-aware long-form chunking, and atomic job-manifest persistence. Model adapters and inference runtimes are intentionally not installed in the Applio host environment in this phase.

Run the foundation tests with:

    python -m unittest discover -s tests -v


### Persian TTS provider foundation

Phase 1 now includes a provider registry, resumable chunk-by-chunk narration jobs, and an optional Chatterbox Persian Expressive adapter. The Chatterbox adapter loads its model lazily. It is now exposed through the unified Gradio Narration Studio tab; install its optional package in the shared runtime only after verifying compatibility with Applio's pinned dependencies. See [Phase 1 documentation](./docs/PHASE_1_FOUNDATION.md).

Optional worker dependencies:

    python -m pip install -r requirements-narration-chatterbox.txt

Run foundation tests:

    python -m unittest discover -s tests -v


### Additional optional TTS engines

The provider registry now also includes optional ParsVoice XTTS-v2 and direct Gemini Flash-Lite TTS adapters. Gemini is included in the shared runtime requirements. Chatterbox and ParsVoice remain optional local packages and must pass the shared-runtime dependency compatibility check before installation; see [engine selection and Colab performance guidance](./docs/ENGINE_SELECTION.md). Gemini requires `GEMINI_API_KEY` and may incur API charges. ParsVoice runs in an isolated worker and downloads its model only when first used.


### Google API Pool Manager

The optional Google API Pool Manager supports owner-authorized accounts backed by
distinct Google Cloud projects. It uses round-robin dispatch for fair project
selection, reads API keys from environment secrets/Colab Secrets, and pauses
the entire pool after a confirmed quota-exhaustion response rather than
failing over to another account to bypass a quota. See
[Google API Pool documentation](./docs/GOOGLE_API_POOL.md).

Run its tests with:

    python -m unittest tests.test_google_api_pool -v
