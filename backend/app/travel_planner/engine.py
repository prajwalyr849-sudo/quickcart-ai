"""Travel Grocery Planner engine.

Turns a trip description (destination, duration, travellers, meals per day,
budget, accommodation and travel context) into:

- a day-by-day meal plan,
- an intelligent quantity calculation for drinking water and groceries,
- a category-organised, priced basket matched against the sample catalogue,
- budget handling (maximum budget, not a spend target).

Nothing is hardcoded to any specific destination. Destination only influences
practical notes (e.g. beach vs hill vs city), never the product list itself.
"""

from __future__ import annotations

import math
import re
import uuid
from typing import List, Optional

from app.product_intelligence.sample_catalogue import load_sample_catalogue
from app.product_intelligence.semantic_search import get_shared_semantic_search

from .schemas import (
    AccommodationContext,
    BasketCategory,
    BudgetInfo,
    DayMealPlan,
    TripLineItem,
    TripPlanResponse,
    TripSummary,
)

# ---------------------------------------------------------------------------
# Configuration constants (all overridable, none destination-specific)
# ---------------------------------------------------------------------------

#: Default drinking-water planning estimate (litres per person per day).
DAILY_WATER_L_PER_PERSON = 2.5

#: Default food quantity (servings) per person per meal.
SERVINGS_PER_MEAL_PER_PERSON = 1.0

#: How much of a day's meals to cover when the accommodation provides meals.
MEALS_PROVIDED_DISCOUNT = 0.5

#: Upper bound on packs suggested for a single line (avoid over-stocking).
MAX_PACKS_PER_LINE = 50

#: Categories presented in the basket, in display order. These keys match
#: the lowercase product categories from the sample catalogue.
BASKET_CATEGORY_ORDER = [
    "grains",
    "pulses",
    "protein",
    "oils",
    "vegetables",
    "dairy",
    "bakery",
    "snacks",
    "beverages",
    "fruits",
    "personal_care",
    "travel_accessories",
    "sun_care",
    "insect_protection",
]

#: Display name for each basket category key.
CATEGORY_DISPLAY_NAME: dict[str, str] = {
    "grains": "Food essentials",
    "pulses": "Food essentials",
    "protein": "Food essentials",
    "oils": "Food essentials",
    "vegetables": "Food essentials",
    "dairy": "Food essentials",
    "bakery": "Food essentials",
    "snacks": "Snacks",
    "beverages": "Beverages",
    "fruits": "Fruits",
    "personal_care": "Personal care",
    "travel_accessories": "Travel essentials",
    "sun_care": "Travel essentials",
    "insect_protection": "Travel essentials",
}

