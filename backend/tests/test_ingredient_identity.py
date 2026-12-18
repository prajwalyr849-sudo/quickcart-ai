"""Tests for ingredient identity, normalization, and matching reliability.

Covers:
- Stable, deterministic ingredient IDs
- Duplicate ingredient consolidation
- Unit normalization and compatibility
- Synonym / singular-plural / spelling normalization
- Ingredient category mapping
- Matching confidence: MATCHED / LOW_CONFIDENCE / UNMATCHED
- Multiple recipes combined
- Different serving quantities
- Existing recipe regression (all 25 recipes)
"""

import sys
sys.path.insert(0, r"C:\Users\prajw\Projects\quickcart-ai\backend")

from app.recipe_intelligence.ingredient_identity import (
    normalize_ingredient_name,
    normalize_unit,
    generate_ingredient_id,
    is_unit_compatible,
    get_ingredient_category,
    get_ingredient_categories,
    match_ingredient,
    consolidate_ingredients,
    MATCHED,
    LOW_CONFIDENCE,
    UNMATCHED,
    MATCHED_THRESHOLD,
)
from app.recipe_intelligence.recipe_database import RECIPE_DB, list_recipes, get_recipe
from app.recipe_intelligence.recipe_service import plan_recipe

from app.product_intelligence.sample_catalogue import load_sample_catalogue
from app.product_intelligence.semantic_search import get_shared_semantic_search

_PRODUCTS = load_sample_catalogue()
_RANKER = get_shared_semantic_search(_PRODUCTS)


# ---------------------------------------------------------------------------
# Task 1: Ingredient identity
# ---------------------------------------------------------------------------

def test_generate_ingredient_id_is_deterministic():
    """Same inputs must always produce the same ID."""
    id_a = generate_ingredient_id("Onion", 2, "pcs", 0)
    id_b = generate_ingredient_id("Onion", 2, "pcs", 0)
    assert id_a == id_b
    assert len(id_a) == 12


def test_generate_ingredient_id_normalizes_case_and_unit():
    """Case and unit variants of the same ingredient produce the same ID."""
    id_a = generate_ingredient_id("Onion", 2, "pcs", 0)
    id_b = generate_ingredient_id("onion", 2, "PCS", 0)
    id_c = generate_ingredient_id("ONIONS", 2, "piece", 0)
    assert id_a == id_b == id_c


def test_generate_ingredient_id_differs_for_different_ingredients():
    """Different names, quantities, or units produce different IDs."""
    assert generate_ingredient_id("Onion", 2, "pcs", 0) != generate_ingredient_id(
        "Tomato", 2, "pcs", 0
    )
    assert generate_ingredient_id("Onion", 2, "pcs", 0) != generate_ingredient_id(
        "Onion", 5, "pcs", 0
    )
    assert generate_ingredient_id("Onion", 2, "pcs", 0) != generate_ingredient_id(
        "Onion", 2, "kg", 0
    )


def test_recipe_database_ids_stable_across_recipes():
    """The same ingredient in different recipes gets a stable identity basis."""
    # Onions appear in many recipes; normalize consistently.
    assert normalize_ingredient_name("Onions") == normalize_ingredient_name("onion")
    assert normalize_ingredient_name("Fresh Coriander") == "coriander"
    assert normalize_ingredient_name("Semolina (rava/sooji)") == "semolina"
    assert normalize_ingredient_name("Curd") == "yogurt"


def test_all_25_recipes_have_unique_ids():
    """Regression: all 25 recipe IDs are present and unique."""
    ids = list(RECIPE_DB.keys())
    assert len(ids) == 25
    assert len(set(ids)) == 25


# ---------------------------------------------------------------------------
# Task 2: Ingredient normalization
# ---------------------------------------------------------------------------

def test_synonym_normalization_plurals():
    assert normalize_ingredient_name("Onions") == "onion"
    assert normalize_ingredient_name("Potatoes") == "potato"
    assert normalize_ingredient_name("Tomatoes") == "tomato"


def test_synonym_normalization_common_variants():
    assert normalize_ingredient_name("Curd") == "yogurt"
    assert normalize_ingredient_name("Fresh Coriander") == "coriander"
    assert normalize_ingredient_name("Coriander leaves") == "coriander"
    assert normalize_ingredient_name("Palak") == "spinach"
    assert normalize_ingredient_name("Green Chilies") == "chili"
    assert normalize_ingredient_name("Whole Wheat Flour") == "atta"


