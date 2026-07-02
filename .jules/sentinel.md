## 2025-07-02 - Authentication Bypass via Mock Fallback
**Vulnerability:** The `get_current_user` dependency in `backend/utils/auth.py` incorrectly returns a mock administrator user when an authorization token is not provided. In production, this allows completely unauthenticated requests to bypass authorization checks and operate as a super admin.
**Learning:** Hardcoded fallbacks to mock data or test users should never be the default behavior and must be conditionally restricted to test/development environments.
**Prevention:** Implement strict environment checks (e.g., `if settings.ENVIRONMENT == "production"`) before returning mock credentials. Better yet, strictly enforce authentication everywhere and seed the test environment with an actual test token instead.
