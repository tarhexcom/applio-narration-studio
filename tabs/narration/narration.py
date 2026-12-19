"""Unified long-form Persian narration workspace inside the existing Applio Gradio app."""

import os
from pathlib import Path
import traceback

import gradio as gr

from assets.app_shell import step_card


def _provider_choices():
    return [
        ("Chatterbox Persian Expressive (local)", "chatterbox-persian-expressive"),
        ("ParsVoice XTTS-v2 (local)", "parsvoice-xtts-v2"),
        ("Google Gemini TTS (cloud)", "gemini-flash-lite-tts"),
    ]


def _run_narration(text, provider_id, reference_audio, output_root, max_chars, style, progress=gr.Progress()):
    try:
        if not text or not text.strip():
            raise ValueError("متن نریشن خالی است.")
        from narration_studio.factory import create_default_registry
        from narration_studio.jobs import run_narration_job

        # Providers are registered lazily; their heavyweight model packages are
        # imported only when the selected provider starts synthesis.
        registry = create_default_registry()
        provider = registry.get(provider_id)

        root = Path(output_root).expanduser().resolve()
        root.mkdir(parents=True, exist_ok=True)
        job_dir = root / "narration_job"
        job_dir.mkdir(parents=True, exist_ok=True)
        manifest = job_dir / "manifest.json"

        def on_chunk(done, total, status):
            progress(done / max(total, 1), desc=f"قطعه {done}/{total} — {status}")

        result = run_narration_job(
            text=text,
            provider=provider,
            output_dir=job_dir / "chunks",
            manifest_path=manifest,
            language="fa",
            reference_audio=Path(reference_audio) if reference_audio else None,
            max_chars=int(max_chars),
            settings={"style": style} if style else {},
            style=style,
            on_chunk=on_chunk,
        )
        files = [str(Path(p)) for p in result.get("outputs", []) if Path(p).is_file()]
        return f"نریشن تکمیل شد. {len(files)} قطعه تولید شد. فایل وضعیت: {manifest}", files
    except Exception as exc:
        details = traceback.format_exc(limit=8)
        return f"خطا در تولید نریشن: {type(exc).__name__}: {exc}\n\n{details}", []


def narration_tab(translate=lambda text: text):
    with step_card(
        1,
        "Narration engine",
        translate=translate,
        description="Select a Persian TTS engine. Local model packages load only when selected.",
    ):
        provider = gr.Dropdown(
            choices=_provider_choices(),
            value="chatterbox-persian-expressive",
            label="موتور تولید نریشن",
            interactive=True,
        )
        reference = gr.Audio(
            label="صدای مرجع برای کلون صدا (در صورت نیاز)",
            type="filepath",
            sources=["upload"],
        )
        style = gr.Textbox(
            label="راهنمای لحن و اجرا",
            value="نریشن فارسی طبیعی، واضح و پیوسته؛ سرعت متوسط و لحن مستند.",
            lines=2,
        )

    with step_card(
        2,
        "Narration text",
        translate=translate,
        description="Paste the complete script. It is normalized and split at sentence boundaries.",
    ):
        text = gr.Textbox(
            label="متن کامل نریشن",
            placeholder="متن نریشن فارسی را اینجا وارد کنید...",
            lines=14,
        )
        max_chars = gr.Slider(
            minimum=100,
            maximum=2500,
            value=700,
            step=50,
            label="حداکثر طول هر قطعه (کاراکتر)",
        )

    with step_card(
        3,
        "Output and resume",
        translate=translate,
        description="Each completed chunk is checkpointed. Re-running the same job resumes matching chunks.",
    ):
        output_root = gr.Textbox(
            label="مسیر ذخیره خروجی",
            value=os.path.join(os.getcwd(), "logs", "narrations"),
        )
        run_button = gr.Button("شروع / ادامه تولید نریشن", variant="primary")
        status = gr.Textbox(label="وضعیت پردازش", lines=6, interactive=False)
        files = gr.File(label="قطعه‌های تولیدشده", file_count="multiple", interactive=False)

    run_button.click(
        fn=_run_narration,
        inputs=[text, provider, reference, output_root, max_chars, style],
        outputs=[status, files],
    )
