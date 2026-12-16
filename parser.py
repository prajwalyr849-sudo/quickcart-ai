"""
parser.py - Core Natural Language & Recipe Input Parser for QUICKCART AI.

This module implements the Input Intelligence engine without any web-framework
dependencies so it can be reused directly in FastAPI, CLI scripts, or tests.

Responsibilities:
1. Detect whether user input is a grocery list or a recipe-based request.
2. Parse natural language quantities (integers, decimals, fractions, number words).
3. Normalize measurement units (e.g., 'litres' -> 'liter', 'gms' -> 'g').
4. Expand known recipes (scaled by servings) or parse pasted recipe ingredient lists.
5. Return a validated `ParsedGroceryResponse` Pydantic object.
"""

import re
from typing import Dict, List, Optional, Tuple

from schemas import GroceryItem, InputType, ParsedGroceryResponse, RecipeInfo

# ---------------------------------------------------------------------------
# 1. Lookup Tables (Number Words, Unit Aliases, Built-in Recipe Catalog)
# ---------------------------------------------------------------------------

# Multi-word expressions must be checked before single-word expressions.
WORD_NUMBERS: Dict[str, float] = {
    "half a": 0.5,
    "half an": 0.5,
    "a half": 0.5,
    "quarter of a": 0.25,
    "a quarter": 0.25,
    "one": 1.0,
    "two": 2.0,
    "three": 3.0,
    "four": 4.0,
    "five": 5.0,
    "six": 6.0,
    "seven": 7.0,
    "eight": 8.0,
    "nine": 9.0,
    "ten": 10.0,
    "eleven": 11.0,
    "twelve": 12.0,
    "half": 0.5,
    "quarter": 0.25,
    "a": 1.0,
    "an": 1.0,
}

# Maps common unit variations and plurals to a canonical unit name.
UNIT_ALIASES: Dict[str, str] = {
    # Weight
    "kg": "kg",
    "kgs": "kg",
    "kilo": "kg",
    "kilos": "kg",
    "kilogram": "kg",
    "kilograms": "kg",
    "g": "g",
    "gm": "g",
    "gms": "g",
    "gram": "g",
    "grams": "g",
    "mg": "mg",
    "milligram": "mg",
    "milligrams": "mg",
    "lb": "lb",
    "lbs": "lb",
    "pound": "lb",
    "pounds": "lb",
    "oz": "oz",
    "ounce": "oz",
    "ounces": "oz",
    # Volume
    "l": "liter",
    "lt": "liter",
    "ltr": "liter",
    "ltrs": "liter",
    "liter": "liter",
    "liters": "liter",
    "litre": "liter",
    "litres": "liter",
    "ml": "ml",
    "milliliter": "ml",
    "milliliters": "ml",
    "millilitre": "ml",
    "millilitres": "ml",
    "cup": "cup",
    "cups": "cup",
    "tbsp": "tbsp",
    "tablespoon": "tbsp",
    "tablespoons": "tbsp",
    "tsp": "tsp",
    "teaspoon": "tsp",
    "teaspoons": "tsp",
    # Packaging & Count
    "packet": "packet",
    "packets": "packet",
    "pack": "packet",
    "packs": "packet",
    "pkt": "packet",
    "pkts": "packet",
    "pouch": "packet",
    "pouches": "packet",
    "sachet": "packet",
    "sachets": "packet",
    "bottle": "bottle",
    "bottles": "bottle",
    "btl": "bottle",
    "btls": "bottle",
    "can": "can",
    "cans": "can",
    "tin": "can",
    "tins": "can",
    "jar": "jar",
    "jars": "jar",
    "box": "box",
    "boxes": "box",
    "carton": "box",
    "cartons": "box",
    "bag": "bag",
    "bags": "bag",
    "loaf": "loaf",
    "loaves": "loaf",
    "dozen": "dozen",
    "dozens": "dozen",
    "doz": "dozen",
    "piece": "piece",
    "pieces": "piece",
    "pc": "piece",
    "pcs": "piece",
    "unit": "piece",
    "units": "piece",
    "bunch": "bunch",
    "bunches": "bunch",
    "clove": "clove",
    "cloves": "clove",
    "slice": "slice",
    "slices": "slice",
    "pinch": "pinch",
    "pinches": "pinch",
    "bar": "bar",
    "bars": "bar",
    "roll": "roll",
    "rolls": "roll",
    "head": "head",
    "heads": "head",
    "stick": "stick",
    "sticks": "stick",
}

