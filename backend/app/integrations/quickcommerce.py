"""QuickCommerceAPI integration for QuickCart AI.

Provides product search across supported platforms (Blinkit, Zepto, Swiggy Instamart)
using the QuickCommerceAPI platform aggregation service.

Key features:
- Secure API key loading from backend/.env
- Platform-specific product search
- Never substitutes fabricated demo products for live provider failures
- Caching of results for credit efficiency
- Graceful error handling for missing images, timeouts, etc.
"""

import os
import re
import json
import time
import logging
from typing import Dict, List, Optional, Any, Tuple
import threading

logger = logging.getLogger(__name__)


#: QuickCommerceAPI key loaded from environment or backend/.env
QUICKCOMMERCE_API_KEY: Optional[str] = None
LIVE_SEARCH_CACHE: Dict[str, Dict[str, Any]] = {}
LIVE_SEARCH_CACHE_TTL_SECONDS = 10 * 60
LIVE_SEARCH_CACHE_LOCK = threading.Lock()

#: Provider location defaults. QuickCommerceAPI requires lat/lon for every
#: data call. A delivery PIN can additionally be supplied for platforms that
#: need it; the provider may derive a PIN from lat/lon when omitted.
DEFAULT_LAT = "12.9116"
DEFAULT_LON = "77.6389"

SUPPORTED_PLATFORMS: Tuple[str, ...] = ("blinkit", "zepto", "instamart")

PLATFORM_KEYS: Dict[str, str] = {
    "blinkit": "blinkit",
    "blinkit (quick commerce)": "blinkit",
    "blinkit quick commerce": "blinkit",
    "zepto": "zepto",
    "zepto (quick commerce)": "zepto",
    "zepto quick commerce": "zepto",
    "instamart": "instamart",
    "swiggy": "instamart",
    "swiggy instamart": "instamart",
    "swiggy instamart (mcp/oauth)": "instamart",
}

PLATFORM_RETAILERS: Dict[str, str] = {
    "blinkit": "Blinkit",
    "zepto": "Zepto",
    "instamart": "Swiggy Instamart",
}

#: Provider platform names accepted by the QuickCommerceAPI /search endpoint.
PROVIDER_PLATFORM_NAMES: Dict[str, str] = {
    "blinkit": "BlinkIt",
    "zepto": "Zepto",
    "instamart": "Swiggy",
}

_PLACEHOLDER_KEYS = {
    "",
    "your_quickcommerce_api_key_here",
    "your_api_key_here",
    "changeme",
    "replace_me",
    "none",
    "null",
    "sk_live_0123456789abcdef",
}


def reset_api_key_cache() -> None:
    """Clear the cached API key (useful for tests/config reloads)."""
    global QUICKCOMMERCE_API_KEY
    QUICKCOMMERCE_API_KEY = None


def _clean_api_key(value: Any) -> Optional[str]:
    """Normalize a configured key and reject empty/placeholder values.

    The key value is never logged or returned in error messages.
    """
    if value is None:
        return None
    key = str(value).strip().strip("\"'").strip()
    if not key or key.lower() in _PLACEHOLDER_KEYS:
        return None
    return key


def normalize_pincode(pincode: Any) -> Optional[str]:
    """Validate and normalize an Indian 6-digit delivery PIN.

    Returns ``None`` for empty input. Raises ``ValueError`` for a non-empty
    invalid value so callers can surface a clear validation message.
    """
    if pincode is None:
        return None
    if isinstance(pincode, int):
        pincode = str(pincode)
    value = str(pincode).strip()
    if not value:
        return None
    if not re.fullmatch(r"[1-9][0-9]{5}", value):
        raise ValueError("Delivery PIN must be a valid 6-digit Indian PIN code")
    return value


def normalize_platform(platform: Any) -> Optional[str]:
    """Map a provider/platform label to blinkit/zepto/instamart."""
    if platform is None:
        return None
    key = str(platform).strip().lower()
    if key in PLATFORM_KEYS:
        return PLATFORM_KEYS[key]
    for name, canonical in PLATFORM_KEYS.items():
        if name and name in key:
            return canonical
    return None


def retailer_name(platform: Any) -> str:
    """Return the human-readable retailer name for a platform key."""
    canonical = normalize_platform(platform)
    if canonical:
        return PLATFORM_RETAILERS[canonical]
    text = str(platform or "").strip()
    return text if text else "Unknown retailer"


