"""Comprehensive tests for the Backend Basket Optimization Engine.

Covers the Phase 1 Step 5 requirements:
1. Single recipe basket
2. Multiple recipe basket
3. Duplicate ingredient consolidation (compatible/incompatible units)
4. Unit conversion
5. Pack-size rounding
6. Count-based products
7. Mass-based products
8. Volume-based products
9. Missing pack-size handling
10. Unmatched ingredients (excluded from basket, reported)
11. Low-confidence matches (flagged for review)
12. Incompatible products (not forced)
13. Basket cost calculations (Decimal precision)
14. Multiple recipe serving adjustments
15. Empty basket
16. Invalid input
17. Existing API regression

All monetary assertions use Decimal and 2-decimal quantization.
"""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.basket_optimization.engine import (
    BasketOptimizer,
    compute_pack_optimization,
    consolidate_recipe_ingredients,
    optimize_basket,
)
from app.basket_optimization.schemas import RecipePlanInput
from app.basket_optimization.units import (
    convert_quantity,
    parse_pack_size,
)
from app.main import app
from app.recipe_intelligence.ingredient_identity import (
    LOW_CONFIDENCE,
    UNMATCHED,
)
from app.recipe_intelligence.recipe_database import RECIPE_DB, list_recipes
from app.product_intelligence.sample_catalogue import load_sample_catalogue
from app.product_intelligence.semantic_search import SemanticProductSearch

client = TestClient(app)


def _optimize(*queries_with_servings, include_optional=True, enable_substitutions=False):
    requests = [
        RecipePlanInput(query=query, servings=servings)
        for query, servings in queries_with_servings
    ]
    return optimize_basket(
        list(requests),
        include_optional=include_optional,
        enable_substitutions=enable_substitutions,
    )


def _line_by_normalized(res, normalized_name):
    for line in res["line_items"]:
        if line["normalized_name"] == normalized_name:
            return line
    return None


def _req_by_normalized(res, normalized_name):
    for req in res["requirements"]:
        if req["normalized_name"] == normalized_name:
            return req
    return None


# ---------------------------------------------------------------------------
# 1. Single recipe basket
# ---------------------------------------------------------------------------

def test_single_recipe_basket():
    res = _optimize(("Chicken biryani", 4))
    assert res["summary"]["recipe_count"] == 1
    assert res["summary"]["line_item_count"] > 0
    assert res["summary"]["unmatched_count"] >= 0
    assert res["summary"]["estimated_total_cost"] >= Decimal("0")
    # Every line has a stable ingredient id and cost status.
    for line in res["line_items"]:
        assert line["ingredient_id"]
        assert line["cost_status"] in {"calculated", "missing_pack", "incompatible_unit"}
        assert line["currency"] == "INR"


# ---------------------------------------------------------------------------
# 2. Multiple recipe basket
# ---------------------------------------------------------------------------

def test_multiple_recipe_basket_consolidates_shared_ingredients():
    res = _optimize(("Chicken biryani", 4), ("Dal fry", 2))
    # Onion appears in both recipes; consolidated into a single requirement.
    onion = _req_by_normalized(res, "onion")
    assert onion is not None
    assert onion["source_ingredient_count"] == 2
    assert len(onion["source_recipes"]) == 2
    recipe_names = {s["recipe_name"] for s in onion["source_recipes"]}
    assert "Chicken Biryani" in recipe_names
    assert "Dal Fry" in recipe_names


def test_multiple_recipe_basket_summary_counts():
    res = _optimize(("Paneer butter masala", 4), ("Masala dosa", 4))
    assert res["summary"]["recipe_count"] == 2
    assert res["summary"]["line_item_count"] == len(res["line_items"])
    assert res["summary"]["unmatched_count"] == len(res["unmatched_ingredients"])
    assert res["summary"]["matched_count"] + res["summary"]["low_confidence_count"] == res[
        "summary"
    ]["line_item_count"]


# ---------------------------------------------------------------------------
# 3. Duplicate ingredient consolidation
# ---------------------------------------------------------------------------