# Pre-build regex patterns sorted longest-first so 'milliliters' matches before 'l'.
_SORTED_UNITS = sorted(UNIT_ALIASES.keys(), key=len, reverse=True)
_UNIT_PATTERN = "|".join(re.escape(u) for u in _SORTED_UNITS)
_ATTACHED_UNIT_RE = re.compile(rf"(?<=\d)({_UNIT_PATTERN})\b", flags=re.IGNORECASE)

_SORTED_WORD_NUMS = sorted(WORD_NUMBERS.keys(), key=len, reverse=True)
_WORD_NUM_PATTERN = "|".join(re.escape(w) for w in _SORTED_WORD_NUMS)

# Phrases that use "and" as part of a single product name instead of a list separator.
COMPOUND_AND_PRODUCTS = (
    "mac and cheese",
    "macaroni and cheese",
    "salt and pepper",
    "peanut butter and jelly",
)

# Leading conversational filler phrases in grocery requests.
LEADING_FILLER_RE = re.compile(
    r"^(?:"
    r"please\s+|kindly\s+|can you\s+|could you\s+|i\s+would\s+like\s+to\s+|"
    r"i\s+want\s+to\s+|i\s+need\s+to\s+|i\s+need\s+|i\s+want\s+|we\s+need\s+|"
    r"make\s+sure\s+to\s+|don't\s+forget\s+to\s+|"
    r"add\s+|buy\s+|get\s+me\s+|get\s+|order\s+|bring\s+|grab\s+|pick\s+up\s+"
    r")+",
    flags=re.IGNORECASE,
)

