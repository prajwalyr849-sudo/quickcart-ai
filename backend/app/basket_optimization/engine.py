"""Core Basket Optimization Engine.

Responsibilities:
* consolidate scaled ingredients across recipes (converting compatible units,
  keeping incompatible units separate, tracking provenance),
* select only category-compatible catalogue products via the shared matching
  engine (MATCHED / LOW_CONFIDENCE / UNMATCHED),
* round required quantities up to catalogue pack sizes (count/mass/volume
  handled separately) using the existing quantity normalizer,
* compute line-item and basket totals with :class:`decimal.Decimal`, and
* produce reviewable substitution suggestions for unmatched ingredients.

The engine never fabricates availability and never claims live retailer
pricing; all data comes from the offline sample catalogue.
"""

from __future__ import annotations

import hashlib
import uuid
from decimal import Decimal, InvalidOperation
from typing import Any, Optional

from app.grocery_understanding.quantity_normalizer import (
    calculate_purchase_quantity,
)
from app.product_intelligence.sample_catalogue import load_sample_catalogue
from app.product_intelligence.semantic_search import get_shared_semantic_search
from app.recipe_intelligence.ingredient_identity import (
    LOW_CONFIDENCE,
    LOW_CONFIDENCE_THRESHOLD,
    UNMATCHED,
    match_ingredient,
    normalize_ingredient_name,
    normalize_unit,
)
from app.basket_optimization.units import (
    base_unit_for_category,
    convert_quantity,
    parse_pack_size,
    unit_category,
)

SUPPORTED_PACK_UNITS = {"g", "kg", "ml", "l", "piece"}
CURRENCY = "INR"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _to_decimal(value: Any) -> Decimal:
    """Convert a scalar to a finite Decimal or raise ValueError."""
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"Invalid quantity: {value!r}")
    if not number.is_finite():
        raise ValueError(f"Quantity must be finite: {value!r}")
    return number


def _money(value: Decimal) -> Decimal:
    """Quantize a Decimal to two decimal places (cents)."""
    return value.quantize(Decimal("0.01"))


def generate_requirement_id(normalized_name: str, unit: str) -> str:
    """Stable, deterministic ingredient identity for a consolidated line.

    Derived from the canonical name and canonical unit only (not quantity), so
    the same ingredient keeps the same identity across serving adjustments.
    """
    key = f"{normalize_ingredient_name(normalized_name)}|{normalize_unit(unit)}"
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:12]


def _source_meta(ing: dict) -> dict:
    return {
        "recipe_id": str(ing.get("recipe_id", "")),
        "recipe_name": str(ing.get("recipe_name", "")),
        "servings": int(ing.get("servings", 0)),
        "quantity": _to_decimal(ing.get("quantity", 0)),
        "unit": str(ing.get("unit", "")),
        "is_optional": bool(ing.get("is_optional", False)),
    }


# ---------------------------------------------------------------------------
# A. Multi-recipe ingredient consolidation
# ---------------------------------------------------------------------------

def _make_requirement(
    display_name: str,
    normalized_name: str,
    quantity: Decimal,
    unit: str,
    unit_category: str,
    sources: list[dict],
) -> dict:
    return {
        "ingredient_id": generate_requirement_id(normalized_name, unit),
        "name": display_name,
        "normalized_name": normalized_name,
        "quantity": quantity,
        "unit": unit,
        "unit_category": unit_category,
        "source_ingredient_count": len(sources),
        "source_recipes": sources,
    }


