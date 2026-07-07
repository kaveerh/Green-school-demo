## 2025-02-28 - Authentication Bypass in get_current_user
**Vulnerability:** The `get_current_user` dependency always returned a mock administrator user when no authentication credentials were provided, completely bypassing authentication in all environments, including production.
**Learning:** Hardcoded fallbacks intended for testing or development must be strictly guarded by environment checks. Without these guards, testing convenience features can easily become critical production vulnerabilities.
**Prevention:** Ensure that any authentication bypass or mock data generation logic includes an explicit check against the `ENVIRONMENT` setting, and strictly disallow such fallbacks when `ENVIRONMENT` is 'production'.
