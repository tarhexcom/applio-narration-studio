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


class DefaultFactoryTests(unittest.TestCase):
    def test_default_registry_has_lazy_chatterbox_adapter(self):
        from narration_studio.factory import create_default_registry
        provider = create_default_registry().get("chatterbox-persian-expressive")
        self.assertEqual(provider.recommended_chunk_chars, 120)
        self.assertIsNone(provider._model)
