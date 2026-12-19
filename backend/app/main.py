"""FastAPI application entry point for QuickCart AI."""
import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)


def _resolve_cors_settings() -> tuple[list[str], bool]:
    """Resolve allowed CORS origins from the ``CORS_ORIGINS`` env var.

    ``CORS_ORIGINS`` accepts a comma-separated list of origins (for example
    ``https://quickcart.vercel.app,https://preview.example.vercel.app``).
    When unset or empty it defaults to ``*`` for local development. A wildcard
    is never combined with ``allow_credentials`` because browsers reject that
    combination and it would reflect arbitrary origins.
    """
    raw = os.environ.get("CORS_ORIGINS", "").strip()
    if not raw:
        return ["*"], False

    origins = [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]
    if not origins or "*" in origins:
        return ["*"], False
    return origins, True

# Basket optimization request schema (shared Pydantic model). Imported at
# module level so FastAPI can resolve it as the endpoint annotation.
from app.basket_optimization.schemas import BasketPlanRequest

# Travel planner request schema (shared Pydantic model). Imported at module
# level so FastAPI can resolve it as the endpoint annotation.
from app.travel_planner.schemas import TripPlanRequest

# Event & celebration planner request schema (shared Pydantic model).
from app.event_planner.schemas import EventPlanRequest


# ---------------------------------------------------------------------------
# Ingredient-to-Product Category Compatibility Mapping
# ---------------------------------------------------------------------------
# Maps ingredient categories to allowed product categories for matching.
# Prevents cross-category mismatches (e.g., vegetables → oils, water → cleaning products).
INGREDIENT_CATEGORY_MAP: dict[str, set[str]] = {
    # Vegetables
    "carrots": {"vegetables"},
    "carrot": {"vegetables"},
    "peas": {"vegetables", "pulses"},
    "green peas": {"vegetables", "pulses"},
    "beans": {"vegetables", "pulses"},
    "green beans": {"vegetables"},
    "potatoes": {"vegetables"},
    "potato": {"vegetables"},
    "onions": {"vegetables"},
    "onion": {"vegetables"},
    "tomatoes": {"vegetables"},
    "tomato": {"vegetables"},
    "ginger": {"vegetables", "spices"},
    "garlic": {"vegetables", "spices"},
    "green chilies": {"vegetables", "spices"},
    "green chili": {"vegetables", "spices"},
    "chilies": {"vegetables", "spices"},
    "chili": {"vegetables", "spices"},
    "mint": {"vegetables", "herbs"},
    "coriander": {"vegetables", "herbs", "spices"},
    "fresh coriander": {"vegetables", "herbs"},
    "coriander leaves": {"vegetables", "herbs"},
    "curry leaves": {"vegetables", "herbs"},
    "spinach": {"vegetables"},
    "cauliflower": {"vegetables"},
    "cabbage": {"vegetables"},
    "bell pepper": {"vegetables"},
    "capsicum": {"vegetables"},

    # Grains & Rice
    "basmati rice": {"grains"},
    "rice": {"grains"},
    "idli rice": {"grains"},
    "sona masuri": {"grains"},
    "sona masoori": {"grains"},
    "wheat flour": {"grains"},
    "atta": {"grains"},
    "maida": {"grains"},
    "poha": {"grains"},
    "dalia": {"grains"},
    "rava": {"grains"},
    "semolina": {"grains"},

    # Pulses & Dals
    "toor dal": {"pulses"},
    "pigeon pea": {"pulses"},
    "moong dal": {"pulses"},
    "masoor dal": {"pulses"},
    "chana dal": {"pulses"},
    "urad dal": {"pulses"},
    "rajma": {"pulses"},
    "kabuli chana": {"pulses"},
    "chickpeas": {"pulses"},
    "besan": {"pulses"},
    "gram flour": {"pulses"},

    # Dairy
    "paneer": {"dairy"},
    "milk": {"dairy"},
    "yogurt": {"dairy"},
    "curd": {"dairy"},
    "cream": {"dairy"},
    "fresh cream": {"dairy"},
    "butter": {"dairy"},
    "ghee": {"dairy"},
    "cheese": {"dairy"},
    "buttermilk": {"dairy"},

    # Oils & Fats
    "ghee or oil": {"oils", "dairy"},
    "oil": {"oils"},
    "cooking oil": {"oils"},
    "mustard oil": {"oils"},
    "groundnut oil": {"oils"},
    "sunflower oil": {"oils"},
    "coconut oil": {"oils"},

    # Spices
    "salt": {"essentials", "spices"},
    "turmeric": {"spices"},
    "turmeric powder": {"spices"},
    "red chili powder": {"spices"},
    "chili powder": {"spices"},
    "coriander powder": {"spices"},
    "cumin seeds": {"spices"},
    "cumin": {"spices"},
    "mustard seeds": {"spices"},
    "garam masala": {"spices"},
    "biriyani masala": {"spices"},
    "asafoetida": {"spices"},
    "hing": {"spices"},
    "fenugreek seeds": {"spices"},
    "bay leaves": {"spices"},
    "cinnamon": {"spices"},
    "cardamom": {"spices"},
    "cloves": {"spices"},
    "black pepper": {"spices"},
    "pepper": {"spices"},
    "saffron": {"spices"},
    "kasuri methi": {"spices"},

    # Protein
    "chicken": {"meat"},
    "chicken pieces": {"meat"},
    "mutton": {"meat"},
    "fish": {"meat"},
    "eggs": {"protein", "dairy"},

    # Nuts
    "cashews": {"nuts", "dry fruits"},
    "cashew": {"nuts", "dry fruits"},

    # Beverages
    "water": {"beverages"},
    "drinking water": {"beverages"},

    # Bakery
    "bread": {"bakery"},
    "pav": {"bakery"},
    "buns": {"bakery"},

    # Fruits
    "lemon": {"fruits"},
    "lime": {"fruits"},
    "coconut": {"fruits"},
    "tamarind": {"fruits", "condiments"},

    # Other
    "sugar": {"essentials"},
    "jaggery": {"essentials"},
    "vinegar": {"condiments", "essentials"},
    "baking soda": {"essentials"},
    "amchur": {"spices"},
    "dry mango powder": {"spices"},
    "rice flour": {"grains"},
    "tea bag": {"beverages"},
    "drumsticks": {"vegetables"},
    "sambar powder": {"spices"},
    "dried red chilies": {"spices"},
    "red chilies": {"spices"},
    "rasam powder": {"spices"},
    "poppy seeds": {"spices"},
    "fennel seeds": {"spices"},
    "coconut milk": {"dairy"},
    "ragi flour": {"grains"},
    "finger millet": {"grains"},
    "roasted chana dal": {"pulses"},
}


