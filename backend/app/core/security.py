import uuid
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import settings
from app.core.exceptions import Unauthorized

_hasher = PasswordHash.recommended()  # argon2
_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _hasher.verify(password, password_hash)


def create_access_token(user_id: uuid.UUID, auth_method: str = "password", idp: str | None = None) -> str:
    """`auth_method` (password | sso) and `idp` say how this session signed in, for session or security policies."""
    expires = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    claims = {"sub": str(user_id), "exp": expires, "auth_method": auth_method} | ({"idp": idp} if idp else {})
    return jwt.encode(claims, settings.jwt_secret, algorithm=_ALGORITHM)


def read_access_token(token: str) -> uuid.UUID:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[_ALGORITHM])
        return uuid.UUID(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise Unauthorized("Invalid or expired token") from exc