#: Friendly display name for each requirement key (used in unavailable lists).
REQUIREMENT_DISPLAY_NAME: dict[str, str] = {
    "drinking_water": "Drinking water",
    "breakfast_bread": "Breakfast bread",
    "breakfast_eggs": "Breakfast eggs",
    "breakfast_milk": "Breakfast milk",
    "breakfast_fruits": "Breakfast fruits",
    "breakfast_tea_coffee": "Breakfast tea / coffee",
    "lunch_ready_to_eat": "Lunch ready-to-eat meals",
    "lunch_rice": "Lunch rice",
    "lunch_dal": "Lunch dal",
    "lunch_vegetables": "Lunch vegetables",
    "lunch_cooking_oil": "Lunch cooking oil",
    "evening_snacks": "Evening snacks",
    "evening_tea": "Evening tea",
    "dinner_ready_to_eat": "Dinner ready-to-eat meals",
    "dinner_rice": "Dinner rice",
    "dinner_dal": "Dinner dal",
    "dinner_vegetables": "Dinner vegetables",
    "dinner_cooking_oil": "Dinner cooking oil",
    "toiletry_kit": "Toiletry kit",
    "travel_pouch": "Travel pouch / organizer",
    "water_bottle": "Reusable water bottle",
    "sunscreen": "Sunscreen",
    "insect_repellent": "Insect repellent",
    "first_aid_kit": "Travel first-aid kit",
    "soap": "Bath soap",
    "toothpaste": "Toothpaste",
}
#: rate applies when the requirement is needed once per person per day.
REQUIREMENT_SPECS: dict[str, dict] = {
    "drinking_water": {
        "term": "drinking water bottled water",
        "categories": {"beverages"},
        "unit": "L",
        "rate": DAILY_WATER_L_PER_PERSON,
        "per_day": True,
    },
    "breakfast_bread": {
        "term": "white bread brown bread bakery",
        "categories": {"bakery"},
        "unit": "pack",
        "rate": 1.0,
        "per_day": True,
    },
    "breakfast_eggs": {
        "term": "eggs dairy protein",
        "categories": {"dairy", "protein"},
        "unit": "pieces",
        "rate": 2.0,
        "per_day": True,
    },
    "breakfast_milk": {
        "term": "toned milk dairy milk",
        "categories": {"dairy"},
        "unit": "L",
        "rate": 0.25,
        "per_day": True,
    },
    "breakfast_fruits": {
        "term": "fresh fruits apple banana",
        "categories": {"fruits"},
        "unit": "kg",
        "rate": 0.2,
        "per_day": True,
    },
    "breakfast_tea_coffee": {
        "term": "tea bags coffee beverage",
        "categories": {"beverages"},
        "unit": "pack",
        "rate": 1.0,
        "per_day": True,
    },
    "lunch_ready_to_eat": {
        "term": "ready to eat meal instant food",
        "categories": {"snacks"},
        "unit": "pack",
        "rate": 1.0,
        "per_day": True,
    },
    "lunch_rice": {
        "term": "basmati rice grains rice",
        "categories": {"grains"},
        "unit": "kg",
        "rate": 0.2,
        "per_day": True,
    },
    "lunch_dal": {
        "term": "toor dal moong dal pulses dal",
        "categories": {"pulses"},
        "unit": "kg",
        "rate": 0.1,
        "per_day": True,
    },
    "lunch_vegetables": {
        "term": "fresh vegetables potato tomato onion",
        "categories": {"vegetables"},
        "unit": "kg",
        "rate": 0.3,
        "per_day": True,
    },
    "lunch_cooking_oil": {
        "term": "sunflower oil groundnut oil cooking oil",
        "categories": {"oils"},
        "unit": "L",
        "rate": 0.05,
        "per_day": True,
    },
    "evening_snacks": {
        "term": "biscuits chips snacks namkeen",
        "categories": {"snacks"},
        "unit": "pack",
        "rate": 1.0,
        "per_day": True,
    },
    "evening_tea": {
        "term": "tea bags beverage tea",
        "categories": {"beverages"},
        "unit": "pack",
        "rate": 0.5,
        "per_day": True,
    },
    "dinner_ready_to_eat": {
        "term": "ready to eat meal instant food",
        "categories": {"snacks"},
        "unit": "pack",
        "rate": 1.0,
        "per_day": True,
    },
    "dinner_rice": {
        "term": "basmati rice grains rice",
        "categories": {"grains"},
        "unit": "kg",
        "rate": 0.2,
        "per_day": True,
    },
    "dinner_dal": {
        "term": "toor dal moong dal pulses dal",
        "categories": {"pulses"},
        "unit": "kg",
        "rate": 0.1,
        "per_day": True,
    },
    "dinner_vegetables": {
        "term": "fresh vegetables potato tomato onion",
        "categories": {"vegetables"},
        "unit": "kg",
        "rate": 0.3,
        "per_day": True,
    },
    "dinner_cooking_oil": {
        "term": "sunflower oil groundnut oil cooking oil",
        "categories": {"oils"},
        "unit": "L",
        "rate": 0.05,
        "per_day": True,
    },
    # Personal care / travel essentials (once per trip, scaled by travellers).
    "toiletry_kit": {
        "term": "toiletry kit travel bag organizer",
        "categories": {"travel_accessories", "personal_care"},
        "unit": "kit",
        "rate": 1.0,
        "per_day": False,
    },
    "travel_pouch": {
        "term": "travel pouch organizer bag",
        "categories": {"travel_accessories"},
        "unit": "pack",
        "rate": 1.0,
        "per_day": False,
    },
    "water_bottle": {
        "term": "reusable water bottle steel bottle",
        "categories": {"travel_accessories"},
        "unit": "bottle",
        "rate": 1.0,
        "per_day": False,
    },
    "sunscreen": {
        "term": "sunscreen SPF sun protection",
        "categories": {"sun_care"},
        "unit": "bottle",
        "rate": 1.0,
        "per_day": False,
    },
    "insect_repellent": {
        "term": "insect repellent mosquito",
        "categories": {"insect_protection"},
        "unit": "bottle",
        "rate": 1.0,
        "per_day": False,
    },
    "first_aid_kit": {
        "term": "travel first-aid kit medicine kit",
        "categories": {"travel_accessories"},
        "unit": "kit",
        "rate": 1.0,
        "per_day": False,
    },
    "soap": {
        "term": "soap bath soap personal care",
        "categories": {"personal_care"},
        "unit": "piece",
        "rate": 1.0,
        "per_day": False,
    },
    "toothpaste": {
        "term": "toothpaste oral care",
        "categories": {"personal_care"},
        "unit": "tube",
        "rate": 1.0,
        "per_day": False,
    },
}


