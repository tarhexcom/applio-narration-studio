import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from speech_to_text.jobs import _merge_overlap, _atomic_json, build_srt


class SpeechToTextTests(unittest.TestCase):
    def test_merge_overlap_removes_repeated_boundary_words(self):
        merged = _merge_overlap([
            "امروز درباره هوش مصنوعی صحبت می‌کنیم",
            "هوش مصنوعی صحبت می‌کنیم و کاربردهای آن را می‌گوییم",
        ])
        self.assertEqual(merged, "امروز درباره هوش مصنوعی صحبت می‌کنیم و کاربردهای آن را می‌گوییم")

    def test_srt_uses_standard_timestamp_format_and_sequential_cues(self):
        output = build_srt([
            {"start_seconds": 0, "end_seconds": 12.5, "text": "سلام دنیا"},
            {"start_seconds": 12.5, "end_seconds": 25, "text": "به استودیو خوش آمدید"},
        ])
        self.assertIn("00:00:00,000 --> 00:00:12,500", output)
        self.assertIn("00:00:12,500 --> 00:00:25,000", output)
        self.assertIn("2\\n00:00:12,500", output)

    def test_atomic_manifest_writes_utf8_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            _atomic_json(path, {"text": "سلام دنیا"})
            self.assertIn("سلام دنیا", path.read_text(encoding="utf-8"))
            self.assertFalse(path.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
