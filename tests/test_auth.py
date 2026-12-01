"""Auth login / me flow tests. Fake data only — no real credentials."""

from fastapi.testclient import TestClient

from tests.conftest import make_agent


def test_login_and_me(client: TestClient, db) -> None:
    make_agent(db, email="agent@example.com", password="password123")
    login = client.post(
        "/api/v1/auth/token",
        data={"username": "agent@example.com", "password": "password123"},
    )
    assert login.status_code == 200
    body = login.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]

    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {body['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["email"] == "agent@example.com"
    assert me.json()["role"] == "agent"
    assert me.json()["is_active"] is True


def test_login_wrong_password(client: TestClient, db) -> None:
    make_agent(db, email="agent@example.com", password="password123")
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "agent@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_login_unknown_email(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "nobody@example.com", "password": "password123"},
    )
    assert response.status_code == 401


def test_me_requires_token(client: TestClient) -> None:
    assert client.get("/api/v1/auth/me").status_code == 401


def test_me_rejects_bad_token(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401
