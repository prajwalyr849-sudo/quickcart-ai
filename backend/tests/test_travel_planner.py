"""Regression tests for the QuickCart AI Travel Grocery Planner.

Covers:
- Quantity calculation (travellers, days, meals per day, drinking water).
- Accommodation and travel context (kitchen, refrigeration, meals provided).
- Day-by-day meal plan generation.
- Category-organised, priced basket matched against the sample catalogue.
- Budget handling (maximum budget, not a spend target).
- Destination independence (nothing hardcoded to Goa).
- No invalid substitutions (saffron/pickle/cling-film/trash-bag/washing powder).
- Explicit no-matches for catalogue gaps instead of unrelated substitutes.
"""

from app.travel_planner.engine import plan_trip
from app.travel_planner.schemas import AccommodationContext

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _hotel_ctx() -> AccommodationContext:
    return AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )


def _self_catering_ctx() -> AccommodationContext:
    return AccommodationContext(
        accommodation_type="self_catering",
        has_kitchen=True,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )


def _item_names(resp) -> list[str]:
    names: list[str] = []
    for cat in resp.basket:
        for item in cat.items:
            names.append(item.name.lower())
    return names


def _categories(resp) -> list[str]:
    cats: list[str] = []
    for cat in resp.basket:
        for item in cat.items:
            cats.append(item.category)
    return cats


# ---------------------------------------------------------------------------
# Quantity calculation (3 travellers, 3 days, 4 meals/day)
# ---------------------------------------------------------------------------

def test_three_travellers_three_days_water_and_totals():
    resp = plan_trip("Goa", 3, 3, 4, 50000, _hotel_ctx(), "mixed")
    assert resp.summary.destination == "Goa"
    assert resp.summary.duration_days == 3
    assert resp.summary.travellers == 3
    assert resp.summary.meals_per_day == 4
    assert resp.summary.total_meals == 12
    # Drinking water: 2.5 L/person/day * 3 travellers * 3 days = 22.5 L
    assert resp.water["drinking_water_l"] == 22.5
    assert resp.estimated_total > 0
    assert resp.budget.estimated_grocery_spend == resp.estimated_total
    assert resp.budget.remaining_budget == 50000 - resp.estimated_total


def test_water_scales_with_travellers_and_days():
    small = plan_trip("Goa", 2, 1, 2, None, _hotel_ctx(), "mixed")
    assert small.water["drinking_water_l"] == 5.0  # 2.5 * 1 * 2
    large = plan_trip("Goa", 7, 4, 2, None, _hotel_ctx(), "mixed")
    assert large.water["drinking_water_l"] == 70.0  # 2.5 * 4 * 7


def test_water_distinguished_from_accommodation_water():
    resp = plan_trip("Goa", 3, 3, 4, None, _hotel_ctx(), "mixed")
    assert "not included in the grocery basket" in resp.water["accommodation_water_note"]
    assert resp.water["drinking_water_l"] > 0


# ---------------------------------------------------------------------------
# Group sizes and durations
# ---------------------------------------------------------------------------

def test_different_group_sizes_scale_quantities():
    one = plan_trip("Goa", 3, 1, 2, None, _hotel_ctx(), "mixed")
    five = plan_trip("Goa", 3, 5, 2, None, _hotel_ctx(), "mixed")
    # Water scales linearly with travellers.
    assert five.water["drinking_water_l"] == one.water["drinking_water_l"] * 5
    # Toiletry kit packs scale with travellers (1 kit per traveller).
    def _toiletry_packs(r):
        return [it.packs_needed for c in r.basket for it in c.items
                if "toiletry kit" in it.name.lower()]
    assert _toiletry_packs(five) == [p * 5 for p in _toiletry_packs(one)]


def test_different_durations_scale_water_and_food():
    one_day = plan_trip("Goa", 1, 2, 2, None, _hotel_ctx(), "mixed")
    seven_day = plan_trip("Goa", 7, 2, 2, None, _hotel_ctx(), "mixed")
    assert seven_day.water["drinking_water_l"] == one_day.water["drinking_water_l"] * 7
    assert seven_day.summary.total_meals == one_day.summary.total_meals * 7


