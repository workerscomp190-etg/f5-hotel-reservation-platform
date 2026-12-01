"""FastAPI dependencies: database sessions and the authenticated agent."""

import uuid
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import AgentAccount
from app.security import decode_access_token

_oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


def get_db() -> Session:
    """Yield a database session, closing it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_agent(
    token: Annotated[str, Depends(_oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> AgentAccount:
    """Resolve the bearer token to the authenticated, active agent account."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        claims = decode_access_token(token)
    except jwt.InvalidTokenError:
        raise credentials_error from None
    agent_id = claims.get("sub")
    if agent_id is None:
        raise credentials_error
    try:
        agent_uuid = uuid.UUID(str(agent_id))
    except ValueError:
        raise credentials_error from None
    agent = db.get(AgentAccount, agent_uuid)
    if agent is None or not agent.is_active:
        raise credentials_error
    return agent
