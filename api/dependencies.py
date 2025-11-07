from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from api.config import get_settings
from api.services.repository import BookRepository
from api.services.auth import AuthService


http_bearer = HTTPBearer(auto_error=False)


@lru_cache()
def get_repository() -> BookRepository:
    settings = get_settings()
    path: Path = settings.books_csv_path
    if not path.exists():
        raise FileNotFoundError(
            f"Books CSV not found at {path}. Run the scraper before starting the API."
        )
    return BookRepository(path)


def get_auth_service() -> AuthService:
    return AuthService(get_settings())


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(http_bearer),
    auth_service: AuthService = Depends(get_auth_service),
) -> str:
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing credentials")
    token = credentials.credentials
    try:
        payload = auth_service.decode_token(token, expected_type="access")
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    settings = get_settings()
    if payload.sub != settings.admin_username:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient privileges")
    return payload.sub