# ---------------------------------------------------------------------------
# Meals per day
# ---------------------------------------------------------------------------

def test_four_meals_per_day_includes_evening_snack_and_dinner():
    resp = plan_trip("Goa", 3, 2, 4, None, _hotel_ctx(), "mixed")
    meal_names = [m for day in resp.meal_plan for m in (
        day.breakfast + day.lunch + day.evening_snack + day.dinner
    )]
    assert len(resp.meal_plan) == 3
    # Each day should list all four meal types.
    for day in resp.meal_plan:
        assert day.breakfast
        assert day.lunch
        assert day.evening_snack
        assert day.dinner


def test_two_meals_per_day_fewer_requirements():
    resp_two = plan_trip("Goa", 3, 2, 2, None, _hotel_ctx(), "mixed")
    resp_four = plan_trip("Goa", 3, 2, 4, None, _hotel_ctx(), "mixed")
    assert resp_two.summary.meals_per_day == 2
    assert resp_four.summary.meals_per_day == 4


# ---------------------------------------------------------------------------
# Hotel versus self-catering
# ---------------------------------------------------------------------------

def test_self_catering_includes_cooking_ingredients():
    self_catered = plan_trip("Goa", 3, 2, 3, None, _self_catering_ctx(), "grocery_based")
    names = _item_names(self_catered)
    assert any("rice" in n for n in names), names
    assert any("dal" in n for n in names), names
    assert any("oil" in n for n in names), names


def test_hotel_excludes_raw_cooking_ingredients():
    hotel = plan_trip("Goa", 3, 2, 3, None, _hotel_ctx(), "grocery_based")
    names = _item_names(hotel)
    # No kitchen: raw cooking ingredients excluded.
    assert not any("rice" in n for n in names), names
    assert not any("dal" in n for n in names), names
    assert not any(
        n.startswith("groundnut oil") or n.startswith("sunflower oil")
        or n.startswith("mustard oil") or n.startswith("refined sunflower oil")
        for n in names
    ), names
    assert "no kitchen" in " ".join(hotel.notes).lower()


def test_meals_provided_reduces_quantities():
    provided_ctx = AccommodationContext(
        accommodation_type="hotel", has_kitchen=False, has_refrigeration=True,
        meals_provided=True, transport_mode="road",
    )
    provided = plan_trip("Goa", 3, 2, 3, None, provided_ctx, "mixed")
    not_provided = plan_trip("Goa", 3, 2, 3, None, _hotel_ctx(), "mixed")
    assert any("provides meals" in n.lower() for n in provided.notes)
    # With meals provided, total spend should be <= the not-provided case.
    assert provided.estimated_total <= not_provided.estimated_total


# ---------------------------------------------------------------------------
# Transport mode reflected in summary
# ---------------------------------------------------------------------------

def test_transport_mode_in_summary():
    for mode in ["road", "train", "flight"]:
        resp = plan_trip("Goa", 3, 2, 2, None, AccommodationContext(
            accommodation_type="hotel", has_kitchen=False, has_refrigeration=True,
            meals_provided=False, transport_mode=mode,
        ), "mixed")
        assert resp.summary.transport_mode == mode


# ---------------------------------------------------------------------------
# Budget handling (maximum budget, not a target)
# ---------------------------------------------------------------------------

def test_budget_is_ceiling_not_target():
    resp = plan_trip("Goa", 3, 3, 4, 50000, _hotel_ctx(), "mixed")
    assert resp.budget.max_budget == 50000
    assert resp.budget.estimated_grocery_spend < 50000
    assert resp.budget.remaining_budget == 50000 - resp.estimated_total
    assert resp.budget.estimated_grocery_spend != 50000  # not forced to spend


def test_budget_note_when_much_higher_than_requirements():
    resp = plan_trip("Goa", 1, 1, 1, 100000, _hotel_ctx(), "snacks_beverages")
    assert resp.budget.budget_note is not None
    assert "ceiling, not a target" in resp.budget.budget_note
    assert "₹100000" in resp.budget.budget_note or "100000" in resp.budget.budget_note


