"""Agent authentication endpoints.

Login uses the OAuth2 password form: ``username`` is the agent's email and
``password`` is the account password. Tokens are short-lived JWT bearer
tokens (see ``ACCESS_TOKEN_MINUTES``). There is no public customer portal.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.deps import get_current_agent, get_db
from app.models import AgentAccount
from app.schemas import AgentMe, TokenResponse
from app.security import create_access_token, verify_password

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    """Agent login. ``username`` is the agent email address."""
    email = form_data.username.strip().lower()
    stmt = select(AgentAccount).where(AgentAccount.email == email)
    agent = db.scalars(stmt).first()
    if (
        agent is None
        or not agent.is_active
        or not verify_password(form_data.password, agent.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(
        subject=str(agent.id),
        email=agent.email,
        role=agent.role,
        agency_id=str(agent.agency_id),
    )
    return TokenResponse(access_token=token)


@router.get("/me", response_model=AgentMe)
def me(current_agent: Annotated[AgentAccount, Depends(get_current_agent)]) -> AgentMe:
    """Return the currently authenticated agent."""
    return AgentMe(
        id=current_agent.id,
        email=current_agent.email,
        role=current_agent.role,
        agency_id=current_agent.agency_id,
        branch_id=current_agent.branch_id,
        is_active=current_agent.is_active,
    )
