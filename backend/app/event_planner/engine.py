"""Event & Celebration Planner engine.

Turns an event description (occasion, guest count, duration, event type, food
preferences, dietary requirements, menu choices, snacks, beverages, budget,
indoor/outdoor setting, existing supplies) into:

- a list of calculated requirements,
- an intelligent quantity calculation for each item,
- a category-organised, priced basket matched against the sample catalogue,
- retailer comparison across available live providers,
- budget handling (maximum budget, not a spend target).

Nothing is hardcoded to any specific occasion. Occasion name is used for
display only; quantities derive from guest count, duration, and event context.
"""

from __future__ import annotations

import math
import uuid
from typing import List, Optional, Set, Dict, Any

from app.product_intelligence.sample_catalogue import load_sample_catalogue
from app.product_intelligence.semantic_search import get_shared_semantic_search
from app.integrations import quickcommerce

from .schemas import (
    EventPlanRequest,
    EventPlanResponse,
    EventRequirement,
    EventLineItem,
    EventBasketCategory,
    EventBudgetInfo,
    RetailerProduct,
    RequirementRetailerMatch,
)

# ---------------------------------------------------------------------------
# Configuration constants
# ---------------------------------------------------------------------------

#: Soft drinks per guest per hour (litres). A 3-hour party for 30 guests needs
#: 30 * 3 * 0.25 = 22.5 L of soft drinks.
SOFT_DRINKS_L_PER_GUEST_PER_HOUR = 0.25

#: Drinking water per guest per hour (litres).
WATER_L_PER_GUEST_PER_HOUR = 0.20

#: Juice per guest (litres), when beverages are included.
JUICE_L_PER_GUEST = 0.20

#: Snacks per guest (kg), when snacks are included.
SNACKS_KG_PER_GUEST = 0.20

#: Main course per guest (kg), for dinner-style events.
MAIN_COURSE_KG_PER_GUEST = 0.30

#: Dessert/cake per guest (kg), when dessert is included.
DESSERT_KG_PER_GUEST = 0.10

#: Appetizers per guest (kg).
APPETIZERS_KG_PER_GUEST = 0.15

#: Plates per guest per meal + 10% extra buffer.
PLATES_PER_GUEST_PER_MEAL = 1.1

#: Cups per guest per 2 hours + 10% extra buffer.
CUPS_PER_GUEST_PER_2H = 1.1

#: Napkins per guest per meal + 10% extra buffer.
NAPKINS_PER_GUEST_PER_MEAL = 2.2

#: Cutlery sets per guest (1 set per guest).
CUTLERY_SETS_PER_GUEST = 1.0

#: Ice kg per 10 guests per 2 hours (more relevant for outdoor events).
ICE_KG_PER_10_GUESTS_PER_2H = 1.0

#: Upper bound on packs suggested for a single line.
MAX_PACKS_PER_LINE = 100

#: Minimum packs per line.
MIN_PACKS_PER_LINE = 1

#: Categories presented in the basket, in display order.
BASKET_CATEGORY_ORDER = [
    "beverages",
    "snacks",
    "bakery",
    "dairy",
    "sweets",
    "fruits",
    "vegetables",
    "grains",
    "pulses",
    "protein",
    "meat",
    "oils",
    "condiments",
    "essentials",
    "hygiene",
    "personal_care",
    "household",
]

#: Display name for each basket category key.
CATEGORY_DISPLAY_NAME: dict[str, str] = {
    "beverages": "Beverages",
    "snacks": "Snacks & Finger Foods",
    "bakery": "Bakery & Cake",
    "dairy": "Dairy",
    "sweets": "Sweets & Desserts",
    "fruits": "Fresh Fruits",
    "vegetables": "Vegetables",
    "grains": "Grains & Staples",
    "pulses": "Pulses & Dals",
    "protein": "Protein",
    "meat": "Meat & Seafood",
    "oils": "Cooking Oils",
    "condiments": "Condiments & Sauces",
    "essentials": "Event Essentials",
    "hygiene": "Hygiene",
    "personal_care": "Personal Care",
    "household": "Household",
}

#: Friendly display name for each requirement key.
REQUIREMENT_DISPLAY_NAME: dict[str, str] = {
    "soft_drinks": "Soft drinks",
    "drinking_water": "Drinking water",
    "juice": "Fresh juice",
    "snacks": "Snacks & finger foods",
    "main_course": "Main course",
    "dessert": "Cake / Dessert",
    "appetizers": "Appetizers / Starters",
    "plates": "Disposable plates",
    "cups": "Disposable cups",
    "napkins": "Napkins",
    "cutlery": "Disposable cutlery",
    "ice": "Ice cubes",
    "decorations": "Decorations",
}

