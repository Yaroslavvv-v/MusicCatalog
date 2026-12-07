import os

os.environ["DATABASE_URL"] = "sqlite:///./music_catalog_test.db"
os.environ["JWT_SECRET"] = "musiccatalog-test-secret-key-for-hs256"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.application import app
from app import models


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def registered_user(client):
    response = client.post(
        "/api/users",
        json={"username": "yaroslav", "email": "yaroslav@example.com", "password": "StrongPass123"},
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def auth_headers(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={"email": "yaroslav@example.com", "password": "StrongPass123"},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
