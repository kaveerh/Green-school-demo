## 2024-06-16 - Hardcoded Auth Bypass in get_current_user
**Vulnerability:** The `get_current_user` dependency in `backend/utils/auth.py` was returning a hardcoded administrator profile for ANY request that did not include an Authorization header. This resulted in an immediate unauthenticated privilege escalation, giving complete administrative access to anyone hitting the API without credentials.
**Learning:** Hardcoded bypasses intended "for testing" frequently slip into production code if not explicitly gated behind an environment check.
**Prevention:** Always restrict mock or bypass behaviors behind strict environment checks (e.g., `settings.ENVIRONMENT == "test"`). Unauthenticated requests must securely fail by raising an HTTP 401 Unauthorized exception.
