"""Gradio UI for resumable speech-to-text transcription."""
import os
import re
import traceback
from pathlib import Path

import gradio as gr

from assets.app_shell import step_card
from speech_to_text.jobs import run_transcription_job


def _run_transcription(audio_path, language, output_root, project_name, chunk_seconds, overlap_seconds, progress=gr.Progress()):
    try:
        if not audio_path:
            raise ValueError("ابتدا یک فایل صوتی انتخاب کنید.")
        name = re.sub(r"[^A-Za-z0-9._-]+", "-", (project_name or "").strip()).strip(".-_")
        if not name:
            raise ValueError("نام پروژه معتبر نیست.")
        output = Path(output_root).expanduser().resolve() / name
        def report(done, total, state):
            progress(done / max(total, 1), desc=f"قطعه {done}/{total} — {state}")
        result = run_transcription_job(
            audio_path, output, language=language,
            chunk_seconds=int(chunk_seconds), overlap_seconds=int(overlap_seconds),
            on_progress=report,
        )
        status = (f"پردازش تکمیل شد.\nمدت صوت: {result['duration_seconds']:.1f} ثانیه\n"
                  f"تعداد قطعات: {result['chunks']}\nموتور: {result['provider']}")
        return result["text"], status, result["files"]
    except Exception as exc:
        return "", f"خطا: {type(exc).__name__}: {exc}\n\n{traceback.format_exc(limit=5)}", []


def transcription_tab(translate=lambda text: text):
    with step_card(1, "Audio input", translate=translate,
                   description="Upload an audio file. Long recordings are split into resumable chunks."):
        audio = gr.Audio(label="فایل صوتی", type="filepath", sources=["upload", "microphone"])
        language = gr.Dropdown(
            choices=[("تشخیص خودکار", "auto"), ("فارسی", "fa-IR"), ("انگلیسی", "en-US"),
                     ("عربی", "ar"), ("ترکی", "tr")],
            value="fa-IR", label="زبان گفتار", interactive=True,
        )
    with step_card(2, "Processing settings", translate=translate):
        project_name = gr.Textbox(label="نام پروژه", value="transcription-01")
        output_root = gr.Textbox(label="مسیر ذخیره", value=os.path.join(os.getcwd(), "logs", "transcriptions"))
        chunk_seconds = gr.Slider(15, 120, value=60, step=5, label="طول هر قطعه (ثانیه)")
        overlap_seconds = gr.Slider(0, 10, value=3, step=1, label="هم‌پوشانی قطعات (ثانیه)")
        run = gr.Button("تبدیل گفتار به متن", variant="primary")
    with step_card(3, "Transcript", translate=translate):
        transcript = gr.Textbox(label="متن استخراج‌شده", lines=16, interactive=True, text_direction="rtl")
        status = gr.Textbox(label="وضعیت پردازش", lines=5, interactive=False)
        files = gr.File(label="فایل‌های خروجی و وضعیت پروژه", file_count="multiple", interactive=False)
    run.click(_run_transcription,
              inputs=[audio, language, output_root, project_name, chunk_seconds, overlap_seconds],
              outputs=[transcript, status, files])