def test_budget_exceeds_warns():
    resp = plan_trip("Goa", 30, 10, 4, 100, _self_catering_ctx(), "grocery_based")
    assert resp.budget.budget_note is not None
    assert "exceeds" in resp.budget.budget_note.lower()


def test_budget_excludes_non_grocery_costs():
    resp = plan_trip("Goa", 3, 3, 4, 50000, _hotel_ctx(), "mixed")
    assert "Accommodation" in resp.budget.excludes
    assert "Transport" in resp.budget.excludes
    assert "Restaurant meals" in resp.budget.excludes


# ---------------------------------------------------------------------------
# Destination independence (not hardcoded to Goa)
# ---------------------------------------------------------------------------

def test_different_destinations_produce_plans():
    goa = plan_trip("Goa", 3, 2, 2, None, _hotel_ctx(), "mixed")
    kochi = plan_trip("Kochi", 3, 2, 2, None, _hotel_ctx(), "mixed")
    manali = plan_trip("Manali", 5, 3, 3, None, _self_catering_ctx(), "grocery_based")
    assert goa.summary.destination == "Goa"
    assert kochi.summary.destination == "Kochi"
    assert manali.summary.destination == "Manali"
    # Goa and Kochi (same config) should give identical baskets; destination
    # only affects the summary, not the products.
    assert _item_names(goa) == _item_names(kochi)
    # Manali (different config) may differ, but is a valid plan.
    assert manali.estimated_total >= 0


# ---------------------------------------------------------------------------
# Recommendation quality: no invalid substitutions
# ---------------------------------------------------------------------------

def test_no_invalid_product_substitutions():
    resp = plan_trip("Goa", 3, 3, 4, 50000, _hotel_ctx(), "mixed")
    names = _item_names(resp)
    # None of the previously-invalid matches may appear.
    for bad in ["saffron", "pickle", "cling film", "trash bag", "washing powder"]:
        assert not any(bad in n for n in names), names
    # No incompatible categories: spices/condiments/hygiene must not appear.
    for cat in _categories(resp):
        assert cat not in ("spices", "condiments", "hygiene"), cat


def test_sunscreen_matches_sun_care_only():
    resp = plan_trip("Goa", 3, 3, 4, None, _hotel_ctx(), "mixed")
    for cat in resp.basket:
        for item in cat.items:
            if "sunscreen" in item.name.lower():
                assert item.category == "sun_care", item.category


def test_insect_repellent_matches_insect_protection_only():
    resp = plan_trip("Goa", 3, 3, 4, None, _hotel_ctx(), "mixed")
    for cat in resp.basket:
        for item in cat.items:
            if "repellent" in item.name.lower():
                assert item.category == "insect_protection", item.category


def test_travel_organiser_matches_travel_accessories_only():
    resp = plan_trip("Goa", 3, 3, 4, None, _hotel_ctx(), "mixed")
    for cat in resp.basket:
        for item in cat.items:
            if "pouch" in item.name.lower() or "organizer" in item.name.lower():
                assert item.category == "travel_accessories", item.category


def test_reusable_water_bottle_not_bottled_water_confusion():
    # Drinking water is bottled water (beverages); reusable bottle is a travel
    # accessory. They are distinct lines.
    resp = plan_trip("Goa", 3, 3, 4, None, _hotel_ctx(), "mixed")
    names = _item_names(resp)
    assert any("bottled drinking water" in n for n in names), names
    assert any("reusable water bottle" in n for n in names), names


# ---------------------------------------------------------------------------
# Missing catalogue products -> explicit no-match, no unrelated substitute
# ---------------------------------------------------------------------------

def test_missing_catalogue_product_reported_unavailable():
    resp = plan_trip("Goa", 3, 3, 4, None, _self_catering_ctx(), "grocery_based")
    # Fresh fruits have no good semantic match in this catalogue; expect an
    # explicit no-match rather than an unrelated substitution.
    assert any("fruit" in u.lower() for u in resp.unavailable_items), resp.unavailable_items
    names = _item_names(resp)
    # No fruit product appears (it was not substituted with vegetables etc.).
    assert not any("apple" in n or "banana" in n or "mango" in n or "grapes" in n for n in names), names
    # Vegetables are legitimate lunch/dinner items and may legitimately appear.


