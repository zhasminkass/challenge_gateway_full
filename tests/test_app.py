from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home_status():
    response = client.get("/")
    assert response.status_code == 200
    assert "Challenge Gateway" in response.text


def test_docs_status():
    response = client.get("/docs")
    assert response.status_code == 200


def test_api_hackathons_status():
    response = client.get("/api/hackathons")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
