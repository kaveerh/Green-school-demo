## 2025-02-15 - Hardcoded JWT Secret Replaced with Dynamic Fallback
**Vulnerability:** A hardcoded default secret (`"your-secret-key-change-in-production"`) was present in `backend/config/settings.py`. If accidentally deployed, this publicly known secret could compromise the system's JWT authentication tokens.
**Learning:** Hardcoded default fallbacks for secrets are a common anti-pattern that presents significant risk in misconfigured production deployments. A dynamically generated secure fallback is preferable.
**Prevention:** Use `secrets.token_urlsafe(32)` as the fallback mechanism for secret tokens so that, in the event of missing configuration, the application fails securely (by generating a new, unguessable key per runtime) rather than silently using a compromised string.