# ---------------------------------------------------------------------------
# Pack-size parsing
# ---------------------------------------------------------------------------

_UNIT_TO_BASE: dict[str, float] = {
    "l": 1000.0,
    "ml": 1.0,
    "liter": 1000.0,
    "litre": 1000.0,
    "kg": 1000.0,
    "g": 1.0,
    "kilogram": 1000.0,
    "kilogram": 1000.0,
    "piece": 1.0,
    "pieces": 1.0,
    "pc": 1.0,
    "pack": 1.0,
    "packs": 1.0,
    "box": 1.0,
    "bottle": 1.0,
    "bottles": 1.0,
    "tube": 1.0,
    "kit": 1.0,
    "count": 1.0,
    "s": 1.0,  # for "80s" style counts
}


def _parse_pack_size(pack_size: str) -> Optional[float]:
    """Parse a pack size string into a base-unit quantity.

    Returns the quantity in the pack's base unit (ml for volume, g for mass,
    count otherwise), or None when it cannot be parsed.
    """
    if not pack_size:
        return None
    text = pack_size.strip().lower()
    # Handle "set of 3" -> count 3
    set_match = re.search(r"set\s+of\s+(\d+)", text)
    if set_match:
        return float(set_match.group(1))
    # Handle "<number> <unit>" or "<number><unit>"
    match = re.match(r"([\d.]+)\s*([a-z]+)", text)
    if not match:
        return None
    value = float(match.group(1))
    unit = match.group(2)
    multiplier = _UNIT_TO_BASE.get(unit)
    if multiplier is None:
        return value  # unknown unit -> treat as count
    return value * multiplier


def _convert_to_base(quantity: float, unit: str) -> float:
    """Convert a quantity in the given unit to its base unit."""
    multiplier = _UNIT_TO_BASE.get(unit.lower(), 1.0)
    return quantity * multiplier


# ---------------------------------------------------------------------------
# Meal plan templates (not destination-specific)
# ---------------------------------------------------------------------------

_MEAL_TEMPLATES: dict[str, dict[str, list[str]]] = {
    "grocery_based": {
        "breakfast": ["Bread", "Eggs", "Milk", "Fruits", "Tea / Coffee"],
        "lunch": ["Rice", "Dal", "Vegetables", "Cooking oil"],
        "evening_snack": ["Biscuits", "Tea", "Fruits"],
        "dinner": ["Rice", "Dal", "Vegetables", "Cooking oil"],
    },
    "ready_to_eat": {
        "breakfast": ["Bread", "Biscuits", "Fruits", "Milk", "Tea / Coffee"],
        "lunch": ["Ready-to-eat meals", "Fruits"],
        "evening_snack": ["Snacks", "Tea", "Fruits"],
        "dinner": ["Ready-to-eat meals", "Fruits"],
    },
    "snacks_beverages": {
        "breakfast": ["Biscuits", "Tea / Coffee", "Fruits"],
        "lunch": ["Snacks", "Beverages", "Fruits"],
        "evening_snack": ["Snacks", "Tea", "Fruits"],
        "dinner": ["Snacks", "Beverages", "Fruits"],
    },
    "mixed": {
        "breakfast": ["Bread", "Eggs", "Milk", "Fruits", "Tea / Coffee"],
        "lunch": ["Rice", "Dal", "Vegetables", "Ready-to-eat meals"],
        "evening_snack": ["Biscuits", "Snacks", "Tea", "Fruits"],
        "dinner": ["Rice", "Dal", "Vegetables", "Ready-to-eat meals"],
    },
}


def _meal_template_for(arrangement: str) -> dict[str, list[str]]:
    return _MEAL_TEMPLATES.get(arrangement, _MEAL_TEMPLATES["mixed"])


