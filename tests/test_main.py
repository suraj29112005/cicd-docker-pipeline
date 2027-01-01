from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_and_tracing_headers():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["service"] == "cicd-docker-pipeline"
    assert "X-Request-ID" in res.headers
    assert "Server-Timing" in res.headers


def test_ready():
    res = client.get("/ready")
    assert res.status_code == 200
    assert res.json()["ready"] is True


def test_meta():
    res = client.get("/api/meta")
    assert res.status_code == 200
    assert "suraj29112005/cicd-docker-pipeline" in res.json()["repo"]


def test_dashboard_html():
    res = client.get("/")
    assert res.status_code == 200
    assert "cicd-docker-pipeline" in res.text
