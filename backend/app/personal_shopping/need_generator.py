"""Shopping need generation for Ask QuickCart.

Converts a parsed situation into structured shopping requirements.
Includes safety rules for pest-control and other sensitive categories.
"""

from __future__ import annotations

from typing import Optional

#: Requirement templates per category and keyword combination.
#: Each entry maps (category, keyword) -> list of requirement strings.
REQUIREMENT_TEMPLATES: dict[tuple[str, str], list[str]] = {
    # --- Travel ---
    ("travel", "goa"): [
        "Sunscreen (SPF 30+)",
        "Toiletry kit",
        "Reusable water bottle",
        "Travel pouch / organizer",
        "Personal hygiene essentials",
        "Insect repellent",
    ],
    ("travel", "trip"): [
        "Toiletry kit",
        "Reusable water bottle",
        "Travel pouch / organizer",
        "Personal hygiene essentials",
        "Insect repellent",
    ],
    ("travel", "travel"): [
        "Toiletry kit",
        "Reusable water bottle",
        "Travel pouch / organizer",
        "Personal hygiene essentials",
    ],
    ("travel", "vacation"): [
        "Sunscreen (SPF 30+)",
        "Toiletry kit",
        "Reusable water bottle",
        "Travel pouch / organizer",
    ],
    ("travel", "camping"): [
        "Tent or shelter",
        "Sleeping bag",
        "Reusable water bottle",
        "Flashlight or headlamp",
        "Insect repellent",
        "Basic first-aid kit",
        "Portable stove / cooking fuel",
    ],
    ("travel", "campsite"): [
        "Tent or shelter",
        "Sleeping bag",
        "Reusable water bottle",
        "Flashlight or headlamp",
    ],
    ("travel", "trek"): [
        "Reusable water bottle",
        "Energy snacks",
        "First-aid kit",
        "Insect repellent",
        "Trekking shoes",
    ],
    ("travel", "weekend"): [
        "Toiletry kit",
        "Reusable water bottle",
        "Travel pouch / organizer",
    ],

    # --- Home problems ---
    ("home_problems", "bed bugs"): [
        "Bed-bug-rated mattress encasement",
        "Appropriate labelled pest-control product for bed bugs",
        "Laundry detergent (hot wash suitable)",
        "Vacuum cleaner bags / cleaning supplies",
        "Protective gloves",
        "Zippered pillow encasement",
    ],
    ("home_problems", "bedbug"): [
        "Bed-bug-rated mattress encasement",
        "Appropriate labelled pest-control product for bed bugs",
        "Laundry detergent (hot wash suitable)",
        "Protective gloves",
    ],
    ("home_problems", "cockroach"): [
        "Labelled cockroach bait or gel",
        "Protective gloves",
        "Cleaning supplies",
        "Trash bags with secure seal",
    ],
    ("home_problems", "roach"): [
        "Labelled cockroach bait or gel",
        "Protective gloves",
        "Cleaning supplies",
    ],
    ("home_problems", "termite"): [
        "Professional termite inspection recommendation",
        "Professional pest-control service contact",
    ],
    ("home_problems", "mold"): [
        "Mould remover cleaner",
        "Protective gloves and mask",
        "Ventilation supplies",
        "Dehumidifier (if persistent)",
    ],
    ("home_problems", "mould"): [
        "Mould remover cleaner",
        "Protective gloves and mask",
        "Ventilation supplies",
    ],
    ("home_problems", "mouse"): [
        "Labelled rodent traps",
        "Protective gloves",
        "Trash bags with secure seal",
        "Cleaning supplies",
    ],
    ("home_problems", "rat"): [
        "Labelled rodent traps",
        "Protective gloves",
        "Trash bags with secure seal",
    ],
    ("home_problems", "ant"): [
        "Labelled ant bait",
        "Protective gloves",
        "Cleaning supplies",
    ],
    ("home_problems", "spider"): [
        "Labelled spider control product",
        "Protective gloves",
        "Vacuum cleaner bags",
    ],
    ("home_problems", "mosquito"): [
        "Mosquito repellent (skin-safe, label-permitted)",
        "Mosquito net or screens",
        "Protective clothing",
    ],
    ("home_problems", "flies"): [
        "Fly traps or fly paper",
        "Trash bags with secure seal",
        "Cleaning supplies",
    ],
    ("home_problems", "infestation"): [
        "Professional pest-control service contact",
        "Protective gloves",
        "Cleaning supplies",
    ],
    ("home_problems", "leak"): [
        "Plumber's tape / sealant",
        "Bucket and mop",
        "Cleaning supplies",
    ],
    ("home_problems", "damp"): [
        "Moisture absorber",
        "Ventilation supplies",
        "Cleaning supplies",
    ],

    # --- Personal care ---
    ("personal_care", "skincare"): [
        "Gentle face cleanser",
        "Moisturizer",
        "Sunscreen (SPF 30+)",
        "Makeup remover",
        "Cotton pads",
    ],
    ("personal_care", "skin care"): [
        "Gentle face cleanser",
        "Moisturizer",
        "Sunscreen (SPF 30+)",
    ],
    ("personal_care", "acne"): [
        "Acne cleanser (label-appropriate)",
        "Oil-free moisturizer",
        "Spot treatment (label-permitted)",
    ],
    ("personal_care", "hair"): [
        "Shampoo",
        "Conditioner",
        "Hairbrush or comb",
    ],
    ("personal_care", "shampoo"): [
        "Shampoo",
        "Conditioner",
    ],
    ("personal_care", "toothpaste"): [
        "Toothpaste",
        "Toothbrush",
        "Dental floss",
    ],
    ("personal_care", "toothbrush"): [
        "Toothbrush",
        "Toothpaste",
    ],
    ("personal_care", "grooming"): [
        "Shaving cream or gel",
        "Razor",
        "After-shave (label-permitted)",
    ],
    ("personal_care", "shave"): [
        "Shaving cream or gel",
        "Razor",
    ],
    ("personal_care", "makeup"): [
        "Makeup remover",
        "Gentle face cleanser",
        "Moisturizer",
    ],
    ("personal_care", "cosmetic"): [
        "Makeup remover",
        "Gentle face cleanser",
    ],

    # --- Events ---
    ("events", "birthday"): [
        "Birthday cake",
        "Candles",
        "Paper plates and cups",
        "Napkins",
        "Snacks and finger food",
        "Beverages",
    ],
    ("events", "party"): [
        "Paper plates and cups",
        "Napkins",
        "Snacks",
        "Beverages",
        "Disposable cutlery",
    ],
    ("events", "wedding"): [
        "Catering supplies",
        "Disposable serveware",
        "Beverages",
        "Decorations",
    ],
    ("events", "anniversary"): [
        "Cake",
        "Flowers",
        "Candles",
        "Beverages",
    ],
    ("events", "celebration"): [
        "Snacks",
        "Beverages",
        "Disposable serveware",
        "Decorations",
    ],
    ("events", "cake"): [
        "Cake",
        "Candles",
        "Paper plates",
    ],
    ("events", "balloon"): [
        "Balloons",
        "Decorations",
        "Party supplies",
    ],
    ("events", "guest"): [
        "Snacks",
        "Beverages",
        "Disposable serveware",
        "Napkins",
    ],
    ("events", "catering"): [
        "Disposable serveware",
        "Beverages",
        "Napkins",
    ],
    ("events", "decoration"): [
        "Balloons",
        "Banners",
        "Party supplies",
    ],
    ("events", "hosting"): [
        "Snacks",
        "Beverages",
        "Disposable serveware",
        "Cleaning supplies",
    ],
    ("events", "dinner party"): [
        "Disposable serveware",
        "Beverages",
        "Snacks",
        "Cleaning supplies",
    ],
    ("events", "get together"): [
        "Snacks",
        "Beverages",
        "Disposable plates and cups",
    ],

    # --- Fitness ---
    ("fitness", "workout"): [
        "Exercise mat",
        "Resistance bands",
        "Water bottle",
        "Towel",
        "Protein supplement (optional)",
    ],
    ("fitness", "gym"): [
        "Gym towel",
        "Water bottle",
        "Workout gloves",
        "Shaker bottle",
    ],
    ("fitness", "exercise"): [
        "Exercise mat",
        "Resistance bands",
        "Water bottle",
    ],
    ("fitness", "fitness"): [
        "Exercise mat",
        "Resistance bands",
        "Water bottle",
    ],
    ("fitness", "running"): [
        "Running shoes",
        "Water bottle",
        "Moisture-wicking clothing",
    ],
    ("fitness", "yoga"): [
        "Yoga mat",
        "Water bottle",
        "Comfortable clothing",
    ],
    ("fitness", "dumbbell"): [
        "Dumbbells",
        "Exercise mat",
        "Water bottle",
    ],
    ("fitness", "weight"): [
        "Dumbbells or weights",
        "Exercise mat",
    ],
    ("fitness", "protein"): [
        "Protein powder",
        "Shaker bottle",
    ],
    ("fitness", "supplement"): [
        "Multivitamin",
        "Protein supplement",
    ],
    ("fitness", "home gym"): [
        "Exercise mat",
        "Resistance bands",
        "Dumbbells",
        "Water bottle",
    ],
    ("fitness", "resistance band"): [
        "Resistance bands",
        "Exercise mat",
    ],
    ("fitness", "mat"): [
        "Exercise mat",
    ],
    ("fitness", "treadmill"): [
        "Treadmill mat",
        "Water bottle",
        "Towel",
    ],

    # --- Daily essentials ---
    ("daily_essentials", "hostel"): [
        "Toothbrush and toothpaste",
        "Soap",
        "Shampoo",
        "Laundry detergent",
        "Bed sheets",
        "Pillow",
        "Storage container",
        "Desk lamp",
    ],
    ("daily_essentials", "kitchen"): [
        "Cooking oil",
        "Salt and spices",
        "Rice or grains",
        "Dal or pulses",
        "Cooking utensils",
        "Plates and bowls",
        "Drinking water",
    ],
    ("daily_essentials", "essentials"): [
        "Toothpaste",
        "Soap",
        "Shampoo",
        "Laundry detergent",
        "Drinking water",
        "Snacks",
    ],
    ("daily_essentials", "apartment"): [
        "Cleaning supplies",
        "Laundry detergent",
        "Drinking water",
        "Snacks",
        "Basic groceries",
    ],
    ("daily_essentials", "room"): [
        "Bedding",
        "Storage container",
        "Cleaning supplies",
        "Desk lamp",
    ],
    ("daily_essentials", "moving"): [
        "Boxes and packing tape",
        "Cleaning supplies",
        "Trash bags",
        "Basic groceries",
    ],
    ("daily_essentials", "new place"): [
        "Cleaning supplies",
        "Basic groceries",
        "Laundry detergent",
        "Drinking water",
    ],
    ("daily_essentials", "starter"): [
        "Basic groceries",
        "Cleaning supplies",
        "Personal hygiene essentials",
    ],
    ("daily_essentials", "first apartment"): [
        "Cleaning supplies",
        "Basic groceries",
        "Laundry detergent",
        "Personal hygiene essentials",
    ],
    ("daily_essentials", "college"): [
        "Toothpaste",
        "Soap",
        "Shampoo",
        "Laundry detergent",
        "Snacks",
        "Drinking water",
    ],
    ("daily_essentials", "dorm"): [
        "Toothbrush and toothpaste",
        "Soap",
        "Shampoo",
        "Laundry detergent",
        "Bed sheets",
        "Storage container",
    ],
}


