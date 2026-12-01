"""Supplier integration readiness endpoint.

Both adapters are unimplemented in this scaffold and always report
``implemented=false``. This endpoint reports readiness only; it never
makes a live supplier call.
"""

from fastapi import APIRouter

from app.config import settings
from app.schemas import SuppliersResponse, SupplierStatus
from app.suppliers import ExpediaRapidAdapter, RateHawkAdapter

router = APIRouter(tags=["suppliers"])


@router.get("/api/v1/suppliers", response_model=SuppliersResponse)
def supplier_readiness() -> SuppliersResponse:
    """Report supplier integration readiness."""
    adapters = [
        ExpediaRapidAdapter(enabled=settings.EXPEDIA_RAPID_ENABLED),
        RateHawkAdapter(enabled=settings.RATEHAWK_ENABLED),
    ]
    return SuppliersResponse(
        suppliers=[SupplierStatus(**adapter.readiness()) for adapter in adapters]
    )