def _tagged(name, qty, unit, recipe_id, recipe_name, servings, optional=False):
    return {
        "name": name,
        "quantity": qty,
        "unit": unit,
        "recipe_id": recipe_id,
        "recipe_name": recipe_name,
        "servings": servings,
        "is_optional": optional,
    }


def test_consolidate_merges_compatible_units_to_base():
    lists = [
        [
            _tagged("Rice", "1", "kg", "r1", "R1", 2),
            _tagged("rice", "500", "g", "r2", "R2", 2),
        ]
    ]
    reqs = consolidate_recipe_ingredients(lists)
    assert len(reqs) == 1
    assert reqs[0]["quantity"] == Decimal("1500")
    assert reqs[0]["unit"] == "g"
    assert reqs[0]["source_ingredient_count"] == 2


def test_consolidate_keeps_incompatible_units_separate():
    lists = [
        [
            _tagged("Onion", "2", "pcs", "r1", "R1", 2),
            _tagged("onion", "1", "kg", "r2", "R2", 2),
        ]
    ]
    reqs = consolidate_recipe_ingredients(lists)
    # count (piece) and mass (g) are incompatible -> two requirements
    assert len(reqs) == 2
    units = {r["unit"] for r in reqs}
    assert "piece" in units
    assert "g" in units


def test_consolidate_honors_include_optional():
    lists = [
        [
            _tagged("Saffron", "1", "g", "r1", "R1", 2, optional=True),
            _tagged("Rice", "300", "g", "r1", "R1", 2, optional=False),
        ]
    ]
    reqs_with = consolidate_recipe_ingredients(lists, include_optional=True)
    reqs_without = consolidate_recipe_ingredients(lists, include_optional=False)
    assert any(r["normalized_name"] == "saffron" for r in reqs_with)
    assert not any(r["normalized_name"] == "saffron" for r in reqs_without)


def test_requirement_ids_stable_across_servings():
    small = _optimize(("Chicken biryani", 2))
    large = _optimize(("Chicken biryani", 10))
    small_ids = {r["ingredient_id"] for r in small["requirements"]}
    large_ids = {r["ingredient_id"] for r in large["requirements"]}
    # Identity is name+unit based, so the same ingredient keeps its id.
    assert small_ids == large_ids


# ---------------------------------------------------------------------------
# 4. Unit conversion
# ---------------------------------------------------------------------------

def test_convert_mass_units():
    assert convert_quantity(Decimal("1500"), "g", "kg") == Decimal("1.5")
    assert convert_quantity(Decimal("1.5"), "kg", "g") == Decimal("1500")
    assert convert_quantity(Decimal("2"), "kg", "g") == Decimal("2000")


def test_convert_volume_units():
    assert convert_quantity(Decimal("1500"), "ml", "l") == Decimal("1.5")
    assert convert_quantity(Decimal("2"), "l", "ml") == Decimal("2000")


def test_convert_count_units():
    assert convert_quantity(Decimal("12"), "pcs", "piece") == Decimal("12")
    assert convert_quantity(Decimal("3"), "piece", "pcs") == Decimal("3")


def test_convert_incompatible_units_raises():
    with pytest.raises(ValueError):
        convert_quantity(Decimal("1"), "g", "ml")
    with pytest.raises(ValueError):
        convert_quantity(Decimal("1"), "pcs", "g")


def test_parse_pack_size_variants():
    assert parse_pack_size("1kg") == (Decimal("1"), "kg")
    assert parse_pack_size("500g") == (Decimal("500"), "g")
    assert parse_pack_size("1L") == (Decimal("1"), "l")
    assert parse_pack_size("500ml") == (Decimal("500"), "ml")
    assert parse_pack_size("1 piece") == (Decimal("1"), "piece")
    assert parse_pack_size("Dozen") == (Decimal("12"), "piece")
    assert parse_pack_size("10s") == (Decimal("10"), "piece")