#: Requirement specifications for event planning.
#: Each spec defines: search term, allowed categories, unit, rate formula key,
#: and whether the quantity is per-guest.
REQUIREMENT_SPECS: dict[str, dict] = {
    "soft_drinks": {
        "term": "soft drinks cold drink soda cola sprite",
        "categories": {"beverages"},
        "basket_category": "beverages",
        "unit": "L",
        "per_guest": True,
        "duration_based": True,
    },
    "drinking_water": {
        "term": "drinking water bottled water mineral water",
        "categories": {"beverages"},
        "basket_category": "beverages",
        "unit": "L",
        "per_guest": True,
        "duration_based": True,
    },
    "juice": {
        "term": "fruit juice tetra pack juice beverage",
        "categories": {"beverages"},
        "basket_category": "beverages",
        "unit": "L",
        "per_guest": True,
        "duration_based": False,
    },
    "snacks": {
        "term": "chips biscuits namkeen snacks finger food",
        "categories": {"snacks"},
        "basket_category": "snacks",
        "unit": "kg",
        "per_guest": True,
        "duration_based": False,
    },
    "main_course": {
        "term": "rice biryani pulao main course meal",
        "categories": {"grains", "protein", "meat", "vegetables"},
        "basket_category": "grains",
        "unit": "kg",
        "per_guest": True,
        "duration_based": False,
    },
    "dessert": {
        "term": "cake pastry dessert sweet",
        "categories": {"bakery", "sweets"},
        "basket_category": "sweets",
        "unit": "kg",
        "per_guest": True,
        "duration_based": False,
    },
    "appetizers": {
        "term": "paneer tikka samosa appetizer starter snack",
        "categories": {"snacks", "bakery", "protein", "dairy"},
        "basket_category": "snacks",
        "unit": "kg",
        "per_guest": True,
        "duration_based": False,
    },
    "plates": {
        "term": "disposable plates paper plates party plates",
        "categories": {"essentials", "household", "hygiene"},
        "basket_category": "essentials",
        "unit": "pieces",
        "per_guest": True,
        "duration_based": False,
    },
    "cups": {
        "term": "disposable cups paper cups plastic cups party cups",
        "categories": {"essentials", "household", "hygiene"},
        "basket_category": "essentials",
        "unit": "pieces",
        "per_guest": True,
        "duration_based": True,
    },
    "napkins": {
        "term": "paper napkins party napkins tissue napkins",
        "categories": {"essentials", "household", "hygiene"},
        "basket_category": "essentials",
        "unit": "pieces",
        "per_guest": True,
        "duration_based": False,
    },
    "cutlery": {
        "term": "disposable cutlery plastic spoons forks knives",
        "categories": {"essentials", "household", "hygiene"},
        "basket_category": "essentials",
        "unit": "sets",
        "per_guest": True,
        "duration_based": False,
    },
    "ice": {
        "term": "ice cubes ice pack party ice",
        "categories": {"essentials"},
        "basket_category": "essentials",
        "unit": "kg",
        "per_guest": False,
        "duration_based": True,
    },
    "decorations": {
        "term": "party decoration balloons birthday decoration",
        "categories": {"essentials", "household"},
        "basket_category": "essentials",
        "unit": "pack",
        "per_guest": False,
        "duration_based": False,
    },
}

#: Event types that need a main course.
_MAIN_COURSE_EVENTS = {"dinner", "party", "barbecue", "wedding", "anniversary"}

#: Event types that need appetizers.
_APPETIZER_EVENTS = {"cocktail", "party", "dinner", "wedding", "anniversary"}

#: Event types that need decorations.
_DECORATION_EVENTS = {"birthday", "party", "anniversary", "baby_shower", "house_warming"}

#: Event types that need ice (more critical for outdoor).
_ICE_EVENTS = {"party", "barbecue", "picnic", "cocktail", "wedding"}


# ---------------------------------------------------------------------------
# Pack-size parsing (reused from travel planner logic)
# ---------------------------------------------------------------------------

_UNIT_TO_BASE: dict[str, float] = {
    "l": 1000.0,
    "ml": 1.0,
    "liter": 1000.0,
    "litre": 1000.0,
    "kg": 1000.0,
    "g": 1.0,
    "kilogram": 1000.0,
    "kilograms": 1000.0,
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
    "set": 1.0,
    "sets": 1.0,
}


def _parse_pack_size(pack_size: str) -> Optional[float]:
    """Parse a pack size string into a base-unit quantity."""
    if not pack_size:
        return None
    text = pack_size.strip().lower()
    set_match = __import__("re").search(r"set\s+of\s+(\d+)", text)
    if set_match:
        return float(set_match.group(1))
    match = __import__("re").match(r"([\d.]+)\s*([a-z]+)", text)
    if not match:
        return None
    value = float(match.group(1))
    unit = match.group(2)
    multiplier = _UNIT_TO_BASE.get(unit)
    if multiplier is None:
        return value
    return value * multiplier


def _convert_to_base(quantity: float, unit: str) -> float:
    """Convert a quantity in the given unit to its base unit."""
    multiplier = _UNIT_TO_BASE.get(unit.lower(), 1.0)
    return quantity * multiplier


# ---------------------------------------------------------------------------
# Requirement generation
# ---------------------------------------------------------------------------

def _event_type_needs_main_course(event_type: str) -> bool:
    return event_type.lower() in _MAIN_COURSE_EVENTS


def _event_type_needs_appetizers(event_type: str) -> bool:
    return event_type.lower() in _APPETIZER_EVENTS


def _event_type_needs_decorations(event_type: str) -> bool:
    return event_type.lower() in _DECORATION_EVENTS


def _event_type_needs_ice(event_type: str, indoor_outdoor: str) -> bool:
    if event_type.lower() not in _ICE_EVENTS:
        return False
    return indoor_outdoor.lower() in ("outdoor", "mixed")


