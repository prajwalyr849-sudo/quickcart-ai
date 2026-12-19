import { useCallback, useEffect, useRef, useState } from "react";
import { LoaderCircle, RefreshCw, ShoppingBasket, Trash2, ShieldAlert } from "lucide-react";
import { Link } from "react-router-dom";
import "./BasketPlan.css";
import { useBasketStore } from "../store/basketStore";
import type { Product } from "../lib/types";
import type {
  BasketPlanRequest,
  LineStatus,
  PlannedRequirement,
  RecipePlanInput,
  RecipeSelection,
} from "../lib/basketTypes";
import {
  basketResponseToPlanned,
  consumptionCostCents,
  formatMoneyCents,
  formatMoneyString,
  makePlannedBasketControls,
  remainingQuantity,
  remainingValueCents,
} from "../lib/basketLogic";
import { BasketApiError, buildBasketRequest, fetchRecipes, planBasket } from "../lib/basketApi";

const API_NOTE =
  "Prices and availability are estimates from the offline sample catalogue, not live retailer prices or real-time availability.";

function statusBadge(status: LineStatus): React.ReactNode {
  switch (status) {
    case "matched":
      return <span className="status matched">Matched</span>;
    case "low_confidence":
      return <span className="status low_confidence">Low confidence &mdash; review</span>;
    default:
      return <span className="status unmatched">Unmatched</span>;
  }
}

function formatQty(quantity: number, unit: string): string {
  const q = Number.isFinite(quantity) ? quantity : 0;
  return `${q.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 2 })}${unit ? ` ${unit}` : ""}`.trim();
}

function toProduct(
  p: { id: string | number; name: string; brand: string; price: number; packSize: string; category: string; imageUrl: string; source: string },
  quantity: number,
): Product {
  return {
    id: p.id,
    name: p.name,
    brand: p.brand,
    price: p.price,
    availability: "in_stock",
    packSize: p.packSize,
    category: p.category,
    description: "",
    imageUrl: p.imageUrl,
    tags: [],
    platform: "sample_catalogue",
    source: p.source as "live" | "sample",
    quantity,
  };
}

