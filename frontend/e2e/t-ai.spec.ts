import { expect, test } from "@playwright/test";

test("T-AI artwork cycles colours without a picker and respects reduced motion", async ({ page }) => {
  await page.goto("/planner");
  await expect(page.getByRole("group", { name: "T-AI logo colour" })).toHaveCount(0);
  await page.goto("/");
  const showcase = page.locator('section[aria-labelledby="ai-h"]');
  await expect(showcase.getByRole("group", { name: "T-AI logo colour" })).toHaveCount(0);
  const artwork = showcase.locator(".tai-original-art").first();
  await expect(artwork).toHaveAttribute("href", "/images/t-ai/neural-arrow-reference.png");
  await expect(artwork).toHaveCSS("animation-name", "none");
  await expect(showcase.locator(".tai-neural-motion").first()).toHaveCSS("display", "none");
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await expect(artwork).toHaveCSS("animation-name", "tai-colour-cycle");
  await expect(showcase.locator(".tai-logo").first()).toHaveCSS("animation-name", "tai-wave");
  await expect(showcase.locator(".tai-neural-motion").first()).toHaveCSS("display", "inline");
});

test("T-AI answers questions about places from its knowledge, with sources", async ({ page }) => {
  await page.goto("/planner");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("T-AI");
  const chat = page.getByRole("region", { name: "Conversation with T-AI" });
  await page.getByLabel("Ask T-AI").fill("What can I see in Khiva?");
  await page.getByRole("button", { name: "Send" }).click();

  await expect(chat).toContainText("Here's what I know about Khorezm: Itchan Kala and Kalta Minor.");
  const itchan = chat.getByRole("article", { name: "Itchan Kala" });
  await expect(itchan).toContainText("UNESCO");
  await expect(itchan.getByRole("link", { name: "whc.unesco.org" })).toHaveAttribute(
    "href",
    "https://whc.unesco.org/en/list/543",
  );
  await expect(itchan.getByRole("link", { name: /Journeys to Khiva/ })).toBeVisible();
  // No route yet: T-AI offers to plan one.
  await expect(chat).toContainText("Want to go there? Tell me where you're starting from and when.");
});

test("T-AI answers in Uzbek when asked in Uzbek", async ({ page }) => {
  await page.goto("/planner");
  await page.getByLabel("Ask T-AI").fill("Registon haqida aytib bering");
  await page.getByRole("button", { name: "Send" }).click();
  const chat = page.getByRole("region", { name: "Conversation with T-AI" });
  await expect(chat).toContainText("Registon maydoni haqida bilganlarim:");
  await expect(chat.getByRole("article", { name: "Registon maydoni" })).toContainText("Tarix va ahamiyat");
});

test("Ask T-AI from an Explore place opens the chat with the answer", async ({ page }) => {
  await page.goto("/explore/samarkand");
  // Registan is the first card in the Samarkand places carousel.
  await page.getByRole("link", { name: "Ask T-AI about Registan Square" }).click();
  await expect(page).toHaveURL(/\/planner$/);
  const chat = page.getByRole("region", { name: "Conversation with T-AI" });
  await expect(chat).toContainText("Tell me about Registan Square");
  await expect(chat.getByRole("article", { name: "Registan Square" })).toContainText("Ulugh Beg");
});

test("a region page shows its places as a carousel with the full write-up on Expand", async ({ page }) => {
  await page.goto("/explore/samarkand#shah-i-zinda");
  const carousel = page.getByRole("region", { name: "Places in Samarkand" });
  await expect(carousel.getByRole("heading", { name: "Shah-i-Zinda" })).toBeVisible();
  await carousel.getByRole("button", { name: "Next place" }).click();
  await expect(carousel.getByRole("heading", { name: "Gur-e-Amir" })).toBeVisible();
  await carousel.getByRole("button", { name: "Previous place" }).click();
  await carousel.getByRole("button", { name: "Expand" }).click();
  const dialog = page.getByRole("dialog", { name: "Shah-i-Zinda" });
  await expect(dialog).toContainText("History & significance");
  await expect(dialog.getByRole("link", { name: /Journeys to Samarkand/ })).toBeVisible();
  await page.keyboard.press("Escape");
  // The long per-place sections are gone: everything lives in the carousel.
  await expect(page.getByRole("article", { name: "Registan Square", exact: true })).toHaveCount(0);
});

test("T-AI understands misspelled places and shows what it corrected", async ({ page }) => {
  await page.goto("/planner");
  await page.getByLabel("Ask T-AI").fill("Toshkntdan samrqandga ertaga");
  await page.getByRole("button", { name: "Send" }).click();
  const understood = page.getByRole("list", { name: "Understood as" });
  await expect(understood).toContainText("Toshkntdan → Toshkentdan");
  await expect(understood).toContainText("samrqandga → Samarqandga");
  await expect(page.getByRole("region", { name: "Conversation with T-AI" })).toContainText(/option|journey|verify/i);
});

test("T-AI asks before acting on an uncertain correction, in Russian", async ({ page }) => {
  await page.goto("/planner");
  await page.getByLabel("Ask T-AI").fill("Как добраться из Ташкента в Бухру завтра");
  await page.getByRole("button", { name: "Send" }).click();
  const chat = page.getByRole("region", { name: "Conversation with T-AI" });
  await expect(chat).toContainText("Вы имели в виду");
  await chat.getByRole("button", { name: /^Да:/ }).click();
  await expect(chat).toContainText("Бухара");
  // After the yes, T-AI searches: an answer about options (or the provider fallback) follows.
  await expect(chat).toContainText(/option|verify/i);
});