def _filter_existing_supplies(
    keys: List[str], existing_supplies: List[str]
) -> List[str]:
    """Remove requirements that the host already has supplies for."""
    supply_map = {
        "plates": {"plates", "plate", "dinnerware", "disposable plates", "paper plates"},
        "cups": {"cups", "cup", "dinnerware", "disposable cups", "paper cups", "glasses"},
        "napkins": {"napkins", "napkin", "dinnerware", "paper napkins", "tissues", "tissue"},
        "cutlery": {
            "cutlery",
            "dinnerware",
            "disposable cutlery",
            "spoons",
            "forks",
            "spoon",
            "fork",
        },
        "decorations": {"decorations", "decoration", "decor", "balloons", "party decoration"},
        "ice": {"ice", "ice cubes", "ice pack"},
        "soft_drinks": {"soft drinks", "soft drink", "drinks", "soda", "cola"},
        "drinking_water": {"drinking water", "water", "bottled water"},
        "juice": {"juice", "fruit juice"},
        "snacks": {"snacks", "snack", "chips", "finger food"},
        "dessert": {"dessert", "desserts", "cake"},
        "main_course": {"main course", "main dish"},
        "appetizers": {"appetizers", "appetiser", "starters", "starter"},
    }

    def _norm(value: object) -> str:
        return " ".join(
            str(value or "").lower().replace("_", " ").replace("-", " ").split()
        )

    existing_lower = {_norm(s) for s in existing_supplies if _norm(s)}
    filtered: List[str] = []
    for key in keys:
        aliases = {_norm(a) for a in supply_map.get(key, {key})}
        if any(alias in existing_lower for alias in aliases):
            continue
        filtered.append(key)
    return filtered


def _include_flags(req: EventPlanRequest) -> Dict[str, bool]:
    """Resolve selected shopping categories, falling back to include_* flags."""
    selected = set(req.selected_categories or [])
    if selected:
        return {
            "snacks": "snacks" in selected,
            "beverages": "beverages" in selected,
            "dessert": "dessert" in selected,
            "dinnerware": "dinnerware" in selected,
        }
    return {
        "snacks": bool(req.include_snacks),
        "beverages": bool(req.include_beverages),
        "dessert": bool(req.include_dessert),
        "dinnerware": bool(req.include_dinnerware),
    }


# ---------------------------------------------------------------------------
# Food preference, dietary and menu handling
# ---------------------------------------------------------------------------

_MEAT_EGG_KEYWORDS = {
    "meat",
    "chicken",
    "mutton",
    "beef",
    "pork",
    "lamb",
    "goat",
    "fish",
    "seafood",
    "prawn",
    "prawns",
    "shrimp",
    "keema",
    "egg",
    "eggs",
    "omelette",
    "omelet",
}

_DAIRY_KEYWORDS = {
    "milk",
    "dairy",
    "paneer",
    "butter",
    "cream",
    "cheese",
    "curd",
    "yogurt",
    "yoghurt",
    "ghee",
    "lassi",
    "buttermilk",
    "chocolate",
}

_NUT_KEYWORDS = {
    "nut",
    "nuts",
    "cashew",
    "cashews",
    "almond",
    "almonds",
    "peanut",
    "peanuts",
    "walnut",
    "walnuts",
    "pistachio",
    "pistachios",
}

_GLUTEN_KEYWORDS = {
    "wheat",
    "atta",
    "bread",
    "biscuit",
    "biscuits",
    "maida",
    "suji",
    "rava",
    "pasta",
    "noodle",
    "noodles",
    "barley",
    "gluten",
}

_JAIN_KEYWORDS = {
    "potato",
    "potatoes",
    "carrot",
    "carrots",
    "onion",
    "onions",
    "garlic",
    "ginger",
    "radish",
    "beetroot",
    "honey",
}


def _product_tokens(product: Dict[str, Any]) -> set[str]:
    import re

    name = str(product.get("name", "") or "")
    brand = str(product.get("brand", "") or "")
    category = str(product.get("category", "") or "")
    tags = product.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    text = " ".join([name, brand, category] + [str(tag) for tag in tags]).lower()
    return set(re.findall(r"[a-z]+", text))


def _product_allowed(product: Dict[str, Any], req: EventPlanRequest) -> bool:
    """Check food preference and dietary restrictions for a product."""
    category = str(product.get("category", "") or "").lower()
    tokens = _product_tokens(product)
    pref = (req.food_preferences or "mixed").lower()

    if pref == "vegetarian":
        if category == "meat" or (tokens & _MEAT_EGG_KEYWORDS):
            return False
    elif pref == "vegan":
        if category in {"meat", "dairy"} or (tokens & (_MEAT_EGG_KEYWORDS | _DAIRY_KEYWORDS)):
            return False
        if "honey" in tokens:
            return False

    for raw_requirement in req.dietary_requirements or []:
        requirement = str(raw_requirement or "").lower().strip()
        if requirement in {"no_nuts", "nut_free", "nuts_free", "nut_allergy"}:
            if category == "nuts" or (tokens & _NUT_KEYWORDS):
                return False
        elif requirement in {"gluten_free", "no_gluten"}:
            if tokens & _GLUTEN_KEYWORDS:
                return False
        elif requirement in {"dairy_free", "lactose_free", "no_dairy"}:
            if category == "dairy" or (tokens & _DAIRY_KEYWORDS):
                return False
        elif requirement in {"egg_free", "no_eggs"}:
            if "egg" in tokens or "eggs" in tokens:
                return False
        elif requirement in {"vegetarian"}:
            if category == "meat" or (tokens & _MEAT_EGG_KEYWORDS):
                return False
        elif requirement in {"vegan"}:
            if category in {"meat", "dairy"} or (
                tokens & (_MEAT_EGG_KEYWORDS | _DAIRY_KEYWORDS)
            ):
                return False
        elif requirement in {"jain"}:
            if category == "meat" or (tokens & (_MEAT_EGG_KEYWORDS | _JAIN_KEYWORDS)):
                return False
    return True


