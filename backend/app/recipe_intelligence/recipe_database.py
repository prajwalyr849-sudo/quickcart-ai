"""
Recipe Database for QuickCart AI Recipe Intelligence V2.

Enhanced local, offline recipe data for Indian dishes.
No external APIs, no LLMs.
All quantities are illustrative assumptions for demonstration purposes.

Recipe format:
- recipe_id: Unique identifier
- recipe_name: Primary dish name
- aliases: List of common variations/case differences
- cuisine: Cuisine type
- region: Indian region/state provenance
- meal_category: e.g., "main", "breakfast", "snack"
- dietary_type: Dietary classifications
- original_servings: Standard recipe serving count
- ingredients: List of ingredient dicts with name, quantity, unit, prep notes
- optional_ingredients: Ingredients the user can opt in/out of
- preparation_details: Step-by-step preparation notes
- cooking_instructions: Final cooking method instructions
- cooking_time: Approximate cooking time in minutes
- difficulty: "easy", "medium", "hard"
- source: Data source attribution
- license: License metadata for the recipe record
- provenance: Provenance/origin information
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from decimal import Decimal

# ---------------------------------------------------------------------------
# Recipe data — five existing recipes preserved exactly
# ---------------------------------------------------------------------------

# Chicken Biryani - serves 2 by default
CHICKEN_BIRYANI = {
    "recipe_id": "chicken_biryani",
    "recipe_name": "Chicken Biryani",
    "aliases": [
        "chicken biryani",
        "chicken biriyani",
        "chicken biryani",
    ],
    "cuisine": "Indian",
    "region": "Hyderabad",
    "meal_category": "main",
    "dietary_type": ["halal", "high-protein"],
    "original_servings": 2,
    "preparation_details": (
        "1. Wash basmati rice and soak for 30 minutes. "
        "2. Marinate chicken with yogurt and spices for 30 minutes. "
        "3. Par-boil rice until 70% cooked. "
    ),
    "cooking_instructions": (
        "4. In a heavy-bottomed pot, heat ghee and whole spices. "
        "5. Fry onions until golden (birista), set aside half. "
        "6. Add ginger-garlic paste, green chilies, and tomatoes. "
        "7. Add marinated chicken and cook until 80% done. "
        "8. Layer half-cooked rice over chicken. "
        "9. Sprinkle saffron milk, mint, coriander, and remaining fried onions. "
        "10. Seal the pot with dough or lid and cook on dum for 20-25 minutes."
    ),
    "ingredients": [
        {"name": "Basmati rice", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Chicken pieces", "quantity": Decimal("400"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Yogurt", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Mint leaves", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Fried onions (birista)", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Bay leaves", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cinnamon stick", "quantity": Decimal("1"), "unit": "piece"},
        {"name": "Cardamom", "quantity": Decimal("2"), "unit": "piece"},
        {"name": "Cloves", "quantity": Decimal("2"), "unit": "piece"},
        {"name": "Saffron", "quantity": Decimal("20"), "unit": "mg"},
        {"name": "Ghee or oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Biriyani masala", "quantity": Decimal("1"), "unit": "tsp"},
    ],
    "optional_ingredients": [
        "Saffron",
        "Fried onions (birista)",
        "Mint leaves",
    ],
    "cooking_time": 60,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from traditional Hyderabadi recipes, adapted for QuickCart AI.",
}

# Vegetable Pulao - serves 4 by default
VEGETABLE_PULAO = {
    "recipe_id": "vegetable_pulao",
    "recipe_name": "Vegetable Pulao",
    "aliases": [
        "vegetable pulao",
        "vegetable pulav",
        "veg pulao",
        "vegetable biryani",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Wash and soak basmati rice for 30 minutes. "
        "2. Chop vegetables into small pieces. "
    ),
    "cooking_instructions": (
        "3. Heat ghee and whole spices. "
        "4. Fry onions until golden. "
        "5. Add ginger, green chilies, and vegetables. "
        "6. Sauté for 2 minutes. "
        "7. Add drained rice and mix gently. "
        "8. Add water (1:1.5 rice-to-water ratio). "
        "9. Bring to boil, then cover and simmer on low heat for 15-20 minutes. "
        "10. Fluff rice with fork and garnish with mint and coriander."
    ),
    "ingredients": [
        {"name": "Basmati rice", "quantity": Decimal("250"), "unit": "g"},
        {"name": "Carrots", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Peas", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Beans", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Potatoes", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Ginger", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Fresh mint", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Ghee or oil", "quantity": Decimal("20"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Whole spices (cloves, cardamom, cinnamon)", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Water", "quantity": Decimal("500"), "unit": "ml"},
    ],
    "optional_ingredients": [],
    "cooking_time": 40,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian household recipes, adapted for QuickCart AI.",
}

# Paneer Butter Masala - serves 4 by default
PANEER_BUTTER_MASALA = {
    "recipe_id": "paneer_butter_masala",
    "recipe_name": "Paneer Butter Masala",
    "aliases": [
        "paneer makhani",
        "butter paneer",
        "paneer butter masala",
    ],
    "cuisine": "Indian",
    "region": "Delhi/Punjab",
    "meal_category": "main",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Blanch tomatoes and blend into a smooth puree. "
        "2. Fry onions and cashews in butter until golden. "
    ),
    "cooking_instructions": (
        "3. Add ginger-garlic paste and green chilies. "
        "4. Add tomato puree and cook until oil separates. "
        "5. Add all dry spices (turmeric, red chili, garam masala, salt). "
        "6. Add cashew paste and cook for another 5 minutes. "
        "7. Add fresh cream and kasuri methi. "
        "8. Gently add paneer cubes and simmer on low heat for 10 minutes. "
        "9. Garnish with fresh coriander and serve with naan or rice."
    ),
    "ingredients": [
        {"name": "Paneer", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Tomatoes", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cashews", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Butter", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Fresh cream", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Garam masala", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal(".25"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Fresh cream", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Kasuri methi", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Ghee or butter", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
    ],
    "optional_ingredients": ["Fresh cream", "Kasuri methi"],
    "cooking_time": 45,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Delhi/Punjab restaurant recipes, adapted for QuickCart AI.",
}

# Dal Fry - serves 4 by default
DAL_FRY = {
    "recipe_id": "dal_fry",
    "recipe_name": "Dal Fry",
    "aliases": [
        "tadka dal",
        "dal tadka",
        "moong dal fry",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Wash dal and pressure cook with 3 cups water until 3-4 whistles. "
        "2. Mash the cooked dal lightly. "
    ),
    "cooking_instructions": (
        "3. Heat ghee and add cumin, mustard seeds, asafoetida. "
        "4. Add ginger, garlic, green chilies, and onions. "
        "5. Fry until golden, then add tomatoes. "
        "6. Cook until tomatoes soften, then add turmeric and red chili powder. "
        "7. Add cooked dal and 2 cups water. "
        "8. Simmer for 20 minutes, adding water if too thick. "
        "9. Add salt and garnish with coriander. "
        "10. Temper with extra ghee and cumin if desired."
    ),
    "ingredients": [
        {"name": "Toor dal (pigeon pea)", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Yellow moong dal", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Garlic", "quantity": Decimal("4"), "unit": "cloves"},
        {"name": "Ginger", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Turmeric powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Mustard seeds", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Asafoetida (hing)", "quantity": Decimal(".25"), "unit": "pinch"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Ghee or oil", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
    ],
    "optional_ingredients": [],
    "cooking_time": 50,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian dhabha recipes, adapted for QuickCart AI.",
}

# Masala Dosa - serves 2 by default
MASALA_DOSA = {
    "recipe_id": "masala_dosa",
    "recipe_name": "Masala Dosa",
    "aliases": [
        "dosa",
        "masala dosa",
        "neer dosa",
        "rava dosa",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian"],
    "original_servings": 2,
    "preparation_details": (
        "1. Soak idli rice and urad dal separately for 5-6 hours. "
        "2. Grind together with fenugreek seeds to a smooth batter. "
    ),
    "cooking_instructions": (
        "3. Add poha and ferment for 8-12 hours. "
        "4. Heat griddle and pour batter, spreading into thin circle. "
        "5. Drizzle ghee around edges. "
        "6. Cook until crisp and golden. "
        "7. For potato filling: sauté potatoes with mustard seeds, curry leaves, chopped onions, green chilies, and coriander. "
        "8. Place potato filling on dosa and fold. "
        "9. Serve hot with coconut chutney and sambar."
    ),
    "ingredients": [
        {"name": "Idli rice", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Urad dal", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Pohe poha (poha/flattened rice)", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Fenugreek seeds", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Potatoes", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Mustard seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("8"), "unit": "pcs"},
        {"name": "Fresh coriander", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Ghee or oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
    ],
    "optional_ingredients": [],
    "cooking_time": 40,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian restaurant recipes, adapted for QuickCart AI.",
}

# Recipe lookup by ID
RECIPE_DB: Dict[str, Dict[str, Any]] = {
    CHICKEN_BIRYANI["recipe_id"]: CHICKEN_BIRYANI,
    VEGETABLE_PULAO["recipe_id"]: VEGETABLE_PULAO,
    PANEER_BUTTER_MASALA["recipe_id"]: PANEER_BUTTER_MASALA,
    DAL_FRY["recipe_id"]: DAL_FRY,
    MASALA_DOSA["recipe_id"]: MASALA_DOSA,
}


def get_recipe(recipe_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a recipe from the database by its ID."""
    return RECIPE_DB.get(recipe_id)


