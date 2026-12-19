"""Regression tests for the QuickCart AI Event & Celebration Planner.

Covers:
- Requirement generation from guest count, duration and event type.
- Quantity formulas (beverages, snacks, dessert, dinnerware).
- Event-type and indoor/outdoor context differences (main course, appetizers,
  ice, decorations).
- Inclusion toggles and existing-supply exclusions.
- Category-grouped basket, pack multiplication and totals.
- Budget handling as a maximum ceiling, not a spend target.
- Demo/live metadata and notes.
"""

import pytest
from fastapi.testclient import TestClient

from app.event_planner.engine import plan_event
from app.event_planner.schemas import EventPlanRequest
from app.integrations import quickcommerce
from app.main import app

client = TestClient(app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _plan(**overrides) -> object:
    payload = {
        "occasion": "Test Celebration",
        "num_guests": 10,
        "event_type": "birthday",
        "duration_hours": 3,
        "include_snacks": True,
        "include_beverages": True,
        "include_dessert": True,
        "include_dinnerware": True,
        "indoor_outdoor": "indoor",
    }
    payload.update(overrides)
    return plan_event(EventPlanRequest(**payload))


def _requirements(resp) -> dict:
    return {req.key: req for req in resp.requirements}


def _basket_items(resp) -> list:
    return [item for cat in resp.basket for item in cat.items]


# ---------------------------------------------------------------------------
# Requirements and quantities
# ---------------------------------------------------------------------------

def test_birthday_requirements_and_quantity_formulas():
    resp = _plan()

    reqs = _requirements(resp)
    expected_keys = {
        "soft_drinks",
        "drinking_water",
        "juice",
        "snacks",
        "dessert",
        "plates",
        "cups",
        "napkins",
        "cutlery",
        "decorations",
    }
    assert set(reqs) == expected_keys
    # Birthday events do not need a main course or appetizers.
    assert "main_course" not in reqs
    assert "appetizers" not in reqs
    assert "ice" not in reqs

    # 10 guests, 3 hours: soft drinks 0.25 L/guest/hour, water 0.20 L/guest/hour.
    assert reqs["soft_drinks"].quantity == 7.5
    assert reqs["drinking_water"].quantity == 6.0
    # Juice 0.20 L/guest, snacks 0.20 kg/guest, dessert 0.10 kg/guest.
    assert reqs["juice"].quantity == 2.0
    assert reqs["snacks"].quantity == 2.0
    assert reqs["dessert"].quantity == 1.0
    # Dinnerware: plates 1.1/guest/meal, cups 1.1/guest/2h slot,
    # napkins 2.2/guest/meal, cutlery 1 set/guest.
    assert reqs["plates"].quantity == 11.0
    assert reqs["cups"].quantity == 22.0
    assert reqs["napkins"].quantity == 22.0
    assert reqs["cutlery"].quantity == 10.0
    assert reqs["decorations"].quantity == 1.0


def test_quantities_scale_with_guests_and_duration():
    small = _plan(num_guests=4, duration_hours=2)
    large = _plan(num_guests=20, duration_hours=6)

    small_reqs = _requirements(small)
    large_reqs = _requirements(large)

    # Soft drinks / water scale with guests and hours.
    assert small_reqs["soft_drinks"].quantity == 2.0  # 4 * 0.25 * 2
    assert large_reqs["soft_drinks"].quantity == 30.0  # 20 * 0.25 * 6
    assert small_reqs["drinking_water"].quantity == 1.6  # 4 * 0.20 * 2
    assert large_reqs["drinking_water"].quantity == 24.0  # 20 * 0.20 * 6

    # Plates/napkins scale per meal (ceil(hours / 3)); cups per 2-hour slot.
    assert small_reqs["plates"].quantity == 4.0  # 1 meal
    assert large_reqs["plates"].quantity == 44.0  # 2 meals
    assert small_reqs["cups"].quantity == 4.0  # 1 slot
    assert large_reqs["cups"].quantity == 66.0  # 3 slots


def test_occasion_name_does_not_change_quantities():
    first = _plan(occasion="Aarav's 10th birthday")
    second = _plan(occasion="Meera's 50th birthday")

    first_reqs = {key: req.quantity for key, req in _requirements(first).items()}
    second_reqs = {key: req.quantity for key, req in _requirements(second).items()}
    assert first_reqs == second_reqs
    assert first.occasion == "Aarav's 10th birthday"
    assert second.occasion == "Meera's 50th birthday"


# ---------------------------------------------------------------------------
# Event type and setting context
# ---------------------------------------------------------------------------

def test_dinner_needs_main_course_and_appetizers():
    resp = _plan(event_type="dinner")
    reqs = _requirements(resp)

    assert reqs["main_course"].quantity == 3.0  # 10 guests * 0.30 kg
    assert reqs["main_course"].unit == "kg"
    assert reqs["appetizers"].quantity == 1.5  # 10 guests * 0.15 kg
    assert "ice" not in reqs
    assert "decorations" not in reqs


def test_outdoor_party_adds_ice_but_indoor_does_not():
    outdoor = _requirements(_plan(event_type="party", num_guests=20, duration_hours=4, indoor_outdoor="outdoor"))
    indoor = _requirements(_plan(event_type="party", num_guests=20, duration_hours=4, indoor_outdoor="indoor"))
    mixed = _requirements(_plan(event_type="party", num_guests=20, duration_hours=4, indoor_outdoor="mixed"))

    # 20 guests, 4 hours -> 2 ice slots: (20/10) * 1.0 * 2 = 4.0 kg.
    assert outdoor["ice"].quantity == 4.0
    assert mixed["ice"].quantity == 4.0
    assert "ice" not in indoor

    # Party always includes main course, appetizers and decorations.
    assert outdoor["main_course"].quantity == 6.0  # 20 * 0.30
    assert outdoor["appetizers"].quantity == 3.0  # 20 * 0.15
    assert outdoor["decorations"].quantity == 1.0


# ---------------------------------------------------------------------------
# Inclusion toggles and existing supplies
# ---------------------------------------------------------------------------

def test_toggles_exclude_corresponding_requirements():
    resp = _plan(
        include_snacks=False,
        include_beverages=False,
        include_dessert=False,
        include_dinnerware=False,
    )
    assert set(_requirements(resp)) == {"decorations"}
    assert resp.unavailable_items == []


def test_existing_supplies_are_excluded():
    resp = _plan(
        existing_supplies=[
            "plates",
            "cups",
            "napkins",
            "cutlery",
            "decorations",
        ]
    )
    reqs = _requirements(resp)
    for key in ("plates", "cups", "napkins", "cutlery", "decorations"):
        assert key not in reqs
    # Requirements not covered by existing supplies remain.
    assert "soft_drinks" in reqs
    assert "snacks" in reqs
    assert any("Existing supplies excluded" in note for note in resp.notes)


def test_notes_report_disabled_sections():
    resp = _plan(
        include_snacks=False,
        include_beverages=False,
        include_dessert=False,
        include_dinnerware=False,
    )
    notes = " ".join(resp.notes)
    assert "Beverages excluded" in notes
    assert "Snacks excluded" in notes
    assert "Dessert/cake excluded" in notes
    assert "Dinnerware excluded" in notes
    assert "10 guest(s) over 3 hour(s)" in notes


# ---------------------------------------------------------------------------
# Basket, pack calculation and totals
# ---------------------------------------------------------------------------

def test_basket_is_grouped_and_totals_are_consistent():
    resp = _plan()
    assert resp.basket, "expected matched catalogue items"

    seen_names: set[str] = set()
    seen_categories: set[str] = set()
    for cat in resp.basket:
        assert cat.items, f"empty basket category: {cat.category}"
        assert cat.category not in seen_categories
        seen_categories.add(cat.category)
        expected_category_total = round(sum(item.estimated_total for item in cat.items), 2)
        assert cat.category_total == expected_category_total

        for item in cat.items:
            product_key = item.name.lower()
            assert product_key not in seen_names, f"duplicate product: {item.name}"
            seen_names.add(product_key)
            assert 1 <= item.packs_needed <= 100
            assert item.unit_price >= 0
            assert item.estimated_total == round(item.unit_price * item.packs_needed, 2)
            assert item.price_basis == "illustrative"
            assert item.source == "sample"

    expected_total = round(sum(cat.category_total for cat in resp.basket), 2)
    assert resp.estimated_total == expected_total
    assert resp.budget.estimated_grocery_spend == expected_total


def test_budget_is_a_ceiling_not_a_target():
    baseline = _plan()
    total = baseline.estimated_total

    no_budget = baseline
    assert no_budget.budget.max_budget is None
    assert no_budget.budget.remaining_budget is None
    assert no_budget.budget.budget_note is None

    within_capacity = _plan(budget_inr=total + 1000)
    assert within_capacity.budget.max_budget == total + 1000
    assert within_capacity.budget.remaining_budget == 1000
    assert "Within budget" in (within_capacity.budget.budget_note or "")

    ample = _plan(budget_inr=max(total * 4, total + 5000))
    assert "ceiling, not a target" in (ample.budget.budget_note or "")

    too_low = _plan(budget_inr=1)
    assert too_low.budget.remaining_budget == round(1 - total, 2)
    assert "exceeds the maximum budget" in (too_low.budget.budget_note or "")
    assert any("exceeds the maximum budget" in note for note in too_low.notes)


def test_response_echoes_request_and_demo_metadata():
    resp = _plan(
        occasion="Suhas's 20th Birthday",
        num_guests=25,
        event_type="party",
        duration_hours=4,
    )
    assert resp.occasion == "Suhas's 20th Birthday"
    assert resp.num_guests == 25
    assert resp.event_type == "party"
    assert resp.duration_hours == 4
    assert resp.request_id.startswith("event_")
    assert resp.demo_mode is True
    assert "illustrative" in resp.price_basis_note.lower()
    assert resp.retailer_comparison == []
    assert resp.live_search_attempted is False
    assert resp.live_search_status == "disabled"
    assert resp.live_search_message is None
    assert resp.live_platforms == []


# ---------------------------------------------------------------------------
# Required real-world event scenarios
# ---------------------------------------------------------------------------

def test_30_guests_birthday_4h_mixed_food():
    resp = _plan(
        occasion="Aarav's 10th birthday",
        num_guests=30,
        event_type="birthday",
        duration_hours=4,
        food_preferences="mixed",
    )
    reqs = _requirements(resp)

    assert resp.num_guests == 30
    assert resp.duration_hours == 4
    assert resp.food_preferences == "mixed"
    assert resp.indoor_outdoor == "indoor"
    assert resp.demo_mode is True

    # 30 guests over 4 hours, mixed food: quantities scale from first principles.
    assert reqs["soft_drinks"].quantity == 30.0  # 30 * 0.25 * 4
    assert reqs["drinking_water"].quantity == 24.0  # 30 * 0.20 * 4
    assert reqs["juice"].quantity == 6.0  # 30 * 0.20
    assert reqs["snacks"].quantity == 6.0  # 30 * 0.20
    assert reqs["dessert"].quantity == 3.0  # 30 * 0.10
    # 4 hours -> 2 meal slots (ceil(4/3)) and 2 cup slots (ceil(4/2)).
    assert reqs["plates"].quantity == 66.0  # 30 * 1.1 * 2
    assert reqs["cups"].quantity == 66.0  # 30 * 1.1 * 2
    assert reqs["napkins"].quantity == 132.0  # 30 * 2.2 * 2
    assert reqs["cutlery"].quantity == 30.0
    assert reqs["decorations"].quantity == 1.0
    assert "main_course" not in reqs
    assert "ice" not in reqs

    items = _basket_items(resp)
    assert items, "expected matched sample products"
    assert all(item.source == "sample" for item in items)
    assert resp.estimated_total == round(
        sum(cat.category_total for cat in resp.basket), 2
    )


def test_20_guests_vegetarian_gathering_excludes_non_vegetarian_food():
    resp = _plan(
        occasion="Family vegetarian gathering",
        num_guests=20,
        event_type="party",
        duration_hours=3,
        food_preferences="vegetarian",
    )
    reqs = _requirements(resp)

    assert resp.food_preferences == "vegetarian"
    assert any("vegetarian" in note.lower() for note in resp.notes)
    assert reqs["main_course"].quantity == 6.0  # 20 * 0.30
    assert reqs["appetizers"].quantity == 3.0  # 20 * 0.15

    items = _basket_items(resp)
    assert items
    names = " ".join(item.name.lower() for item in items)
    for forbidden in ("chicken", "mutton", "meat", "egg"):
        assert forbidden not in names
    # Vegetarian appetizers should resolve to a vegetarian product (e.g. paneer).
    appetizer_items = [i for i in items if i.requirement_key == "appetizers"]
    assert appetizer_items
    assert "paneer" in appetizer_items[0].name.lower()


def test_50_guests_outdoor_party_quantities():
    resp = _plan(
        occasion="Terrace house party",
        num_guests=50,
        event_type="party",
        duration_hours=4,
        food_preferences="mixed",
        indoor_outdoor="outdoor",
    )
    reqs = _requirements(resp)

    assert resp.indoor_outdoor == "outdoor"
    assert reqs["main_course"].quantity == 15.0  # 50 * 0.30
    assert reqs["appetizers"].quantity == 7.5  # 50 * 0.15
    assert reqs["snacks"].quantity == 10.0
    assert reqs["dessert"].quantity == 5.0
    assert reqs["soft_drinks"].quantity == 50.0  # 50 * 0.25 * 4
    assert reqs["drinking_water"].quantity == 40.0
    assert reqs["ice"].quantity == 10.0  # (50/10) * 1.0 * 2 slots
    assert reqs["plates"].quantity == 110.0  # 50 * 1.1 * 2
    assert reqs["cups"].quantity == 110.0
    assert reqs["napkins"].quantity == 220.0
    assert reqs["cutlery"].quantity == 50.0
    assert reqs["decorations"].quantity == 1.0
    assert any("outdoor" in note.lower() for note in resp.notes)


def test_indoor_dinner_party_is_indoor_and_non_vegetarian_aware():
    resp = _plan(
        occasion="Indoor dinner party",
        num_guests=8,
        event_type="dinner",
        duration_hours=2,
        food_preferences="non_vegetarian",
        indoor_outdoor="indoor",
    )
    reqs = _requirements(resp)

    assert resp.indoor_outdoor == "indoor"
    assert resp.food_preferences == "non_vegetarian"
    assert reqs["main_course"].quantity == 2.4  # 8 * 0.30
    assert reqs["appetizers"].quantity == 1.2  # 8 * 0.15
    assert "ice" not in reqs
    assert "decorations" not in reqs

    items = _basket_items(resp)
    main_course_items = [i for i in items if i.requirement_key == "main_course"]
    assert main_course_items
    assert any(
        word in main_course_items[0].name.lower()
        for word in ("chicken", "mutton", "egg")
    )


def test_budget_omitted_is_valid_and_creates_no_ceiling():
    resp = _plan(
        occasion="No budget birthday",
        num_guests=15,
        event_type="birthday",
        duration_hours=3,
        budget_inr=None,
    )
    assert resp.budget.max_budget is None
    assert resp.budget.remaining_budget is None
    assert resp.budget.budget_note is None
    assert resp.budget.estimated_grocery_spend == resp.estimated_total
    assert resp.estimated_total > 0


def test_partial_existing_supplies_only_excludes_specified_items():
    resp = _plan(
        occasion="Existing supplies party",
        num_guests=12,
        event_type="birthday",
        duration_hours=3,
        existing_supplies=["plates", "cups"],
    )
    reqs = _requirements(resp)
    assert "plates" not in reqs
    assert "cups" not in reqs
    assert "napkins" in reqs
    assert "cutlery" in reqs
    assert resp.existing_supplies == ["plates", "cups"]
    assert any("Existing supplies excluded" in note for note in resp.notes)


def test_selected_categories_override_include_flags():
    resp = _plan(
        occasion="Snacks and drinks only",
        num_guests=10,
        event_type="birthday",
        duration_hours=3,
        selected_categories=["snacks", "beverages"],
    )
    reqs = _requirements(resp)
    assert "snacks" in reqs
    assert "soft_drinks" in reqs
    assert "dessert" not in reqs
    assert "plates" not in reqs
    assert resp.selected_categories == ["snacks", "beverages"]
    assert any("Shopping categories selected" in note for note in resp.notes)


def test_dietary_requirements_filter_incompatible_products():
    resp = _plan(
        occasion="Vegan dairy-free party",
        num_guests=10,
        event_type="party",
        duration_hours=3,
        food_preferences="vegan",
        dietary_requirements=["no_nuts", "dairy_free", "gluten_free"],
    )
    assert resp.food_preferences == "vegan"
    assert resp.dietary_requirements == ["no_nuts", "dairy_free", "gluten_free"]
    names = " ".join(item.name.lower() for item in _basket_items(resp))
    for forbidden in ("chicken", "mutton", "egg", "chocolate", "paneer", "milk", "bread"):
        assert forbidden not in names
    assert any("Dietary requirements applied" in note for note in resp.notes)


# ---------------------------------------------------------------------------
# Live retailer search + graceful fallback
# ---------------------------------------------------------------------------

def test_live_search_unavailable_falls_back_to_marked_demo(monkeypatch):
    calls = []

    def fake_search(query, platforms=None):
        calls.append((query, platforms))
        return {
            "status": "error",
            "error": "QUICKCOMMERCE_API_KEY is missing",
            "error_kind": "auth",
            "platforms": {},
            "results": [],
        }

    monkeypatch.setattr(quickcommerce, "search_products", fake_search)

    resp = _plan(
        occasion="Live unavailable birthday",
        num_guests=12,
        event_type="birthday",
        duration_hours=3,
        use_live=True,
        live_platforms=["blinkit", "zepto"],
    )

    assert calls, "live search should have been attempted"
    assert calls[0][1] == ["blinkit", "zepto"]
    assert resp.live_search_attempted is True
    assert resp.live_search_status == "unavailable"
    assert resp.demo_mode is True
    assert resp.live_platforms == ["blinkit", "zepto"]
    message = resp.live_search_message or ""
    assert "QUICKCOMMERCE_API_KEY" in message
    assert "DEMO" in message
    assert "not live" in message
    # Fully functional demo basket, clearly marked illustrative.
    items = _basket_items(resp)
    assert items
    assert all(item.source == "sample" for item in items)
    assert all(item.price_basis == "illustrative" for item in items)
    assert resp.retailer_comparison == []
    assert any("Live retailer search is unavailable" in note for note in resp.notes)


def test_live_search_exception_does_not_fail_plan(monkeypatch):
    def exploding_search(query, platforms=None):
        raise RuntimeError("provider network down")

    monkeypatch.setattr(quickcommerce, "search_products", exploding_search)

    resp = _plan(
        occasion="Live error party",
        num_guests=10,
        event_type="birthday",
        use_live=True,
    )
    assert resp.live_search_status == "error"
    assert resp.demo_mode is True
    assert "provider network down" in (resp.live_search_message or "")
    assert _basket_items(resp)
    assert all(
        item.source == "sample" and item.price_basis == "illustrative"
        for item in _basket_items(resp)
    )


def test_live_search_success_uses_live_products_and_comparison(monkeypatch):
    captured_platforms = []

    def fake_search(query, platforms=None):
        captured_platforms.append(platforms)
        slug = query.split()[0].lower()
        return {
            "status": "success",
            "error": None,
            "platforms": {
                "blinkit": {
                    "platform": "blinkit",
                    "platform_name": "Blinkit",
                    "status": "success",
                    "results": [
                        {
                            "name": f"Live {slug} blinkit pack",
                            "brand": "LiveBrand",
                            "price": 120.0,
                            "pack_size": "1kg",
                            "platform": "blinkit",
                            "availability": "in_stock",
                            "image": "https://example.com/b.jpg",
                            "link": "https://example.com/b",
                        }
                    ],
                },
                "zepto": {
                    "platform": "zepto",
                    "platform_name": "Zepto",
                    "status": "success",
                    "results": [
                        {
                            "name": f"Live {slug} zepto pack",
                            "brand": "ZeptoBrand",
                            "price": 100.0,
                            "pack_size": "1kg",
                            "platform": "zepto",
                            "availability": "in_stock",
                            "image": "https://example.com/z.jpg",
                            "link": "https://example.com/z",
                        }
                    ],
                },
            },
        }

    monkeypatch.setattr(quickcommerce, "search_products", fake_search)

    resp = _plan(
        occasion="Live success birthday",
        num_guests=10,
        event_type="birthday",
        duration_hours=2,
        use_live=True,
        live_platforms=["blinkit", "zepto"],
    )

    assert captured_platforms
    assert all(p == ["blinkit", "zepto"] for p in captured_platforms)
    assert resp.live_search_attempted is True
    assert resp.live_search_status == "success"
    assert resp.demo_mode is False
    assert resp.live_platforms == ["blinkit", "zepto"]
    items = _basket_items(resp)
    assert items
    assert all(item.source == "live" for item in items)
    assert all(item.price_basis == "live_estimate" for item in items)
    assert all(item.retailer in ("Blinkit", "Zepto") for item in items)
    assert "live" in resp.price_basis_note.lower()
    assert resp.retailer_comparison
    first_match = resp.retailer_comparison[0]
    assert first_match["best_price_retailer"] == "Zepto"
    assert first_match["best_price"] == 100.0
    assert len(first_match["products_by_retailer"]) == 2
    assert any("Live retailer prices fetched" in note for note in resp.notes)


# ---------------------------------------------------------------------------
# Endpoint contract + invalid form submissions
# ---------------------------------------------------------------------------

def test_event_plan_endpoint_accepts_full_frontend_payload():
    payload = {
        "occasion": "Suhas's 20th Birthday",
        "num_guests": 30,
        "event_type": "birthday",
        "duration_hours": 4,
        "food_preferences": "vegetarian",
        "dietary_requirements": ["no_nuts"],
        "menu_choices": ["paneer_tikka"],
        "selected_categories": ["snacks", "beverages", "dessert", "dinnerware"],
        "include_snacks": True,
        "include_beverages": True,
        "include_dessert": True,
        "include_dinnerware": True,
        "budget_inr": 5000,
        "indoor_outdoor": "outdoor",
        "existing_supplies": ["plates"],
        "use_live": False,
        "live_platforms": ["blinkit", "zepto"],
    }
    res = client.post("/api/v1/event-plan", json=payload)
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["occasion"] == payload["occasion"]
    assert body["num_guests"] == 30
    assert body["event_type"] == "birthday"
    assert body["duration_hours"] == 4
    assert body["food_preferences"] == "vegetarian"
    assert body["dietary_requirements"] == ["no_nuts"]
    assert body["menu_choices"] == ["paneer_tikka"]
    assert body["selected_categories"] == [
        "snacks",
        "beverages",
        "dessert",
        "dinnerware",
    ]
    assert body["indoor_outdoor"] == "outdoor"
    assert body["existing_supplies"] == ["plates"]
    assert body["budget"]["max_budget"] == 5000
    assert body["demo_mode"] is True
    assert body["live_search_attempted"] is False
    assert body["live_search_status"] == "disabled"
    assert body["basket"]
    assert all(
        "chicken" not in item["name"].lower() and "mutton" not in item["name"].lower()
        for cat in body["basket"]
        for item in cat["items"]
    )
    assert all(
        item["requirement_key"] != "plates"
        for cat in body["basket"]
        for item in cat["items"]
    )


def test_openapi_event_plan_schema_includes_live_and_category_fields():
    res = client.get("/openapi.json")
    assert res.status_code == 200
    schema = res.json()
    props = schema["components"]["schemas"]["EventPlanRequest"]["properties"]
    for field in (
        "occasion",
        "num_guests",
        "event_type",
        "duration_hours",
        "food_preferences",
        "selected_categories",
        "budget_inr",
        "indoor_outdoor",
        "existing_supplies",
        "use_live",
        "live_platforms",
    ):
        assert field in props, f"missing schema field: {field}"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"occasion": ""},
        {"occasion": "   "},
        {"occasion": "Party", "num_guests": 0},
        {"occasion": "Party", "duration_hours": 0},
        {"occasion": "Party", "event_type": "not_a_real_event"},
        {"occasion": "Party", "food_preferences": "only_pizza"},
        {"occasion": "Party", "indoor_outdoor": "space_station"},
        {"occasion": "Party", "live_platforms": ["amazon"]},
        {"occasion": "Party", "selected_categories": ["electronics"]},
        {"occasion": "Party", "budget_inr": -10},
        {"occasion": "Party", "dietary_requirements": "not-a-list"},
    ],
)
def test_invalid_event_form_submissions_return_422(payload):
    res = client.post("/api/v1/event-plan", json=payload)
    assert res.status_code == 422, (payload, res.status_code, res.text)
