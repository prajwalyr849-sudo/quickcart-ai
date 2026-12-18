// Regression tests for the BasketPlan recipe ID -> name contract.
// Run with `node --experimental-strip-types --test`.

import assert from "node:assert";
import { describe, it } from "node:test";
import {
  buildBasketRequest,
  resolveRecipeName,
} from "./src/lib/basketTypes.ts";
import type { RecipeOption, RecipeSelection } from "./src/lib/basketTypes.ts";

const recipes: RecipeOption[] = [
  { id: "chicken_biryani", name: "Chicken Biryani", default_servings: 4 },
  { id: "dal_fry", name: "Dal Fry", default_servings: 2 },
  { id: "paneer_butter_masala", name: "Paneer Butter Masala", default_servings: 4 },
];

function selections(...pairs: Array<[string, number]>): RecipeSelection[] {
  return pairs.map(([recipeId, servings]) => ({ recipeId, servings }));
}

describe("resolveRecipeName", () => {
  it("maps the Chicken Biryani ID to its catalogue name", () => {
    assert.strictEqual(resolveRecipeName("chicken_biryani", recipes), "Chicken Biryani");
  });

  it("throws a clear error for an unknown recipe ID", () => {
    assert.throws(
      () => resolveRecipeName("not_a_recipe", recipes),
      /Unknown recipe ID "not_a_recipe"/,
    );
  });
});

describe("buildBasketRequest", () => {
  it("resolves Chicken Biryani to its name", () => {
    const request = buildBasketRequest(selections(["chicken_biryani", 4]), false, recipes);
    assert.deepStrictEqual(request.recipes, [{ query: "Chicken Biryani", servings: 4 }]);
  });

  it("resolves multiple recipe IDs to their correct names", () => {
    const request = buildBasketRequest(
      selections(["chicken_biryani", 4], ["dal_fry", 2], ["paneer_butter_masala", 6]),
      true,
      recipes,
    );
    assert.deepStrictEqual(request.recipes, [
      { query: "Chicken Biryani", servings: 4 },
      { query: "Dal Fry", servings: 2 },
      { query: "Paneer Butter Masala", servings: 6 },
    ]);
  });

  it("preserves servings, flooring decimals and clamping below 1 to 1", () => {
    const request = buildBasketRequest(
      selections(["chicken_biryani", 2.9], ["dal_fry", 0], ["paneer_butter_masala", Number.NaN]),
      false,
      recipes,
    );
    assert.deepStrictEqual(
      request.recipes.map((recipe) => recipe.servings),
      [2, 1, 1],
    );
  });

  it("throws a clear error before producing a payload for an unknown ID", () => {
    assert.throws(
      () => buildBasketRequest(selections(["chicken_biryani", 4], ["missing_recipe", 2]), false, recipes),
      /Unknown recipe ID "missing_recipe"/,
    );
  });

  it("preserves substitution settings", () => {
    assert.strictEqual(
      buildBasketRequest(selections(["chicken_biryani", 4]), false, recipes).enable_substitutions,
      false,
    );
    assert.strictEqual(
      buildBasketRequest(selections(["chicken_biryani", 4]), true, recipes).enable_substitutions,
      true,
    );
  });

  it("emits a payload compatible with /api/v1/basket/plan", () => {
    const request = buildBasketRequest(selections(["chicken_biryani", 4]), false, recipes);
    assert.deepStrictEqual(Object.keys(request).sort(), [
      "enable_substitutions",
      "include_optional",
      "recipes",
    ]);
    assert.strictEqual(request.include_optional, true);
    assert.strictEqual(request.enable_substitutions, false);
    for (const recipe of request.recipes) {
      assert.deepStrictEqual(Object.keys(recipe).sort(), ["query", "servings"]);
      assert.strictEqual(typeof recipe.query, "string");
      assert.ok(!recipe.query.includes("_"), "query must be a name, not a recipe ID");
      assert.ok(Number.isInteger(recipe.servings) && recipe.servings >= 1);
    }
    assert.deepStrictEqual(JSON.parse(JSON.stringify(request)), request);
  });
});