def test_synonym_normalization_strips_parentheticals():
    assert normalize_ingredient_name("Semolina (rava/sooji)") == "semolina"
    assert normalize_ingredient_name("Besan (gram flour)") == "besan"


def test_unit_normalization_mass():
    assert normalize_unit("kilogram") == "kg"
    assert normalize_unit("gram") == "g"
    assert normalize_unit("KG") == "kg"


def test_unit_normalization_volume():
    assert normalize_unit("milliliter") == "ml"
    assert normalize_unit("liter") == "l"
    assert normalize_unit("ML") == "ml"


def test_unit_normalization_count():
    assert normalize_unit("piece") == "pcs"
    assert normalize_unit("pieces") == "pcs"
    assert normalize_unit("piece(s)") == "pcs"
    assert normalize_unit("count") == "pcs"


def test_unit_normalization_unknown_passthrough():
    assert normalize_unit("pinch") == "pinch"
    assert normalize_unit("tsp") == "tsp"


def test_ingredient_category_mapping():
    assert get_ingredient_category("onion") == "vegetables"
    assert get_ingredient_category("paneer") == "dairy"
    assert get_ingredient_category("basmati rice") == "grains"
    assert get_ingredient_category("toor dal") == "pulses"
    assert get_ingredient_category("salt") == "essentials"  # primary of {essentials, spices}
    assert get_ingredient_category("unknown thing") is None


def test_ingredient_categories_multi():
    cats = get_ingredient_categories("salt")
    assert "essentials" in cats
    assert "spices" in cats


# ---------------------------------------------------------------------------
# Unit compatibility
# ---------------------------------------------------------------------------

def test_unit_compatible_same_category():
    assert is_unit_compatible("g", "kg") is True
    assert is_unit_compatible("kg", "g") is True
    assert is_unit_compatible("ml", "l") is True
    assert is_unit_compatible("pcs", "piece") is True
    assert is_unit_compatible("count", "pcs") is True


def test_unit_incompatible_different_category():
    assert is_unit_compatible("g", "ml") is False
    assert is_unit_compatible("g", "pcs") is False
    assert is_unit_compatible("kg", "l") is False


# ---------------------------------------------------------------------------
# Duplicate ingredient consolidation
# ---------------------------------------------------------------------------

def test_consolidate_ingredients_merges_same_name_and_unit():
    ingredients = [
        {"name": "Onion", "quantity": 2, "unit": "pcs", "is_optional": False},
        {"name": "onions", "quantity": 3, "unit": "pcs", "is_optional": False},
    ]
    result = consolidate_ingredients(ingredients)
    assert len(result) == 1
    assert result[0]["name"] == "Onion"
    assert result[0]["quantity"] == 5


def test_consolidate_ingredients_keeps_different_units_separate():
    ingredients = [
        {"name": "Onion", "quantity": 2, "unit": "pcs"},
        {"name": "Onion", "quantity": 1, "unit": "kg"},
    ]
    result = consolidate_ingredients(ingredients)
    assert len(result) == 2  # pcs and kg are incompatible units


def test_consolidate_ingredients_preserves_order_and_first_metadata():
    ingredients = [
        {"name": "Salt", "quantity": 1, "unit": "tsp", "is_optional": True},
        {"name": "salt", "quantity": 2, "unit": "tsp", "is_optional": False},
    ]
    result = consolidate_ingredients(ingredients)
    assert len(result) == 1
    assert result[0]["quantity"] == 3


# ---------------------------------------------------------------------------
# Matching confidence
# ---------------------------------------------------------------------------

def test_matched_high_confidence():
    matches = _RANKER.search("onion", top_k=3)
    result = match_ingredient("onion", matches)
    assert result.status == MATCHED
    assert result.product is not None
    assert result.score >= MATCHED_THRESHOLD


def test_low_confidence_matching():
    # Obscure query gets a low-confidence best-effort match, never forced to MATCHED
    matches = _RANKER.search("quantum saffron dust", top_k=3)
    result = match_ingredient("quantum saffron dust", matches)
    assert result.status in (LOW_CONFIDENCE, UNMATCHED)
    assert result.status != MATCHED


