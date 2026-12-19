// Pure logic for converting a backend BasketResponse into the internal working
// PlannedBasket shape, plus working-basket controls (quantity edits, removal,
// substitution approval/rejection). No network, no DOM.

import {
  buildAddableProduct,
  centsFromDollarString,
  emptyBasket,
  formatMoneyCents,
  formatMoneyString,
  sumLineTotals,
} from "./basketTypes.ts";
import type {
  BasketResponse,
  CostStatus,
  LineItem,
  LineStatus,
  PlannedBasket,
  PlannedRequirement,
  ProductInfo,
  RecipePlanInput,
  RecipeSelection,
  SourceIngredient,
  SubstitutionDecision,
  SubstitutionSuggestion,
  UnmatchedIngredient,
} from "./basketTypes.ts";

// ---------------------------------------------------------------------------
// Classification
// ---------------------------------------------------------------------------

function classifyStatus(status: string | undefined): LineStatus {
  switch (status) {
    case "LOW_CONFIDENCE":
      return "low_confidence";
    case "UNMATCHED":
      return "unmatched";
    default:
      return "matched";
  }
}

// ---------------------------------------------------------------------------
// Response -> PlannedBasket
// ---------------------------------------------------------------------------

export function basketResponseToPlanned(
  response: BasketResponse,
): PlannedBasket {
  const byIngredient = new Map(response.line_items.map((li) => [li.ingredient_id, li]));
  const planned: PlannedRequirement[] = response.requirements.map((req) => {
    const line = byIngredient.get(req.ingredient_id) ?? null;
    const unmatched = response.unmatched_ingredients.find(
      (u) => u.ingredient_id === req.ingredient_id,
    );
    const product = line?.product ?? null;
    const status = line ? classifyStatus(line.matching_status) : "unmatched";
    const reviewRequired =
      line?.review_required ?? unmatched?.review_required ?? status === "unmatched";
    const substitutionSuggestion =
      line?.substitution_suggestion ??
      unmatched?.substitution_suggestion ??
      null;
    const explanation =
      line?.notes?.[0] ??
      unmatched?.explanation ??
      (status === "unmatched" ? "No compatible product found" : "");
    const lineTotalCents = line?.line_total
      ? centsFromDollarString(line.line_total)
      : null;
    const packsNeeded = line?.packs_needed ?? null;
    const purchaseQuantity = line?.purchase_quantity ?? null;
    const purchaseUnit = line?.purchase_unit ?? null;
    const excessQuantity = line?.excess_quantity ?? null;
    const costStatus = (line?.cost_status ?? "missing_pack") as CostStatus;

    return {
      ingredient_id: req.ingredient_id,
      name: req.name,
      normalized_name: req.normalized_name,
      required_quantity: req.quantity,
      required_unit: req.unit,
      unit_category: req.unit_category,
      source_recipes: req.source_recipes ?? [],
      status,
      match_score: line?.match_score ?? unmatched?.match_score ?? 0,
      explanation,
      product,
      packs_needed: packsNeeded,
      purchase_quantity: purchaseQuantity,
      purchase_unit: purchaseUnit,
      excess_quantity: excessQuantity,
      line_total_cents: lineTotalCents,
      currency: line?.currency ?? response.summary.currency ?? "INR",
      cost_status: costStatus,
      review_required: reviewRequired,
      notes: line?.notes ?? (unmatched ? [unmatched.explanation] : []),
      substitution_suggestion: substitutionSuggestion,
      substitution_decision: "pending",
    };
  });

  const summary = response.summary;

  return {
    basket_id: response.basket_id ?? null,
    recipes: response.recipes ?? [],
    requirements: planned,
    summary,
    loading: false,
    error: null,
    last_request: null,
  };
}

// ---------------------------------------------------------------------------
// Working-basket controls
// ---------------------------------------------------------------------------

export interface PlannedBasketControls {
  getBasket: () => PlannedBasket;
  setServings: (ingredient_id: string, servings: number) => void;
  removeRecipe: (recipeId: string) => void;
  toggleSubstitutionDecision: (ingredient_id: string) => void;
  setSubstitutionDecision: (ingredient_id: string, decision: SubstitutionDecision) => void;
  setLastRequest: (request: RecipePlanInput[] | null) => void;
  resetDecisions: () => void;
  getAddableProducts: () => NonNullable<ReturnType<typeof buildAddableProduct>>[];
  summaryTotals: () => {
    matchedCount: number;
    lowConfidenceCount: number;
    unmatchedCount: number;
    unestimatedCount: number;
    estimatedTotalCents: number;
    totalPacks: number | null;
  };
}

