import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def make_auth_headers(client: TestClient, email: str = "adarsh@example.com") -> dict[str, str]:
    password = "strongpass123"
    register = client.post(
        "/auth/register",
        json={"email": email, "display_name": "Adarsh", "password": password},
    )
    assert register.status_code == 201, register.text
    login = client.post("/auth/login", data={"username": email, "password": password})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.fixture()
def auth_headers(client):
    return make_auth_headers(client)


@pytest.fixture()
def second_user_headers(client):
    return make_auth_headers(client, email="other@example.com")


@pytest.fixture()
def sample_track(client, auth_headers):
    response = client.post(
        "/tracks",
        headers=auth_headers,
        json={
            "title": "Kesariya",
            "artist": "Arijit Singh",
            "album": "Brahmastra",
            "genre": "Bollywood",
            "duration_sec": 268,
            "audio_url": "https://cdn.example.com/audio/kesariya.mp3",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()