test("T-AI remembers the trip, asks for the date and searches when it is given", async ({ page }) => {
  await page.goto("/planner");
  await page.getByLabel("Ask T-AI").fill("Toshkntdan samrqandga oilam blan boraman");
  await page.getByRole("button", { name: "Send" }).click();
  const chat = page.getByRole("region", { name: "Conversation with T-AI" });
  // Asked in Uzbek, with one-tap answers; nothing is searched or invented yet.
  await expect(chat).toContainText("Samarqand: sayohat qaçon va neça kunga?");
  const card = page.getByRole("region", { name: "Sayohatingiz" });
  await expect(card).toContainText("Toşkent → Samarqand");
  await expect(card).toContainText("oila bilan");
  await chat.getByRole("button", { name: "Ertaga" }).click();
  // The answer "ertaga" completes the remembered trip and runs the search.
  await expect(chat).toContainText("Toşkent → Samarqand, ");
  await expect(card).toContainText("Toşkent → Samarqand");
  await page.getByRole("button", { name: /New trip/ }).click();
  await expect(card).toHaveCount(0);
});

test("T-AI keeps earlier answers when only one detail changes", async ({ page }) => {
  await page.goto("/planner");
  const send = async (text: string) => {
    await page.getByLabel("Ask T-AI").fill(text);
    await page.getByRole("button", { name: "Send" }).click();
  };
  await send("I want to visit Samarkand.");
  await expect(page.getByRole("region", { name: "Conversation with T-AI" })).toContainText("Want to go there?");
  await send("For three days, two adults and one child");
  const card = page.getByRole("region", { name: "Your trip so far" });
  await expect(card).toContainText("Samarkand");
  await expect(card).toContainText("3 days");
  await send("Reduce the budget to $300.");
  await expect(card).toContainText("$300");
  await expect(card).toContainText("2 adults, 1 child");
  await expect(card).toContainText("3 days");
});

test("T-AI names a trip abroad honestly and points to providers without inventing", async ({ page }) => {
  await page.goto("/planner");
  await page.getByLabel("Ask T-AI").fill("Istambulga bormoqchiman");
  await page.getByRole("button", { name: "Send" }).click();
  const chat = page.getByRole("region", { name: "Conversation with T-AI" });
  await expect(chat).toContainText("Istanbul (Turkiya) Özbekistondan taşqarida");
  const providers = page.getByRole("region", { name: "Search directly with providers" });
  await expect(providers).toBeVisible();
  await expect(providers).toContainText("Coverage not confirmed");
  await expect(providers).not.toContainText("UZS");
});

test("T-AI plans days from the guide and counts only known costs", async ({ page }) => {
  await page.goto("/planner");
  await page
    .getByLabel("Ask T-AI")
    .fill("Plan 3 days in Bukhara from Tashkent tomorrow, 2 adults, budget $400, hotel $50 a night, food $20 a day per person");
  await page.getByRole("button", { name: "Send" }).click();

  const plan = page.getByRole("region", { name: "Day-by-day plan" });
  await expect(plan).toContainText("Places from T-Port's guide to Bukhara Region");
  await expect(plan.getByRole("listitem").filter({ hasText: "Day 1" }).first()).toContainText("Poi Kalon");
  await expect(plan.getByRole("link", { name: "Source" }).first()).toHaveAttribute("href", /^https:\/\//);
  await expect(plan).toContainText("T-Port has no opening hours");

  const costs = page.getByRole("region", { name: "Costs" });
  await expect(costs).toContainText("50 USD × 2 night(s)");
  await expect(costs).toContainText("20 USD per person × 6 person-day(s)");
  await expect(costs).toContainText("unknown"); // fares, entrance tickets, local transport
  await expect(costs).toContainText("180 USD");
  // "a night" is the hotel price, not a request for night departures.
  await expect(page.getByText(/leave after/)).toHaveCount(0);
});

test("T-AI page in Uzbek: interface, replies and plan in the new (2027) Latin alphabet", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("tport.lang", "uz"));
  await page.goto("/planner");
  const chat = page.getByRole("region", { name: "T-AI bilan suhbat" });
  await expect(chat).toContainText("Salom! Men T-AI, T-Portning sayohat yordamçisiman.");
  await expect(page.getByPlaceholder("Sayohat yoki joy haqida T-AI dan sörang…")).toBeVisible();
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Sayohat yordamçisi");

  await chat.getByRole("button", { name: /Buxoroga 3 kunlik sayohat rejasi/ }).click();
  await expect(chat).toContainText("Qayerdan yölga çiqasiz?");
  const plan = page.getByRole("region", { name: "Kunlik reja" });
  await expect(plan).toContainText("Poyi Kalon");
  await expect(plan).toContainText("Ark qalʼasi");
  await expect(plan).toContainText("tarjima qilingan");

  // A bare place name follows the page's language.
  await page.getByRole("button", { name: "Yangi sayohat (bu suhbatni unutiş)" }).click();
  await page.getByLabel("T-AI ga savol").fill("Samarqand");
  await page.getByRole("button", { name: "Yuboriş" }).click();
  await expect(chat).toContainText("Qayerdan yölga çiqasiz?");
  await expect(page.getByRole("combobox", { name: "Til" }).first()).toContainText("Özbek");
});
