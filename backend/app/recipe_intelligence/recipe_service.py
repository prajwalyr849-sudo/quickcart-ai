"""
Recipe Service for QuickCart AI Recipe Intelligence V2.

Orchestrates recipe database lookup, intent parsing, and quantity scaling.
All operations are offline/local - no external APIs, no LLMs.

This is the central service that the API endpoint calls.
"""

from __future__ import annotations
from typing import Dict, Any, Optional, List
from decimal import Decimal

from app.recipe_intelligence.intent_parser import parse_recipe_request, ALIAS_TO_ID
from app.recipe_intelligence.quantity_scaler import (
    scale_recipe_ingredients,
    scale_quantity,
    format_scaled_ingredients,
)
from app.recipe_intelligence.recipe_database import get_recipe, list_recipes, search_recipes, get_default_servings
from app.recipe_intelligence.ingredient_identity import (
    MATCHED,
    LOW_CONFIDENCE,
    UNMATCHED,
    match_ingredient,
    normalize_ingredient_name,
    normalize_unit,
    get_ingredient_category,
    consolidate_ingredients,
)


def _recipe_name(recipe: Dict[str, Any]) -> str:
    """Get recipe name, supporting both 'name' and 'recipe_name' keys for backward compatibility."""
    return recipe.get("recipe_name") or recipe.get("name") or "Unknown recipe"


def _attach_ingredient_matching(
    ingredients: list[Dict[str, Any]],
) -> tuple[list[Dict[str, Any]], Dict[str, list[Dict[str, Any]]]]:
    """Match every ingredient against the sample catalogue with confidence status.

    Returns a tuple of:
    - ingredients enriched with matching_status, matched_product, match_score,
      match_explanation, matching_method, normalized_name, normalized_unit, category
    - matched_products map keyed by ingredient name for API consumers
    """
    try:
        from app.product_intelligence.sample_catalogue import load_sample_catalogue
        from app.product_intelligence.semantic_search import get_shared_semantic_search

        products = load_sample_catalogue()
        ranker = get_shared_semantic_search(products)
    except Exception:
        # If the catalogue/search is unavailable, return ingredients unmatched
        matched_ingredients = []
        for ing in ingredients:
            enriched = dict(ing)
            enriched.update(
                {
                    "matching_status": UNMATCHED,
                    "matched_product": None,
                    "match_score": 0.0,
                    "match_explanation": "Catalogue search unavailable",
                    "matching_method": "none",
                    "normalized_name": normalize_ingredient_name(str(ing.get("name", ""))),
                    "normalized_unit": normalize_unit(str(ing.get("unit", ""))),
                    "category": None,
                }
            )
            matched_ingredients.append(enriched)
        return matched_ingredients, {}

    matched_ingredients: list[Dict[str, Any]] = []
    matched_products: Dict[str, list[Dict[str, Any]]] = {}

    for ing in ingredients:
        name = str(ing.get("name", "")).strip()
        enriched = dict(ing)
        enriched["normalized_name"] = normalize_ingredient_name(name)
        enriched["normalized_unit"] = normalize_unit(str(ing.get("unit", "")))
        enriched["category"] = get_ingredient_category(name)

        if not name:
            enriched.update(
                {
                    "matching_status": UNMATCHED,
                    "matched_product": None,
                    "match_score": 0.0,
                    "match_explanation": "Empty ingredient name",
                    "matching_method": "none",
                }
            )
            matched_ingredients.append(enriched)
            continue

        matches = ranker.search(name, top_k=5)
        match_result = match_ingredient(name, matches)

        top_product = match_result.product
        product_payload = None
        if top_product is not None:
            product_payload = {
                "id": top_product.get("id"),
                "name": top_product.get("name"),
                "brand": top_product.get("brand"),
                "category": top_product.get("category"),
                "price": float(top_product.get("price") or 0),
                "pack_size": top_product.get("pack_size"),
                "availability": top_product.get("availability"),
                "image_url": top_product.get("image"),
                "tags": top_product.get("tags"),
                "ranking_score": top_product.get("ranking_score"),
                "similarity": top_product.get("similarity"),
                "match_explanation": top_product.get("match_explanation"),
                "source": "sample",
            }

        enriched.update(
            {
                "matching_status": match_result.status,
                "matched_product": product_payload,
                "match_score": match_result.score,
                "match_explanation": match_result.explanation,
                "matching_method": match_result.matching_method,
            }
        )
        matched_ingredients.append(enriched)

        # Build the matched_products map (top match per ingredient name)
        key = name
        if product_payload is not None:
            matched_products.setdefault(key, []).append(product_payload)
        else:
            matched_products.setdefault(key, [])

    return matched_ingredients, matched_products


