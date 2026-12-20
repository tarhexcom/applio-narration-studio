import json
import os
import unittest
from unittest.mock import patch

from narration_studio.pool_config import load_gemini_account_pool_from_env


class GeminiPoolEnvironmentTests(unittest.TestCase):
    def test_no_pool_config_uses_single_key_mode(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(load_gemini_account_pool_from_env())

    def test_builds_pool_from_metadata_and_environment_secrets(self):
        config = [{
            "account_id": "primary",
            "project_id": "project-primary",
            "key_env": "GEMINI_PRIMARY_KEY",
            "owner_label": "Primary owner",
            "consent_confirmed": True,
            "enabled": True,
            "allowed_models": ["gemini-3.8-flash-lite-tts"],
        }]
        with patch.dict(os.environ, {
            "GEMINI_TTS_ACCOUNTS_JSON": json.dumps(config),
            "GEMINI_PRIMARY_KEY": "secret-value",
        }, clear=True):
            pool = load_gemini_account_pool_from_env()
            account = pool.select_account("gemini-3.8-flash-lite-tts")
            self.assertEqual(account.account_id, "primary")
            self.assertEqual(account.api_key(), "secret-value")
            self.assertNotIn("secret-value", repr(pool.status()))

    def test_rejects_invalid_pool_json(self):
        with patch.dict(os.environ, {"GEMINI_TTS_ACCOUNTS_JSON": "not-json"}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "valid JSON"):
                load_gemini_account_pool_from_env()


if __name__ == "__main__":
    unittest.main()
