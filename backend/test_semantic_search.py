from app.product_intelligence.semantic_search import SemanticProductSearch
from app.main import app
from fastapi.testclient import TestClient


PRODUCTS = [
    {"id": 1, "name": "Amul Cow Milk - 1L", "brand": "Amul", "category": "dairy", "tags": ["milk", "dairy"], "price": 52},
    {"id": 2, "name": "Basmati Rice - 1kg", "brand": "India Gate", "category": "grains", "tags": ["rice", "basmati"], "price": 120},
    {"id": 3, "name": "Red Chili Powder", "brand": "Everest", "category": "spices", "tags": ["chili", "spice"], "price": 75},
]


def test_semantic_search_returns_milk_result():
    ranker = SemanticProductSearch(PRODUCTS)
    ranked = ranker.search("milk for breakfast", top_k=3)
    assert ranked
    assert ranked[0]["product"]["id"] == 1
    assert 0 <= ranked[0]["similarity"] <= 1
    assert 0 <= ranked[0]["ranking_score"] <= 1
    assert ranked[0]["match_explanation"]


def test_semantic_search_biryani_ingredients():
    ranker = SemanticProductSearch(PRODUCTS)
    rice = ranker.search("biryani rice", top_k=3)
    chili = ranker.search("biryani spices", top_k=3)
    assert rice[0]["product"]["id"] == 2
    assert chili[0]["product"]["id"] == 3


def test_empty_catalog_returns_no_results():
    ranker = SemanticProductSearch([])
    assert ranker.search("milk", top_k=5) == []


def test_rebuild_updates_product_id_mapping():
    ranker = SemanticProductSearch(PRODUCTS)
    new_products = [
        {"id": "new-1", "name": "Fresh Toned Milk", "brand": "Local", "category": "dairy", "tags": ["milk"], "price": 50}
    ]
    ranker.rebuild_if_changed(new_products)
    assert ranker.search("milk", top_k=1)[0]["product"]["id"] == "new-1"
    assert ranker._id_map == ["new-1"]


def test_semantic_search_api():
    client = TestClient(app)
    response = client.post("/api/v1/products/semantic-search", json={"query": "milk for breakfast", "top_k": 3})
    assert response.status_code == 200
    data = response.json()
    assert data["live"] is False
    assert data["aiMatched"] is True
    assert data["total"] > 0
    assert all(product["source"] == "sample" for product in data["products"])
    assert all("rankingScore" in product for product in data["products"])


def test_semantic_search_api_requires_query():
    client = TestClient(app)
    response = client.post("/api/v1/products/semantic-search", json={"query": "", "top_k": 5})
    assert response.status_code == 200
    assert response.json()["products"] == []