def plan_recipe(
    user_query: str,
    requested_servings: Optional[int] = None,
) -> Dict[str, Any]:
    """Plan a recipe based on natural language query.

    Main entry point for recipe planning.

    Args:
        user_query: Natural language request like
                    "Chicken biryani for 10 people"
        requested_servings: Override the serving count from the query.
                            If None, extracts from the query.

    Returns:
        Dict with structured recipe plan:
        {
            "query": str,                          # original user input
            "dish": str,                           # detected dish name
            "servings": int,                       # requested serving count
            "meal_type": str,                      # detected meal type
            "recipe": {
                "id": str,
                "name": str,                       # use _recipe_name() for backward compat
                "default_servings": int,
            },
            "ingredients": [                       # scaled ingredients
                {
                    "name": str,
                    "quantity": float | int,
                    "unit": str,
                    "original_quantity": float,
                    "is_optional": bool,
                }
            ],
            "instructions": str,                  # cooking instructions
            "cooking_time": int,                  # minutes
            "difficulty": str,
            "dietary": List[str],
            "parsed_successfully": bool,
            "error": Optional[str],               # error message if parsed failed
        }

    Example:
        >>> plan_recipe("Chicken biryani for 10 people")
        {
            "query": "Chicken biryani for 10 people",
            "dish": "chicken_biryani",
            "servings": 10,
            "meal_type": "main",
            "recipe": {"id": "chicken_biryani", "name": "Chicken Biryani", "default_servings": 2},
            "ingredients": [...scaled...],
            "instructions": "...",
            "cooking_time": 60,
            "difficulty": "medium",
            "dietary": ["halal", "high-protein"],
            "parsed_successfully": True,
        }
    """
    # Step 1: Parse the natural language request
    parsed = parse_recipe_request(user_query)

    if not parsed["parsed_successfully"]:
        return {
            "query": user_query,
            "dish": parsed.get("dish", ""),
            "servings": parsed.get("servings", 2),
            "meal_type": parsed.get("meal_type", "main"),
            "recipe": {
                "id": "",
                "name": parsed.get("dish", "Unknown dish"),
                "default_servings": 2,
            },
            "ingredients": [],
            "instructions": "",
            "cooking_time": 0,
            "difficulty": "unknown",
            "dietary": [],
            "parsed_successfully": False,
            "error": parsed.get("error", "Failed to parse recipe request"),
        }

    # Step 2: Get the recipe from the database
    dish_alias = parsed["dish"]
    recipe_id = ALIAS_TO_ID.get(dish_alias, "")

    # If exact alias not found, try search
    if not recipe_id:
        matches = search_recipes(dish_alias)
        if matches:
            recipe_id = matches[0]["recipe_id"]
        else:
            # Unknown dish
            return {
                "query": user_query,
                "dish": dish_alias,
                "servings": parsed["servings"],
                "meal_type": parsed["meal_type"],
                "recipe": {
                    "id": "",
                    "name": dish_alias or "Unknown dish",
                    "default_servings": 2,
                },
                "ingredients": [],
                "instructions": "",
                "cooking_time": 0,
                "difficulty": "unknown",
                "dietary": [],
                "parsed_successfully": False,
                "error": f"Unknown dish: {dish_alias}. Available: {', '.join(list_recipes())}",
            }

    recipe = get_recipe(recipe_id)

    if not recipe:
        return {
            "query": user_query,
            "dish": dish_alias,
            "servings": parsed["servings"],
            "meal_type": parsed["meal_type"],
            "recipe": {
                "id": recipe_id,
                "name": dish_alias or "Unknown recipe",
                "default_servings": 2,
            },
            "ingredients": [],
            "instructions": "",
            "cooking_time": 0,
            "difficulty": "unknown",
            "dietary": [],
            "parsed_successfully": False,
            "error": f"Recipe not found: {recipe_id}",
        }

    # Step 3: Determine the serving count
    if requested_servings is not None and requested_servings > 0:
        final_servings = requested_servings
    else:
        # Use the servings from the parsed query, or default to recipe default
        final_servings = parsed["servings"]
        if final_servings <= 0:
            final_servings = recipe.get("original_servings") or recipe.get("default_servings") or 2

    # Step 4: Scale the ingredients
    scaled_ingredients = scale_recipe_ingredients(recipe, final_servings)

    # Step 5: Match ingredients to catalogue products with confidence status
    matched_ingredients, matched_products = _attach_ingredient_matching(
        scaled_ingredients
    )

    # Step 6: Build the response
    result: Dict[str, Any] = {
        "query": user_query,
        "dish": dish_alias,
        "servings": final_servings,
        "meal_type": parsed["meal_type"],
        "recipe": {
            "id": recipe_id,
            "name": _recipe_name(recipe),
            "default_servings": recipe.get("original_servings") or recipe.get("default_servings") or 2,
            "region": recipe.get("region", ""),
            "source": recipe.get("source", ""),
            "license": recipe.get("license", ""),
            "provenance": recipe.get("provenance", ""),
        },
        "ingredients": matched_ingredients,
        "matched_products": matched_products,
        "instructions": recipe.get("cooking_instructions"),
        "cooking_time": recipe["cooking_time"],
        "difficulty": recipe["difficulty"],
        "dietary": recipe["dietary_type"],
        "parsed_successfully": True,
        "error": None,
    }

    return result


