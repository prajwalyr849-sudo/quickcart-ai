"""Product intelligence for Ask QuickCart.

Connects generated shopping requirements to the existing product catalogue
using the existing semantic search engine. Never fabricates products, prices
or availability.
"""

from __future__ import annotations

from typing import Optional

from app.personal_shopping.need_generator import (
    generate_requirements,
    generate_travel_checklist,
    build_safety_notes,
)
from app.personal_shopping.schemas import (
    AskQuickCartResponse,
    ProductRecommendation,
    SituationUnderstanding,
)
from app.personal_shopping.situation_understanding import understand_situation
from app.product_intelligence.sample_catalogue import load_sample_catalogue
from app.product_intelligence.semantic_search import get_shared_semantic_search

#: Minimum ranking score for a product to be considered a confident match.
CONFIDENT_THRESHOLD = 0.35
#: Minimum ranking score to include a product at all (low confidence).
LOW_CONFIDENCE_THRESHOLD = 0.15

#: Mapping from requirement keywords to semantic search boost terms.
REQUIREMENT_SEARCH_TERMS: dict[str, str] = {
    "sunscreen": "sunscreen SPF sun protection",
    "toiletry kit": "toiletry kit travel bag organizer",
    "reusable water bottle": "water bottle drinking bottle",
    "travel pouch": "travel pouch organizer bag",
    "personal hygiene essentials": "soap shampoo toothpaste hygiene",
    "insect repellent": "insect repellent mosquito",
    "bed-bug-rated mattress encasement": "mattress encasement protector",
    "labelled pest-control product for bed bugs": "bed bug pest control spray",
    "laundry detergent": "laundry detergent washing powder",
    "vacuum cleaner bags": "vacuum cleaner bags cleaning",
    "protective gloves": "protective gloves cleaning gloves",
    "zippered pillow encasement": "pillow encasement protector",
    "labelled cockroach bait": "cockroach bait gel pest control",
    "mould remover cleaner": "mould remover cleaner bathroom",
    "labelled rodent traps": "mouse trap rat trap rodent",
    "mosquito repellent": "mosquito repellent cream liquid",
    "mosquito net": "mosquito net screen",
    "gentle face cleanser": "face wash cleanser skin care",
    "moisturizer": "moisturizer body lotion skin care",
    "acne cleanser": "acne cleanser face wash",
    "spot treatment": "acne spot treatment cream",
    "shampoo": "shampoo hair care",
    "conditioner": "conditioner hair care",
    "toothpaste": "toothpaste oral care",
    "toothbrush": "toothbrush oral care",
    "dental floss": "dental floss oral care",
    "shaving cream": "shaving cream shaving gel",
    "razor": "razor shaving",
    "makeup remover": "makeup remover cleanser",
    "birthday cake": "cake bakery birthday",
    "candles": "candle decoration",
    "paper plates": "paper plates disposable",
    "napkins": "napkins tissue paper",
    "snacks": "snacks biscuits chips",
    "beverages": "beverages juice water soft drink",
    "disposable cutlery": "disposable cutlery plates cups",
    "exercise mat": "exercise mat yoga mat",
    "resistance bands": "resistance band exercise band",
    "water bottle": "water bottle drinking bottle",
    "towel": "towel bath towel gym towel",
    "protein supplement": "protein powder supplement",
    "running shoes": "running shoes sports shoes",
    "yoga mat": "yoga mat exercise mat",
    "dumbbells": "dumbbell weight exercise",
    "toothbrush and toothpaste": "toothbrush toothpaste oral care",
    "soap": "soap bath soap hygiene",
    "bed sheets": "bed sheet bedding cotton",
    "pillow": "pillow sleeping pillow",
    "storage container": "storage box container plastic",
    "desk lamp": "desk lamp table lamp",
    "cooking oil": "cooking oil sunflower groundnut",
    "salt and spices": "salt spices turmeric chilli",
    "rice or grains": "rice grains basmati",
    "dal or pulses": "dal pulses lentil",
    "cooking utensils": "cooking utensils kitchen",
    "plates and bowls": "plates bowls dinnerware",
    "drinking water": "drinking water bottled water",
    "boxes and packing tape": "packing box tape moving",
    "trash bags": "trash bags garbage bags",
    "basic groceries": "rice dal oil salt groceries",
    "cleaning supplies": "floor cleaner dishwashing liquid cleaning",
}

