import tempfile
import unittest
from pathlib import Path
from narration_studio.factory import create_default_registry

class AdditionalProviderTests(unittest.TestCase):
    def test_factory_registers_lazy_local_and_cloud_providers(self):
        registry = create_default_registry()
        self.assertEqual(registry.get("parsvoice-xtts-v2")._tts, None)
        self.assertEqual(registry.get("gemini-flash-lite-tts")._client, None)

    def test_factory_can_omit_cloud_provider(self):
        registry = create_default_registry(include_cloud=False)
        with self.assertRaises(KeyError):
            registry.get("gemini-flash-lite-tts")

    def test_gemini_adapter_writes_returned_audio(self):
        class Inline:
            data = b"RIFF-test-audio"
        class Part:
            inline_data = Inline()
        class Content:
            parts = [Part()]
        class Candidate:
            content = Content()
        class Response:
            candidates = [Candidate()]
        class Models:
            def generate_content(self, **kwargs):
                self.kwargs = kwargs
                return Response()
        class Client:
            models = Models()
        from narration_studio.providers.gemini_tts import GeminiTTSProvider
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "speech.wav"
            provider = GeminiTTSProvider(client=Client())
            result = provider.synthesize(type("Req", (), {
                "output_path": out, "style": None, "text": "سلام", "language": "fa"
            })())
            self.assertEqual(out.read_bytes(), b"RIFF-test-audio")
            self.assertEqual(result.provider, "gemini-flash-lite-tts")

if __name__ == "__main__":
    unittest.main()