def test_parse_pack_size_missing_or_invalid():
    assert parse_pack_size(None) is None
    assert parse_pack_size("") is None
    assert parse_pack_size("   ") is None
    assert parse_pack_size("to taste") is None


# ---------------------------------------------------------------------------
# 5-8. Pack-size rounding (mass / volume / count / exact)
# ---------------------------------------------------------------------------

def test_pack_rounding_mass():
    # 1.5 kg required, 1 kg pack -> 2 packs (2 kg purchased)
    result = compute_pack_optimization(Decimal("1500"), "g", Decimal("1"), "kg")
    assert result["packs_needed"] == 2
    assert result["purchase_quantity"] == Decimal("2000.0")
    assert result["excess_quantity"] == Decimal("500.0")
    assert result["purchase_unit"] == "g"


def test_pack_rounding_volume():
    result = compute_pack_optimization(Decimal("1500"), "ml", Decimal("1"), "l")
    assert result["packs_needed"] == 2
    assert result["purchase_quantity"] == Decimal("2000.0")


def test_pack_rounding_count():
    # 24 pieces required, Dozen (12) pack -> 2 packs, no excess
    result = compute_pack_optimization(Decimal("24"), "piece", Decimal("12"), "piece")
    assert result["packs_needed"] == 2
    assert result["purchase_quantity"] == Decimal("24.0")
    assert result["excess_quantity"] == Decimal("0.0")


def test_pack_rounding_exact_multiple_single_pack():
    result = compute_pack_optimization(Decimal("1000"), "g", Decimal("1"), "kg")
    assert result["packs_needed"] == 1
    assert result["excess_quantity"] == Decimal("0.0")


def test_pack_rounding_creates_excess():
    # 300 g required, 500 g pack -> 1 pack, 200 g excess
    result = compute_pack_optimization(Decimal("300"), "g", Decimal("500"), "g")
    assert result["packs_needed"] == 1
    assert result["excess_quantity"] == Decimal("200.0")


# ---------------------------------------------------------------------------
# 9. Missing pack-size handling
# ---------------------------------------------------------------------------

def test_missing_pack_size_yields_unestimated_cost():
    from app.basket_optimization.engine import _process_requirement

    products = [
        {
            "id": 999,
            "name": "Test Rice - 1kg",
            "brand": "Test",
            "category": "grains",
            "price": 100.0,
            "pack_size": "",  # missing pack size
            "availability": "in_stock",
            "tags": ["rice", "grain"],
        }
    ]
    ranker = SemanticProductSearch(products)
    requirement = {
        "ingredient_id": "abc123",
        "name": "rice",
        "normalized_name": "rice",
        "quantity": Decimal("1500"),
        "unit": "g",
        "unit_category": "mass",
        "source_ingredient_count": 1,
        "source_recipes": [],
    }
    result = _process_requirement(requirement, products, ranker, enable_substitutions=False)
    assert result["kind"] == "line"
    line = result["line"]
    assert line["cost_status"] == "missing_pack"
    assert line["packs_needed"] is None
    assert line["line_total"] is None
    assert any("pack size" in note.lower() for note in line["notes"])


# ---------------------------------------------------------------------------
# 10. Unmatched ingredients (excluded from basket, reported)
# ---------------------------------------------------------------------------

def test_unmatched_ingredient_excluded_from_basket():
    res = _optimize(("Chicken biryani", 2))
    unmatched_ids = {u["ingredient_id"] for u in res["unmatched_ingredients"]}
    line_ids = {li["ingredient_id"] for li in res["line_items"]}
    # Unmatched ingredients are never silently forced into the basket.
    assert unmatched_ids.isdisjoint(line_ids)
    for unmatched in res["unmatched_ingredients"]:
        assert unmatched["matching_status"] == UNMATCHED
        assert unmatched["review_required"] is True
        assert unmatched["substitution_suggestion"] is None  # substitutions off by default


