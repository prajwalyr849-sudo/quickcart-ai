const { chromium } = require("playwright");

const BASE = "http://127.0.0.1:5173";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(e.message));

  async function check(name, path, assertions) {
    try {
      await page.goto(`${BASE}${path}`, { waitUntil: "domcontentloaded", timeout: 30000 });
      const msg = await assertions(page);
      console.log(msg ? `FAIL  ${name} — ${msg}` : `PASS  ${name}`);
    } catch (e) {
      console.log(`FAIL  ${name} (exception: ${e.message})`);
    }
  }

  // helper: fill destination/occasion text input (not a number input)
  const textInput = (p) => p.locator("input:not([type=number])").first();

  await check("Home", "/", async (p) =>
    (await p.locator("h1").first().innerText()).includes("groceries") ? null : "h1 mismatch");

  await check("Recipes", "/recipes", async (p) =>
    (await p.locator("h1").first().innerText()).includes("cook") ? null : "h1 mismatch");

  await check("Trip Planner form", "/trip-planner", async (p) =>
    (await p.locator(".te-hero").count() > 0) && (await textInput(p).count() > 0)
      ? null : "hero/input missing");

  await check("Trip Planner generate", "/trip-planner", async (p) => {
    await textInput(p).fill("Goa");
    const nums = p.locator("input[type=number]");
    const n = await nums.count();
    if (n >= 1) await nums.nth(0).fill("3");
    if (n >= 2) await nums.nth(1).fill("2");
    if (n >= 3) await nums.nth(2).fill("2");
    await p.getByRole("button", { name: /Generate trip basket/i }).first().click();
    await p.waitForTimeout(800);
    return (await p.locator(".tp-summary-grid").count() > 0) ? null : "no result grid after submit";
  });

  await check("Event Planner form", "/event-planner", async (p) =>
    (await p.locator(".ep-hero").count() > 0) && (await textInput(p).count() > 0)
      ? null : "hero/input missing");

  await check("Event Planner generate", "/event-planner", async (p) => {
    await textInput(p).fill("Aarav's 10th birthday");
    const eventType = p.locator("select.ep-field-select").first();
    if (await eventType.count()) await eventType.selectOption("birthday");
    await p.getByRole("button", { name: /Generate event basket/i }).first().click();
    await p.waitForSelector(".ep-summary-grid", { timeout: 15000 }).catch(() => null);
    return (await p.locator(".ep-summary-grid").count() > 0) ? null : "no result grid after submit";
  });

  await check("Shopping List form", "/shopping-list", async (p) =>
    (await p.locator("textarea#grocery-list").count() > 0) ? null : "textarea missing");

  await check("Shopping List generate", "/shopping-list", async (p) => {
    await p.locator("textarea#grocery-list").fill("milk\nbread");
    await p.getByRole("button", { name: /Generate Shopping List/i }).first().click();
    await p.waitForTimeout(2500);
    return (await p.locator(".sl-results").count() > 0) ? null : "no results after submit";
  });

  await check("Basket empty state", "/basket", async (p) =>
    (await p.locator(".basket-empty").count() > 0) ? null : "empty state missing");

  await check("About", "/about", async (p) =>
    (await p.locator(".about-hero").count() > 0) &&
    (await p.locator(".about-hero__title").first().innerText()).length > 0
      ? null : "hero missing");

  console.log("\n--- Console/page errors ---");
  if (errors.length === 0) console.log("NONE");
  else errors.slice(0, 30).forEach((e) => console.log(e));

  await browser.close();
})();