def _query_for_requirement(requirement_key: str, req: EventPlanRequest) -> str:
    """Build the catalogue search query for a requirement, including menu choices."""
    term = REQUIREMENT_SPECS[requirement_key]["term"]
    choices = [str(choice).replace("_", " ") for choice in (req.menu_choices or []) if choice]
    if choices and requirement_key in {"main_course", "appetizers", "dessert"}:
        if requirement_key == "dessert":
            dessert_choices = [
                choice
                for choice in choices
                if any(k in choice.lower() for k in ("cake", "dessert", "sweet", "halwa", "kheer", "pastry"))
            ]
            choices = dessert_choices
        if choices:
            term = f"{term} {' '.join(choices)}"
    return term


def _generate_requirements(req: EventPlanRequest) -> List[EventRequirement]:
    """Generate the list of requirements for the event."""
    specs: List[tuple[str, dict, float, str]] = []  # (key, spec, quantity, reason)

    num_guests = req.num_guests
    duration_hours = req.duration_hours
    event_type = req.event_type.lower()
    indoor_outdoor = req.indoor_outdoor.lower()
    includes = _include_flags(req)

    # --- Beverages ---
    if includes["beverages"]:
        # Soft drinks: per guest per hour
        soft_qty = num_guests * SOFT_DRINKS_L_PER_GUEST_PER_HOUR * duration_hours
        specs.append((
            "soft_drinks",
            REQUIREMENT_SPECS["soft_drinks"],
            round(soft_qty, 2),
            f"{SOFT_DRINKS_L_PER_GUEST_PER_HOUR} L per guest per hour "
            f"for {num_guests} guest(s) over {duration_hours:g} hour(s)",
        ))
        # Drinking water
        water_qty = num_guests * WATER_L_PER_GUEST_PER_HOUR * duration_hours
        specs.append((
            "drinking_water",
            REQUIREMENT_SPECS["drinking_water"],
            round(water_qty, 2),
            f"{WATER_L_PER_GUEST_PER_HOUR} L per guest per hour "
            f"for {num_guests} guest(s) over {duration_hours:g} hour(s)",
        ))
        # Juice (one serving per guest)
        juice_qty = num_guests * JUICE_L_PER_GUEST
        specs.append((
            "juice",
            REQUIREMENT_SPECS["juice"],
            round(juice_qty, 2),
            f"{JUICE_L_PER_GUEST} L per guest for {num_guests} guest(s)",
        ))

    # --- Food ---
    if includes["snacks"]:
        snacks_qty = num_guests * SNACKS_KG_PER_GUEST
        specs.append((
            "snacks",
            REQUIREMENT_SPECS["snacks"],
            round(snacks_qty, 2),
            f"{SNACKS_KG_PER_GUEST} kg per guest for {num_guests} guest(s)",
        ))

    if _event_type_needs_main_course(event_type):
        main_qty = num_guests * MAIN_COURSE_KG_PER_GUEST
        specs.append((
            "main_course",
            REQUIREMENT_SPECS["main_course"],
            round(main_qty, 2),
            f"{MAIN_COURSE_KG_PER_GUEST} kg per guest for {num_guests} guest(s)",
        ))

    if _event_type_needs_appetizers(event_type):
        app_qty = num_guests * APPETIZERS_KG_PER_GUEST
        specs.append((
            "appetizers",
            REQUIREMENT_SPECS["appetizers"],
            round(app_qty, 2),
            f"{APPETIZERS_KG_PER_GUEST} kg per guest for {num_guests} guest(s)",
        ))

    if includes["dessert"]:
        dessert_qty = num_guests * DESSERT_KG_PER_GUEST
        specs.append((
            "dessert",
            REQUIREMENT_SPECS["dessert"],
            round(dessert_qty, 2),
            f"{DESSERT_KG_PER_GUEST} kg per guest for {num_guests} guest(s)",
        ))

    # --- Dinnerware ---
    if includes["dinnerware"]:
        # Plates: 1 per guest per meal + 10%
        # Estimate meals based on event duration: 1 meal per 3 hours
        meals = max(1, math.ceil(duration_hours / 3))
        plates_qty = num_guests * PLATES_PER_GUEST_PER_MEAL * meals
        specs.append((
            "plates",
            REQUIREMENT_SPECS["plates"],
            round(plates_qty, 0),
            f"{PLATES_PER_GUEST_PER_MEAL} per guest per meal "
            f"({meals} meal(s) estimated) for {num_guests} guest(s)",
        ))

        # Cups: 1 per guest per 2 hours + 10%
        cups_slots = max(1, math.ceil(duration_hours / 2))
        cups_qty = num_guests * CUPS_PER_GUEST_PER_2H * cups_slots
        specs.append((
            "cups",
            REQUIREMENT_SPECS["cups"],
            round(cups_qty, 0),
            f"{CUPS_PER_GUEST_PER_2H} per guest per 2-hour slot "
            f"({cups_slots} slot(s)) for {num_guests} guest(s)",
        ))

        # Napkins: 2 per guest per meal + 10%
        napkins_qty = num_guests * NAPKINS_PER_GUEST_PER_MEAL * meals
        specs.append((
            "napkins",
            REQUIREMENT_SPECS["napkins"],
            round(napkins_qty, 0),
            f"{NAPKINS_PER_GUEST_PER_MEAL} per guest per meal "
            f"({meals} meal(s) estimated) for {num_guests} guest(s)",
        ))

        # Cutlery: 1 set per guest
        cutlery_qty = num_guests * CUTLERY_SETS_PER_GUEST
        specs.append((
            "cutlery",
            REQUIREMENT_SPECS["cutlery"],
            round(cutlery_qty, 0),
            f"{CUTLERY_SETS_PER_GUEST} set per guest for {num_guests} guest(s)",
        ))

    # --- Ice ---
    if _event_type_needs_ice(event_type, indoor_outdoor):
        ice_slots = max(1, math.ceil(duration_hours / 2))
        ice_qty = (num_guests / 10) * ICE_KG_PER_10_GUESTS_PER_2H * ice_slots
        specs.append((
            "ice",
            REQUIREMENT_SPECS["ice"],
            round(ice_qty, 1),
            f"{ICE_KG_PER_10_GUESTS_PER_2H} kg per 10 guests per 2-hour slot "
            f"({ice_slots} slot(s)) for {num_guests} guest(s)",
        ))

    # --- Decorations ---
    if _event_type_needs_decorations(event_type):
        specs.append((
            "decorations",
            REQUIREMENT_SPECS["decorations"],
            1.0,
            "One decoration pack for the event",
        ))

    # Filter out requirements covered by existing supplies
    keys = [s[0] for s in specs]
    filtered_keys = _filter_existing_supplies(keys, req.existing_supplies)
    filtered_set = set(filtered_keys)

    requirements: List[EventRequirement] = []
    for key, spec, quantity, reason in specs:
        if key not in filtered_set:
            continue
        requirements.append(
            EventRequirement(
                key=key,
                name=REQUIREMENT_DISPLAY_NAME.get(key, key),
                quantity=quantity,
                unit=spec["unit"],
                category=spec.get("basket_category", "essentials"),
                reason=reason,
                per_guest=spec["per_guest"],
            )
        )

    return requirements


