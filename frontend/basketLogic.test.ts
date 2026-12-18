// Pure logic tests for basketLogic.ts. Run with `node --experimental-strip-types --test`.
// This file lives outside frontend/src so `tsc --noEmit` does not type-check it
// (node:test types and @types/node are not installed). No network, no mock responses.

import assert from "node:assert";
import {
  describe,
  it,
} from "node:test";
import {
  basketResponseToPlanned,
  makePlannedBasketControls,
  centsFromDollarString,
  formatMoneyCents,
  formatMoneyString,
  sumLineTotals,
  emptyBasket,
  buildAddableProduct,
} from "./src/lib/basketLogic.ts";
import type {
  BasketResponse,
  PlannedRequirement,
} from "./src/lib/basketLogic.ts";

function lineItem(overrides: Partial<PlannedRequirement> = {}): PlannedRequirement {
  return {
    ingredient_id: "ing-1",
    name: "Basmati rice",
    normalized_name: "basmati rice",
    required_quantity: 600,
    required_unit: "g",
    unit_category: "mass",
    source_recipes: [
      {
        recipe_id: "chicken_biryani",
        recipe_name: "Chicken Biryani",
        servings: 4,
        quantity: 600,
        unit: "g",
        is_optional: false,
      },
    ],
    status: "matched",
    match_score: 0.92,
    explanation: "Category-compatible match",
    product: {
      id: "cat-25",
      name: "Basmati Rice",
      brand: "Demo Staples",
      category: "Rice & Grains",
      price: 120,
      pack_size: "1 kg",
      pack_quantity: 1,
      pack_unit: "kg",
      availability: "in_stock",
      availability_source: "sample_catalogue_static",
      source: "sample",
      image_url: "",
      ranking_score: 0.92,
      similarity: 0.92,
      match_explanation: "Exact match",
      matching_method: "semantic",
    },
    packs_needed: 1,
    purchase_quantity: 1000,
    purchase_unit: "g",
    excess_quantity: 400,
    line_total_cents: 12000,
    currency: "INR",
    cost_status: "calculated",
    review_required: false,
    notes: [],
    substitution_suggestion: null,
    substitution_decision: "pending",
    ...overrides,
  } as PlannedRequirement;
}

describe("money helpers", () => {
  it("parses 2-decimal dollar strings to cents", () => {
    assert.strictEqual(centsFromDollarString("775.00"), 77500);
    assert.strictEqual(centsFromDollarString("12.50"), 1250);
    assert.strictEqual(centsFromDollarString("0.00"), 0);
  });

  it("returns null for invalid money strings", () => {
    assert.strictEqual(centsFromDollarString(null as unknown as string), null);
    assert.strictEqual(centsFromDollarString(undefined as unknown as string), null);
    assert.strictEqual(centsFromDollarString(""), null);
    assert.strictEqual(centsFromDollarString("not-a-number"), null);
  });

  it("formats cents back to money", () => {
    assert.strictEqual(formatMoneyCents(77500), "₹775.00");
    assert.strictEqual(formatMoneyCents(1250), "₹12.50");
    assert.strictEqual(formatMoneyCents(null), "₹0.00");
  });

  it("formats raw money strings", () => {
    assert.strictEqual(formatMoneyString("12.00"), "₹12.00");
    assert.strictEqual(formatMoneyString(null), "₹0.00");
  });

  it("sums line totals", () => {
    const lines = [
      lineItem({ line_total_cents: 12000 }),
      lineItem({ ingredient_id: "ing-2", line_total_cents: 38000 }),
      lineItem({ ingredient_id: "ing-3", line_total_cents: null }),
    ];
    assert.strictEqual(sumLineTotals(lines), 50000);
  });
});

