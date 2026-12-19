# Backend tests for configurable CORS behavior.
from fastapi.testclient import TestClient

from app.main import _resolve_cors_settings, create_app


def test_cors_defaults_to_wildcard_without_credentials(monkeypatch):
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    origins, credentials = _resolve_cors_settings()
    assert origins == ["*"]
    assert credentials is False


def test_cors_parses_comma_separated_origins(monkeypatch):
    monkeypatch.setenv(
        "CORS_ORIGINS",
        "https://quickcart.vercel.app/, https://preview.vercel.app ,",
    )
    origins, credentials = _resolve_cors_settings()
    assert origins == ["https://quickcart.vercel.app", "https://preview.vercel.app"]
    assert credentials is True


def test_cors_wildcard_entry_disables_credentials(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://quickcart.vercel.app,*")
    origins, credentials = _resolve_cors_settings()
    assert origins == ["*"]
    assert credentials is False


def test_app_allows_configured_origin_only(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://quickcart.vercel.app")
    client = TestClient(create_app())

    allowed = client.get(
        "/health", headers={"Origin": "https://quickcart.vercel.app"}
    )
    assert allowed.status_code == 200
    assert (
        allowed.headers.get("access-control-allow-origin")
        == "https://quickcart.vercel.app"
    )

    disallowed = client.get("/health", headers={"Origin": "https://evil.example"})
    assert disallowed.status_code == 200
    assert disallowed.headers.get("access-control-allow-origin") is None


def test_app_wildcard_default_does_not_allow_credentials(monkeypatch):
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    client = TestClient(create_app())

    response = client.get("/health", headers={"Origin": "https://any.example"})
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "*"
    assert response.headers.get("access-control-allow-credentials") is None
