"""Ingredient identity, normalization, and matching reliability for QuickCart AI.

Provides a single, consistent ingredient-identity strategy shared across the
recipe-to-cart pipeline:

* Stable, deterministic ingredient IDs (name + quantity + unit + position).
* Name normalization: synonyms, singular/plural, basic spelling variations.
* Unit normalization (g/kg, ml/l, pcs) with unit-category compatibility.
* Ingredient-category mapping to prevent incompatible product matches.
* Matching confidence: MATCHED / LOW_CONFIDENCE / UNMATCHED.
* Duplicate ingredient consolidation across recipes.

All operations are deterministic and offline - no LLMs, no external APIs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional
import hashlib
import re

# ---------------------------------------------------------------------------
# Matching confidence thresholds (conservative)
# ---------------------------------------------------------------------------

MATCHED_THRESHOLD: float = 0.60
LOW_CONFIDENCE_THRESHOLD: float = 0.35

MATCHED = "MATCHED"
LOW_CONFIDENCE = "LOW_CONFIDENCE"
UNMATCHED = "UNMATCHED"


# ---------------------------------------------------------------------------
# Unit normalization
# ---------------------------------------------------------------------------

# Variant unit strings -> canonical standard unit
UNIT_NORMALIZATION: dict[str, str] = {
    # Mass
    "g": "g",
    "gram": "g",
    "grams": "g",
    "kg": "kg",
    "kilogram": "kg",
    "kilograms": "kg",
    # Volume
    "ml": "ml",
    "milliliter": "ml",
    "milliliters": "ml",
    "millilitre": "ml",
    "millilitres": "ml",
    "l": "l",
    "liter": "l",
    "liters": "l",
    "litre": "l",
    "litres": "l",
    # Count
    "pcs": "pcs",
    "piece": "pcs",
    "pieces": "pcs",
    "piece(s)": "pcs",
    "count": "pcs",
    # Spice / small volume (kept distinct, not merged with g/ml)
    "tsp": "tsp",
    "tspn": "tsp",
    "teaspoon": "tsp",
    "teaspoons": "tsp",
    "tbsp": "tbsp",
    "tbs": "tbsp",
    "tablespoon": "tbsp",
    "tablespoons": "tbsp",
    "pinch": "pinch",
}

# Canonical unit -> category (for compatibility checks)
UNIT_CATEGORY: dict[str, str] = {
    "g": "mass",
    "kg": "mass",
    "ml": "volume",
    "l": "volume",
    "pcs": "count",
    "tsp": "spice",
    "tbsp": "spice",
    "pinch": "spice",
}


def normalize_unit(unit: str) -> str:
    """Map a unit variant to its canonical standard unit.

    Unknown units are returned lowercased and stripped unchanged.
    """
    return UNIT_NORMALIZATION.get(str(unit).strip().lower(), str(unit).strip().lower())


def unit_category(unit: str) -> Optional[str]:
    """Return the category of a normalized unit, or None if unknown."""
    return UNIT_CATEGORY.get(normalize_unit(unit))


def is_unit_compatible(unit_a: str, unit_b: str) -> bool:
    """Return True if two units belong to the same measurable category."""
    cat_a = unit_category(unit_a)
    cat_b = unit_category(unit_b)
    if cat_a is None or cat_b is None:
        return False
    return cat_a == cat_b


# ---------------------------------------------------------------------------
# Name normalization (synonyms, singular/plural, spelling)
# ---------------------------------------------------------------------------

# Canonical ingredient name -> grocery category (for compatibility filtering)
INGREDIENT_CATEGORIES: dict[str, str] = {
    # Vegetables
    "onions": "vegetables",
    "onion": "vegetables",
    "potatoes": "vegetables",
    "potato": "vegetables",
    "tomatoes": "vegetables",
    "tomato": "vegetables",
    "carrots": "vegetables",
    "carrot": "vegetables",
    "peas": "vegetables",
    "green peas": "vegetables",
    "beans": "vegetables",
    "green beans": "vegetables",
    "ginger": "vegetables",
    "garlic": "vegetables",
    "green chilies": "vegetables",
    "green chili": "vegetables",
    "chilies": "vegetables",
    "chili": "vegetables",
    "dried red chilies": "vegetables",
    "red chilies": "vegetables",
    "mint": "vegetables",
    "coriander": "vegetables",
    "fresh coriander": "vegetables",
    "coriander leaves": "vegetables",
    "curry leaves": "vegetables",
    "spinach": "vegetables",
    "palak": "vegetables",
    "cauliflower": "vegetables",
    "cabbage": "vegetables",
    "capsicum": "vegetables",
    "green bell pepper": "vegetables",
    "drumsticks": "vegetables",
    "fresh spinach": "vegetables",
    # Grains
    "rice": "grains",
    "basmati rice": "grains",
    "sona masuri rice": "grains",
    "white rice": "grains",
    "idli rice": "grains",
    "raw rice": "grains",
    "wheat flour": "grains",
    "atta": "grains",
    "whole wheat flour": "grains",
    "maida": "grains",
    "rice flour": "grains",
    "poha": "grains",
    "flattened rice": "grains",
    "dalia": "grains",
    "rava": "grains",
    "semolina": "grains",
    "ragi flour": "grains",
    "finger millet": "grains",
    # Pulses
    "toor dal": "pulses",
    "pigeon pea": "pulses",
    "arhar dal": "pulses",
    "moong dal": "pulses",
    "masoor dal": "pulses",
    "chana dal": "pulses",
    "roasted chana dal": "pulses",
    "urad dal": "pulses",
    "rajma": "pulses",
    "kidney beans": "pulses",
    "kabuli chana": "pulses",
    "chickpeas": "pulses",
    "besan": "pulses",
    "gram flour": "pulses",
    # Dairy
    "paneer": "dairy",
    "milk": "dairy",
    "yogurt": "dairy",
    "curd": "dairy",
    "cream": "dairy",
    "fresh cream": "dairy",
    "butter": "dairy",
    "ghee": "dairy",
    "cheese": "dairy",
    "buttermilk": "dairy",
    "coconut milk": "dairy",
    # Oils & fats
    "oil": "oils",
    "cooking oil": "oils",
    "mustard oil": "oils",
    "groundnut oil": "oils",
    "sunflower oil": "oils",
    "coconut oil": "oils",
    "mustard seeds": "oils",
    # Spices
    "salt": {"essentials", "spices"},
    "turmeric": "spices",
    "turmeric powder": "spices",
    "red chili powder": "spices",
    "chili powder": "spices",
    "coriander powder": "spices",
    "cumin seeds": "spices",
    "cumin": "spices",
    "mustard seeds": "spices",
    "garam masala": "spices",
    "biriyani masala": "spices",
    "asafoetida": "spices",
    "hing": "spices",
    "fenugreek seeds": "spices",
    "methi": "spices",
    "bay leaves": "spices",
    "cinnamon": "spices",
    "cardamom": "spices",
    "cloves": "spices",
    "black pepper": "spices",
    "pepper": "spices",
    "saffron": "spices",
    "kasuri methi": "spices",
    "amchoor": "spices",
    "dry mango powder": "spices",
    "sambar powder": "spices",
    "rasam powder": "spices",
    "poppy seeds": "spices",
    "fennel seeds": "spices",
    "chole masala": "spices",
    "pav bhaji masala": "spices",
    "bisi bele bath masala": "spices",
    # Protein
    "chicken": "meat",
    "chicken pieces": "meat",
    "mutton": "meat",
    "fish": "meat",
    "eggs": "protein",
    # Nuts
    "cashews": "nuts",
    "cashew": "nuts",
    "peanuts": "nuts",
    "peanut": "nuts",
    # Beverages
    "water": "beverages",
    "drinking water": "beverages",
    "tea leaves": "beverages",
    "tea bag": "beverages",
    # Bakery
    "bread": "bakery",
    "pav": "bakery",
    "buns": "bakery",
    # Fruits / condiments
    "lemon": "fruits",
    "lime": "fruits",
    "coconut": "fruits",
    "tamarind": "fruits",
    "pomegranate seeds": "fruits",
    "sugar": "essentials",
    "jaggery": "essentials",
    "vinegar": "essentials",
    "baking soda": "essentials",
}

# Variant ingredient name -> canonical ingredient name
INGREDIENT_SYNONYMS: dict[str, str] = {
    # Vegetables - plurals and spelling
    "onions": "onion",
    "potatoes": "potato",
    "tomatoes": "tomato",
    "carrots": "carrot",
    "green peas": "peas",
    "green beans": "beans",
    "green chilies": "chili",
    "green chili": "chili",
    "chilies": "chili",
    "dried red chilies": "red chili",
    "red chilies": "red chili",
    "fresh coriander": "coriander",
    "coriander leaves": "coriander",
    "fresh spinach": "spinach",
    "palak": "spinach",
    "green bell pepper": "capsicum",
    # Grains
    "basmati rice": "rice",
    "sona masuri rice": "rice",
    "white rice": "rice",
    "idli rice": "rice",
    "raw rice": "rice",
    "whole wheat flour": "atta",
    "wheat flour": "atta",
    "flattened rice": "poha",
    "finger millet": "ragi flour",
    # Pulses
    "arhar dal": "toor dal",
    "pigeon pea": "toor dal",
    "roasted chana dal": "chana dal",
    "kidney beans": "rajma",
    "kabuli chana": "chickpeas",
    "chickpeas": "chickpea",
    "gram flour": "besan",
    # Dairy
    "curd": "yogurt",
    "fresh cream": "cream",
    "coconut milk": "coconut milk",
    # Oils
    "cooking oil": "oil",
    "mustard oil": "mustard oil",
    "groundnut oil": "groundnut oil",
    "sunflower oil": "sunflower oil",
    "coconut oil": "coconut oil",
    # Spices
    "red chili powder": "chili powder",
    "turmeric powder": "turmeric",
    "coriander powder": "coriander",
    "black pepper": "pepper",
    "dry mango powder": "amchoor",
    "fenugreek seeds": "methi",
    "methi": "kasuri methi",
    # Grains flours
    "rice flour": "rice flour",
    # Nuts
    "cashew": "cashews",
    "peanut": "peanuts",
    # Parenthetical alternative capture (first token wins)
    "rava": "semolina",
    "sooji": "semolina",
}


def _strip_parentheticals(name: str) -> str:
    """Remove parenthetical alternative spellings, keeping the primary name."""
    name = re.sub(r"\s*\([^)]*\)", "", name)
    return name.strip()


def _collapse_whitespace(name: str) -> str:
    return re.sub(r"\s+", " ", name).strip()


def normalize_ingredient_name(name: str) -> str:
    """Normalize an ingredient name to a canonical form.

    Steps:
    1. Lowercase and strip.
    2. Remove parenthetical alternatives (e.g. "Semolina (rava/sooji)" -> "semolina").
    3. Apply synonym mapping (e.g. "onions" -> "onion", "curd" -> "yogurt").
    4. Collapse internal whitespace.
    """
    if not name:
        return ""
    normalized = str(name).strip().lower()
    normalized = _strip_parentheticals(normalized)
    normalized = INGREDIENT_SYNONYMS.get(normalized, normalized)
    normalized = _collapse_whitespace(normalized)
    return normalized


def get_ingredient_category(name: str) -> Optional[str]:
    """Return the primary grocery category for an ingredient name, or None if unmapped.

    When an ingredient maps to multiple categories, the first (sorted) one is
    returned as the primary category for display.
    """
    canonical = normalize_ingredient_name(name)
    categories = INGREDIENT_CATEGORIES.get(canonical)
    if not categories:
        return None
    if isinstance(categories, str):
        return categories
    return sorted(categories)[0]


def get_ingredient_categories(name: str) -> set[str]:
    """Return the full set of allowed grocery categories for an ingredient."""
    canonical = normalize_ingredient_name(name)
    categories = INGREDIENT_CATEGORIES.get(canonical)
    if not categories:
        return set()
    if isinstance(categories, str):
        return {categories}
    return set(categories)


# ---------------------------------------------------------------------------
# Stable, deterministic ingredient identity
# ---------------------------------------------------------------------------

def generate_ingredient_id(name: str, quantity: Any, unit: str, index: int = 0) -> str:
    """Generate a stable, deterministic ingredient ID.

    The ID is derived from the canonical name, quantity, canonical unit, and
    position within the recipe so the same ingredient always yields the same ID
    across runs and across recipes.
    """
    canonical_name = normalize_ingredient_name(name)
    canonical_unit = normalize_unit(unit)
    key = f"{canonical_name}|{quantity}|{canonical_unit}|{index}"
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------------------
# Matching result
# ---------------------------------------------------------------------------


@dataclass
class IngredientMatch:
    """Result of matching a single ingredient to catalogue products."""

    status: str  # MATCHED | LOW_CONFIDENCE | UNMATCHED
    product: Optional[dict]
    score: float
    explanation: str
    matching_method: str


def _category_compatible(ingredient_name: str, product: dict) -> bool:
    """Return True if the product's category is allowed for the ingredient."""
    ingredient_categories = get_ingredient_categories(ingredient_name)
    product_category = str(product.get("category", "") or "").lower()
    if not ingredient_categories or not product_category:
        return True  # unmapped ingredients fall back to allowing all
    # Loose cross-category allowance between vegetables and spices (herbs/spices
    # are often stocked alongside fresh vegetables).
    if product_category in {"vegetables", "spices"} and ingredient_categories & {"vegetables", "spices"}:
        return True
    return product_category in ingredient_categories


