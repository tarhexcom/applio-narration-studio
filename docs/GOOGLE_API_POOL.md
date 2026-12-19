# Google API Pool Manager

## Account rotation

The pool supports multiple Google accounts and distinct Google Cloud projects.
Each enabled entry must have owner consent, a unique account ID, a unique
project ID, and an API key supplied through an environment variable (for
Colab, use Colab Secrets). Raw API keys must never be committed to GitHub,
written to notebook cells, or included in logs/manifests.

The dispatcher uses round-robin selection for fair dispatch across eligible,
authorized projects. It is not a mechanism for bypassing quotas or multiplying
free-tier entitlements. A Google API quota response pauses the entire pool;
the scheduler must not move the failed request or queued work to another
account to escape that quota. Resume only after an operator verifies a quota
reset, an approved quota increase, or another documented authorization.

## Configuration example

Create one environment secret per project, for example:

- `GEMINI_API_KEY_PRIMARY`
- `GEMINI_API_KEY_COLLABORATOR_1`

Then construct the pool in Python:

```python
from narration_studio.google_api_pool import GoogleAPIAccountPool, GoogleProjectAccount

pool = GoogleAPIAccountPool([
    GoogleProjectAccount(
        account_id="primary",
        project_id="your-primary-project-id",
        key_env="GEMINI_API_KEY_PRIMARY",
        owner_label="Project owner",
        consent_confirmed=True,
        allowed_models=("gemini-3.8-flash-lite-tts",),
    ),
    GoogleProjectAccount(
        account_id="collaborator-1",
        project_id="authorized-project-id",
        key_env="GEMINI_API_KEY_COLLABORATOR_1",
        owner_label="Collaborator 1",
        consent_confirmed=True,
        allowed_models=("gemini-3.8-flash-lite-tts",),
    ),
])

account = pool.select_account("gemini-3.8-flash-lite-tts")
api_key = account.api_key()  # pass to a per-request Gemini client; do not log
```

A collaborator must explicitly authorize the project/API usage and may revoke
that authorization at any time. Remove or disable the entry immediately when
consent is withdrawn. The owner label is an operator-facing identifier, not
proof of consent.

## Quota and failure behavior

- Round-robin is used only for new work dispatched through the approved pool.
- On quota exhaustion (for example, a confirmed quota-related 429), call
  `mark_quota_exhausted(account_id, detail)`; the whole pool pauses.
- Do not interpret authentication errors, invalid requests, or billing errors
  as reasons to rotate accounts.
- Retry transient service-capacity failures with bounded exponential backoff
  against the same project, as documented by Google.
- `resume_after_operator_review()` is an explicit administrative action;
  check the project's quota/billing status first.
- Track requests, tokens, estimated cost, model, project ID, job ID, and
  timestamps per project. Never store API keys in telemetry.

## Tests

Run:

```bash
python -m unittest tests.test_google_api_pool -v
```