def plan_recipe_with_servings(
    user_query: str,
    servings: int,
) -> Dict[str, Any]:
    """Plan a recipe with an explicit serving count.

    Useful when the frontend provides the serving count separately
    from the natural language query.

    Args:
        user_query: Natural language dish request
        servings: Number of servings (must be > 0)

    Returns:
        Structured recipe plan dict (same format as plan_recipe)
    """
    if servings <= 0:
        raise ValueError("Servings must be a positive integer")

    # Parse the query to extract dish name, but use the provided servings
    parsed = parse_recipe_request(user_query)

    # Get the recipe
    dish_alias = parsed.get("dish", "")
    recipe_id = ALIAS_TO_ID.get(dish_alias, "")

    if not recipe_id:
        matches = search_recipes(dish_alias)
        if matches:
            recipe_id = matches[0]["recipe_id"]
        else:
            return {
                "query": user_query,
                "dish": dish_alias,
                "servings": servings,
                "meal_type": parsed.get("meal_type", "main"),
                "recipe": {
                    "id": "",
                    "name": dish_alias or "Unknown dish",
                    "default_servings": 2,
                },
                "ingredients": [],
                "instructions": "",
                "cooking_time": 0,
                "difficulty": "unknown",
                "dietary": [],
                "parsed_successfully": False,
                "error": f"Unknown dish: {dish_alias}",
            }

    recipe = get_recipe(recipe_id)

    if not recipe:
        return {
            "query": user_query,
            "dish": dish_alias,
            "servings": servings,
            "meal_type": parsed.get("meal_type", "main"),
            "recipe": {
                "id": recipe_id,
                "name": _recipe_name(recipe),
                "default_servings": recipe.get("original_servings") or recipe.get("default_servings") or 2,
            },
            "ingredients": [],
            "instructions": "",
            "cooking_time": 0,
            "difficulty": "unknown",
            "dietary": recipe.get("dietary_type", []),
            "parsed_successfully": False,
            "error": f"Recipe not found: {recipe_id}",
        }

    # Scale ingredients to the specified servings
    scaled_ingredients = scale_recipe_ingredients(recipe, servings)

    # Match ingredients to catalogue products with confidence status
    matched_ingredients, matched_products = _attach_ingredient_matching(
        scaled_ingredients
    )

    result: Dict[str, Any] = {
        "query": user_query,
        "dish": dish_alias,
        "servings": servings,
        "meal_type": parsed.get("meal_type", "main"),
        "recipe": {
            "id": recipe_id,
            "name": _recipe_name(recipe),
            "default_servings": recipe.get("original_servings") or recipe.get("default_servings") or 2,
            "region": recipe.get("region", ""),
            "source": recipe.get("source", ""),
            "license": recipe.get("license", ""),
            "provenance": recipe.get("provenance", ""),
        },
        "ingredients": matched_ingredients,
        "matched_products": matched_products,
        "instructions": recipe.get("cooking_instructions"),
        "cooking_time": recipe["cooking_time"],
        "difficulty": recipe["difficulty"],
        "dietary": recipe.get("dietary_type", []),
        "parsed_successfully": True,
        "error": None,
    }

    return result