def test_unmatched_with_nonsense_ingredient(monkeypatch):
    import app.basket_optimization.engine as engine
    from app.basket_optimization.engine import _process_requirement
    from app.recipe_intelligence.ingredient_identity import IngredientMatch

    def fake_match(ingredient_name, matches):
        return IngredientMatch(
            status=UNMATCHED,
            product=None,
            score=0.0,
            explanation="No category-compatible product found in catalogue",
            matching_method="none",
        )

    monkeypatch.setattr(engine, "match_ingredient", fake_match)

    products = load_sample_catalogue()
    ranker = SemanticProductSearch(products)
    requirement = {
        "ingredient_id": "zzz",
        "name": "xyz unobtainium quark",
        "normalized_name": "xyz unobtainium quark",
        "quantity": Decimal("100"),
        "unit": "g",
        "unit_category": "mass",
        "source_ingredient_count": 1,
        "source_recipes": [],
    }
    # substitutions off -> no suggestion
    result = _process_requirement(requirement, products, ranker, enable_substitutions=False)
    assert result["kind"] == "unmatched"
    unmatched = result["unmatched"]
    assert unmatched["matching_status"] == UNMATCHED
    assert unmatched["review_required"] is True
    assert unmatched["explanation"]
    assert unmatched["substitution_suggestion"] is None

    # substitutions on -> suggestion offered but still requires review
    result_with = _process_requirement(requirement, products, ranker, enable_substitutions=True)
    assert result_with["kind"] == "unmatched"
    suggestion = result_with["unmatched"]["substitution_suggestion"]
    assert suggestion is not None
    assert suggestion["requires_review"] is True
    assert suggestion["reason"]


# ---------------------------------------------------------------------------
# 11. Low-confidence matches (flagged for review)
# ---------------------------------------------------------------------------

def test_low_confidence_match_flagged_for_review(monkeypatch):
    import app.basket_optimization.engine as engine
    from app.recipe_intelligence.ingredient_identity import IngredientMatch

    def fake_match(ingredient_name, matches):
        product = matches[0]["product"] if matches else None
        return IngredientMatch(
            status=LOW_CONFIDENCE,
            product=product,
            score=0.5,
            explanation="forced low confidence for test",
            matching_method="test",
        )

    monkeypatch.setattr(engine, "match_ingredient", fake_match)

    res = _optimize(("Dal fry", 2))
    lows = [li for li in res["line_items"] if li["matching_status"] == LOW_CONFIDENCE]
    assert lows, "expected at least one low-confidence line"
    assert all(li["review_required"] is True for li in lows)
    # Low-confidence items ARE included in the basket but flagged for review.
    assert all(li["product"] is not None for li in lows)


def test_low_confidence_count_in_summary(monkeypatch):
    import app.basket_optimization.engine as engine
    from app.recipe_intelligence.ingredient_identity import IngredientMatch

    def fake_match(ingredient_name, matches):
        product = matches[0]["product"] if matches else None
        return IngredientMatch(
            status=LOW_CONFIDENCE,
            product=product,
            score=0.4,
            explanation="forced",
            matching_method="test",
        )

    monkeypatch.setattr(engine, "match_ingredient", fake_match)
    res = _optimize(("Dal fry", 2))
    assert res["summary"]["low_confidence_count"] == len(res["line_items"])


# ---------------------------------------------------------------------------
# 12. Incompatible products (not forced; separate units)
# ---------------------------------------------------------------------------

def test_incompatible_unit_not_priced():
    res = _optimize(("Chicken biryani", 4))
    incompatible = [li for li in res["line_items"] if li["cost_status"] == "incompatible_unit"]
    assert incompatible, "expected at least one incompatible-unit line (e.g. count vs mass)"
    for line in incompatible:
        assert line["packs_needed"] is None
        assert line["line_total"] is None
        assert any("incompatible" in note.lower() for note in line["notes"])


# ---------------------------------------------------------------------------
# 13. Basket cost calculations (Decimal precision)
# ---------------------------------------------------------------------------

