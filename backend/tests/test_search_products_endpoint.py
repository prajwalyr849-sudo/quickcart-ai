"""Regression tests for the /api/v1 product-search endpoints.

These routes live on the full application (app.main). The dev server must be
started with `uvicorn app.main:app` (from the backend directory). Starting it
with the root `main.py` (the Input-Intelligence demo app) serves an app with no
/api/v1 routes, so every frontend product-search call returned 404.
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_search_products_endpoint_is_registered_and_returns_200():
    # Regression: previously 404 when the server ran the wrong application.
    res = client.post("/api/v1/search-products", json={"query": "milk"})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["query"] == "milk"
    assert isinstance(body["products"], list)
    assert isinstance(body["total"], int)
    assert isinstance(body["live"], bool)
    # Without QUICKCOMMERCE_API_KEY the endpoint still returns 200 with a
    # graceful auth error and empty products (it never fabricates samples).
    assert isinstance(body.get("error"), (str, type(None)))


def test_products_search_sample_mode_returns_catalogue():
    res = client.post("/api/v1/products/search", json={"query": "milk", "mode": "sample"})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body.get("mode") == "sample"
    assert len(body.get("products", [])) > 0


def test_products_catalogue_is_listed():
    res = client.get("/api/v1/products/")
    assert res.status_code == 200, res.text
    body = res.json()
    assert isinstance(body.get("products"), list)
    assert len(body["products"]) > 0
    assert body.get("total") == len(body["products"])