def _normalize_ingredient_name(name: str) -> str:
    """Normalize ingredient name for category lookup."""
    return name.lower().strip()


def _get_allowed_categories(ingredient_name: str) -> set[str]:
    """Get allowed product categories for an ingredient."""
    normalized = _normalize_ingredient_name(ingredient_name)

    # Direct match
    if normalized in INGREDIENT_CATEGORY_MAP:
        return INGREDIENT_CATEGORY_MAP[normalized]

    # Partial match - check if any key is contained in the ingredient name
    for key, categories in INGREDIENT_CATEGORY_MAP.items():
        if key in normalized or normalized in key:
            return categories

    # Default: allow all categories if no specific mapping (fallback)
    return set()


def _filter_compatible_matches(ingredient_name: str, matches: list[dict]) -> list[dict]:
    """Filter matches to only include products from compatible categories.

    Args:
        ingredient_name: The ingredient being matched
        matches: List of match dicts from semantic search

    Returns:
        Filtered list of compatible matches
    """
    allowed_categories = _get_allowed_categories(ingredient_name)

    # If no specific categories mapped, allow all (backward compatibility)
    if not allowed_categories:
        return matches

    filtered = []
    for match in matches:
        product_category = (match["product"].get("category") or "").lower()
        if product_category in allowed_categories:
            filtered.append(match)

    return filtered


