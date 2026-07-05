## 2024-05-24 - Unauthenticated Access in Production Allowed
**Vulnerability:** The mock `get_current_user` in `backend/utils/auth.py` was returning a hardcoded admin user fallback even when authentication headers were missing, regardless of the environment. In production, this would allow full admin access to unauthenticated requests.
**Learning:** Always check environment settings before applying development or test mocks. The fallback to a mock admin should explicitly ensure `settings.ENVIRONMENT` is "development" or "test".
**Prevention:** Explicitly enforce authentication failures for missing credentials or mock validations when `settings.ENVIRONMENT` is "production" before falling back to any mock entities.