def consolidate_recipe_ingredients(
    ingredient_lists: list[list[dict]],
    include_optional: bool = True,
) -> list[dict]:
    """Consolidate scaled ingredient lists across multiple recipes.

    Ingredients are merged by canonical name within the same measurement
    category. Compatible units are converted to the category base unit (g /
    ml / piece / tsp) and summed. Incompatible units (e.g. count vs mass) are
    preserved as separate requirements. Source provenance is retained.

    ``ingredient_lists`` is a list of per-recipe ingredient lists; each entry
    carries optional ``recipe_id`` / ``recipe_name`` / ``servings`` / ``is_optional``
    metadata used for provenance.
    """
    # Flatten with provenance, honoring the optional-ingredient filter.
    entries: list[tuple[dict, dict]] = []
    for recipe_ingredients in ingredient_lists:
        for ing in recipe_ingredients:
            if not include_optional and ing.get("is_optional"):
                continue
            entries.append((ing, _source_meta(ing)))

    # Bucket by (normalized_name, category) so incompatible units stay separate.
    buckets: dict[tuple[str, str], dict] = {}
    order: list[tuple[str, str]] = []
    for ing, src in entries:
        name = str(ing.get("name", ""))
        normalized_name = normalize_ingredient_name(name)
        if not normalized_name:
            # Skip empty names rather than silently pricing garbage.
            continue
        unit = str(ing.get("unit", ""))
        category = unit_category(unit)
        if category is None:
            # Unknown unit: keep isolated per normalized unit so nothing merges.
            key = (normalized_name, "unknown:" + normalize_unit(unit))
            category = "unknown"
        else:
            key = (normalized_name, category)
        if key not in buckets:
            buckets[key] = {"normalized_name": normalized_name, "category": category, "entries": []}
            order.append(key)
        buckets[key]["entries"].append((ing, src))

    requirements: list[dict] = []
    for key in order:
        bucket = buckets[key]
        normalized_name = bucket["normalized_name"]
        category = bucket["category"]
        bucket_entries = bucket["entries"]

        if category == "unknown":
            # Unknown units cannot be converted; keep each original unit separate.
            unit_groups: dict[str, list[tuple[dict, dict]]] = {}
            unit_order: list[str] = []
            for ing, src in bucket_entries:
                u = normalize_unit(str(ing.get("unit", "")))
                if u not in unit_groups:
                    unit_groups[u] = []
                    unit_order.append(u)
                unit_groups[u].append((ing, src))
            for u in unit_order:
                u_entries = unit_groups[u]
                total = sum((_to_decimal(i.get("quantity", 0)) for i, _ in u_entries), Decimal("0"))
                requirements.append(
                    _make_requirement(
                        str(u_entries[0][0].get("name", "")),
                        normalized_name,
                        total,
                        u,
                        "unknown",
                        [src for _, src in u_entries],
                    )
                )
            continue

        base_unit = base_unit_for_category(category)
        total = Decimal("0")
        for ing, _src in bucket_entries:
            total += convert_quantity(
                _to_decimal(ing.get("quantity", 0)),
                str(ing.get("unit", "")),
                base_unit,
            )
        requirements.append(
            _make_requirement(
                str(bucket_entries[0][0].get("name", "")),
                normalized_name,
                total,
                base_unit,
                category,
                [src for _ing, src in bucket_entries],
            )
        )

    return requirements


# ---------------------------------------------------------------------------
# C. Pack-size optimization
# ---------------------------------------------------------------------------

def compute_pack_optimization(
    required_quantity: Decimal,
    required_unit: str,
    pack_quantity: Decimal,
    pack_unit: str,
) -> dict:
    """Round a required quantity up to whole packs.

    Uses the existing quantity normalizer (ceiling rounding) with Decimal
    arithmetic. ``required_unit`` and ``pack_unit`` must be compatible and
    within the supported vocabulary (g/kg/ml/l/piece).
    """
    if required_unit not in SUPPORTED_PACK_UNITS:
        raise ValueError(f"Unsupported required unit for packing: {required_unit}")
    if pack_unit not in SUPPORTED_PACK_UNITS:
        raise ValueError(f"Unsupported pack unit: {pack_unit}")

    result = calculate_purchase_quantity(
        required_quantity=float(required_quantity),
        required_unit=required_unit,
        pantry_quantity=0,
        pack_quantity=float(pack_quantity),
        pack_unit=pack_unit,
    )
    return {
        "packs_needed": int(result["packs_needed"]),
        "purchase_quantity": _to_decimal(result["purchase_quantity"]),
        "excess_quantity": _to_decimal(result["excess_quantity"]),
        "purchase_unit": result["purchase_unit"],
    }