# ---------------------------------------------------------------------------


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="QuickCart AI API",
        version="0.1.0",
        description="AI-powered grocery shopping and basket optimization backend",
    )

    # CORS middleware - allow origins configured via CORS_ORIGINS.
    # Defaults to "*" (credentials disabled) for local development; set
    # CORS_ORIGINS to the deployed frontend origin(s) in production.
    cors_origins, cors_credentials = _resolve_cors_settings()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=cors_credentials,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Health endpoints ---

    @app.get("/health", tags=["health"], summary="Health check endpoint")
    async def health_check():
        """Return the health status of the application."""
        return {"status": "ok"}

    @app.get("/api/v1/health", tags=["v1"], summary="API v1 health check")
    async def api_v1_health():
        """Return the API v1 health status."""
        return {"status": "ok", "version": "0.1.0"}

    # --- Grocery Understanding ---

    @app.post(
        "/api/v1/normalize",
        tags=["grocery-understanding"],
        summary="Normalize grocery quantities with pantry stock deduction and pack optimization",
    )
    async def normalize_grocery(request: dict):
        """Normalize a grocery purchase request, deducting pantry stock and calculating pack requirements.

        Accepts a JSON payload with:
        - item_name: Name of the grocery item
        - required_quantity: Quantity needed
        - required_unit: Unit of the required quantity (kg, g, l, ml, piece)
        - pantry_quantity: Existing quantity in pantry (optional, default 0)
        - pantry_unit: Unit of pantry quantity (required if pantry_quantity > 0)
        - pack_quantity: Pack size for purchase (optional)
        - pack_unit: Unit of pack size (required if pack_quantity specified)

        Returns normalized quantities, remaining needs, and pack purchasing recommendations.
        """
        from fastapi import HTTPException

        from app.grocery_understanding.schemas import NormalizeRequest
        from app.grocery_understanding.quantity_normalizer import calculate_purchase_quantity

        try:
            normalize_request = NormalizeRequest(**request)
        except Exception as exc:
            raise HTTPException(status_code=422, detail=str(exc))

        try:
            result = calculate_purchase_quantity(
                required_quantity=normalize_request.required_quantity,
                required_unit=normalize_request.required_unit,
                pantry_quantity=normalize_request.pantry_quantity,
                pantry_unit=normalize_request.pantry_unit,
                pack_quantity=normalize_request.pack_quantity,
                pack_unit=normalize_request.pack_unit,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

        from app.grocery_understanding.schemas import NormalizeResponse

        return NormalizeResponse(
            item_name=normalize_request.item_name,
            required_quantity=result["required_quantity"],
            required_unit=result["required_unit"],
            pantry_quantity=result["pantry_quantity"],
            remaining_quantity=result["remaining_quantity"],
            packs_needed=result["packs_needed"],
            purchase_quantity=result["purchase_quantity"],
            excess_quantity=result["excess_quantity"],
            purchase_unit=result["purchase_unit"],
        )

    # --- Recipe Intelligence ---

    @app.post(
        "/api/v1/recipes/plan",
        tags=["recipe-intelligence"],
        summary="Plan a recipe with ingredient scaling",
    )
    async def plan_recipe_endpoint(request: dict):
        """Plan a recipe based on natural language request with ingredient scaling.

        Accepts a JSON payload with:
        - query: Natural language recipe request (e.g. "Chicken biryani for 10 people")
        - servings: Optional override for the number of servings

        Returns a structured recipe plan with scaled ingredient quantities,
        cooking instructions, and dietary information.

        The endpoint:
        1. Parses the natural language query to identify dish and serving count
        2. Retrieves the recipe from the local recipe database
        3. Scales all ingredient quantities to the requested serving size
        4. Returns cooking instructions and dietary information
        """
        from fastapi import HTTPException

        try:
            query = request.get("query", "")
            if not query:
                raise ValueError("Query is required")

            servings = request.get("servings")
            # Plan the recipe using the service
            from app.recipe_intelligence.recipe_service import plan_recipe, plan_recipe_with_servings

            if servings is not None:
                result = plan_recipe_with_servings(query, int(servings))
            else:
                result = plan_recipe(query)

            if not result["parsed_successfully"]:
                raise HTTPException(
                    status_code=422,
                    detail=result.get("error", "Failed to parse recipe request"),
                )

            # matched_products and per-ingredient matching_status are already
            # computed consistently by recipe_service.plan_recipe / plan_recipe_with_servings
            # using the shared ingredient-identity and matching module.
            if "matched_products" not in result or result["matched_products"] is None:
                result["matched_products"] = {}

            return result

        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Recipe planning failed: {str(exc)}",
            )

    @app.get(
        "/api/v1/recipes/",
        tags=["recipe-intelligence"],
        summary="List all available recipes for recipe selection",
    )
    async def list_recipes_endpoint():
        """Return the curated recipe catalogue (id, name, default servings, metadata).

        Read-only; does not modify recipe data or any calculations.
        """
        from app.recipe_intelligence.recipe_database import list_recipes

        recipes = [
            {
                "id": recipe.get("recipe_id", ""),
                "name": recipe.get("recipe_name") or recipe.get("name", ""),
                "default_servings": recipe.get("original_servings") or recipe.get("default_servings") or 2,
                "region": recipe.get("region", ""),
                "meal_category": recipe.get("meal_category", ""),
                "cuisine": recipe.get("cuisine", ""),
                "difficulty": recipe.get("difficulty", ""),
                "cooking_time": recipe.get("cooking_time"),
                "dietary_type": recipe.get("dietary_type") or [],
            }
            for recipe in list_recipes()
        ]
        return {"recipes": recipes, "total": len(recipes)}

    # --- Basket Optimization (Phase 1 Step 5) ---

    @app.post(
        "/api/v1/basket/plan",
        tags=["basket-optimization"],
        summary="Build an optimized shopping basket from one or more recipes",
    )
    async def plan_basket_endpoint(request: "BasketPlanRequest"):
        """Build an optimized basket from single or multiple recipe plans.

        Accepts a JSON payload with:
        - recipes: list of {query, servings?} (empty list yields an empty basket)
        - include_optional: include optional recipe ingredients (default true)
        - enable_substitutions: compute reviewable substitute suggestions for
          unmatched ingredients (default false; never applied automatically)

        Returns consolidated requirements, priced line items, unmatched
        ingredients for review, and an estimated total. Costs are estimated
        catalogue prices (not live retailer prices); availability is
        sample-catalogue data (not real-time). Money is serialized as 2-decimal
        strings; all internal arithmetic uses Decimal.
        """
        from fastapi import HTTPException

        from app.basket_optimization.engine import optimize_basket
        from app.basket_optimization.schemas import BasketResponse

        try:
            payload = optimize_basket(
                request.recipes,
                include_optional=request.include_optional,
                enable_substitutions=request.enable_substitutions,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

        return BasketResponse(**payload)

    # --- Travel Grocery Planner ---

    @app.post(
        "/api/v1/trip-plan",
        tags=["travel-planner"],
        summary="Generate a personalised travel grocery basket and meal plan",
    )
    async def plan_trip_endpoint(request: "TripPlanRequest"):
        """Generate a personalised travel grocery plan.

        Accepts a JSON payload with destination, duration, travellers, meals
        per day, optional budget, accommodation context and food arrangement.
        Returns a day-by-day meal plan, an intelligent quantity calculation
        (including drinking water), a category-organised priced basket matched
        against the sample catalogue, and budget handling (maximum budget, not
        a spend target).

        Prices are illustrative catalogue estimates, not live retailer prices;
        no real order is placed.
        """
        from fastapi import HTTPException

        from app.travel_planner.schemas import TripPlanRequest
        from app.travel_planner.engine import plan_trip

        try:
            return plan_trip(
                destination=request.destination,
                duration_days=request.duration_days,
                travellers=request.travellers,
                meals_per_day=request.meals_per_day,
                budget_inr=request.budget_inr,
                accommodation=request.accommodation,
                food_arrangement=request.food_arrangement,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

    # --- Event & Celebration Planner endpoint ---

    @app.post(
        "/api/v1/event-plan",
        tags=["event-planner"],
        summary="Generate a personalised event shopping list with live product matching",
    )
    async def plan_event_endpoint(request: "EventPlanRequest"):
        """Generate a personalised event shopping plan.

        Accepts a JSON payload with occasion, guest count, duration, event type,
        food preferences, dietary requirements, menu choices, selected shopping
        categories, snacks, beverages, budget, indoor/outdoor setting, existing
        supplies, live-search preference and selected retailer platforms.
        Returns calculated requirements, a category-organised priced basket
        matched against the sample catalogue, retailer comparison (when live
        data is available), and budget handling.

        Prices are illustrative catalogue estimates when live provider data is
        unavailable; no real order is placed.
        """
        from fastapi import HTTPException

        from app.event_planner.engine import plan_event

        try:
            return plan_event(
                request,
                use_live=request.use_live,
                live_platforms=request.live_platforms,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

    # --- Products catalogue endpoint ---

    @app.get(
        "/api/v1/products/",
        tags=["v1"],
        summary="Get product catalogue",
    )
    async def list_products():
        """Return the sample product catalogue."""
        from app.product_intelligence.sample_catalogue import load_sample_catalogue

        products = load_sample_catalogue()
        return {
            "products": products,
            "total": len(products),
        }

    @app.post(
        "/api/v1/products/semantic-search",
        tags=["v1"],
        summary="Semantically rank local demo catalogue products",
    )
    async def semantic_product_search(request: dict):
        """Rank local sample catalog products without using the live provider."""
        query = str(request.get("query", "")).strip()
        top_k = request.get("top_k", 5)
        try:
            top_k = max(1, min(int(top_k), 50))
        except (TypeError, ValueError):
            top_k = 5
        if not query:
            return {
                "query": "",
                "products": [],
                "total": 0,
                "live": False,
                "error": "Query is required",
            }

        from app.product_intelligence.sample_catalogue import load_sample_catalogue
        from app.product_intelligence.semantic_search import get_shared_semantic_search

        ranked = get_shared_semantic_search(load_sample_catalogue()).search(query, top_k=top_k)
        products = []
        for match in ranked:
            product = match["product"]
            products.append(
                {
                    "id": product.get("id"),
                    "name": product.get("name"),
                    "brand": product.get("brand") or "Unknown",
                    "price": float(product.get("price") or 0),
                    "availability": product.get("availability") or "in_stock",
                    "packSize": product.get("pack_size") or "",
                    "category": product.get("category") or "",
                    "imageUrl": product.get("image") or "",
                    "tags": product.get("tags") or [],
                    "platform": "sample_catalogue",
                    "source": "sample",
                    "similarity": match["similarity"],
                    "rankingScore": match["ranking_score"],
                    "lexicalScore": match["lexical_score"],
                    "categoryScore": match["category_score"],
                    "matchExplanation": match["match_explanation"],
                    "matchingMethod": match["matching_method"],
                }
            )
        return {
            "query": query,
            "products": products,
            "total": len(products),
            "live": False,
            "aiMatched": True,
            "error": None,
        }

    @app.get(
        "/api/v1/products/{product_id}",
        tags=["v1"],
        summary="Get product by ID",
    )
    async def get_product(product_id: int):
        """Return a single product by its ID from the sample catalogue."""
        from app.product_intelligence.sample_catalogue import load_sample_catalogue

        products = load_sample_catalogue()
        for p in products:
            if p["id"] == product_id:
                return p
        return {"error": "product not found", "product_id": product_id}, 404

    # --- QuickCommerceAPI product search endpoint ---

    @app.post(
        "/api/v1/search-products",
        tags=["quickcommerce"],
        summary="Search live products via QuickCommerceAPI (explicit error when unavailable)",
    )
    async def search_products_endpoint(request: dict):
        """Search for products using QuickCommerceAPI.

        This endpoint never fabricates fallback products: when the API key is
        missing or the provider fails, it returns HTTP 200 with ``live=False``,
        an empty ``products`` list and an ``error`` message. Use
        ``/api/v1/products/search`` with ``mode="sample"`` for sample catalogue
        results.
        """
        from app.integrations.quickcommerce import search_products

        query = request.get("query", "")
        results = search_products(query=query)

        # Transform results for frontend consumption
        live = results["status"] == "success" and results.get("error") is None
        products: list = []

        if live:
            for platform, platform_result in results.get("platforms", {}).items():
                if not isinstance(platform_result, dict):
                    continue
                for item in platform_result.get("results", [])[:10]:
                    price = item.get("price")
                    try:
                        normalized_price = float(price or 0)
                    except (TypeError, ValueError):
                        normalized_price = 0.0
                    name = str(item.get("name") or "").strip()
                    if not name or normalized_price <= 0:
                        continue
                    products.append(
                        {
                            "id": item.get("id") or f"{platform}:{name}",
                            "name": name,
                            "brand": item.get("brand") or "Unknown",
                            "price": normalized_price,
                            "availability": item.get("availability") or "in_stock",
                            "packSize": item.get("pack_size") or "",
                            "imageUrl": item.get("image") or "",
                            "tags": item.get("tags") or [],
                            "platform": item.get("platform") or platform,
                            "source": "live",
                            "similarity": item.get("similarity", 0.0),
                            "deeplink": item.get("link") or "",
                            "spinId": item.get("spin_id") or item.get("spinId"),
                            "skuId": item.get("sku_id") or item.get("skuId"),
                        }
                    )

        return {
            "query": results.get("query", query),
            "products": products,
            "total": len(products),
            "live": live,
            "error": results.get("error"),
            "errorKind": results.get("error_kind"),
            "execution_time": results.get("execution_time", 0.0),
        }

    # --- Unified product search endpoint with explicit mode ---
    # Supports: mode=sample (local catalogue) or mode=live (QuickCommerceAPI)

    @app.post(
        "/api/v1/products/search",
        tags=["v1"],
        summary="Search products with explicit mode: sample or live",
    )
    async def unified_product_search(request: dict):
        """Unified product search supporting explicit sample/live modes.

        Modes:
        - sample: Search local demo catalogue (no external API calls)
        - live: Search actual QuickCommerceAPI providers (Blinkit, Zepto, Instamart)

        Request body:
        - query: Search query string
        - mode: "sample" | "live" (default: "sample")
        - top_k: Maximum results (default: 10, max: 50)
        - platforms: Optional list of platforms for live mode ["blinkit", "zepto", "instamart"]

        Response:
        - mode: The mode used
        - status: "success" | "empty" | "unavailable" | "authentication_error" | "timeout" | "error"
        - query: Original search query
        - products: Array of product objects
        - count: Number of products returned
        - message: Human-readable status message
        """
        query = str(request.get("query", "")).strip()
        mode = str(request.get("mode", "sample")).strip().lower()
        top_k = request.get("top_k", 10)
        platforms = request.get("platforms")

        try:
            top_k = max(1, min(int(top_k), 50))
        except (TypeError, ValueError):
            top_k = 10

        if not query:
            return {
                "mode": mode,
                "status": "empty",
                "query": query,
                "products": [],
                "count": 0,
                "message": "Query is required",
            }

        if mode not in ("sample", "live"):
            return {
                "mode": mode,
                "status": "error",
                "query": query,
                "products": [],
                "count": 0,
                "message": f"Invalid mode: {mode}. Use 'sample' or 'live'.",
            }

        if mode == "sample":
            # Search local sample catalogue using semantic search
            from app.product_intelligence.sample_catalogue import load_sample_catalogue
            from app.product_intelligence.semantic_search import get_shared_semantic_search

            ranked = get_shared_semantic_search(load_sample_catalogue()).search(query, top_k=top_k)
            products = []
            for match in ranked:
                product = match["product"]
                products.append(
                    {
                        "id": product.get("id"),
                        "name": product.get("name"),
                        "brand": product.get("brand") or "Unknown",
                        "price": float(product.get("price") or 0),
                        "availability": product.get("availability") or "in_stock",
                        "packSize": product.get("pack_size") or "",
                        "category": product.get("category") or "",
                        "imageUrl": product.get("image") or "",
                        "tags": product.get("tags") or [],
                        "platform": "sample_catalogue",
                        "source": "sample",
                        "similarity": match["similarity"],
                        "rankingScore": match["ranking_score"],
                        "lexicalScore": match["lexical_score"],
                        "categoryScore": match["category_score"],
                        "matchExplanation": match["match_explanation"],
                        "matchingMethod": match["matching_method"],
                    }
                )
            return {
                "mode": "sample",
                "status": "success" if products else "empty",
                "query": query,
                "products": products,
                "count": len(products),
                "message": "Sample catalogue results" if products else "No sample products matched",
            }

        # mode == "live"
        from app.integrations.quickcommerce import search_products, load_api_key

        api_key = load_api_key()
        if not api_key:
            return {
                "mode": "live",
                "status": "unavailable",
                "query": query,
                "products": [],
                "count": 0,
                "message": "Live search unavailable: QUICKCOMMERCE_API_KEY not configured",
            }

        # Validate platforms if provided
        supported_platforms = ["blinkit", "zepto", "instamart"]
        if platforms:
            platforms = [p for p in platforms if p in supported_platforms]
            if not platforms:
                platforms = supported_platforms
        else:
            platforms = supported_platforms

        # Perform live search
        try:
            results = search_products(query=query, platforms=platforms)
        except Exception as exc:
            logger.error(f"Live search exception: {exc}")
            return {
                "mode": "live",
                "status": "error",
                "query": query,
                "products": [],
                "count": 0,
                "message": f"Live search failed: {str(exc)[:200]}",
            }

        # Process results
        if results.get("status") != "success":
            error_kind = results.get("error_kind", "error")
            status_map = {
                "auth": "authentication_error",
                "http": "error",
                "timeout": "timeout",
                "network": "error",
            }
            mapped_status = status_map.get(error_kind, "error")
            return {
                "mode": "live",
                "status": mapped_status,
                "query": results.get("query", query),
                "products": [],
                "count": 0,
                "message": results.get("error") or "Live search failed",
            }

        # Transform successful results
        products: list = []
        for platform, platform_result in results.get("platforms", {}).items():
            if not isinstance(platform_result, dict):
                continue
            for item in platform_result.get("results", [])[:10]:
                price = item.get("price")
                try:
                    normalized_price = float(price or 0)
                except (TypeError, ValueError):
                    normalized_price = 0.0
                name = str(item.get("name") or "").strip()
                if not name or normalized_price <= 0:
                    continue
                products.append(
                    {
                        "id": item.get("id") or f"{platform}:{name}",
                        "name": name,
                        "brand": item.get("brand") or "Unknown",
                        "price": normalized_price,
                        "availability": item.get("availability") or "in_stock",
                        "packSize": item.get("pack_size") or "",
                        "imageUrl": item.get("image") or "",
                        "tags": item.get("tags") or [],
                        "platform": item.get("platform") or platform,
                        "source": "live",
                        "similarity": item.get("similarity", 0.0),
                        "deeplink": item.get("link") or "",
                        "spinId": item.get("spin_id") or item.get("spinId"),
                        "skuId": item.get("sku_id") or item.get("skuId"),
                    }
                )

        return {
            "mode": "live",
            "status": "success" if products else "empty",
            "query": results.get("query", query),
            "products": products[:top_k],
            "count": len(products[:top_k]),
            "message": f"Found {len(products)} live product(s)" if products else "No live products found",
        }

    # --- API Health endpoint ---

    @app.get("/api/v1/api-health", tags=["v1"], summary="QuickCommerceAPI health check")
    async def api_health():
        """Check if QuickCommerceAPI is available."""
        from app.integrations.quickcommerce import load_api_key

        key_available = load_api_key() is not None
        return {
            "key_available": key_available,
            "service_reachable": None,
            "status_code": None,
            "detail": "Provider connectivity is checked only when a product search is performed",
        }

    # --- Instamart OAuth endpoints (existing) ---

    @app.get(
        "/api/v1/instamart/authorize",
        tags=["instamart"],
        summary="Instamart OAuth2.1 PKCE authorize endpoint",
    )
    async def instamart_authorize():
        """Generate the Instamart OAuth2.1 PKCE authorization URL."""
        return {
            "authorization_url": "https://instamart.example.com/oauth/authorize",
            "state": "demo_state_xyz",
            "note": "Live credentials required from Swiggy developer portal",
        }

    @app.get(
        "/api/v1/instamart/addresses",
        tags=["instamart"],
        summary="Instamart user addresses",
    )
    async def instamart_addresses():
        """Return Instamart user addresses."""
        return {"addresses": [], "note": "OAuth token required for live addresses"}

    @app.post(
        "/api/v1/instamart/search",
        tags=["instamart"],
        summary="Instamart product search",
    )
    async def instamart_search(request: dict):
        """Search Instamart products by query."""
        query = request.get("query", "")
        return {"results": [], "query": query, "note": "OAuth token required for live search; using sample catalogue instead"}

    return app


# Allow running as `python -m app.main`
app = create_app()

# Include the Ask QuickCart (personal shopping assistant) router.
# Must be done at module level so the routes are registered before first request.
from app.personal_shopping.api import router as ask_quickcart_router

app.include_router(ask_quickcart_router)
