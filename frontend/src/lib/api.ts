import type {
  ApiError,
  ShoppingListResponse,
  ShoppingListRequest,
  InstamartAddress,
  UnifiedSearchRequest,
  UnifiedSearchResponse,
  SearchMode,
  AskQuickCartRequest,
  AskQuickCartResponse,
  MatchedProduct,
  EventPlanRequest,
  EventPlanResponse,
  TripPlanRequest,
  TripPlanResponse,
} from "./types"

// Vite injects import.meta.env at build/dev time; Node's test runner leaves it
// undefined, so fall back to an empty object. An empty base URL resolves to
// same-origin requests (the Vite dev proxy in development, and whatever
// VITE_API_BASE_URL is configured to at build time in production).
const ENV = import.meta.env || ({} as ImportMetaEnv)
const API_BASE = (ENV.VITE_API_BASE_URL ?? "").replace(/\/+$/, "")

function endpoint(path: string): string {
  return `${API_BASE}/api/v1${path}`
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const err: ApiError = await response
      .json()
      .catch(() => ({ error: "provider_error", message: `HTTP ${response.status}` }))
    throw err
  }
  return (await response.json()) as T
}

/** QuickCommerceAPI platforms */
export type Platform = "blinkit" | "zepto" | "instamart" | "sample_catalogue" | "BlinkIt" | "Zepto" | "Swiggy"

/** Product from API search */
export interface ApiProduct {
  id: string | number
  name: string
  brand: string
  price: number
  availability: string
  packSize?: string
  category?: string
  imageUrl?: string
  description?: string
  tags?: string[]
  platform: Platform
  similarity?: number
  source: "live" | "sample"
  deeplink?: string
  rankingScore?: number
  lexicalScore?: number
  categoryScore?: number
  matchExplanation?: string
  matchingMethod?: string
}

/** Search options for product search */
export interface SearchProductsOptions {
  query: string
}

/** Search results from backend */
export interface SearchResults {
  query: string
  products: ApiProduct[]
  total: number
  live: boolean
  error?: string
  errorKind?: "network" | "timeout" | "http" | "empty" | "invalid_json" | "auth"
}

export interface RecipePlanIngredient {
  id?: string
  name: string
  quantity: number
  unit: string
  is_optional?: boolean
}

export interface RecipePlanResponse {
  query: string
  dish: string
  meal_type: string
  recipe: {
    id: string
    name: string
    default_servings: number
    region?: string
    source?: string
    license?: string
    provenance?: string
  }
  servings: number
  ingredients: RecipePlanIngredient[]
  instructions: string
  cooking_time: number
  difficulty: string
  dietary: string[]
  parsed_successfully: boolean
  error?: string | null
  matched_products?: Record<string, MatchedProduct[]>
}

export async function planRecipe(
  query: string,
  servings?: number,
): Promise<RecipePlanResponse> {
  const body: { query: string; servings?: number } = { query }
  if (servings !== undefined && servings !== null && Number.isFinite(servings)) {
    body.servings = servings
  }
  const response = await fetch(endpoint("/recipes/plan"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  })
  const contentType = response.headers.get("content-type") || ""
  const bodyText = await response.text()

  if (!bodyText.trim()) {
    throw new Error(`Recipe service returned HTTP ${response.status} without a response`)
  }
  if (!contentType.toLowerCase().includes("application/json")) {
    throw new Error("Recipe service returned a non-JSON response")
  }

  let data: RecipePlanResponse
  try {
    data = JSON.parse(bodyText) as RecipePlanResponse
  } catch {
    throw new Error("Recipe service returned malformed JSON")
  }
  if (!response.ok) {
    throw new Error(data.error || `Recipe planning failed with HTTP ${response.status}`)
  }
  return data
}

/** POST /api/v1/event-plan - generate a personalised event shopping plan. */
export async function planEvent(
  request: EventPlanRequest,
): Promise<EventPlanResponse> {
  const response = await fetch(endpoint("/event-plan"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  })
  const bodyText = await response.text()
  if (!response.ok) {
    throw new Error(`API request failed (${response.status}): ${bodyText}`)
  }
  if (!bodyText.trim()) {
    throw new Error("Event planner returned an empty response.")
  }
  try {
    const parsed = JSON.parse(bodyText) as EventPlanResponse
    // Normalise the optional field so callers always see a consistent shape.
    return { ...parsed, live_search_message: parsed.live_search_message }
  } catch {
    throw new Error("Event planner returned malformed JSON.")
  }
}

/** POST /api/v1/trip-plan - generate a personalised travel grocery plan. */
export async function planTrip(
  request: TripPlanRequest,
): Promise<TripPlanResponse> {
  const response = await fetch(endpoint("/trip-plan"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  })
  const bodyText = await response.text()
  if (!response.ok) {
    throw new Error(`API request failed (${response.status}): ${bodyText}`)
  }
  if (!bodyText.trim()) {
    throw new Error("Trip planner returned an empty response.")
  }
  try {
    return JSON.parse(bodyText) as TripPlanResponse
  } catch {
    throw new Error("Trip planner returned malformed JSON.")
  }
}

