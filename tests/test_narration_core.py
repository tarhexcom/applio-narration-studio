import tempfile
import unittest
from pathlib import Path
from narration_studio.chunking import split_narration
from narration_studio.manifest import load_manifest, save_manifest
from narration_studio.text import normalize_persian_text

class PersianNormalizationTests(unittest.TestCase):
    def test_arabic_glyphs_and_digits(self):
        self.assertEqual(normalize_persian_text("كتاب ١٢ و علي"), "کتاب ۱۲ و علی")
    def test_latin_and_punctuation(self):
        self.assertEqual(normalize_persian_text("سلام ، OpenAI!"), "سلام، OpenAI!")

class ChunkingTests(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(split_narration("  \\n "), [])
    def test_limit_and_content(self):
        source = "این یک جمله کوتاه است. " + ("واژه " * 100) + "پایان متن."
        chunks = split_narration(source, max_chars=90, min_chars=10)
        self.assertTrue(all(len(x) <= 90 for x in chunks))
        self.assertIn("پایان متن.", " ".join(chunks))
    def test_long_token_is_preserved(self):
        token = "ا" * 120
        self.assertEqual(split_narration(token, max_chars=50), [token])

class ManifestTests(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "job.json"
            data = load_manifest(path)
            data["chunks"].append({"index": 0, "status": "completed"})
            save_manifest(path, data)
            self.assertEqual(load_manifest(path), data)

if __name__ == "__main__":
    unittest.main()
