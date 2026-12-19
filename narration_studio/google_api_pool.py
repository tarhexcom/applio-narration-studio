"""Authorized Google API account pool with fair round-robin dispatch.

This module does not implement quota evasion. A quota-exhaustion response pauses
the whole pool; transient failures should be retried against the same project.
Secrets are read from environment variables and are never serialized.
"""
from dataclasses import dataclass, field
import os
import threading
from typing import Dict, Iterable, List, Optional


@dataclass(frozen=True)
class GoogleProjectAccount:
    account_id: str
    project_id: str
    key_env: str
    owner_label: str
    consent_confirmed: bool = False
    enabled: bool = True
    allowed_models: tuple = field(default_factory=tuple)

    def api_key(self) -> str:
        value = os.getenv(self.key_env, "").strip()
        if not value:
            raise RuntimeError(
                f"Missing API secret for account '{self.account_id}': set {self.key_env}"
            )
        return value


class GoogleAPIAccountPool:
    """Round-robin dispatcher for explicitly authorized, distinct projects.

    Rotation is for fair workload dispatch and project isolation, not for
    bypassing a project's quota. If any request reports quota exhaustion, the
    pool enters a global paused state until an operator explicitly resumes it.
    """

    def __init__(self, accounts: Iterable[GoogleProjectAccount]):
        self._accounts: List[GoogleProjectAccount] = list(accounts)
        self._lock = threading.RLock()
        self._cursor = 0
        self._paused_reason: Optional[str] = None
        self._validate()

    def _validate(self) -> None:
        ids = [a.account_id for a in self._accounts]
        projects = [a.project_id for a in self._accounts]
        if len(ids) != len(set(ids)):
            raise ValueError("Google account IDs must be unique")
        if len(projects) != len(set(projects)):
            raise ValueError("Each pool entry must use a distinct Google Cloud project")
        for account in self._accounts:
            if not account.account_id.strip() or not account.project_id.strip():
                raise ValueError("account_id and project_id are required")
            if not account.key_env.strip():
                raise ValueError("key_env is required; never store API keys in config")
            if not account.owner_label.strip():
                raise ValueError("owner_label is required")
            if account.enabled and not account.consent_confirmed:
                raise ValueError(
                    f"Account '{account.account_id}' is enabled without owner consent"
                )

    @property
    def paused_reason(self) -> Optional[str]:
        with self._lock:
            return self._paused_reason

    def select_account(self, model: str) -> GoogleProjectAccount:
        """Return the next eligible account in round-robin order."""
        with self._lock:
            if self._paused_reason:
                raise RuntimeError(f"Google API pool is paused: {self._paused_reason}")
            eligible = [
                a for a in self._accounts
                if a.enabled and (not a.allowed_models or model in a.allowed_models)
            ]
            if not eligible:
                raise RuntimeError(f"No authorized Google project available for model '{model}'")
            # Keep cursor stable against filtering changes while ensuring fair rotation.
            start = self._cursor % len(eligible)
            chosen = eligible[start]
            self._cursor = (start + 1) % len(eligible)
            return chosen

    def mark_quota_exhausted(self, account_id: str, detail: str = "") -> None:
        """Pause all dispatch after quota exhaustion; do not fail over to another account."""
        known = {a.account_id for a in self._accounts}
        if account_id not in known:
            raise KeyError(f"Unknown Google account: {account_id}")
        with self._lock:
            suffix = f": {detail}" if detail else ""
            self._paused_reason = (
                f"Quota exhausted for project account '{account_id}'{suffix}. "
                "Pool paused to prevent quota circumvention."
            )

    def resume_after_operator_review(self) -> None:
        """Explicit operator action after checking quota reset or approved quota change."""
        with self._lock:
            self._paused_reason = None

    def status(self) -> Dict[str, object]:
        """Return safe metadata only; API key values are never exposed."""
        with self._lock:
            return {
                "paused": self._paused_reason is not None,
                "paused_reason": self._paused_reason,
                "rotation": "round_robin",
                "accounts": [
                    {
                        "account_id": a.account_id,
                        "project_id": a.project_id,
                        "owner_label": a.owner_label,
                        "enabled": a.enabled,
                        "consent_confirmed": a.consent_confirmed,
                        "key_configured": bool(os.getenv(a.key_env, "").strip()),
                        "allowed_models": list(a.allowed_models),
                    }
                    for a in self._accounts
                ],
            }
