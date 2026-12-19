import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from narration_studio.providers.base import SynthesisRequest
from narration_studio.providers.chatterbox_persian import ChatterboxPersianProvider

class FakeModel:
    sr = 24000
    def __init__(self): self.calls = []
    def generate(self, text, **kwargs):
        self.calls.append((text, kwargs))
        return SimpleNamespace(squeeze=lambda: b"fake-waveform")

class ChatterboxAdapterTests(unittest.TestCase):
    def test_synthesize_uses_persian_checkpoint_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); reference = root / "ref.wav"; reference.write_bytes(b"reference")
            model = FakeModel()
            def writer(path, audio, sample_rate):
                self.assertEqual(audio, b"fake-waveform")
                self.assertEqual(sample_rate, 24000)
                Path(path).write_bytes(b"RIFF-fake-wav")
            provider = ChatterboxPersianProvider(model=model, audio_writer=writer)
            result = provider.synthesize(SynthesisRequest(
                text="سلام، این یک آزمایش است.", output_path=root/"out.wav",
                language="fa", reference_audio=reference,
                metadata={"exaggeration":0.55,"cfg_weight":0.5,"temperature":0.6,
                          "repetition_penalty":1.6,"ignored":"value"}))
            self.assertTrue(result.audio_path.is_file())
            self.assertEqual(model.calls[0][1]["language_id"], None)
            self.assertEqual(model.calls[0][1]["audio_prompt_path"], str(reference))
            self.assertEqual(model.calls[0][1]["exaggeration"], 0.55)
            self.assertNotIn("ignored", model.calls[0][1])

    def test_reference_audio_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); provider=ChatterboxPersianProvider(model=FakeModel(),audio_writer=lambda *a:None)
            with self.assertRaisesRegex(ValueError,"reference_audio"):
                provider.synthesize(SynthesisRequest("متن",root/"out.wav"))

    def test_rejects_non_persian_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); ref=root/"ref.wav";ref.write_bytes(b"ref")
            provider=ChatterboxPersianProvider(model=FakeModel(),audio_writer=lambda *a:None)
            with self.assertRaisesRegex(ValueError,"Persian"):
                provider.synthesize(SynthesisRequest("hello",root/"out.wav",language="en",reference_audio=ref))

if __name__ == "__main__":
    unittest.main()