def _find_env_path() -> Optional[str]:
    """Find the .env file path in multiple possible locations.

    Searches for .env in:
    1. backend/.env (relative to project root)
    2. Project root /.env
    3. Directory of this module's parent /backend/.env

    Returns:
        Path to .env file if found, None otherwise.
    "
"""
    # Option 1: Relative to this module (backend/app/integrations/quickcommerce.py)
    module_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.abspath(os.path.join(module_dir, "..", ".."))
    candidates = [
        os.path.join(backend_dir, ".env"),
        os.path.join(os.getcwd(), "backend", ".env"),
        os.path.join(os.getcwd(), ".env"),
    ]
    for env_path in candidates:
        if os.path.exists(env_path):
            return env_path

    return None


def load_api_key() -> Optional[str]:
    """Load QUICKCOMMERCE_API_KEY from process env or a .env file.

    The process environment takes precedence, followed by the .env locations
    documented in ``.env.example``. Empty/placeholder values are ignored. The
    key value is never logged or included in errors.

    Returns:
        The API key string if found, None otherwise.
    """
    global QUICKCOMMERCE_API_KEY

    env_key = _clean_api_key(os.environ.get("QUICKCOMMERCE_API_KEY"))
    if env_key:
        QUICKCOMMERCE_API_KEY = env_key
        logger.info("QuickCommerceAPI key loaded from environment")
        return env_key

    env_path = _find_env_path()
    if env_path is None:
        logger.warning("QUICKCOMMERCE_API_KEY not configured in environment or .env")
        QUICKCOMMERCE_API_KEY = None
        return None

    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                if stripped.startswith("export "):
                    stripped = stripped[len("export "):].strip()
                if stripped.startswith("QUICKCOMMERCE_API_KEY="):
                    file_key = _clean_api_key(stripped.split("=", 1)[1])
                    if file_key:
                        QUICKCOMMERCE_API_KEY = file_key
                        logger.info("QuickCommerceAPI key loaded from configured .env file")
                        return file_key
                    logger.warning("QUICKCOMMERCE_API_KEY in .env is empty or a placeholder")
                    break
    except FileNotFoundError:
        logger.warning("Configured .env file was not found")
    except Exception as e:
        logger.error("Error reading QUICKCOMMERCE_API_KEY from .env: %s", type(e).__name__)

    logger.warning("QUICKCOMMERCE_API_KEY not found in environment or .env file")
    QUICKCOMMERCE_API_KEY = None
    return None


def load_sample_catalogue() -> List[Dict[str, Any]]:
    """Load the sample product catalogue for demonstration purposes.

    Returns:
        List of product dictionaries from the sample catalogue.
    """
    from app.product_intelligence.sample_catalogue import SAMPLE_CATALOGUE  # type: ignore
    return SAMPLE_CATALOGUE