# Built-in recipe catalog for recipe-based grocery expansion.
# Each recipe specifies base_servings and base ingredient quantities.
RECIPE_CATALOG: Dict[str, dict] = {
    "pasta": {
        "base_servings": 2,
        "aliases": ["pasta", "tomato pasta", "penne pasta", "red sauce pasta"],
        "ingredients": [
            {"name": "penne pasta", "quantity": 200, "unit": "g"},
            {"name": "tomatoes", "quantity": 3, "unit": "piece"},
            {"name": "garlic", "quantity": 4, "unit": "clove"},
            {"name": "olive oil", "quantity": 2, "unit": "tbsp"},
            {"name": "onion", "quantity": 1, "unit": "piece"},
            {"name": "cheese", "quantity": 50, "unit": "g"},
        ],
    },
    "omelette": {
        "base_servings": 1,
        "aliases": ["omelette", "omelet", "egg omelette", "masala omelette"],
        "ingredients": [
            {"name": "eggs", "quantity": 2, "unit": "piece"},
            {"name": "onion", "quantity": 1, "unit": "piece"},
            {"name": "tomato", "quantity": 1, "unit": "piece"},
            {"name": "butter", "quantity": 1, "unit": "tbsp"},
            {"name": "milk", "quantity": 2, "unit": "tbsp"},
        ],
    },
    "paneer butter masala": {
        "base_servings": 2,
        "aliases": ["paneer butter masala", "paneer masala", "butter paneer"],
        "ingredients": [
            {"name": "paneer", "quantity": 250, "unit": "g"},
            {"name": "tomatoes", "quantity": 4, "unit": "piece"},
            {"name": "onions", "quantity": 2, "unit": "piece"},
            {"name": "butter", "quantity": 2, "unit": "tbsp"},
            {"name": "fresh cream", "quantity": 50, "unit": "ml"},
            {"name": "ginger garlic paste", "quantity": 1, "unit": "tbsp"},
        ],
    },
    "vegetable fried rice": {
        "base_servings": 2,
        "aliases": ["vegetable fried rice", "veg fried rice", "fried rice"],
        "ingredients": [
            {"name": "basmati rice", "quantity": 1, "unit": "cup"},
            {"name": "carrot", "quantity": 1, "unit": "piece"},
            {"name": "capsicum", "quantity": 1, "unit": "piece"},
            {"name": "green peas", "quantity": 100, "unit": "g"},
            {"name": "soy sauce", "quantity": 2, "unit": "tbsp"},
            {"name": "cooking oil", "quantity": 2, "unit": "tbsp"},
        ],
    },
    "pancakes": {
        "base_servings": 2,
        "aliases": ["pancakes", "pancake"],
        "ingredients": [
            {"name": "all purpose flour", "quantity": 1, "unit": "cup"},
            {"name": "milk", "quantity": 1, "unit": "cup"},
            {"name": "egg", "quantity": 1, "unit": "piece"},
            {"name": "butter", "quantity": 2, "unit": "tbsp"},
            {"name": "sugar", "quantity": 2, "unit": "tbsp"},
            {"name": "baking powder", "quantity": 1, "unit": "tsp"},
        ],
    },
    "masala chai": {
        "base_servings": 2,
        "aliases": ["masala chai", "chai", "tea", "indian tea"],
        "ingredients": [
            {"name": "milk", "quantity": 250, "unit": "ml"},
            {"name": "tea leaves", "quantity": 2, "unit": "tsp"},
            {"name": "sugar", "quantity": 2, "unit": "tsp"},
            {"name": "ginger", "quantity": 1, "unit": "piece"},
            {"name": "cardamom pods", "quantity": 2, "unit": "piece"},
        ],
    },
    "veg sandwich": {
        "base_servings": 2,
        "aliases": ["veg sandwich", "vegetable sandwich", "sandwich"],
        "ingredients": [
            {"name": "bread", "quantity": 4, "unit": "slice"},
            {"name": "butter", "quantity": 2, "unit": "tbsp"},
            {"name": "tomato", "quantity": 1, "unit": "piece"},
            {"name": "cucumber", "quantity": 1, "unit": "piece"},
            {"name": "cheese", "quantity": 2, "unit": "slice"},
        ],
    },
}


# ---------------------------------------------------------------------------
# 2. Helper Functions for Text Cleaning and Item Extraction
# ---------------------------------------------------------------------------


def separate_attached_units(text: str) -> str:
    """Insert a space between digits and known units (e.g., '500g' -> '500 g')."""
    return _ATTACHED_UNIT_RE.sub(r" \1", text)


def _extract_leading_quantity(text: str) -> Tuple[float, str, bool]:
    """
    Extract a numeric quantity from the start of `text`.

    Returns:
        (quantity, remaining_text, found_explicit_quantity)
    """
    s = text.strip()

    # 1. Mixed fraction: e.g. "1 1/2 cups flour"
    mixed_match = re.match(r"^(\d+)\s+(\d+)/(\d+)\b\s*(.*)$", s)
    if mixed_match:
        whole = int(mixed_match.group(1))
        num = int(mixed_match.group(2))
        den = int(mixed_match.group(3))
        if den != 0:
            return whole + (num / den), mixed_match.group(4).strip(), True

    # 2. Simple fraction: e.g. "1/2 kg onions"
    frac_match = re.match(r"^(\d+)/(\d+)\b\s*(.*)$", s)
    if frac_match:
        num = int(frac_match.group(1))
        den = int(frac_match.group(2))
        if den != 0:
            return num / den, frac_match.group(3).strip(), True

    # 3. Decimal or integer: e.g. "2.5 liters milk" or "3 apples"
    num_match = re.match(r"^(\d+(?:\.\d+)?)\b\s*(.*)$", s)
    if num_match:
        qty = float(num_match.group(1))
        if qty > 0:
            return qty, num_match.group(2).strip(), True

    # 4. Word numbers: e.g. "two packets of maggi", "half a kg onions", "a loaf of bread"
    word_match = re.match(rf"^({_WORD_NUM_PATTERN})\b\s*(.*)$", s, flags=re.IGNORECASE)
    if word_match:
        word = word_match.group(1).lower()
        remainder = word_match.group(2).strip()
        if remainder:  # Guard against consuming an entire 1-word item
            return WORD_NUMBERS[word], remainder, True

    return 1.0, s, False