# ---------------------------------------------------------------------------
# Example/ demo usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Demonstration: Chicken Biryani for 10 people
    print("=" * 60)
    print("Recipe Planning Demo: Chicken Biryani for 10 people")
    print("=" * 60)
    print()

    result = plan_recipe("Chicken biryani for 10 people")

    print(f"Query: {result['query']}")
    print(f"Dish: {result['dish']}")
    print(f"Servings: {result['servings']}")
    print(f"Meal type: {result['meal_type']}")
    print(f"Recipe: {result['recipe']['name']} (ID: {result['recipe']['id']})")
    print(f"Default servings: {result['recipe']['default_servings']}")
    print()
    print("Scaled ingredients:")
    for ing in result["ingredients"]:
        opt_mark = " [optional]" if ing.get("is_optional") else ""
        print(f"  - {ing['name']}: {ing['quantity']} {ing['unit']}{opt_mark}")

    print()
    print(f"Instructions: {result['instructions'][:80]}...")
    print(f"Cooking time: {result['cooking_time']} minutes")
    print(f"Difficulty: {result['difficulty']}")
    print(f"Dietary: {', '.join(result['dietary'])}")
    print(f"Parsed successfully: {result['parsed_successfully']}")
    if result.get("error"):
        print(f"Error: {result['error']}")

    print()
    print("=" * 60)

    # Demonstration: Paneer Butter Masala for 6 people with explicit servings
    print()
    print("=" * 60)
    print("Recipe Planning Demo: Paneer Butter Masala for 6 people")
    print("=" * 60)
    print()

    result2 = plan_recipe_with_servings("paneer butter masala", 6)

    print(f"Query: {result2['query']}")
    print(f"Dish: {result2['dish']}")
    print(f"Servings: {result2['servings']}")
    print(f"Recipe: {result2['recipe']['name']}")
    print()
    print("Scaled ingredients:")
    for ing in result2["ingredients"]:
        opt_mark = " [optional]" if ing.get("is_optional") else ""
        print(f"  - {ing['name']}: {ing['quantity']} {ing['unit']}{opt_mark}")

    print(f"\nParsed successfully: {result2['parsed_successfully']}")
    if result2.get("error"):
        print(f"Error: {result2['error']}")

    print("=" * 60)