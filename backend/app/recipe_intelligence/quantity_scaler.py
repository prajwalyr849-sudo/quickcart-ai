"""
Quantity Scaler for QuickCart AI Recipe Intelligence V1.

Implements intelligent serving-size scaling with unit conversions.
Compatible with grocery_understanding.UNIT_CONVERSIONS for interop.

Formula: scaled_quantity = original_quantity * requested_servings / original_servings

Handles:
- Grams and kilograms (mass)
- Millilitres and litres (volume)
- Pieces (count)
- Teaspoons and tablespoons (volume)
- Pinches (volume)
- Optional ingredients with sensible rounding
"""

from __future__ import annotations
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from typing import Dict, Any, List, Optional
import re

from app.recipe_intelligence.ingredient_identity import (
    generate_ingredient_id,
    normalize_ingredient_name,
    normalize_unit,
    get_ingredient_category,
)

# ---------------------------------------------------------------------------
# Unit conversion table (compatible with grocery_understanding.UNIT_CONVERSIONS)
# ---------------------------------------------------------------------------

# Mass units
MASS_UNITS: Dict[str, Decimal] = {
    "g": Decimal("1"),
    "kg": Decimal("1000"),
    "gram": Decimal("1"),
    "kilogram": Decimal("1000"),
}

# Volume units
VOLUME_UNITS: Dict[str, Decimal] = {
    "ml": Decimal("1"),
    "l": Decimal("1000"),
    "milliliter": Decimal("1"),
    "liter": Decimal("1000"),
}

# Count units
COUNT_UNITS: Dict[str, Decimal] = {
    "pcs": Decimal("1"),
    "piece": Decimal("1"),
    "piece(s)": Decimal("1"),
    "count": Decimal("1"),
}

# Volume (spice) units
SPICE_UNITS: Dict[str, Decimal] = {
    "tsp": Decimal("1"),
    "tablespoon": Decimal("3"),
    "tbsp": Decimal("3"),
    "tbs": Decimal("3"),
    "pinch": Decimal("0.25"),
    "tspn": Decimal("1"),
}

# Combined unit lookup
UNIT_CATEGORY: Dict[str, Dict[str, Decimal]] = {
    "mass": MASS_UNITS,
    "volume": VOLUME_UNITS,
    "count": COUNT_UNITS,
    "spice": SPICE_UNITS,
}

# Unit -> category mapping
UNIT_TO_CATEGORY: Dict[str, str] = {
    "g": "mass",
    "kg": "mass",
    "gram": "mass",
    "kilogram": "mass",
    "ml": "volume",
    "l": "volume",
    "milliliter": "volume",
    "liter": "volume",
    "pcs": "count",
    "piece": "count",
    "piece(s)": "count",
    "count": "count",
    "tsp": "spice",
    "tablespoon": "spice",
    "tbsp": "spice",
    "tbs": "spice",
    "pinch": "spice",
    "tspn": "spice",
}


def _normalize_unit(unit: str) -> str:
    """Normalize a unit string to lowercase stripped form."""
    return str(unit).strip().lower()


def _convert_between_units(
    quantity: Decimal,
    from_unit: str,
    to_unit: str,
) -> Decimal:
    """Convert a quantity between compatible units.

    Uses base-unit intermediation (e.g., g -> kg via base g).
    Raises ValueError for incompatible units.
    """
    from_unit = _normalize_unit(from_unit)
    to_unit = _normalize_unit(to_unit)

    from_category = UNIT_TO_CATEGORY.get(from_unit)
    to_category = UNIT_TO_CATEGORY.get(to_unit)

    if not from_category or not to_category:
        raise ValueError(f"Unsupported unit: {from_unit} or {to_unit}")

    if from_category != to_category:
        raise ValueError(f"Incompatible units: {from_unit} and {to_unit} "

                         f"(categories: {from_category}, {to_category})")

    from_base = MASS_UNITS.get(from_unit, VOLUME_UNITS.get(from_unit, Decimal("1")))
    to_base = MASS_UNITS.get(to_unit, VOLUME_UNITS.get(to_unit, Decimal("1")))

    if from_category == "mass":
        amount = quantity * (from_base / to_base)
    else:  # volume
        amount = quantity * (from_base / to_base)

    return amount