def _extract_leading_unit(text: str) -> Tuple[Optional[str], str]:
    """
    Extract a recognized measurement unit from the start of `text`.

    Only extracts the unit if product words still follow it so that a product
    name is never swallowed completely as a unit.
    """
    s = text.strip()
    unit_match = re.match(rf"^({_UNIT_PATTERN})\b\s*(.*)$", s, flags=re.IGNORECASE)
    if not unit_match:
        return None, s

    raw_unit = unit_match.group(1).lower()
    remainder = unit_match.group(2).strip()

    # Strip connector word "of" right after the unit (e.g., "liters of milk" -> "milk")
    remainder_after_of = re.sub(r"^of\b\s*", "", remainder, flags=re.IGNORECASE).strip()
    if not remainder_after_of:
        return None, s

    return UNIT_ALIASES[raw_unit], remainder_after_of


def parse_single_item(phrase: str) -> Optional[GroceryItem]:
    """
    Parse one natural-language grocery item clause into a `GroceryItem`.

    Examples:
        "2 liters of milk" -> GroceryItem(name="milk", quantity=2.0, unit="liter")
        "500g paneer"      -> GroceryItem(name="paneer", quantity=500.0, unit="g")
        "a loaf of bread"  -> GroceryItem(name="bread", quantity=1.0, unit="loaf")
        "butter"           -> GroceryItem(name="butter", quantity=1.0, unit=None)
    """
    original = phrase.strip()
    if not original:
        return None

    # Clean bullet points, numbering (e.g., "1. ", "- "), and trailing punctuation.
    # Require whitespace after numbered bullets ("1. ") so decimals like "1.5" are preserved.
    cleaned = re.sub(r"^(?:[-*•]+\s*|\d+[.)]\s+)", "", original)
    cleaned = LEADING_FILLER_RE.sub("", cleaned).strip()
    cleaned = re.sub(r"\b(?:please|thanks|thank you)\b[.!]*$", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = cleaned.strip(" .,!?;:")
    if not cleaned:
        return None

    # Separate attached units ("500g" -> "500 g")
    normalized = separate_attached_units(cleaned)

    # Extract quantity, then unit, then remaining product name
    quantity, remainder, _ = _extract_leading_quantity(normalized)
    unit, product_name = _extract_leading_unit(remainder)

    # Remove leftover leading "of" or "some" (e.g., "2 of apples" / "some milk")
    product_name = re.sub(r"^(?:of|some)\b\s*", "", product_name, flags=re.IGNORECASE).strip()
    product_name = product_name.strip(" .,!?;:")

    if not product_name:
        return None

    return GroceryItem(
        name=product_name,
        quantity=quantity,
        unit=unit,
        raw_text=original,
    )


def split_grocery_clauses(text: str) -> List[str]:
    """
    Split a multi-item grocery request into individual item phrases.

    Protects known compound product names like 'mac and cheese' from splitting on 'and'.
    """
    cleaned = LEADING_FILLER_RE.sub("", text.strip())

    # Temporarily mask compound "and" product names
    placeholders: Dict[str, str] = {}
    masked = cleaned
    for idx, phrase in enumerate(COMPOUND_AND_PRODUCTS):
        token = f"__COMPOUND_{idx}__"
        pattern = re.compile(re.escape(phrase), flags=re.IGNORECASE)
        if pattern.search(masked):
            masked = pattern.sub(token, masked)
            placeholders[token] = phrase

    # Normalize separators (newlines, semicolons, commas, 'and', '&', 'plus')
    masked = re.sub(r"[\r\n;]+", "|", masked)
    masked = re.sub(r"\s*,\s*(?:and|&)?\s*", "|", masked, flags=re.IGNORECASE)
    masked = re.sub(r"\s+(?:and|&|plus)\s+", "|", masked, flags=re.IGNORECASE)

    clauses: List[str] = []
    for part in masked.split("|"):
        restored = part
        for token, original_phrase in placeholders.items():
            restored = restored.replace(token, original_phrase)
        restored = restored.strip()
        if restored:
            clauses.append(restored)

    return clauses


def merge_duplicate_items(items: List[GroceryItem]) -> List[GroceryItem]:
    """
    Combine items that share the exact same normalized `(name, unit)` pair.

    Preserves the order of first appearance.
    """
    merged: Dict[Tuple[str, Optional[str]], GroceryItem] = {}
    for item in items:
        key = (item.name, item.unit)
        if key in merged:
            existing = merged[key]
            existing.quantity = round(existing.quantity + item.quantity, 3)
            if existing.raw_text and item.raw_text and item.raw_text != existing.raw_text:
                existing.raw_text = f"{existing.raw_text}; {item.raw_text}"
        else:
            merged[key] = item.model_copy()
    return list(merged.values())


# ---------------------------------------------------------------------------
# 3. Recipe Detection and Expansion
# ---------------------------------------------------------------------------


def _extract_servings(text: str) -> Tuple[Optional[int], str]:
    """
    Extract a serving count from phrases like 'for 4 people' or '(3 servings)'.

    Returns:
        (servings_or_none, text_without_servings_phrase)
    """
    patterns = [
        r"\bfor\s+(\d+)\s+(?:people|persons|servings|guests|plates|members|pax)\b",
        r"\bfor\s+(\d+)\b",
        r"\(?(\d+)\s+(?:servings|people|persons)\)?",
        r"\bserves\s+(\d+)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            servings = max(1, int(match.group(1)))
            cleaned = (text[: match.start()] + " " + text[match.end() :]).strip()
            return servings, " ".join(cleaned.split())
    return None, text


def _find_recipe_in_catalog(dish_query: str) -> Optional[Tuple[str, dict]]:
    """Look up a dish name in `RECIPE_CATALOG` using exact or substring alias matching."""
    normalized = " ".join(dish_query.lower().strip(" .,!?:;").split())
    if not normalized:
        return None

    # First pass: exact alias match
    for recipe_name, data in RECIPE_CATALOG.items():
        if normalized in data["aliases"]:
            return recipe_name, data

    # Second pass: longest alias contained in the query
    best_match: Optional[Tuple[int, str, dict]] = None
    for recipe_name, data in RECIPE_CATALOG.items():
        for alias in data["aliases"]:
            if re.search(rf"\b{re.escape(alias)}\b", normalized):
                if best_match is None or len(alias) > best_match[0]:
                    best_match = (len(alias), recipe_name, data)

    if best_match:
        return best_match[1], best_match[2]
    return None


def _try_parse_pasted_recipe(text: str) -> Optional[ParsedGroceryResponse]:
    """
    Parse user-provided recipe text containing explicit ingredients.

    Supports formats like:
        "Recipe: Pasta (4 servings)\n- 200g pasta\n- 3 tomatoes"
        "Ingredients for stir fry: 2 carrots, 1 capsicum, 2 tbsp soy sauce"
    """
    stripped = text.strip()

    # Check inline header with colon followed by ingredients on same line or next lines
    header_match = re.match(
        r"^(?:recipe|ingredients(?:\s+for)?|to\s+make|for\s+making)\s*[:\-]\s*(.+?)(?:\n|:)(.+)$",
        stripped,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if header_match:
        raw_title = header_match.group(1).strip()
        ingredients_body = header_match.group(2).strip()
    else:
        # Check "Recipe for <dish>: <item1>, <item2>..." or "Ingredients for <dish>: ..."
        inline_match = re.match(
            r"^(?:recipe\s+for|ingredients\s+for|groceries\s+for|to\s+make)\s+([^:\n]+):\s*(.+)$",
            stripped,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if not inline_match:
            return None
        raw_title = inline_match.group(1).strip()
        ingredients_body = inline_match.group(2).strip()

    servings, clean_title = _extract_servings(raw_title)
    clean_title = clean_title.strip(" :-()") or "custom recipe"

    items: List[GroceryItem] = []
    for clause in split_grocery_clauses(ingredients_body):
        parsed = parse_single_item(clause)
        if parsed:
            items.append(parsed)

    if not items:
        return None

    return ParsedGroceryResponse(
        raw_input=text,
        input_type=InputType.RECIPE,
        recipe=RecipeInfo(
            recipe_name=clean_title.lower(),
            servings=servings,
            source="user_ingredients",
        ),
        items=merge_duplicate_items(items),
    )


def _build_catalog_response(
    raw_input: str,
    recipe_name: str,
    recipe_data: dict,
    target_servings: int,
) -> ParsedGroceryResponse:
    """Build a scaled `ParsedGroceryResponse` from a `RECIPE_CATALOG` entry."""
    scale = target_servings / recipe_data["base_servings"]
    items = [
        GroceryItem(
            name=ing["name"],
            quantity=ing["quantity"] * scale,
            unit=ing["unit"],
            raw_text=f"{recipe_name} ({target_servings} servings)",
        )
        for ing in recipe_data["ingredients"]
    ]
    return ParsedGroceryResponse(
        raw_input=raw_input,
        input_type=InputType.RECIPE,
        recipe=RecipeInfo(
            recipe_name=recipe_name,
            servings=target_servings,
            source="catalog",
        ),
        items=items,
    )


def _try_parse_catalog_recipe(text: str, default_servings: int) -> Optional[ParsedGroceryResponse]:
    """
    Detect a request naming a dish (e.g., 'Make pasta for 4 people') and
    expand its ingredients from `RECIPE_CATALOG`, scaled by servings.
    """
    stripped = text.strip()
    servings, text_without_servings = _extract_servings(stripped)

    # Avoid false positives on phrases like "make sure to buy milk"
    if re.search(r"\bmake\s+sure\b", text_without_servings, flags=re.IGNORECASE):
        return None

    # Explicit recipe intent phrases
    recipe_trigger_match = re.match(
        r"^(?:(?:i\s+want\s+to|want\s+to|would\s+like\s+to|need\s+to|going\s+to|let'?s|please|can\s+you|"
        r"i\s+want|want|i\s+need|need)\s*)?"
        r"(?:groceries\s+for|ingredients\s+for|recipe\s+for|shopping\s+list\s+for|"
        r"make|cook|prepare|bake)\s+(.+)$",
        text_without_servings,
        flags=re.IGNORECASE,
    )

    dish_candidate: Optional[str] = None
    if recipe_trigger_match:
        dish_candidate = recipe_trigger_match.group(1).strip()
    else:
        # Handle "<dish> recipe" phrasing, e.g. "I want paneer butter masala recipe for 4 people"
        recipe_suffix_match = re.match(
            r"^(?:(?:i\s+want|want|i\s+need|need|i\s+would\s+like|would\s+like|please|can\s+you)\s+)?"
            r"(.+?)\s+recipe\s*[.?!:;]*\s*$",
            text_without_servings,
            flags=re.IGNORECASE,
        )
        if recipe_suffix_match:
            dish_candidate = recipe_suffix_match.group(1).strip()

    if dish_candidate is not None:
        catalog_hit = _find_recipe_in_catalog(dish_candidate)
        target_servings = servings or default_servings

        if catalog_hit:
            recipe_name, data = catalog_hit
            return _build_catalog_response(text, recipe_name, data, target_servings)

        # User clearly asked for a recipe, even though it isn't in our built-in catalog
        if re.search(r"\b(?:recipe|ingredients|cook|bake)\b", text_without_servings, flags=re.IGNORECASE):
            clean_dish = dish_candidate.strip(" .,!?").lower()
            return ParsedGroceryResponse(
                raw_input=text,
                input_type=InputType.RECIPE,
                recipe=RecipeInfo(
                    recipe_name=clean_dish or "unknown recipe",
                    servings=target_servings,
                    source="catalog",
                ),
                items=[],
                warnings=[
                    f"Recipe '{clean_dish}' is not in the built-in catalog. "
                    "Try pasting the ingredient list directly (e.g., 'Recipe: Pizza\\n- 200g flour...')."
                ],
            )

    # Also allow bare dish queries like "pasta for 4 people" or "paneer butter masala"
    # Require an exact alias match so grocery items like "buy 1 packet penne pasta" are not misclassified.
    normalized_bare = " ".join(text_without_servings.lower().strip(" .,!?:;").split())
    for recipe_name, data in RECIPE_CATALOG.items():
        if normalized_bare in data["aliases"]:
            target_servings = servings or default_servings
            return _build_catalog_response(text, recipe_name, data, target_servings)

    return None


# ---------------------------------------------------------------------------
# 4. Public Parser Class & Entry Point Function
# ---------------------------------------------------------------------------


class GroceryInputParser:
    """
    Main Input Intelligence parser for QUICKCART AI.

    Converts free-form grocery requests and recipe-based prompts into
    structured, Pydantic-validated JSON payloads.
    """

    def parse(self, text: str, default_servings: int = 2) -> ParsedGroceryResponse:
        """
        Parse natural language grocery text or recipe input.

        Args:
            text: Raw user input string.
            default_servings: Default serving size if a catalog recipe omits servings.

        Returns:
            ParsedGroceryResponse containing validated items and metadata.
        """
        if not text or not text.strip():
            raise ValueError("Input text cannot be empty.")

        # 1. Check for pasted recipe text with explicit ingredients
        pasted_recipe = _try_parse_pasted_recipe(text)
        if pasted_recipe is not None:
            return pasted_recipe

        # 2. Check for dish-name recipe requests (e.g., "Make pasta for 4 people")
        catalog_recipe = _try_parse_catalog_recipe(text, default_servings=default_servings)
        if catalog_recipe is not None:
            return catalog_recipe

        # 3. Otherwise parse as a natural language grocery list
        clauses = split_grocery_clauses(text)
        items: List[GroceryItem] = []
        warnings: List[str] = []

        for clause in clauses:
            item = parse_single_item(clause)
            if item:
                items.append(item)
            else:
                warnings.append(f"Could not extract a grocery item from: '{clause}'")

        return ParsedGroceryResponse(
            raw_input=text,
            input_type=InputType.GROCERY_LIST,
            recipe=None,
            items=merge_duplicate_items(items),
            warnings=warnings,
        )

    def get_supported_recipes(self) -> List[str]:
        """Return a sorted list of built-in recipe names."""
        return sorted(RECIPE_CATALOG.keys())


# Module-level convenience instance for simple imports
_default_parser = GroceryInputParser()


def parse_grocery_input(text: str, default_servings: int = 2) -> ParsedGroceryResponse:
    """Convenience function to parse grocery/recipe text using the default parser."""
    return _default_parser.parse(text=text, default_servings=default_servings)