#: Hard category constraints per requirement keyword.
#: Semantic similarity alone must never override these categories.
#: Requirements not listed here are matched without category restriction
#: (backward-compatible behavior for grocery and other situations).
REQUIREMENT_ALLOWED_CATEGORIES: dict[str, set[str]] = {
    # Sun protection products only (never spices/condiments such as saffron)
    "sunscreen": {"sun_care"},
    "sunglasses": {"sun_care"},
    # Toiletry kits match travel and personal-care products only
    "toiletry kit": {"travel_accessories", "personal_care"},
    # Travel organisers match luggage/travel-organisation products only
    "travel pouch": {"travel_accessories"},
    "travel organiser": {"travel_accessories"},
    "travel organizer": {"travel_accessories"},
    # Reusable bottles only, never ordinary bottled water
    "reusable water bottle": {"travel_accessories"},
    "water bottle": {"travel_accessories"},
    # Personal-care products only (never household hygiene)
    "personal hygiene essentials": {"personal_care"},
    "toothbrush and toothpaste": {"personal_care"},
    "soap": {"personal_care"},
    "shampoo": {"personal_care"},
    # Mosquito / insect protection products only
    "insect repellent": {"insect_protection"},
    "mosquito repellent": {"insect_protection"},
    # Travel first-aid / accessories only
    "basic first-aid kit": {"travel_accessories"},
    "beach towel": {"travel_accessories"},
    "hand sanitizer": {"personal_care"},
}


def _confidence_tier(score: float) -> str:
    """Convert a ranking score into a human-readable confidence tier."""
    if score >= CONFIDENT_THRESHOLD:
        return "high"
    if score >= LOW_CONFIDENCE_THRESHOLD:
        return "medium"
    return "low"


def _map_requirement_to_search_term(requirement: str) -> str:
    """Map a requirement string to an optimised semantic search term."""
    req_lower = requirement.lower().strip()
    # Remove quantity hints like "(x3 for 5 days)"
    req_clean = req_lower.split("(")[0].strip()

    # Direct mapping
    if req_clean in REQUIREMENT_SEARCH_TERMS:
        return REQUIREMENT_SEARCH_TERMS[req_clean]

    # Substring matching against known keys
    for key, term in REQUIREMENT_SEARCH_TERMS.items():
        if key in req_clean or req_clean in key:
            return term

    # Fallback: use the requirement text itself (minus parentheticals)
    return req_clean


def _map_requirement_to_category(requirement: str) -> Optional[set[str]]:
    """Map a requirement to its allowed product categories.

    Returns None when no category constraint applies (backward-compatible
    matching for grocery and other situations). Returns an empty set when
    the requirement is known but has no suitable catalogue category, which
    makes the search return no compatible products (explicit no-match).
    """
    req_lower = requirement.lower().strip()
    req_clean = req_lower.split("(")[0].strip()

    # Direct mapping
    if req_clean in REQUIREMENT_ALLOWED_CATEGORIES:
        return REQUIREMENT_ALLOWED_CATEGORIES[req_clean]

    # Substring matching against known keys
    for key, categories in REQUIREMENT_ALLOWED_CATEGORIES.items():
        if key in req_clean or req_clean in key:
            return categories

    return None


def match_requirement_to_products(
    requirement: str,
    top_k: int = 3,
) -> list[dict]:
    """Search the catalogue for products matching a single requirement.

    Args:
        requirement: A shopping requirement string.
        top_k: Maximum number of products to return.

    Returns:
        A list of match dicts from the semantic search engine.
    """
    products = load_sample_catalogue()
    search = get_shared_semantic_search(products)
    query = _map_requirement_to_search_term(requirement)
    allowed_categories = _map_requirement_to_category(requirement)
    # Hard category constraint: incompatible products are excluded by the
    # search engine even when semantic similarity is high.
    ranked = search.search(query, top_k=top_k * 2, allowed_categories=allowed_categories)
    return ranked


