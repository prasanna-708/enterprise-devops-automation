
from app.main import app

import pytest


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["status"] == "success"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_system_endpoint(client):
    response = client.get("/system")

    assert response.status_code == 200
    assert "cpu_usage_percent" in response.json
    assert "memory_usage_percent" in response.json


def test_prometheus_metrics(client):
    response = client.get("/metrics")

    assert response.status_code == 200
    assert b"app_cpu_usage_percent" in response.data


def test_invalid_endpoint(client):
    response = client.get("/invalid")

    assert response.status_code == 404
