## 2024-05-24 - [Hardcoded JWT Secret Key]
**Vulnerability:** A hardcoded `JWT_SECRET_KEY` was found in `backend/config/settings.py`.
**Learning:** Hardcoding secrets exposes them in the source code repository, potentially leading to compromised authentication tokens if the source code is accessed by unauthorized individuals.
**Prevention:** Use environment variables for sensitive configuration values like secrets and keys, and provide secure fallbacks (e.g., using `secrets.token_urlsafe()`) if an environment variable is not provided, rather than hardcoding a default value.
