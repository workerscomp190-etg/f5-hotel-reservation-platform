"""RateHawk adapter (scaffold: unimplemented)."""

from app.suppliers.base import SupplierAdapter


class RateHawkAdapter(SupplierAdapter):
    """RateHawk adapter interface.

    No live RateHawk API calls are made. Implement request signing,
    rate mapping, error mapping and response parsing only after supplier
    approval, with credentials configured through secret controls.
    """

    name = "ratehawk"
    implemented = False
