# Sentinel Journal

## 2025-02-21 - [CRITICAL] Fixed Hardcoded JWT Secret Key
**Vulnerability:** A hardcoded `JWT_SECRET_KEY` ("your-secret-key-change-in-production") was set as the default in `backend/config/settings.py` and `docker-compose.yml`. This is a critical security vulnerability, as developers or operators might deploy the application without modifying this value, thereby exposing authentication to trivially forged tokens.
**Learning:** Hardcoded defaults are often forgotten during deployment, resulting in serious security breaches, especially in environments without explicit `.env` file management.
**Prevention:** Replaced the static string default with a dynamic, highly secure `secrets.token_urlsafe(32)` factory within the Pydantic Settings class. This ensures a randomly generated token is used if no environment variable is explicitly provided, removing the deterministic vulnerability while retaining development convenience.
