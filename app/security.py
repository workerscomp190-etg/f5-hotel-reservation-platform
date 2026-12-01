"""Password hashing (Argon2 via pwdlib) and short-lived JWT bearer tokens."""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.config import settings

_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Return an Argon2 hash of ``password``."""
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Check ``password`` against a stored Argon2 hash."""
    return _password_hash.verify(password, password_hash)


def create_access_token(*, subject: str, email: str, role: str, agency_id: str) -> str:
    """Create a short-lived JWT bearer token for an agent account."""
    now = datetime.now(UTC)
    expires = now + timedelta(minutes=settings.ACCESS_TOKEN_MINUTES)
    payload = {
        "sub": subject,
        "email": email,
        "role": role,
        "agency_id": agency_id,
        "iat": now,
        "exp": expires,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decode and validate a JWT bearer token, returning its claims."""
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
