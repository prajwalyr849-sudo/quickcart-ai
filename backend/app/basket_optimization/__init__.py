"""Backend Basket Optimization Engine for QuickCart AI.

Converts one or more planned recipes (scaled to servings) into an optimized
shopping basket by:

* consolidating identical ingredients across recipes (with unit conversion),
* selecting only category-compatible catalogue products,
* round-robing quantities up to product pack sizes,
* computing line-item and basket totals with decimal arithmetic, and
* flagging unmatched / low-confidence ingredients for review (never silently
  forcing them into the basket).

All pricing and availability come from the offline sample catalogue. Costs are
*estimated catalogue* prices, not live retailer prices, and availability is
sample-catalogue data, not real-time quick-commerce availability.

The package is import-light: heavy engine/ML dependencies are loaded lazily on
first attribute access so importing this package (e.g. for a Pydantic schema)
does not pull in the matching/stacking stack.
"""

from __future__ import annotations

from importlib import import_module

__all__ = [
    "BasketOptimizer",
    "consolidate_recipe_ingredients",
    "optimize_basket",
    "BasketPlanRequest",
    "BasketResponse",
    "LineItem",
    "RecipePlanInput",
    "Requirement",
    "SubstitutionSuggestion",
    "UnmatchedIngredient",
]

# Public name -> (module, attribute) for lazy loading.
_LAZY_ATTRIBUTES = {
    "BasketOptimizer": ("app.basket_optimization.engine", "BasketOptimizer"),
    "consolidate_recipe_ingredients": (
        "app.basket_optimization.engine",
        "consolidate_recipe_ingredients",
    ),
    "optimize_basket": ("app.basket_optimization.engine", "optimize_basket"),
    "BasketPlanRequest": ("app.basket_optimization.schemas", "BasketPlanRequest"),
    "BasketResponse": ("app.basket_optimization.schemas", "BasketResponse"),
    "LineItem": ("app.basket_optimization.schemas", "LineItem"),
    "RecipePlanInput": ("app.basket_optimization.schemas", "RecipePlanInput"),
    "Requirement": ("app.basket_optimization.schemas", "Requirement"),
    "SubstitutionSuggestion": (
        "app.basket_optimization.schemas",
        "SubstitutionSuggestion",
    ),
    "UnmatchedIngredient": (
        "app.basket_optimization.schemas",
        "UnmatchedIngredient",
    ),
}


def __getattr__(name: str):
    if name in _LAZY_ATTRIBUTES:
        module_path, attribute = _LAZY_ATTRIBUTES[name]
        value = getattr(import_module(module_path), attribute)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")