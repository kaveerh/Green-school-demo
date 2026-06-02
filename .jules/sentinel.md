## 2024-05-20 - [Hardcoded JWT Secret Config]
**Vulnerability:** JWT_SECRET_KEY in backend/config/settings.py has a hardcoded default value 'your-secret-key-change-in-production'.
**Learning:** Default secrets in code configuration can lead to insecure production deployments if environment variables are accidentally omitted or misconfigured.
**Prevention:** Remove default values for sensitive configuration items like JWT secrets to ensure the application fails fast if not explicitly configured in the environment.
