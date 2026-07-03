## 2024-05-01 - [Hardcoded Admin Fallback in Authentication Middleware]
**Vulnerability:** Unauthenticated users were granted administrator permissions globally in the production environment by defaulting to a mock user `id="ea2ad94a-b077-48c2-ae25-6e3e8dc54499"`.
**Learning:** Development shortcuts in security middleware are prone to escaping to production unless strictly gated with robust environment variables checking.
**Prevention:** Implement strict environment-based guards around all testing/mock mechanisms and fail closed/securely (`401 Unauthorized`) in production when token validation is incomplete or missing.