describe("basketResponseToPlanned", () => {
  it("converts matched lines and keeps unmatched separate", () => {
    const response: BasketResponse = {
      basket_id: "b1",
      recipes: [
        {
          recipe_id: "r1",
          recipe_name: "Chicken Biryani",
          servings: 4,
          default_servings: 2,
          ingredient_count: 20,
          parsed_successfully: true,
          error: null,
        },
      ],
      requirements: [
        {
          ingredient_id: "ing-1",
          name: "Basmati rice",
          normalized_name: "basmati rice",
          quantity: 600,
          unit: "g",
          unit_category: "mass",
          source_ingredient_count: 1,
          source_recipes: [
            { recipe_id: "r1", recipe_name: "Chicken Biryani", servings: 4, quantity: 600, unit: "g" },
          ],
        },
        {
          ingredient_id: "ing-2",
          name: "Yogurt",
          normalized_name: "yogurt",
          quantity: 200,
          unit: "g",
          unit_category: "mass",
          source_ingredient_count: 1,
          source_recipes: [
            { recipe_id: "r1", recipe_name: "Chicken Biryani", servings: 4, quantity: 200, unit: "g" },
          ],
        },
      ],
      line_items: [
        {
          ingredient_id: "ing-1",
          name: "Basmati rice",
          normalized_name: "basmati rice",
          required_quantity: 600,
          required_unit: "g",
          unit_category: "mass",
          matching_status: "MATCHED",
          match_score: 0.92,
          product: lineItem().product,
          packs_needed: 1,
          purchase_quantity: 1000,
          purchase_unit: "g",
          excess_quantity: 400,
          line_total: "120.00",
          currency: "INR",
          cost_status: "calculated",
          substitution_suggestion: null,
          review_required: false,
          notes: [],
        },
      ],
      unmatched_ingredients: [
        {
          ingredient_id: "ing-2",
          name: "Yogurt",
          normalized_name: "yogurt",
          required_quantity: 200,
          required_unit: "g",
          unit_category: "mass",
          matching_status: "UNMATCHED",
          match_score: 0.0,
          explanation: "No compatible product found",
          substitution_suggestion: null,
          review_required: true,
        },
      ],
      summary: {
        recipe_count: 1,
        line_item_count: 1,
        matched_count: 1,
        low_confidence_count: 0,
        unmatched_count: 1,
        total_packs: 1,
        estimated_total_cost: "120.00",
        unestimated_items: 1,
        currency: "INR",
        cost_basis: "estimated_catalogue",
        availability_basis: "sample_catalogue_static",
        note: "estimates",
      },
    };

    const planned = basketResponseToPlanned(response);
    assert.strictEqual(planned.requirements.length, 2);
    const rice = planned.requirements.find((r) => r.ingredient_id === "ing-1")!;
    assert.strictEqual(rice.status, "matched");
    assert.strictEqual(rice.line_total_cents, 12000);
    assert.ok(rice.product);
    const yogurt = planned.requirements.find((r) => r.ingredient_id === "ing-2")!;
    assert.strictEqual(yogurt.status, "unmatched");
    assert.strictEqual(yogurt.line_total_cents, null);
    assert.strictEqual(yogurt.review_required, true);
    assert.strictEqual(planned.summary.unmatched_count, 1);
    assert.strictEqual(planned.summary.estimated_total_cost, "120.00");
  });

  it("classifies LOW_CONFIDENCE as low_confidence", () => {
    const response: BasketResponse = {
      basket_id: "b1",
      recipes: [],
      requirements: [lineItem()],
      line_items: [
        {
          ingredient_id: "ing-1",
          name: "Basmati rice",
          normalized_name: "basmati rice",
          required_quantity: 600,
          required_unit: "g",
          unit_category: "mass",
          matching_status: "LOW_CONFIDENCE",
          match_score: 0.55,
          product: lineItem().product,
          packs_needed: 1,
          purchase_quantity: 1000,
          purchase_unit: "g",
          excess_quantity: 400,
          line_total: "120.00",
          currency: "INR",
          cost_status: "calculated",
          substitution_suggestion: null,
          review_required: true,
          notes: ["Low-confidence match; review before purchase."],
        },
      ],
      unmatched_ingredients: [],
      summary: {
        recipe_count: 1,
        line_item_count: 1,
        matched_count: 0,
        low_confidence_count: 1,
        unmatched_count: 0,
        total_packs: 1,
        estimated_total_cost: "120.00",
        unestimated_items: 0,
        currency: "INR",
        cost_basis: "estimated_catalogue",
        availability_basis: "sample_catalogue_static",
        note: "estimates",
      },
    };

    const planned = basketResponseToPlanned(response);
    const rice = planned.requirements[0];
    assert.strictEqual(rice.status, "low_confidence");
    assert.strictEqual(rice.review_required, true);
  });
});

