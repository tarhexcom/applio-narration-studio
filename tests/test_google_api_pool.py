import os
import unittest
from unittest.mock import patch

from narration_studio.google_api_pool import GoogleAPIAccountPool, GoogleProjectAccount


def account(account_id, project_id, env_name):
    return GoogleProjectAccount(
        account_id=account_id,
        project_id=project_id,
        key_env=env_name,
        owner_label=f"owner-{account_id}",
        consent_confirmed=True,
        allowed_models=("gemini-3.8-flash-lite-tts",),
    )


class GoogleAPIAccountPoolTests(unittest.TestCase):
    def test_round_robin_rotates_across_distinct_authorized_projects(self):
        pool = GoogleAPIAccountPool([
            account("a", "project-a", "KEY_A"),
            account("b", "project-b", "KEY_B"),
        ])
        self.assertEqual(pool.select_account("gemini-3.8-flash-lite-tts").account_id, "a")
        self.assertEqual(pool.select_account("gemini-3.8-flash-lite-tts").account_id, "b")
        self.assertEqual(pool.select_account("gemini-3.8-flash-lite-tts").account_id, "a")

    def test_quota_exhaustion_pauses_entire_pool_not_failover(self):
        pool = GoogleAPIAccountPool([
            account("a", "project-a", "KEY_A"),
            account("b", "project-b", "KEY_B"),
        ])
        pool.mark_quota_exhausted("a", "429 RESOURCE_EXHAUSTED")
        with self.assertRaisesRegex(RuntimeError, "Pool paused"):
            pool.select_account("gemini-3.8-flash-lite-tts")
        pool.resume_after_operator_review()
        self.assertEqual(pool.select_account("gemini-3.8-flash-lite-tts").account_id, "a")

    def test_enabled_account_requires_owner_consent(self):
        item = GoogleProjectAccount(
            account_id="x", project_id="project-x", key_env="KEY_X",
            owner_label="owner-x", consent_confirmed=False,
        )
        with self.assertRaisesRegex(ValueError, "without owner consent"):
            GoogleAPIAccountPool([item])

    def test_duplicate_projects_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "distinct Google Cloud project"):
            GoogleAPIAccountPool([
                account("a", "same-project", "KEY_A"),
                account("b", "same-project", "KEY_B"),
            ])

    def test_secrets_are_read_from_environment_and_not_in_status(self):
        pool = GoogleAPIAccountPool([account("a", "project-a", "KEY_A")])
        with patch.dict(os.environ, {"KEY_A": "do-not-leak"}):
            self.assertEqual(pool.select_account("gemini-3.8-flash-lite-tts").api_key(), "do-not-leak")
            self.assertNotIn("do-not-leak", repr(pool.status()))
            self.assertTrue(pool.status()["accounts"][0]["key_configured"])


if __name__ == "__main__":
    unittest.main()