def _pack_plan(
    requirement: dict,
    pack_quantity: Decimal,
    pack_unit: str,
) -> dict:
    """Determine packs/purchase quantities, or why they cannot be computed."""
    required_unit = str(requirement["unit"])
    required_qty = requirement["quantity"]
    required_category = unit_category(required_unit)
    pack_category = unit_category(pack_unit)

    if required_unit not in SUPPORTED_PACK_UNITS or pack_unit not in SUPPORTED_PACK_UNITS:
        return {
            "packs_needed": None,
            "purchase_quantity": None,
            "excess_quantity": None,
            "purchase_unit": None,
            "cost_status": "missing_pack",
            "notes": ["Product pack size is missing or unsupported; cannot round to packs."],
        }
    if required_category != pack_category:
        return {
            "packs_needed": None,
            "purchase_quantity": None,
            "excess_quantity": None,
            "purchase_unit": None,
            "cost_status": "incompatible_unit",
            "notes": [
                f"Required unit '{required_unit}' ({required_category}) is incompatible "
                f"with pack unit '{pack_unit}' ({pack_category}); cannot round to packs."
            ],
        }

    try:
        computed = compute_pack_optimization(
            required_qty, required_unit, pack_quantity, pack_unit
        )
    except ValueError as exc:
        return {
            "packs_needed": None,
            "purchase_quantity": None,
            "excess_quantity": None,
            "purchase_unit": None,
            "cost_status": "incompatible_unit",
            "notes": [str(exc)],
        }

    return {
        **computed,
        "cost_status": "calculated",
        "notes": [],
    }


# ---------------------------------------------------------------------------
# B. Product selection
# ---------------------------------------------------------------------------

def _product_info(product: dict, ranking_score: float, similarity: float, explanation: str, method: str) -> dict:
    pack = parse_pack_size(product.get("pack_size")) or (Decimal("0"), "piece")
    return {
        "id": product.get("id"),
        "name": product.get("name"),
        "brand": product.get("brand") or "Unknown",
        "category": product.get("category") or "",
        "price": float(product.get("price") or 0),
        "pack_size": product.get("pack_size") or "",
        "pack_quantity": pack[0],
        "pack_unit": pack[1],
        "availability": product.get("availability") or "in_stock",
        "availability_source": "sample_catalogue_static",
        "source": "sample",
        "image_url": product.get("image") or "",
        "ranking_score": float(ranking_score or 0),
        "similarity": float(similarity or 0),
        "match_explanation": explanation or "",
        "matching_method": method or "none",
    }


def _find_substitution(requirement: dict, products: list[dict], ranker) -> Optional[dict]:
    """Find a reviewable, category-compatible substitute for an unmatched ingredient.

    Returns None when no reasonable compatible candidate exists. The result is
    a suggestion only; it is never applied to the basket automatically.
    """
    matches = ranker.search(requirement["name"], top_k=5)
    compatible = [
        m for m in matches
        if _is_category_compatible(requirement["name"], m["product"])
    ]
    for candidate in compatible:
        if candidate["ranking_score"] < LOW_CONFIDENCE_THRESHOLD:
            continue
        product = candidate["product"]
        if str(product.get("name", "")).strip().lower() == str(requirement.get("name", "")).strip().lower():
            continue
        return {
            "product": _product_info(
                product,
                candidate["ranking_score"],
                candidate["similarity"],
                candidate["match_explanation"],
                candidate["matching_method"],
            ),
            "reason": (
                "Category-compatible substitute suggestion for an unmatched "
                "ingredient; review before accepting."
            ),
            "requires_review": True,
        }
    return None