def _filter_by_context(template: dict[str, list[str]], ctx: AccommodationContext) -> dict[str, list[str]]:
    """Remove items that require cooking/refrigeration when unavailable.

    Operates per meal so the breakfast/lunch/snack/dinner structure is kept.
    """
    filtered: dict[str, list[str]] = {}
    for meal, items in template.items():
        kept: list[str] = []
        for item in items:
            low = item.lower()
            if any(k in low for k in ["rice", "dal", "vegetables", "cooking oil"]) and not ctx.has_kitchen:
                continue  # raw cooking ingredients need a kitchen
            if any(k in low for k in ["milk", "curd", "paneer", "eggs", "fruits", "vegetables"]) and not ctx.has_refrigeration:
                continue  # perishables need refrigeration
            kept.append(item)
        filtered[meal] = kept
    return filtered


# ---------------------------------------------------------------------------
# Requirement selection
# ---------------------------------------------------------------------------

#: Requirement keys that need a kitchen to prepare.
_REQUIRES_KITCHEN = {
    "lunch_rice", "lunch_dal", "lunch_vegetables", "lunch_cooking_oil",
    "dinner_rice", "dinner_dal", "dinner_vegetables", "dinner_cooking_oil",
}

#: Requirement keys that need refrigeration.
_REQUIRES_REFRIGERATION = {
    "breakfast_eggs", "breakfast_milk", "breakfast_fruits",
    "lunch_vegetables", "dinner_vegetables",
}


def _requirements_for_day(ctx: AccommodationContext, arrangement: str, meals_per_day: int) -> list[str]:
    """Requirement keys needed for a single day's meals.

    Respects the number of meals per day and the accommodation context
    (no kitchen excludes raw cooking items; no refrigeration excludes
    perishables).

    Meal order is breakfast, lunch, dinner, evening_snack. Evening snacks
    are optional/supplementary and only included when meals_per_day >= 4.
    """
    meal_order = ["breakfast", "lunch", "dinner", "evening_snack"]
    meal_to_keys = {
        "breakfast": ["breakfast_bread", "breakfast_eggs", "breakfast_milk", "breakfast_fruits", "breakfast_tea_coffee"],
        "lunch": ["lunch_ready_to_eat", "lunch_rice", "lunch_dal", "lunch_vegetables", "lunch_cooking_oil"],
        "dinner": ["dinner_ready_to_eat", "dinner_rice", "dinner_dal", "dinner_vegetables", "dinner_cooking_oil"],
        "evening_snack": ["evening_snacks", "evening_tea"],
    }
    keys: list[str] = []
    included = meal_order[: max(0, min(meals_per_day, len(meal_order)))]
    for meal in included:
        for key in meal_to_keys[meal]:
            if key in _REQUIRES_KITCHEN and not ctx.has_kitchen:
                continue
            if key in _REQUIRES_REFRIGERATION and not ctx.has_refrigeration:
                continue
            keys.append(key)
    return keys


def _trip_level_requirements(ctx: AccommodationContext, travellers: int) -> list[str]:
    """Once-per-trip requirements, scaled by travellers (not days)."""
    keys = [
        "toiletry_kit", "travel_pouch", "water_bottle", "sunscreen",
        "insect_repellent", "first_aid_kit", "soap", "toothpaste",
    ]
    if not ctx.has_kitchen:
        # No cooking -> no cooking-oil/rice/dal per-day needs; rely on ready-to-eat.
        pass
    return keys


# ---------------------------------------------------------------------------
# Product matching + line building
# ---------------------------------------------------------------------------

def _match_line(
    key: str,
    spec: dict,
    required_quantity: float,
    travellers: int,
    search,
) -> Optional[TripLineItem]:
    """Match one requirement to a catalogue product and build a line item.

    The hard category constraint is applied inside the search engine, so
    semantic similarity can never surface an incompatible category.
    """
    term = spec["term"]
    allowed = spec["categories"]
    matches = search.search(term, top_k=8, allowed_categories=allowed)
    if not matches:
        return None
    best = matches[0]
    product = best["product"]
    pack_qty = _parse_pack_size(str(product.get("pack_size", "")))
    # Convert the required quantity to the pack's base unit so the division is
    # unit-consistent (e.g. 22.5 L vs a 2 L pack).
    required_base = _convert_to_base(required_quantity, spec["unit"])
    packs_needed = 1
    if pack_qty and pack_qty > 0:
        packs_needed = max(1, math.ceil(required_base / pack_qty))
    packs_needed = min(packs_needed, MAX_PACKS_PER_LINE)
    price = float(product.get("price", 0) or 0)
    estimated_total = round(price * packs_needed, 2)
    return TripLineItem(
        id=f"trip-{key}-{travellers}",
        name=str(product.get("name", "Unknown product")),
        brand=str(product.get("brand", "Unknown")),
        category=str(product.get("category", "general")),
        pack_size=str(product.get("pack_size", "")),
        required_quantity=f"{required_quantity:g}",
        required_unit=spec["unit"],
        packs_needed=packs_needed,
        unit_price=round(price, 2),
        estimated_total=estimated_total,
        reason=_reason_for(key, spec, required_quantity, travellers),
        availability=str(product.get("availability", "in_stock")),
        source="sample",
        price_basis="illustrative",
        image_url=str(product.get("image", "") or product.get("link", "")),
        tags=list(product.get("tags", []) or []),
    )


