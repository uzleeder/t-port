import { expect, test } from "@playwright/test";

/**
 * Phase 4: real provider links stay separate from journey results, carry no prices, open the
 * providers' own sites, and can be collected in the journey basket.
 */
const inAWeek = () => new Date(Date.now() + 7 * 864e5).toISOString().slice(0, 10);

test("search shows official provider links apart from journeys, without prices", async ({ page }) => {
  await page.goto(`/search?origin=tashkent&destination=samarkand&date=${inAWeek()}&modes=train`);
  const section = page.getByRole("region", { name: "Search directly with providers" });
  await expect(section).toBeVisible();
  const card = section.getByRole("listitem").filter({ hasText: "Uzbekistan Railways" });
  await expect(card).toContainText("Check with provider");
  await expect(card).toContainText("Coverage not confirmed");
  await expect(card).not.toContainText("UZS");
  const link = card.getByRole("link", { name: /Search Tickets/ });
  await expect(link).toHaveAttribute("href", "https://eticket.uzrailpass.uz/en/home");
  await expect(link).toHaveAttribute("target", "_blank");
  await expect(link).toHaveAttribute("rel", /noopener/);
  // Only train providers for a train search.
  await expect(section.getByRole("listitem")).toHaveCount(1);
});

test("provider legs go into the journey basket with no invented total", async ({ page }) => {
  await page.goto(`/search?origin=samarkand&destination=bukhara&date=${inAWeek()}&modes=bus`);
  const section = page.getByRole("region", { name: "Search directly with providers" });
  await section.getByRole("button", { name: "Add to basket" }).first().click();
  await expect(section.getByRole("button", { name: "In basket" }).first()).toBeVisible();

  await page.goto("/dashboard#basket");
  const basket = page.getByRole("region", { name: /Journey basket/ });
  await expect(basket).toContainText("Samarkand → Bukhara");
  await expect(basket).toContainText("Price unavailable");
  await expect(basket).toContainText("No total");
  await expect(basket).toContainText("Tickets are purchased separately through the transport providers.");
  await basket.getByRole("button", { name: "Remove" }).click();
  await expect(basket).not.toContainText("Samarkand → Bukhara");
});

test("region page explains how to get there and lists providers", async ({ page }) => {
  await page.goto("/explore/jizzakh");
  const section = page.getByRole("region", { name: "Getting to Jizzakh" });
  await expect(section).toContainText("No airport in the region.");
  await expect(section).toContainText("Samarkand (SKD)");
  await expect(section.getByRole("link", { name: /Search journeys/ })).toHaveAttribute(
    "href",
    "/search?destination=jizzakh",
  );
  await expect(section.getByRole("link", { name: /Search Flights/ }).first()).toBeVisible();
});

test("provider directory and booking-link API refuse unverified providers", async ({ page, request }) => {
  await page.goto("/providers");
  await expect(page.getByRole("heading", { name: "Rail", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Air Samarkand" })).toBeVisible();
  await expect(page.getByText("Not reachable when checked").first()).toBeVisible();

  const ok = await request.get("/api/v1/providers/uzbekistan-railways/booking-link");
  expect(ok.status()).toBe(200);
  expect((await ok.json()).url).toBe("https://eticket.uzrailpass.uz/en/home");
  const refused = await request.get("/api/v1/providers/air-samarkand/booking-link");
  expect(refused.status()).toBe(409);
});