/** Search products via the backend FastAPI.
 *
 * The backend (app/integrations/quickcommerce.py) queries QuickCommerceAPI
 * when QUICKCOMMERCE_API_KEY is available. If the key is missing or the
 * provider fails, the semantic-search endpoint only ranks the sample
 * catalogue and clearly marks results as sample data.
 *
 * @param query - The search query string (e.g. "milk", "rice", "onion")
 * @returns Search results with products, live/sample status, and any error info
 */
export async function semanticProductSearch(
  query: string,
  topK: number = 8,
): Promise<SearchResults & { aiMatched: boolean }> {
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), 15000)
  try {
    const response = await fetch(endpoint("/products/semantic-search"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, top_k: topK }),
      signal: controller.signal,
    })
    const contentType = response.headers.get("content-type") || ""
    const bodyText = await response.text()
    if (!bodyText.trim()) {
      return { query, products: [], total: 0, live: false, aiMatched: false, error: "Semantic search returned an empty response", errorKind: "empty" }
    }
    if (!contentType.toLowerCase().includes("application/json")) {
      return { query, products: [], total: 0, live: false, aiMatched: false, error: "Semantic search returned a non-JSON response", errorKind: "invalid_json" }
    }
    try {
      const data = JSON.parse(bodyText) as SearchResults & { aiMatched: boolean }
      if (!response.ok) {
        return { query, products: [], total: 0, live: false, aiMatched: false, error: data.error || "Semantic search failed", errorKind: "http" }
      }
      data.products = (data.products || []).filter((product) =>
        product.name && product.name !== "Unknown" && product.price > 0,
      )
      data.total = data.products.length
      return data
    } catch {
      return { query, products: [], total: 0, live: false, aiMatched: false, error: "Semantic search returned malformed JSON", errorKind: "invalid_json" }
    }
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      return { query, products: [], total: 0, live: false, aiMatched: false, error: "Semantic search timed out", errorKind: "timeout" }
    }
    return { query, products: [], total: 0, live: false, aiMatched: false, error: "Unable to connect to semantic search", errorKind: "network" }
  } finally {
    window.clearTimeout(timeoutId)
  }
}

/** Unified product search with explicit mode selection (sample or live).
 *  Calls the new /api/v1/products/search backend endpoint.
 *
 * @param query - The search query string
 * @param mode - "sample" for local catalogue, "live" for QuickCommerceAPI
 * @param topK - Maximum number of results (default: 10)
 * @param platforms - Optional list of platforms for live mode
 * @returns Unified search response with mode, status, products, count, and message
 */
export async function unifiedProductSearch(
  query: string,
  mode: SearchMode = "sample",
  topK: number = 10,
  platforms?: string[],
): Promise<UnifiedSearchResponse> {
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), mode === "live" ? 45000 : 15000)

  try {
    const response = await fetch(endpoint("/products/search"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, mode, top_k: topK, platforms }),
      signal: controller.signal,
    })

    const contentType = response.headers.get("content-type") || ""
    const bodyText = await response.text()

    if (!bodyText.trim()) {
      return {
        mode,
        status: "empty",
        query,
        products: [],
        count: 0,
        message: `Search returned HTTP ${response.status} without a response`,
      }
    }

    if (!contentType.toLowerCase().includes("application/json")) {
      return {
        mode,
        status: "error",
        query,
        products: [],
        count: 0,
        message: "Search returned a non-JSON response",
      }
    }

    let data: UnifiedSearchResponse
    try {
      data = JSON.parse(bodyText) as UnifiedSearchResponse
    } catch {
      return {
        mode,
        status: "error",
        query,
        products: [],
        count: 0,
        message: "Search returned malformed JSON",
      }
    }

    if (!response.ok) {
      return {
        mode,
        status: "error",
        query,
        products: [],
        count: 0,
        message: data.message || `Search failed with HTTP ${response.status}`,
      }
    }

    // Filter out invalid products
    data.products = (data.products || []).filter(
      (p) => p.name && p.name !== "Unknown" && p.price > 0,
    )
    data.count = data.products.length
    return data
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      return {
        mode,
        status: "timeout",
        query,
        products: [],
        count: 0,
        message: "Search timed out. Please retry.",
      }
    }
    return {
      mode,
      status: "error",
      query,
      products: [],
      count: 0,
      message: err instanceof Error ? `Unable to connect to search service: ${err.message}` : "Unable to connect to search service.",
    }
  } finally {
    window.clearTimeout(timeoutId)
  }
}

/** Search products via the backend FastAPI (legacy endpoint).
 *  Calls `/api/v1/search-products`, which queries QuickCommerceAPI when
 *  QUICKCOMMERCE_API_KEY is configured. If the key is missing or the provider
 *  fails/returns no matching products, the endpoint returns an explicit error
 *  or empty list; it never fabricates sample products. Use
 *  unifiedProductSearch(query, "sample") for sample-catalogue results.
 *
 * @param query - The search query string (e.g. "milk", "rice", "onion")
 * @returns Search results with products, live/sample status, and any error info
 */
