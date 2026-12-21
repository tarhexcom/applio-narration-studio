import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from speech_to_text.jobs import _merge_overlap, _atomic_json


class SpeechToTextTests(unittest.TestCase):
    def test_merge_overlap_removes_repeated_boundary_words(self):
        merged = _merge_overlap([
            "امروز درباره هوش مصنوعی صحبت می‌کنیم",
            "هوش مصنوعی صحبت می‌کنیم و کاربردهای آن را می‌گوییم",
        ])
        self.assertEqual(merged, "امروز درباره هوش مصنوعی صحبت می‌کنیم و کاربردهای آن را می‌گوییم")

    def test_atomic_manifest_writes_utf8_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            _atomic_json(path, {"text": "سلام دنیا"})
            self.assertIn("سلام دنیا", path.read_text(encoding="utf-8"))
            self.assertFalse(path.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