def _reason_for(key: str, spec: dict, required_quantity: float, travellers: int) -> str:
    if spec.get("per_day"):
        return (
            f"{required_quantity:g} {spec['unit']} for {travellers} traveller(s) "
            f"across the trip ({spec['rate']} {spec['unit']}/person/day)."
        )
    return f"One {spec['unit']} per traveller for the trip."


# ---------------------------------------------------------------------------
# Water calculation
# ---------------------------------------------------------------------------

def _water_calculation(travellers: int, duration_days: int) -> dict:
    drinking_l = round(travellers * duration_days * DAILY_WATER_L_PER_PERSON, 2)
    return {
        "drinking_water_l": drinking_l,
        "drinking_water_note": (
            f"{DAILY_WATER_L_PER_PERSON} L per person per day for drinking "
            f"(={drinking_l:g} L total for {travellers} traveller(s) over "
            f"{duration_days} day(s))."
        ),
        "accommodation_water_note": (
            "Water for cooking, washing and other non-drinking uses is assumed "
            "to be available at the accommodation or purchased during travel; "
            "it is not included in the grocery basket."
        ),
    }


# ---------------------------------------------------------------------------
# Main planner
# ---------------------------------------------------------------------------

def plan_trip(
    destination: str,
    duration_days: int,
    travellers: int,
    meals_per_day: int,
    budget_inr: Optional[float],
    accommodation: AccommodationContext,
    food_arrangement: str = "mixed",
) -> TripPlanResponse:
    """Build a complete travel grocery plan.

    Args:
        destination: Travel destination (influences notes only, not products).
        duration_days: Number of days.
        travellers: Number of people.
        meals_per_day: Meals to cover each day (1-4).
        budget_inr: Maximum budget in INR (optional).
        accommodation: Accommodation and travel context.
        food_arrangement: grocery_based | ready_to_eat | snacks_beverages | mixed.

    Returns:
        A fully populated TripPlanResponse.
    """
    if duration_days < 1:
        duration_days = 1
    if travellers < 1:
        travellers = 1
    if meals_per_day < 1:
        meals_per_day = 1
    if meals_per_day > 4:
        meals_per_day = 4

    products = load_sample_catalogue()
    search = get_shared_semantic_search(products)

    # --- Water ---
    water = _water_calculation(travellers, duration_days)

    # --- Meal plan (day by day) ---
    meal_plan: List[DayMealPlan] = []
    template = _filter_by_context(_meal_template_for(food_arrangement), accommodation)
    for day in range(1, duration_days + 1):
        notes: list[str] = []
        if accommodation.meals_provided:
            notes.append("Some meals provided by accommodation; grocery quantities reduced accordingly.")
        if not accommodation.has_kitchen:
            notes.append("No kitchen access: raw cooking ingredients excluded; ready-to-eat suggested.")
        if not accommodation.has_refrigeration:
            notes.append("No refrigeration: perishables limited; shelf-stable items preferred.")
        meal_plan.append(
            DayMealPlan(
                day=day,
                breakfast=list(template.get("breakfast", [])),
                lunch=list(template.get("lunch", [])),
                evening_snack=list(template.get("evening_snack", [])),
                dinner=list(template.get("dinner", [])),
                notes=list(notes),
            )
        )

    # --- Requirements -> basket lines ---
    # Water line (drinking, per day).
    water_required = travellers * duration_days * DAILY_WATER_L_PER_PERSON
    # Build day-based meal requirements.
    day_keys = _requirements_for_day(accommodation, food_arrangement, meals_per_day)
    # Apply meals-provided discount to day-based quantities.
    quantity_multiplier = (MEALS_PROVIDED_DISCOUNT if accommodation.meals_provided else 1.0)

    lines: List[TripLineItem] = []
    seen_categories: dict[str, List[TripLineItem]] = {c: [] for c in BASKET_CATEGORY_ORDER}
    seen_product_keys: set[str] = set()
    unavailable: List[str] = []

    def add_line(key: str, quantity: float) -> None:
        spec = REQUIREMENT_SPECS[key]
        line = _match_line(key, spec, quantity, travellers, search)
        if line is None:
            unavailable.append(REQUIREMENT_DISPLAY_NAME.get(key, key))
            return
        # Avoid showing the same catalogue product more than once.
        product_key = line.name.lower()
        if product_key in seen_product_keys:
            return
        seen_product_keys.add(product_key)
        bucket = seen_categories.setdefault(line.category, [])
        bucket.append(line)

    # Drinking water.
    add_line("drinking_water", water_required)
    # Per-day meal requirements (scaled by days and travellers).
    for key in day_keys:
        spec = REQUIREMENT_SPECS[key]
        per_person_total = spec["rate"] * travellers * duration_days * quantity_multiplier
        add_line(key, per_person_total)
    # Once-per-trip requirements (scaled by travellers only).
    for key in _trip_level_requirements(accommodation, travellers):
        spec = REQUIREMENT_SPECS[key]
        add_line(key, spec["rate"] * travellers)

    # Group into basket categories in display order. Multiple product
    # categories (grains, pulses, vegetables, dairy, bakery) merge into the
    # single "Food essentials" bucket; likewise for travel essentials.
    grouped: dict[str, List[TripLineItem]] = {}
    display_order: List[str] = []
    for cat in BASKET_CATEGORY_ORDER:
        items = seen_categories.get(cat, [])
        if not items:
            continue
        display = CATEGORY_DISPLAY_NAME[cat]
        if display not in grouped:
            display_order.append(display)
            grouped[display] = []
        grouped[display].extend(items)

    basket: List[BasketCategory] = []
    for display in display_order:
        items = grouped[display]
        category_total = round(sum(it.estimated_total for it in items), 2)
        basket.append(BasketCategory(category=display, items=items, category_total=category_total))

    estimated_total = round(sum(cat.category_total for cat in basket), 2)

    # --- Budget ---
    budget = _budget_info(estimated_total, budget_inr)

    # --- Notes ---
    notes: list[str] = []
    notes.append(water["drinking_water_note"])
    notes.append(water["accommodation_water_note"])
    if not accommodation.has_kitchen:
        notes.append("No kitchen: raw cooking ingredients (rice, dal, vegetables, oil) were excluded from the basket.")
    if accommodation.meals_provided:
        notes.append("Accommodation provides meals: grocery quantities reduced accordingly.")
    if not accommodation.has_refrigeration:
        notes.append("No refrigeration: perishable items limited in the basket.")
    if budget.budget_note:
        notes.append(budget.budget_note)

    # --- Summary ---
    summary = TripSummary(
        destination=destination,
        duration_days=duration_days,
        travellers=travellers,
        meals_per_day=meals_per_day,
        total_meals=meals_per_day * duration_days,
        accommodation_type=accommodation.accommodation_type,
        has_kitchen=accommodation.has_kitchen,
        has_refrigeration=accommodation.has_refrigeration,
        meals_provided=accommodation.meals_provided,
        transport_mode=accommodation.transport_mode,
        food_arrangement=food_arrangement,
    )

    return TripPlanResponse(
        request_id=f"trip_{uuid.uuid4().hex[:12]}",
        summary=summary,
        meal_plan=meal_plan,
        water=water,
        basket=basket,
        estimated_total=estimated_total,
        budget=budget,
        unavailable_items=unavailable,
        low_confidence_items=[],
        notes=notes,
    )


def _budget_info(estimated_total: float, max_budget: Optional[float]) -> BudgetInfo:
    remaining = None
    note: Optional[str] = None
    if max_budget is not None:
        remaining = round(max_budget - estimated_total, 2)
        if estimated_total > max_budget:
            note = (
                f"Estimated grocery spend ₹{estimated_total:g} exceeds the maximum "
                f"budget ₹{max_budget:g}; reduce quantities or remove items."
            )
        elif remaining > max_budget * 0.5:
            note = (
                f"Estimated grocery spend ₹{estimated_total:g} is well below the "
                f"maximum budget ₹{max_budget:g}; the budget is a ceiling, not a "
                f"target. Remaining budget: ₹{remaining:g}."
            )
        else:
            note = f"Within budget. Remaining budget: ₹{remaining:g}."
    return BudgetInfo(
        max_budget=max_budget,
        estimated_grocery_spend=round(estimated_total, 2),
        remaining_budget=remaining,
        budget_note=note,
    )
