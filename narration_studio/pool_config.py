"""Build an authorized Gemini project pool from runtime-only environment configuration."""
import json
import os

from .google_api_pool import GoogleAPIAccountPool, GoogleProjectAccount


def load_gemini_account_pool_from_env():
    """Return a configured pool, or None to use the single GEMINI_API_KEY path.

    GEMINI_TTS_ACCOUNTS_JSON contains metadata only. Each entry's key_env points
    to a secret injected separately by the runtime (for example Colab Secrets).
    """
    raw = os.getenv("GEMINI_TTS_ACCOUNTS_JSON", "").strip()
    if not raw:
        return None
    try:
        records = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("GEMINI_TTS_ACCOUNTS_JSON must contain valid JSON") from exc
    if not isinstance(records, list) or not records:
        raise RuntimeError("GEMINI_TTS_ACCOUNTS_JSON must be a non-empty JSON array")
    accounts = []
    for item in records:
        if not isinstance(item, dict):
            raise RuntimeError("Each Gemini account entry must be a JSON object")
        accounts.append(GoogleProjectAccount(
            account_id=str(item.get("account_id", "")).strip(),
            project_id=str(item.get("project_id", "")).strip(),
            key_env=str(item.get("key_env", "")).strip(),
            owner_label=str(item.get("owner_label", "")).strip(),
            consent_confirmed=item.get("consent_confirmed") is True,
            enabled=item.get("enabled", True) is True,
            allowed_models=tuple(item.get("allowed_models") or ()),
        ))
    return GoogleAPIAccountPool(accounts)