def match_ingredient(
    ingredient_name: str,
    matches: list[dict],
) -> IngredientMatch:
    """Match an ingredient against ranked catalogue matches.

    Returns an IngredientMatch with a conservative confidence status:
    * MATCHED   - top category-compatible match score >= MATCHED_THRESHOLD
    * LOW_CONFIDENCE - top compatible score >= LOW_CONFIDENCE_THRESHOLD
    * UNMATCHED - no compatible match, or score below low-confidence threshold

    Incompatible category products are never forced as a match.
    """
    compatible_matches = [
        m for m in matches if _category_compatible(ingredient_name, m["product"])
    ]

    if not compatible_matches:
        return IngredientMatch(
            status=UNMATCHED,
            product=None,
            score=0.0,
            explanation="No category-compatible product found in catalogue",
            matching_method="none",
        )

    top = compatible_matches[0]
    score = float(top.get("ranking_score", 0.0))

    product_to_return: Optional[dict] = None
    if score >= MATCHED_THRESHOLD:
        status = MATCHED
        product_to_return = top["product"]
    elif score >= LOW_CONFIDENCE_THRESHOLD:
        status = LOW_CONFIDENCE
        product_to_return = top["product"]
    else:
        status = UNMATCHED

    product = product_to_return
    return IngredientMatch(
        status=status,
        product=product,
        score=score,
        explanation=top.get("match_explanation", "") if top else "",
        matching_method=top.get("matching_method", "none") if top else "none",
    )