# ---------------------------------------------------------------------------
# Product matching + line building
# ---------------------------------------------------------------------------

PLATFORM_DISPLAY_NAMES: dict[str, str] = {
    "blinkit": "Blinkit",
    "zepto": "Zepto",
    "instamart": "Swiggy Instamart",
}


def _normalise_platform(value: object, default: str = "") -> str:
    text = str(value or "").strip().lower()
    if "blinkit" in text:
        return "blinkit"
    if "zepto" in text:
        return "zepto"
    if "instamart" in text or "swiggy" in text:
        return "instamart"
    return default or text


def _primary_live_product(products: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Pick the cheapest in-stock live product (or cheapest overall)."""
    if not products:
        return None
    available = [
        p for p in products if str(p.get("availability", "in_stock")).lower() != "out_of_stock"
    ]
    pool = available or products
    return sorted(pool, key=lambda p: float(p.get("price", 0) or 0))[0]


def _match_line(
    requirement: EventRequirement,
    search,
    req: EventPlanRequest,
) -> Optional[EventLineItem]:
    """Match one requirement to an eligible catalogue product and build a line item."""
    spec = REQUIREMENT_SPECS[requirement.key]
    term = _query_for_requirement(requirement.key, req)
    allowed = spec["categories"]

    matches = search.search(term, top_k=50, allowed_categories=allowed)
    if not matches:
        return None

    eligible = [
        match
        for match in matches
        if _product_allowed(match["product"], req)
    ]
    if not eligible:
        return None

    # For non-vegetarian requests, prefer a non-vegetarian main/appetizer when available.
    if req.food_preferences == "non_vegetarian" and requirement.key in {
        "main_course",
        "appetizers",
    }:
        preferred = [
            match
            for match in eligible
            if str(match["product"].get("category", "")).lower() in {"meat", "protein"}
        ]
        if preferred:
            eligible = preferred + [m for m in eligible if m not in preferred]

    best = eligible[0]
    product = best["product"]

    pack_qty = _parse_pack_size(str(product.get("pack_size", "")))
    required_base = _convert_to_base(requirement.quantity, spec["unit"])
    packs_needed = MIN_PACKS_PER_LINE
    if pack_qty and pack_qty > 0:
        packs_needed = max(MIN_PACKS_PER_LINE, math.ceil(required_base / pack_qty))
    packs_needed = min(packs_needed, MAX_PACKS_PER_LINE)

    price = float(product.get("price", 0) or 0)
    estimated_total = round(price * packs_needed, 2)

    return EventLineItem(
        id=f"event-{requirement.key}-{uuid.uuid4().hex[:8]}",
        requirement_key=requirement.key,
        name=str(product.get("name", "Unknown product")),
        brand=str(product.get("brand", "Unknown")),
        category=str(product.get("category", "general")),
        pack_size=str(product.get("pack_size", "")),
        required_quantity=f"{requirement.quantity:g}",
        required_unit=spec["unit"],
        packs_needed=packs_needed,
        unit_price=round(price, 2),
        estimated_total=estimated_total,
        reason=requirement.reason,
        availability=str(product.get("availability", "in_stock")),
        source="sample",
        price_basis="illustrative",
        image_url=str(product.get("image", "") or product.get("link", "")),
        platform="sample_catalogue",
        retailer="Sample Catalogue",
        tags=list(product.get("tags", []) or []),
        deeplink=str(product.get("link", "")),
    )


def _build_live_line(
    requirement: EventRequirement,
    product: Dict[str, Any],
) -> EventLineItem:
    """Build a basket line from a live retailer product."""
    spec = REQUIREMENT_SPECS[requirement.key]
    pack_qty = _parse_pack_size(str(product.get("pack_size", "")))
    required_base = _convert_to_base(requirement.quantity, spec["unit"])
    packs_needed = MIN_PACKS_PER_LINE
    if pack_qty and pack_qty > 0:
        packs_needed = max(MIN_PACKS_PER_LINE, math.ceil(required_base / pack_qty))
    packs_needed = min(packs_needed, MAX_PACKS_PER_LINE)

    price = float(product.get("price", 0) or 0)
    estimated_total = round(price * packs_needed, 2)
    platform = str(product.get("platform", "retailer") or "retailer")
    retailer = str(
        product.get("retailer")
        or PLATFORM_DISPLAY_NAMES.get(platform, platform.title())
    )

    return EventLineItem(
        id=f"event-live-{requirement.key}-{uuid.uuid4().hex[:8]}",
        requirement_key=requirement.key,
        name=str(product.get("name", "Unknown product")),
        brand=str(product.get("brand", "Unknown")),
        category=spec.get("basket_category", "essentials"),
        pack_size=str(product.get("pack_size", "")),
        required_quantity=f"{requirement.quantity:g}",
        required_unit=spec["unit"],
        packs_needed=packs_needed,
        unit_price=round(price, 2),
        estimated_total=estimated_total,
        reason=requirement.reason,
        availability=str(product.get("availability", "in_stock")),
        source="live",
        price_basis="live_estimate",
        image_url=str(product.get("image_url", "")),
        platform=platform,
        retailer=retailer,
        tags=list(product.get("tags", []) or []),
        deeplink=str(product.get("deeplink", "")),
    )


def _normalise_live_products(
    response: Dict[str, Any],
    req: EventPlanRequest,
) -> List[Dict[str, Any]]:
    """Extract, normalise and filter live products from a QuickCommerceAPI response."""
    products: List[Dict[str, Any]] = []
    response_platforms = response.get("platforms")
    if isinstance(response_platforms, dict) and response_platforms:
        entries: List[tuple[str, Any]] = []
        for platform_key, platform_result in response_platforms.items():
            if not isinstance(platform_result, dict):
                continue
            platform = _normalise_platform(platform_key, default="")
            for item in platform_result.get("results", []) or []:
                entries.append((platform, item))
    else:
        entries = []
        for item in response.get("results", []) or []:
            platform = _normalise_platform(
                item.get("platform") if isinstance(item, dict) else "", default=""
            )
            entries.append((platform, item))

    for platform_hint, item in entries:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "") or "").strip()
        if not name:
            continue
        platform = _normalise_platform(
            item.get("platform") if item.get("platform") is not None else platform_hint,
            default=platform_hint or "retailer",
        )
        retailer_name = item.get("platform_name")
        if not isinstance(retailer_name, str) or not retailer_name.strip():
            retailer_name = PLATFORM_DISPLAY_NAMES.get(platform, platform.title())
        try:
            price = float(item.get("price", 0) or 0)
        except (TypeError, ValueError):
            price = 0.0
        images = item.get("images")
        image_url = item.get("image") or item.get("image_url") or ""
        if not image_url and isinstance(images, list) and images:
            first_image = images[0]
            image_url = (
                first_image.get("url", "")
                if isinstance(first_image, dict)
                else str(first_image)
            )
        deeplink = (
            item.get("deeplink")
            or item.get("link")
            or item.get("product_link")
            or ""
        )
        tags = item.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        normalised = {
            "platform": platform,
            "retailer": retailer_name,
            "name": name,
            "brand": str(item.get("brand") or "Unknown"),
            "pack_size": str(
                item.get("pack_size") or item.get("quantity") or item.get("size") or ""
            ),
            "price": price,
            "availability": str(item.get("availability") or "in_stock"),
            "image_url": str(image_url),
            "deeplink": str(deeplink),
            "tags": list(tags),
            "category": str(item.get("category", "") or ""),
        }
        if _product_allowed(normalised, req):
            products.append(normalised)

    # Deduplicate same product from same platform, cheapest first.
    deduped: Dict[tuple[str, str], Dict[str, Any]] = {}
    for product in products:
        key = (product["platform"], product["name"].lower())
        existing = deduped.get(key)
        if existing is None or product["price"] < existing["price"]:
            deduped[key] = product
    return sorted(deduped.values(), key=lambda p: (p["price"], p["platform"], p["name"]))


def _search_live_catalogues(
    requirements: List[EventRequirement],
    platforms: List[str],
    req: EventPlanRequest,
) -> tuple[Dict[str, List[Dict[str, Any]]], List[str], bool]:
    """Search live retailer catalogues per requirement, tolerating all failures."""
    live_by_requirement: Dict[str, List[Dict[str, Any]]] = {}
    errors: List[str] = []
    auth_failure = False

    def _norm_error(message: str) -> str:
        lower = message.lower()
        if "api_key is missing" in lower or "api key is missing" in lower:
            return "QUICKCOMMERCE_API_KEY is not configured"
        return message

    for requirement in requirements:
        query = _query_for_requirement(requirement.key, req)
        try:
            response = quickcommerce.search_products(query, platforms or None)
        except Exception as exc:  # retailer API failure must never fail the plan
            errors.append(_norm_error(str(exc) or type(exc).__name__))
            continue
        if not isinstance(response, dict):
            errors.append("unexpected live retailer response")
            continue
        status = str(response.get("status", "")).lower()
        if status != "success":
            raw_error = str(response.get("error") or "live retailer search failed")
            error = _norm_error(raw_error)
            if error not in errors:
                errors.append(error)
            error_kind = str(response.get("error_kind", "")).lower()
            if (
                error_kind == "auth"
                or "api_key" in raw_error.lower()
                or "api key" in raw_error.lower()
                or "401" in raw_error
                or "invalid" in raw_error.lower()
                or "expired" in raw_error.lower()
            ):
                auth_failure = True
                if not live_by_requirement:
                    break
            continue
        products = _normalise_live_products(response, req)
        if products:
            live_by_requirement[requirement.key] = products

    return live_by_requirement, errors, auth_failure


def _build_retailer_comparison(
    requirements: List[EventRequirement],
    live_by_requirement: Dict[str, List[Dict[str, Any]]],
) -> List[RequirementRetailerMatch]:
    """Build retailer comparison data from live search results."""
    comparisons: List[RequirementRetailerMatch] = []
    for req in requirements:
        products = live_by_requirement.get(req.key) or []
        if not products:
            continue
        spec = REQUIREMENT_SPECS[req.key]
        match = RequirementRetailerMatch(
            requirement_key=req.key,
            requirement_name=req.name,
            required_quantity=f"{req.quantity:g}",
            required_unit=spec["unit"],
        )
        all_products: List[RetailerProduct] = []
        for product in products:
            all_products.append(
                RetailerProduct(
                    platform=product["platform"],
                    retailer=product["retailer"],
                    name=product["name"],
                    brand=product["brand"],
                    pack_size=product["pack_size"],
                    price=float(product["price"]),
                    availability=product["availability"],
                    image_url=product["image_url"],
                    deeplink=product["deeplink"],
                    source="live",
                )
            )
        all_products.sort(
            key=lambda p: (p.availability.lower() == "out_of_stock", p.price)
        )
        match.products_by_retailer = all_products
        if all_products:
            match.best_price_retailer = all_products[0].retailer
            match.best_price = all_products[0].price
        comparisons.append(match)
    return comparisons


# ---------------------------------------------------------------------------
# Budget
# ---------------------------------------------------------------------------

def _budget_info(estimated_total: float, max_budget: Optional[float]) -> EventBudgetInfo:
    remaining = None
    note: Optional[str] = None
    if max_budget is not None:
        remaining = round(max_budget - estimated_total, 2)
        if estimated_total > max_budget:
            note = (
                f"Estimated spend Rs{estimated_total:g} exceeds the maximum "
                f"budget Rs{max_budget:g}; reduce quantities or remove items."
            )
        elif remaining > max_budget * 0.5:
            note = (
                f"Estimated spend Rs{estimated_total:g} is well below the "
                f"maximum budget Rs{max_budget:g}; the budget is a ceiling, not "
                f"a target. Remaining budget: Rs{remaining:g}."
            )
        else:
            note = f"Within budget. Remaining budget: Rs{remaining:g}."
    return EventBudgetInfo(
        max_budget=max_budget,
        estimated_grocery_spend=round(estimated_total, 2),
        remaining_budget=remaining,
        budget_note=note,
    )


# ---------------------------------------------------------------------------
# Main planner
# ---------------------------------------------------------------------------

def plan_event(
    request: EventPlanRequest,
    use_live: bool = False,
    live_platforms: Optional[List[str]] = None,
) -> EventPlanResponse:
    """Build a complete event shopping plan.

    Args:
        request: Event plan request with occasion, guests, duration, etc.
        use_live: Whether to attempt live retailer search.
        live_platforms: Platforms to search for live data.

    Returns:
        A fully populated EventPlanResponse.
    """
    if request.num_guests < 1:
        request.num_guests = 1
    if request.duration_hours < 0.5:
        request.duration_hours = 0.5
    if request.duration_hours > 24:
        request.duration_hours = 24.0

    products = load_sample_catalogue()
    search = get_shared_semantic_search(products)

    # --- Resolve live search preference and selected platforms ---
    effective_use_live = bool(use_live or getattr(request, "use_live", False))
    requested_platforms = (
        list(live_platforms)
        if live_platforms is not None
        else list(getattr(request, "live_platforms", None) or [])
    )
    effective_platforms: List[str] = []
    for platform in requested_platforms:
        normalised = _normalise_platform(platform)
        if normalised in ("blinkit", "zepto", "instamart") and normalised not in effective_platforms:
            effective_platforms.append(normalised)
    if effective_use_live and not effective_platforms:
        effective_platforms = ["blinkit", "zepto", "instamart"]

    # --- Generate requirements ---
    requirements = _generate_requirements(request)

    # --- Live retailer search (failures never fail the plan) ---
    live_by_requirement: Dict[str, List[Dict[str, Any]]] = {}
    live_errors: List[str] = []
    live_auth_failure = False
    if effective_use_live and requirements:
        live_by_requirement, live_errors, live_auth_failure = _search_live_catalogues(
            requirements, effective_platforms, request
        )

    # --- Match products to requirements ---
    seen_product_keys: Set[str] = set()
    unavailable: List[str] = []
    live_line_count = 0
    sample_line_count = 0

    seen_categories: dict[str, List[EventLineItem]] = {
        c: [] for c in BASKET_CATEGORY_ORDER
    }

    for req in requirements:
        line: Optional[EventLineItem] = None
        live_products = live_by_requirement.get(req.key) or []
        if effective_use_live and live_products:
            best_live = _primary_live_product(live_products)
            if best_live is not None:
                line = _build_live_line(req, best_live)
        if line is None:
            line = _match_line(req, search, request)
        if line is None:
            unavailable.append(REQUIREMENT_DISPLAY_NAME.get(req.key, req.key))
            continue
        # Avoid showing the same catalogue product more than once.
        product_key = line.name.lower()
        if product_key in seen_product_keys:
            continue
        seen_product_keys.add(product_key)
        if line.source == "live":
            live_line_count += 1
        else:
            sample_line_count += 1
        bucket = seen_categories.setdefault(line.category, [])
        bucket.append(line)

    # --- Build retailer comparison from live data ---
    retailer_comparisons = _build_retailer_comparison(
        requirements, live_by_requirement
    )

    # --- Build basket categories ---
    grouped: dict[str, List[EventLineItem]] = {}
    display_order: List[str] = []
    extra_categories: List[str] = []
    for cat in list(seen_categories.keys()):
        items = seen_categories.get(cat, [])
        if not items:
            continue
        if cat in CATEGORY_DISPLAY_NAME:
            display = CATEGORY_DISPLAY_NAME[cat]
        else:
            display = str(cat).replace("_", " ").title()
            extra_categories.append(cat)
        if display not in grouped:
            display_order.append(display)
            grouped[display] = []
        grouped[display].extend(items)

    basket: List[EventBasketCategory] = []
    for display in display_order:
        items = grouped[display]
        category_total = round(sum(it.estimated_total for it in items), 2)
        basket.append(
            EventBasketCategory(
                category=display, items=items, category_total=category_total
            )
        )

    estimated_total = round(sum(cat.category_total for cat in basket), 2)

    # --- Budget ---
    budget = _budget_info(estimated_total, request.budget_inr)
    includes = _include_flags(request)

    # --- Live metadata and demo labeling ---
    live_search_attempted = effective_use_live
    live_search_status = "disabled"
    live_search_message: Optional[str] = None
    if effective_use_live:
        total_lines = live_line_count + sample_line_count
        if total_lines > 0 and live_line_count == total_lines:
            live_search_status = "success"
            platform_names = ", ".join(
                PLATFORM_DISPLAY_NAMES.get(p, p) for p in effective_platforms
            )
            live_search_message = (
                f"Live retailer prices fetched from {platform_names} for all items. "
                "Prices are live estimates and no real order is placed."
            )
        elif live_line_count > 0:
            live_search_status = "partial"
            live_search_message = (
                f"Live retailer prices fetched for {live_line_count} of {total_lines} "
                "item group(s); remaining items use clearly marked illustrative sample "
                "prices, not live retailer prices."
            )
        else:
            live_search_status = "unavailable" if live_auth_failure else "error"
            reason = live_errors[0] if live_errors else "no live retailer data was returned"
            live_search_message = (
                f"Live retailer search is unavailable ({reason}). Showing clearly "
                "marked DEMO results from the sample catalogue; prices are illustrative "
                "estimates, not live retailer prices."
            )

    demo_mode = not (live_search_attempted and live_line_count > 0 and sample_line_count == 0)
    if demo_mode:
        price_basis_note = (
            "Prices are illustrative catalogue estimates, not live retailer prices; "
            "no real order is placed."
        )
    else:
        price_basis_note = (
            "Prices and availability are live estimates fetched from connected "
            "retailer catalogues; no real order is placed."
        )

    # --- Notes ---
    notes: List[str] = []
    notes.append(
        f"Planned for {request.num_guests} guest(s) over {request.duration_hours:g} "
        f"hour(s) ({request.event_type})."
    )
    if request.food_preferences and request.food_preferences != "mixed":
        notes.append(
            f"Food preference applied: {request.food_preferences.replace('_', ' ')} "
            "(incompatible products excluded)."
        )
    elif request.food_preferences == "mixed":
        notes.append("Food preference applied: mixed (vegetarian and non-vegetarian options allowed).")
    if request.dietary_requirements:
        notes.append(
            f"Dietary requirements applied: {', '.join(request.dietary_requirements)}."
        )
    if request.menu_choices:
        notes.append(f"Menu choices considered: {', '.join(request.menu_choices)}.")
    if request.selected_categories:
        notes.append(
            f"Shopping categories selected: {', '.join(request.selected_categories)}."
        )
    if request.existing_supplies:
        notes.append(
            f"Existing supplies excluded: {', '.join(request.existing_supplies)}."
        )
    if not includes["beverages"]:
        notes.append("Beverages excluded from this event plan.")
    if not includes["snacks"]:
        notes.append("Snacks excluded from this event plan.")
    if not includes["dessert"]:
        notes.append("Dessert/cake excluded from this event plan.")
    if not includes["dinnerware"]:
        notes.append("Dinnerware excluded from this event plan.")
    if request.indoor_outdoor == "outdoor":
        notes.append("Outdoor setting: ice and outdoor-friendly quantities included where relevant.")
    if budget.budget_note:
        notes.append(budget.budget_note)
    if live_search_message:
        notes.append(live_search_message)

    return EventPlanResponse(
        request_id=f"event_{uuid.uuid4().hex[:12]}",
        occasion=request.occasion,
        num_guests=request.num_guests,
        event_type=request.event_type,
        duration_hours=request.duration_hours,
        food_preferences=request.food_preferences,
        dietary_requirements=list(request.dietary_requirements or []),
        menu_choices=list(request.menu_choices or []),
        selected_categories=list(request.selected_categories or []),
        indoor_outdoor=request.indoor_outdoor,
        existing_supplies=list(request.existing_supplies or []),
        use_live=bool(request.use_live),
        requirements=requirements,
        basket=basket,
        estimated_total=estimated_total,
        budget=budget,
        unavailable_items=unavailable,
        retailer_comparison=[m.model_dump() for m in retailer_comparisons],
        notes=notes,
        price_basis_note=price_basis_note,
        demo_mode=demo_mode,
        live_search_attempted=live_search_attempted,
        live_search_status=live_search_status,
        live_search_message=live_search_message,
        live_platforms=effective_platforms if effective_use_live else [],
    )
