import pytest
import uuid
import jwt
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from utils.auth import CurrentUser, get_current_user, get_keycloak_public_key, require_admin

def test_current_user_is_admin():
    user = CurrentUser(
        id=uuid.uuid4(),
        email="test@test.com",
        persona="administrator",
        school_id=uuid.uuid4()
    )
    assert user.is_admin() is True

def test_current_user_is_not_admin():
    user = CurrentUser(
        id=uuid.uuid4(),
        email="test@test.com",
        persona="teacher",
        school_id=uuid.uuid4()
    )
    assert user.is_admin() is False