def build_recommendations(
    understanding: dict,
    requirements: list[str],
) -> tuple[list[ProductRecommendation], list[str], list[str]]:
    """Build product recommendations from shopping requirements.

    Args:
        understanding: Situation understanding dict.
        requirements: List of requirement strings.

    Returns:
        Tuple of (recommendations, unavailable_requirements,
        low_confidence_requirements).
    """
    products = load_sample_catalogue()
    search = get_shared_semantic_search(products)

    recommendations: list[ProductRecommendation] = []
    unavailable: list[str] = []
    low_confidence: list[str] = []
    seen_product_ids: set[int | str] = set()

    budget_inr = understanding.get("budget_inr")

    for requirement in requirements:
        ranked = match_requirement_to_products(requirement, top_k=3)

        # Filter out already-recommended products
        best_match: Optional[dict] = None
        for match in ranked:
            product = match["product"]
            pid = product.get("id")
            if pid in seen_product_ids:
                continue
            score = match.get("ranking_score", 0.0)
            if score >= LOW_CONFIDENCE_THRESHOLD:
                best_match = match
                break

        if best_match is None:
            # No compatible catalogue product exists for this requirement.
            # Report an explicit no-match instead of substituting an
            # unrelated product just to fill the recommendation list.
            unavailable.append(requirement)
            continue

        product = best_match["product"]
        pid = product.get("id")
        score = best_match.get("ranking_score", 0.0)
        similarity = best_match.get("similarity", 0.0)

        seen_product_ids.add(pid)

        price = float(product.get("price") or 0)

        # Budget check
        if budget_inr is not None and price > budget_inr:
            unavailable.append(f"{requirement} (above budget: ₹{price:.0f})")
            continue

        if score < CONFIDENT_THRESHOLD:
            low_confidence.append(requirement)

        # Suggest quantity based on duration/people
        duration = understanding.get("duration_days")
        people = understanding.get("num_people")
        suggested_quantity = 1
        if duration and duration > 1:
            suggested_quantity = min(duration, 7)
        if people and people > 1:
            suggested_quantity = max(suggested_quantity, people)

        # Build "why recommended" explanation
        explanation = best_match.get("match_explanation", "")
        why = (
            f"Matched to '{requirement}' — {explanation}. "
            f"Category: {product.get('category', 'general')}."
        )

        recommendations.append(
            ProductRecommendation(
                id=pid,
                name=str(product.get("name", "Unknown product")),
                brand=str(product.get("brand", "Unknown")),
                price=price,
                category=str(product.get("category", "")),
                pack_size=str(product.get("pack_size", "")),
                availability=str(product.get("availability", "in_stock")),
                image_url=str(product.get("image", "") or product.get("link", "")),
                source=str(product.get("source", "sample")),
                similarity=round(similarity, 4),
                ranking_score=round(score, 4),
                match_explanation=explanation,
                matching_method=best_match.get("matching_method", "semantic"),
                why_recommended=why,
                suggested_quantity=suggested_quantity,
                confidence_tier=_confidence_tier(score),
            )
        )

    return recommendations, unavailable, low_confidence


def process_ask_quickcart(raw_query: str) -> AskQuickCartResponse:
    """End-to-end processing for an Ask QuickCart request.

    Args:
        raw_query: User's natural language situation description.

    Returns:
        A fully populated AskQuickCartResponse.
    """
    import uuid

    request_id = f"qs_{uuid.uuid4().hex[:12]}"

    # Step 1: Understand the situation
    understanding_dict = understand_situation(raw_query)
    understanding = SituationUnderstanding(**understanding_dict)

    # Step 2: Generate shopping requirements
    requirements = generate_requirements(understanding_dict)
    understanding_dict["shopping_requirements"] = requirements
    # Rebuild so the response carries the populated requirements.
    understanding = SituationUnderstanding(**understanding_dict)

    # Travel checklist (destination- and context-based, sectioned)
    travel_checklist: Optional[dict] = None
    if understanding_dict.get("intent_category") == "travel":
        travel_checklist = generate_travel_checklist(understanding_dict)

    # Step 3: Match to products
    recommendations, unavailable, low_confidence = build_recommendations(
        understanding_dict, requirements
    )

    # Step 4: Safety notes
    safety_notes = build_safety_notes(understanding_dict)

    # Step 5: Estimated total
    estimated_total = sum(rec.price * (rec.suggested_quantity or 1) for rec in recommendations)

    return AskQuickCartResponse(
        request_id=request_id,
        understanding=understanding,
        recommendations=recommendations,
        unavailable_requirements=unavailable,
        low_confidence_requirements=low_confidence,
        safety_notes=safety_notes,
        estimated_total=round(estimated_total, 2),
        travel_checklist=travel_checklist,
    )