// Build controls over a cloned PlannedBasket (immutable-ish updates).
export function makePlannedBasketControls(initial: PlannedBasket): PlannedBasketControls {
  let basket = { ...initial, requirements: [...initial.requirements] };

  const clone = () => ({ ...basket, requirements: [...basket.requirements] });

  const findIndex = (ingredient_id: string) =>
    basket.requirements.findIndex((r) => r.ingredient_id === ingredient_id);

  const setServings = (ingredient_id: string, servings: number) => {
    const idx = findIndex(ingredient_id);
    if (idx < 0) return;
    const next = clone();
    const line = next.requirements[idx];
    // Servings live on source recipes; scale quantity proportionally per recipe.
    const newSources = line.source_recipes.map((src) => ({
      ...src,
      servings: Math.max(1, Math.floor(servings)),
      quantity: src.quantity * Math.max(1, Math.floor(servings)),
    }));
    next.requirements[idx] = { ...line, source_recipes: newSources };
    basket = next;
  };

  const removeRecipe = (recipeId: string) => {
    const next = clone();
    next.requirements = next.requirements.map((line) => {
      const sources = line.source_recipes.filter((s) => s.recipe_id !== recipeId);
      if (sources.length === line.source_recipes.length) return line;
      return { ...line, source_recipes: sources };
    });
    // Drop requirements with no remaining sources.
    next.requirements = next.requirements.filter(
      (line) => line.source_recipes.length > 0,
    );
    basket = next;
  };

  const setSubstitutionDecision = (ingredient_id: string, decision: SubstitutionDecision) => {
    const idx = findIndex(ingredient_id);
    if (idx < 0) return;
    const next = clone();
    next.requirements[idx] = { ...next.requirements[idx], substitution_decision: decision };
    basket = next;
  };

  const toggleSubstitutionDecision = (ingredient_id: string) => {
    const idx = findIndex(ingredient_id);
    if (idx < 0) return;
    const current = basket.requirements[idx].substitution_decision;
    const next =
      current === "pending" ? "approved" : current === "approved" ? "rejected" : "pending";
    setSubstitutionDecision(ingredient_id, next);
  };

  const setLastRequest = (request: RecipePlanInput[] | null) => {
    basket = { ...basket, last_request: request ? { recipes: request } : null };
  };

  const resetDecisions = () => {
    const next = clone();
    next.requirements = next.requirements.map((r) => ({ ...r, substitution_decision: "pending" }));
    basket = next;
  };

  const getAddableProducts = () =>
    basket.requirements
      .filter((r) => r.substitution_decision !== "rejected")
      .map(buildAddableProduct)
      .filter((p): p is NonNullable<ReturnType<typeof buildAddableProduct>> => p !== null);

  const summaryTotals = () => {
    const matchedCount = basket.requirements.filter((r) => r.status === "matched").length;
    const lowConfidenceCount = basket.requirements.filter((r) => r.status === "low_confidence").length;
    const unmatchedCount = basket.requirements.filter((r) => r.status === "unmatched").length;
    const unestimatedCount = basket.requirements.filter((r) => r.line_total_cents === null).length;
    const estimatedTotalCents = sumLineTotals(basket.requirements);
    const totalPacks = basket.requirements.reduce(
      (sum, r) => sum + (r.packs_needed ?? 0),
      0,
    );
    return {
      matchedCount,
      lowConfidenceCount,
      unmatchedCount,
      unestimatedCount,
      estimatedTotalCents,
      totalPacks: totalPacks > 0 ? totalPacks : null,
    };
  };

  return {
    getBasket: () => basket,
    setServings,
    removeRecipe,
    toggleSubstitutionDecision,
    setSubstitutionDecision,
    setLastRequest,
    resetDecisions,
    getAddableProducts,
    summaryTotals,
  };
}

// ---------------------------------------------------------------------------
// Cost breakdown helpers (whole-pack purchase vs. recipe consumption)
// ---------------------------------------------------------------------------

/**
 * Portion of a line's pack cost actually consumed by the recipe, in cents.
 * Uses the backend's purchase/excess quantities (purchase units) so a 1 kg
 * pack with 400 g left over consumes 60% of the line total (600 g used).
 * Returns null when the line cannot be priced or its quantities are unknown.
 */
export function consumptionCostCents(line: PlannedRequirement): number | null {
  if (line.line_total_cents === null) return null;
  const purchase = line.purchase_quantity;
  if (purchase === null || !Number.isFinite(purchase) || purchase <= 0) {
    return null;
  }
  let consumed: number;
  if (line.excess_quantity !== null && Number.isFinite(line.excess_quantity)) {
    consumed = Math.min(purchase, Math.max(0, purchase - line.excess_quantity));
  } else if (
    line.required_unit === line.purchase_unit &&
    Number.isFinite(line.required_quantity)
  ) {
    consumed = Math.min(purchase, Math.max(0, line.required_quantity));
  } else {
    return null;
  }
  const fraction = consumed / purchase;
  return Math.round(line.line_total_cents * fraction);
}

/**
 * Quantity left over after the recipe uses what it needs, in purchase units.
 */
export function remainingQuantity(line: PlannedRequirement): number | null {
  if (line.excess_quantity === null || !Number.isFinite(line.excess_quantity)) {
    return null;
  }
  return Math.max(0, line.excess_quantity);
}

/**
 * Value of the leftover portion of a purchased pack, in cents.
 */
export function remainingValueCents(line: PlannedRequirement): number | null {
  if (line.line_total_cents === null) return null;
  const consumed = consumptionCostCents(line);
  if (consumed === null) return null;
  return Math.max(0, line.line_total_cents - consumed);
}

// Re-export helpers for page consumers.
export {
  emptyBasket,
  centsFromDollarString,
  formatMoneyCents,
  formatMoneyString,
  sumLineTotals,
  buildAddableProduct,
};
export type {
  PlannedBasket,
  PlannedRequirement,
  RecipeSelection,
  SubstitutionDecision,
  LineStatus,
};