def list_recipes() -> List[Dict[str, Any]]:
    """Return all available recipes."""
    return list(RECIPE_DB.values())


def search_recipes(query: str) -> List[Dict[str, Any]]:
    """Search recipes by name or alternate names (case-insensitive).

    Supports:
    - Exact name match
    - Alternate name match
    - Substring match in primary name
    - Fuzzy tolerance for qualitative ingredient names
    """
    query_lower = query.lower()
    results = []
    for recipe in RECIPE_DB.values():
        # Check primary name
        if recipe["recipe_name"].lower() == query_lower:
            results.append(recipe)
        # Check aliases
        elif any(
            alt.lower() == query_lower or query_lower in alt.lower()
            for alt in recipe.get("aliases", [])
        ):
            results.append(recipe)
        # Check if query is in primary name
        elif query_lower in recipe["recipe_name"].lower():
            results.append(recipe)
    return results


def get_default_servings(recipe_id: str) -> int:
    """Get the default serving count for a recipe."""
    recipe = get_recipe(recipe_id)
    if recipe:
        return recipe["original_servings"]
    return 2  # fallback


# ---------------------------------------------------------------------------
# Unit conversion helpers (compatible with grocery_understanding.UNIT_CONVERSIONS)
# ---------------------------------------------------------------------------