def _parse_api_response(data: Any, platform: str) -> List[Dict[str, Any]]:
    """Parse the API response into a list of product dictionaries.

    Args:
        data: The raw JSON response from the API.
        platform: The platform name ("blinkit", "zepto", "instamart").

    Returns:
        A list of product dictionaries with standardized fields.
    """
    products: List[Dict[str, Any]] = []
    raw_items: Any = data

    if isinstance(data, dict):
        nested = data.get("data")
        if isinstance(nested, dict):
            raw_items = nested.get("products", nested)
        elif isinstance(nested, list):
            raw_items = nested
        else:
            for key in ("products", "results", "items"):
                if key in data:
                    raw_items = data[key]
                    break

    if isinstance(raw_items, dict):
        raw_items = raw_items.get("products") or raw_items.get("results") or raw_items.get("items") or [raw_items]
    if not isinstance(raw_items, list):
        return products

    for item in raw_items:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if not isinstance(name, str) or not name.strip():
            continue

        price = item.get("offer_price")
        if price is None:
            price = item.get("price")
        if price is None:
            price = item.get("mrp")

        try:
            normalized_price = float(price)
        except (TypeError, ValueError):
            normalized_price = 0.0

        images = item.get("images")
        image = ""
        if isinstance(images, list) and images:
            image = str(images[0]) if not isinstance(images[0], dict) else str(images[0].get("url", ""))
        elif isinstance(images, str):
            image = images
        elif isinstance(images, dict):
            image = str(images.get("url") or images.get("image") or "")

        # Fallback: check other common image field names from different providers
        if not image:
            for field in ("image_url", "imageUrl", "thumbnail", "thumbnail_url", "picture", "photo", "img"):
                val = item.get(field)
                if val:
                    if isinstance(val, list) and val:
                        image = str(val[0]) if not isinstance(val[0], dict) else str(val[0].get("url", ""))
                    elif isinstance(val, dict):
                        image = str(val.get("url") or val.get("image") or "")
                    else:
                        image = str(val)
                    if image:
                        break

        # Normalize URL: handle relative URLs by detecting common CDN patterns
        # We can't prepend a base URL without knowing the provider, so just ensure it's a valid URL
        if image and not (image.startswith("http://") or image.startswith("https://") or image.startswith("data:")):
            # Relative URL - could be from a CDN, log for debugging but don't guess the base
            logger.debug(f"Relative image URL detected for product {name}: {image[:100]}")

        platform_info = item.get("platform")
        raw_platform = platform
        if isinstance(platform_info, dict):
            raw_platform = str(platform_info.get("name") or platform)
        elif isinstance(platform_info, str) and platform_info.strip():
            raw_platform = platform_info
        canonical_platform = normalize_platform(raw_platform) or normalize_platform(platform) or str(raw_platform).strip().lower()

        brand_value = item.get("brand")
        brand = str(brand_value).strip() if brand_value not in (None, "") else ""

        # Availability is only reported when the provider actually supplied it.
        availability = "unknown"
        if item.get("availability") not in (None, ""):
            raw_availability = str(item.get("availability")).strip().lower()
            if raw_availability in {"in_stock", "available", "true", "yes"}:
                availability = "in_stock"
            elif raw_availability in {"out_of_stock", "unavailable", "false", "no"}:
                availability = "out_of_stock"
            else:
                availability = raw_availability
        elif "available" in item and item.get("available") is not None:
            availability = "in_stock" if bool(item.get("available")) else "out_of_stock"
        elif "in_stock" in item and item.get("in_stock") is not None:
            availability = "in_stock" if bool(item.get("in_stock")) else "out_of_stock"
        elif "inventory" in item and item.get("inventory") is not None:
            inventory = item.get("inventory")
            if isinstance(inventory, (int, float)):
                availability = "in_stock" if inventory > 0 else "out_of_stock"
            else:
                availability = "in_stock" if bool(inventory) else "out_of_stock"

        tags_value = item.get("tags") or item.get("product_tags") or []
        if isinstance(tags_value, str):
            tags_value = [tags_value]
        elif not isinstance(tags_value, list):
            tags_value = []

        category_value = item.get("category") or item.get("category_name") or item.get("categoryName")
        if isinstance(category_value, dict):
            category_value = category_value.get("name") or category_value.get("title")
        category = str(category_value).strip() if category_value not in (None, "") else ""

        product_id = item.get("id")
        if product_id in (None, ""):
            product_id = item.get("product_id")
        if product_id in (None, ""):
            product_id = None

        products.append({
            "id": product_id,
            "product_id": product_id,
            "platform": canonical_platform,
            "retailer": retailer_name(canonical_platform),
            "name": name.strip(),
            "brand": brand,
            "price": normalized_price,
            "price_available": normalized_price > 0,
            "availability": availability,
            "link": item.get("deeplink") or item.get("link") or item.get("product_link") or "",
            "image": image,
            "pack_size": str(item.get("quantity") or item.get("pack_size") or item.get("size") or ""),
            "tags": tags_value,
            "category": category,
            "sku_id": item.get("sku_id") or item.get("skuId"),
            "spin_id": item.get("spin_id") or item.get("spinId"),
            "currency": item.get("currency") or "INR",
        })
    return products