describe("makePlannedBasketControls", () => {
  const base = emptyBasket();

  it("setServings scales source recipe servings", () => {
    const { getBasket, setServings } = makePlannedBasketControls({
      ...base,
      requirements: [
        lineItem({
          ingredient_id: "ing-1",
          source_recipes: [
            { recipe_id: "r1", recipe_name: "R1", servings: 2, quantity: 100, unit: "g" },
            { recipe_id: "r2", recipe_name: "R2", servings: 4, quantity: 200, unit: "g" },
          ],
        }),
      ],
    });
    setServings("ing-1", 10);
    const line = getBasket().requirements[0];
    assert.strictEqual(line.source_recipes[0].servings, 10);
    assert.strictEqual(line.source_recipes[1].servings, 10);
  });

  it("removeRecipe drops recipes and empties requirements with no sources", () => {
    const { getBasket, removeRecipe } = makePlannedBasketControls({
      ...base,
      requirements: [
        lineItem({
          ingredient_id: "ing-1",
          source_recipes: [{ recipe_id: "r1", recipe_name: "R1", servings: 2, quantity: 100, unit: "g" }],
        }),
        lineItem({
          ingredient_id: "ing-2",
          source_recipes: [
            { recipe_id: "r1", recipe_name: "R1", servings: 2, quantity: 100, unit: "g" },
            { recipe_id: "r2", recipe_name: "R2", servings: 4, quantity: 200, unit: "g" },
          ],
        }),
      ],
    });
    removeRecipe("r1");
    assert.strictEqual(getBasket().requirements.length, 1);
    assert.strictEqual(getBasket().requirements[0].ingredient_id, "ing-2");
    assert.strictEqual(getBasket().requirements[0].source_recipes.length, 1);
    assert.strictEqual(getBasket().requirements[0].source_recipes[0].recipe_id, "r2");
  });

  it("substitution decision flows pending -> approved -> rejected -> pending", () => {
    const { getBasket, toggleSubstitutionDecision } = makePlannedBasketControls({
      ...base,
      requirements: [lineItem()],
    });
    assert.strictEqual(getBasket().requirements[0].substitution_decision, "pending");
    toggleSubstitutionDecision("ing-1");
    assert.strictEqual(getBasket().requirements[0].substitution_decision, "approved");
    toggleSubstitutionDecision("ing-1");
    assert.strictEqual(getBasket().requirements[0].substitution_decision, "rejected");
    toggleSubstitutionDecision("ing-1");
    assert.strictEqual(getBasket().requirements[0].substitution_decision, "pending");
  });

  it("rejected substitutions are excluded from addable products", () => {
    const { setSubstitutionDecision, getAddableProducts } =
      makePlannedBasketControls({
        ...base,
        requirements: [
          lineItem({ ingredient_id: "ing-1", line_total_cents: 12000 }),
          lineItem({ ingredient_id: "ing-2", name: "Tomato", line_total_cents: 38000 }),
        ],
      });
    setSubstitutionDecision("ing-2", "rejected");
    const addable = getAddableProducts();
    assert.strictEqual(addable.length, 1);
    assert.strictEqual(addable[0].productId, "cat-25");
    assert.strictEqual(addable[0].quantity, 1);
    assert.strictEqual(addable[0].price, 120);
  });

  it("items with null line_total are not addable", () => {
    const { getAddableProducts } = makePlannedBasketControls({
      ...base,
      requirements: [lineItem({ line_total_cents: null })],
    });
    assert.strictEqual(getAddableProducts().length, 0);
  });

  it("summaryTotals classifies and sums correctly", () => {
    const { summaryTotals } = makePlannedBasketControls({
      ...base,
      requirements: [
        lineItem({ status: "matched", line_total_cents: 12000 }),
        lineItem({
          ingredient_id: "ing-2",
          status: "low_confidence",
          line_total_cents: 38000,
        }),
        lineItem({ ingredient_id: "ing-3", status: "unmatched", line_total_cents: null }),
        lineItem({ ingredient_id: "ing-4", status: "matched", line_total_cents: null }),
      ],
    });
    const totals = summaryTotals();
    assert.strictEqual(totals.matchedCount, 2);
    assert.strictEqual(totals.lowConfidenceCount, 1);
    assert.strictEqual(totals.unmatchedCount, 1);
    assert.strictEqual(totals.unestimatedCount, 2);
    assert.strictEqual(totals.estimatedTotalCents, 50000);
    assert.strictEqual(totals.totalPacks, 4);
  });

  it("emptyBasket returns a clean initial state", () => {
    const b = emptyBasket();
    assert.strictEqual(b.requirements.length, 0);
    assert.strictEqual(b.loading, false);
    assert.strictEqual(b.error, null);
    assert.strictEqual(b.summary.estimated_total_cost, "0.00");
  });
});
