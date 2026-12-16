"""
test_parser.py - Automated test cases for QUICKCART AI (Input Intelligence).

Run with:
    pytest test_parser.py -v
"""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from main import app
from parser import GroceryInputParser, parse_grocery_input
from schemas import InputType, ParseRequest, ParsedGroceryResponse

client = TestClient(app)
parser = GroceryInputParser()


def test_basic_grocery_list() -> None:
    """Extract products, quantities, and normalized units from a natural sentence."""
    result = parser.parse("Add 2 liters of milk, 1 dozen eggs, and 500g paneer")

    assert result.input_type == InputType.GROCERY_LIST
    assert result.recipe is None
    assert result.total_items == 3

    extracted = [(item.name, item.quantity, item.unit) for item in result.items]
    assert extracted == [
        ("milk", 2.0, "liter"),
        ("eggs", 1.0, "dozen"),
        ("paneer", 500.0, "g"),
    ]


def test_fractions_decimals_and_number_words() -> None:
    """Handle decimals, word numbers ('half', 'two'), and mixed fractions ('1 1/2')."""
    result = parser.parse(
        "Buy 1.5 kg tomatoes, half kg onions, 1 1/2 cups flour, and two packets of Maggi"
    )

    extracted = [(item.name, item.quantity, item.unit) for item in result.items]
    assert extracted == [
        ("tomatoes", 1.5, "kg"),
        ("onions", 0.5, "kg"),
        ("flour", 1.5, "cup"),
        ("maggi", 2.0, "packet"),
    ]


def test_numbered_bullets_with_decimals() -> None:
    """Strip numbered list bullets ('1. ') without breaking decimals ('1.5')."""
    result = parser.parse("1. 500g paneer\n2. 1.5 kg tomatoes")

    extracted = [(item.name, item.quantity, item.unit) for item in result.items]
    assert extracted == [
        ("paneer", 500.0, "g"),
        ("tomatoes", 1.5, "kg"),
    ]


def test_items_without_explicit_quantity_or_unit() -> None:
    """Default quantity to 1.0 and unit to None when not stated."""
    result = parser.parse("milk, a loaf of bread, butter")

    extracted = [(item.name, item.quantity, item.unit) for item in result.items]
    assert extracted == [
        ("milk", 1.0, None),
        ("bread", 1.0, "loaf"),
        ("butter", 1.0, None),
    ]


def test_compound_product_and_duplicate_merging() -> None:
    """Preserve compound names like 'mac and cheese' and merge matching (name, unit) items."""
    result = parser.parse("Buy 1 box mac and cheese, 2 apples, and 3 apples")

    extracted = [(item.name, item.quantity, item.unit) for item in result.items]
    assert extracted == [
        ("mac and cheese", 1.0, "box"),
        ("apples", 5.0, None),
    ]


def test_catalog_recipe_with_servings_scaling() -> None:
    """Expand a built-in recipe and scale ingredient quantities by serving count."""
    result = parser.parse("I want to make pasta for 4 people")

    assert result.input_type == InputType.RECIPE
    assert result.recipe is not None
    assert result.recipe.recipe_name == "pasta"
    assert result.recipe.servings == 4
    assert result.recipe.source == "catalog"

    by_name = {item.name: (item.quantity, item.unit) for item in result.items}
    assert by_name["penne pasta"] == (400.0, "g")
    assert by_name["tomatoes"] == (6.0, "piece")


@pytest.mark.parametrize(
    "text",
    [
        "I want ingredients for paneer butter masala for 4 people.",
        "I need ingredients for paneer butter masala for 4 people.",
        "I want paneer butter masala recipe for 4 people.",
        "Paneer butter masala for 4 people.",
    ],
)
def test_paneer_recipe_phrasing_variations(text: str) -> None:
    """Recognize common paneer butter masala recipe phrasings and serving counts."""
    result = parser.parse(text)

    assert result.input_type == InputType.RECIPE
    assert result.recipe is not None
    assert result.recipe.recipe_name == "paneer butter masala"
    assert result.recipe.servings == 4
    assert result.recipe.source == "catalog"
    assert result.total_items == 6

    by_name = {item.name: (item.quantity, item.unit) for item in result.items}
    assert by_name["paneer"] == (500.0, "g")
    assert by_name["tomatoes"] == (8.0, "piece")
    assert by_name["onions"] == (4.0, "piece")
    assert by_name["butter"] == (4.0, "tbsp")
    assert by_name["fresh cream"] == (100.0, "ml")
    assert by_name["ginger garlic paste"] == (2.0, "tbsp")


def test_pasted_recipe_text() -> None:
    """Parse multi-line pasted recipe ingredients into structured items."""
    text = (
        "Recipe: Chocolate Pancakes (4 servings)\n"
        "- 2 cups all purpose flour\n"
        "- 2 eggs\n"
        "- 3 tbsp cocoa powder"
    )
    result = parser.parse(text)

    assert result.input_type == InputType.RECIPE
    assert result.recipe is not None
    assert result.recipe.recipe_name == "chocolate pancakes"
    assert result.recipe.servings == 4
    assert result.recipe.source == "user_ingredients"
    assert result.total_items == 3


def test_make_sure_does_not_trigger_recipe_mode() -> None:
    """Ensure phrases like 'make sure to buy...' stay in grocery list mode."""
    result = parser.parse("Make sure to buy 2 liters of milk and 1 bread")

    assert result.input_type == InputType.GROCERY_LIST
    assert result.recipe is None
    assert [(i.name, i.quantity, i.unit) for i in result.items] == [
        ("milk", 2.0, "liter"),
        ("bread", 1.0, None),
    ]


def test_unknown_recipe_returns_warning() -> None:
    """Return a helpful warning instead of crashing when a dish is not in the catalog."""
    result = parser.parse("Recipe for lasagna")

    assert result.input_type == InputType.RECIPE
    assert result.items == []
    assert len(result.warnings) == 1


def test_validation_errors() -> None:
    """Reject blank input via both Pydantic schema validation and parser function."""
    with pytest.raises(ValidationError):
        ParseRequest(text="   ")

    with pytest.raises(ValueError):
        parse_grocery_input("   ")


def test_json_serialization_roundtrip() -> None:
    """Verify Pydantic JSON serialization and deserialization work cleanly."""
    original = parser.parse("2 kg rice, 1 bottle olive oil")
    json_payload = original.model_dump_json()
    restored = ParsedGroceryResponse.model_validate_json(json_payload)

    assert restored == original


def test_fastapi_endpoints() -> None:
    """Verify /, /health, /recipes, and /parse FastAPI endpoints."""
    root_res = client.get("/")
    assert root_res.status_code == 200
    assert root_res.json()["docs"] == "/docs"

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "ok"

    recipes_res = client.get("/recipes")
    assert recipes_res.status_code == 200
    assert "pasta" in recipes_res.json()

    parse_res = client.post(
        "/parse",
        json={"text": "Add 2 liters of milk, 1 dozen eggs, and 500g paneer"},
    )
    assert parse_res.status_code == 200
    body = parse_res.json()
    assert body["total_items"] == 3
    assert body["input_type"] == "grocery_list"

    bad_res = client.post("/parse", json={"text": "   "})
    assert bad_res.status_code == 422
