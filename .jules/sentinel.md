## 2024-07-04 - [Hardcoded JWT_SECRET_KEY Configuration]
**Vulnerability:** Pydantic validation fallback allowing hardcoded `JWT_SECRET_KEY` in production.
**Learning:** Dynamic fallback to default secrets can bypass environment safeguards if they do not explicitly block default values.
**Prevention:** Remove dynamic generation of default keys and strictly enforce validation against known defaults.
