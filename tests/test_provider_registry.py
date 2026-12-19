import unittest
from narration_studio.registry import ProviderRegistry
from narration_studio.providers.base import TTSProvider, SynthesisRequest, SynthesisResult

class StubProvider(TTSProvider):
    provider_id = "stub"
    display_name = "Stub"
    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        return SynthesisResult(request.output_path, provider=self.provider_id)

class RegistryTests(unittest.TestCase):
    def test_register_get_and_list(self):
        registry = ProviderRegistry(); provider = StubProvider()
        registry.register(provider)
        self.assertIs(registry.get("STUB"), provider)
        self.assertEqual(registry.list()[0]["id"], "stub")
    def test_duplicate_rejected(self):
        registry = ProviderRegistry(); registry.register(StubProvider())
        with self.assertRaises(ValueError): registry.register(StubProvider())
    def test_unknown_provider_is_clear(self):
        with self.assertRaisesRegex(KeyError, "missing"): ProviderRegistry().get("missing")

if __name__ == "__main__":
    unittest.main()