def _is_category_compatible(ingredient_name: str, product: dict) -> bool:
    """Category compatibility using the shared ingredient-identity rules."""
    from app.recipe_intelligence.ingredient_identity import _category_compatible

    return _category_compatible(ingredient_name, product)


def _process_requirement(
    requirement: dict,
    products: list[dict],
    ranker,
    enable_substitutions: bool,
) -> dict:
    """Match and price a single consolidated requirement."""
    matches = ranker.search(requirement["name"], top_k=5)
    match = match_ingredient(requirement["name"], matches)

    if match.status == UNMATCHED:
        suggestion = None
        if enable_substitutions:
            suggestion = _find_substitution(requirement, products, ranker)
        unmatched = {
            "ingredient_id": requirement["ingredient_id"],
            "name": requirement["name"],
            "normalized_name": requirement["normalized_name"],
            "required_quantity": requirement["quantity"],
            "required_unit": requirement["unit"],
            "unit_category": requirement["unit_category"],
            "matching_status": UNMATCHED,
            "match_score": float(match.score or 0),
            "explanation": match.explanation or "No compatible product found",
            "substitution_suggestion": suggestion,
            "review_required": True,
        }
        return {"kind": "unmatched", "unmatched": unmatched}

    product_info = _product_info(
        match.product,
        match.score,
        float(match.score or 0),
        match.explanation,
        match.matching_method,
    )

    pack = parse_pack_size(product_info.get("pack_size"))
    if pack is None:
        pack_plan = {
            "packs_needed": None,
            "purchase_quantity": None,
            "excess_quantity": None,
            "purchase_unit": None,
            "cost_status": "missing_pack",
            "notes": ["Product has no usable pack size; purchase quantity left unestimated."],
        }
    else:
        pack_plan = _pack_plan(requirement, pack[0], pack[1])

    packs_needed = pack_plan["packs_needed"]
    line_total = None
    if packs_needed is not None:
        unit_price = Decimal(str(product_info["price"]))
        line_total = _money(unit_price * Decimal(packs_needed))

    review_required = match.status == LOW_CONFIDENCE
    notes = list(pack_plan.get("notes", []))
    if review_required:
        notes.insert(0, "Low-confidence match; review before purchase.")
    if packs_needed is None:
        notes.append("Cost not estimated because pack quantity is unavailable/incompatible.")

    line = {
        "ingredient_id": requirement["ingredient_id"],
        "name": requirement["name"],
        "normalized_name": requirement["normalized_name"],
        "required_quantity": requirement["quantity"],
        "required_unit": requirement["unit"],
        "unit_category": requirement["unit_category"],
        "matching_status": match.status,
        "match_score": float(match.score or 0),
        "product": product_info,
        "packs_needed": packs_needed,
        "purchase_quantity": pack_plan["purchase_quantity"],
        "purchase_unit": pack_plan["purchase_unit"],
        "excess_quantity": pack_plan["excess_quantity"],
        "line_total": line_total,
        "currency": CURRENCY,
        "cost_status": pack_plan["cost_status"],
        "substitution_suggestion": None,
        "review_required": review_required,
        "notes": notes,
    }
    return {"kind": "line", "line": line}


# ---------------------------------------------------------------------------
# Public orchestration
# ---------------------------------------------------------------------------

def _plan_recipe(request) -> dict:
    """Plan a single recipe request, returning the plan dict."""
    from app.recipe_intelligence.recipe_service import (
        plan_recipe,
        plan_recipe_with_servings,
    )

    if request.servings is not None:
        return plan_recipe_with_servings(request.query, int(request.servings))
    return plan_recipe(request.query)


