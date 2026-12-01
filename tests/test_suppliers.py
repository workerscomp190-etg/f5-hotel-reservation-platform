"""Supplier readiness tests.

Adapters must report implemented=false and raise if a call is attempted;
no live supplier call is ever made.
"""

import pytest
from fastapi.testclient import TestClient

from app.suppliers import ExpediaRapidAdapter, RateHawkAdapter, SupplierNotImplementedError


def test_suppliers_endpoint(client: TestClient) -> None:
    response = client.get("/api/v1/suppliers")
    assert response.status_code == 200
    suppliers = {s["name"]: s for s in response.json()["suppliers"]}
    assert suppliers["expedia_rapid"] == {
        "name": "expedia_rapid",
        "implemented": False,
        "enabled": False,
    }
    assert suppliers["ratehawk"] == {
        "name": "ratehawk",
        "implemented": False,
        "enabled": False,
    }


def test_expedia_adapter_raises_on_call() -> None:
    adapter = ExpediaRapidAdapter()
    assert adapter.readiness()["implemented"] is False
    with pytest.raises(SupplierNotImplementedError):
        adapter.search_offers(check_in="2026-12-01", check_out="2026-12-02")


def test_ratehawk_adapter_raises_on_call() -> None:
    adapter = RateHawkAdapter()
    assert adapter.readiness()["implemented"] is False
    with pytest.raises(SupplierNotImplementedError):
        adapter.create_reservation(offer_id="test-offer")