def test_basket_total_equals_sum_of_line_totals_decimal():
    res = _optimize(("Paneer butter masala", 4))
    total = sum(
        (li["line_total"] for li in res["line_items"] if li["line_total"] is not None),
        Decimal("0"),
    )
    assert total == res["summary"]["estimated_total_cost"]
    # Every total is quantized to 2 decimals (cents).
    for li in res["line_items"]:
        if li["line_total"] is not None:
            assert li["line_total"] == li["line_total"].quantize(Decimal("0.01"))


def test_line_total_equals_price_times_packs_decimal():
    res = _optimize(("Chicken biryani", 4))
    for li in res["line_items"]:
        if li["packs_needed"] is not None and li["product"] is not None:
            expected = (
                Decimal(str(li["product"]["price"])) * Decimal(li["packs_needed"])
            ).quantize(Decimal("0.01"))
            assert li["line_total"] == expected


def test_total_packs_sum():
    res = _optimize(("Chicken biryani", 4))
    expected_packs = sum(li["packs_needed"] for li in res["line_items"] if li["packs_needed"] is not None)
    if expected_packs > 0:
        assert res["summary"]["total_packs"] == expected_packs
    else:
        assert res["summary"]["total_packs"] is None


def test_money_serialized_as_two_decimals():
    res = _optimize(("Chicken biryani", 4))
    assert res["summary"]["estimated_total_cost"] == res["summary"]["estimated_total_cost"].quantize(Decimal("0.01"))
    # API JSON serializes money as 2-decimal strings.
    api = client.post(
        "/api/v1/basket/plan",
        json={"recipes": [{"query": "Chicken biryani", "servings": 4}]},
    ).json()
    total = api["summary"]["estimated_total_cost"]
    assert isinstance(total, str)
    assert total == f"{Decimal(total):.2f}"


def test_unestimated_items_counted():
    res = _optimize(("Chicken biryani", 4))
    unestimated = sum(
        1 for li in res["line_items"] if li["line_total"] is None
    )
    assert res["summary"]["unestimated_items"] == unestimated


# ---------------------------------------------------------------------------
# 14. Multiple recipe serving adjustments
# ---------------------------------------------------------------------------

def test_serving_adjustments_scale_quantities():
    small = _optimize(("Chicken biryani", 2))
    large = _optimize(("Chicken biryani", 10))
    small_rice = _req_by_normalized(small, "rice")
    large_rice = _req_by_normalized(large, "rice")
    assert large_rice["quantity"] == small_rice["quantity"] * 5


def test_multiple_recipes_different_servings_reflected():
    res = _optimize(("Chicken biryani", 4), ("Dal fry", 2))
    onion = _req_by_normalized(res, "onion")
    # Biryani@4 contributes 4 pcs, Dal Fry@2 contributes 1 pc -> 5 pcs total.
    assert onion["quantity"] == Decimal("5")
    servings_by_recipe = {s["recipe_name"]: s["servings"] for s in res["recipes"]}
    assert servings_by_recipe["Chicken Biryani"] == 4
    assert servings_by_recipe["Dal Fry"] == 2


# ---------------------------------------------------------------------------
# 15. Empty basket
# ---------------------------------------------------------------------------

def test_empty_basket_via_api():
    resp = client.post("/api/v1/basket/plan", json={"recipes": []})
    assert resp.status_code == 200
    data = resp.json()
    assert data["summary"]["estimated_total_cost"] == "0.00"
    assert data["summary"]["line_item_count"] == 0
    assert data["requirements"] == []
    assert data["line_items"] == []


def test_empty_basket_via_engine():
    res = optimize_basket([])
    assert res["summary"]["estimated_total_cost"] == Decimal("0.00")
    assert res["line_items"] == []
    assert res["unmatched_ingredients"] == []


# ---------------------------------------------------------------------------
# 16. Invalid input
# ---------------------------------------------------------------------------

def test_invalid_empty_query_returns_422():
    resp = client.post("/api/v1/basket/plan", json={"recipes": [{"query": ""}]})
    assert resp.status_code == 422


def test_invalid_zero_servings_returns_422():
    resp = client.post("/api/v1/basket/plan", json={"recipes": [{"query": "Dal fry", "servings": 0}]})
    assert resp.status_code == 422