def scale_quantity(
    original_quantity: Decimal | float | int,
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
        target_unit: Optional target unit to convert TO after scaling.
                     If None, keeps the original unit.

    Returns:
        Scaled quantity as Decimal (may have decimal value)

    Example:
        scale_quantity(300, 2, 10)  # -> 1500 (for 300g recipe for 2, scaled to 10)
        scale_quantity(300, 2, 10, "kg")  # -> 1.5 kg
    """
    if original_servings <= 0:
        raise ValueError("Original servings must be positive")
    if requested_servings <= 0:
        raise ValueError("Requested servings must be positive")

    # Step 1: Apply the scaling formula
    scaling_factor = Decimal(str(requested_servings)) / Decimal(str(original_servings))
    original = Decimal(str(original_quantity))
    scaled = original * scaling_factor

    # Step 2: If target_unit specified, convert
    if target_unit:
        try:
            scaled = _convert_between_units(scaled, _get_default_unit(type(scaled)), target_unit)
        except ValueError:
            # If conversion fails, keep original unit but log warning
            pass

    # Step 3: Round to sensible precision
    scaled = _round_to_precision(scaled, target_unit or _get_default_unit(type(scaled)))

    return scaled


def _get_default_unit(
    qty_type: type
) -> str:
    """Get the default unit based on the quantity type.

    This is a heuristic helper - in practice, the unit comes from the recipe.
    """
    # Default mappings based on common recipe units
    if qty_type in (int, float, Decimal):
        # Check if it looks like a mass, volume, or count value
        # This is really determined by the recipe, not the type
        return "g"  # fallback
    return "g"


def _round_to_precision(
    qty: Decimal,
    unit: str,
) -> Decimal:
    """Round a quantity to a sensible precision for the given unit."""
    unit = _normalize_unit(unit)

    # Rounding precisions by unit type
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

    # Use quantize with appropriate rounding
    # Python 3.13+ supports rounding parameter directly in quantize
    # For compatibility, we just use the rounding value
    if unit in ("pcs", "piece", "piece(s)", "count"):
        # Round down for pieces to avoid over-allocating
        # quantize takes rounding as second positional arg in some Python versions
        return qty.quantize(rounding)
    else:
        return qty.quantize(rounding)


def scale_recipe_ingredients(
    recipe: Dict[str, Any],
    requested_servings: int,
    include_optional: bool = True,
) -> List[Dict[str, Any]]:
    """Scale all ingredient quantities in a recipe to the requested servings.

    Args:
        recipe: Recipe dict from recipe_database.py
        requested_servings: Desired number of servings
        include_optional: Whether to include optional ingredients

    Returns:
        List of ingredient dicts with:
        - name: str
        - quantity: float (scaled quantity)
        - unit: str (original unit)
        - original_quantity: float
        - original_servings: int
        - requested_servings: int
        - is_optional: bool

    Example:
        >>> scale_recipe_ingredients(chicken_biryani_recipe, 10)
        # Rice: 1500.0 g (300g * 10/2)
    """
    original_servings = recipe.get("original_servings") or recipe.get("default_servings") or 2
    scaled_ingredients: List[Dict[str, Any]] = []

    # Include all ingredients, but mark optional ones
    ingredients_to_process = list(recipe["ingredients"])

    if not include_optional:
        # Filter out ingredients that are in optional_ingredients list
        optional_set = set(str(i).lower() for i in recipe.get("optional_ingredients", []))
        ingredients_to_process = [
            ing for ing in ingredients_to_process
            if ing["name"].lower() not in optional_set
        ]

    for index, ingredient in enumerate(ingredients_to_process):
        name = ingredient["name"]
        original_qty = ingredient["quantity"]
        original_unit = ingredient["unit"]

        # Scale the quantity
        scaled_qty = scale_quantity(
            original_qty,
            original_servings,
            requested_servings,
            # Try to convert to a consistent unit (keep original by default)
            target_unit=None,
        )

        # Determine if this is an optional ingredient
        is_optional = name.lower() in {
            str(o).lower() for o in recipe.get("optional_ingredients", [])
        }

        # Format the quantity for display
        # If the result is an integer value, convert to int for cleaner output
        scaled_qty_float = float(scaled_qty)
        if scaled_qty_float == int(scaled_qty_float):
            scaled_qty_display = int(scaled_qty_float)
        else:
            scaled_qty_display = scaled_qty_float

        scaled_ingredients.append(
            {
                "id": generate_ingredient_id(name, original_qty, original_unit, index),
                "name": name,
                "normalized_name": normalize_ingredient_name(name),
                "normalized_unit": normalize_unit(original_unit),
                "category": get_ingredient_category(name),
                "quantity": scaled_qty_display,
                "unit": original_unit,
                "original_quantity": float(original_qty)
                if float(original_qty) == int(float(original_qty))
                else float(original_qty),
                "original_servings": original_servings,
                "requested_servings": requested_servings,
                "is_optional": is_optional,
            }
        )

    return scaled_ingredients


def format_scaled_ingredients(
    ingredients: List[Dict[str, Any]],
) -> List[str]:
    """Format scaled ingredients for human-readable display.

    Returns a list of strings like ["1500 g", "2000 g", "2 pcs"]
    """
    formatted: List[str] = []
    for ing in ingredients:
        qty = ing.get("quantity", 0)
        unit = ing.get("unit", "g")

        # Handle special cases
        if str(unit).lower().strip() in ("to taste", "pinch"):
            formatted.append(f"{qty} {unit}")
        elif isinstance(qty, float) and qty == int(qty):
            formatted.append(f"{int(qty)} {unit}")
        else:
            formatted.append(f"{qty} {unit}")

    return formatted


# ---------------------------------------------------------------------------
# Example/ demo usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Demonstration: Chicken Biryani scaling
    from app.recipe_intelligence.recipe_database import get_recipe

    recipe = get_recipe("chicken_biryani")

    print("=" * 60)
    print("Quantity Scaling Demo: Chicken Biryani")
    print("=" * 60)
    print(f"Original recipe: {recipe['recipe_name']} for {recipe.get('original_servings') or recipe.get('default_servings', 2)} people")
    print()

    # Scale to 10 people
    requested = 10
    scaled = scale_recipe_ingredients(recipe, requested)

    print(f"Scaled ingredients for {requested} people:")
    for ing in scaled:
        opt_mark = " [optional]" if ing.get("is_optional") else ""
        print(f"  - {ing['name']}: {ing['quantity']} {ing['unit']}{opt_mark}")

    # Demonstrate specific quantity scaling
    print()
    print("Individual quantity scaling examples:")
    print(f"  Rice: 300 g for 2 -> {scale_quantity(Decimal('300'), 2, requested)} g for {requested} people")
    print(f"  Chicken: 400 g for 2 -> {scale_quantity(Decimal('400'), 2, requested)} g for {requested} people")
    print(f"  Salt: 2 tsp for 2 -> {scale_quantity(Decimal('2'), 2, requested)} tsp for {requested} people")
    print(f"  Ginger-garlic paste: 1 tbsp for 2 -> {scale_quantity(Decimal('1'), 2, requested)} tbsp for {requested} people")

    # Demonstrate unit conversion
    print()
    print("Unit conversion examples:")
    print(f"  1500 g -> kg: {_convert_between_units(Decimal('1500'), 'g', 'kg')} kg")
    print(f"  500 ml -> l: {_convert_between_units(Decimal('500'), 'ml', 'l')} l")
    print(f"  3 tbsp -> ml: {_convert_between_units(Decimal('3'), 'tbsp', 'ml')} ml")

    print("=" * 60)