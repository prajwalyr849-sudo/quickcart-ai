// Typed contracts for QuickCart AI Basket Optimization backend (Phase 1 Step 5).
// These mirror the Pydantic schemas in backend/app/basket_optimization/schemas.py.
// Money comes over the wire as 2-decimal strings (e.g. "775.00") and is parsed
// into cents (integer) to avoid floating-point rounding. Never hardcode prices.

export type MatchingStatus = "MATCHED" | "LOW_CONFIDENCE" | "UNMATCHED";
export type CostStatus = "calculated" | "missing_pack" | "incompatible_unit";

export interface SourceIngredient {
  recipe_id: string;
  recipe_name: string;
  servings: number;
  quantity: number;
  unit: string;
  is_optional?: boolean;
}

export interface Requirement {
  ingredient_id: string;
  name: string;
  normalized_name: string;
  quantity: number;
  unit: string;
  unit_category: string;
  source_ingredient_count: number;
  source_recipes: SourceIngredient[];
}

export interface ProductInfo {
  id: string | number;
  name: string;
  brand: string;
  category: string;
  price: number;
  pack_size: string;
  pack_quantity: number;
  pack_unit: string;
  availability: string;
  availability_source: string;
  source: string;
  image_url: string;
  ranking_score: number;
  similarity: number;
  match_explanation: string;
  matching_method: string;
}

export interface SubstitutionSuggestion {
  product: ProductInfo;
  reason: string;
  requires_review: boolean;
}

export interface LineItem {
  ingredient_id: string;
  name: string;
  normalized_name: string;
  required_quantity: number;
  required_unit: string;
  unit_category: string;
  matching_status: MatchingStatus;
  match_score: number;
  product: ProductInfo | null;
  packs_needed: number | null;
  purchase_quantity: number | null;
  purchase_unit: string | null;
  excess_quantity: number | null;
  line_total: string | null; // 2-decimal money string from backend
  currency: string;
  cost_status: CostStatus;
  substitution_suggestion: SubstitutionSuggestion | null;
  review_required: boolean;
  notes: string[];
}

export interface UnmatchedIngredient {
  ingredient_id: string;
  name: string;
  normalized_name: string;
  required_quantity: number;
  required_unit: string;
  unit_category: string;
  matching_status: MatchingStatus;
  match_score: number;
  explanation: string;
  substitution_suggestion: SubstitutionSuggestion | null;
  review_required: boolean;
}

export interface RecipeSummary {
  recipe_id: string;
  recipe_name: string;
  servings: number;
  default_servings: number;
  ingredient_count: number;
  parsed_successfully: boolean;
  error: string | null;
}

export interface BasketSummary {
  recipe_count: number;
  line_item_count: number;
  matched_count: number;
  low_confidence_count: number;
  unmatched_count: number;
  total_packs: number | null;
  estimated_total_cost: string; // 2-decimal money string from backend
  unestimated_items: number;
  currency: string;
  cost_basis: string;
  availability_basis: string;
  note: string;
}

export interface BasketResponse {
  basket_id: string;
  recipes: RecipeSummary[];
  requirements: Requirement[];
  line_items: LineItem[];
  unmatched_ingredients: UnmatchedIngredient[];
  summary: BasketSummary;
}

export interface RecipePlanInput {
  query: string;
  servings?: number;
}

export interface BasketPlanRequest {
  recipes: RecipePlanInput[];
  include_optional?: boolean;
  enable_substitutions?: boolean;
}

export interface BasketPlanError {
  status: number;
  detail: string;
}

// ---------------------------------------------------------------------------
// Internal working state for the basket-planning page.
// ---------------------------------------------------------------------------

export type LineStatus = "matched" | "low_confidence" | "unmatched";
export type SubstitutionDecision = "pending" | "approved" | "rejected";

// A requirement that has been planned but not yet acted on.
export interface PlannedRequirement {
  ingredient_id: string;
  name: string;
  normalized_name: string;
  required_quantity: number;
  required_unit: string;
  unit_category: string;
  source_recipes: SourceIngredient[];
  // Computed classification derived from line_items / unmatched_ingredients.
  status: LineStatus;
  match_score: number;
  explanation: string;
  product: ProductInfo | null;
  packs_needed: number | null;
  purchase_quantity: number | null;
  purchase_unit: string | null;
  excess_quantity: number | null;
  line_total_cents: number | null; // price * packs, null when not estimable
  currency: string;
  cost_status: CostStatus;
  review_required: boolean;
  notes: string[];
  substitution_suggestion: SubstitutionSuggestion | null;
  substitution_decision: SubstitutionDecision;
}

