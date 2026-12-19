// Regression tests for recipe API loading. Run with `node --experimental-strip-types --test`.
// Mocks globalThis.fetch to avoid network calls. Lives outside frontend/src so tsc does not type-check it.
import assert from "node:assert";
import { describe, it, afterEach } from "node:test";
import { fetchRecipes } from "./src/lib/basketApi.ts";

let originalFetch: typeof fetch | undefined;

afterEach(() => {
  if (originalFetch) {
    globalThis.fetch = originalFetch;
    originalFetch = undefined;
  } else {
    delete (globalThis as { fetch?: typeof fetch }).fetch;
  }
});

function installFetch(response: Response | null): void {
  originalFetch = globalThis.fetch;
  globalThis.fetch = (async () => response) as typeof fetch;
}

describe("fetchRecipes", () => {
  it("returns recipes on 200", async () => {
    installFetch(
      new Response(
        JSON.stringify({ recipes: [{ id: "r1", name: "X", default_servings: 2 }], total: 1 }),
        { status: 200, headers: { "Content-Type": "application/json" } }
      )
    );
    const result = await fetchRecipes();
    assert.strictEqual(result.total, 1);
    assert.strictEqual(result.recipes.length, 1);
    assert.strictEqual(result.recipes[0].id, "r1");
  });

  it("throws on network error", async () => {
    installFetch(null);
    let threw = false;
    try {
      await fetchRecipes();
    } catch {
      threw = true;
    }
    assert.strictEqual(threw, true);
  });

  it("throws on non-ok response", async () => {
    installFetch(new Response("Not Found", { status: 404, statusText: "Not Found" }));
    let threw = false;
    try {
      await fetchRecipes();
    } catch {
      threw = true;
    }
    assert.strictEqual(threw, true);
  });
});
