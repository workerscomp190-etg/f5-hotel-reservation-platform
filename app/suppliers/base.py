"""Supplier adapter interfaces.

Expedia Rapid and RateHawk remain separate adapters. Both are intentionally
unimplemented in this scaffold: they report ``implemented=false`` and raise
if any call is attempted. Merely setting environment variables cannot
activate them — a real implementation requires supplier approval, credentials
via secret controls, request signing, rate/error mapping and contract tests.
"""


class SupplierNotImplementedError(NotImplementedError):
    """Raised when a call is attempted against an unimplemented supplier."""


class SupplierAdapter:
    """Base interface shared by the supplier adapters."""

    name: str = "base"
    implemented: bool = False

    def __init__(self, *, enabled: bool = False) -> None:
        self.enabled = enabled

    def readiness(self) -> dict:
        """Readiness report for this adapter."""
        return {"name": self.name, "implemented": self.implemented, "enabled": self.enabled}

    def search_offers(self, *args, **kwargs):
        """Search supplier offers. Always unimplemented in the scaffold."""
        raise SupplierNotImplementedError(f"{self.name} adapter is not implemented")

    def get_offer(self, *args, **kwargs):
        """Fetch a single offer. Always unimplemented in the scaffold."""
        raise SupplierNotImplementedError(f"{self.name} adapter is not implemented")

    def create_reservation(self, *args, **kwargs):
        """Create a supplier reservation. Always unimplemented in the scaffold."""
        raise SupplierNotImplementedError(f"{self.name} adapter is not implemented")