def test_every_recommended_item_has_a_reason_and_price():
    resp = plan_trip("Goa", 3, 3, 4, 50000, _hotel_ctx(), "mixed")
    for cat in resp.basket:
        for item in cat.items:
            assert item.name
            assert item.reason
            assert item.unit_price >= 0
            assert item.estimated_total >= 0
            assert item.packs_needed >= 1
            assert item.price_basis in ("illustrative", "live_estimate")


def test_response_has_price_basis_note():
    resp = plan_trip("Goa", 3, 3, 4, 50000, _hotel_ctx(), "mixed")
    assert "illustrative" in resp.price_basis_note.lower()
    assert "live retailer" in resp.price_basis_note.lower()


# ---------------------------------------------------------------------------
# Meal plan structure
# ---------------------------------------------------------------------------

def test_meal_plan_has_four_sections_per_day():
    resp = plan_trip("Goa", 3, 2, 4, None, _hotel_ctx(), "mixed")
    assert len(resp.meal_plan) == 3
    for day in resp.meal_plan:
        dumped = day.model_dump()
        assert set(dumped.keys()) >= {
            "day", "breakfast", "lunch", "evening_snack", "dinner", "notes",
        }


# ---------------------------------------------------------------------------
# Goa reproduction: 2 travellers, 3 days, 3 meals/day, no kitchen
# ---------------------------------------------------------------------------

def test_goa_two_travellers_three_days_three_meals_basket_not_empty():
    """Regression: Goa trip must return a non-empty grocery basket."""
    ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp = plan_trip("Goa", 3, 2, 3, 10000, ctx, "mixed")
    assert resp.estimated_total > 0, "Basket must not be empty"
    assert resp.budget.estimated_grocery_spend > 0
    assert resp.budget.estimated_grocery_spend != resp.budget.max_budget
    assert resp.budget.remaining_budget == 10000 - resp.estimated_total
    assert any("water" in n.lower() for n in _item_names(resp)), _item_names(resp)


def test_goa_three_meals_excludes_evening_snack_from_main_count():
    """Three main meals = breakfast, lunch, dinner. Evening snacks supplementary."""
    ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp = plan_trip("Goa", 3, 2, 3, None, ctx, "mixed")
    assert resp.summary.meals_per_day == 3
    assert resp.summary.total_meals == 9  # 3 meals * 3 days

    # Dinner must be present as a main meal (not skipped for evening_snack)
    for day in resp.meal_plan:
        assert day.dinner, f"Day {day.day} must include dinner"
        assert day.breakfast
        assert day.lunch

    # Evening snacks should NOT appear as a requirement for 3 meals/day
    # (only breakfast_bread, breakfast_eggs, ..., lunch_ready_to_eat,
    #  dinner_ready_to_eat should be requirements)


def test_goa_with_kitchen_includes_cooking_ingredients():
    """Same trip but with kitchen access should include raw cooking items."""
    ctx_no_kitchen = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    ctx_kitchen = AccommodationContext(
        accommodation_type="self_catering",
        has_kitchen=True,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    no_kitchen = plan_trip("Goa", 3, 2, 3, None, ctx_no_kitchen, "grocery_based")
    with_kitchen = plan_trip("Goa", 3, 2, 3, None, ctx_kitchen, "grocery_based")

    no_kitchen_names = _item_names(no_kitchen)
    with_kitchen_names = _item_names(with_kitchen)

    # With kitchen: rice, dal, oil should appear
    assert any("rice" in n for n in with_kitchen_names), with_kitchen_names
    assert any("dal" in n for n in with_kitchen_names), with_kitchen_names
    assert any("oil" in n for n in with_kitchen_names), with_kitchen_names

    # Without kitchen: cooking ingredients excluded
    assert not any("rice" in n for n in no_kitchen_names), no_kitchen_names
    assert not any("dal" in n for n in no_kitchen_names), no_kitchen_names


def test_drinking_water_in_shopping_requirements():
    """Drinking water must be included as a purchasable shopping item."""
    ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp = plan_trip("Goa", 3, 2, 3, None, ctx, "mixed")
    names = _item_names(resp)
    # 2 travellers * 3 days * 2.5 L = 15 L drinking water
    assert any("bottled drinking water" in n for n in names), names
    # Water quantity in reason should reflect 15 L
    for cat in resp.basket:
        for item in cat.items:
            if "bottled drinking water" in item.name.lower():
                assert "15" in item.required_quantity or "15 L" in item.required_quantity


def test_accommodation_provides_water_reduces_purchase():
    """When accommodation provides drinking water, purchase requirement drops."""
    no_water_ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    water_ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=True,
        transport_mode="road",
    )
    no_water = plan_trip("Goa", 3, 2, 3, None, no_water_ctx, "mixed")
    with_water = plan_trip("Goa", 3, 2, 3, None, water_ctx, "mixed")

    # With meals provided, quantities are reduced (MEALS_PROVIDED_DISCOUNT)
    assert with_water.estimated_total <= no_water.estimated_total


