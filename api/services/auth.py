from __future__ import annotations

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from api.config import get_settings, Settings
from api.models.auth import TokenPayload


class AuthService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def _issue_token(self, subject: str, token_type: str, ttl_seconds: int) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": subject,
            "type": token_type,
            "exp": now + timedelta(seconds=ttl_seconds),
            "iat": now,
            "iss": "tech-challenge-books",
        }
        return jwt.encode(payload, self.settings.jwt_secret, algorithm=self.settings.jwt_algorithm)

    def create_token_pair(self, subject: str) -> tuple[str, str]:
        access = self._issue_token(subject, "access", self.settings.access_token_ttl)
        refresh = self._issue_token(subject, "refresh", self.settings.refresh_token_ttl)
        return access, refresh

    def decode_token(self, token: str, expected_type: str) -> TokenPayload:
        try:
            payload = jwt.decode(
                token,
                self.settings.jwt_secret,
                algorithms=[self.settings.jwt_algorithm],
            )
        except JWTError as exc:
            raise ValueError("Invalid token") from exc

        if payload.get("type") != expected_type:
            raise ValueError("Invalid token type")

        return TokenPayload(**payload)
