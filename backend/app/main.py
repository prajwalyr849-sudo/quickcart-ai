"""FastAPI application entry point for QuickCart AI."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="QuickCart AI API",
        version="0.1.0",
        description="AI-powered grocery shopping and basket optimization backend",
    )

    # CORS middleware - configure for development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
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

            try:
                from app.product_intelligence.sample_catalogue import load_sample_catalogue
                from app.product_intelligence.semantic_search import get_shared_semantic_search

                semantic = get_shared_semantic_search(load_sample_catalogue())
                matched_by_ingredient = {}
                for ingredient in result.get("ingredients", []):
                    name = str(ingredient.get("name") or "").strip()
                    if not name:
                        continue
                    matches = semantic.search(name, top_k=3)
                    matched_by_ingredient[name] = [
                        {
                            "id": match["product"].get("id"),
                            "name": match["product"].get("name"),
                            "brand": match["product"].get("brand"),
                            "category": match["product"].get("category"),
                            "ranking_score": match["ranking_score"],
                            "similarity": match["similarity"],
                            "match_explanation": match["match_explanation"],
                            "source": "sample",
                        }
                        for match in matches
                    ]
                result["matched_products"] = matched_by_ingredient
            except Exception:
                result["matched_products"] = {}

            return result

        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Recipe planning failed: {str(exc)}",
            )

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
        summary="Search products via QuickCommerceAPI or sample catalogue",
    )
    async def search_products_endpoint(request: dict):
        """Search for products using QuickCommerceAPI or sample catalogue."""
        from app.integrations.quickcommerce import search_products, load_api_key

        query = request.get("query", "")

        from app.integrations.quickcommerce import load_api_key

        key = load_api_key()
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
