"""
Intent Parser for QuickCart AI Recipe Intelligence V1.

Deterministic natural-language parsing for recipe requests.
Identifies dish name, number of servings/people, and meal type.
No LLM, no external APIs - fuzzy matching and keyword-based approach.

Supported input formats:
- "Chicken biryani for 10 people"
- "I want to cook veg pulao for five people"
- "Prepare paneer butter masala for 6 people"
- "Plan breakfast for 4 people"
- "Make dosa for 8 people"
"""

from __future__ import annotations
from typing import Dict, Any, Optional, List
import re

from app.recipe_intelligence import recipe_database
# ---------------------------------------------------------------------------
# Mapping of dish names to recipe database IDs
# ---------------------------------------------------------------------------

# Primary dish names mapped to recipe DB IDs
DISH_ALIASES: Dict[str, List[str]] = {
    "chicken_biryani": [
        "chicken biryani",
        "chicken biriyani",
        "chicken biryani",
    ],
    "vegetable_pulao": [
        "vegetable pulao",
        "vegetable pulav",
        "veg pulao",
        "vegetable biryani",  # commonly confused
    ],
    "paneer_butter_masala": [
        "paneer butter masala",
        "paneer makhani",
        "butter paneer",
    ],
    "dal_fry": [
        "dal fry",
        "tadka dal",
        "dal tadka",
        "moong dal fry",
    ],
    "masala_dosa": [
        "masala dosa",
        "dosa",
        "neer dosa",
        "rava dosa",
    ],
    "rava_upma": [
        "rava upma",
        "upma",
        "sooji upma",
        "semolina upma",
    ],
    "kanda_poha": [
        "kanda poha",
        "poha",
        "onion poha",
        "flattened rice",
    ],
    "aloo_paratha": [
        "aloo paratha",
        "potato paratha",
        "paratha",
    ],
    "medu_vada": [
        "medu vada",
        "urad dal vada",
        "vada",
        "ulundu vadai",
    ],
    "besan_chilla": [
        "besan chilla",
        "chilla",
        "gram flour pancake",
        "besan cheela",
    ],
    "lemon_rice": [
        "lemon rice",
        "chitranna",
        "nimbehannu anna",
    ],
    "curd_rice": [
        "curd rice",
        "yogurt rice",
        "thayir sadam",
        "dahi chawal",
    ],
    "bisi_bele_bath": [
        "bisi bele bath",
        "bisibelebath",
        "hot lentil rice",
    ],
    "chole_masala": [
        "chole masala",
        "chana masala",
        "chickpea curry",
        "punjabi chole",
    ],
    "rajma_masala": [
        "rajma masala",
        "kidney bean curry",
        "rajma",
    ],
    "aloo_gobi": [
        "aloo gobi",
        "potato cauliflower",
        "gobi aloo",
    ],
    "palak_paneer": [
        "palak paneer",
        "spinach paneer",
        "saag paneer",
    ],
    "vegetable_sambar": [
        "sambar",
        "vegetable sambar",
        "sambhar",
    ],
    "tomato_rasam": [
        "rasam",
        "tomato rasam",
        "thakkali rasam",
        "tomato saar",
    ],
    "ven_pongal": [
        "ven pongal",
        "pongal",
        "khara pongal",
        "savory pongal",
    ],
    "ragi_mudde": [
        "ragi mudde",
        "ragi ball",
        "finger millet balls",
        "ragi sankati",
    ],
    "coconut_chutney": [
        "coconut chutney",
        "thengai chutney",
        "nariyal chutney",
    ],
    "onion_pakora": [
        "onion pakora",
        "onion bhaji",
        "pyaz ke pakode",
        "onion fritters",
    ],
    "pav_bhaji": [
        "pav bhaji",
        "pao bhaji",
        "bombay pav bhaji",
    ],
    "vegetable_kurma": [
        "vegetable kurma",
        "veg kurma",
        "vegetable korma",
        "mixed vegetable kurma",
    ],
}

# Reverse mapping: alias -> recipe_id
ALIAS_TO_ID: Dict[str, str] = {}
for recipe_id, aliases in DISH_ALIASES.items():
    for alias in aliases:
        ALIAS_TO_ID[alias.lower()] = recipe_id

