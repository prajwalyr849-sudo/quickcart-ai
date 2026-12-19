// Regression tests for the QuickCart AI Event Planner API client.
// Run with `node --experimental-strip-types --test`.
// Mocks globalThis.fetch to avoid network calls. Lives outside frontend/src so
// tsc does not type-check this test file (node:test types are not installed).
import assert from "node:assert";
import { describe, it, afterEach } from "node:test";
import { planEvent } from "./src/lib/api.ts";
import {
  EVENT_PLAN_FALLBACK_ERROR,
  describeEventPlanError,
  parseExistingSupplies,
} from "./src/lib/eventPlanner.ts";
import type { EventPlanRequest, EventPlanResponse } from "./src/lib/types.ts";

let originalFetch: typeof fetch | undefined;

afterEach(() => {
  if (originalFetch) {
    globalThis.fetch = originalFetch;
    originalFetch = undefined;
  } else {
    delete (globalThis as { fetch?: typeof fetch }).fetch;
  }
});

function installFetch(
  response: Response | null,
  observer?: (input: RequestInfo | URL, init?: RequestInit) => void,
): void {
  originalFetch = globalThis.fetch;
  globalThis.fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    observer?.(input, init);
    if (!response) throw new Error("network down");
    return response;
  }) as typeof fetch;
}

function sampleRequest(overrides: Partial<EventPlanRequest> = {}): EventPlanRequest {
  return {
    occasion: "Aarav's 10th birthday",
    num_guests: 12,
    event_type: "birthday",
    duration_hours: 3,
    food_preferences: "vegetarian",
    dietary_requirements: [],
    menu_choices: [],
    selected_categories: ["snacks", "beverages", "dessert", "dinnerware"],
    include_snacks: true,
    include_beverages: true,
    include_dessert: true,
    include_dinnerware: true,
    budget_inr: 5000,
    indoor_outdoor: "indoor",
    existing_supplies: [],
    use_live: false,
    live_platforms: [],
    ...overrides,
  };
}

const sampleResponse: EventPlanResponse = {
  request_id: "event_test123",
  occasion: "Aarav's 10th birthday",
  num_guests: 12,
  event_type: "birthday",
  duration_hours: 3,
  requirements: [],
  basket: [],
  estimated_total: 0,
  budget: {
    max_budget: 5000,
    estimated_grocery_spend: 0,
    remaining_budget: 5000,
    currency: "INR",
  },
  unavailable_items: [],
  retailer_comparison: [],
  notes: [],
  price_basis_note: "Illustrative prices only.",
  demo_mode: true,
  food_preferences: "vegetarian",
  dietary_requirements: [],
  menu_choices: [],
  selected_categories: ["snacks", "beverages", "dessert", "dinnerware"],
  indoor_outdoor: "indoor",
  existing_supplies: [],
  use_live: false,
  live_search_attempted: false,
  live_search_status: "disabled",
  live_search_message: undefined,
  live_platforms: [],
};

describe("planEvent", () => {
  it("POSTs the request to /event-plan and returns the parsed plan", async () => {
    let calledUrl = "";
    let calledInit: RequestInit | undefined;

    installFetch(
      new Response(JSON.stringify(sampleResponse), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
      (input, init) => {
        calledUrl = String(input);
        calledInit = init;
      },
    );

    const request = sampleRequest();
    const result = await planEvent(request);

    assert.ok(calledUrl.endsWith("/api/v1/event-plan"), `unexpected URL: ${calledUrl}`);
    assert.strictEqual(calledInit?.method, "POST");
    assert.strictEqual(
      (calledInit?.headers as Record<string, string>)["Content-Type"],
      "application/json",
    );
    assert.deepStrictEqual(JSON.parse(String(calledInit?.body)), request);
    assert.deepStrictEqual(result, sampleResponse);
  });

  it("serialises optional fields only when provided", async () => {
    let body: Record<string, unknown> = {};
    installFetch(
      new Response(JSON.stringify(sampleResponse), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
      (_input, init) => {
        body = JSON.parse(String(init?.body));
      },
    );

    const request = sampleRequest({
      budget_inr: undefined,
      use_live: true,
      live_platforms: ["blinkit", "zepto"],
      dietary_requirements: ["no_nuts"],
      menu_choices: ["paneer_tikka"],
    });
    await planEvent(request);

    assert.strictEqual("budget_inr" in body, false);
    assert.strictEqual(body.use_live, true);
    assert.deepStrictEqual(body.live_platforms, ["blinkit", "zepto"]);
    assert.deepStrictEqual(body.dietary_requirements, ["no_nuts"]);
    assert.deepStrictEqual(body.menu_choices, ["paneer_tikka"]);
    assert.deepStrictEqual(body.selected_categories, [
      "snacks",
      "beverages",
      "dessert",
      "dinnerware",
    ]);
    assert.strictEqual(body.indoor_outdoor, "indoor");
    assert.deepStrictEqual(body.existing_supplies, []);
  });

  it("throws on non-ok responses", async () => {
    installFetch(
      new Response("event planner unavailable", {
        status: 503,
        statusText: "Service Unavailable",
      }),
    );

    await assert.rejects(
      () => planEvent(sampleRequest()),
      /API request failed \(503\): event planner unavailable/,
    );
  });

  it("throws on network failures", async () => {
    installFetch(null);
    await assert.rejects(() => planEvent(sampleRequest()), /network down/);
  });

  it("throws on invalid form responses with backend detail", async () => {
    installFetch(
      new Response(
        JSON.stringify({ detail: [{ loc: ["body", "num_guests"], msg: "Input should be greater than or equal to 1" }] }),
        { status: 422, headers: { "Content-Type": "application/json" } },
      ),
    );

    await assert.rejects(
      () => planEvent(sampleRequest({ num_guests: 0 })),
      /API request failed \(422\)/,
    );
  });
});

describe("Event Planner UI helpers", () => {
  it("parses comma, semicolon and newline separated existing supplies", () => {
    assert.deepStrictEqual(parseExistingSupplies("plates, cups"), ["plates", "cups"]);
    assert.deepStrictEqual(parseExistingSupplies(" plates ; napkins \n cutlery , "), [
      "plates",
      "napkins",
      "cutlery",
    ]);
    assert.deepStrictEqual(parseExistingSupplies(""), []);
  });

  it("explains a 404 event-plan route clearly", () => {
    const message = describeEventPlanError(
      new Error('API request failed (404): {"detail":"Not Found"}'),
    );
    assert.match(message, /Unable to generate event plan/);
    assert.match(message, /404/);
    assert.match(message, /event-plan/);
  });

  it("surfaces backend validation details for invalid submissions", () => {
    const message = describeEventPlanError(
      new Error(
        'API request failed (422): {"detail":[{"loc":["body","num_guests"],"msg":"Input should be greater than or equal to 1"}]}',
      ),
    );
    assert.match(message, /Unable to generate event plan/);
    assert.match(message, /num_guests/);
    assert.match(message, /greater than or equal to 1/);
  });

  it("surfaces backend string details and falls back for unknown errors", () => {
    const message = describeEventPlanError(
      new Error('API request failed (422): {"detail":"Unsupported event_type"}'),
    );
    assert.match(message, /Unsupported event_type/);
    assert.strictEqual(describeEventPlanError(null), EVENT_PLAN_FALLBACK_ERROR);
    assert.strictEqual(describeEventPlanError(new Error("")), EVENT_PLAN_FALLBACK_ERROR);
  });
});