#: Fallback requirements when no specific template matches
FALLBACK_REQUIREMENTS: dict[str, list[str]] = {
    "travel": [
        "Toiletry kit",
        "Reusable water bottle",
        "Travel pouch / organizer",
        "Personal hygiene essentials",
    ],
    "home_problems": [
        "Cleaning supplies",
        "Protective gloves",
        "Labelled pest-control product (specific to the problem)",
    ],
    "personal_care": [
        "Gentle face cleanser",
        "Moisturizer",
        "Personal hygiene essentials",
    ],
    "events": [
        "Snacks",
        "Beverages",
        "Disposable serveware",
        "Napkins",
    ],
    "fitness": [
        "Exercise mat",
        "Water bottle",
        "Towel",
    ],
    "daily_essentials": [
        "Basic groceries",
        "Cleaning supplies",
        "Personal hygiene essentials",
    ],
}


def generate_requirements(understanding: dict) -> list[str]:
    """Generate structured shopping requirements from situation understanding.

    Args:
        understanding: Output dict from understand_situation().

    Returns:
        A list of requirement strings.
    """
    category = understanding.get("intent_category", "daily_essentials")
    problems = understanding.get("specific_problems", [])
    raw_query = understanding.get("raw_query", "").lower()

    # Empty query -> no requirements
    if not raw_query:
        return []

    # Try to match specific (category, keyword) templates first
    matched: list[str] = []
    used_key = None

    # Check each problem keyword
    for problem in problems:
        key = (category, problem)
        if key in REQUIREMENT_TEMPLATES:
            matched.extend(REQUIREMENT_TEMPLATES[key])
            used_key = key

    # Check raw query for direct keyword matches
    if not matched:
        for (cat, keyword), reqs in REQUIREMENT_TEMPLATES.items():
            if cat == category and keyword in raw_query:
                matched.extend(reqs)
                used_key = (cat, keyword)
                break

    # Fall back to category-level defaults
    if not matched:
        matched = list(FALLBACK_REQUIREMENTS.get(category, FALLBACK_REQUIREMENTS["daily_essentials"]))

    # Deduplicate while preserving order
    seen: set[str] = set()
    unique: list[str] = []
    for req in matched:
        if req not in seen:
            seen.add(req)
            unique.append(req)

    # Adjust quantities based on duration / people
    duration = understanding.get("duration_days")
    people = understanding.get("num_people")
    if duration or people:
        unique = _scale_requirements(unique, duration, people)

    return unique


