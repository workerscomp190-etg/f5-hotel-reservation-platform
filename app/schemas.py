"""Pydantic response schemas for the API."""

import uuid

from pydantic import BaseModel, EmailStr


class TokenResponse(BaseModel):
    """OAuth2 bearer token response."""

    access_token: str
    token_type: str = "bearer"


class AgentMe(BaseModel):
    """Current authenticated agent."""

    id: uuid.UUID
    email: EmailStr
    role: str
    agency_id: uuid.UUID
    branch_id: uuid.UUID | None
    is_active: bool


class SupplierStatus(BaseModel):
    """Readiness status for one supplier integration."""

    name: str
    implemented: bool
    enabled: bool


class SuppliersResponse(BaseModel):
    """Supplier integration readiness."""

    suppliers: list[SupplierStatus]


class HealthStatus(BaseModel):
    """Health endpoint response."""

    status: str