# ---------------------------------------------------------------------------
# Duplicate ingredient consolidation
# ---------------------------------------------------------------------------


def consolidate_ingredients(ingredients: list[dict]) -> list[dict]:
    """Consolidate duplicate ingredients across a recipe.

    Ingredients are considered duplicates when they share the same canonical
    name and canonical unit. Quantities are summed. Duplicate entries with
    incompatible units are kept separate (never merged across units).

    The first occurrence's metadata (optional flag, servings) is preserved.
    """
    merged: dict[str, dict] = {}
    order: list[str] = []

    for index, ing in enumerate(ingredients):
        name = str(ing.get("name", "")).strip()
        unit = str(ing.get("unit", "")).strip()
        canonical_name = normalize_ingredient_name(name)
        canonical_unit = normalize_unit(unit)
        key = f"{canonical_name}|{canonical_unit}"

        if key not in merged:
            merged[key] = dict(ing)
            merged[key]["name"] = name
            merged[key]["unit"] = unit
            merged[key]["canonical_name"] = canonical_name
            merged[key]["canonical_unit"] = canonical_unit
            merged[key]["_orig_quantity"] = ing.get("quantity", 0)
            order.append(key)
        else:
            existing = merged[key]
            existing_qty = existing.get("_orig_quantity", existing.get("quantity", 0))
            new_qty = ing.get("quantity", 0)
            try:
                combined = float(existing_qty) + float(new_qty)
            except (TypeError, ValueError):
                combined = existing_qty
            existing["quantity"] = combined
            existing["_orig_quantity"] = combined
            existing["_consolidated_from"] = existing.get("_consolidated_from", 1) + 1

    result = []
    for key in order:
        ing = merged[key]
        ing.pop("_orig_quantity", None)
        result.append(ing)

    return result