def _scale_requirements(requirements: list[str], duration: Optional[int], people: Optional[int]) -> list[str]:
    """Append quantity hints to requirements when duration/people are known."""
    multiplier = 1
    if duration and duration > 1:
        multiplier = max(multiplier, min(duration, 7))
    if people and people > 1:
        multiplier = max(multiplier, people)

    if multiplier <= 1:
        return requirements

    scaled: list[str] = []
    for req in requirements:
        scaled.append(f"{req} (x{multiplier} for {duration or people} {'days' if duration else 'people'})")
    return scaled


def build_safety_notes(understanding: dict) -> list[str]:
    """Build safety notes based on the situation category and problems.

    Args:
        understanding: Output dict from understand_situation().

    Returns:
        A list of safety note strings.
    """
    category = understanding.get("intent_category", "daily_essentials")
    problems = understanding.get("specific_problems", [])
    notes: list[str] = []

    if category == "home_problems" and problems:
        notes.append(
            "SAFETY: Do not mix different chemical pest-control products together. "
            "Mixing chemicals can create toxic fumes."
        )
        notes.append(
            "SAFETY: Do not apply pesticides to skin or bedding unless the product "
            "label explicitly permits it."
        )
        notes.append(
            "SAFETY: For serious or persistent bed-bug infestations, consult a "
            "licensed professional pest-control service rather than DIY treatment."
        )
        notes.append(
            "SAFETY: Keep all pest-control products away from children and pets. "
            "Store in original labelled containers."
        )
    elif category == "personal_care":
        notes.append(
            "TIP: Patch-test new skincare products on a small area before full use."
        )
    elif category == "fitness":
        notes.append(
            "TIP: Start any new exercise routine gradually. Consult a healthcare "
            "professional before beginning intense training."
        )

    return notes


def estimate_budget_fit(
    requirements: list[str], budget_inr: Optional[float]
) -> tuple[list[str], list[str]]:
    """Split requirements into affordable vs over-budget based on heuristics.

    This is a placeholder heuristic — actual pricing comes from catalogue matching.
    """
    over_budget: list[str] = []
    affordable: list[str] = list(requirements)
    if budget_inr is not None and budget_inr < 500:
        # Conservative: flag potentially expensive items
        expensive_keywords = ["mattress", "vacuum", "tent", "stove", "treadmill", "dumbbell"]
        for req in list(requirements):
            if any(kw in req.lower() for kw in expensive_keywords):
                affordable.remove(req)
                over_budget.append(req)
    return affordable, over_budget
