import pytest
from fastapi.testclient import TestClient

from infrawatch_api import __version__
from infrawatch_api.main import create_app, refuse_example_secrets


def test_health_reports_ok() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "api", "version": __version__}


def test_example_secrets_are_refused_on_a_public_address_only() -> None:
    env = {"DATABASE_URL": "postgresql://app:local-dev-app@db/x", "JWT_SECRET": "random"}
    refuse_example_secrets(env | {"WEB_URL": "http://localhost:3000"})
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        refuse_example_secrets(env | {"WEB_URL": "https://infrawatch.example.org"})