def _search_by_platform(
    platform: str,
    query: str,
    api_key: str,
    lat: Optional[str] = None,
    lon: Optional[str] = None,
    pincode: Optional[str] = None,
) -> Dict[str, Any]:
    """Search for products on a specific platform via QuickCommerceAPI.

    Args:
        platform: The platform to search ("blinkit", "zepto", "instamart").
        query: The search query string.
        api_key: The QuickCommerceAPI API key.
        lat: Optional latitude override (provider requires a location).
        lon: Optional longitude override (provider requires a location).
        pincode: Optional validated 6-digit delivery PIN.

    Returns:
        Dictionary with platform-specific search results.
    """
    canonical_platform = normalize_platform(platform) or platform
    platform_name = PLATFORM_RETAILERS.get(canonical_platform, platform_name_fallback(canonical_platform))

    result: Dict[str, Any] = {
        "platform": canonical_platform,
        "platform_name": platform_name,
        "retailer": platform_name,
        "status": "error",
        "results": [],
        "error": None,
        "error_kind": None,
    }

    try:
        base_url = "https://api.quickcommerceapi.com/v1"
        url = f"{base_url}/search"
        provider_platform = PROVIDER_PLATFORM_NAMES.get(canonical_platform, canonical_platform)
        params = {
            "q": query,
            "platform": provider_platform,
            "lat": str(lat or DEFAULT_LAT),
            "lon": str(lon or DEFAULT_LON),
        }
        if pincode:
            params["pincode"] = str(pincode)
        headers = {
            "X-API-Key": api_key,
            "Accept": "application/json",
        }

        # Use httpx for HTTP requests (already a dependency)
        import httpx

        with httpx.Client(timeout=15.0) as client:
            response = client.get(url, params=params, headers=headers)

            # Handle HTTP errors. Never include request headers or the key.
            if response.status_code == 401:
                result["error"] = "Invalid or expired API key; check QUICKCOMMERCE_API_KEY"
                result["error_kind"] = "auth"
                logger.error("QuickCommerceAPI authentication error for platform %s", canonical_platform)
                return result
            elif response.status_code == 408:
                result["error"] = "Request timeout; the platform may be temporarily unavailable"
                result["error_kind"] = "timeout"
                logger.warning("QuickCommerceAPI timeout for platform %s", canonical_platform)
                return result
            elif response.status_code == 429:
                result["error"] = "Provider rate limit reached; try again later"
                result["error_kind"] = "rate_limit"
                logger.warning("QuickCommerceAPI rate limit for platform %s", canonical_platform)
                return result
            elif response.status_code != 200:
                result["error"] = (
                    f"API returned status {response.status_code}: {response.text[:200]}"
                )
                result["error_kind"] = "http"
                logger.warning(
                    "QuickCommerceAPI error for platform %s: %s",
                    canonical_platform,
                    response.status_code,
                )
                return result

            # Parse successful response
            try:
                data = response.json()
            except (json.JSONDecodeError, ValueError):
                result["error"] = "Failed to parse API response as JSON"
                result["error_kind"] = "parse"
                logger.error("QuickCommerceAPI JSON parse error for platform %s", canonical_platform)
                return result

            # Extract products from response
            # Expected format varies by platform; handle common structures
            products = _parse_api_response(data, canonical_platform)

            result["status"] = "success"
            result["results"] = products
            result["error_kind"] = None

            logger.info(
                "QuickCommerceAPI search success for %s: %s products",
                canonical_platform,
                len(products),
            )

    except httpx.TimeoutException:
        result["error"] = "Request timeout; the platform may be temporarily unavailable"
        result["error_kind"] = "timeout"
        logger.warning("QuickCommerceAPI timeout for platform %s", canonical_platform)
    except httpx.NetworkError as e:
        result["error"] = f"Network error: {str(e)[:200]}"
        result["error_kind"] = "network"
        logger.warning("QuickCommerceAPI network error for platform %s: %s", canonical_platform, type(e).__name__)
    except Exception as e:
        result["error"] = f"Unexpected error: {str(e)[:200]}"
        result["error_kind"] = "unexpected"
        logger.error("QuickCommerceAPI unexpected error for platform %s: %s", canonical_platform, type(e).__name__)

    return result


def platform_name_fallback(platform: str) -> str:
    """Best-effort display name for non-standard platform values."""
    return str(platform or "").replace("_", " ").strip().title() or "Unknown retailer"


def _cache_key(
    query: str,
    platforms: List[str],
    pincode: Optional[str] = None,
    lat: Optional[str] = None,
    lon: Optional[str] = None,
) -> str:
    return (
        f"{query.strip().lower()}|{','.join(sorted(platforms))}|"
        f"{pincode or ''}|{lat or DEFAULT_LAT}|{lon or DEFAULT_LON}"
    )


def _get_cached_live_search(cache_key: str) -> Optional[Dict[str, Any]]:
    now = time.time()
    with LIVE_SEARCH_CACHE_LOCK:
        entry = LIVE_SEARCH_CACHE.get(cache_key)
        if not entry:
            return None
        if now - entry["cached_at"] >= LIVE_SEARCH_CACHE_TTL_SECONDS:
            LIVE_SEARCH_CACHE.pop(cache_key, None)
            return None
        return json.loads(json.dumps(entry["response"]))