export interface PlannedBasket {
  basket_id: string | null;
  recipes: RecipeSummary[];
  requirements: PlannedRequirement[];
  summary: BasketSummary;
  loading: boolean;
  error: string | null;
  last_request: BasketPlanRequest | null;
}

export function emptyBasket(): PlannedBasket {
  return {
    basket_id: null,
    recipes: [],
    requirements: [],
    summary: {
      recipe_count: 0,
      line_item_count: 0,
      matched_count: 0,
      low_confidence_count: 0,
      unmatched_count: 0,
      total_packs: null,
      estimated_total_cost: "0.00",
      unestimated_items: 0,
      currency: "INR",
      cost_basis: "estimated_catalogue",
      availability_basis: "sample_catalogue_static",
      note: "",
    },
    loading: false,
    error: null,
    last_request: null,
  };
}

// Cent-based money helpers (internally consistent; not hardcoded prices).
export function centsFromDollarString(value: string | null | undefined): number | null {
  if (value === null || value === undefined || value === "") return null;
  const parsed = Number(value);
  if (!Number.isFinite(parsed)) return null;
  return Math.round(parsed * 100);
}

export function formatMoneyCents(cents: number | null | undefined): string {
  if (cents === null || cents === undefined) return "₹0.00";
  return `₹${(cents / 100).toFixed(2)}`;
}

export function formatMoneyString(value: string | null | undefined): string {
  const cents = centsFromDollarString(value);
  return formatMoneyCents(cents);
}

export function sumLineTotals(lines: PlannedRequirement[]): number {
  return lines.reduce((sum, line) => sum + (line.line_total_cents || 0), 0);
}

// Recipe selection working state (multi-recipe selector + per-recipe servings).
export interface RecipeSelection {
  recipeId: string;
  servings: number;
}

export function emptySelection(): RecipeSelection[] {
  return [];
}

export function hasSelection(selections: RecipeSelection[]): boolean {
  return selections.length > 0;
}

export function totalSelectedServings(selections: RecipeSelection[]): number {
  return selections.reduce((sum, sel) => sum + Math.max(0, sel.servings || 0), 0);
}

export interface RecipeOption {
  id: string;
  name: string;
  default_servings?: number;
}

export function resolveRecipeName(recipeId: string, recipes: RecipeOption[]): string {
  const recipe = recipes.find((r) => r.id === recipeId);
  if (!recipe) {
    throw new Error(`Unknown recipe ID "${recipeId}". Choose a recipe from the list.`);
  }
  return recipe.name;
}

export function buildBasketRequest(
  selections: RecipeSelection[],
  enableSubstitutions: boolean,
  recipes: RecipeOption[],
): BasketPlanRequest {
  const plan: RecipePlanInput[] = selections.map((sel) => ({
    query: resolveRecipeName(sel.recipeId, recipes),
    servings: Math.max(1, Math.floor(Number(sel.servings) || 1)),
  }));
  return {
    recipes: plan,
    include_optional: true,
    enable_substitutions: enableSubstitutions,
  };
}

// A working basket item ready to add to the manual (Zustand) basket.
// Keeps the estimate clearly separated from live retailer pricing.
export interface BasketLineToAdd {
  productId: string | number;
  name: string;
  brand: string;
  price: number; // sample catalogue price, cents->dollars
  packSize: string;
  category: string;
  imageUrl: string;
  source: string;
  quantity: number; // packs_needed
}

// Build an addable product from a planned requirement whose line total is
// calculable. Returns null when the item cannot be priced (missing pack /
// incompatible unit / unmatched / decision rejected).
export function buildAddableProduct(
  line: PlannedRequirement,
): BasketLineToAdd | null {
  if (!line.product) return null;
  if (line.line_total_cents === null) return null;
  if (line.substitution_decision === "rejected") return null;
  if (line.packs_needed === null || line.packs_needed <= 0) return null;
  const price = line.product.price;
  if (!Number.isFinite(price) || price <= 0) return null;
  return {
    productId: line.product.id,
    name: line.product.name,
    brand: line.product.brand,
    price,
    packSize: line.product.pack_size || "",
    category: line.product.category || "",
    imageUrl: line.product.image_url || "",
    source: line.product.source || "sample",
    quantity: line.packs_needed,
  };
}