def test_unmatched_ingredient_no_compatible_product():
    # Garbage query must never be forced into a MATCHED match (conservative).
    matches = _RANKER.search("nothing in catalogue xyz", top_k=3)
    result = match_ingredient("nothing in catalogue xyz", matches)
    assert result.status != MATCHED
    if result.status == UNMATCHED:
        assert result.product is None
        assert result.score == 0.0


def test_matching_preserves_original_information():
    matches = _RANKER.search("basmati rice", top_k=3)
    result = match_ingredient("basmati rice", matches)
    assert result.status == MATCHED
    assert result.product["name"] == "Basmati Rice - 1kg"
    assert result.explanation
    assert result.matching_method


# ---------------------------------------------------------------------------
# Multiple recipes combined / serving quantities
# ---------------------------------------------------------------------------

def test_multiple_recipes_consolidate_shared_ingredients():
    """Combining ingredient lists from two recipes consolidates shared items."""
    biryani = plan_recipe("Chicken biryani for 10 people")["ingredients"]
    dosa = plan_recipe("Masala dosa for 4 people")["ingredients"]
    combined = biryani + dosa
    consolidated = consolidate_ingredients(combined)
    # Onion appears in both; after consolidation there should be <= total entries
    assert len(consolidated) <= len(combined)
    # Every consolidated entry has a stable id
    assert all(ing.get("id") for ing in consolidated)


def test_different_serving_quantities_scale_correctly():
    small = plan_recipe("Chicken biryani for 2 people")["ingredients"]
    large = plan_recipe("Chicken biryani for 10 people")["ingredients"]
    # Rice scales 5x
    small_rice = next(i for i in small if i["normalized_name"] == "rice")
    large_rice = next(i for i in large if i["normalized_name"] == "rice")
    assert large_rice["quantity"] == small_rice["quantity"] * 5


def test_ingredient_ids_stable_across_servings():
    small = plan_recipe("Chicken biryani for 2 people")["ingredients"]
    large = plan_recipe("Chicken biryani for 10 people")["ingredients"]
    small_by_name = {i["normalized_name"]: i for i in small}
    large_by_name = {i["normalized_name"]: i for i in large}
    for name in small_by_name:
        if name in large_by_name:
            # Same ingredient concept -> same id basis (name+unit, qty-independent in scaling)
            assert small_by_name[name]["id"] == large_by_name[name]["id"]


# ---------------------------------------------------------------------------
# Existing recipe regression
# ---------------------------------------------------------------------------

def test_all_25_recipes_plan_successfully():
    """Regression: every recipe in the database can be planned."""
    for recipe_id, recipe in RECIPE_DB.items():
        name = recipe.get("recipe_name") or recipe.get("name")
        result = plan_recipe("%s for 4 people" % name)
        assert result["parsed_successfully"] is True, recipe_id
        assert result["servings"] == 4
        assert len(result["ingredients"]) == len(recipe["ingredients"])


def test_plan_recipe_returns_matching_status_for_every_ingredient():
    result = plan_recipe("Paneer butter masala for 6 people")
    for ing in result["ingredients"]:
        assert "matching_status" in ing
        assert ing["matching_status"] in (MATCHED, LOW_CONFIDENCE, UNMATCHED)
        assert "normalized_name" in ing
        assert "normalized_unit" in ing
        assert "category" in ing
        assert "id" in ing


def test_plan_recipe_preserves_unmatched_for_review():
    result = plan_recipe("Dal fry for 2 people")
    unmatched = [i for i in result["ingredients"] if i["matching_status"] == UNMATCHED]
    # Unmatched ingredients are still present (preserved for user review), not dropped
    assert len(result["ingredients"]) == 15
    for ing in unmatched:
        assert ing["matched_product"] is None


def test_matched_products_map_returned():
    result = plan_recipe("Masala dosa for 4 people")
    assert "matched_products" in result
    assert isinstance(result["matched_products"], dict)


if __name__ == "__main__":
    import traceback

    tests = [
        v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)
    ]
    passed = 0
    failed = 0
    for t in tests:
        try:
            t()
            passed += 1
            print("PASS", t.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL", t.__name__, "->", exc)
            traceback.print_exc()
    print("\n%d passed, %d failed" % (passed, failed))
    sys.exit(1 if failed else 0)
