"""Authentication utilities."""
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.settings import settings

security = HTTPBearer()


async def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)) -> str:
    """Verify bearer token against AUTH_TOKEN environment variable."""
    if credentials.credentials != settings.auth_token:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token",
        )
    return credentials.credentials

