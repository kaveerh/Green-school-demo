"""
Authentication Utilities
Dependencies for authentication and authorization
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import uuid
import jwt
import httpx
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicNumbers
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
import base64
from config.settings import settings


# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)


class CurrentUser:
    """Current authenticated user information"""
    def __init__(
        self,
        id: uuid.UUID,
        email: str,
        persona: str,
        school_id: uuid.UUID
    ):
        self.id = id
        self.email = email
        self.persona = persona
        self.school_id = school_id

    def is_admin(self) -> bool:
        """Check if user is administrator"""
        return self.persona == "administrator"


# Keycloak Public Key Caching
_keycloak_public_keys = {}

async def get_keycloak_public_key(kid: str):
    """Fetch public key from Keycloak if not cached"""
    global _keycloak_public_keys
    if kid in _keycloak_public_keys:
        return _keycloak_public_keys[kid]

    try:
        url = f"{settings.KEYCLOAK_URL}/realms/{settings.KEYCLOAK_REALM}/protocol/openid-connect/certs"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=5)
            response.raise_for_status()
            jwks = response.json()

            for jwk in jwks.get('keys', []):
                if jwk.get('kid') == kid:
                    # Convert JWK to PEM
                    e = int.from_bytes(base64.urlsafe_b64decode(jwk['e'] + '=='), 'big')
                    n = int.from_bytes(base64.urlsafe_b64decode(jwk['n'] + '=='), 'big')
                    public_key = RSAPublicNumbers(e, n).public_key(default_backend())
                    pem = public_key.public_bytes(
                        encoding=serialization.Encoding.PEM,
                        format=serialization.PublicFormat.SubjectPublicKeyInfo
                    )
                    _keycloak_public_keys[kid] = pem
                    return pem
    except Exception as e:
        print(f"Error fetching Keycloak certs: {e}")

    return None


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> CurrentUser:
    """
    Get current authenticated user from token

    Args:
        credentials: HTTP Bearer token

    Returns:
        CurrentUser instance

    Raises:
        HTTPException: If authentication fails
    """
    if not credentials:
        # Check if we're in testing environment
        if settings.ENVIRONMENT == "test" or settings.ENVIRONMENT == "development":
            return CurrentUser(
                id=uuid.UUID("ea2ad94a-b077-48c2-ae25-6e3e8dc54499"),  # Admin user from seed data
                email="admin@greenschool.edu",
                persona="administrator",
                school_id=uuid.UUID("60da2256-81fc-4ca5-bf6b-467b8d371c61")
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    try:
        # Get token header to find the key ID
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get('kid')

        if not kid:
            raise HTTPException(status_code=401, detail="Invalid token header")

        # Get public key for this kid
        public_key = await get_keycloak_public_key(kid)
        if not public_key:
            raise HTTPException(status_code=401, detail="Unable to fetch public key")

        # Verify and decode the token
        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience=settings.KEYCLOAK_CLIENT_ID,
            issuer=f"{settings.KEYCLOAK_URL}/realms/{settings.KEYCLOAK_REALM}"
        )

        # Extract user information from token claims
        # Keycloak standard claims: sub (id), email
        user_id_str = payload.get("sub")
        email = payload.get("email", "")

        # Get roles from Keycloak token
        # This depends on how roles are mapped in Keycloak, usually in realm_access or resource_access
        realm_access = payload.get("realm_access", {})
        roles = realm_access.get("roles", [])

        # Determine persona based on roles (defaulting to parent if none found)
        persona = "parent"
        if "administrator" in roles or "admin" in roles:
            persona = "administrator"
        elif "teacher" in roles:
            persona = "teacher"
        elif "student" in roles:
            persona = "student"
        elif "vendor" in roles:
            persona = "vendor"

        # In a real app, you might query the DB here to ensure the user exists and get their school_id
        # For now, we'll try to extract school_id from token if present, else use a default
        school_id_str = payload.get("school_id", "60da2256-81fc-4ca5-bf6b-467b8d371c61")

        # Create UUIDs (sub might not be a valid UUID in some Keycloak setups, so we might need to handle that)
        try:
            user_id = uuid.UUID(user_id_str)
        except (ValueError, TypeError):
            # If sub is not a UUID, we'll have to rely on DB lookup in a real app
            # For this mock, we'll generate one deterministically based on the sub
            user_id = uuid.uuid5(uuid.NAMESPACE_OID, user_id_str or "unknown")

        try:
            school_id = uuid.UUID(school_id_str)
        except (ValueError, TypeError):
            school_id = uuid.UUID("60da2256-81fc-4ca5-bf6b-467b8d371c61")

        return CurrentUser(
            id=user_id,
            email=email,
            persona=persona,
            school_id=school_id
        )

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def require_admin(
    current_user: CurrentUser = Depends(get_current_user)
) -> CurrentUser:
    """
    Require administrator role

    Args:
        current_user: Current authenticated user

    Returns:
        CurrentUser instance

    Raises:
        HTTPException: If user is not an administrator
    """
    if not current_user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required"
        )
    return current_user
