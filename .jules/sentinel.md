## 2024-05-15 - Hardcoded Auth Bypass and Secret
**Vulnerability:** The `get_current_user` auth dependency had a hardcoded bypass allowing any request to be authenticated as a mock admin user unconditionally. Additionally, the JWT_SECRET_KEY was hardcoded to a default string.
**Learning:** Default configuration/bypasses intended for testing need explicit environment checks to prevent them from leaking into production logic.
**Prevention:** Always wrap test bypasses in explicit environment variable checks (`if settings.ENVIRONMENT == "test":`). Avoid hardcoded secrets in settings, prefer using environment variables with dynamically generated safe fallbacks (`os.getenv("KEY", secrets.token_urlsafe(32))`).