# Serving/people keyword mappings
SERVING_KEYWORDS: Dict[str, int] = {
    "person": 1,
    "people": 1,
    "person's": 1,
    "": 1,  # default when no keyword found
    "single": 1,
    "doubles": 2,
    "twice": 2,
    "triple": 3,
    "triple": 3,
    "3": 3,
    "four": 4,
    "4": 4,
    "five": 5,
    "5": 5,
    "six": 6,
    "6": 6,
    "seven": 7,
    "7": 7,
    "eight": 8,
    "8": 8,
    "nine": 9,
    "9": 9,
    "ten": 10,
    "10": 10,
    "dozen": 12,
}

# Meal type keywords
MEAL_KEYWORDS: Dict[str, str] = {
    "breakfast": "breakfast",
    "lunch": "lunch",
    "dinner": "dinner",
    "main": "main",
    "meal": "main",
    "snack": "snack",
}


def _extract_servings(text: str) -> tuple[int, str]:
    """Extract the number of servings from the input text.

    Returns (servings_count, remaining_text_after_servings).
    """
    text_lower = text.lower()

    # First, try to find explicit numbers
    # Match "for 10 people", "for five people", etc.
    patterns = [
        r"for\s+(\d+)\s+people?",
        r"for\s+(\d+)\s+person?",
        r"for\s+([a-z]+)\s+people?",
    ]

    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            try:
                count = int(match.group(1))
                if count > 0:
                    # Remove the "for N people" part from text
                    remaining = text_lower[: match.start()] + text_lower[match.end():]
                    return count, remaining.strip()
            except ValueError:
                pass

    # Try matching word numbers
    word_to_num = {
        "single": 1,
        "double": 2,
        "doubles": 2,
        "triple": 3,
        "triple": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
    }

    for word, num in word_to_num.items():
        # Match "for five people" or just "five people"
        pattern = r"\bfor\s+" + re.escape(word) + r"\s+people?"
        match = re.search(pattern, text_lower)
        if match:
            remaining = text_lower[: match.start()] + text_lower[match.end():]
            return num, remaining.strip()

        # Also match without "for"
        pattern2 = r"\b" + re.escape(word) + r"\s+people?"
        match2 = re.search(pattern2, text_lower)
        if match2:
            remaining = text_lower[: match2.start()] + text_lower[match2.end():]
            return num, remaining.strip()

    # Default: no explicit serving count found, assume 2 (standard for many recipes)
    return 2, text_lower.strip()


def _extract_dish(text: str) -> tuple[str, str]:
    """Extract the dish name from the input text.

    Returns (dish_alias, remaining_text_after_dish).
    """
    text_lower = text.lower()

    # Try exact match in alias map first
    if text_lower in ALIAS_TO_ID:
        recipe_id = ALIAS_TO_ID[text_lower]
        # Find where the dish name ends in the original text
        # This handles cases like "chicken biryani for 10 people"
        for alias in ALIAS_TO_ID.keys():
            if text_lower.startswith(alias):
                remaining = text_lower[len(alias):].strip()
                return alias, remaining

    # Try substring matching - find the longest matching alias in the text
    best_match = ""
    best_match_len = 0

    for alias in ALIAS_TO_ID.keys():
        # Check if alias appears in the text
        idx = text_lower.find(alias)
        if idx != -1 and len(alias) > best_match_len:
            # Make sure it's a proper match (not part of another word)
            # Check word boundaries
            before_ok = idx == 0 or not text_lower[idx - 1].isalnum()
            after_ok = idx + len(alias) == len(text_lower) or not text_lower[
                idx + len(alias)
            ].isalnum()
            if before_ok and after_ok:
                best_match = alias
                best_match_len = len(alias)

    if best_match:
        recipe_id = ALIAS_TO_ID[best_match]
        # Remove the dish name from the text
        remaining = text_lower.replace(best_match, "").strip()
        # Clean up "for" and extra spaces
        remaining = re.sub(r"\bfor\b", "", remaining).strip()
        remaining = re.sub(r"\s+", " ", remaining).strip()
        return best_match, remaining

    # No dish recognized
    return "", text_lower.strip()


def _extract_meal_type(text: str) -> str:
    """Extract meal type from the input text.

    Returns one of: "breakfast", "lunch", "dinner", "main", "snack"
    """
    text_lower = text.lower()

    # Check for meal type keywords in order of specificity
    for keyword, meal_type in MEAL_KEYWORDS.items():
        # Match whole word only
        pattern = r"\b" + re.escape(keyword) + r"\b"
        if re.search(pattern, text_lower):
            return meal_type

    return "main"  # default fallback