def optimize_basket(
    recipe_requests: list,
    include_optional: bool = True,
    enable_substitutions: bool = False,
) -> dict:
    """Build an optimized basket from recipe plan requests.

    Raises ``ValueError`` if any recipe cannot be planned (invalid input).
    Money is computed with :class:`decimal.Decimal` and returned as Decimal;
    the API layer serializes money as 2-decimal strings.
    """
    products = load_sample_catalogue()
    ranker = get_shared_semantic_search(products)

    ingredient_lists: list[list[dict]] = []
    recipe_summaries: list[dict] = []
    errors: list[str] = []

    for request in recipe_requests:
        try:
            plan = _plan_recipe(request)
        except Exception as exc:  # noqa: BLE001 - surfaced as invalid input
            errors.append(f"{request.query!r}: {exc}")
            continue

        if not plan.get("parsed_successfully"):
            errors.append(f"{request.query!r}: {plan.get('error') or 'failed to parse'}")
            continue

        recipe_meta = plan.get("recipe", {})
        tagged_ingredients: list[dict] = []
        for ing in plan.get("ingredients", []):
            tagged = dict(ing)
            tagged["recipe_id"] = recipe_meta.get("id", "")
            tagged["recipe_name"] = recipe_meta.get("name", "")
            tagged["servings"] = int(plan.get("servings", recipe_meta.get("default_servings", 2)))
            tagged_ingredients.append(tagged)

        ingredient_lists.append(tagged_ingredients)
        recipe_summaries.append(
            {
                "recipe_id": recipe_meta.get("id", ""),
                "recipe_name": recipe_meta.get("name", ""),
                "servings": int(plan.get("servings", recipe_meta.get("default_servings", 2))),
                "default_servings": int(recipe_meta.get("default_servings", 2)),
                "ingredient_count": len(plan.get("ingredients", [])),
                "parsed_successfully": True,
                "error": None,
            }
        )

    if errors:
        raise ValueError("; ".join(errors))

    requirements = consolidate_recipe_ingredients(ingredient_lists, include_optional=include_optional)

    line_items: list[dict] = []
    unmatched: list[dict] = []
    total = Decimal("0")
    total_packs = 0
    unestimated = 0
    matched_count = 0
    low_confidence_count = 0

    for requirement in requirements:
        result = _process_requirement(requirement, products, ranker, enable_substitutions)
        if result["kind"] == "unmatched":
            unmatched.append(result["unmatched"])
            continue

        line = result["line"]
        line_items.append(line)
        if line["matching_status"] == LOW_CONFIDENCE:
            low_confidence_count += 1
        else:
            matched_count += 1

        if line["line_total"] is not None:
            total += line["line_total"]
        else:
            unestimated += 1

        if line["packs_needed"] is not None:
            total_packs += line["packs_needed"]

    summary = {
        "recipe_count": len(recipe_summaries),
        "line_item_count": len(line_items),
        "matched_count": matched_count,
        "low_confidence_count": low_confidence_count,
        "unmatched_count": len(unmatched),
        "total_packs": total_packs if total_packs > 0 else None,
        "estimated_total_cost": _money(total),
        "unestimated_items": unestimated,
        "currency": CURRENCY,
        "cost_basis": "estimated_catalogue",
        "availability_basis": "sample_catalogue_static",
        "note": (
            "Estimated catalogue prices and sample-catalogue availability, not live "
            "retailer prices or real-time availability."
        ),
    }

    return {
        "basket_id": uuid.uuid4().hex[:12],
        "recipes": recipe_summaries,
        "requirements": requirements,
        "line_items": line_items,
        "unmatched_ingredients": unmatched,
        "summary": summary,
    }


class BasketOptimizer:
    """Stateless facade around :func:`optimize_basket` for programmatic use."""

    def optimize(
        self,
        recipe_requests: list,
        include_optional: bool = True,
        enable_substitutions: bool = False,
    ) -> dict:
        return optimize_basket(
            recipe_requests,
            include_optional=include_optional,
            enable_substitutions=enable_substitutions,
        )


__all__ = [
    "BasketOptimizer",
    "optimize_basket",
    "consolidate_recipe_ingredients",
    "compute_pack_optimization",
    "generate_requirement_id",
]