def test_invalid_negative_servings_returns_422():
    resp = client.post("/api/v1/basket/plan", json={"recipes": [{"query": "Dal fry", "servings": -3}]})
    assert resp.status_code == 422


def test_invalid_unknown_dish_returns_422():
    resp = client.post("/api/v1/basket/plan", json={"recipes": [{"query": "Pizza delivery"}]})
    assert resp.status_code == 422


def test_invalid_missing_body_returns_422():
    resp = client.post("/api/v1/basket/plan")
    assert resp.status_code == 422


def test_too_many_recipes_returns_422():
    recipes = [{"query": "Dal fry"} for _ in range(51)]
    resp = client.post("/api/v1/basket/plan", json={"recipes": recipes})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# 17. Existing API regression + recipe database integrity
# ---------------------------------------------------------------------------

def test_existing_recipes_plan_endpoint_still_works():
    resp = client.post("/api/v1/recipes/plan", json={"query": "Chicken biryani for 4 people"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["parsed_successfully"] is True
    assert data["servings"] == 4
    assert len(data["ingredients"]) > 0


def test_existing_products_endpoint_still_works():
    resp = client.get("/api/v1/products/")
    assert resp.status_code == 200
    data = resp.json()
    # 71 original grocery products + 8 new travel products (sun care,
    # insect protection, travel accessories).
    assert data["total"] == 79
    assert len(data["products"]) == 79
    categories = {p["category"] for p in data["products"]}
    assert {"sun_care", "insect_protection", "travel_accessories"} <= categories


def test_health_endpoint_still_works():
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/api/v1/health").json()["status"] == "ok"


def test_recipe_database_exactly_25():
    assert len(RECIPE_DB) == 25
    assert len(list_recipes()) == 25
    assert len({rid for rid in RECIPE_DB}) == 25


def test_all_25_recipes_can_be_basketed():
    for recipe_id in RECIPE_DB:
        recipe = RECIPE_DB[recipe_id]
        name = recipe.get("recipe_name") or recipe.get("name")
        res = optimize_basket([RecipePlanInput(query=f"{name} for 4", servings=4)])
        assert res["summary"]["recipe_count"] == 1, recipe_id
        assert res["summary"]["line_item_count"] > 0, recipe_id


def test_substitutions_are_opt_in_and_not_applied():
    # With substitutions disabled, unmatched items carry no suggestion.
    res = _optimize(("Chicken biryani", 2), enable_substitutions=False)
    for unmatched in res["unmatched_ingredients"]:
        assert unmatched["substitution_suggestion"] is None
    # And unmatched ingredients remain out of line_items.
    unmatched_ids = {u["ingredient_id"] for u in res["unmatched_ingredients"]}
    assert unmatched_ids.isdisjoint({li["ingredient_id"] for li in res["line_items"]})


def test_substitutions_opt_in_for_unmatched():
    res = _optimize(("Chicken biryani", 2), enable_substitutions=True)
    # Any unmatched ingredient that has a compatible candidate gets a suggestion.
    for unmatched in res["unmatched_ingredients"]:
        if unmatched["substitution_suggestion"] is not None:
            suggestion = unmatched["substitution_suggestion"]
            assert suggestion["requires_review"] is True
            assert suggestion["reason"]


def test_basket_optimizer_facade():
    optimizer = BasketOptimizer()
    res = optimizer.optimize([RecipePlanInput(query="Dal fry", servings=2)])
    assert res["summary"]["recipe_count"] == 1
    assert res["summary"]["line_item_count"] > 0


def test_line_item_product_has_frontend_compatible_fields():
    res = _optimize(("Chicken biryani", 4))
    priced = [li for li in res["line_items"] if li["product"] is not None]
    assert priced
    product = priced[0]["product"]
    for field in ("id", "name", "brand", "category", "price", "pack_size", "availability", "source"):
        assert field in product
    assert isinstance(product["price"], float)
    assert product["source"] == "sample"
    assert product["availability_source"] == "sample_catalogue_static"