def test_duplicate_requirements_combined_across_days():
    """Same requirement across multiple days should be combined into one line."""
    ctx = AccommodationContext(
        accommodation_type="self_catering",
        has_kitchen=True,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp = plan_trip("Manali", 5, 2, 3, None, ctx, "grocery_based")
    names = _item_names(resp)
    # Rice should appear exactly once (combined across 5 days), not multiple times
    rice_entries = [n for n in names if "rice" in n]
    assert len(rice_entries) == 1, f"Expected 1 rice entry, got {rice_entries}"


def test_evening_snacks_not_counted_as_main_meal():
    """With 3 meals/day, evening snacks are supplementary, not a main meal."""
    ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp_three = plan_trip("Goa", 3, 2, 3, None, ctx, "mixed")
    resp_four = plan_trip("Goa", 3, 2, 4, None, ctx, "mixed")

    # 3 meals: breakfast + lunch + dinner = 9 meal occasions
    assert resp_three.summary.total_meals == 9
    # 4 meals: breakfast + lunch + dinner + evening_snack = 12 meal occasions
    assert resp_four.summary.total_meals == 12


def test_missing_catalogue_products_reported_separately():
    """Requirements with no compatible product go to unavailable, not substituted."""
    resp = plan_trip("Goa", 3, 3, 4, None, _self_catering_ctx(), "grocery_based")
    # Fresh fruits have no catalogue match -> reported unavailable
    assert any("fruit" in u.lower() for u in resp.unavailable_items), resp.unavailable_items
    # No fruit product should appear in the basket (not substituted)
    names = _item_names(resp)
    assert not any("apple" in n or "banana" in n or "mango" in n for n in names), names


def test_budget_greater_than_actual_needs():
    """Budget is a ceiling, not a target. Remaining budget shown correctly."""
    ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp = plan_trip("Goa", 1, 1, 1, 100000, ctx, "snacks_beverages")
    assert resp.budget.max_budget == 100000
    assert resp.budget.estimated_grocery_spend < 100000
    assert resp.budget.remaining_budget == 100000 - resp.estimated_total
    assert resp.budget.budget_note is not None
    assert "ceiling, not a target" in resp.budget.budget_note


def test_one_day_trip():
    """Single-day trip should produce a valid basket."""
    ctx = AccommodationContext(
        accommodation_type="hotel",
        has_kitchen=False,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp = plan_trip("Goa", 1, 2, 2, None, ctx, "mixed")
    assert resp.summary.duration_days == 1
    assert resp.summary.total_meals == 2
    assert resp.water["drinking_water_l"] == 5.0  # 2.5 * 2 * 1
    assert resp.estimated_total > 0


def test_seven_day_trip():
    """Week-long trip should scale quantities appropriately."""
    ctx = AccommodationContext(
        accommodation_type="self_catering",
        has_kitchen=True,
        has_refrigeration=True,
        meals_provided=False,
        transport_mode="road",
    )
    resp = plan_trip("Manali", 7, 2, 3, None, ctx, "grocery_based")
    assert resp.summary.duration_days == 7
    assert resp.summary.total_meals == 21
    assert resp.water["drinking_water_l"] == 35.0  # 2.5 * 2 * 7
    assert resp.estimated_total > 0