def scale_and_consolidate_recipe_ingredients(
    recipe: dict[str, Any],
    requested_servings: int,
    include_optional: bool = True,
) -> list[dict[str, Any]]:
    """Scale a recipe's ingredients, assign stable IDs, and consolidate duplicates.

    Thin wrapper around ``recipe_database.scale_recipe_ingredients`` that:
    * ensures every ingredient has a stable ``id``,
    * normalizes name and unit,
    * consolidates duplicate ingredients (same canonical name + unit).

    Returns the consolidated, scaled ingredient list.
    """
    from app.recipe_intelligence.recipe_database import (
        scale_recipe_ingredients as _db_scale,
    )

    scaled = _db_scale(recipe, requested_servings)

    if not include_optional:
        optional_set = {
            str(o).lower() for o in recipe.get("optional_ingredients", [])
        }
        scaled = [
            ing for ing in scaled
            if str(ing.get("name", "")).lower() not in optional_set
        ]

    # Assign stable IDs and normalize fields
    for index, ing in enumerate(scaled):
        name = str(ing.get("name", ""))
        unit = str(ing.get("unit", ""))
        qty = ing.get("quantity", 0)
        ing["id"] = generate_ingredient_id(name, qty, unit, index)
        ing["normalized_name"] = normalize_ingredient_name(name)
        ing["normalized_unit"] = normalize_unit(unit)
        ing["category"] = get_ingredient_category(name)

    consolidated = consolidate_ingredients(scaled)

    # Re-stabilize IDs after consolidation (position may have changed)
    for index, ing in enumerate(consolidated):
        ing["id"] = generate_ingredient_id(
            str(ing.get("name", "")),
            ing.get("quantity", 0),
            str(ing.get("unit", "")),
            index,
        )

    return consolidated