export default function BasketPlan() {
  const [recipes, setRecipes] = useState<Array<{ id: string; name: string; default_servings: number }>>([]);
  const [recipesLoading, setRecipesLoading] = useState(false);
  const [recipesError, setRecipesError] = useState<string | null>(null);
  const [selections, setSelections] = useState<RecipeSelection[]>([]);
  const [enableSubstitutions, setEnableSubstitutions] = useState(false);
  const [planned, setPlanned] = useState<ReturnType<typeof makePlannedBasketControls> | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);
  const [restaurantPrice, setRestaurantPrice] = useState<number | null>(null);
  const addItem = useBasketStore((state) => state.addItem);

  const tick = useCallback(() => setVersion((v) => v + 1), []);
  const current = planned?.getBasket();

  useEffect(() => {
    let cancelled = false;
    setRecipesLoading(true);
    setRecipesError(null);
    fetchRecipes()
      .then(({ recipes: list }) => {
        if (!cancelled) setRecipes(list);
      })
      .catch((err) => {
        if (!cancelled) {
          setRecipesError(err instanceof BasketApiError ? err.message : "Unable to load recipes.");
        }
      })
      .finally(() => {
        if (!cancelled) setRecipesLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  const addRecipe = (recipeId: string) => {
    if (selections.some((s) => s.recipeId === recipeId)) return;
    const recipe = recipes.find((r) => r.id === recipeId);
    setSelections([...selections, { recipeId, servings: Math.max(1, recipe?.default_servings || 2) }]);
    setError(null);
  };

  const removeRecipe = (recipeId: string) => {
    setSelections(selections.filter((s) => s.recipeId !== recipeId));
    setError(null);
  };

  const setRecipeServings = (recipeId: string, servings: number) => {
    setSelections(selections.map((s) => (s.recipeId === recipeId ? { ...s, servings: Math.max(1, servings) } : s)));
  };

  const generateBasket = async (event: React.FormEvent) => {
    event.preventDefault();
    if (selections.length === 0) {
      setError("Select at least one recipe.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const request: BasketPlanRequest = buildBasketRequest(selections, enableSubstitutions, recipes);
      const response = await planBasket(request);
      const plannedBasket = basketResponseToPlanned(response);
      setPlanned(makePlannedBasketControls(plannedBasket));
      setVersion((v) => v + 1);
    } catch (err) {
      setError(
        err instanceof BasketApiError
          ? err.message
          : err instanceof Error
            ? err.message
            : "Unable to build the basket. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  const adjustServings = (ingredientId: string, servings: number) => {
    if (!planned) return;
    planned.setServings(ingredientId, servings);
    tick();
  };

  const removePlannedRecipe = (recipeId: string) => {
    if (!planned) return;
    planned.removeRecipe(recipeId);
    tick();
  };

  const setSubstitutionDecision = (ingredientId: string, decision: "approved" | "rejected") => {
    if (!planned) return;
    planned.setSubstitutionDecision(ingredientId, decision);
    tick();
  };

  const resetDecisions = () => {
    if (!planned) return;
    planned.resetDecisions();
    tick();
  };

  const addableProducts = planned
    ? planned.getAddableProducts()
    : [];

  const totals = planned ? planned.summaryTotals() : null;

  // Cost breakdown: full pack purchase vs actual recipe consumption.
  const fullPackCostCents = totals?.estimatedTotalCents ?? 0;
  let consumptionCostCentsTotal = 0;
  let estimableLineCount = 0;
  for (const req of current?.requirements ?? []) {
    const consumed = consumptionCostCents(req);
    if (consumed != null) {
      consumptionCostCentsTotal += consumed;
      estimableLineCount += 1;
    }
  }
  const remainingValueCentsTotal = fullPackCostCents - consumptionCostCentsTotal;

  const restaurantCents = restaurantPrice != null ? Math.round(restaurantPrice * 100) : null;
  let comparison: "cheaper" | "more_expensive" | "equal" | null = null;
  let savingsCents = 0;
  if (restaurantCents != null) {
    if (consumptionCostCentsTotal < restaurantCents) comparison = "cheaper";
    else if (consumptionCostCentsTotal > restaurantCents) comparison = "more_expensive";
    else comparison = "equal";
    savingsCents = restaurantCents - consumptionCostCentsTotal;
  }

  const handleRestaurantPriceChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const value = Number(event.target.value);
    setRestaurantPrice(Number.isFinite(value) && value >= 0 ? value : null);
  };

  if (recipesLoading && recipes.length === 0) {
    return (
      <div className="basket-plan-page">
        <header className="page-heading"><div><span className="eyebrow">Basket planning</span><h1>Build your basket</h1></div></header>
        <div className="state-panel"><LoaderCircle className="spin" size={30} /><p>Loading recipes&hellip;</p></div>
      </div>
    );
  }

  return (
    <div className="basket-plan-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">Basket planning</span>
          <h1>Build your optimized basket</h1>
        </div>
        <Link className="secondary-button" to="/basket"><ShoppingBasket size={17} /> View manual basket</Link>
      </header>

      {recipesError && <div className="state-panel error" role="alert">{recipesError}</div>}

      <section className="plan-form">
        <form onSubmit={generateBasket}>
          <div className="form-grid">
            <div className="form-group">
              <label>Recipes</label>
              <div className="recipe-picker">
                {recipes.map((recipe) => (
                  <button
                    key={recipe.id}
                    type="button"
                    className={`recipe-chip${selections.some((s) => s.recipeId === recipe.id) ? " active" : ""}`}
                    onClick={() => addRecipe(recipe.id)}
                    aria-pressed={selections.some((s) => s.recipeId === recipe.id)}
                  >
                    {recipe.name}
                    <span className="recipe-chip-meta">{recipe.default_servings} servings</span>
                  </button>
                ))}
                {recipes.length === 0 && <p className="no-recipes">No recipes available.</p>}
              </div>
            </div>

            <div className="form-group">
              <label>Selected recipes &amp; servings</label>
              <div className="selection-list">
                {selections.map((sel) => {
                  const recipe = recipes.find((r) => r.id === sel.recipeId);
                  return (
                    <div className="selection-item" key={sel.recipeId}>
                      <div className="selection-info">
                        <strong>{recipe?.name || sel.recipeId}</strong>
                        <span className="selection-meta">{recipe?.default_servings} servings</span>
                      </div>
                      <div className="servings-control">
                        <label htmlFor={`servings-${sel.recipeId}`}>Servings</label>
                        <input
                          id={`servings-${sel.recipeId}`}
                          type="number"
                          min="1"
                          max="1000"
                          value={sel.servings}
                          onChange={(event) => setRecipeServings(sel.recipeId, Math.max(1, Number(event.target.value) || 1))}
                        />
                      </div>
                      <button type="button" className="remove-recipe" onClick={() => removeRecipe(sel.recipeId)} aria-label={`Remove ${recipe?.name}}`}><Trash2 size={16} /></button>
                    </div>
                  );
                })}
                {selections.length === 0 && <p className="no-selection">Select recipes from the list above to plan a consolidated basket.</p>}
              </div>
            </div>

            <div className="form-group options">
              <label className="checkbox-label">
                <input type="checkbox" checked={enableSubstitutions} onChange={(event) => setEnableSubstitutions(event.target.checked)} /> Include substitution suggestions for unmatched ingredients (review required before use)
              </label>
            </div>
          </div>

          <div className="form-actions">
            <button type="submit" className="primary-button" disabled={loading || selections.length === 0}>
              {loading ? <LoaderCircle className="spin" size={17} /> : <RefreshCw size={17} />}
              {loading ? "Planning basket&hellip;" : "Generate basket"}
            </button>
          </div>
        </form>

        {error && <div className="state-panel error" role="alert">{error}</div>}
      </section>

      {!planned && selections.length > 0 && (
        <p className="hint">Select recipes and click &ldquo;Generate basket&rdquo; to build a consolidated, pack-optimized shopping basket.</p>
      )}

      {planned && current && (
        <>
          <section className="summary-bar">
            <div className="summary-card">
              <span className="label">Recipes</span>
              <strong>{current.summary.recipe_count}</strong>
            </div>
            <div className="summary-card">
              <span className="label">Consolidated ingredients</span>
              <strong>{current.requirements.length}</strong>
            </div>
            <div className="summary-card">
              <span className="label">Matched</span>
              <strong style={{ color: "#15803d" }}>{totals?.matchedCount ?? current.summary.matched_count}</strong>
            </div>
            <div className="summary-card">
              <span className="label">Low confidence</span>
              <strong style={{ color: "#b45309" }}>{totals?.lowConfidenceCount ?? current.summary.low_confidence_count}</strong>
            </div>
            <div className="summary-card">
              <span className="label">Unmatched</span>
              <strong style={{ color: "#9b4b46" }}>{totals?.unmatchedCount ?? current.summary.unmatched_count}</strong>
            </div>
            <div className="summary-card total">
              <span className="label">Estimated total</span>
              <strong>{formatMoneyString(current.summary.estimated_total_cost)}</strong>
              <span className="note">sample catalogue estimate</span>
            </div>
          </section>

          <p className="estimate-note"><ShieldAlert size={14} /> {API_NOTE}</p>

          {current.requirements.length > 0 && (
            <>
              <section className="cost-breakdown">
                <h2>Cost breakdown</h2>
                <p>
                  The full grocery purchase buys whole packs. Only a portion is consumed by this
                  recipe; the rest stays in your pantry for future meals.
                </p>
                <div className="cost-grid">
                  <div className="cost-card full">
                    <span className="label">Full grocery purchase</span>
                    <strong>{formatMoneyCents(fullPackCostCents)}</strong>
                    <span className="note">Whole packs bought today</span>
                  </div>
                  <div className="cost-card consume">
                    <span className="label">Recipe consumption cost</span>
                    <strong>{formatMoneyCents(consumptionCostCentsTotal)}</strong>
                    <span className="note">
                      Portion this recipe consumes ({estimableLineCount} of{" "}
                      {current.requirements.length} priced lines)
                    </span>
                  </div>
                  <div className="cost-card remaining">
                    <span className="label">Remaining grocery value</span>
                    <strong>{formatMoneyCents(remainingValueCentsTotal)}</strong>
                    <span className="note">Leftovers for future meals</span>
                  </div>
                </div>
              </section>

              <section className="eatout-comparison">
                <h2>Cook at Home vs Eat Out</h2>
                <div className="eatout-input">
                  <label htmlFor="restaurant-price">
                    Restaurant estimate for this meal
                  </label>
                  <div className="price-input-wrap">
                    <span>₹</span>
                    <input
                      id="restaurant-price"
                      type="number"
                      min="0"
                      step="1"
                      value={restaurantPrice ?? ""}
                      onChange={handleRestaurantPriceChange}
                      placeholder="e.g. 150"
                      aria-label="Restaurant price in rupees"
                    />
                  </div>
                  <p className="eatout-hint">
                    Enter what a restaurant would charge for the same meal (for example ₹150 for two
                    people).
                  </p>
                </div>

                {restaurantPrice != null && (
                  <div className="eatout-result">
                    {comparison === "cheaper" && (
                      <div className="result cheaper">
                        <strong>Cooking at home is cheaper for this meal.</strong>{" "}
                        The ingredients this recipe consumes cost{" "}
                        {formatMoneyCents(consumptionCostCentsTotal)} versus ₹{restaurantPrice}
                        eating out — you save {formatMoneyCents(savingsCents)} on the food you
                        actually eat.
                      </div>
                    )}
                    {comparison === "more_expensive" && (
                      <div className="result more_expensive">
                        <strong>Eating out is cheaper for this meal.</strong>{" "}
                        ₹{restaurantPrice} eating out versus{" "}
                        {formatMoneyCents(consumptionCostCentsTotal)} of ingredients this recipe
                        consumes. The remaining {formatMoneyCents(remainingValueCentsTotal)} of
                        groceries is available for future meals.
                      </div>
                    )}
                    {comparison === "equal" && (
                      <div className="result equal">
                        The cost of ingredients this recipe consumes
                        ({formatMoneyCents(consumptionCostCentsTotal)}) matches the restaurant
                        price of ₹{restaurantPrice}.
                      </div>
                    )}
                  </div>
                )}

                <div className="eatout-explanation">
                  <h3>How to read this comparison</h3>
                  <ul>
                    <li>
                      The full grocery purchase ({formatMoneyCents(fullPackCostCents)}) may cost
                      more upfront than eating out, because you buy whole packs.
                    </li>
                    <li>
                      Only a portion of those groceries is consumed in this recipe — the
                      consumption cost is {formatMoneyCents(consumptionCostCentsTotal)}.
                    </li>
                    <li>
                      The remaining {formatMoneyCents(
                        remainingValueCentsTotal,
                      )} of ingredients is available for future meals.
                    </li>
                    <li>
                      QuickCart AI only says cooking at home is cheaper when the calculated
                      consumption cost supports that conclusion.
                    </li>
                  </ul>
                </div>
              </section>
            </>
          )}

          <section className="results">
            <h2 className="results-heading">Consolidated ingredients</h2>

            {current.requirements.length === 0 && (
              <div className="state-panel"><ShoppingBasket size={34} /><h2>Empty basket</h2><p>No ingredients to display.</p></div>
            )}

            <div className="results-group">
              <h3>Matched products</h3>
              <div className="line-list">
                {current.requirements.filter((r) => r.status === "matched").map(renderLine)}
              </div>
            </div>

            <div className="results-group">
              <h3>
                Low-confidence matches <span className="count">({current.requirements.filter((r) => r.status === "low_confidence").length})</span>
              </h3>
              <div className="line-list">
                {current.requirements.filter((r) => r.status === "low_confidence").map(renderLine)}
                {current.requirements.filter((r) => r.status === "low_confidence").length === 0 && <p className="none">None.</p>}
              </div>
              {current.requirements.some((r) => r.status === "low_confidence") && (
                <p className="review-hint">These items are matched but below the confidence threshold. Review before adding to your basket.</p>
              )}
            </div>

            <div className="results-group unmatched-section">
              <h3>
                Unmatched ingredients <span className="count">({current.requirements.filter((r) => r.status === "unmatched").length})</span>
              </h3>
              <div className="line-list">
                {current.requirements.filter((r) => r.status === "unmatched").map(renderLine)}
                {current.requirements.filter((r) => r.status === "unmatched").length === 0 && <p className="none">None &mdash; every ingredient has a catalogue match.</p>}
              </div>
            </div>
          </section>

          {addableProducts.length > 0 && (
            <section className="add-section">
              <h3>Add to manual basket</h3>
              <p>Add priced items to your manual basket (quantities are in packs; adjust in the basket page).</p>
              <div className="add-grid">
                {addableProducts.map((p) => (
                  <article className="add-card" key={String(p.productId)}>
                    <div><strong>{p.name}</strong><span>{p.brand} &middot; {p.packSize}</span></div>
                    <div><strong>{formatMoneyCents(Math.round(p.price * 100 * p.quantity))}</strong></div>
                    <button type="button" className="primary-button" onClick={() => addItem(toProduct({ id: p.productId, name: p.name, brand: p.brand, price: p.price, packSize: p.packSize, category: p.category, imageUrl: p.imageUrl, source: p.source }, p.quantity))}>Add to basket</button>
                  </article>
                ))}
              </div>
            </section>
          )}
        </>
      )}
    </div>
  );

  function renderLine(r: PlannedRequirement) {
    const isLow = r.status === "low_confidence";
    const isUnmatched = r.status === "unmatched";
    const suggestion = r.substitution_suggestion;
    const decision = r.substitution_decision;
    const effectiveProduct = decision === "approved" && suggestion ? suggestion.product : r.product;
    const linePrice = r.line_total_cents !== null ? formatMoneyCents(r.line_total_cents) : "not estimable";
    const packs = r.packs_needed ?? null;
    const canAdd = r.line_total_cents !== null && decision !== "rejected" && packs !== null && packs > 0 && !!effectiveProduct;
    const sourceNames = r.source_recipes.map((s) => s.recipe_name).join(", ");
    const remQty = remainingQuantity(r);

    return (
      <article className={`line-item ${r.status}${decision === "approved" ? " approved" : ""}${decision === "rejected" ? " rejected" : ""}`} key={r.ingredient_id}>
        <div className="line-info">
          <div className="line-name-row">
            <strong>{r.name}</strong>
            {statusBadge(r.status)}
          </div>
          <div className="line-detail">
            <span>Required: {formatQty(r.required_quantity, r.required_unit)}</span>
            {effectiveProduct && packs !== null && (
              <>
                <span> &middot; Buy {packs} pack{packs === 1 ? "" : "s"} ({formatQty(r.purchase_quantity ?? 0, r.purchase_unit ?? "")})</span>
                <span> &middot; Pack {effectiveProduct.pack_size}</span>
                {remQty != null && remQty > 0 && (
                  <span> &middot; Remaining: {formatQty(remQty, r.purchase_unit ?? r.required_unit)} for future meals</span>
                )}
              </>
            )}
            <span> &middot; {linePrice}</span>
            <span className="confidence">Confidence {Math.round((r.match_score ?? 0) * 100)}%</span>
          </div>
          <div className="line-sources">From: {sourceNames}</div>
          {r.notes.length > 0 && <div className="line-notes">{r.notes.join(" &middot; ")}</div>}
          {suggestion && decision === "pending" && (
            <div className="substitution-prompt">
              <span>Suggested substitute: <strong>{suggestion.product.name}</strong> ({suggestion.product.brand}) &mdash; {suggestion.reason}</span>
              <div className="substitution-actions">
                <button type="button" className="secondary-button" onClick={() => setSubstitutionDecision(r.ingredient_id, "approved")}>Approve</button>
                <button type="button" className="secondary-button" onClick={() => setSubstitutionDecision(r.ingredient_id, "rejected")}>Reject</button>
              </div>
            </div>
          )}
          {decision === "approved" && suggestion && (
            <div className="decision-note approved">Substitution approved: {suggestion.product.name} will be used.</div>
          )}
          {decision === "rejected" && (
            <div className="decision-note rejected">Substitution rejected. Item remains unmatched / not added automatically.</div>
          )}
        </div>
        <div className="line-actions">
          {isUnmatched ? (
            <span className="line-unmatched">Not added to basket &mdash; no compatible product.</span>
          ) : canAdd ? (
            <button type="button" className="primary-button" disabled={!canAdd} onClick={() => {
              const p = effectiveProduct!;
              addItem(toProduct({ id: p.id, name: p.name, brand: p.brand, price: p.price, packSize: p.pack_size, category: p.category, imageUrl: p.image_url, source: p.source }, packs!));
              setError(null);
            }}>Add {packs} pack{packs === 1 ? "" : "s"}</button>
          ) : (
            <span className="line-not-addable">Cannot be added (price not estimable).</span>
          )}
          <button type="button" className="remove-recipe" onClick={() => removePlannedRecipe(r.ingredient_id)} aria-label={`Remove ${r.name}`}><Trash2 size={16} /></button>
        </div>
      </article>
    );
  }
}
