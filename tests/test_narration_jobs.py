import tempfile
import unittest
from pathlib import Path
from narration_studio.jobs import run_narration_job
from narration_studio.providers.base import SynthesisRequest, SynthesisResult, TTSProvider

class FakeProvider(TTSProvider):
    provider_id = "fake"
    display_name = "Fake test engine"
    supported_languages = ("fa",)
    supports_voice_cloning = True
    def __init__(self, fail_once=False):
        self.calls = 0
        self.fail_once = fail_once
        self.styles = []
    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        self.calls += 1
        self.styles.append(request.style)
        if self.fail_once and self.calls == 2:
            raise RuntimeError("simulated worker interruption")
        request.output_path.parent.mkdir(parents=True, exist_ok=True)
        request.output_path.write_bytes(b"RIFF-fake-wav-data")
        return SynthesisResult(audio_path=request.output_path, sample_rate=24000, duration_seconds=1.0, provider=self.provider_id)

class NarrationJobTests(unittest.TestCase):
    def test_generates_and_completes_all_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); provider = FakeProvider()
            result = run_narration_job("سلام. حال شما چطور است؟", provider, root/"audio", root/"job.json", max_chars=30)
            self.assertEqual(result["status"], "completed")
            self.assertEqual(provider.calls, len(result["chunks"]))
            self.assertTrue(all(Path(x).is_file() for x in result["outputs"]))

    def test_resume_skips_completed_chunks_after_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); provider = FakeProvider(fail_once=True)
            args = ("جمله اول. جمله دوم. جمله سوم.", provider, root/"audio", root/"job.json")
            with self.assertRaisesRegex(RuntimeError, "interruption"):
                run_narration_job(*args, max_chars=14)
            first_call_count = provider.calls
            provider.fail_once = False
            result = run_narration_job(*args, max_chars=14)
            self.assertEqual(result["status"], "completed")
            self.assertLess(provider.calls - first_call_count, len(result["chunks"]))

    def test_style_is_forwarded_to_provider(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); provider = FakeProvider()
            run_narration_job(
                "این یک نریشن آزمایشی است.",
                provider,
                root / "audio",
                root / "job.json",
                style="آرام و مستند",
            )
            self.assertEqual(provider.styles, ["آرام و مستند"])

    def test_empty_text_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                run_narration_job("  ", FakeProvider(), root/"audio", root/"job.json")

if __name__ == "__main__":
    unittest.main()
