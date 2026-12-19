// Network layer for the Basket Optimization Engine.
// Base URL is resolved from VITE_API_BASE_URL (empty = same-origin, using the
// Vite dev proxy locally or a configured backend URL in production).
// No mock responses; all data comes from the real backend.

import type { BasketPlanRequest, BasketResponse } from "./basketTypes.ts";

// Vite injects import.meta.env at build/dev time; Node's test runner leaves it
// undefined, so fall back to an empty object.
const ENV = import.meta.env || ({} as ImportMetaEnv);
const API_BASE = (ENV.VITE_API_BASE_URL ?? "").replace(/\/+$/, "");

function endpoint(path: string): string {
  return `${API_BASE}/api/v1${path}`;
}

class BasketApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.name = "BasketApiError";
    this.status = status;
  }
}

async function handleResponse<T>(response: Response): Promise<T> {
  const bodyText = await response.text();
  if (!bodyText.trim()) {
    if (!response.ok) {
      throw new BasketApiError(response.status, `HTTP ${response.status}`);
    }
    return null as unknown as T;
  }
  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const parsed = JSON.parse(bodyText);
      detail = parsed.detail || parsed.message || detail;
    } catch {
      // ignore parse failures; fall back to status text
    }
    throw new BasketApiError(response.status, detail);
  }
  try {
    return JSON.parse(bodyText) as T;
  } catch {
    return null as unknown as T;
  }
}

/** POST /api/v1/basket/plan - build an optimized basket from one or more recipes. */
export async function planBasket(
  request: BasketPlanRequest,
): Promise<BasketResponse> {
  const response = await fetch(endpoint("/basket/plan"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  const data = await handleResponse<BasketResponse>(response);
  if (!data) throw new BasketApiError(response.status, "Empty basket response");
  return data;
}

/** Recipe catalogue entry returned by GET /api/v1/recipes/. */
export interface Recipe {
  id: string;
  name: string;
  default_servings: number;
  region?: string;
  meal_category?: string;
  cuisine?: string;
  difficulty?: string;
  cooking_time?: number;
  dietary_type?: string[];
}

interface RawRecipe {
  id: string;
  name: string;
  default_servings?: number;
  region?: string;
  meal_category?: string;
  cuisine?: string;
  difficulty?: string;
  cooking_time?: number | null;
  dietary_type?: string[];
}

/** GET /api/v1/recipes/ - list all available recipes for selection. */
export async function fetchRecipes(): Promise<{
  recipes: Recipe[];
  total: number;
}> {
  const response = await fetch(endpoint("/recipes/"), {
    method: "GET",
    headers: { "Content-Type": "application/json" },
  });
  const data = await handleResponse<{
    recipes: RawRecipe[];
    total: number;
  }>(response);
  if (!data) return { recipes: [], total: 0 };
  return {
    recipes: (data.recipes || []).map((r) => ({
      id: r.id,
      name: r.name,
      default_servings: r.default_servings ?? 2,
      region: r.region ?? "",
      meal_category: r.meal_category ?? "",
      cuisine: r.cuisine ?? "",
      difficulty: r.difficulty ?? "",
      cooking_time: r.cooking_time ?? undefined,
      dietary_type: r.dietary_type ?? [],
    })),
    total: data.total || 0,
  };
}

export { BasketApiError };
export { buildBasketRequest, resolveRecipeName } from "./basketTypes.ts";
export type { RecipePlanInput } from "./basketTypes.ts";