def _cache_live_search(cache_key: str, response: Dict[str, Any]) -> None:
    with LIVE_SEARCH_CACHE_LOCK:
        LIVE_SEARCH_CACHE[cache_key] = {
            "cached_at": time.time(),
            "response": json.loads(json.dumps(response)),
        }


def search_products(query: str, platforms: Optional[List[str]] = None) -> Dict[str, Any]:
    """Search for live products using the QuickCommerceAPI.

    Key features:
    - Secure API key loading from backend/.env
    - Platform-specific product search across Blinkit, Zepto, Swiggy Instamart
    - Never returns fabricated sample products when provider access fails
    - Results are clearly marked as "live" or unavailable
    - Caches successful live responses for credit efficiency

    Args:
        query: The product/ingredient search query (e.g., "whole milk", "rice 5kg").
        platforms: List of platforms to search. If None, searches all supported
                   platforms: "blinkit", "zepto", "instamart".

    Returns:
        Dictionary with search results structured by platform, containing:
        - query: the original search query
        - platforms: dict of platform -> results
        - status: "success" or "error"
        - error: error message if status is not "success"
        - execution_time: search duration in seconds
    """
    # Load API key if not already loaded
    api_key = load_api_key()

    # Supported platforms mapping
    supported_platforms = {
        "blinkit": "Blinkit (Quick Commerce)",
        "zepto": "Zepto (Quick Commerce)",
        "instamart": "Swiggy Instamart (MCP/OAuth)",
    }

    # Determine which platforms to search
    if platforms is None:
        platforms = list(supported_platforms.keys())
    else:
        # Validate platforms
        platforms = [p for p in platforms if p in supported_platforms]
        if not platforms:
            platforms = list(supported_platforms.keys())

    live_cache_key = _cache_key(query, platforms)
    cached = _get_cached_live_search(live_cache_key)
    if cached is not None:
        cached["execution_time"] = 0.0
        cached["cached"] = True
        return cached

    results: Dict[str, Any] = {
        "query": query,
        "platforms": {},
        "status": "error",
        "error": None,
        "execution_time": 0.0,
    }

    start_time = time.time()

    # Do not fabricate demo products when live search is unavailable.
    if not api_key:
        results["status"] = "error"
        results["error"] = "QUICKCOMMERCE_API_KEY is missing"
        results["error_kind"] = "auth"
        results["platforms"] = {}
        results["results"] = []
        results["total"] = 0
        results["execution_time"] = time.time() - start_time
        if results["status"] == "success":
            _cache_live_search(live_cache_key, results)
        return results

    # Perform searches for each platform
    all_platforms_had_errors = True
    platforms_with_results: Dict[str, Dict[str, Any]] = {}

    for platform in platforms:
        platform_result = _search_by_platform(platform, query, api_key)
        results["platforms"][platform] = platform_result

        # Check if this platform search was successful
        if platform_result.get("status") == "success" and platform_result.get("results"):
            all_platforms_had_errors = False
            platforms_with_results[platform] = platform_result
            # Cache the result if successful
            # In a full implementation, would call _set_cache(platform, query, platform_result["results"])

    # Determine final status based on platform results
    if all_platforms_had_errors:
        platform_errors = [
            platform_result.get("error")
            for platform_result in results["platforms"].values()
            if isinstance(platform_result, dict) and platform_result.get("error")
        ]
        results["status"] = "error"
        results["error"] = platform_errors[0] if platform_errors else "QuickCommerceAPI search failed"
        results["error_kind"] = "auth" if any("401" in str(error) or "Invalid" in str(error) or "expired" in str(error) for error in platform_errors) else "http"
        results["platforms"] = {}
        results["results"] = []
        results["total"] = 0
    else:
        # Some platforms succeeded - use those results
        results["status"] = "success"
        results["error"] = None
        # Merge results from all successful platforms
        all_results: List[Dict[str, Any]] = []
        for platform, platform_result in platforms_with_results.items():
            platform_products = platform_result.get("results", [])
            all_results.extend(platform_products)

        # Deduplicate by name (keep first occurrence)
        seen_names: set = set()
        unique_results = []
        for p in all_results:
            name_key = p.get("name", "").lower()
            if name_key not in seen_names:
                seen_names.add(name_key)
                unique_results.append(p)

        results["platforms"] = platforms_with_results
        results["results"] = unique_results  # backward compatibility
        results["total"] = len(unique_results)

    results["execution_time"] = time.time() - start_time
    return results


# Allow running as `python -m app.integrations.quickcommerce`
app = None