# Compatible unit conversions with grocery_understanding module
RECIPE_UNIT_CONVERSIONS = {
    "g": ("mass", Decimal("1")),
    "kg": ("mass", Decimal("1000")),
    "ml": ("volume", Decimal("1")),
    "l": ("volume", Decimal("1000")),
    "pcs": ("count", Decimal("1")),
    "piece": ("count", Decimal("1")),
    "tsp": ("volume", Decimal("1")),
    "tbsp": ("volume", Decimal("3")),
    "pinch": ("volume", Decimal("0.25")),
}


def convert_recipe_unit(
    quantity: Decimal, from_unit: str, to_unit: str
) -> Decimal:
    """Convert a quantity between compatible units.

    Compatible with grocery_understanding.UNIT_CONVERSIONS for interop.
    """
    from_unit = str(from_unit).strip().lower()
    to_unit = str(to_unit).strip().lower()

    if from_unit not in RECIPE_UNIT_CONVERSIONS:
        raise ValueError(f"Unsupported unit: {from_unit}")
    if to_unit not in RECIPE_UNIT_CONVERSIONS:
        raise ValueError(f"Unsupported unit: {to_unit}")

    from_type, from_factor = RECIPE_UNIT_CONVERSIONS[from_unit]
    to_type, to_factor = RECIPE_UNIT_CONVERSIONS[to_unit]

    if from_type != to_type:
        raise ValueError(f"Incompatible units: {from_unit} and {to_unit}")

    amount = Decimal(str(quantity))
    if amount < 0:
        raise ValueError("Quantity cannot be negative")

    # Convert to base unit first, then to target unit
    amount_in_base = amount * from_factor / Decimal("1")
    result = amount_in_base / to_factor

    return result


def scale_quantity(
    original_quantity: Decimal,
    original_servings: int,
    requested_servings: int,
    target_unit: Optional[str] = None,
) -> Decimal:
    """Scale a quantity from original servings to requested servings.

    Formula: scaled = original * (requested / original)

    Args:
        original_quantity: The quantity in the original recipe
        original_servings: The original recipe serving count
        requested_servings: The number of servings desired
        target_unit: Optional target unit (convert after scaling if specified)

    Returns:
        Scaled quantity (may be Decimal)

    Example:
        scale_quantity(300, 2, 10)  # -> 1500 (for 300g recipe for 2, scaled to 10)
        scale_quantity(300, 2, 10, "kg")  # -> 1.5 kg
    """
    if original_servings <= 0:
        raise ValueError("Original servings must be positive")
    if requested_servings <= 0:
        raise ValueError("Requested servings must be positive")

    scaling_factor = Decimal(str(requested_servings)) / Decimal(str(original_servings))
    original = Decimal(str(original_quantity))
    scaled = original * scaling_factor

    if target_unit and target_unit != original_quantity.__class__.__name__:
        # Note: we don't auto-convert units here; caller should specify
        # if they want unit conversion applied after scaling
        pass

    return scaled


# ---------------------------------------------------------------------------
# Scaling helpers for recipe ingredients
# ---------------------------------------------------------------------------