def parse_recipe_request(text: str) -> Dict[str, Any]:
    """Parse a natural language recipe request.

    Args:
        text: Input string like "Chicken biryani for 10 people"

    Returns:
        Dict with keys:
        - dish: str (normalized dish name/alias)
        - servings: int (requested number of servings)
        - meal_type: str (optional)
        - raw_input: str (original input for reference)
        - parsed_successfully: bool

    Example:
        >>> parse_recipe_request("Chicken biryani for 10 people")
        {'dish': 'chicken_biryani', 'servings': 10, 'meal_type': 'main', 'raw_input': 'Chicken biryani for 10 people', 'parsed_successfully': True}
    """
    if not text or not text.strip():
        return {
            "dish": "",
            "servings": 2,
            "meal_type": "main",
            "raw_input": text or "",
            "parsed_successfully": False,
        }

    raw = text.strip()
    raw_normalized = raw.lower()

    # Step 1: Extract servings
    servings, remaining_after_servings = _extract_servings(raw)

    # Step 2: Extract dish name from the remaining text (or original if no servings parsing changed much)
    # We need to find the dish in the full text, but after removing the serving part
    # Re-parse the full text but tell the dish extractor to ignore the serving keywords
    dish_alias, remaining_after_dish = _extract_dish(remaining_after_servings)

    # Step 3: Extract meal type from remaining text after dish
    meal_type = _extract_meal_type(remaining_after_dish)

    # If meal type wasn't found in the remaining text, check the original
    if meal_type == "main":
        meal_type = _extract_meal_type(raw)

    # Step 4: Validate the dish
    recipe_id = ALIAS_TO_ID.get(dish_alias, "")

    # If exact alias not found, try fuzzy search
    if not recipe_id:
        # Guard against empty string search (would match all recipes)
        if not dish_alias or not dish_alias.strip():
            return {
                "dish": dish_alias if dish_alias else raw,
                "servings": servings,
                "meal_type": meal_type,
                "raw_input": raw,
                "parsed_successfully": False,
                "error": f"Unknown dish: {raw}. Available: {', '.join(recipe_database.RECIPE_DB.keys())}",
            }

        # Try search_recipes-like matching
        from app.recipe_intelligence.recipe_database import search_recipes

        matches = search_recipes(dish_alias.strip())
        if matches:
            recipe_id = matches[0]["recipe_id"]
            dish_alias = matches[0]["recipe_id"]
        else:
            # Could not identify the dish
            return {
                "dish": dish_alias if dish_alias else raw,
                "servings": servings,
                "meal_type": meal_type,
                "raw_input": raw,
                "parsed_successfully": False,
                "error": f"Unknown dish: {raw}. Available: {', '.join(recipe_database.RECIPE_DB.keys())}",
            }

    # Step 5: Get recipe info for validation
    from app.recipe_intelligence.recipe_database import get_recipe

    recipe = get_recipe(recipe_id)

    result: Dict[str, Any] = {
        "dish": dish_alias,
        "servings": servings,
        "meal_type": meal_type,
        "raw_input": raw,
        "parsed_successfully": True,
    }

    if recipe:
        result["recipe_id"] = recipe_id
        result["recipe_name"] = recipe.get("recipe_name") or recipe.get("name") or "Unknown recipe"
        result["default_servings"] = recipe.get("original_servings") or recipe.get("default_servings") or 2
    else:
        result["recipe_id"] = recipe_id
        result["recipe_name"] = dish_alias or raw
        result["default_servings"] = 2

    return result


def list_recipes_keys() -> List[str]:
    """Return list of recipe IDs available in the database."""
    from app.recipe_intelligence.recipe_database import RECIPE_DB
    return list(RECIPE_DB.keys())


# Convenience function for quick testing
if __name__ == "__main__":
    # Test cases from the task
    test_cases = [
        "Chicken biryani for 10 people",
        "I want to cook veg pulao for five people",
        "Prepare paneer butter masala for 6 people",
        "Plan breakfast for 4 people",
        "Make dosa for 8 people",
    ]

    for text in test_cases:
        result = parse_recipe_request(text)
        print(f"Input:  '{text}'")
        print(f"Output: {result}")
        print()