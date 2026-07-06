"""
Application Settings
Configuration management using Pydantic Settings
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator
from pydantic_core.core_schema import ValidationInfo
from typing import List, Union


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "Green School Management System"
    ENVIRONMENT: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = (
        "postgresql://postgres:postgres@localhost:5432/greenschool"
    )

    # Keycloak
    KEYCLOAK_URL: str = "http://localhost:8080"
    KEYCLOAK_REALM: str = "green-school-id"
    KEYCLOAK_CLIENT_ID: str = "green-school-id"

    # Security
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"

    @field_validator('JWT_SECRET_KEY')
    @classmethod
    def validate_secret_key(cls, v: str, info: ValidationInfo) -> str:
        """Prevent using default secret key in production"""
        is_prod = info.data.get('ENVIRONMENT') == 'production'
        is_default = v == "your-secret-key-change-in-production"
        if is_prod and is_default:
            raise ValueError(
                "JWT_SECRET_KEY must be changed in production"
            )
        return v

    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    CORS_ORIGINS: Union[List[str], str] = (
        "http://localhost:3000,http://localhost"
    )

    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS_ORIGINS from comma-separated string or list"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v

    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()
