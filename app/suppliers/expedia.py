"""Expedia Rapid adapter (scaffold: unimplemented)."""

from app.suppliers.base import SupplierAdapter


class ExpediaRapidAdapter(SupplierAdapter):
    """Expedia Rapid adapter interface.

    No live Expedia Rapid API calls are made. Implement request signing,
    rate mapping, error mapping and response parsing only after supplier
    approval, with credentials configured through secret controls.
    """

    name = "expedia_rapid"
    implemented = False
