import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.main import app
from app.models import Base


def make_headers(client, username):
    client.post("/auth/register", json={"username": username, "password": "secret1"})
    r = client.post("/auth/login", data={"username": username, "password": "secret1"})
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture()
def auth(client):
    return make_headers(client, "alice")


@pytest.fixture()
def other_auth(client):
    return make_headers(client, "bob")


@pytest.fixture()
def session_id(client, auth):
    return client.post("/chat/session", headers=auth).json()["id"]