export async function searchProductsBackend(
  query: string
): Promise<SearchResults> {
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), 45000)

  try {
    const response = await fetch(endpoint("/search-products"), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ query }),
      signal: controller.signal,
    })

    const contentType = response.headers.get("content-type") || ""
    const bodyText = await response.text()

    if (!bodyText.trim()) {
      if (!response.ok) {
        return {
          query,
          products: [],
          total: 0,
          live: false,
          error: `The product service returned HTTP ${response.status} without a response.`,
          errorKind: "http",
        }
      }
      return {
        query,
        products: [],
        total: 0,
        live: false,
        error: "The product service returned an empty response.",
        errorKind: "empty",
      }
    }

    if (!contentType.toLowerCase().includes("application/json")) {
      return {
        query,
        products: [],
        total: 0,
        live: false,
        error: `The product service returned an unexpected ${contentType || "non-JSON"} response.`,
        errorKind: "invalid_json",
      }
    }

    let data: SearchResults
    try {
      data = JSON.parse(bodyText) as SearchResults
    } catch {
      return {
        query,
        products: [],
        total: 0,
        live: false,
        error: "The product service returned malformed JSON.",
        errorKind: "invalid_json",
      }
    }

    if (!response.ok) {
      return {
        query,
        products: [],
        total: 0,
        live: false,
        error: data.error || `Product search failed with HTTP ${response.status}.`,
        errorKind: "http",
      }
    }

    data.products = (data.products || [])
      .filter((p) => p.name && p.name !== "Unknown" && p.price > 0)
      .map((p) => ({ ...p, source: p.source || "sample" }))
    data.total = data.products.length
    return data
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      return {
        query,
        products: [],
        total: 0,
        live: false,
        error: "The product search timed out. Please retry.",
        errorKind: "timeout",
      }
    }
    return {
      query,
      products: [],
      total: 0,
      live: false,
      error: err instanceof Error ? `Unable to connect to the product service: ${err.message}` : "Unable to connect to the product service.",
      errorKind: "network",
    }
  } finally {
    window.clearTimeout(timeoutId)
  }
}

/** Check if QuickCommerceAPI is available (backend-only check) */
export async function checkApiAvailability(): Promise<{
  available: boolean
  error?: string
}> {
  try {
    const response = await fetch(endpoint("/api-health"), {
      method: "GET",
    })
    const contentType = response.headers.get("content-type") || ""
    const bodyText = await response.text()
    if (!bodyText.trim()) {
      return { available: false, error: `Health check returned HTTP ${response.status} without a response.` }
    }
    if (!contentType.toLowerCase().includes("application/json")) {
      return { available: false, error: "Health check returned a non-JSON response." }
    }
    try {
      const data = JSON.parse(bodyText) as { error?: string }
      return { available: response.ok, error: data.error }
    } catch {
      return { available: false, error: "Health check returned malformed JSON." }
    }
  } catch (err: any) {
    return { available: false, error: err.message }
  }
}

/** Check if Instamart search requires OAuth authentication */
export function isAuthRequired(data: any): boolean {
  return data.note && data.note.includes("OAuth")
}

/** Generate Instamart OAuth2.1 PKCE authorization URL */
export function startAuthorization(): Promise<{ authorization_url: string; state: string }> {
  return Promise.resolve({
    authorization_url: "https://instamart.example.com/oauth/authorize",
    state: "demo_state_xyz",
  })
}

/* Types */
export { API_BASE }
export type {
  UnifiedSearchResponse,
  SearchMode,
  MatchedProduct,
  EventPlanRequest,
  EventPlanResponse,
  TripPlanRequest,
  TripPlanResponse,
}

/** Ask QuickCart: understand a situation and get personalised recommendations */
export async function askQuickCart(
  query: string,
): Promise<AskQuickCartResponse> {
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), 20000)
  try {
    const body: AskQuickCartRequest = { query }
    const response = await fetch(endpoint("/ask-quickcart"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: controller.signal,
    })
    const contentType = response.headers.get("content-type") || ""
    const bodyText = await response.text()
    if (!bodyText.trim()) {
      throw new Error(`Ask QuickCart returned HTTP ${response.status} without a response`)
    }
    if (!contentType.toLowerCase().includes("application/json")) {
      throw new Error("Ask QuickCart returned a non-JSON response")
    }
    let data: AskQuickCartResponse
    try {
      data = JSON.parse(bodyText) as AskQuickCartResponse
    } catch {
      throw new Error("Ask QuickCart returned malformed JSON")
    }
    if (!response.ok) {
      let detail = bodyText || `Ask QuickCart failed with HTTP ${response.status}`
      try {
        const parsed = JSON.parse(bodyText) as { detail?: string }
        if (parsed && parsed.detail) detail = typeof parsed.detail === "string" ? parsed.detail : JSON.stringify(parsed.detail)
      } catch { /* keep raw bodyText */ }
      throw new Error(detail)
    }
    return data
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new Error("Ask QuickCart timed out. Please retry.")
    }
    throw err instanceof Error ? err : new Error("Unable to connect to Ask QuickCart.")
  } finally {
    window.clearTimeout(timeoutId)
  }
}
