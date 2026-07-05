import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from config.settings import settings
from utils.auth import get_current_user

def test_prod_auth_blocks_mock_user():
    original_env = settings.ENVIRONMENT
    settings.ENVIRONMENT = "production"

    try:
        # In python, it's an async function, we can just call it or run it in asyncio loop
        import asyncio
        with pytest.raises(HTTPException) as exc_info:
            asyncio.run(get_current_user(None))

        assert exc_info.value.status_code == 401
    finally:
        settings.ENVIRONMENT = original_env
