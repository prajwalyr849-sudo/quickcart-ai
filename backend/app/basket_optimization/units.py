"""Unit handling and pack-size parsing for the Basket Optimization Engine.

This module builds on ``app.recipe_intelligence.ingredient_identity`` for
canonical unit names and categories, and provides:

* ``to_base`` / ``convert_quantity``: convert compatible units to a base unit
  per category (mass -> g, volume -> ml, count -> piece, spice -> tsp).
* ``parse_pack_size``: parse catalogue ``pack_size`` strings (e.g. "1kg",
  "500ml", "1 piece", "Dozen", "10s") into ``(quantity, unit)``.
* ``pack_to_supported_unit``: normalize a pack unit to the unit vocabulary
  understood by ``app.grocery_understanding.quantity_normalizer``
  (g / kg / ml / l / piece).

Unsupported or incompatible units are surfaced to callers rather than guessed,
so the engine never invents a conversion.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Optional, Tuple

from app.recipe_intelligence.ingredient_identity import (
    UNIT_CATEGORY as IDENTITY_UNIT_CATEGORY,
    normalize_unit as identity_normalize_unit,
    unit_category as identity_unit_category,
)

# ---------------------------------------------------------------------------
# Conversion factors to base units per category
# ---------------------------------------------------------------------------

# Mass -> grams
MASS_TO_GRAM: dict[str, Decimal] = {
    "g": Decimal("1"),
    "gram": Decimal("1"),
    "grams": Decimal("1"),
    "kg": Decimal("1000"),
    "kilogram": Decimal("1000"),
    "kilograms": Decimal("1000"),
}

# Volume -> millilitres
VOLUME_TO_ML: dict[str, Decimal] = {
    "ml": Decimal("1"),
    "milliliter": Decimal("1"),
    "milliliters": Decimal("1"),
    "millilitre": Decimal("1"),
    "millilitres": Decimal("1"),
    "l": Decimal("1000"),
    "liter": Decimal("1000"),
    "liters": Decimal("1000"),
    "litre": Decimal("1000"),
    "litres": Decimal("1000"),
}

# Count -> pieces
COUNT_TO_PIECE: dict[str, Decimal] = {
    "pcs": Decimal("1"),
    "piece": Decimal("1"),
    "pieces": Decimal("1"),
    "count": Decimal("1"),
    "roll": Decimal("1"),
    "rolls": Decimal("1"),
    "pack": Decimal("1"),
    "packs": Decimal("1"),
}

# Spice/volume -> teaspoons (kept distinct from ml; tbsp/pinch are not ml)
SPICE_TO_TSP: dict[str, Decimal] = {
    "tsp": Decimal("1"),
    "tspn": Decimal("1"),
    "teaspoon": Decimal("1"),
    "teaspoons": Decimal("1"),
    "tbsp": Decimal("3"),
    "tablespoon": Decimal("3"),
    "tablespoons": Decimal("3"),
    "tbs": Decimal("3"),
    "pinch": Decimal("0.25"),
}

_CATEGORY_TABLE: dict[str, dict[str, Decimal]] = {
    "mass": MASS_TO_GRAM,
    "volume": VOLUME_TO_ML,
    "count": COUNT_TO_PIECE,
    "spice": SPICE_TO_TSP,
}

_BASE_UNIT_BY_CATEGORY: dict[str, str] = {
    "mass": "g",
    "volume": "ml",
    "count": "piece",
    "spice": "tsp",
}

# Base unit vocabulary understood by quantity_normalizer.UNIT_CONVERSIONS.
_SUPPORTED_PACK_UNITS = {"g", "kg", "ml", "l", "piece"}


def unit_category(unit: str) -> Optional[str]:
    """Return the measurement category for a unit, or None if unknown.

    Reuses the ingredient-identity category table for canonical units and
    extends it with common variants (plural, rolls/packs, tsp variants).
    """
    normalized = identity_normalize_unit(unit)
    category = IDENTITY_UNIT_CATEGORY.get(normalized)
    if category is not None:
        return category

    # Extend for variants not covered by ingredient_identity.
    lowered = str(unit).strip().lower()
    if lowered in COUNT_TO_PIECE:
        return "count"
    if lowered in SPICE_TO_TSP:
        return "spice"
    if lowered in MASS_TO_GRAM:
        return "mass"
    if lowered in VOLUME_TO_ML:
        return "volume"
    return None


def base_unit_for_category(category: str) -> str:
    """Return the canonical base unit for a measurement category."""
    return _BASE_UNIT_BY_CATEGORY.get(category, category)


def _factor_to_base(unit: str, category: str) -> Decimal:
    table = _CATEGORY_TABLE[category]
    try:
        return table[identity_normalize_unit(unit)]
    except KeyError:
        raise ValueError(f"Unsupported {category} unit: {unit}")


def convert_quantity(quantity: Decimal, from_unit: str, to_unit: str) -> Decimal:
    """Convert ``quantity`` between two units in the same category.

    Raises ``ValueError`` when units are unsupported or belong to different
    categories. Uses Decimal arithmetic.
    """
    from_category = unit_category(from_unit)
    to_category = unit_category(to_unit)

    if from_category is None:
        raise ValueError(f"Unsupported unit: {from_unit}")
    if to_category is None:
        raise ValueError(f"Unsupported unit: {to_unit}")
    if from_category != to_category:
        raise ValueError(
            f"Incompatible units: {from_unit} and {to_unit} "
            f"(categories: {from_category}, {to_category})"
        )

    amount = Decimal(quantity)
    try:
        if not amount.is_finite():
            raise ValueError("Quantity must be finite")
    except InvalidOperation:
        raise ValueError("Quantity must be a valid number")

    from_factor = _factor_to_base(from_unit, from_category)
    to_factor = _factor_to_base(to_unit, to_category)
    if to_factor == 0:
        raise ValueError("Target unit factor must be non-zero")
    return amount * from_factor / to_factor


def to_base(quantity: Decimal, unit: str) -> Tuple[Decimal, str]:
    """Convert ``quantity`` to the base unit of its category.

    Returns ``(base_quantity, base_unit)``. Raises ``ValueError`` for
    unsupported or non-finite quantities.
    """
    category = unit_category(unit)
    if category is None:
        raise ValueError(f"Unsupported unit: {unit}")
    base = _BASE_UNIT_BY_CATEGORY[category]
    converted = convert_quantity(quantity, unit, base)
    return converted, base


# ---------------------------------------------------------------------------
# Pack-size parsing
# ---------------------------------------------------------------------------

_DOZEN = Decimal("12")


def parse_pack_size(pack_size: Optional[str]) -> Optional[Tuple[Decimal, str]]:
    """Parse a catalogue ``pack_size`` string into ``(quantity, unit)``.

    Returns ``None`` when the pack size is missing, empty, or cannot be
    interpreted (the engine then reports missing pack data rather than
    inventing a size).

    Supported forms include:
      * "1kg", "500g", "1L", "500ml", "20g", "25g", "400g", "1g"
      * "1 piece", "1 roll"  (count)
      * "Dozen" (12 pieces)
      * "10s", "80s", "20s"  (count, trailing-s shorthand)
    """
    if pack_size is None:
        return None
    text = str(pack_size).strip()
    if not text:
        return None

    lowered = text.lower()

    if lowered == "dozen":
        return _DOZEN, "piece"

    # Trailing-s count shorthand: "10s", "80s", "20s"
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*s\b", lowered)
    if match:
        quantity = Decimal(match.group(1))
        if quantity > 0:
            return quantity, "piece"
        return None

    # General "<number> <unit>" or "<number><unit>" form.
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([a-z]+)", lowered)
    if not match:
        return None

    try:
        quantity = Decimal(match.group(1))
    except InvalidOperation:
        return None
    if quantity <= 0:
        return None

    unit_token = match.group(2)
    category = unit_category(unit_token)

    if category == "mass":
        return quantity, ("kg" if identity_normalize_unit(unit_token) == "kg" else "g")
    if category == "volume":
        return quantity, ("l" if identity_normalize_unit(unit_token) == "l" else "ml")
    if category == "count":
        return quantity, "piece"

    # Spice or unknown units are not pack-size representable for catalogue
    # products (products are packaged by mass/volume/count). Do not guess.
    return None


def pack_to_supported_unit(unit: str) -> Optional[str]:
    """Normalize a pack unit to the vocabulary understood by
    ``quantity_normalizer`` (g/kg/ml/l/piece), or None if unsupported."""
    normalized = identity_normalize_unit(unit)
    category = unit_category(unit)
    if category == "mass":
        return "kg" if normalized == "kg" else "g"
    if category == "volume":
        return "l" if normalized == "l" else "ml"
    if category == "count":
        return "piece"
    return None