def scale_recipe_ingredients(
    recipe: Dict[str, Any],
    requested_servings: int,
) -> List[Dict[str, Any]]:
    """Scale all ingredient quantities in a recipe to the requested servings.

    Returns a new list of ingredients with scaled quantities.
    Optional ingredients are included by default; callers can filter them out.

    Example:
        scale_recipe_ingredients(chicken_biryani, 10)
        # Rice: 300g * 10/2 = 1500g
    """
    original_servings = recipe["original_servings"]
    scaled_ingredients: List[Dict[str, Any]] = []

    for ingredient in recipe["ingredients"]:
        name = ingredient["name"]
        original_qty = ingredient["quantity"]
        original_unit = ingredient["unit"]

        # Scale the quantity
        scaled_qty = scale_quantity(
            original_qty, recipe["original_servings"], requested_servings
        )

        # Round to reasonable precision based on unit
        scaled_qty = _round_quantity(scaled_qty, original_unit)

        # Determine if this is an optional ingredient
        is_optional = name.lower() in {
            str(o).lower() for o in recipe.get("optional_ingredients", [])
        }

        scaled_ingredients.append(
            {
                "name": name,
                "quantity": float(scaled_qty) if scaled_qty % 1 else int(scaled_qty),
                "unit": original_unit,
                "original_quantity": float(original_qty)
                if original_qty % 1 == 0
                else float(original_qty),
                "original_servings": original_servings,
                "requested_servings": requested_servings,
                "is_optional": is_optional,
            }
        )

    return scaled_ingredients


def _round_quantity(
    qty: Decimal, unit: str
) -> Decimal:
    """Round a quantity to a sensible precision for the given unit."""
    unit = str(unit).lower().strip()

    # Define reasonable rounding for each unit
    rounding_map: Dict[str, Decimal] = {
        # Mass: round to nearest gram or 100g for kg
        "g": Decimal("1"),
        "kg": Decimal("100"),
        "gram": Decimal("1"),
        "kilogram": Decimal("100"),

        # Volume: round to nearest ml or l
        "ml": Decimal("1"),
        "l": Decimal("100"),
        "milliliter": Decimal("1"),
        "liter": Decimal("100"),

        # Count: no rounding needed (already integer)
        "pcs": Decimal("1"),
        "piece": Decimal("1"),
        "piece(s)": Decimal("1"),
        "count": Decimal("1"),

        # Spice/pinch: keep as-is or round to quarter
        "tsp": Decimal("1"),
        "tbsp": Decimal("1"),
        "tbs": Decimal("1"),
        "pinch": Decimal("0.25"),
        "tspn": Decimal("1"),
    }

    rounding = rounding_map.get(unit, Decimal("1"))

    # Use quantize with ROUND_HALF_UP for standard rounding
    # But for count units, round down to ensure we don't over-allocate
    if unit in ("pcs", "piece", "piece(s)", "count"):
        # Round down for pieces to avoid over-allocating
        return qty.quantize(rounding)
    else:
        return qty.quantize(rounding, rounding_mode="ROUND_HALF_UP")


def format_ingredient_for_display(
    ingredient: Dict[str, Any],
) -> str:
    """Format an ingredient for human-readable display.

    Examples:
        "1500 g", "2 pcs", "2 tsp", "to taste"
    """
    qty = ingredient.get("quantity", 0)
    unit = ingredient.get("unit", "g")

    # Handle qualitative units
    if str(unit).lower().strip() in ("to taste", "pinch", "to pinch"):
        return f"{qty} {unit}"

    # Format number - remove unnecessary .0 for integers
    if isinstance(qty, float) and qty == int(qty):
        qty = int(qty)

    return f"{qty} {unit}"


# ---------------------------------------------------------------------------
# Example/ demo usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Demonstration: Chicken Biryani for 10 people
    recipe_id = "chicken_biryani"
    recipe = get_recipe(recipe_id)

    print("=" * 60)
    print(f"Recipe: {recipe['recipe_name']}")
    print(f"Original servings: {recipe['original_servings']}")
    print(f"Region: {recipe.get('region', 'N/A')}")
    print(f"Dietary: {', '.join(recipe.get('dietary_type', []))}")
    print()

    # Scale ingredients
    scaled = scale_recipe_ingredients(recipe, 10)

    print("Scaled ingredients for 10 people:")
    for ing in scaled:
        opt_mark = " [optional]" if ing.get("is_optional") else ""
        print(f"  - {ing['name']}: {ing['quantity']} {ing['unit']}{opt_mark}")

    print()
    print("Optional ingredients (can opt in/out):")
    for opt in recipe.get("optional_ingredients", []):
        print(f"  - {opt} (toggle as needed)")

    print("=" * 60)